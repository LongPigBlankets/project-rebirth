# Timber storage model

Storage now uses a Blender-authored, timber-framed storehouse in place of the
procedural roof/posts/crates. Its existing 6m × 6m footprint, +Z entrance, rotation,
capacity, material cost and construction timing are unchanged. Unfinished storage
still shows construction scaffolding; the detailed model appears on completion.

## Appearance and source

- Raised plank floor on timber sleepers, with a loading step.
- Sloped wooden-shingle roof, staggered courses, ridge caps and barge boards.
- Weatherboard walls, ventilating slats, structural braces and pegged joints.
- Open double loading doors, diagonal braces and reclaimed-metal hinges.
- Interior shelves, braced crates, coopered barrels and tied hessian sacks.
- Baked 1024px timber colour, roughness and normal maps, with per-board colour
  variation. These retain mipmaps and are shared between all three detail levels.

The contents are decorative props, not a representation of the current inventory.
No extra runtime lights, physics bodies or per-frame scripts are attached.

Editable source: `art_source/storage/timber_storage.blend`, with separate named
parts in `STORAGE_NEAR`, `STORAGE_MEDIUM` and `STORAGE_FAR`. Textures are packed.
The review camera, lights and ground are in the source file but not the game GLB.
The source directory is excluded from Godot import with `.gdignore`.

Runtime model: `assets/buildings/storage/timber_storage.glb`.
Factory and integration: `scripts/storage_factory.gd`, `scripts/world_view.gd`.

## Rendering budget

| Detail | Camera distance | Triangles | Material surfaces |
| --- | --- | ---: | ---: |
| Near | below 40m | 26,970 | 4 |
| Medium | 40–100m | 4,254 | 4 |
| Far | above 100m | 1,344 | 2 |

Each detail level is one merged mesh. Godot visibility ranges select one at a time
with 2m hysteresis, without transparent crossfade. Standard opaque materials and
ordinary shadow casting are used. This is an asset budget, not a whole-game FPS
benchmark. Godot can further reduce triangles with its imported mesh LODs.

The builder slope-cuts gable boards and checks every wall, eave beam, post and
knee-brace vertex against the roof underside at all three LODs. Centre-sampling
the roof height is insufficient for wider far-LOD boards and caused protrusions.

## Rebuild

Run in a fresh Blender process; do not reset another open modeling scene:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
  --python tools/blender/storage_builder.py -- \
  --kit '/Users/crisu/Price of Everything/blender-assets/sprite_kit.py' \
  --output /private/tmp/rebirth-storage-rebuild
```

The builder reuses the project's existing shared primitive Kit, creates procedural
PBR textures, exports one GLB with shared materials, saves the packed `.blend`,
writes `storage_metrics.json`, and renders overview/entrance review images.
Use `--skip-renders` for geometry-only rebuilds. Copy the GLB and source outputs
to their respective directories above and let Godot import the updated GLB.

## Verification

`tests/storage_asset_test.gd` checks imported PBR maps, mipmaps, vertex colour,
material sharing, triangle budgets, footprint, height and visibility settings.

`tests/storage_render_test.gd` checks that exactly one LOD renders while crossing
range boundaries in both directions, plus placement, four rotations, access
markers and construction-to-completed-model swapping. It saves in-game close,
entrance, medium, far and rotated captures under `/private/tmp/rebirth-storage-*`.
