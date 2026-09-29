# Meadow grass: variants, spots, levels of detail and the baked ground

The meadow is built for a photographic look (olive grass with straw, seed heads and
flowers, as in the owner's references in `docs/concepts/rapids/`) and for a map that can
grow to about 5 km: tufts are identified by rule, built cell by cell, drawn only near
the camera, and farther out the ground is the same grass baked from above.

| Piece | File | Job |
|---|---|---|
| Variants | `scripts/grass_library.gd` | Twenty kinds of tuft (ten grasses, ten wild flowers) built from strips, four levels of detail, one atlas texture |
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
| 10 | `oxeye_daisy` | White rays round a yellow disc on tall stems |
| 11 | `red_campion` | Five pink-magenta petals above a dark calyx |
| 12 | `harebell` | Pale blue bells nodding from wiry stems |
| 13 | `yarrow` | Flat off-white heads over feathery leaves |
| 14 | `birdsfoot_trefoil` | A low sprawl of small yellow pea-flowers |
| 15 | `poppy` | Wide scarlet cups with dark eyes, and a nodding bud |
| 16 | `willowherb` | Rosebay willowherb: metre-high spikes of small magenta flowers, dark buds at the tip |
| 17 | `wild_carrot` | Flat, lacy white umbels on tall stems over feathery leaves |
| 18 | `ragwort` | Flat-topped clusters, a hand across, of small golden daisies |
| 19 | `hawkbit` | Single yellow heads on thin, wiry stems over a rosette |

The first ten are the grasses (`GrassLibrary.GRASSES`); 10–19 are wild flowers, each
a small patch of grass carrying its flowers (see [Wild flowers](#wild-flowers)).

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
| 3 | 4 | 4 | until the tufts sink into the ground at 44–56 m |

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

The map holds about 597,000 tufts in 2,137 cells, built in about 3.4 s at load.

**The apron.** Tufts also grow up to 40 m past the map's edge (`GrassField.APRON`), so
a camera at the edge looking in (the western cascade sits at the map's southern edge)
still has grass beneath it. The shader thins them out over the last 12 m.

- The apron's cells are about as much ground again as the map, and are rarely seen, so
  they are built only when the camera comes near: two per frame at most
  (`grass_batch.gd` `BUILDS_PER_FRAME`, a millisecond or two each). Their blocks' culling
  bounds come from the ground's heights until then.
- Out there the turf thins on steep ground, from about 30 degrees and gone by 45, where
  the ground shows rock.
- The tuft shader also sinks tufts where the ground shows bare rock high on the hills.
  It uses the same noise as the ground, from `shaders/meadow_variation.gdshaderinc`.
- A larger map could build all its cells this way.

## Drawing

Cells are grouped in 24 m blocks. When a block comes within 15 m of the tufts' reach (71 m)
its cells are made from the cached buffers (one MultiMesh each, custom data = tint,
brightness, rank, variant); 35 m further out they are freed, so only the grass around the
camera is on the GPU.

**Reach.** Tufts reach 44–56 m from the camera (`VANISH_BAND`). At the focus zoom (35 m)
the meadow under the camera is all tufts, and at the closest zoom (14 m) the whole
ground in view is. From the opening camera (90 m) the ground is all baked meadow: its
nearest ground is about 65 m away. Each cell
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
| flowers | fine 21%, buttercup 16%, daisy 14%, mixed 13%, knapweed 10%, campion 6%, yarrow 6%, harebell 5%, poppy 5%, trefoil 4% |
| rank | tussock 50%, rush 30%, fine 20% |

The terrain loads the bakes as two texture arrays and computes where each family grows
(`GrassField.family_image`, 2 m texels over the 520 m field) from the same weights that
pick tuft variants, so a flower or straw patch stays put as tufts fade in over it. The
ground shader blends the two strongest families.

**No repeat.** Each patch of about 2 m takes the 3 m tile at its own offset and quarter
turn; any quarter turn is as true as another in a bake seen from straight above, and
its normals turn back with it. Neighbouring patches blend at their seams. From the
strategy camera the tile's own pattern no longer shows as a regular mottle.

**Variation.** Both the ground and the tufts over it take the same colour variation
(`meadow_variation.gdshaderinc`), so they agree where the tufts sink:
- broad swaths of about 50 m, lusher and darker green in the hollows, drier and paler
  on the rises;
- moisture at 20 m and 6 m;
- clumps of a metre or so, some greener, some yellower;
- the few-metre patch noise. The second family is weighed by how far it stands above the
third, so the blend changes smoothly wherever the ranking changes. (Weighing it against
the first alone drew a thin line wherever a third family overtook it.) These replace `grass_color`, `grass_surface` and the far
`meadow_color` texture, which the game no longer loads (their tools and files remain).

## Wild flowers

Ten wild flowers grow as tuft variants, chosen per spot like the grasses
(`GrassField.variant_weights`):

- **Sprigs**: a small weight (0.012) wherever a flower suits the ground.
- **Drifts**: where the flower's own noise field peaks, it takes most of the spots.
  The fields are warped fractal noise, so drifts come in many sizes and ragged shapes.
  A broad presence field leaves much of the meadow without drifts. The smaller or
  paler flowers (campion, harebell, trefoil) fill their drifts about 1.8× more densely,
  so they read.

Each flower has a habitat:

- Daisy, campion and poppy keep to the open meadow, not grazed turf.
- Campion likes fertile ground.
- Harebell likes dry, poor ground.
- Yarrow grows on dry or grazed ground.
- Trefoil favours short turf.
- **Tall flowers** stand above the grass, most in drifts of their own:
  - willowherb, 0.8–1.1 m, on drier margins of the open meadow;
  - wild carrot, 0.6–0.95 m, on fertile open meadow;
  - ragwort, 0.6–0.95 m, on dry or grazed ground, as the odd plant and now and then a
    drift.
- **Hawkbit** is the scattered yellow: single plants almost anywhere in the open (a
  sprig weight of 0.09, against 0.012 for the other small flowers), with only sparse
  drifts.
- None grows at wet margins or in the swamp.

Over the map about 20% of tufts are these flowers (0.9–2.9% each), and 24% flower
counting buttercups and knapweed, most of them in drifts (hawkbit, the scattered
yellow, aside). Every flower keeps one petal to the farthest level, so a sprig still
shows as a fleck of colour until the tufts thin out.

The flowers' shapes:

- Harebells hang as bells.
- Campion stands 40–60 cm high.
- Daisy and poppy heads vary in size by about a quarter.
- Willowherb grows as a stand of stems with little grass between them. Each stem
  carries five magenta flowers up its last 30 cm, each on its own side and facing out,
  under a spindle of dark buds, with narrow leaves up the stem.
- Ragwort crowds six golden heads, each about 4 cm across, into a flat top a hand
  across, the outer ones tipped outward so a corymb shows faces from the side; a drift
  reads as yellow.
- The flowers on stems above the grass (willowherb, wild carrot, ragwort, hawkbit)
  keep 45 cm clear of stones and buildings: their heads would otherwise stand over the
  rock.
- Petals, heads and bracts pass sunlight without deepening their hue. The engine
  multiplies light through a strip by its albedo again, which deepens a blade's green
  as it should but would turn a backlit yellow petal orange-red.

Beyond the tufts:

- The far meadow's "flowers" family is baked from all twelve flowering variants. Near
  the camera, where the tufts show every petal and the ground between them is seen, it
  gives way to plain meadow (the bake mixes every flower, so it would put blurred
  poppies under a drift of ragwort), fading back in from 12 m to 28 m.
- `GrassField.family_image` also writes a **bloom map**: each 2 m texel's mean flower
  colour, and the share of its tufts in flower.
- As the tufts thin out (their `VANISH_BAND`, passed to the ground as `tuft_vanish`),
  the ground shader (Forward+) draws only drifts, not single sprigs, and
  only where the meadow grows (not on the hills beyond). One fleck of colour falls in
  each 11 cm cell that holds a flower. Where pixels grow larger than the flecks, they
  blend into a faint tint (at most 16%) that keeps the petals' own hue, rather than
  averaging red and green to brown. The tint fades out from 70 m to 160 m, so the
  overview reads as plain summer meadow.

## Buildings and footpaths

Grass grows to within a quarter metre of a building: `terrain_layer.gd` paints each
footprint, grown by `GRASS_CLEARANCE`, into a clearing mask at four texels a metre, and
the tuft shader drops tufts on it. Doors, entries and work spots keep their grass; the
settlers wear it away themselves.

Settlers wear paths by walking (`WorldState.tread`, called from `settler_movement.gd` for
each step). Wear is a byte per half-metre square over the whole map (`foot_traffic`,
700 × 500 squares), saved compressed with the settlement.

- Footfalls stray up to 0.35 m either side of the route, differently per settler, so a
  much-used way becomes a soft path rather than a line along the tile grid.
- A square gains at most `HOURLY_WEAR` an hour, and trips under `SHORT_TRIP` (3 m, the
  shuffles about a queue or a door) and side-steps around others wear nothing, so a
  crowd does not grind a bare pad in an afternoon.
- Worn ground grows back 7% a day (`TRAFFIC_RECOVERY`); a single passage fades within
  a month.
- The view redraws wear at most once a game hour (`foot_traffic_revision`).

What wear looks like:

- Light wear flattens and yellows the tufts.
- Past about 0.4 the ground (Forward+ only; Compatibility has no sampler left) shows a
  narrow tread of warm brown earth. It has a ragged edge, frayed over a hand's breadth,
  and is lighter where most compacted.
- Tufts within about 0.2 m of the tread thin out, lowest ranks first. Those left at its
  edge lean out over it.
- Levelling a site regrows the tufts over it at the new ground height
  (`grass_batch.gd` `refresh_area`).

`tests/foot_traffic_test.gd` covers this.

## Cost

Forward+, Apple M5 Pro, 3600 × 2025, medians of the fastest samples of eight
interleaved rounds with the grass shown and hidden, both versions measured back to back
with compiled pipelines under the same background load (`tests/grass_look_capture.gd`,
`GRASS_LOOK_TIMING=1`):

| View | Old grass | Tufts to 30 m | Tufts to 56 m (now) |
|---|---:|---:|---:|
| Close meadow (14 m) | +3.7 ms | +13.3 ms | +24.2 ms* |
| Low close view | +5.6 ms | +12.6 ms | |
| Mid (35 m) | +8.0 ms | +0.8 ms | +3.3 ms |
| Camp (40 m) | | +0.1 ms | +2.8 ms |
| Western cascade, low | | +3.2 ms | +6.0 ms |
| Strategy (90 m, the opening camera) | +7.3 ms | 0 | 0 |
| Overview (180 m) | +6.8 ms | 0 | 0 |

\* The last two columns were measured back to back in one later run, in which the close
view costs +23.6 ms for tufts to 30 m. The GPU was more loaded by other programs than
in the first measurement, so compare within a column pair, not across runs. Reaching
56 m costs about 2.5 ms in the mid views.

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
