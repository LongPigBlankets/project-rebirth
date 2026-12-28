# Rubber & Curing · TL4 Blender review

The [A2 concept](a2.png) and [Blender model](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing/rubber_curing.blend) share the two green four-roll sheet presses, mixer tower, glazed workshop and twin open racks. The [overall view](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing/Overview.png) shows a 40 × 60 m slab. The mixer feed reaches 21.813 m. The pressure vessels, paired pumps and [roof details](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing/Roof.png) are visible from the [rear](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing/Rear.png).

## Changes from the concept

Each [sheet press](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing/Lines.png) now has an aligned opening into the insulated curing tunnel. Each sheet passes between the rolls, turns over two guides and exits the tunnel onto its own folding table. The two paths are 11.4 m apart. The pipes in the sketch crossed the feed tables. The [service runs](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing/Feed.png) now approach independently, with the paired roll conditioning lines rising above the tables.

Five hydraulic presses sit behind the [transparent workshop wall](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing/Workshop.png). The open ring tooling outside shows how the second product is moulded. Both [6 m rack banks](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing/Racks.png) use the original storage frames. The rubber stock was rebuilt from the [earlier reference](../../../../../../../art_source/industrial_cores/large/polymer/recovery/Folds.png). Twenty pallets carry sheets with rounded folds and another twenty carry 0.5 m rings in stacks of three. The stock is visual only.

Play frames 1–96 at 24 fps to preview the rolls, guides and five staggered presses. All 19 animated objects returned to their starting transforms at frame 97 when checked in the saved file. The rubber follows a fixed path. The preview does not simulate rubber deformation.

## Rubber conveyor

Both folding stations now slit the sheet into two narrower lengths for transfer. The [collection rollers](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing/Collection.png) take folded rubber to a right-angle lift. The two folders share the same roller path and would need to release bundles in sequence. The [raised conveyor](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing/Conveyor.png) runs over the five pipe circuits to the transfer station. Yellow edges and the folded bundles distinguish this belt from the pipes beneath.

The [receiving rollers](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing/Handoff.png) meet the conveyor at the east edge of the attachment. The belt surface and roller crowns are both 7.52 m above the slab. The attachment has a separate `Port_rubber_out` marker at (20, 0, 7.52). The receiving unit is included in each linked scene. It fits onto the core station only when Rubber & Curing is present, so other attachments retain the original canopy. The lift, conveyor loads and receiver are static in this Blender pass. The game export adds the receiver to the placed attachment, so removing it also clears the station.

## Fit and verification

- [G1 Polymer Works](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing/Plant.png) · [Courtyard](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing/Courtyard.png) · [Reverse angle](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing/Attached-G1.png) · [Linked scene](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing/Attached-G1.blend)
- [G2 Polymer Works](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing/Attached-G2.png) · [Linked scene](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing/Attached-G2.blend)
- [Five joints in section](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing/Joint.png) · [G1 measurements](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing/Attached-G1.json) · [G2 measurements](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing/Attached-G2.json)

The linked studies use the southwest position. The rim checks cover all four slots on both cores. The maximum mismatch across the 40 flange pairs was 0.003815 mm. The build also checks 120 inset panes, 16 equipment contacts and the clearance of both rubber webs through the insulated casing. In all eight placements the conveyor frame meets the receiving table, the receiver sits on the core canopy and the support frames clear the five utilities. These tests cover model geometry. Godot also checks alignment after rotating the core and mirroring the installed bay.

## Installed at TL4

[Godot capture](../../../../../../../art_source/industrial_cores/large/oil_bays/polymer_works_g1-rubber.png) · [Transfer detail](../../../../../../../art_source/industrial_cores/large/oil_bays/polymer_works_g1-rubber-transfer.png) · [Watch a cycle](../../../../../../../art_source/industrial_cores/large/polymer/rubber-curing/Rubber-Working.mp4) · [G2 placement](../../../../../../../art_source/industrial_cores/large/oil_bays/polymer_works_g2-rubber.png)

The bay adds two production jobs and accepts all 18 Polymer Works orders. The G2 rubber recipe and both G3 rubber recipes get a 50% speed bonus. Finished rubber uses the host loading docks. Salvaged Rubber G1 retains its existing routes.

The game drives the lift, belt, six folded packs, calenders, folding guides and hydraulic presses from the same clock. While production is running a fresh pack arrives every six seconds. Work stops in place if the attachment is idle, disabled, broken or under construction. The Godot view owns this movement, so the GLB itself needs no autoplay animation.

## Rebuild

Run from the repository root with both core sources available for linking.

```sh
blender -b -t 6 --python-exit-code 1 --python tools/blender/industrial_cores/large/build_rubber_curing.py -- build verify review attached
blender -b art_source/industrial_cores/large/polymer/rubber-curing/rubber_curing.blend --python-exit-code 1 --python tools/blender/industrial_cores/large/export_core.py
godot --headless --editor --import
godot --headless --script res://tests/oil_bays_test.gd
```
