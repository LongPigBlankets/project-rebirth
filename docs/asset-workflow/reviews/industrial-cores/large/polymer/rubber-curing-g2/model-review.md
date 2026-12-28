# Rubber & Curing G2 · TL6

[Approved layout](g1-hall-a.png) · [Matched grade views](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing-g2/Grades.png) · [Overview](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing-g2/Overview.png) · [Mounted on Polymer Works](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing-g2/Attached-G2.png) · [Working cycle in Godot](working-cycle.mp4)

The [editable attachment](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing-g2/rubber_curing_g2.blend) keeps the G1 footprint and transfer route. The [mounted study](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing-g2/Attached-G2.blend) links the G2 host and attachment with relative paths. Installed after approval. Polymer Works G2 selects the TL6 hydraulic line and G1 retains the original machines. The approved preview and installed GLB are byte-identical.

## Scale and equipment

The G2 revision uses a taller rear tower, larger sheet rollers and a row of vertical compression presses. Its size and the product racks are visual changes. The attachment retains its recipe specialisations.

* [Twin rear extruders](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing-g2/Extruders.png) double the barrel diameter from 2.776 m to 5.552 m and feed hopper diameter from 2.62 m to 5.24 m. A new two-level structure supports the barrels, metering gear, drives and feed pipes.
* [High storage](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing-g2/Racks.png) uses seven tiers on each 10.8 m rack, up from four tiers on 6 m frames. The two banks hold 35 stacks of folded sheets and 35 pallets of rings. They sit farther forward to clear the die tables.
* [Hall](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing-g2/Glass.png) uses recessed glass, a bridge crane and five animated hydraulic platens under the six fan packs. All 160 pane samples passed the inset and obstruction test.
* [Twin lines](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing-g2/Lines.png) use 3 m rolls in place of 2.08 m rolls, along with new drives, guide roller geometry and inspection bars. Both lines retain the 4.39 m tunnel entry height. [Three outdoor presses](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing-g2/Presses.png) each have six cavities. Twin hydraulic rams move each upper tool through 4.37 m. The lower die travels 3.41 m towards the operator after the ram has retracted. The three machines operate two seconds apart. Blender checks all 18 mating centres and both Blender and Godot check the interlock every frame for one six-second cycle.
* [Five pipe connections](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing-g2/Joint.png) were checked at all four stations on the core. The [measured maximum rim offset](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing-g2/Attached-G2.json) was 0.003815 mm. The geometry checks also cover utility-to-equipment contacts and both sheet paths.
* The lift rises from 0.414 m to the [7.52 m belt](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing-g2/Handoff.png). The receiving table contacts the export belt on both sides of the plant. A six-second loading cycle circulates six folded packs in 36 seconds.
* The attachment occupies 40 × 60 m, reaches 29.162 m and has 545,600 source triangles before instancing. The installed GLB is 27.7 MB. The installed model check uses the game controller to exercise all 39 moving parts through working, idle and disabled states. The process attachment tests and all 18 orders on both host grades passed.

## Rebuild from the repository root

The Blender export goes to the staging directory. The Godot checks below load the installed model through the host grade lookup.

```sh
blender -b -t 5 --python-exit-code 1 --python tools/blender/industrial_cores/large/build_rubber_curing.py -- g2 build verify Overview Presses Extruders Lines Racks Glass attached
BAY=art_source/industrial_cores/large/polymer/rubber-curing-g2
REBIRTH_BUILDING_STAGE="$PWD/$BAY/stage" blender -b -t 4 "$BAY/rubber_curing_g2.blend" --python-exit-code 1 --python tools/blender/industrial_cores/large/export_core.py
godot --headless --path . --script tests/oil_bays_capture.gd -- rubber-g2 check
AGENT_GODOT_WINDOW=1 godot --path . --script tests/oil_bays_capture.gd -- rubber-g2
```
