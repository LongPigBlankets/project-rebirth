# Cable review

[Open the review](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/cables/index.html>).

One black overhead cable finish connects matching phase/subconductor markers on the G1–G4 pylon ladder. Three phases throughout; G2–G4 add two shield wires. G3/G4 have spacers within each conductor bundle. Sag follows a parabolic visual approximation with exact endpoints, including unequal support heights. No new cable grade ladder.

| Pylon | Voltage | Total wires | Example span | Cable-only near triangles, excluding spacers |
|---|---|---:|---:|---:|
| G1 | unrated timber | 3 | 26m | 912 |
| G2 | 100 kV | 5 | 36m | 2,000 |
| G3 | 400 kV | 8 | 48m | 4,224 |
| G4 | 800 kV | 20 | 60m | 13,120 |

![Overhead G3](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/cables/build-v3/overhead-g3-near.png>)

Underground routes use 44mm-diameter pale-grey light threads, versus the pipe overlay's 180mm body diameter. They use straight segments with sharp route vertices, no elbow fitting or pipe marker. A subtle wider halo reuses the existing underground pipe shader. Nodes retain their actual depth and start hidden; the review lowers its floor to expose them.

![Underground](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/cables/build-v3/underground-threads.png>)

The underground factory rejects unknown/non-finite/zero/negative voltage and **every voltage ≥100kV**. It accepts positive values strictly below 100kV. The 20kV underground examples are demonstration inputs, not a newly assigned G1 pole rating.

## Runtime API

`scripts/cables/cable_visual.gd` is the reusable source. `create_overhead(a, b, lod)` accepts dictionaries with `grade` and upright, unscaled `Transform3D` values. Transforms and underground path points use the returned node's parent coordinate system. Both supports must have matching grade and phase orientation along the same local line axis. Invalid requests return null; `overhead_error` describes why.

`create_underground(points, nominal_kv, overlay_visible=false)` calls the strict voltage validator before creating any mesh. `underground_error` is also available to future placement/load validation. The supplied path represents explicit route geometry, not a connection graph. Independent crossing paths are not implicitly electrically joined.

Cable meshes batch all conductors into one surface; bundle spacers add one surface. Near/medium/far reduce radial and longitudinal samples. The GLB and Blender files are static review snapshots; dynamic routes should be generated through the runtime helper.

## Verification and scope

4,918 headless checks passed, including endpoint identity, all four rotations, same-phase/other-phase wire separation, downward sag, malformed routes, mismatched grades and the exact 100kV boundary. The rendering harness separately compares wire endpoints with the actual imported pylon markers. Godot captures cover all grades/LODs, side views and unequal support heights. Blender independently imports the four GLBs and checks black non-emissive cable material, UVs and triangle cost. Author reviewed the renders; no independent agent review was used.

Visual implementation only: player placement, power flow, persistence, terrain occlusion/cutaway and terrain/obstacle clearance remain integration work. Span sag does not solve line tension or wind. No underground high-voltage exception exists in the helper. The limit is the owner's game rule.

## Reproduction

Run the headless `tests/cables/cable_visual_test.gd` with an output report path. Run `tests/cables/cable_visual_capture.gd` through `AGENT_GODOT_WINDOW=1 godot` with the approved pylon build directory and a fresh cable review directory. Run `tools/blender/cable_review_sources.py` in background Blender on that directory, then `tools/package_cable_review.py`. The accepted pylon source is `pylons/build-v2`; its anchors are recorded in `data/catalog/cable_visuals.json`.
