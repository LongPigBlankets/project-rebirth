# Elevated conveyor review

[HTML review](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/elevated-conveyors/index.html>)

All 36 variants built at 2m, 4m and 6m absolute carrying-surface heights. Approved decks are rigidly raised, never scaled. Their original low support parts are replaced by grounded, anchored trestles. Four grades for each of single flat, paired flat and single trough; no double trough. Existing 4m length and horizontal footprint reservations retained. Ports remain at local Z ±2m, Y equal to the selected height. The trough keeps its constant-height frame sides and downstream-pointing G3/G4 covers.

The braced support bays are at most 2m high. G1 uses timber with iron collars; G2 steel I-section posts; G3 alloy box posts and knees; G4 heavier posts, satin face plates and stronger knees. Crossing diagonals are offset into separate planes and joined by spacers. The first build had two parallel end diagonals; the final build corrects them to an opposing X. These supports occupy the volume below the conveyor and do not promise vehicle clearance.

40,845 geometry checks passed across every editable asset/LOD: carrying plane, unscaled return loop, four grounded feet, envelope and belt intersections against fixed components (intentional return-idler contact excluded). 2,573 Godot checks passed: all 108 imports/LODs, size/envelope, named ports at four rotations, shader phases and cost ceilings. Primary-author visual review inspected height comparisons, the 6m timber/alloy structures and paired flat grade ladder. Structural load calculations, arbitrary cargo clearance and granular physics are not covered.

Each .blend contains only its own three editable LOD collections. GLBs retain three LODs and named ports. Shared material and texture hashes and Blender version are in manifest.json; Godot version is recorded in runtime checks. No paid image requests or child agents; exact token consumption is unavailable and recorded as null. The scoped source ledger identifies the reused base builders and new conveyor_supports helper.

Visual candidates only. No raised player-placement, height-change transitions, ramps, lifts, power balancing or transport simulation added in this pass. The previously approved ground-level trough is recorded separately in its approval.json. Construction of raised routes should later use the selected height as a port contract, with actual occupied supports included in collision/clearance decisions.

| Family | Grade | Height | Near triangles | Medium | Far |
|---|---|---|---:|---:|---:|
| Single flat | G1 | 2m | 2,448 | 2,284 | 1,548 |
| Single flat | G2 | 2m | 2,940 | 2,512 | 1,608 |
| Single flat | G3 | 2m | 4,656 | 2,836 | 1,932 |
| Single flat | G4 | 2m | 4,628 | 2,892 | 1,940 |
| Single flat | G1 | 4m | 2,712 | 2,500 | 1,764 |
| Single flat | G2 | 4m | 3,204 | 2,728 | 1,824 |
| Single flat | G3 | 4m | 4,920 | 3,052 | 2,148 |
| Single flat | G4 | 4m | 4,892 | 3,108 | 2,156 |
| Single flat | G1 | 6m | 2,976 | 2,716 | 1,980 |
| Single flat | G2 | 6m | 3,468 | 2,944 | 2,040 |
| Single flat | G3 | 6m | 5,184 | 3,268 | 2,364 |
| Single flat | G4 | 6m | 5,156 | 3,324 | 2,372 |
| Paired flat | G1 | 2m | 2,888 | 2,612 | 1,812 |
| Paired flat | G2 | 2m | 3,380 | 2,840 | 1,872 |
| Paired flat | G3 | 2m | 5,096 | 3,164 | 2,196 |
| Paired flat | G4 | 2m | 5,068 | 3,220 | 2,204 |
| Paired flat | G1 | 4m | 3,152 | 2,828 | 2,028 |
| Paired flat | G2 | 4m | 3,644 | 3,056 | 2,088 |
| Paired flat | G3 | 4m | 5,360 | 3,380 | 2,412 |
| Paired flat | G4 | 4m | 5,332 | 3,436 | 2,420 |
| Paired flat | G1 | 6m | 3,416 | 3,044 | 2,244 |
| Paired flat | G2 | 6m | 3,908 | 3,272 | 2,304 |
| Paired flat | G3 | 6m | 5,624 | 3,596 | 2,628 |
| Paired flat | G4 | 6m | 5,596 | 3,652 | 2,636 |
| Trough | G1 | 2m | 3,184 | 2,676 | 1,908 |
| Trough | G2 | 2m | 3,604 | 2,832 | 1,896 |
| Trough | G3 | 2m | 5,476 | 3,124 | 2,188 |
| Trough | G4 | 2m | 5,764 | 3,308 | 2,324 |
| Trough | G1 | 4m | 3,448 | 2,892 | 2,124 |
| Trough | G2 | 4m | 3,868 | 3,048 | 2,112 |
| Trough | G3 | 4m | 5,740 | 3,340 | 2,404 |
| Trough | G4 | 4m | 6,028 | 3,524 | 2,540 |
| Trough | G1 | 6m | 3,712 | 3,108 | 2,340 |
| Trough | G2 | 6m | 4,132 | 3,264 | 2,328 |
| Trough | G3 | 6m | 6,004 | 3,556 | 2,620 |
| Trough | G4 | 6m | 6,292 | 3,740 | 2,756 |

## Single flat, 2m

![G1–G4](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/elevated-conveyors/build-v2/godot/flat_single-2m-ladder.png>)

## Single flat, 4m

![G1–G4](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/elevated-conveyors/build-v2/godot/flat_single-4m-ladder.png>)

## Single flat, 6m

![G1–G4](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/elevated-conveyors/build-v2/godot/flat_single-6m-ladder.png>)

## Paired flat, 2m

![G1–G4](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/elevated-conveyors/build-v2/godot/flat_double-2m-ladder.png>)

## Paired flat, 4m

![G1–G4](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/elevated-conveyors/build-v2/godot/flat_double-4m-ladder.png>)

## Paired flat, 6m

![G1–G4](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/elevated-conveyors/build-v2/godot/flat_double-6m-ladder.png>)

## Trough, 2m

![G1–G4](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/elevated-conveyors/build-v2/godot/trough_single-2m-ladder.png>)

## Trough, 4m

![G1–G4](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/elevated-conveyors/build-v2/godot/trough_single-4m-ladder.png>)

## Trough, 6m

![G1–G4](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/elevated-conveyors/build-v2/godot/trough_single-6m-ladder.png>)
