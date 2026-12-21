# Expanded world

The playable rectangle is 10 km east to west and 20 km north to south, including the sea. Press **C** to visit the beach, **M** for the eastern mountains and **Home** to return to camp. Hold **Shift** while panning for faster travel. Zoom ranges from 14 to 820 m. The camera can look toward the horizon. Use **Pristine** with Forward+ for the weather sky. The normal weather cycle starts with two clear days.

## Geography and saves

World X runs from −5,000 to +5,000 m and Z from −10,000 to +10,000 m. One tile spans two metres. The coastline averages 500 m inside the western boundary. North, east and south have independently phased sine waves. Their amplitudes sum to 75 m around a mean width of 125 m. At corners the stronger rise wins. The mountains taper to the beach over the final 350 m.

Geography version 1 uses fixed seed 24062026, independent of supply and weather seeds. The valley, its stockpile, buildings and deposits remain at their existing coordinates. The old northwest and southeast cutouts now connect to the plain. Earlier saves acquire the upstream river banks on load. Saves persist explicit tile changes, including a pad flattened to zero. Sea, mountain slopes and the river extensions are closed to placement and travel. Drinking still uses existing freshwater sources.

## Simulation

The world has 50 million potential tiles. The indexed grid still contains only the original 255 × 335 tiles. Navigation keeps obstacles, walls and edited heights beyond it as sparse records. The simulation sends these records and edge phases to Rust when rebuilding navigation. The detached snapshot copies the small grid and sparse records. It does not allocate a world-sized bitmap.

Routes with an exterior endpoint use weighted eight-way A* with integer priorities, deterministic coordinate ties, slope and wall checks, and no diagonal corner cutting. The GDScript fallback uses the same priorities. Each search stops after 180,000 discovered cells. This bounds memory but can reject a complicated detour. Long routes can trade shortest distance for search speed. Trips between two points in the indexed valley stay on the original routing graph. Teams operating far from the valley need local supplies. Harvestable deposits, permanent wear, enemies and starter content remain concentrated in the valley.

## Rendering

The original detailed ground and river meshes own the settlement. Two camera-centred grids cover the outer land and sea. Their vertex spacing grows with distance. Terrain edits near the focus use a 512 × 512 floating point texture. Woodland and rocks load in a moving seven-by-seven set of 160 m patches. These trees and rocks are decorative, clear at building sites and add no simulation actors.

The sea uses a [Swash](https://github.com/Zicore/swash/tree/339d120f44c268ef43c3d9b30b94b7cc63fcadc8) port of the long-wave spectrum, finite-depth dispersion, directional spreading and phase packing. A Godot shader adds shoaling, wind ripples, foam and wet sand. The shoreline is fixed for gameplay. The WebGPU shallow-water solver, FFT wind sea and sediment transport remain outside this implementation.

[Cloud Lab](https://github.com/lovisdotio/cloud-lab/tree/ca81df11147cdfc32b9a65cac83fc8c7dc6e5ba3) supplies the basis for the phase function and multiple scattering. The half-resolution sky pass integrates through a 390 m slab with 3D erosion noise. The existing weather, wind, rain and time of day drive the sky. Ground shadows, river reflections and the sky radiance used for sea reflections take their coverage from the same weather field. They approximate the visible volume with its broad footprint. See [third-party notices](../THIRD_PARTY_NOTICES.md).

## Reproduction

Build the extension using `python3 tools/build_simulation.py` and import the project with `godot --headless --import`. From the game root, run the checks with the following commands.

```sh
REBIRTH_SIM=rust godot --headless --script tests/expanded_world_test.gd
REBIRTH_SIM=gdscript godot --headless --script tests/expanded_world_test.gd
REBIRTH_SIM=rust godot --headless --script tests/benchmark_day.gd -- 1 24 --expanded-map
REBIRTH_SIM=rust godot --headless --script tests/benchmark_day.gd -- 5 24 --expanded-map
```

The benchmark places 1,000 settlers, 200 pickups, 30 lorries and 520 buildings within the valley on the expanded map. Omitting `--expanded-map` keeps the earlier valley-only fixture. Compare the 24 hourly digests. The benchmark times simulation calls and excludes rendering, setup and hashing. It does not measure a dispersed population or GPU performance.

### Expanded map replay

One pair of runs on an Apple M5 Pro using Godot 4.6.2 and the release Rust extension produced the following result. Starting lanes and buildings were restricted to the original valley footprint. The two former cutouts were open to travel. All 24 hourly state digests matched between speeds.

| Speed | Time spent in simulation | Real-time budget for one day | Longest call |
| --- | ---: | ---: | ---: |
| 1× | 28.085 s | 144 s | 567 ms |
| 5× | 28.153 s | 28.8 s | 565 ms |

The 5× result leaves 0.65 s for all other work over the day. It misses the sub-28 s target. A single run at each speed cannot show sustained performance.

### Scene checks

The visual checks need a renderer. Supply an existing output directory after `--`.

```sh
AGENT_GODOT_WINDOW=1 godot --windowed --resolution 1440x900 --script tests/expanded_game_capture.gd -- /private/tmp
AGENT_GODOT_WINDOW=1 godot --windowed --resolution 1120x680 --script tests/expanded_landscape_capture.gd -- /private/tmp
```
