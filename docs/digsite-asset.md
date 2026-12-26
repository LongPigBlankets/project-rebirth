# Digsite art

The existing `digsite` now uses an open timber excavation station. The separate
10×10m excavation patch, selectable plots and generated cut faces are unchanged.
There is no fake pit baked into the building model.

## Model

- Braced timber gantry on ground runners, joint straps and pins.
- Hand windlass, crank, overhead sheave, wound rope and an open lifting bucket.
- Empty single-wheel wooden barrow, mesh sorting tray on trestles, shovels,
  picks and spare shoring planks. These are decorative equipment, not inventory.
- Weathered timber shares the Workshop material and Storage's mipmapped colour,
  roughness and normal maps. No new bitmap textures or runtime lights.

`assets/buildings/digsite/rudimentary_digsite.glb` contains three merged meshes;
`scripts/digsite_factory.gd` configures shared materials and engine-managed LODs.

| Detail | Distance | Triangles | Surfaces |
| --- | --- | ---: | ---: |
| Near | 0–35m | 5,188 | 3 |
| Medium | 35–85m | 2,060 | 3 |
| Far | 85m onward | 1,036 | 3 |

Transitions use 2m hysteresis, without transparent crossfades or simultaneous
LODs. Rope curves are converted to meshes in Blender, not evaluated at runtime.
The model has no animations, particles or per-frame scripts.

The full model remains within the existing 4×4m footprint and 4m selection
collider. Six worker slots, 10-wood construction cost, 48-hour build time,
digging/mining recipes and excavation placement restrictions are unchanged.
Construction uses the existing scaffold and reveals the model on completion.
No save migration or settings changes are needed.

## Editable source

`art_source/digsite/rudimentary_digsite.blend` contains separate editable near,
medium and far collections, packed wood maps and a source-only review rig.
Its `.gdignore` prevents importing the source scene and its lights into Godot.

Rebuild with `tools/blender/digsite_builder.py`, using `--kit` if the shared
Carbon and Capital primitive toolkit is installed at a different location:

```sh
Blender --background --factory-startup --python tools/blender/digsite_builder.py -- --output /private/tmp/rebirth-digsite --project "$PWD"
```

Copy the GLB to its runtime asset directory; copy the `.blend` and metrics JSON
to the source directory. Godot imports the GLB normally.

## Verification

- `tests/digsite_asset_test.gd`: 46 checks; shared meshes/materials, bounded
  geometry, opaque surfaces, mipmaps, LOD ranges and absence of added lights.
- `tests/digsite_render_test.gd`: 33 checks; rendered LOD boundaries in both
  directions, four rotations, worker capacity, scaffolding and real UI plot
  selection with remaining ore and batched outlines.
- `tests/digsite_excavation_test.gd`: 138 checks; digging selected plots to 2m,
  1,920 ore per block, 24 an hour, physical output, deeper blocks, save/load and
  malformed-data handling. Uses a completed-building fixture so it tests digging
  independently of construction.

Rendered tests write front, back, excavation and distance previews to
`/private/tmp/rebirth-digsite/` (create it first), using Balanced daylight in a
disposable scene without changing the player's saved graphics settings.
