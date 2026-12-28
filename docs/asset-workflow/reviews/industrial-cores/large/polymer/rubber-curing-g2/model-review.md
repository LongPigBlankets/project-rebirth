# Rubber & Curing G2 · TL6

[Approved layout](g1-hall-a.png) · [Matched grade views](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing-g2/Grades.png) · [Overview](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing-g2/Overview.png) · [Mounted on Polymer Works](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing-g2/Attached-G2.png) · [Working cycle in Godot](working-cycle.mp4)

The [editable attachment](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing-g2/rubber_curing_g2.blend) keeps the G1 footprint and transfer route. The [mounted study](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing-g2/Attached-G2.blend) links the G2 host and attachment with relative paths. The runtime export is staged for review. The normal game still selects G1.

* [Hall](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing-g2/Glass.png) uses recessed glass, a bridge crane and five animated hydraulic platens under the six fan packs. All 160 pane samples passed the inset and obstruction test.
* [Twin lines](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing-g2/Lines.png) use marked roll shoulders, load sensors, guarded drives and insulated curing tunnels. [Three outdoor presses](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing-g2/Presses.png) each have six cavities. The lids close in sequence at two-second intervals. The closed lid centres match all 18 die centres.
* [Five pipe connections](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing-g2/Joint.png) were checked at all four stations on the core. The [measured maximum rim offset](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing-g2/Attached-G2.json) was 0.003815 mm. The geometry checks also cover utility-to-equipment contacts and both sheet paths.
* The lift rises from 0.414 m to the [7.52 m belt](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing-g2/Handoff.png). The receiving table contacts the export belt on both sides of the plant. A six-second loading cycle circulates six folded packs in 36 seconds. The installed G1 racks and the illustrated products are retained.
* The attachment occupies 40 × 60 m, reaches 21.813 m and has 526,680 source triangles before instancing. The staged GLB is 26.9 MB. The capture uses the game controller to exercise all 36 moving parts through working, idle and disabled states. The process attachment tests and all 18 orders on both host grades passed.

## Rebuild from the repository root

```sh
blender -b -t 5 --python-exit-code 1 --python tools/blender/industrial_cores/large/build_rubber_curing.py -- g2 build verify Overview Presses Lines Glass attached
BAY=art_source/industrial_cores/large/polymer/rubber-curing-g2
REBIRTH_BUILDING_STAGE="$PWD/$BAY/stage" blender -b -t 4 "$BAY/rubber_curing_g2.blend" --python-exit-code 1 --python tools/blender/industrial_cores/large/export_core.py
godot --headless --path . --script tests/oil_bays_capture.gd -- rubber-g2 check
AGENT_GODOT_WINDOW=1 godot --path . --script tests/oil_bays_capture.gd -- rubber-g2
```
