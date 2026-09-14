# Communal tent

The tent now uses a Blender-authored, PBR 3D model instead of a prism and painted doorway. Its ridge sags between the end supports, the roof panels droop, the entrance is open with tied-back pleated flaps, and the model includes internal wooden braces, guy ropes, pegs, tensioners, raised seams, double stitching, a groundsheet and sleeping mats.

The olive woven-plastic surface uses 1024px colour, normal and roughness maps. Fine weave stays in mipmapped textures; panel sag and larger folds are geometry, so lighting and shadows respond to the shape. No runtime cloth simulation, per-frame GDScript update, alpha blending or new lights are needed.

## Files

- `assets/buildings/tent/communal_tent.glb`: runtime mesh, three LODs sharing materials and embedded textures.
- `scripts/tent_factory.gd`: engine-managed distance visibility, with 2m hysteresis and no transparent cross-fade.
- `art_source/tent/communal_tent.blend`: editable parts, packed textures, review cameras and lights. `.gdignore` prevents automatic Blender importing.
- `tools/blender/tent_builder.py`: reproducible builder. Uses the owner's shared `sprite_kit.py` box/cylinder/mesh helpers, following the Claude building skill's validation workflow; the requested realistic 3D style replaces its sprite/ink styling.

| Camera distance | Triangles | Material surfaces |
| --- | ---: | ---: |
| Under 45m | 23,708 | 8 |
| 45–110m | 4,910 | 7 |
| Beyond 110m | 2,248 | 6 |

Only one LOD is rendered at a time. All LOD meshes remain loaded; textures are shared. Shadow casting uses the same active mesh, double-sided for thin fabric. The original 12m × 8m footprint, entry tiles, rotation, sleep capacity and gameplay are unchanged; the pick collider extends to 4.3m to cover the new ridge.

## Rebuild and check

Run in a fresh Blender process (not in a working artist scene):

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
  --python tools/blender/tent_builder.py -- \
  --kit '/Users/crisu/Price of Everything/blender-assets/sprite_kit.py' \
  --output /private/tmp/rebirth-tent-rebuild
```

The kit path can be overridden on other machines; it is a build-time dependency only. The output includes the combined GLB, individual LOD exports, packed source scene, metrics and three review images. Copy the combined GLB into the runtime asset folder and the source into `art_source/tent`, then let Godot reimport. Do not replace the shared kit's original scene.

Checks: `tests/tent_asset_test.gd` validates mesh budgets, footprint, materials, texture sharing, mipmaps and LOD ranges. `tests/tent_render_test.gd` captures close, entrance, medium, far, night, rotated and selected views in the actual game and checks sleeping/selection integration. `tests/site_access_test.gd` covers the existing 20-person sleeping and wake-up behaviour.

Verified in Godot 4.6.2 Compatibility on Apple M5 Pro: 58 asset checks, 83 access/sleep checks and the graphical integration test pass. An isolated rendered tent uses 8/7/6 material draw calls for near/medium/far; 16 camera positions crossing both thresholds in both directions confirm no missing or overlapping LOD. These are geometry/draw-call measurements, not a claim of an unchanged whole-game frame rate.
