# Power Electrics · TL3 · Blender review

[Play the transfer][transfer] · [Mounted model][full] · [Standalone workshop][unit] · [Geometry checks][checks]

## Floor plan

The [40 × 60 m workshop][yard] fills the northwest bay of the [manufacturing core][attached]. The glazed insulation wing runs along the outside edge. The bridge crane in the rear hall carries three copper windings and a laminated core above an open transformer tank. The tank mouth clears the suspended assembly. The highest point of the barrel roof ventilators is 23.21 m.

Compared with [approved A2](a2-insulation-and-transfer.png), the [working floor][insulation] has more space between the winding machines and the open switchgear. The cream paper feed and slitters sit at the front left. Two more partially wrapped coils stand near the hall. On the right, the floor looms connect the four switchgear cabinets. The visible transformer is a dedicated large shop model with a shipping skid, cooling fins and two banks of bushings. The ordinary transport prop is smaller and remains unchanged.

## Transfer

The [mounted scene][line] replaces the northwest receiver, widens its wall opening beneath the existing structural header and lifts the glazing clear. The three other core bays retain their regular openings. The [two roller beds][joint] share a flush centre rail. One skid spans both beds. Four utility couplings meet outside the travel path.

| Measurement | Result |
|---|---:|
| Roller bed width | 2 × 2.57 m |
| Roller top above ground | 1.52 m |
| Height difference at seam | 0 mm |
| Skid length along travel × width | 3.74 × 4.54 m |
| Spare roller width on each side | 0.30 m |
| Tallest bushing above ground | 5.54 m |
| Portal underside above ground | 5.94 m |
| [Overhead clearance][throat] | 0.40 m |
| Travel to fully received position | 14.68 m |

The build reopens the saved scene and checks all 145 frames for forward travel without lateral or vertical drift. The clearance test uses a rectangular volume enclosing the entire loaded skid throughout its travel, reserving 1 mm at the roller contact surface. At the stop, 11 cm of receiving deck remains at each end. In the standalone file, the load stops before the outer edge.

## In game

[All four workshops][game-full] · [Winding works][game-yard] · [Loaded transfer][game-port]

Power Electrics installs in any manufacturing bay. Both grades use one core asset with four independently interchangeable receivers. The view selects the wide panel, glazing and transfer only for a completed Power Electrics workshop. Each standard receiver remains in place until construction finishes. The mandrels and transformer move during production and pause when idle. The skid illustrates operation and does not change inventory.

The 136 manufacturing orders are available in both job slots. Seven lighting, two battery, five electrical component and six transformer recipes run 50% faster. Construction cost, four workers and build time follow Forming & Drawing. Godot passed the 64 orientation checks across four attachments and the G1 and G2 production tests. The exported mesh check found no obstructions inside the loaded skid path at any of the four receivers.

## Rebuild from the project root

```sh
L=tools/blender/industrial_cores/large
A=art_source/industrial_cores/large/manufacturing/power-electrics
blender -b -t 6 --python-exit-code 1 --python "$L/power_electrics.py" -- attached joint yard throat insulation line
blender -b "$A/power-electrics.blend" --python-exit-code 1 --python "$L/export_core.py"
blender -b "$A/../manufacturing.blend" --python-exit-code 1 --python "$L/export_core.py"
godot --headless --editor --import
godot --headless --script tests/manufacturing_bays_test.gd
godot --headless --script tests/petroleum_refinery_test.gd
AGENT_GODOT_WINDOW=1 godot --resolution 1680x1080 --script tests/manufacturing_bays_capture.gd -- --electrical
blender -b -t 6 --python-exit-code 1 --python "$L/power_electrics.py" -- render movie
ffmpeg -loglevel error -framerate 12 -pattern_type glob -i '/private/tmp/pe-animation/frame*.png' -c:v libx264 -crf 16 -preset fast -pix_fmt yuv420p -movflags +faststart "$A/transfer.mp4"
```

[attached]: ../../../../../../../art_source/industrial_cores/large/manufacturing/power-electrics/attached.png
[line]: ../../../../../../../art_source/industrial_cores/large/manufacturing/power-electrics/line.png
[yard]: ../../../../../../../art_source/industrial_cores/large/manufacturing/power-electrics/yard.png
[joint]: ../../../../../../../art_source/industrial_cores/large/manufacturing/power-electrics/joint.png
[throat]: ../../../../../../../art_source/industrial_cores/large/manufacturing/power-electrics/throat.png
[insulation]: ../../../../../../../art_source/industrial_cores/large/manufacturing/power-electrics/insulation.png
[transfer]: ../../../../../../../art_source/industrial_cores/large/manufacturing/power-electrics/transfer.mp4
[checks]: ../../../../../../../art_source/industrial_cores/large/manufacturing/power-electrics/checks.json
[full]: ../../../../../../../art_source/industrial_cores/large/manufacturing/power-electrics/attached.blend
[unit]: ../../../../../../../art_source/industrial_cores/large/manufacturing/power-electrics/power-electrics.blend
[game-full]: ../../../../../../../art_source/industrial_cores/large/manufacturing/power-electrics/game-full.png
[game-yard]: ../../../../../../../art_source/industrial_cores/large/manufacturing/power-electrics/game-yard.png
[game-port]: ../../../../../../../art_source/industrial_cores/large/manufacturing/power-electrics/game-port.png
