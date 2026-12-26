# Forming & Drawing • game installation

Select an empty bay in the Manufacturing Core inspector to fit the [approved workshop](model-review.md). This TL3 attachment takes four workers and runs two independent jobs. Its construction cost and 72-hour build time match the two existing workshops.

All 136 manufacturing orders are selectable. The 1.5 speed multiplier applies to 22 press and five drawing or extrusion orders covering magnetic cores, fasteners, insulators and wire. It stacks with the core grade speed. While production is active, Godot advances the imported lathe discharge animation, press strokes, reels and rollers. The sequence loops with fresh blanks and empty carriers. The carriers are visual only.

Tests covered 48 workshop and core orientations and simultaneous wire and fastener production on both core grades. Catalogue validation passed 17,997 checks. The industrial order test passed. Captures use the installed assets in a Godot review scene.

[Workshop][yard] · [Conveyor][line] · [Four bays][full] · [Plan][plan]

```sh
A=art_source/industrial_cores/large/manufacturing/forming-and-drawing
blender -b "$A/forming-and-drawing.blend" --python-exit-code 1 --python tools/blender/industrial_cores/large/export_core.py
godot --headless --import
godot --headless --script res://tests/manufacturing_bays_test.gd
AGENT_GODOT_WINDOW=1 godot --resolution 1680x1120 --script res://tests/manufacturing_bays_capture.gd -- --forming
```

[yard]: ../../../../../../../art_source/industrial_cores/large/manufacturing/forming-and-drawing/game-yard.png
[line]: ../../../../../../../art_source/industrial_cores/large/manufacturing/forming-and-drawing/game-outfeed.png
[full]: ../../../../../../../art_source/industrial_cores/large/manufacturing/forming-and-drawing/game-full.png
[plan]: ../../../../../../../art_source/industrial_cores/large/manufacturing/forming-and-drawing/game-plan.png
