# Forming & Drawing • Blender review

The 40 × 60 m TL3 workshop occupies 20 × 30 tiles. In the [mounted scene][full], the stock shed forms the long outside leg of the L and the high bay spans the rear. Its highest point is 27.43 m. The mounted Blender file includes the core. The [standalone file][unit] contains the workshop. Neither requires external meshes to open.

## Changes since [B2](b2-open-stock-wing.png)

The long wing has a single windowless metal roof. It falls 1.72 m across its 7.915 m width from the open yard edge to a gutter with two outlets along the outside wall. Only the rear press hall has glazing. The tall open edge lets the player see the stock under the roof.

The six two-level racks use 18 instances each of the game meshes loose_wire.glb and flexible_alloy_lod0.glb from assets/goods/props. Each display is scaled uniformly to fit the deck. Stock is decorative. The large working reels use their own machined flanges and copper windings.

The main roller moved toward the drawing line to make room behind it for two lathes from the manufacturing core. This leaves a straight roller conveyor from the stock end of both lathe beds to the shared transfer. The rear hydraulic presses, bridge crane, uncoiler, cut-to-length station and drawing line retain their functions in the layout.

## How the shafts move

[Watch the discharge sequence][movie] or play frames 1–204 at 24 fps in the mounted Blender file. Each lathe stops turning, withdraws its tool and tailstock, and releases a shaft onto two sloped guides. The heights differ to support the two journal diameters. Mechanical stop pins retract to release the shaft for a short drop onto paired V-blocks. The conveyor moves the loaded carrier toward the core. The downstream station unloads first.

| Frame | Event |
| --- | --- |
| 1 | Both shafts in their lathes |
| 56 | Downstream shaft reaches the pins |
| 89 | Downstream shaft seated in its carrier |
| 128 | Upstream shaft seated in its carrier |
| 204 | First carrier inside the port and the second queued behind it |

This is a single keyframed demonstration. The host receives the first shaft at the opening. Unloading within the core, empty-carrier return and new blanks are outside this animation. Other machinery is static. The demonstration does not change game production, recipes or inventory.

## Blender checks

[Geometry results][check] cover the physical roller edges, coupler centres and opposing normals of four utility connections in each bay. The largest offsets were 0.00191 mm at a roller and 0.00271 mm at a utility centre. The roller surface is 1.52 m above ground. Utility heights are 0.641 and 1.053 m at offsets of ±2.162 m. Nine rays per bay check a 29.84 m clear length on the workshop side and 3.84 m within the core. The generator also samples the roof slope at 18 points and checks 27 clear sightlines through the rear windows.

[Animation results][motion] cover the saved west-north scene at every frame. The carriers retain at least 0.92 m of space between them. Once seated, neither shaft intersects the guides, the workshop rollers or the core transfer assembly. The two cargo meshes retain vertex colours and all 36 displays sit on the shelf decks.

The model totals 336,724 source triangles counting all instances before bevels. Godot installation and runtime performance remain untested.

[Attached view][attached] · [Workshop][yard] · [Release][release] · [Shared conveyor][outfeed] · [Transfer joint][joint] · [Stock][detail] · [Core-side view][line]

## Rebuild from the repository root

```sh
L=tools/blender/industrial_cores/large
A=art_source/industrial_cores/large/manufacturing/forming-and-drawing
blender -b -t 7 --python-exit-code 1 --python "$L/forming_court.py" -- yard outfeed joint attached detail release line
blender -b "$A/attached.blend" -t 2 --python-exit-code 1 --python "$L/forming_verify.py"
blender -b "$A/attached.blend" -t 7 --python-exit-code 1 --python "$L/forming_preview.py"
ffmpeg -loglevel error -framerate 12 -pattern_type glob -i '/private/tmp/forming-frames/*.png' -c:v libx264 -pix_fmt yuv420p -crf 16 -preset fast -movflags +faststart "$A/transfer.mp4"
```

[attached]: ../../../../../../../art_source/industrial_cores/large/manufacturing/forming-and-drawing/attached.png
[yard]: ../../../../../../../art_source/industrial_cores/large/manufacturing/forming-and-drawing/yard.png
[joint]: ../../../../../../../art_source/industrial_cores/large/manufacturing/forming-and-drawing/joint.png
[detail]: ../../../../../../../art_source/industrial_cores/large/manufacturing/forming-and-drawing/detail.png
[line]: ../../../../../../../art_source/industrial_cores/large/manufacturing/forming-and-drawing/line.png
[outfeed]: ../../../../../../../art_source/industrial_cores/large/manufacturing/forming-and-drawing/outfeed.png
[release]: ../../../../../../../art_source/industrial_cores/large/manufacturing/forming-and-drawing/release.png
[check]: ../../../../../../../art_source/industrial_cores/large/manufacturing/forming-and-drawing/checks.json
[motion]: ../../../../../../../art_source/industrial_cores/large/manufacturing/forming-and-drawing/motion-checks.json
[full]: ../../../../../../../art_source/industrial_cores/large/manufacturing/forming-and-drawing/attached.blend
[unit]: ../../../../../../../art_source/industrial_cores/large/manufacturing/forming-and-drawing/forming-and-drawing.blend
[movie]: ../../../../../../../art_source/industrial_cores/large/manufacturing/forming-and-drawing/transfer.mp4
