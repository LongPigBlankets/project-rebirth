# Press G4 TL5 detail revision — independent review

Date: 2026-11-17. Reviewer: independent agent `press_review`.

**Verdict: ready for owner review** of the posed G4 v23 appearance. **Not ready for installation:** terrain contrast and grade silhouette remain below their thresholds. No unresolved critical or major geometry/detail defect was found in the final views and scoped source checks.

## Scope and evidence

G4-only detail pass following the approved bottom-loading HIP concept, retaining the 12 × 6 m footprint and TL5 identity. Earlier original-brief top-lid motion prose is superseded by the approved bottom-loading layout, as recorded in `build/design-as-built.json`. This is not installation approval or production-cycle certification.

Paths below are relative to the repository root. Final source: `.asset-image/presses-2026-11-17/builds/g4-v23/press_g4.blend`. Final images: `.asset-image/presses-2026-11-17/renders/g4-v23/press_g4-{front,reverse,mechanism}.png`.

## Open findings

| ID | Severity | Lens | Evidence | Required correction |
|---|---|---|---|---|
| G4-P1 | Major — promotion gate | Runtime legibility | `.asset-image/presses-2026-11-17/runtime-g4-v23/legibility_test.log`: G4 terrain luminance separation is 0.06 against 0.10. Family results also retain G1/G2 at 0.06 and G3 at 0.01; 24 checks, 4 failures. | Before installation, resolve terrain readability with a reviewed treatment compatible with the approved materials, or record an explicit owner exception. Studio appearance does not establish a runtime legibility pass. |
| G4-P2 | Major — promotion gate | Grade progression | `.asset-image/presses-2026-11-17/runtime-g4-v23/ladder_test.log`: G3/G4 silhouette separation is 10% against 20%. Earlier G1/G2 and G2/G3 failures remain; total 43 checks, 3 failures. | Meet the exact silhouette target and rerun the test before promotion, or record an explicit owner exception. Neither added detail nor the rounded G1/G2 display constitutes a pass. |

Counts: 0 critical, 2 major promotion findings, 0 additional minor findings. Owner appearance approval remains pending. No threshold waiver is implied.

## Earlier findings and correction status

| Finding during this revision | Status | Final evidence |
|---|---|---|
| Recovery motor and compressor axes differed in height and had an unbridged axial gap. | Fixed | `press_builder.py` now centres both at y=1.05; `press_g4_detail.py` adds `RecoveryCouplingShaft`, guard and mounted feet. Final mechanism/reverse views show a supported connected drive. |
| Gas recovery ended at the heat exchanger without a link back into the compressor. | Fixed | Helper `HXRecoveredGas` and normal-axis inlet/outlet seats join HX to the front compressor head; bottle supply still enters separately through the rear head. Routes checked against source coordinates. |
| Return line skimmed the HX rear edge instead of entering a normal nozzle. | Fixed | Builder `RecoveryReturn` rises behind the HX at z=-2.0 and turns in Z into its rear face at z=-1.675; helper adds the flange. Visible in final reverse view beside the motor. |
| Handling plate radius matched the reaction-ring bore with no clearance. | Fixed | Helper `ClosureHandlingPlate` radius is 0.36 m against reaction-ring bore radius 0.38 m. Retainer hardware also remains within that clearance. This coordinate check does not certify a complete lift cycle. |
| Right bottle-header bracket did not reach the header. | Fixed | `BottleHeaderStand` now braces from posts x=4.19/5.49 to clamps x=4.39/5.27, both within the actual pipe span. Final mechanism image shows mounted header clamps. |
| Oven used hinges on both sides and, after hollowing, had open gaps around the closed door. | Fixed | Builder has a hollow panel enclosure and fixed front jamb/header/sill; helper provides hinges on one side and opposite latches/handle. Final front view shows a fitted closed perimeter and separate glazing. |
| Rear yoke plates had inward-facing/hidden fasteners. | Fixed | `g4_panel` offsets fasteners outward on back/front faces. Final reverse view shows exposed fasteners on rear yoke and cabinet service panels. |
| Door side stiles and full-width upper/lower panels generated black coplanar patches. | Fixed in v23 | Builder upper/lower infills are now 0.60 m wide between the stiles. Final front/mechanism images clear the four black corner patches present in v22. |
| Recovery crossmembers overlapped uprights on the same face plane, producing black square patches. | Fixed in v23 | Builder crossmembers are shortened to 2.22 m between upright inner faces. Final mechanism image clears the joint patches visible in v22. |
| Shroud fittings and HX support needed fitted seats rather than floating/intersecting hardware. | Fixed | Current helper fits shroud fittings to its taper, seats hatch hinges, and uses left/front HX supports clear of the motor envelope. Final front/reverse/mechanism images show these corrections. |

## Checks actually performed

- Read the reviewer protocol, approved G4 concept, as-built motion-scope record, G4 shared-builder sections and the complete G4 detail helper. Compared concept and old v9 appearance with intermediate v21/v22 and final v23.
- Inspected all three final Blender images individually. Checked rear fasteners, oven glazing/perimeter, corrected overlap artifacts, fitted gas equipment, robot joint/gripper detail and load-car hardware.
- Checked motor/compressor axes, recovery circuit endpoints, closure/handling radii, header support positions and clear loading/transfer faces against source coordinates. The approved open bottom-loading channel and robot-to-basket transfer face remain visible and unobstructed in the pose.
- Read final `source-check.json`: fresh reopen/source checks pass; 1509/846/760 editable near/medium/far objects and 32 packed images.
- Read final metrics: 120,874 / 46,076 / 21,350 triangles and 31 / 30 / 30 surfaces. Bounds remain within 12 × 6 m, with maximum height 6.45 m.
- Read final runtime logs: contract 36 checks/0 failures; candidate 1121/0. Legibility and ladder failures are retained above. These are recorded producer outputs; reviewer did not run builds, imports or previews.
- Separate editable posed assemblies are retained. This pass does not validate articulated robot joint motion, full loading/locking sweeps, pressure performance, production animations, operational safety or runtime LOD popping.

## Keep

- Chrome wire-wound vessel and substantial dark reaction yoke with restrained orange shroud.
- Distinct bottom-loading basket, separate handling lift and pressure reaction hardware.
- TL5 servo/encoder/gripper details, guarded transfer cell and restrained control displays.
- Connected, supported argon recovery equipment with separate supply/recovery routes.
- Fitted oven, modular cabinets and output inspection station at the revised family detail level.
