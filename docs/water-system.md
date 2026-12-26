# How the water works

This is the technical tour of Rebirth's water: how the rivers, the pond and the
backswamp are shaped, measured and drawn, from the gameplay tiles to the pixels. Each
stage has its own detailed page; this one explains how they fit together.

The water is **presentation over fixed gameplay water**. The map generator decides
which tiles are water and at what level. Everything else (banks, beds, currents,
whitewater, spray, reflections) is derived from that and from a few pure shape
functions when the terrain is built. Nothing on the render side changes navigation,
drinking, fishing, bridges or power. A real water simulation can later replace the
derived state through one contract, the water field.

```mermaid
flowchart TD
  A["Map generator<br/>water tiles and levels"] --> C
  B["River shapes<br/>river_course.gd, north_swamp.gd"] --> A
  B --> C["Terrain<br/>heights, channel cut, capacity"]
  C --> D["Water field, 2 m cells<br/>level, depth, current, mixing, quality"]
  D --> E["Hydraulics<br/>continuity, piers, boulders"]
  E --> F["Surfaces<br/>1 m water mesh + quarter-metre rapid patch"]
  C --> G["Flow map, 0.39 m<br/>obstacle-aware current near the camera"]
  F --> H["Water shaders<br/>High, Medium, Standard"]
  G --> H
  D --> I["Ground bed, debris, spray, mist, plants"]
```

| Stage | Files | Detail |
|---|---|---|
| Gameplay water | `map_generator.gd`, `map_expansion.gd`, `world_state.gd`, `water_access.gd`, `power_network.gd` | [western-river.md](western-river.md) (rules) |
| River shapes | `river_course.gd`, `north_swamp.gd` | [western-river.md](western-river.md), [northern-strip.md](northern-strip.md) |
| Terrain | `terrain_elevation.gd`, `terrain_layer.gd`, `shaders/ground.gdshader` | [terrain-detail.md](terrain-detail.md), [river-banks.md](river-banks.md) |
| Water field and hydraulics | `water_field.gd`, `terrain_layer.gd` (`_build_water`) | [water-field.md](water-field.md) |
| Detailed rapid | `rapid_detail.gd` | [western-river.md](western-river.md#the-detailed-rapid) |
| Local current | `river_details.gd` | [terrain-detail.md](terrain-detail.md#obstacle-aware-currents-and-driftwood) |
| Water shaders | `shaders/river_hq.gdshader`, `river_mid.gdshader`, `river.gdshader`, `water_look.gd` | [river-water-look.md](river-water-look.md) |
| Effects | `river_spray.gd`, `river_mist.gd`, `river_plants.gd`, `shaders/river_debris.gdshader` | [river-water-look.md](river-water-look.md#rapids-spray-mist-and-plants) |
| Renderer | `project.godot`, `lighting_controller.gd` | [renderer-look-match.md](renderer-look-match.md) |

## 1. Gameplay water

The map generator marks water tiles (2 m) and records each one's surface level in
`world.water_surface`:

- **The floodplain river** runs north–south through the map, 3 to 7 tiles wide, at
  the floodplain level of −0.12 m everywhere. It is flat: its riffles and pools are
  depth, not level.
- **The pond** is a round basin east of the river at the same level.
- **The western river** runs down the annex (world x −100…0, z 100…200 m), 4 to 7
  tiles wide, with a level per tile row from its stepped profile (section 2).
- **The backswamp's pools** (`map_expansion.gd`) are water tiles in a hollow east of
  the northern bend; its boggy tiles refuse buildings.

Gameplay rules read only those tiles and levels: settlers drink from banks at most
0.75 m above the water, water wheels need a bank at most 0.6 m above flowing water,
wooden bridges span 2 to 10 m of floodplain water, and the concrete bridge over the
gorge is a fixed landmark (`world.fixed_bridges`).

## 2. River shapes

`river_course.gd` holds the rivers' shapes as pure functions of tile rows and world
positions, shared by the map generator (tiles), the terrain (banks, valleys) and the
water field (the rivers' continuations beyond the map, which are scenery).

**Floodplain river.** Each tile row has a span (`main_left`, `main_right`,
`main_width`) that swings with the meanders, widens into outer banks and narrows at
the opposite bends, and is exactly four tiles at the starting bridge. `main_centre`
is the same course without tile steps. Across the northern strip the river swings up
to 7 tiles west into a bend (`north_bend`) that cuts a 2 m terrace
(`north_cut_bank`).

**Western river.** `west_centre` and `west_half_width` give its course (±5 m around
x = −84 m, 9 to 13 m wide). Its level (`west_level`) falls 5.24 m across the annex in
steps: pools falling 0.25% and four drops of 1.1 to 1.4 m (`WEST_RAPIDS`), none under
`WEST_MIN_DROP` (0.5 m). North of the annex it climbs the same way, a drop in the
middle of every 20 to 28 m; south of it, it runs on at the floodplain level. The banks
stand on a separate, smooth valley profile (`west_valley_level`) plus a freeboard
that rises and falls every 15 to 30 m, never less than `WEST_LOW_BANK` (0.45 m) above
the water. So walking heights stay smooth while the water steps, and the gorge is
shallowest just above each drop. The same file places the beaches, the three coves,
the concrete bridge and its piers, and candidate dam sites.

**Backswamp.** `north_swamp.gd` defines its hollow (a 26 × 16 tile rectangle with an
elliptical reach), four pools, the boggy tiles and the low rim around them.

## 3. Terrain

Two height models serve two purposes:

- **Gameplay heights** (`terrain_elevation.gd`): half-metre steps at tile centres,
  used for walking, building and cliffs. Hills, the northern terrace, the backswamp
  rim, the annex upland (from `west_upland`), the coves' paths and the bridge
  approaches all live here.
- **Render heights** (`terrain_layer.gd`, `surface_height`): a half-metre grid over
  the map and the annex, drawn as 25 m chunks, plus a coarser ring of hills around
  them (refined to 1 m along both rivers). The render surface follows the gameplay
  heights on dry tiles and cuts the channels into them.

The link between them is the **wetness mask**: the filtered fraction of water at
every 2 m tile corner. It shapes where the bank slopes start, feeds the water shaders'
shore mask (which discards water fragments outside the water) and places plants.
Noise moves the waterline in and out a little (gravel bars, small bays) without
touching navigation tiles.

**Floodplain channel.** The bed drops away from the waterline with the wetness,
steeper on outer bends (`cut_bank`). `channel_depth_offset` then shapes the core:
pools at the bends with the deepest line toward the outer bank, pools of differing
depth between them, whole reaches deeper or shallower than their neighbours, scour
holes and gravel bars a few metres across, and point bars building out from the
inside of each bend. Bars stop a few centimetres under the water, pools at about
2.7 m.

**Western gorge** (`_west_channel`). Walls rise from the waterline to the upland:
sheer rock in places, elsewhere a shorter cliff stepped by ledges over an apron of
fallen rock. The bed follows the water level down: pools of differing depth along a
wandering deepest line, a plunge pool about a metre deeper below each drop, a
shallower tail before the next, and down each drop a smooth tongue between shallow
rock crossed by ribs. The bed steps with the water at each drop. Coves, beaches and
the bridge keep their banks clear.

**Capacity pass.** Before the terrain is drawn, every metre of both rivers is
measured on the bed as shaped above. Where a section is too small to carry its
discharge at a plausible speed (1.8 m/s in the western pools, up to 3.5 m/s at its
drops, 1.3 m/s in the floodplain river), the middle of the section is deepened by a
half-sine, so the banks do not move. This is what keeps water under the concrete
bridge.

## 4. The water field

`water_field.gd` is the state the renderer reads: a grid of 2 m cells over −160…360 m
on both axes (260 × 260), aligned with the map's tiles. Per cell it holds:

| Array | Meaning |
|---|---|
| `surface` | water surface height (m), or DRY |
| `depth` | water column above the bed (m) |
| `vel_x`, `vel_z` | current (m/s) |
| `turbulence` | 0–1 mixing: whitewater, chop, foam |
| `sediment`, `pollutant` | 0–1 optics: silty or polluted water |
| `wet_memory` | 0–1 how recently the ground was under water |

`upload()` packs them into two textures, `field_a` (half floats: surface, depth,
current) and `field_b` (bytes: turbulence, sediment, pollutant, wet memory). Before
uploading it **dilates** the surface: dry cells within three rings of water take
their wet neighbours' mean level, so the water mesh meets the banks level and the
depth buffer clips it against the terrain, instead of the surface dropping to DRY at
the edge. Other code reads the field through `level_at`, `level_near` and
`current_at`.

Today a **stand-in** fills the field when the terrain is built
(`terrain_layer.gd`, `_build_water`), in this order:

1. **Levels and depths.** Every visual water tile (gameplay water plus both rivers'
   continuations beyond the map) sets its cell: the level from gameplay, the depth
   from the terrain's bed, and a first current and mixing (`_stand_in_current`):
   along the channel, faster in its core; on the western river from the local fall
   of its surface.
2. **Backswamp.** Its pools get murky (sediment); its bog keeps wet memory.
3. **Continuity** (`_apply_continuity`). With no tributaries, a river passes the same
   discharge through every cross-section. In each 2 m row of cells the river carries
   its design discharge (8 m³/s western, 2.5 m³/s floodplain), shared across the row
   by depth^(2/3) as in Manning's equation:
   speed = Q · d^(2/3) / Σ(d^(5/3) · 2 m). Shallow, narrow water runs fast and deep
   pools run slowly; the direction stays the stand-in's. Mixing rises with the
   Froude number (v / √(g·d)) above about 0.75, as flow turns supercritical.
4. **Pier wakes.** Water heaps up on each pier's upstream nose, runs about 30%
   faster past its sides and leaves a whitewater wake with slack water behind.
5. **Boulders** are placed across each drop, clear of its tongue, and along the foot
   of the gorge walls; each stamps whitewater around and behind itself.
6. **Upload**, then the detailed rapid is baked (section 5).

Measured on the build (`tests/river_hydraulics_test.gd` checks it): the western river
carries 5.6 to 9.1 m³/s from the 5th to the 95th percentile of its sections, about
1 m/s through the pools, and keeps at least 0.58 m of water under the bridge.

A simulation replaces steps 1–5 by writing the same arrays and calling `upload()`;
[water-field.md](water-field.md) maps the Codex solver's output onto them.

## 5. Water surfaces

**The main mesh** (`_water_mesh`) is a lattice of 1 m quads over every wet cell and a
margin, kept only where every texel the shader's bilinear lookup can touch holds a
level. Its vertex shader lifts each vertex to the field's level, so a changing level
needs no mesh rebuild unless water reaches new cells.

**The detailed rapid** (`rapid_detail.gd`). A 2 m field can only tilt the surface
down a drop, which reads from above as a flat sheet with whitewater painted on. So a
rapid listed in `WEST_DETAILED` (the exit cascade at z 193 m, the test piece) gets a
quarter-metre surface of its own, baked in about 0.26 s:

- **Profile.** The pool draws down 14 cm to the brink over its last 2.5 m, then the
  face falls the rest as (fraction down the face)^1.8, steepening toward the foot.
- **Tongue.** Along the line of the deepest bed (`west_tongue_x`) the surface dips a
  further 7 cm at the lip, in a V that narrows from 2.6 to 1.1 m down the face.
- **Foot.** A 10 cm dip where the water lands, a 16 cm boil 1.5 m below it.
- **Standing waves** 2πv²/g apart (3.1 m at 2.2 m/s), up to 0.3 m crest to trough,
  bending back toward the banks and fading over 12 m.
- **Eddies** along both banks below the drop, a few centimetres low, their current
  turned back upstream.
- **Boulders.** On each boulder that stands out of the water the surface heaps up by
  a third of the speed head (0.35·v²/2g, 5 to 22 cm) on its upstream face, dips 9 cm
  behind it, and trails a V-shaped wake at 24° where the current is fast. A boulder
  within 35 cm below the surface pours over into a hole. The current splits round
  each one as in potential flow past a cylinder.
- **Whitewater** (aeration, 0–1) is tied to those shapes: on the face except in the
  tongue, which the water enters glassy; solid in a band 2 to 4 m long where the drop
  lands; on the first steep wave crests; round boulders; along the eddy lines.
- **Current.** Accelerating to 2 m/s at the lip, then keeping 60% of the energy of its
  fall down the face (up to 4 m/s), slowing through the band and easing into the pool.

The patch is a half-float texture (height, aeration, current x, current z) at 0.25 m
over a rectangle on whole metres, plus its own quarter-metre mesh; the main mesh
leaves that rectangle out. Every water shader blends the patch in over its outer
1.5 m (`detail_weight`), so at its edge both meshes read exactly the field's level and
meet without a crack. Seams stay closed because the field's bilinear level is linear
along each 1 m edge of the main mesh.

**The local current** (`river_details.gd`). Near the camera, the current on the main
map (the floodplain river and the pond) comes from a 512 × 512 flow map over its
200 m (0.39 m per texel),
baked once: flow along the channel, turned along the banks, with the field's speed
and chop. Rocks and driftwood are then stamped in: flow deflects round them, a wake
trails behind with two counter-rotating lee eddies, and whitewater rims the upstream
side. A building that clears an obstacle rebakes the map. The shaders blend from the
flow map to the field between 95 and 180 m from the camera.

## 6. The water shaders

**Quality** (Graphics → Water quality, saved in `user://graphics.cfg`). One
`ShaderMaterial` serves all water; `water_look.gd` swaps its shader:

| Quality | Shader | What it is |
|---|---|---|
| High (default) | `river_hq.gdshader` | A transparent volume over the real bed, read from a copy of the frame |
| Medium | `river_mid.gdshader` | The same surface as a translucent layer, without copying the frame |
| Standard | `river.gdshader` | The original opaque water |

All three share the surface: they discard fragments outside the shore mask, lift
vertices to the field (and the rapid patch), and read the same current, mixing and
quality from the field.

**Surface motion.** In High and Medium, baked ripple normals at two scales are advected
along the current in two phases 1.8 s long, with a per-area phase offset so the whole
river never pulses at once, plus calm slicks between choppier patches. Chop grows
with speed and mixing. Standard advects procedural waves the same way.

**Whitewater.** Away from the detailed rapid, fast, mixed water (turbulence × speed)
draws broken crests across the current and aerated streaks along it, and turns the
water milky. On the rapid patch, aeration comes from the patch: bubbly foam covers
more of the surface the more aerated the water, broken up by the advected foam
texture, and streaks trail downstream from aerated water (a four-tap look upstream
along the current), with clear water between. The patch's slope tilts the normal,
so the lip, face and waves catch the light.

**Foam** gathers at contact lines (banks, rocks, driftwood, from the depth buffer),
in obstacle wakes, and along a short trail downstream of them.

**High** adds optics: the water column from the depth buffer; the bed refracted
through the surface, with a guard against anything in front of it; per-channel
absorption and silt scattering; caustics on the reconstructed bed; a 28-step
screen-space reflection trace (10 with distance) over a sky gradient with soft
clouds; and GGX sun and moon glints in `light()`. It excludes the scene's ambient
light and adds its own skylight, so Forward+ and Compatibility light it alike.

**Medium** keeps High's surface, currents, foam and whitewater, but estimates the bed
from the field's depth and the riverbed texture, and reflects the sky only.
**Standard** is opaque; on Forward+ it draws its own fill and sky reflection instead
of the engine's, which would turn it cyan, and uses half the rapid patch's slope so
its shiny finish does not glare.

**Silt and pollution.** The field's sediment and pollutant blend each cell toward the
silty and polluted optics; `water_look.gd` also has named presets (temperate, clear,
silty, polluted).

**Contours** (debug view 6 in `river_hq.gdshader`) draw lines on the water surface
every 10 cm and 50 cm, a few pixels wide whatever the slope, to show its real shape:

```sh
RIVER_LOOK_PARAMS="debug_view=6" RIVER_LOOK_VIEWS=west-cascade-low RIVER_LOOK_OUT=contours \
  godot --path . --script res://tests/river_look_capture.gd
```

## 7. Around the water

- **Riverbed** (`ground.gdshader`). Below the local water surface (from the field) the
  bed follows the current: fast water keeps bare rock and cobbles clean, moderate
  water sorts gravel into patches and streaks, slack water drops sand, still water
  collects silt and dark mud, and the hardest scour shows bedrock split by joints.
  Only High and Medium show it. Above the water a splash line stays dark and glossy;
  the field's wet memory keeps recently flooded ground dark (Forward+ only); tall
  gorge faces show rock bedding.
- **Boulders and driftwood** (`river_debris.gdshader`) are dark and glossy below the
  local water level, drying over the 30 cm above it.
- **Spray and mist** (`river_spray.gd`, `river_mist.gd`, High only). Spray and a low
  veil rise where each drop lands; a sheet of mist lies 0.35 m above both rivers and
  the pond, following the field's level, thick at dawn and gone by 9:00.
- **Reeds and lily pads** (`river_plants.gd`) grow on still water: the pond, the
  floodplain river's wide reaches and inner bends, and the backswamp. Never on the
  western river.
- **Water wheels** place their froth and spray at the field's level.

## 8. Renderer

The project renders with **Forward+** on desktop (Metal on macOS, Vulkan or Direct3D
12 elsewhere), falling back to Compatibility on machines without those APIs
(`rendering_device/fallback_to_opengl3`). Mobile platforms use Compatibility, since
Forward+ does not run there. The lighting looks were approved on Compatibility, so
`lighting_controller.gd` corrects Forward+'s ambient, exposure and saturation to match
([renderer-look-match.md](renderer-look-match.md)). Compatibility gives a material
about 13 texture units; the water shaders use 11 (High), 10 (Medium) and 6 (Standard),
and `tests/water_effects_test.gd` checks the budget.

## 9. Cost

Forward+ on the Apple M5 Pro at 3600 × 2025 (7.3 MP), from
[river-water-look.md](river-water-look.md#measured-cost) and later measurements:

| Part | Frame time |
|---|---:|
| Standard water, against no water | +0.9 ms |
| Medium, against Standard | +1.7 ms |
| High, against Standard (copying the frame 2.9, reflections 3.0, spray and mist 0.7) | +7.5 ms |
| Current-driven riverbed in the ground shader | +0.7 to 1.5 ms |
| The detailed rapid patch | +0.1 to 0.25 ms |

At half resolution (1.8 MP) High costs +2.8 ms over Standard. Building the terrain,
water field and patch takes about 2.7 s at load, 0.26 s of it the rapid patch.

## 10. Tests and captures

| Test | Covers |
|---|---|
| `tests/river_hydraulics_test.gd` | Continuity, speed limits, the bridge channel's depth, pier wakes |
| `tests/map_rules_test.gd` | What holds for any river on any map: it runs through, falls in steps, can be drunk from, is drawn at its own level and is seen to flow; standing bridges, wheels, boggy ground |
| `tests/rapid_detail_test.gd` | The detailed rapid: its fall, glassy lip and tongue, white band, standing waves, boulders' pillows, gameplay levels left alone, the seam |
| `tests/water_effects_test.gd` | Spray, mist, reeds, lily pads, the shaders' field inputs and texture budget |
| `tests/landscape_test.gd` | How the ground is built, painted and planted |
| `tests/river_detail_render_test.gd` | Water visibly moving round the rocks and driftwood near the camera |

`tests/river_look_capture.gd` renders fixed review cameras at a fixed water clock;
environment variables choose the quality, lighting, hour, views, shader overrides,
field values and placed buildings (see its header). `tests/water_quality_bench.gd`
profiles the qualities with everything else held equal.

## 11. What comes next

- **Rapids.** Give the drops at 118 and 166 m the boulder-rapid patch and build the
  ledge model for 141 m; decide on a drop-off (3 m or nearer 2 m). The owner's
  references are in [concepts/rapids](concepts/rapids/README.md).
- **Simulation.** Couple the Codex surface-water solver through the water field; a
  changed discharge would rebake the rapid patches.
- **The 5 km map.** A dense 2 m grid does not scale to 5 × 5 km. The plan is sparse
  64 m field blocks only where water is, streamed terrain level of detail, features
  such as pools, drops and cascades placed by rule from each river's slope, and rapid
  patches in a sparse atlas baked near the camera.

## History

| Commit | What it did |
|---|---|
| `7de2e61` | High water: a transparent river volume over the real bed, on by default |
| `11b76e4` | Shaped channel and riverbed; revised silty preset |
| `402101d` | Forward+, keeping the approved looks |
| `8c303d1` | The landscape-wide water field drives all water rendering |
| `020d848` | The floodplain river varies between 3 and 7 tiles wide |
| `76bde3e` | The western river down the annex |
| `a2351e5` | Whitewater, spray, dawn mist, reeds and lily pads |
| `8c35e5a` | Medium water; Standard fixed on Forward+; anti-aliasing and render scale |
| `436fdc2`, `75e1c41` | Bridges of 2–10 m, levelled building sites, the concrete bridge and coves |
| `201dea1` | Varied gorge banks, depths and beds; the northern bend; the backswamp |
| `572477d` | Continuity and capacity; flow split at the piers |
| `539c9ff` | The western river in steps; the detailed exit cascade |
