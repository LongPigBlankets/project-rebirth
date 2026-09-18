# Worked example: Rudimentary Workshop and Workshop

## The ID trap

| Visible name | Game/save ID | GLB |
| --- | --- | --- |
| Rudimentary Workshop | `workshop` | `rudimentary_workshop.glb` |
| Workshop | `advanced_workshop` | `workshop.glb` |

`tools/blender/workshop_builder.py` generates **both tiers**. Its internal `kind == 'workshop'` means the improved visual, not the `workshop` game ID. `scripts/workshop_factory.gd` performs this mapping. Preserve it or old saves/build menus will display the wrong tier.

## How the shelter is assembled

Unlike the industrial helpers, this builder works directly in Blender Z-up coordinates. Entrance is Blender −Y, exported as Godot +Z. Both models keep an 8×8 m footprint and height below 4 m.

`box()` uses `Kit` primitives, adds grain-oriented UVs and seeded per-board vertex tint, and selectively bevels near geometry. `beam()` aligns a prism between two endpoints. `bench()` builds human-scale worktops (about 1.03 m high), legs, stretchers, vises and near-only tools. The asset is made of many separately named editable pieces but exports one merged mesh per LOD.

Both tiers share a single-pitch roof: slope 0.20, about 11.3°, dropping around 1.46 m from back to entrance. Uprights, eave beams and braces follow the same roof plane. Near roof geometry has reclaimed sheets, ribs, fasteners and edge details; far uses a simplified panel. A repeated roofing texture would not replace those important silhouette features at close view.

## What differentiates the tiers

The rudimentary version is an open timber repair shelter with brick footings, four benches, tool rack and hand-powered grinder.

The improved version keeps the same open silhouette but adds the left brick wall, better workstations, manual drill press, hand lathe, shelves, bins, stock and anvil. It also has a brick mini-kiln whose jambs, lintel and shoulders physically meet the metal extraction hood. A hollow four-plate sheet-metal flue rises through the roof with flashing, join bands and rain cap. Only the improved tier gets the hot grate. It is static emissive decoration—not a live fuel/temperature/ventilation mechanic.

To expose that kiln, the front-left bench was removed and the lathe moved inwards; the drill bench represents the fourth visible station. This changes the artwork, not the existing perimeter worker reservations. Do not invent interior pathfinding because the benches are detailed.

## Preventing walls through the roof

The improved wall's mortar core and individual running-bond bricks are clipped to the shared sloped roof line. Before export, the builder transforms every wall/post/brace vertex into world space and asserts it remains beneath the underside, including a small clearance. This is more reliable than estimating object bounding boxes or checking only the unrotated primitive height.

Use the same principle for additions: calculate roof height at the actual X/Y location and inspect transformed vertices. A deliberately penetrating chimney needs its own opening/flashing treatment and is not treated as a wall-clearance failure.

## Materials and LODs

The timber factory reuses the storage building's colour, normal and roughness maps with tint `(0.76, 0.735, 0.70)`, mipmaps and anisotropic filtering. GLBs do not carry an unnecessary duplicate timber texture set. The source `.blend` packs the texture maps for inspection. Simple rough PBR materials cover metal, brick and roofing. Near geometry gets detail; far geometry drops individual bricks and most equipment while retaining the structure and kiln identity.

| Model | Near triangles / surfaces | Medium | Far |
| --- | --- | --- | --- |
| Rudimentary | 10,560 / 4 | 1,332 / 4 | 648 / 3 |
| Improved | 17,790 / 5 | 4,446 / 5 | 960 / 5 |

LOD ranges are **0–45 / 45–110 / 110+ m**, with 2 m margins, not the industrial 40/100 m defaults. No animated props or per-frame scripts are attached to these shelters.

## Rebuild and verify

```sh
./tools/asset-build workshops --output .asset-image/builds/workshops-v1 --execute
```

After approval, runtime GLBs belong in `assets/buildings/workshops/`; `workshops.blend` and `workshop_metrics.json` belong in `art_source/workshops/`. Both versions have editable collections per LOD; the basic near collection is initially visible. The source includes a studio camera and lighting for review, excluded from GLB export.

After promotion/import:

```sh
"/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot" --headless --path "$PWD" --script res://tests/workshop_asset_test.gd
"/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot" --path "$PWD" --script res://tests/workshop_render_test.gd
```

Previews are written under `/private/tmp/rebirth-workshop-kiln/`. Inspect both tiers from entry, left wall and reverse side; verify LOD switching in both directions, construction scaffolding, rotation, original worker access, roof clearance and the connected kiln/hood/flue. Do not make the rudimentary tier inherit the improved chimney accidentally.

**Reuse this pattern for:** family-related building tiers, shelters and factories sharing a structural language while changing material/functional detail.
