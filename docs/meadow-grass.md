# Meadow grass: variants, spots, levels of detail and the baked ground

The meadow is built for a photographic look (olive grass with straw, seed heads and
flowers, as in the owner's references in `docs/concepts/rapids/`) and for a map that can
grow to about 5 km: tufts are identified by rule, built cell by cell, drawn only near
the camera, and farther out the ground is the same grass baked from above.

| Piece | File | Job |
|---|---|---|
| Variants | `scripts/grass_library.gd` | Ten kinds of tuft built from strips, four levels of detail, one atlas texture |
| Spots | `scripts/grass_field.gd` | Every tuft on the map: stable id, variant, size, tint; cached per 6 m cell |
| Drawing | `scripts/grass_batch.gd`, `shaders/meadow.gdshader` | Tufts near the camera, one draw per cell for all variants |
| Baked ground | `tools/bake_meadow_ground.gd`, `shaders/grass_bake.gdshader`, `shaders/ground.gdshader` | The meadow at every distance, from the tufts themselves |
| Shared decode | `shaders/grass_atlas.gdshaderinc` | One atlas vertex, its albedo and normal, for game and bake |

## Variants

Each variant is a tuft (or a patch of low sward) made of strips: blades, stems, seed
heads, petals and leaves, each a ribbon along a curved spine with its own width profile,
colour gradient, shade at the base and wind weight. Variants are deterministic (seeded
by id) and built once.

| Id | Name | What it is |
|---:|---|---|
| 0 | `meadow_fine` | Tangled arching blades over dead litter |
| 1 | `meadow_mixed` | More yellowing and dry blades, ryegrass spikes |
| 2 | `tussock` | Long fine blades arching over a straw skirt, airy panicles |
| 3 | `dry_straw` | Pale blades, many lodged flat, green shoots through them |
| 4 | `seed_heads` | Soft blades under pinkish-buff panicles (Yorkshire fog) |
| 5 | `buttercup` | Yellow five-petal cups on stems, lobed leaves below |
| 6 | `knapweed` | Stiff stems, dark knobs crowned with purple florets |
| 7 | `clover_sward` | Short grass, trefoil leaves, white flower heads |
| 8 | `short_sward` | Grazed turf, ribwort plantain rosette and spike |
| 9 | `rush` | Stiff dark stems with brown flower clusters (wet ground) |

Every variant has the same strip layout at each level, so one template mesh per level
serves all of them and a cell draws every variant in one call; the shader reads each
instance's strips from the atlas by its variant id. Levels nest: level 1 is the first
32 strips of level 0 with the same vertices, level 2 the first 12 re-sampled at two
segments, level 3 the first four at one. Strips are ordered by the coarsest level that
keeps them, and as a level's band passes, the strips it drops shrink away while the ones
it keeps widen (×1.4, ×1.8, ×2.0), so switching template never pops.

| Level | Strips | Triangles per tuft | Used from |
|---:|---:|---:|---|
| 0 | 64 | 448 | the camera to 8–11 m |
| 1 | 32 | 224 | to 16–20 m |
| 2 | 12 | 36 | to 24–28 m |
| 3 | 4 | 4 | until the tufts sink into the ground at 22–30 m |

`tests/grass_library_test.gd` checks budgets, ordering, nesting and the atlas.

## Spots, ids and the cache

Tufts stand on a third-of-a-metre grid of spots, nine per square metre before bare
ground thins them (the same retention rule the ground mosaic uses). Everything about a
tuft comes from hashes of its spot, so it has a stable id (`GrassField.spot_id`), and any
6 m cell can be built alone and in any order; `find(id)` returns a tuft's cell, index,
transform and variant. Built cells are cached as ready-to-draw, world-space buffers in
rank order.

The variant is picked from weights per square metre (`variant_weights`): patchy noise
fields for dry ground, seeding, flower patches and grazing (turf is grazed short around
the camp), and the water: tussocks and rush crowd wet margins and the backswamp. Height
varies tuft by tuft (×0.78–1.28) and with lush and lean patches (×0.86–1.16).

The map holds about 561,000 tufts in 2,537 cells; the field builds in about 2.9 s at
load (1.9 s before the density doubled). A larger map should build cells as the camera
nears them (the batch already only opens cells near the camera) or keep the buffers on
disk.

## Drawing

Cells are grouped in 24 m blocks. When a block comes within 45 m its cells are made from
the cached buffers (one MultiMesh each, custom data = tint, brightness, rank, variant);
past 80 m they are freed, so only the grass around the camera is on the GPU. Each cell
uses the template of the level its nearest tuft needs. Only level-0 cells cast shadows;
all grass receives them. The shader works everything out per vertex (level shrink and
widening, sinking, clearings, flooding, wind, colour) and passes on two small varyings.

## Baked ground

`tools/bake_meadow_ground.gd` lays seamless 3 m tiles of dense tufts (16 per square
metre, 49 for sward) for five families and renders them straight down: albedo with the
shade inside the canopy, the visible face's normal, roughness, height and occlusion.
It writes `assets/terrain/meadow_<family>_color.png` (albedo, height in alpha) and
`meadow_<family>_surface.png` (normal x and z, roughness, occlusion), the packing the
other ground textures use. Run it with a display:

```sh
godot --path . --script res://tools/bake_meadow_ground.gd
```

| Family | Variants baked |
|---|---|
| meadow | fine 45%, mixed 35%, seed heads 12%, tussock 8% |
| dry | straw 55%, mixed 35%, fine 10% |
| sward | short sward 55%, clover 40%, fine 5% |
| flowers | buttercup 35%, knapweed 25%, fine 25%, mixed 15% |
| rank | tussock 50%, rush 30%, fine 20% |

The terrain loads the bakes as two texture arrays and computes where each family grows
(`GrassField.family_image`, 2 m texels over the 520 m field) from the same weights that
pick tuft variants, so a flower or straw patch stays put as tufts fade in over it. The
ground shader blends the two strongest families and shifts the tile per area so its
repeat does not show. These replace `grass_color`, `grass_surface` and the far
`meadow_color` texture, which the game no longer loads (their tools and files remain).

## Cost

Forward+, Apple M5 Pro, 3600 × 2025, medians of the fastest samples of eight
interleaved rounds with the grass shown and hidden, both versions measured back to back
with compiled pipelines under the same background load (`tests/grass_look_capture.gd`,
`GRASS_LOOK_TIMING=1`):

| View | Old grass | Now |
|---|---:|---:|
| Close meadow (14 m) | +3.7 ms | +13.3 ms |
| Low close view | +5.6 ms | +12.6 ms |
| Mid (35 m) | +8.0 ms | +1.0 ms |
| Strategy (90 m, the opening camera) | +7.3 ms | 0 |
| Overview (180 m) | +6.8 ms | 0 |

Close views cost more: thin blades fill the screen with small triangles, and their
lighting is about half the cost. Levers, in order of effect: the level bands
(`grass_batch.gd` `LOD_BANDS`; moving level 0's band from 13–17 m to 8–11 m saved 35–40%),
the vanish band, the MSAA setting (about 20% of the grass cost) and grass shadows (7%).

Benchmarking notes: time with pipelines already compiled (Godot draws with a slow
generic shader while it compiles a new one in the background, which inflated early
measurements up to fivefold), start every compared state from the same settings, and
compare states within one run: other programs on the GPU change absolute numbers by up
to 2×.

## Open

- Close-view cost (above); a Grass detail quality option could trade level-0 range.
- The bake is lit as flat ground: at low camera angles the far meadow reads flatter
  than the tufts near it (parallax from the baked height would help).
- The lighting pass: highlights are dimmer and contrast lower than the references
  (brightest-to-darkest 3–5× against 5–40×), mostly exposure and sun/sky balance.
