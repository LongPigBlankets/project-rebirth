# Electronics Assembly · TL4 Blender review

[Mounted scene][mounted] · [Standalone workshop][unit] · [Transfer animation][movie] · [Approved B3 concept](b3-tl4-hand-assembly.png)

## Layout and materials

The [40 × 60 m electronics workshop][yard] occupies the northwest bay of the [manufacturing core][attached]. The footprint is 20 × 30 placement tiles. The three-storey building spans the outside end. The two roof units, ductwork, drainage, stair landings and perimeter rails stay within the lot. The highest fan guard reaches 21.30 m. Only the service plugs extend 2 mm past the attachment plane to meet the core sockets.

The [three glazed floors][gallery] have fifteen manual assembly stations, parts bins, task lights, adjustable magnifiers, anti-static mats, fume capture and one ground-floor test server. The [middle storey][benches] shows the hand assembly work up close. The stepped access stair lands clear of the long wing. Compared with B3 the two automated cells have a wider central aisle to give the extraction units and service personnel room. Two ducts from each oven pass through the safety canopy to its filter unit. The two covered cells use the same transparent material as the hall.

The game meshes for printed circuit boards, integrated electronics and personal electronics appear on fixtures and trays. They are enlarged for readability. All goods are decorative instances. No inventory changes.

## Transfer

Each [automatic line][cell] has component reels, a moving placement head, a reflow oven and optical inspection. Both lines send their carriers to a [common conveyor][merge] along the right edge. The two belt sections run toward a shared right-angle transfer table. Alternate release times prevent a collision at the centre. The single 2.57 m roller exit is level with the [core receiver][joint] at 1.52 m above grade.

Play frames 1–240 at 24 fps. The four carriers reach the centre in the order rear, front, rear, front at frames 16, 76, 136 and 196. Each delivery continues through the gateway in the mounted scene. In the standalone scene it stops within the workshop. The display carriers reset between batches. The five-second preview shows one delivery from each line. The game plays the mounted animation while the workshop is operating and pauses it on idle.

## In game

[Workshop][game-yard] · [Transfer][game-port] · [Four occupied bays][game-full] · [Recipe review](../recipe-bonuses.html)

Electronics Assembly mounts on either core grade in any bay. Four staff positions serve two independent jobs. Five Integrated Electronics orders, three server orders and one Personal Electronics order receive a 50% speed bonus here. The remaining 133 orders run at the host's normal rate. The 72-hour build and construction bill follow Power Electrics.

## Geometry checks

- [Blender results][checks] include 36 clear sightlines across three storeys and the two machine enclosures. They also cover roller edges, service centres and opposing face normals on all four mounting positions. The maximum measured seam error was below 0.003 mm.
- The build reopens the mounted file, verifies the five swept travel segments for a loaded carrier and tests all 240 frames for carrier separation and arrival. Minimum separation between active tray envelopes is 2.79 m.
- [Game asset results][glb] verify the four standard openings, deck edges, sockets and 3 m of clear travel against the installed manufacturing core GLB. The attachment uses the standard receiver in all cases. [Closer mounted view][pair].

## Rebuild

```sh
L=tools/blender/industrial_cores/large
A=art_source/industrial_cores/large/manufacturing/electronics-assembly
blender -b -t 6 --python-exit-code 1 --python "$L/electronics_court.py" -- attached joint pair merge yard gallery cell benches
python3 "$L/electronics_verify.py"
blender -b "$A/electronics-assembly.blend" --python-exit-code 1 --python "$L/export_core.py"
godot --headless --import
godot --headless --script tests/manufacturing_bays_test.gd
AGENT_GODOT_WINDOW=1 godot --resolution 1680x1080 --script tests/manufacturing_bays_capture.gd -- --electronics
blender -b -t 6 --python-exit-code 1 --python "$L/electronics_court.py" -- render movie
ffmpeg -loglevel error -framerate 12 -pattern_type glob -i '/private/tmp/electronics-movie/panel*.png' -vf crop=920:792 -c:v libx264 -crf 16 -preset fast -pix_fmt yuv420p -movflags +faststart "$A/transfer.mp4"
```

[attached]: ../../../../../../../art_source/industrial_cores/large/manufacturing/electronics-assembly/attached.png
[yard]: ../../../../../../../art_source/industrial_cores/large/manufacturing/electronics-assembly/yard.png
[joint]: ../../../../../../../art_source/industrial_cores/large/manufacturing/electronics-assembly/joint.png
[gallery]: ../../../../../../../art_source/industrial_cores/large/manufacturing/electronics-assembly/gallery.png
[benches]: ../../../../../../../art_source/industrial_cores/large/manufacturing/electronics-assembly/benches.png
[pair]: ../../../../../../../art_source/industrial_cores/large/manufacturing/electronics-assembly/pair.png
[merge]: ../../../../../../../art_source/industrial_cores/large/manufacturing/electronics-assembly/merge.png
[cell]: ../../../../../../../art_source/industrial_cores/large/manufacturing/electronics-assembly/cell.png
[mounted]: ../../../../../../../art_source/industrial_cores/large/manufacturing/electronics-assembly/attached.blend
[unit]: ../../../../../../../art_source/industrial_cores/large/manufacturing/electronics-assembly/electronics-assembly.blend
[movie]: ../../../../../../../art_source/industrial_cores/large/manufacturing/electronics-assembly/transfer.mp4
[checks]: ../../../../../../../art_source/industrial_cores/large/manufacturing/electronics-assembly/checks.json
[glb]: ../../../../../../../art_source/industrial_cores/large/manufacturing/electronics-assembly/game-core-checks.json
[game-yard]: ../../../../../../../art_source/industrial_cores/large/manufacturing/electronics-assembly/game-yard.png
[game-port]: ../../../../../../../art_source/industrial_cores/large/manufacturing/electronics-assembly/game-port.png
[game-full]: ../../../../../../../art_source/industrial_cores/large/manufacturing/electronics-assembly/game-full.png
