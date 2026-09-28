# River water look and Water quality

Graphics → **Water quality** chooses how rivers and the pond are drawn:

- **High** (the default, `shaders/river_hq.gdshader`): clear water over the real
  riverbed, read from a copy of the frame, with refraction, caustics, reflections of
  the banks and trees, spray over the rapids and mist on the water.
- **Medium** (`shaders/river_mid.gdshader`): the same surface, currents, foam,
  whitewater and optics without copying the frame. The water is a translucent layer
  blended over the real bed; its depth comes from the water field and the shore
  profile, the bed is shifted toward the water's colour using the riverbed texture as
  an estimate, and reflections show the sky only. No refraction, caustics, spray or
  mist. Its mean water colour is within 3.2 ΔE of High on Forward+ (5.3 at the low
  reflection view, where High reflects the banks); on Compatibility, which cannot
  subtract in its 8-bit blend, it is a little greyer (about 7).
- **Standard** (`shaders/river.gdshader`): the original opaque water. On Forward+ it
  draws its own fill and sky reflection instead of the engine's sky light, which had
  turned it cyan; see [renderer-look-match.md](renderer-look-match.md).

The choice is saved in `user://graphics.cfg` under `[water] quality`, next to the
shadow and lighting preferences, and follows the same staged Apply/Back behaviour.
Old configuration files without a water entry get High.

Graphics also has **Anti-aliasing** (MSAA 2×, the previous default; TAA; FXAA; off)
and **Render scale** (native, or FSR 2 at 77, 67 or 50 %), saved under `[display]`.
TAA and FSR 2 need Forward+; Compatibility keeps MSAA and scales bilinearly. Below
native scale FSR 2 does the anti-aliasing itself.

All qualities draw the same water surface, shore mask and currents. The surface is a
mesh over the wet cells of the water field (`scripts/water_field.gd`, contract in
[water-field.md](water-field.md)), which holds the level, depth and current of every
2 m cell of the landscape; near the camera the obstacle-aware current field
(`river_details.gd`) refines the current. Nothing here changes water tiles,
navigation, drinking, fishing or power; it is presentation only.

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

`shaders/ground.gdshader` adds a submerged gravel, cobble and algae bed below the
local water surface, read from the water field. Standard's opaque water hides it
completely.

Reflections follow the day: `lighting_controller.gd` increments a revision whenever
it recomputes, and `world_view.gd` then calls `water_look.gd` to copy the sky
colours and daylight into the water material.

## Channel shape, banks and bed

The channel shape, banks and stones apply at both qualities.

- **Width.** The floodplain river is 3 to 7 tiles (6 to 14 m) wide
  (`scripts/river_course.gd`). Its east bank keeps the original course and the west
  bank moves: wide where the channel swings west into its outer bank, narrow at the
  opposite bends, and exactly four tiles around the starting bridge and the river
  fishing site, so both stay where they were. Bridges flex to the water they cross,
  2 to 10 m (1 to 5 tiles), with dry bank under both ends of the deck
  (`scripts/bridge_layout.gd`): 93 of the 125 rows offer a crossing, 22 of them at
  6 m, 32 at 8 m and 39 at 10 m. Rows wider than 10 m have none. The deck ends
  one tile onto the bank at each side, and a bank corner may reach under either
  end, never the middle. Graded bridges (wood, stone, metal, concrete) with their
  own spans and loads come later. No row sticks out past both neighbours, so
  the banks have no one-tile notches. Where the wider channel covers a woodland spot
  on the west bank, that tree moves to the nearest free spot west of it; every other
  resource keeps its tile and id. The current runs slower through wide reaches and
  faster through narrows, and the bank-side boulder bars and driftwood scale with
  the channel. The submerged riverbed
shading runs only with High; Standard's opaque water would hide it, so the ground
shader skips it (`riverbed_detail`, set by `water_look.gd`).

- **Pools, riffles and bars.** `terrain_layer.gd` smooths the river centreline from
  the water tiles and takes its curvature. Bends get pools with the deepest line
  toward the outer bank; elsewhere the deepest line wanders across the channel, and
  pools come irregularly rather than on a regular beat. Pools differ in depth, whole
  reaches run deeper or shallower than their neighbours, scour holes a few metres
  across sink up to 0.9 m further, and gravel bars and point bars rise to a few
  centimetres under the surface. The water runs 0.1 to about 2.7 m deep. Only the
  channel core (wetness above 0.66) moves. The current field slows in pools and adds
  chop over riffles and bars, so whitewater follows the shallows.
- **Uneven banks.** Noise moves the waterline in and out over a 12 m scale, gravel
  point bars build out from the inside of bends, outer bends cut steeper banks, and
  the bank lip gets small dips (at most 6 cm, inside the navigation tolerance).
  Turf stops at a varying distance from the water. The bank strip widens and
  narrows, gravel spills onto it in patches, and a darker splash line runs just
  above the water.
- **Riverbed.** `tools/bake_water_textures.py` bakes a 512 px pebble material
  (`assets/terrain/riverbed_*`): black basalt, charcoal, slate, brown, rust,
  sandstone, quartz and greenish stones from gravel to fist size, in a dirt and sand
  matrix. The ground shader lays it out by the water field's current and depth:
  bare bedrock slabs split by joints where it scours hardest (the western rapids),
  cobbles in fast water, gravel sorted into patches and streaks along the flow,
  sand rippled across the current where it slackens, and silt and dark organic mud
  in still water and deep pools. Stones come at three sizes; up close each is
  sampled with offsets that change every few metres (`untiled()`), so the texture
  never visibly repeats. Their colour drifts between warm brown, grey and near-black
  patches, shallow fast bars are scrubbed pale, and slower water stains stones dark
  with algae. Deep pools hide the bed through absorption and scattering. The bed
  costs 0.7 to 1.5 ms more than before at 3600 × 2025 on the M5 Pro (about a
  quarter of that at 1080p), and nothing on Standard.
- **Stones.** Bank pebbles are skewed toward small sizes and tinted per instance from
  the same palette (`shaders/bank_stone.gdshader`), darker and glossier near the
  water. Extra clusters sit half-buried along the waterline and in the shallows.
  Boulders over deep pools extend down to the bed.

Apart from the width, water tiles, navigation, bridge and building placement,
drinking banks and dry walking heights follow the same rules; `landscape_test`,
`hills_test`, `river_detail_test` and `decoration_test` cover those invariants.

## Rapids, spray, mist and plants

- **Whitewater.** Where the water field reports fast, tumbling water (the western
  river's rapids), both water shaders draw standing waves that stay put across the
  current, broken and unevenly spaced, with aerated streaks racing along it and
  darker, milky water in the troughs. Slow water, even around rocks, keeps the
  ordinary contact and wake foam. Standard caps the ripple steepness on rapids so its
  opaque surface does not mirror the sky there. A rapid with a quarter-metre patch
  (the exit cascade so far) draws its own shape and whitewater instead; see
  [water-system.md](water-system.md).
- **Spray and mist** (`scripts/river_spray.gd`). Each rapid throws up small droplets
  that fall back within a second and trails a thin veil of mist downstream. GPU
  particles with fixed seeds, lit by the scene; High water only.
- **Mist on the water** (`scripts/river_mist.gd`, `shaders/river_mist.gdshader`). A
  sheet of drifting billows a little above both rivers and the pond, following the
  western river's slope: thick from first light until about 7:00, gone by 9:00, a faint
  veil at night. It thins over the banks and fades where it meets them. High only.
- **Reeds and lily pads** (`scripts/river_plants.gd`, `shaders/river_plants.gdshader`).
  Reed stands with cattails grow at the waterline of still water: the pond, the
  floodplain river's wide reaches and the inside of its bends. Lily rafts, some in
  flower, float on still water 0.3 to 1.2 m deep. Never on the fast western river;
  buildings clear them. Each candidate has its own random seed, so a moved shoreline
  changes only the plants along it.
- **Pool boulders.** A few boulders rest on the bed of the deeper pools, visible
  through High water.

## Silt, pollution and wet ground from the water field

The water field's quality arrays drive local optics, so a water simulation can show
what it computes: `sediment` blends a cell toward the silty preset (absorption,
scattering, colour), `pollutant` toward the polluted preset and its yellowed foam,
and `wet_memory` keeps banks and grass dark and glossy up to 2.5 m above the water
while they dry. The stand-in leaves them at zero. Preview them with
`RIVER_LOOK_FIELD="sediment=0.9"` (or `pollutant`, `wet_memory`) in
`tests/river_look_capture.gd`.

## Optical presets

`scripts/water_look.gd` holds named parameter sets (`PRESETS`): temperate (the
default), clear, silty and polluted. They only change shader inputs, so a future
water simulation can drive the same inputs from sediment and pollutant fields.
Silty is dusty grey-beige rather than brown: silt plumes are streaked along the
channel, sampled in channel coordinates (distance from the centreline, and z) so
they follow the bends, with clearer lanes between them and murkier water along
the banks.

## Textures

`tools/bake_water_textures.py` bakes three seamless, project-owned 512 px
textures into `assets/water/`: ripple normals from a band-limited wave spectrum,
bubble-cluster foam, and photon-mapped caustics. They import with full mip chains
and lossless compression, and load only when High is in use.

```sh
python3 tools/bake_water_textures.py
godot --headless --path . --editor --import --quit
```

## Compatibility's texture budget

Compatibility gives a material about 13 texture units after its own shadow and
reflection units; a shader that declares more fails silently and draws dark grey.
The ground shader uses exactly 13 there, so its wet-memory input is Forward+ only.
`tests/water_effects_test.gd` checks the water, ground and meadow shaders against the
budget.

## Captures and profiling

`tests/river_look_capture.gd` renders fixed review cameras (boulders, close,
bridge, low angle, pond, overview) at a fixed water clock. Environment variables
select the quality, a preset, the hour, extra motion frames and experimental
shaders, and can place finished buildings first (`RIVER_LOOK_PLACE`, used for the
`spans` and `flatten` views); see the header of the script. Pass
`--rendering-method gl_compatibility` to capture the fallback renderer.

```sh
RIVER_LOOK_QUALITY=high RIVER_LOOK_OUT=high godot --path . --script res://tests/river_look_capture.gd
RIVER_LOOK_QUALITY=standard RIVER_LOOK_OUT=standard godot --path . --script res://tests/river_look_capture.gd
RIVER_LOOK_PLACE="bridge@28,20;bridge@25,33;bridge@21,41" RIVER_LOOK_VIEWS=spans RIVER_LOOK_OUT=spans \
  godot --path . --script res://tests/river_look_capture.gd
```

`tests/water_quality_bench.gd` profiles the qualities with everything else held
equal: one process, one paused scene, default graphics settings, the same cameras
and water clock. Variants alternate every round, forward then reversed, so
background load and thermal drift land on every variant equally. It also measures a
no-water baseline, High without reflections, High without spray and mist, High
without reeds and lily pads, and a transparency-only probe that isolates the fixed
cost of any refractive water (the transparent pass plus the depth and colour
copies). 3D render scales stand in for smaller screens.

```sh
WATER_BENCH_JSON=/tmp/water-bench.json godot --path . --script res://tests/water_quality_bench.gd
```

Per-viewport GPU timestamps read as zero on the Apple M5 Pro test machine on both
renderers, so the bench reports wall-clock frame intervals and the viewport's CPU
render time. Frame time only shows GPU work when the GPU is the bottleneck, so a
second mode holds each variant at a capped frame rate while
`tools/gpu_utilization_sampler.py` records the GPU's own utilisation counter:

```sh
python3 tools/gpu_utilization_sampler.py /tmp/gpu.jsonl /tmp/gpu.stop &
WATER_BENCH_MODE=utilization godot --path . --script res://tests/water_quality_bench.gd > /tmp/util.log
touch /tmp/gpu.stop
```

### Measured cost

Forward+ on the Apple M5 Pro, 28 September 2026: medians of four interleaved rounds
in five views (close, bridge, pond, overview, western rapids), 3600 × 2025 (7.3 MP)
and half scale (1.8 MP, about 1080p).

| Against | 7.3 MP | 1.8 MP |
|---|---:|---:|
| Standard − no water | +0.9 ms | +0.0 ms |
| Medium − Standard | +1.7 ms | +1.1 ms |
| High − Standard | +7.5 ms | +2.8 ms |
| High: copying the frame (probe − no water) | +2.9 ms | +0.7 ms |
| High: screen-space reflections | +3.0 ms | +0.9 ms |
| High: spray and mist | +0.7 ms | +0.2 ms |
| Reeds and lily pads (every quality) | within noise | within noise |

The rapids view is the most expensive for High (+12.1 ms at 7.3 MP, with 2.3 ms of
spray), the overview the cheapest (+3.7 ms). Medium removes about three quarters of
High's extra cost. On Compatibility (27 September 2026) Standard cost the same as no
water and High +2.9 ms at 7.3 MP; see the review report. Rerun the bench on other
hardware before choosing defaults there.
