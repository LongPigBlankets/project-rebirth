# G2 Heat Recovery · Polymer Works TL6

[Approved B3](b3.png) · [Blender overview](../../../../../../../art_source/industrial_cores/large/polymer/heat-recovery-g2/Overview.png) · [Mounted](../../../../../../../art_source/industrial_cores/large/polymer/heat-recovery-g2/Plant.png) · [Facing the battery](../../../../../../../art_source/industrial_cores/large/polymer/heat-recovery-g2/Overlook.png) · [Godot working cycle](working-cycle.mp4)

Installed after owner approval. Polymer Works G2 selects the TL6 heat battery. G1 retains its original tube-bank assembly. Both keep the existing heat recovery service, staffing, utility savings and orders. The storage media are represented visually. There is no new inventory or charge simulation.

## Model

The insulated enclosure represents a graphite store with a contained molten lead circuit. The [four small sight ports](../../../../../../../art_source/industrial_cores/large/polymer/heat-recovery-g2/Inspection.png) sit 1.37 m above the inspection deck. The stair landing now leads to the shutters. The glow remains visible on pause. The [two salt vessels](../../../../../../../art_source/industrial_cores/large/polymer/heat-recovery-g2/Plan.png) have separate instrument lines. The open front-right apron is clear of brick storage.

The [plate packs](../../../../../../../art_source/industrial_cores/large/polymer/heat-recovery-g2/Exchange.png) have separate battery-side and salt-side connections. The [machinery hall](../../../../../../../art_source/industrial_cores/large/polymer/heat-recovery-g2/Machines.png) carries two compressors behind recessed glazing and four roof fans. The three pumps in the foreground each have a coupling and motor fan on the same shaft. The guards stay fixed.

## TL5–6 battery finish

[Battery close-up](../../../../../../../art_source/industrial_cores/large/polymer/heat-recovery-g2/Battery.png) · [Godot preview](battery.png) · [Installed G2 Polymer Works materials](../../../../../../../art_source/industrial_cores/large/polymer_g2/reactors.png)

The battery uses ceramic-coated panels with folded silver edges, enamelled vertical framing, nickel bands and instrument boxes below the inspection gallery. The six insulated roof covers have raised ribs, dark gasket seams, clamps and lifting eyes. The perimeter stays clear at the top stair landing. These are fixed details. Geometry carries the main seams at strategy zoom, while the existing industrial shader supplies the jacket, brushed alloy and painted metal texture maps up close.

Godot checks the three finish families on both the enclosure and its covers after export. The checks distinguish the ceramic and alloy surfaces by their metallic and roughness values. The new geometry adds 53,948 source triangles and roughly 2.4 MB to the staged GLB.

## Verification

* Blender measured 40 × 60 m and 23.039 m high. There are 461,188 source triangles. The staged GLB is 24.9 MB. Final imported LOD cost has not been measured.
* The build checks 67 mesh contacts, 199 clearances and 26 glazing samples. Corrections separated two pipe supports from the adjacent equipment and split the roof coil routes. These tests check geometry only.
* All [five service flanges](../../../../../../../art_source/industrial_cores/large/polymer/heat-recovery-g2/Joint.png) match the G2 host at each of the four bay positions. The largest [measured rim error](../../../../../../../art_source/industrial_cores/large/polymer/heat-recovery-g2/Attached-G2.json) is 0.003815 mm. The [mounted study](../../../../../../../art_source/industrial_cores/large/polymer/heat-recovery-g2/Attached-G2.blend) links the editable models using relative paths.
* Godot loads the installed model at the southwest station of the G2 core using the normal host grade lookup. The preview used the byte-identical staged GLB. Production tests check the G1 and G2 pump axes and that the fans and pumps stop on idle. It checks the five ports, materials, pivot positions, axes and working, idle, disabled and resumed poses. The [capture](plant.png) shows the actual in-engine preview. The clip hides the host for close-ups. The process attachment suite, heat recovery tests and all 18 Polymer Works orders on each grade passed.

## Rebuild from the project root

```sh
blender -b -t 7 --python-exit-code 1 --python tools/blender/industrial_cores/large/polymer_heat_g2.py -- build attached review
BAY=art_source/industrial_cores/large/polymer/heat-recovery-g2
REBIRTH_BUILDING_STAGE="$PWD/$BAY/stage" blender -b "$BAY/polymer_heat_recovery_g2.blend" --python-exit-code 1 --python tools/blender/industrial_cores/large/export_core.py
godot --headless --path . --script tests/oil_bays_capture.gd -- polymer-heat-g2 check
AGENT_GODOT_WINDOW=1 godot --path . --script tests/oil_bays_capture.gd -- polymer-heat-g2
```
