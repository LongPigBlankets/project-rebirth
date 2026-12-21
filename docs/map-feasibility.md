# Project Rebirth | 10 × 20 km feasibility

This original sizing study used a western sea. The playable map now has its sea along the 10 km northern edge. See [Expanded world](expanded-world.md) for the implemented terrain, navigation, controls and rendering checks.

**Proceed with a streamed map and a short stretch of working coast first.** Keep the existing Valley and Southwest at their saved coordinates. The most expensive change is how the simulation finds routes and publishes world state. The mountain shape is inexpensive. Swash and Cloud Lab both need native Godot rendering work.

This assessment uses the map and weather code from main at `88e9d65`, and Godot 4.6.2. The probe ran headless. The probe leaves the game and its saves unchanged. All timing and memory measurements below concern CPU-side work. GPU frame time and visual quality with either port remain unverified.

## World layout

I assumed 10 km east–west, 20 km north–south, with the sea included in the 200 km² rectangle. West is negative X. For the example, world X runs from −5,000 to +5,000 m and Z from −10,000 to +10,000 m. The shoreline averages about 500 m inside the west boundary and water continues offshore visually. These are layout choices. The sea width can change independently of the mountain generator.

* **North, east and south.** Add three sine waves with independent phases per edge to a 125 m mean width. Amplitudes of 46, 21 and 8 m guarantee widths between 50 and 200 m. Example wavelengths are 1,720, 673 and 229 m. Evaluate in world metres, with the same seed on both sides of every chunk boundary.
* **Corners and coast.** Rise smoothly from the inner foot to the edge. Use the strongest of the three edge weights to avoid doubling the height at corners. Fade relief to sea level over the last 350 m toward the west coast. That leaves an open western shore between two headlands. The probe models a horizontal footprint and a normalized rise. Peak height is an independent art and traversal decision.
* **Playable relief.** One terrain sampler must feed terrain meshes, pathfinding, camera height, cursor picking, building placement and water depth. Today's [outside hills](https://github.com/LongPigBlankets/project-rebirth/blob/88e9d65778064bd758c4a55f1f433ca423d5fb1f/scripts/terrain_layer.gd#L220) are visual. [Walking](https://github.com/LongPigBlankets/project-rebirth/blob/88e9d65778064bd758c4a55f1f433ca423d5fb1f/scripts/terrain_elevation.gd#L104) permits only 0.5 m of height change per 2 m step. A continuous 50 m climb can therefore fit at most 12.5 m of rise along a straight walkable gradient. Steeper mountains need passes or explicitly blocked slopes. The [save decoder](https://github.com/LongPigBlankets/project-rebirth/blob/88e9d65778064bd758c4a55f1f433ca423d5fb1f/scripts/terrain_elevation.gd#L116) clamps heights to 0–32 m and discards zeroes. Store generated terrain by seed and version, with explicit edits including flattening to zero. Preserve the existing authored core and migrate its wear and elevation records.

## Why the current world cannot be enlarged in place

The [catalogue](https://github.com/LongPigBlankets/project-rebirth/blob/88e9d65778064bd758c4a55f1f433ca423d5fb1f/data/catalog/map_features.json) encloses 255 × 335 tiles, or 510 × 670 m. [Two cutouts](https://github.com/LongPigBlankets/project-rebirth/blob/88e9d65778064bd758c4a55f1f433ca423d5fb1f/scripts/data/definitions.gd#L163) leave 49,175 on-map cells including water and obstacles. At 2 m per tile the new bounds hold 5,000 × 10,000 cells. That is 585 times the current bounding area and about 1,017 times the current footprint before subtracting the new sea and slopes.

The probe constructed the real [terrain navigation](https://github.com/LongPigBlankets/project-rebirth/blob/88e9d65778064bd758c4a55f1f433ca423d5fb1f/scripts/terrain_navigation.gd#L60) grid and graph on nearly flat terrain with one half-metre step. Values are medians of three builds per size, using Godot static memory deltas. They exclude world content, path queries, rendering, and the [second navigation copy](https://github.com/LongPigBlankets/project-rebirth/blob/88e9d65778064bd758c4a55f1f433ca423d5fb1f/scripts/simulation_session.gd#L20) built for snapshots.

| Grid | Width × length | Build | Memory |
| --- | --- | ---: | ---: |
| 64 × 64 | 128 × 128 m | 30 ms | 2.96 MiB |
| 128 × 128 | 256 × 256 m | 122 ms | 11.88 MiB |
| 255 × 335 | 510 × 670 m | 661 ms | 70.81 MiB |
| 384 × 384 | 768 × 768 m | 1,159 ms | 103.41 MiB |

Observed cost was 735–869 bytes per point. Straight-line extrapolation to 50 million points gives **37–43 GB for one navigation structure, roughly 74–87 GB with the snapshot copy**. These are scale estimates in decimal GB. The probe never allocated the 50-million-point graph. Even the existing 128 m graph takes longer to build than a 60 Hz frame.

| System | Constraint and proposed change |
| --- | --- |
| Routes and simulation | Build a coarse graph of connected exits, roads, bridges and passes. Use local searches with implicit neighbours for active sectors. Keep settlements, travellers and deliveries active offscreen, with compact route progress for long journeys. Publish changed sectors to snapshots. Avoid rebuilding every grid on construction. |
| Terrain and camera | Start with 128 m chunks, prefetch adjacent sectors, and use coarser meshes for distant terrain. Keep 0.5 m detail near the player. Replace [camera clamps](https://github.com/LongPigBlankets/project-rebirth/blob/88e9d65778064bd758c4a55f1f433ca423d5fb1f/scripts/camera_controller.gd#L34) and use an overview for long jumps. The current far plane is 600 m. Distant peaks or an offshore horizon need their own coarse rendering if they should be visible further away. Test camera-relative coordinates at the corners. |
| Detail fields | Two 0.5 m [traffic arrays](https://github.com/LongPigBlankets/project-rebirth/blob/88e9d65778064bd758c4a55f1f433ca423d5fb1f/scripts/world_state.gd#L1044) would total 1.6 GB. The [water field](https://github.com/LongPigBlankets/project-rebirth/blob/88e9d65778064bd758c4a55f1f433ca423d5fb1f/scripts/water_field.gd#L6) would require another 1.6 GB just for its eight float arrays. Store terrain edits, wear, canopy and water only where needed. Pass the active origin and extent into ground, grass and canopy shaders. |
| Travel | [Base speeds](https://github.com/LongPigBlankets/project-rebirth/blob/88e9d65778064bd758c4a55f1f433ca423d5fb1f/scripts/data/settler_data.gd#L91) give 92.6 game hours on foot or 18.5 driving for 20 km, before stops, slopes or detours. A normal six-hour drink lasts 1.30 km on foot. Test vehicle routes and resupply. The existing [expedition design](https://github.com/LongPigBlankets/project-rebirth/blob/88e9d65778064bd758c4a55f1f433ca423d5fb1f/docs/design/expeditions-and-comms.md) already allows regional travel, mountain relays and offshore sites. |

## West sea using Zicore’s Swash

[Swash](https://github.com/Zicore/swash) uses three.js and WebGPU. The [reference domain](https://github.com/Zicore/swash/blob/339d120f44c268ef43c3d9b30b94b7cc63fcadc8/src/app/contracts.ts#L1-L15) is a 72 × 72 m simulation square with open water toward −Z. The [active simulation](https://github.com/Zicore/swash/blob/339d120f44c268ef43c3d9b30b94b7cc63fcadc8/src/sim/World.ts#L20-L45) combines long swell, three bands of FFT wind waves, shallow water and sand. The separate [SeaField solver](https://github.com/Zicore/swash/blob/339d120f44c268ef43c3d9b30b94b7cc63fcadc8/src/ocean/SeaField.ts#L1-L8) is identified as experimental in that revision.

1. Port swell direction, phase and short wind waves. Transform the reference offshore direction to west and use one world-space clock along the coast. Keep offshore water on a mesh with distance-based detail. Use [Godot compute shaders](https://docs.godotengine.org/en/4.6/tutorials/shaders/compute_shaders.html) for the Forward+ path, with simpler waves and foam for Compatibility.
2. Near a visible shore, drive a small shallow-water patch from the same swell. Port breaking foam, advancing and receding water and wet sand. Test scrolling or overlapping patches with retained state, edge damping and blending. At a distance use the same wave phase with cheaper surf. A full-length 20 km strip would take at least 278 adjacent reference squares even before overlap.
3. Keep the existing rivers, swamp, pond and bridge levels. Define fresh, brackish and salt water explicitly. [Drinking access](https://github.com/LongPigBlankets/project-rebirth/blob/88e9d65778064bd758c4a55f1f433ca423d5fb1f/scripts/water_access.gd#L8) follows connected water from specific rows, [pumps](https://github.com/LongPigBlankets/project-rebirth/blob/88e9d65778064bd758c4a55f1f433ca423d5fb1f/scripts/world_state.gd#L402) accept any nearby water tile, and [wheels](https://github.com/LongPigBlankets/project-rebirth/blob/88e9d65778064bd758c4a55f1f433ca423d5fb1f/scripts/power_network.gd#L11) infer flow from map edges. Prevent sea water from qualifying by accident and keep river classifications stable when old boundaries disappear. Use a stable shoreline for placement and walking. Keep momentary foam and run-up visual.

## Cloud Lab and the current weather

**The weather model can stay.** [Weather](https://github.com/LongPigBlankets/project-rebirth/blob/88e9d65778064bd758c4a55f1f433ca423d5fb1f/scripts/weather.gd) derives a common sky from elapsed game time and the saved seed. It has a five-day cover cycle, overnight transitions, a seeded weekly rain spell, a three-hour front and six hours of drying. This stays regional. Local storm cells would be a separate design change.

| Current input | Proposed use |
| --- | --- |
| Cover of 0%, 0%, 30%, 70%, 100% | Skip clear sky work. Use a world-space coverage field for scattered cumulus, broken stratocumulus, then a continuous overcast layer. The volume density control changes opacity and cannot guarantee a percentage of sky coverage alone. |
| Seed, wind, game hours | Generate repeatable formations, advect with the existing wind, and convert metres to the upstream kilometre scale. Use the same phase for shadows and reflections. Preserve pause, reload and 5× weather while fast-forward light holds at noon. |
| Sun, rain and wetness | Feed the existing sun into cloud lighting. Darken the deck during rain, preserve the existing rain sheets, fog and ground wetness. Keep ocean motion at a plausible visual speed. Treat stronger wind during rain as optional since the weather model has no storm wind speed. |

The [Cloud Lab renderer](https://github.com/lovisdotio/cloud-lab/blob/ca81df11147cdfc32b9a65cac83fc8c7dc6e5ba3/engine/README.md) returns a complete tone-mapped image. Port its seeded shapes, noise erosion, cached lighting and ray integration into Godot’s linear lighting workflow. Its [cache logic](https://github.com/lovisdotio/cloud-lab/blob/ca81df11147cdfc32b9a65cac83fc8c7dc6e5ba3/engine/index.mjs#L177-L226) rebuilds light with sun or density changes and discards history on camera changes. Budget those updates separately, interpolate lighting and reset history on jumps. Keep Godot’s existing exposure and colour treatment.

**Prioritize shadows and water reflections.** On level ground at 1920 × 1080, the top-centre ray points 27.7° below the horizon at startup and 1.92° below at minimum tilt. The [sky](https://github.com/LongPigBlankets/project-rebirth/blob/88e9d65778064bd758c4a55f1f433ca423d5fb1f/shaders/pristine_sky.gdshader#L17) currently assumes a fixed valley viewpoint. [High](https://github.com/LongPigBlankets/project-rebirth/blob/88e9d65778064bd758c4a55f1f433ca423d5fb1f/shaders/river_hq.gdshader#L105) and [Medium](https://github.com/LongPigBlankets/project-rebirth/blob/88e9d65778064bd758c4a55f1f433ca423d5fb1f/shaders/river_mid.gdshader#L93) water synthesize their own reflected clouds. Changing the sky alone leaves those reflections separate. Feed one low-resolution cloud transmittance map to terrain, buildings and water, and use a matching sky reflection. Use the real camera position and a [half-resolution sky pass](https://docs.godotengine.org/en/4.6/tutorials/shaders/shader_reference/sky_shader.html) for shots that show the horizon. Retain the existing lighter sky path.

Both codebases list the MIT license. Preserve their notices for adapted code and review [Swash asset credits](https://github.com/Zicore/swash/blob/339d120f44c268ef43c3d9b30b94b7cc63fcadc8/CREDITS.md) before bringing in any third-party art.

## First playable test

Use the full proposed coordinate range with the original core, one distant mountain pass and roughly 1 km of western coast at detailed resolution. Test a camera jump and a vehicle trip from the valley to the coast, then edit and reload ground across a chunk boundary. Check route continuity and memory as the camera moves away from active settlers. Verify sea exclusion from drinking, pumps and wheels. Measure GPU time separately for offshore waves, near surf, cloud shadows and reflected sky under clear, cloudy and rainy weather, including pause and 5×. Compare with the existing renderer on the same machine before expanding production coverage.

## Verification

From the imported game directory, run `REBIRTH_SIM=gdscript godot --headless --script tests/map_scale_probe.gd`. The [probe](../tests/map_scale_probe.gd) sampled eight seeds at one-metre intervals over the three edges. Widths ranged from 50.33 to 199.94 m. It also checked phase replay, shared edge samples, the western taper and eastern boundary. These are numerical checks. They do not validate mesh seams, collision or rendered visuals. Across four weather seeds and 35 days in quarter-hour steps, all 332 rainy samples out of 13,440 had full cover.

| Existing headless tests | Result on the checked-out game |
| --- | --- |
| `hills_test.gd` | 6,266 checks passed. |
| `river_hydraulics_test.gd` | 360 checks passed. |
| `sky_shading_test.gd` | 71 of 73 passed. The two canopy checks use texel (150, 90), while the current origin puts that tree at (310, 190). The 55 cloud, overlay and rain checks also passed in isolation. |
| `river_water_test.gd` | Two dry-land assertions and one communal-stock assertion failed. The test then called `work_tiles()` on a missing pump and was stopped. Replaying the fixture showed that placement requires five bricks and the fixture has none. Later assertions remain unverified. |
