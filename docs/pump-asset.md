# Wooden water pump

The pump's revised model is entirely timber (apart from decorative residual
water): plank casing, cleats, dowels, wooden pivot pins, twin levers, board-built
spout, trough, drain bung, service box and low timber apron. The previous metal
castings, flanges, bolts, lining, tap and brick piers have been removed.

The main timbers have faded light-blue paint. `shaders/painted_timber.gdshader`
reuses the Storage's mipmapped wood colour, roughness and normal textures; it
preserves grain without turning a brown texture into dark blue wood through
simple multiplication. Bare timber shares the Workshop's cached material.
There are no new bitmap textures, lights, particles or per-frame art scripts.

## Settler scale

The actual `WorldView._settler_rig` has a head top at 1.82m (hair at about 1.84m),
shoulders at 1.30m, arms about 0.64m long and stylised hands 0.18m wide.

- Pump grips lowered from 1.91m to **1.08m above ground** (0.85m above apron).
- Grip diameter **0.065m**, width **0.44m**; timber lever thickness **0.075m**.
- The assembled housing is under 1.65m, below an adult settler's head.
- Wooden drain bung replaces the former metal tap; its small grip is 0.16m.

The render test includes an unscaled game settler posed at a close operating
stance, verifying grip height and arm reach. This is an art scale reference,
not new hand IK, pump animation or a change to the simulation's tile-based
worker positions. Use this rig benchmark for future hand-operated assets.

## Runtime and editable source

Runtime: `assets/buildings/pump/hand_water_pump.glb`, configured by
`scripts/pump_factory.gd`. Editable source:
`art_source/pump/hand_water_pump.blend`, with packed wood maps and three separate
editable collections. `.gdignore` prevents source review lights being imported.

| LOD | Distance | Triangles | Surfaces |
| --- | --- | ---: | ---: |
| Near | 0–35m | 4,076 | 3 |
| Medium | 35–85m | 1,396 | 3 |
| Far | 85m onward | 620 | 3 |

Two-metre hysteresis, opaque materials and no crossfading or simultaneous LODs.
The trough water remains decorative, not usable inventory or a flowing stream.

Rebuild with the shared Carbon and Capital primitive toolkit; override its
location with `--kit` if required:

```sh
Blender --background --factory-startup --python tools/blender/pump_builder.py -- --output /private/tmp/rebirth-wooden-pump --project "$PWD"
```

Copy the GLB to the runtime directory and `.blend` plus metrics JSON to the
source directory. Godot imports the GLB normally.

This is an art revision: footprint (4×4m), two worker slots, water output,
near-water placement, construction costs/duration, saves and settings are
unchanged. Construction still costs 10 wood, 5 bricks and 5 scrap; the request
changed the model's visible materials, not the gameplay cost database.

## Verification

- `tests/pump_asset_test.gd`: 69 checks; only wood/paint/water materials,
  no metallic surfaces, shared mipmaps, smaller bounded LODs and geometry.
- `tests/pump_render_test.gd`: 34 checks; actual settler scale, single-LOD
  rendering, valid placement, rotation, worker access and scaffold completion.
- `tests/pump_production_test.gd`: eight checks; four physical water units per
  full base work cycle, at the entrance, requiring hauling into storage.

Previews are saved in `/private/tmp/rebirth-wooden-pump/` (create it first),
using a disposable Balanced-daylight scene. Player preferences are untouched.
