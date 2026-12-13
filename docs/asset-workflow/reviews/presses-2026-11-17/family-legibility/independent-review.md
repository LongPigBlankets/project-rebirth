# Press family contrast and silhouette — independent review

Date: 2026-11-17. Reviewer: independent agent `press_review`.

**Verdict: ready for owner review.** The final family clears the previously failing terrain-contrast and adjacent-silhouette gates. No unresolved critical, major or minor findings remain from this scoped revision. **Installation remains pending owner approval of these revised appearances**, as explicitly requested.

## Final artifact set

All paths are relative to the repository root, under `.asset-image/presses-2026-11-17/` unless stated otherwise.

| Grade | Build | Reviewed Blender views | Actual maximum height |
|---|---|---|---|
| G1 | `builds/g1-v27` | `renders/g1-v27`: front/reverse | 4.380 m |
| G2 | `builds/g2-v30` | `renders/g2-v29`: front/reverse, reused with equivalence receipt | 7.185 m |
| G3 | `builds/g3-v27` | `renders/g3-v27`: front/reverse | 6.327 m |
| G4 | `builds/g4-v30` | v27 front/reverse plus final v30 reverse for the sole internal-baffle correction | 7.950 m |

G2 v30 changes grade-scoped runtime material names; `builds/g2-v30/render-equivalence.json` records matching geometry/accessor bytes, transforms, PBR parameters and texture bytes versus v29, ignoring names/metadata. This reviewer read that receipt and inspected the reused images; did not rerun its comparison script.

## Findings

| Severity | Evidence | Required correction |
|---|---|---|
| None open | Final views, scoped geometry checks and passing final runtime logs below | None within this review scope. Obtain owner appearance approval before installation. |

## Previous findings and final status

| Concern | Status and evidence |
|---|---|
| All four terrain contrasts below 0.10 | **Fixed.** `runtime-family-v30/legibility_test.log` passes 24/24 checks. Approximate G1/G2/G3/G4 contrast is 0.11/0.14/0.11/0.11 from reported strategy luminance versus ground. Actual threshold comparisons pass without relying on rounded display. |
| Adjacent silhouettes below 20% | **Fixed.** `runtime-family-v30/ladder_test.log` passes 43/43, with displayed adjacent differences 23% / 21% / 22%. G2 has taller guide standards/board, G3 a taller accumulator bank/gallery, G4 a longer HIP chamber and taller thermal plenum. These are real geometry changes; test thresholds remain unchanged. |
| G2 lighter cabinet lost its accent role, then shared runtime material names suppressed the requested finish | **Fixed.** Final G2 uses scoped iron/coated-cabinet materials, retaining the cabinet role and iron roughness. Final family legibility checks, including accents, pass; no factory/test logic change is claimed. |
| G3 new gallery had a toe plate across its access opening | **Fixed.** `press_legibility.py` removes the old continuous toe plate and guards only the remaining outer section. West z[-1,0] remains an open metre-wide connection to the original crown deck. Final G3 views show a connected route. |
| G3 rear gallery posts/knees crossed the elevated hydraulic return | **Fixed.** Rear posts moved to z=-2.90 and rear knees start at y3.92, above the return at y3.65/z=-2.75. Front supports at z=-.55 clear roller-table channels and filters. Source coordinates and final reverse view checked. |
| G4 oven roof splice filled the added plenum with a thick solid block | **Fixed.** Upper roof is translated rigidly; wall panels extend separately, with internal partition/baffles. Door/robot transfer height stays unchanged. |
| G4 tall thermal section needed roof access | **Fixed.** West ladder faces +X into the roof through a 0.70 m guard opening. Top rung y5.65 steps to roof y5.875; extended rails provide handholds. Final views show a forward exit rather than a sideways dismount. |
| G4 internal rear baffles protruded through the rear casing | **Fixed in v30.** Rear baffle centre is z=-2.08; its rear edge -2.165 is inside the wall inner face -2.175. Final v30 reverse image clears the thin external lines visible in v27. |
| Extended geometry left old engineering dimensions/routes in receipts | **Addressed.** Author records the 4.2 m G2 lifting board and identifies legacy route coordinates as pre-extension design data. Final geometry, rather than those old coordinates, is used for this review. |

## Evidence and checks performed

- Read the actual `tests/ladder_test.gd` and `tests/legibility_test.gd` logic. Silhouettes use whole-building masks cropped/resized to 64 × 64; detail or uniform scale alone does not establish distinct shapes.
- Read `press_legibility.py`, relevant shared-builder and grade-helper code through iterations. Checked extension boundaries, G4 regenerated winding pitch/shroud fitting, G3 gas-cap/rack relationships, pressure/return separation, gallery support clearances, oven roof/baffles and ladder orientation.
- Inspected the Blender views listed above and the final `runtime-family-v30/captures/batch-lineup-strategy.png`. Dark structural machinery and early raw-iron rollers remain legible against the lighter paving; later steel floors retain their tread. The increased heights and thermal/gallery additions are meaningful appearance changes requiring the requested owner review.
- Read all four final source-check reports: fresh source reopen checks pass. Editable near/medium/far object counts are G1 1068/762/687, G2 1193/797/714, G3 1710/1024/930, G4 1644/937/851.
- Read final metrics: near triangles G1/G2/G3/G4 = 41,962 / 42,574 / 104,718 / 146,610; surfaces = 21 / 21 / 30 / 32. All footprints remain 12 × 6 m. The G2/G4 height contracts explicitly change to 7.4/8.0 m; the existing 8 m roof limit is retained.
- Read final runtime logs: asset contract **36/36**, candidate **1146/1146**, legibility **24/24**, ladder **43/43**. These are producer-run outputs inspected independently; this reviewer did not build, run previews or modify runtime/tests.
- Prior grade-specific detail findings remain fixed in the inspected poses. This report supersedes their open contrast/silhouette findings for this exact final set only. Separate editable posed assemblies remain the scope; full robot articulation, production cycles, pressure calculations and complete motion sweeps are not certified.

## Keep

- Four distinct mechanical identities and the 12 × 6 m port/footprint contract.
- Dark raw iron/wood/brick for early machinery, controlled alloy/chrome and modern cabinets for later grades.
- G2 drive/roll level, G3 open die-car exit and separate hydraulic circuits.
- G3 connected maintenance gallery and G4 ladder-facing roof opening.
- G4 separate handling lift and pressure reaction system, with regenerated winding on the taller vessel.
