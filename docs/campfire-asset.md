# Campfire: stone ring and five-frame flame loop

The campfire now has twelve irregular stones, crossed charred logs, cut log
ends, an ash bed and small charcoal fragments. Five distinct 3D flame meshes
loop in sequence; this is not the old stretching-box animation.

## Animation

`scripts/campfire_model.gd` renders one flame MeshInstance3D and swaps its shared
mesh every **0.12 real seconds**: frames 0, 1, 2, 3, 4, then 0 again (**0.6s**).
The clock is visual real time, independent of simulation acceleration, including
while the game clock is paused. Building IDs offset phases so multiple fires do
not all flicker together. Large frame deltas use modulo instead of catch-up loops.

The frames contain tapered, bending tongues, lighter inner flames and embers.
`shaders/campfire_flame.gdshader` uses vertex colour/alpha, additive blending and
softened grazing-angle edges. It has no texture lookups, depth writes or shadows.
No flame bitmap atlas, particles or transparent sorting between five separate
frame nodes is needed. Ember glow is included in the active flame surface.

The existing single non-shadowed OmniLight is retained (5m range, baseline
energy 1.3), with restrained frame-matched intensity changes. The light origin
is 0.85m above ground. No additional lights or shadow maps are created.

A VisibleOnScreenNotifier3D stops animation callbacks outside the camera view.
Disabling, destroying or rendering an unusable campfire hides its flames/light
and stops animation; the cold logs, stones and ash remain visible where the
building itself remains visible. Re-enabling resumes the loop.

## Budgets and compatibility

| Part | Triangles | Surfaces |
| --- | ---: | ---: |
| Base near, 0–30m | 2,332 | 3 |
| Base medium, 30–75m | 804 | 3 |
| Base far, 75m onward | 424 | 3 |
| One active flame frame | 648 | 1 |

Static LODs have 2m hysteresis and no crossfade. Four draw surfaces total while
burning, three while cold. Shared existing rock/wood textures retain mipmaps.
The building remains inside its existing 2×2m footprint; flame height stays
under 1.5m, below adult settler height.

Five-metre warmth radius, worker-free operation, current fuel behaviour,
construction cost/duration, placement, saves and player settings are unchanged.
Construction still shows the existing scaffold, without an active campfire.

## Source and regeneration

- Runtime: `assets/buildings/campfire/campfire.glb`.
- Editable: `art_source/campfire/campfire.blend`, with separate static LOD and
  flame-frame collections. Near geometry and frame zero are shown by default.
- Metrics: `art_source/campfire/campfire_metrics.json`.
- Builder: `tools/blender/campfire_builder.py`, using the shared Carbon and
  Capital primitive toolkit (override its path using `--kit`).

```sh
Blender --background --factory-startup --python tools/blender/campfire_builder.py -- --output /private/tmp/rebirth-campfire --project "$PWD"
```

Copy the generated GLB into its runtime directory and the `.blend`/metrics into
the source directory. `.gdignore` prevents source-only review lights importing
into the game. Blender's source emission preview is not the Godot additive shader.

## Verification

- `tests/campfire_asset_test.gd`: 69 checks; five distinct shared frames, bounded
  geometry, textures, light count, loop order/wrap, disable/resume and warmth.
- `tests/campfire_render_test.gd`: 30 checks; rendered LOD boundaries, live
  traversal of all five frames, off-screen suspension, disabled state and
  construction completion; captures individual frames plus day/night views.
- `tests/construction_test.gd`: 204 checks passed.

Rendered previews use `/private/tmp/rebirth-campfire/` (create first) and a
disposable Balanced-daylight scene, without changing saved graphics settings.
