# Mechanical Assembly and Machining perimeter

The approved B court is a 40 × 60 m TL3 workshop. Its rotary table serves four stations for motors, transformers, vessels and engines. Two pillar cranes flank the court. All four dynamometer doors face the court. Their glazed inspection floor sits above the test cells. The parts store runs along the outer edge. Operators come through the side passage. The roller opening from the concept has moved to the core side.

The three front racks hold moving parts, wire and flexible-alloy coils. Each rack has two shelves, with matching goods at the benches behind it. The four rear test cells use the motor model. Machining also uses vessels and moving parts on its fixture tables.

These are static examples. Blender imports the game cargo meshes, scales each example uniformly to its fixture and shares the mesh between repeated units. The displays do not consume or report inventory. See the [front shelves](../../../../../../../art_source/industrial_cores/large/manufacturing/mechanical-assembly/stock.png).

## Fit

A 40 × 120 m core and four workshops occupy a 120 × 120 m square. The courtyard slab is part of each workshop. Occupancy stays rectangular even though the buildings on it form an L. Two Ls make an inward-facing bracket on each side. The long wings can differ in depth between specialist types.

| Local bay | Core-relative turn | Reflect workshop depth |
| --- | --- | --- |
| WN | 0° | No |
| WS | 0° | Yes |
| EN | 180° | Yes |
| ES | 180° | No |

Build from a completed core. Its rotation carries the whole arrangement with it. The shop has one legal orientation per bay. The cross-transfer meets the core at 1.52 m. The machining cassette ends just inside the travelling crane rail. Transfer geometry is visual. Jobs continue to draw from settlement inventory.

## Author review

- [Blender plan](../../../../../../../art_source/industrial_cores/large/manufacturing/mechanical-assembly/plan.png) and [Godot capture](../../../../../../../art_source/industrial_cores/large/manufacturing/mechanical-assembly/game-full.png) show two machining workshops at the front and two assembly workshops at the rear.
- The original machining study is preserved. Use outboard.blend for its installed version. Both workshops use the same provisional construction bill and 72-hour build time. Both support two independently selectable jobs. Mechanical Assembly accelerates 31 matching orders and Machining accelerates 45.
- The Blender generator checks the roller edges, utility couplings, transfer clearances and transparent glazing. Godot verifies both templates, four bays and four rotations against the imported transfer and wing markers. The main yard table indexes during production. The cranes are static.
- Full-detail source geometry is 329,568 triangles for assembly and 371,594 for machining. The game uses vertex colours, transparent panes and imported mesh LODs. No frame-time benchmark.
- Regenerate with the commands below from the project directory. The original fabrication.py file is a source dependency and also builds the earlier design when run separately.

```sh
L=tools/blender/industrial_cores/large
F=art_source/industrial_cores/large/manufacturing
blender -b -t 7 --python-exit-code 1 --python "$L/factory_court.py" -- stock yard machining full plan
blender -b "$F/machining-and-fabrication/outboard.blend" --python-exit-code 1 --python "$L/export_core.py"
blender -b "$F/mechanical-assembly/mechanical-assembly.blend" --python-exit-code 1 --python "$L/export_core.py"
godot --headless --import
godot --headless --script res://tests/manufacturing_bays_test.gd
AGENT_GODOT_WINDOW=1 godot --resolution 1680x1120 --script res://tests/manufacturing_bays_capture.gd
```
