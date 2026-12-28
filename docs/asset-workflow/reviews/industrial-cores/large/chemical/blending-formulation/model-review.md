# Blending & Formulation · A2 model review, revised services

Author review of the [selected mockup](a2.png) and [Blender study](../../../../../../../art_source/industrial_cores/large/chemical/blending-formulation/Overview.png). Installed at TL4 on Chemical Plant [G1](../../../../../../../art_source/industrial_cores/large/oil_bays/chemical_plant_g1-blending.png) and [G2](../../../../../../../art_source/industrial_cores/large/oil_bays/chemical_plant_g2-blending.png).

## Appearance

The diagonal 26 m drum, three elevated striped silos, six agitated stainless vessels, filling shelter and separate covered bag stacks retain the approved layout. The loading hall has recessed windows on four sides, a standing seam roof with ridge vents, gutters and drops. A ground-level receiving grate fills part of the open yard by the silo bank. The model uses the existing Chemical Plant's service footprint and industrial materials.

The two wedges beside the drum draw on [A](a.png) and [B](b.png). On the dry side, an elevator splits the feed between two weigh hoppers. Separate chutes discharge into a [tilted granulating pan](../../../../../../../art_source/industrial_cores/large/chemical/blending-formulation/Granulation.png). Two screens lead into the bagging conveyor. On the liquid side, two new premix vessels share the [main mixer walkway](../../../../../../../art_source/industrial_cores/large/chemical/blending-formulation/Services.png) and tap the existing headers. The new equipment adds no external service ports.

## Fit and movement

- The slab measures 40 × 60 m. Each elevated silo measures 5 × 5 × 25 m, including the hopper. The top of the elevator is 33.08 m above the plot.
- Each of the five flanged services meets the core at 1.52 m, spaced 1.057 m apart. All 40 face comparisons across the two grades and four locations agreed within 0.004 mm in Blender. Headless Godot verified all 160 transformed service positions including the four map rotations.
- Two connections go to liquid mixers, one to the solids receiver under the cyclone, and two enter the rear hall and continue to separate vessels. The feeder connects to the stationary end hood. The animation turns the shell once in 10 s. The drive pinion and four support rollers counter-rotate six and five times respectively.
- The pan makes two turns per drum revolution under a fixed scraper. Checked the drum and pan at twelve points in the work cycle, adjusted the gear guard and rerouted the lines at the inlet and filling shelter. The window test passed 351 panes. Blender reports 508,360 triangles before bevel modifiers. The installed GLB contains seven animation tracks.
- The headless gameplay view test verified idle, working, disabled, construction, damaged, off-mode, restart and wraparound. Godot uses the live catalogue and imported model. Each bay adds two jobs and accepts all 41 plant orders. Six cleaner recipes, paint, three G2 fertiliser routes and G3 fertiliser run 50% faster in this attachment. Four bays raise the plant limit to ten concurrent jobs. The provisional 72-hour construction bill follows Rubber & Curing.

## Revised pipework and finishes

The [earlier cutaways](review/connections.md) document the faults in the previous model. The [colour-coded route map](review/after.png) highlights the liquid circuits in blue and orange, filtration in green and the two rear feeds in purple and cyan. Only this view uses diagnostic colours. Selected walls and roofs are hidden in the cutaways, including the wall that anchors the overhead brackets.

- [Filling station](../../../../../../../art_source/industrial_cores/large/chemical/blending-formulation/Filling.png) — two 172 mm outside diameter lines rise to a 3.64 m centreline. Each goes directly from a pump to its own head. The rack and valves clear the conveyor, containers and canopy posts. The lower crossing has a support shoe above the containment curb.
- [Hall feeds](../../../../../../../art_source/industrial_cores/large/chemical/blending-formulation/Buffers.png) — the longer run crosses the entrance at 6.24 m on wall brackets. Both nozzles enter along tank radii away from the gauges. The pumps and supports remain outside the door opening.
- [Premix pumps](../../../../../../../art_source/industrial_cores/large/chemical/blending-formulation/Metering.png) — a pump and pressure dial at each premix vessel feed the upper manifold. The shared utility branches have side-operated valves.
- [Filtration](../../../../../../../art_source/industrial_cores/large/chemical/blending-formulation/Filtration.png) — the central service carries recovered solids from a sealed receiver under a rotary airlock. The cartridge bank vents through its own fan and weather hood.
- The assembled GLB contains 85 opaque meshes with colour and finish channels plus one glass mesh. The drum, green coatings and pump motors use industrial paint. Sheet metal covers roofs and seams. The Godot test checks these assignments along with the insulated jackets, brushed metal and seven moving parts. No new gameplay inputs or outputs were added.

## Reproduction

From the project root, use the background Blender builder and a staging path for the export.

```sh
blender -b -t 6 --python-exit-code 1 --python tools/blender/industrial_cores/large/build_blending.py -- build Overview Rear Drive Cycle Yard Granulation Services G1 G2 Coupling Mounted cuts movie
bay=art_source/industrial_cores/large/chemical/blending-formulation
REBIRTH_BUILDING_STAGE="$PWD/$bay/stage" blender -b "$bay/blending_formulation.blend" -t 4 --python-exit-code 1 --python tools/blender/industrial_cores/large/export_core.py
cp "$bay/stage/blending_formulation/blending_formulation_g1.glb" assets/buildings/blending_formulation/
godot --headless --path . --import
godot --headless --path . --script res://tests/blending_formulation_test.gd
godot --headless --path . --script res://tests/oil_bays_test.gd
```
