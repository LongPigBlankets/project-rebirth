# River water look and Water quality

Graphics → **Water quality** chooses how rivers and the pond are drawn. **High**
is the default. **Standard** restores the original opaque water
(`shaders/river.gdshader`) and uses less GPU time. The choice is saved in
`user://graphics.cfg` under `[water] quality`, next to the shadow and lighting
preferences, and follows the same staged Apply/Back behaviour. Old configuration
files without a water entry get High.

Both qualities draw the same water plane, shore mask and obstacle-aware current
field (`river_details.gd`). Nothing here changes water tiles, navigation, drinking,
fishing or power; it is presentation only.

## What High draws

`shaders/river_hq.gdshader` treats water as a transparent volume over the real,
carved riverbed instead of a painted lid.

- **Depth and refraction.** The water column comes from the depth buffer. The bed
  is read from the screen copy through a refracted offset, with a guard that
  rejects anything in front of the surface (banks, rocks, driftwood).
- **Absorption and silt.** Light is absorbed per channel and per metre (red first)
  and scattered by suspended silt. The volume is lit by sun and sky with shadows,
  so tree shade darkens the water where light is blocked.
- **Reflections.** Schlick Fresnel with water's F0 of 0.02 over a sky gradient that
  matches the environment's `ProceduralSkyMaterial`, plus soft clouds that exist
  only in reflections. A 28-step screen-space trace reflects banks, trees and the
  bridge; it falls to 10 steps with distance. Godot's built-in SSR is Forward+
  only; this trace lives in the water shader and runs on both renderers.
- **Glints.** A custom `light()` adds GGX sun and moon highlights that shadows remove.
- **Surface.** Baked ripple normals at two scales are advected in two phases by the
  current field, with per-area phase offsets (no global pulsing) and calm slicks
  between choppier patches. Roughness rises with pixel footprint, so distant water
  never turns into a mirror.
- **Caustics** are projected on the bed reconstructed from depth and multiplied by
  the lit bed, so they disappear in shade.
- **Foam** comes from contact depth at banks and rocks, obstacle turbulence and a
  short upstream trail, drawn with a bubble-cluster texture.

`shaders/ground.gdshader` adds a submerged gravel, cobble and algae bed below
−0.13 m. Standard's opaque water hides it completely.

Reflections follow the day: `lighting_controller.gd` increments a revision whenever
it recomputes, and `world_view.gd` then calls `water_look.gd` to copy the sky
colours and daylight into the water material.

## Optical presets

`scripts/water_look.gd` holds named parameter sets (`PRESETS`): temperate (the
default), clear and polluted. They only change shader inputs, so a future water
simulation can drive the same inputs from sediment and pollutant fields.

## Textures

`tools/bake_water_textures.py` bakes three seamless, project-owned 512 px
textures into `assets/water/`: ripple normals from a band-limited wave spectrum,
bubble-cluster foam, and photon-mapped caustics. They import with full mip chains
and lossless compression, and load only when High is in use.

```sh
python3 tools/bake_water_textures.py
godot --headless --path . --editor --import --quit
```

## Captures and profiling

`tests/river_look_capture.gd` renders fixed review cameras (boulders, close,
bridge, low angle, pond, overview) at a fixed water clock. Environment variables
select the quality, a preset, the hour, extra motion frames and experimental
shaders; see the header of the script.

```sh
RIVER_LOOK_QUALITY=high RIVER_LOOK_OUT=high godot --path . --script res://tests/river_look_capture.gd
RIVER_LOOK_QUALITY=standard RIVER_LOOK_OUT=standard godot --path . --script res://tests/river_look_capture.gd
```

`tests/water_quality_bench.gd` profiles the two qualities with everything else
held equal: one process, one paused scene, default graphics settings, the same
cameras and water clock. Variants alternate every round, forward then reversed,
so background load and thermal drift land on every variant equally. It also
measures a no-water baseline, High without reflections, and a transparency-only
probe that isolates the fixed cost of any refractive water (the transparent pass
plus the depth and colour copies). 3D render scales stand in for smaller screens.

```sh
WATER_BENCH_JSON=/tmp/water-bench.json godot --path . --script res://tests/water_quality_bench.gd
```

Per-viewport GPU timestamps read as zero on the Apple M5 Pro test machine on both
renderers, so the bench reports wall-clock frame intervals and the viewport's CPU
render time.
