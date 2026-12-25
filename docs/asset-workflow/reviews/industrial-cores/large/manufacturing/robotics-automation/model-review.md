# Robotics & Automation · TL6
[Approved C](c-tall-l.png) · [Computer galleries](d-servers.png) · [Standalone model][unit] · [Mounted model][full] · [Six-second motion study][movie]

## Building

The [northwest bay][attached] holds the [40 × 60 m L][yard] around the two long legs of the assembly conveyor. The rear hall and west wing both have five glazed storeys. Roof fan guards reach 32.15 m. The two 2 mm service recesses on each side of the conveyor are the only projections past the concrete pad.

The yard layout follows C. Both wings use the owner's requested computing interior in place of the sparse test labs. The [upper galleries][servers] alternate racks with three-screen workstations. Recessed panels sit behind projecting jambs and horizontal framing. A lift moves at the end of the west wing. The [reverse view][rear] shows the panel seams, ventilation openings, rear doors, risers, gravel-textured roof membrane, capped parapets, rails and twin-fan plant. The cooling assemblies reuse the design of the installed Electronics Assembly workshop.

## Motion

Play frames 1–144 at 24 fps. The [18 jointed arms][cell] have separate shoulder, elbow and wrist motion. The left-hand fixtures work on rolling chassis, the front arc introduces bodywork and the right-hand fixtures work on finished rovers. The rear spur in C is an inspection queue. These three samples remain parked while the U indexes. The robots are display props. Bodywork and tool installation are staged changes and the vehicles reset between cycles.

The last picker folds on approach to the turntable, which rotates the load to point across the [standard roller outlet][port]. The standalone animation stops within the plot. In the [mounted scene][pair] the rover crosses the wall into the existing core. The mirrored bays use the same 1.52 m high connection.

## Author checks

- [Blender geometry results][checks] cover all four bay positions. Both roller edges and all four services agree within 0.003 mm. Through-pane rays passed at 97 positions on the two inner facades.
- Reopening the mounted file, the check compares the wrist meshes against the other wrists and the displayed vehicles at each frame. The first pass found two contacts. Raising the tools during the index stroke resolved both. All 2,592 wrist checks now pass. The closest vehicle centres on the moving line are 6.24 m apart.
- The folded rover measures 2.678 × 1.981 × 1.889 m. Its highest point at the outlet is 3.409 m above the pad. [Installed core checks][glb] verified the markers, lips, service rings and a 2 m wide clear envelope to 3.46 m elevation for 3 m inside each standard opening.
- The Blender scene contains 425,028 base triangles including linked instances. The Godot export shares linked meshes, bakes vertex colours once and extends the dispatch into the mounted receiver.

## Installed workshop

[Godot courtyard][game-yard] · [Transfer][game-port] · [Four occupied bays][game-full] · [Overhead][game-plan] · [Production review](../recipe-bonuses.html)

The manufacturing inspector offers Robotics & Automation at TL6 on either core. This tier is a catalogue designation, with no separate research prerequisite. The 72-hour construction time, material bill and four-worker limit follow Electronics Assembly. Both job slots support all 142 manufacturing orders. The six medical assembly orders now include the manufacturing cores alongside their existing hosts. G1 robot recovery remains separate.

A matching order runs at 1.5× the same core's normal speed. Eligible products are Industrial, Agri-Forestry and Medical Robots G2–G3, plus Medical Imaging Equipment G1–G4. The shop uses the existing Compute inputs. Godot pauses the arms, lift and conveyor together when the shop stops. The test suite checks the paid construction command, both grades, registration, mirrored bays, moving joints, idle and restart, transfers and two simultaneous medical jobs.

## Rebuild from the project root

```sh
L=tools/blender/industrial_cores/large
A=art_source/industrial_cores/large/manufacturing/robotics-automation
blender -b -t 6 --python-exit-code 1 --python "$L/robotics_court.py" -- yard attached port cell pair rear servers
python3 "$L/robotics_verify.py"
blender -b "$A/robotics-automation.blend" -t 5 --python-exit-code 1 --python "$L/export_core.py"
godot --headless --editor --import
godot --headless --script tests/manufacturing_bays_test.gd -- --audit > /tmp/bays.log
python3 tools/review_manufacturing.py /tmp/bays.log
AGENT_GODOT_WINDOW=1 godot --resolution 1680x1080 --script tests/manufacturing_bays_capture.gd -- --robotics
blender -b -t 6 --python-exit-code 1 --python "$L/robotics_court.py" -- render movie
ffmpeg -loglevel error -framerate 12 -pattern_type glob -i '/private/tmp/ra-movie/frame*.png' -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart "$A/transfer.mp4"
```

[unit]: ../../../../../../../art_source/industrial_cores/large/manufacturing/robotics-automation/robotics-automation.blend
[full]: ../../../../../../../art_source/industrial_cores/large/manufacturing/robotics-automation/attached.blend
[checks]: ../../../../../../../art_source/industrial_cores/large/manufacturing/robotics-automation/checks.json
[glb]: ../../../../../../../art_source/industrial_cores/large/manufacturing/robotics-automation/game-core-checks.json
[movie]: ../../../../../../../art_source/industrial_cores/large/manufacturing/robotics-automation/transfer.mp4
[yard]: ../../../../../../../art_source/industrial_cores/large/manufacturing/robotics-automation/yard.png
[attached]: ../../../../../../../art_source/industrial_cores/large/manufacturing/robotics-automation/attached.png
[port]: ../../../../../../../art_source/industrial_cores/large/manufacturing/robotics-automation/port.png
[pair]: ../../../../../../../art_source/industrial_cores/large/manufacturing/robotics-automation/pair.png
[rear]: ../../../../../../../art_source/industrial_cores/large/manufacturing/robotics-automation/rear.png
[servers]: ../../../../../../../art_source/industrial_cores/large/manufacturing/robotics-automation/servers.png
[cell]: ../../../../../../../art_source/industrial_cores/large/manufacturing/robotics-automation/cell.png
[game-yard]: ../../../../../../../art_source/industrial_cores/large/manufacturing/robotics-automation/game-yard.png
[game-port]: ../../../../../../../art_source/industrial_cores/large/manufacturing/robotics-automation/game-port.png
[game-full]: ../../../../../../../art_source/industrial_cores/large/manufacturing/robotics-automation/game-full.png
[game-plan]: ../../../../../../../art_source/industrial_cores/large/manufacturing/robotics-automation/game-plan.png
