# Power plant extensions · TL3

[Operating rules](../../../parallel-production.md#exhaust-treatment--installed)

![Four active bays in Godot](../../../../../../../art_source/industrial_cores/large/power/extensions/full.png)

The front bays hold steam turbines and heat recovery. The rear bays hold conditioning and treatment. Exhaust Treatment removes the entire rear chimney and installs a horizontal generator about 10 m tall. Its 12 × 12 m pad covers the old chimney axis and sits 2.55 m east of that centreline to clear the turbine landing. The rear turbine outlets and both rear bay connections meet at a collector behind the machine. The front chimney stays in service. Six exhaust outlets sit on the scrubber’s 12 m hall. The front three rise by 15 m and the back three by 25 m.

![Generator at ground level](../../../../../../../art_source/industrial_cores/large/power/extensions/generator.png)

![Rear generator, treatment hall and chimney rows](../../../../../../../art_source/industrial_cores/large/power/extensions/scrubber.png)

[Steam turbines](../../../../../../../art_source/industrial_cores/large/power/extensions/steam_turbine_block.png) · [Mounted treatment](../../../../../../../art_source/industrial_cores/large/power/extensions/exhaust_treatment.png) · [Standalone scrubber](../../../../../../../art_source/industrial_cores/large/power/extensions/exhaust_scrubber.png)

The assemblies reuse the production turbine casings, bearings, alternators, core exhaust adapters, wash columns, heat-recovery pumps and cabin kit. Both scrubber versions have the same 40 × 60 m footprint. The standalone version has a dedicated 3.2 m inlet at the front. The power plant's own block draws exhaust through the internal bay connection.

```sh
blender -b -t 6 --python-exit-code 1 --python tools/blender/industrial_cores/large/power_extensions.py --
godot --headless --path . --import
godot --headless --path . --script res://tests/power_extensions_test.gd
AGENT_GODOT_WINDOW=1 godot --path . --resolution 1620x1360 --script res://tests/power_extensions_capture.gd
```

## Central Valley station

New games place a derelict TL3 gas plant and its northeast Exhaust Treatment block at survey coordinates (320, 1020) in Central Valley. The depot is 7.38 km away in a straight line. Settlers and pickups have an open route. Lorries can reach all the wrecks locally, but the direct route from camp encounters mountain passes.

![Road, vacant bays and tree belts](../../../../../../../art_source/industrial_cores/large/power/extensions/central_valley.png)

The 8 m road surrounds the 120 × 120 m developed footprint. Four short entrances serve the delivery dock and three vacant lots. The chimney folds at the original stack centre (10.7 m east, 1.3 m north of the core centre). A fractured lower section leads down to the broken shaft across the grass in the southeast lot. It clears the northeast treatment block. Repairing the core clears it. The eleven cars are separate salvage targets. Each vacant bay opens for construction once its obstructions have been removed and the core is working.

[Chimney debris](../../../../../../../art_source/industrial_cores/large/power/extensions/fallen_stack.png) · [West parking](../../../../../../../art_source/industrial_cores/large/power/extensions/west_lot.png) · [Control hall and transformers](../../../../../../../art_source/industrial_cores/large/power/extensions/switchyard.png) · [Split tank](../../../../../../../art_source/industrial_cores/large/power/extensions/tank.png) · [Treatment hall](../../../../../../../art_source/industrial_cores/large/power/extensions/filter_hall.png) · [Remaining chimney](../../../../../../../art_source/industrial_cores/large/power/extensions/cracked.png)

### Ruin finish review

Compared at 11 am in clear weather with the [bungalow](../../../../../../../art_source/industrial_cores/large/power/extensions/before-finish/bungalow.png), [textile mill](../../../../../../../art_source/industrial_cores/large/power/extensions/before-finish/mill.png) and [refinery](../../../../../../../art_source/industrial_cores/large/power/extensions/before-finish/refinery.png). The former [station finish](../../../../../../../art_source/industrial_cores/large/power/extensions/before-finish/station.png) applied a single rust overlay across concrete, painted metal and vessels.

- The [plant](../../../../../../../art_source/industrial_cores/large/power/extensions/station.png) now shares the neighbourhood's concrete, brick, sheet metal, paint, alloy and vessel texture sets. The steel tank plates wrap around the cylinder. The normal and roughness maps control how they catch sunlight.
- Compare the [original tank](../../../../../../../art_source/industrial_cores/large/power/extensions/before-finish/tank.png) with the [new finish](../../../../../../../art_source/industrial_cores/large/power/extensions/tank.png). The apron has a short-range occlusion bake from the actual damaged equipment. The core and scrubber have separate bakes so a repair leaves no old machinery shadows.
- The [collapsed roof](../../../../../../../art_source/industrial_cores/large/power/extensions/hall.png) has cut brickwork, ivy on the parapet and tufts growing in the broken gutters. The [broken stack](../../../../../../../art_source/industrial_cores/large/power/extensions/stack_plan.png) folds at the [original base](../../../../../../../art_source/industrial_cores/large/power/extensions/hinge.png). Shoots follow the low side of the fragments and leave most of the warning bands exposed.

Each repair currently takes 48 working hours with ten Mechanics L3 or better, including at least one crew member with Electrical Engineering L3. Costs and time are provisional. The restored station uses the same generator and exhaust routing as a player-built station with a treatment block.

```sh
blender -b -t 6 --python-exit-code 1 --python tools/blender/industrial_cores/large/power_ruins.py --
godot --headless --path . --import
godot --headless --path . --script res://tests/restoration_test.gd
AGENT_GODOT_WINDOW=1 godot --path . --resolution 1600x900 --script res://tests/restoration_capture.gd -- "$PWD/art_source/industrial_cores/large/power/extensions" valley_power
```
