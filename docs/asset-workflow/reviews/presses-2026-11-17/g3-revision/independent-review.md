# Press G3 detail revision — independent review

Date: 2026-11-17. Reviewer: independent agent `press_review`.

**Verdict: ready for owner review** of the posed G3 v20 appearance. **Not ready for installation:** terrain contrast and grade silhouette still fail. No unresolved critical or major mounting/routing issue was found in the revised geometry inspected here.

## Scope and evidence

G3-only detail revision against the approved concept and the newly detailed G1/G2 standard. The approved 12 × 6 m four-column press layout, separate hydraulic circuits, open die-cart exit and ladder approach remain the baseline. This review does not approve installation, full-cycle motion or other grades.

Paths are relative to the repository root. Final source: `.asset-image/presses-2026-11-17/builds/g3-v20/press_g3.blend`. Final front/reverse/mechanism images: `.asset-image/presses-2026-11-17/renders/g3-v20/`.

## Open findings

| ID | Severity | Lens | Evidence | Required correction |
|---|---|---|---|---|
| G3-P1 | Major — promotion gate | Runtime legibility | `.asset-image/presses-2026-11-17/runtime-g3-v20/legibility_test.log`: G3 ground luminance separation is 0.01 against 0.10. The G1/G2 comparisons also fail at 0.06; total 18 checks, 3 failures. | Resolve terrain readability before installation through a reviewed treatment compatible with the requested dark structural materials, or record an explicit owner exception. The studio-render verdict does not establish runtime readability. |
| G3-P2 | Major — promotion gate | Grade progression | `.asset-image/presses-2026-11-17/runtime-g3-v20/ladder_test.log`: G2/G3 silhouette separation is 10% against minimum 20%. The preceding G1/G2 pair also fails the exact threshold despite rounding to 20%; total 33 checks, 2 failures. | Resolve exact silhouette separation before promotion and rerun the test, or record an explicit owner exception. Do not present detail density or material differences as a passed silhouette check. |

Counts: 0 critical, 2 major promotion findings, 0 additional minor findings. Owner appearance approval remains pending.

## Earlier findings and correction status

| Finding during this revision | Status | Final evidence |
|---|---|---|
| Accumulator header was unconnected and lay inside the reservoir envelope. | Fixed | `press_builder.py:344` places the header at z=-2.70; `press_g3_detail.py:79` connects through a west riser at x=1.80 into the existing pressure route. Final reverse image shows the header outside the bottle bank/tank; return remains a separate elevated circuit. |
| Pressure-header support posts passed through the pump/coupling axis. | Fixed | Helper line 75 places uprights at z=-1.15, brackets above motors and bottoms at reservoir roof y=1.50. Final mechanism image, right side, shows seated supports clear of the motor/pump axes. |
| Return bridge post coincided with the descending return pipe. | Fixed | Helper line 117 offsets posts to z=-2.88 with standoffs to the pipe at z=-2.75. Final reverse image, outer rear right corner, shows the independent support. |
| Pressure-riser bracket ends and service-platform braces had no real frame seats. | Fixed | Helper lines 111–115 provide a fixed stanchion with a footing; lines 173–175 attach platform braces to crown root seats. These avoid adding collars across the moving guide-column span. |
| Manipulator chrome rods were hidden inside full-length cylinder barrels. | Fixed | `press_builder.py:414` ends barrels at the gland; helper lines 143–145 provides exposed rods on matching cylinder axes. Final front image, manipulator, shows separate barrel/rod geometry and routed hoses. |
| Hydraulic trim actuator lacked the ram between cylinder and slide. | Fixed | Helper line 156 bridges y=1.67 to 1.91; final mechanism image shows a connected actuator/slide assembly. |
| Furnace lift chain terminated freely behind the front shaft. | Fixed | Helper lines 190–199 extends the chain through rear sheaves to guided weights, with rear shaft brackets and bearings. Final reverse image, furnace top and rear, shows the completed supported balance arrangement. |
| Original G3 was materially pale and sparse relative to revised G1/G2. | Addressed for owner review | Final images show dark structural iron, retained chrome rods, fitted guide caps/gland studs, crown fasteners, shaped tooling, supported hydraulic hardware, instrument/control faces and usable maintenance tooling. These add mechanical meaning rather than unrelated props. |

## Checks actually performed

- Read the reviewer protocol, approved G3 concept brief, relevant shared-builder sections and the complete new G3 helper, including iterative coordinate checks for the findings above.
- Inspected the approved G3 concept, prior G3 v10 front, and all three final v20 Blender views individually. Compared their functional detail with G1 v14 and G2 v17 reviewed in this batch.
- Verified pressure/header continuity and separate return routes from source coordinates; checked support positions against pump, reservoir, accumulator and frame envelopes. Checked exposed actuators, furnace lift connections, visible die-cart clearance and aligned ladder access in the final pose.
- Read final `source-check.json`: fresh reopen/source checks passed; 1653/967/873 editable near/medium/far objects, 30 packed images.
- Read final metrics: 100,674 / 48,930 / 26,826 triangles and 29 / 27 / 27 surfaces. Bounds stay within the 12 × 6 m footprint, maximum height 6.327 m against 7 m.
- Read final runtime logs: contract 36 checks/0 failures; candidate 818/0. Retained legibility and silhouette failures above. These are recorded producer outputs; this reviewer did not run builds, imports, previews or tests.
- No full kinematic sweep, production animation, pressure calculation, LOD-pop inspection or operational safety certification is claimed. The approved source remains separate editable posed assemblies; legacy motion prose is not proof of animated capability.

## Keep

- Four-column load path, prominent orange crown/prefill tank and distinct exposed hydraulic mechanism.
- Dark structural iron with working surfaces and chrome rods kept readable.
- Separate accumulator/pressure and return circuits with seated supports.
- Open die-car exit and ladder-facing service landing.
- Functional tooling, actuator details, maintenance fittings and controls at the G1/G2 detail standard.
