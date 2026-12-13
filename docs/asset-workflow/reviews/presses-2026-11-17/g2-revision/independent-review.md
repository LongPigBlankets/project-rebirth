# Press G2 detail revision — independent review

Date: 2026-11-17. Reviewer: independent agent `press_review`.

**Verdict: ready for owner review** of the staged, posed G2 v17 appearance. **Not ready for installation:** the terrain-contrast and grade-silhouette gates below remain open. No critical or additional major geometry defect was found in this focused revision review.

## Scope and evidence

This is a G2-only review against the owner-approved G1 v14 workshop detail level and the approved G2 concept. It preserves the 12 × 6 m layout, board/drop-hammer identity, ports and operator access. Existing G3/G4 results are not re-certified here.

Paths below are relative to the repository root. Final artifact is `.asset-image/presses-2026-11-17/builds/g2-v17/press_g2.blend`; final images are under `.asset-image/presses-2026-11-17/renders/g2-v17/`.

## Open findings

| ID | Severity | Lens | Evidence | Required correction |
|---|---|---|---|---|
| G2-P1 | Major — promotion gate | Runtime legibility | `.asset-image/presses-2026-11-17/runtime-g2-v17/legibility_test.log:5`: G2 ground luminance separation is 0.06 against 0.10. The G1 comparison also fails at 0.06; the test totals 12 checks, 2 failures. | Before installation, resolve the terrain-legibility gate through a reviewed treatment compatible with the approved dark manufacturing palette, or a properly recorded owner exception. Do not claim this threshold passed or bleach the structural iron silently. |
| G2-P2 | Major — promotion gate | Grade progression | `.asset-image/presses-2026-11-17/runtime-g2-v17/ladder_test.log`: G1/G2 silhouette separation prints 20% but the strict comparison fails; total 23 checks, 1 failure. | Before installation, achieve the exact minimum 20% silhouette difference and rerun the test, or record an explicit owner exception. Rounded display is not a pass. |

Counts: 0 critical, 2 major promotion findings, 0 additional minor findings. Owner appearance approval is also pending.

## Revision findings and correction status

| Earlier concern | Status | Final evidence |
|---|---|---|
| Head-guard rivets lay outside the actual orange plates in v15. | Fixed | `tools/blender/press_g2_detail.py:20–24` uses actual guard centre `gx`; v17 `press_g2-mechanism.png`, both orange roll guards, shows seated rivets and fitted lower flanges. |
| Rear furnace balance shaft had no support down to the furnace frame. | Fixed | Helper lines 97–100 adds rear brackets from the casing and pillow-block bearings. v17 `press_g2-reverse.png`, top of furnace, shows supported front/rear shafts and external balance weights. |
| Clutch route risked crossing the operator landing at shin height. | Fixed | Helper lines 72–76 mounts a pedestal and routes linkage along right/rear edges. v17 mechanism image shows the stair entry and landing open; the grip is reachable from the platform. |
| G2 was sparse and materially disconnected from the revised G1. | Addressed for owner review | Final front/reverse images show dark cast standards, machined guides, split bearing supports, gearbox inspection covers, door-balance hardware, vice trolley, die-fitting cabinet and cooling-table bearings. These are functional additions; the main hammer remains visually dominant. |

## Checks actually performed

- Read the reviewer protocol, G2 detail helper and relevant shared-builder geometry; compared G2 v9 and intermediate v15 front/reverse with approved G1 v14 and the G2 concept reviewed during this batch.
- Inspected all three final v17 Blender images individually: `press_g2-front.png`, `press_g2-reverse.png`, `press_g2-mechanism.png`.
- Checked guard fastener positions, furnace shaft supports/chain endpoints, clutch mounting and perimeter route against source coordinates and final images. Board slot, friction-roll arrangement, stairs and landing remain unobstructed in the inspected pose.
- Read final source-check and revision receipt: fresh reopen/source checks passed; near/medium/far editable-object counts 1193/797/714; 28 packed images.
- Read final contract and candidate logs: 36/36 and 529/529 checks pass. Receipt metrics are 42,574 / 22,254 / 13,678 triangles and 20 / 19 / 19 surfaces; bounds remain within the 12 × 6 m footprint.
- Read final legibility and ladder logs and retained their failures above. Did not run builds, previews or tests independently; these check results are recorded producer outputs.
- This is a posed source review. Separate editable assemblies are present, but no full kinematic sweep or production-cycle animation is claimed or certified. Runtime LOD popping and long-run animation are outside this focused review.

## Keep

- Exact dark `ForgedIron`, limited `WorkingSteel` contact faces and `FineConcrete` bindings; the material relationship now follows G1.
- The visibly taller board hammer, open upper slot and clear friction-roll mechanism.
- Bearing/gearcase supports, fitted guard hardware and supported furnace balance mechanism.
- Open stair/landing and edge-routed operator linkage.
- Functional die-fitting/vice workstations and restrained orange manufacturing panels.
