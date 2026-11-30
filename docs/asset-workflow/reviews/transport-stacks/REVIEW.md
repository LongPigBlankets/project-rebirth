# Shared transport stack review

[HTML review](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/transport-stacks/index.html>)

Six candidate layouts use the owner-approved 0.8/2.8/4.8/6.8m levels. One route per slot; paired flat is one route; four routes maximum. One four-post rack replaces all independent full-height supports. Crossheads and carriers are removable per occupied tier. No fifth under-slung route or paired trough. Sparse occupancy keeps empty tiers empty. Narrow layouts reserve 2×4m; any paired flat makes the common reservation 4×4m.

Author review, not independent. Inspected the Blender mixed-stack render and Godot near/reverse/end views of mixed utilities, G1–G4 conveyors, wide mixed routes and sparse occupancy, plus medium/far reductions. The first build caught rack-post overlap with G4 drive electronics/status lights; posts moved 3cm outward and base plates narrowed by 4cm, retaining the footprint. The final geometry checks pass. Numeric slot indices are canonicalized to integers to prevent JSON floats bypassing duplicate-slot checks.

86,724 geometry checks; 1,254 Godot checks, zero failures. Checks cover grounded shared feet, unscaled belt loops, tier separation, central goods clearance against rack geometry, all route geometry against columns/side braces, selected LOD visibility, UV/weathering, independent route phases and ports rotated in four orientations. Fixed carrier-to-body contacts are intentional. These checks are not exhaustive structural, maintenance-access or arbitrary cargo-size certification. Runtime costs are measured geometry/surface counts, not GPU timings. Material consolidation and instancing remain desirable before widespread placement.

| Layout | Near triangles | Medium | Far | Near surfaces |
|---|---:|---:|---:|---:|
| Alternating belts and pipes | 44,792 | 25,500 | 15,468 | 25 |
| Four conveyors · G1–G4 | 14,216 | 9,196 | 6,980 | 28 |
| Paired flat with narrower routes | 39,144 | 21,092 | 13,052 | 30 |
| Pipes beneath conveyors | 44,560 | 25,540 | 15,460 | 26 |
| Four separate pipe routes | 74,960 | 41,744 | 24,016 | 23 |
| Empty middle levels | 28,252 | 15,808 | 8,888 | 13 |

Shared placement contract and visual helper are ready for later game integration; this pass installs no new player-buildable stack. Direct connections require the same height. The legacy pipe ground datum is 0.65m, so a 0.15m transition is still required. Only this rack extends pipes to 6.8m; the separate standalone support limit remains 5m. Existing 2/4/6m conveyors are preserved as standalone variants. Preview scenarios reuse installed G2/G4 pipes, approved G1–G4 conveyor decks and G4 triangle collars. The contract allows G1–G4, but a complete rack variant library and G1/G3 pipe examples are not produced here.

Artifacts include scoped editable Blender files, per-tier meshes in three-LOD GLBs, source/texture hashes and Blender/Godot versions. No child agents or paid image requests. Exact assistant token consumption is unavailable (null). First build required one geometry repair; final build is build-v2. Owner approved; exact artifacts saved in assets/transport/approved-stacks, with no gameplay placement enabled.

## Alternating belts and pipes

![Alternating belts and pipes](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/transport-stacks/build-v2/godot/mixed_utilities-near.png>)

## Four conveyors · G1–G4

![Four conveyors · G1–G4](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/transport-stacks/build-v2/godot/four_conveyors-near.png>)

## Paired flat with narrower routes

![Paired flat with narrower routes](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/transport-stacks/build-v2/godot/wide_mixed-near.png>)

## Pipes beneath conveyors

![Pipes beneath conveyors](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/transport-stacks/build-v2/godot/pipes_below_belts-near.png>)

## Four separate pipe routes

![Four separate pipe routes](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/transport-stacks/build-v2/godot/four_pipes-near.png>)

## Empty middle levels

![Empty middle levels](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/transport-stacks/build-v2/godot/sparse_stack-near.png>)
