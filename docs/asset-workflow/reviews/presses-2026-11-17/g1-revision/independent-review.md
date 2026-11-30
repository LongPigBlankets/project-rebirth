# Press G1 owner-requested revision — independent review

Verdict: **ready for owner review** of the v12 posed asset. The material, conveyor-era and functional-detail objections are addressed. **Not ready for installation:** terrain contrast and grade silhouette remain below the promotion targets.

This is a new G1 review. The prior four-grade report is preserved and is not installation approval.

## Outstanding promotion findings

| ID | Severity | Lens | Evidence | Required correction |
|---|---|---|---|---|
| G1R02 | Major | Runtime legibility | `runtime-v12/preview-report.json` / `legibility_test.log`: strategy terrain contrast0.06 versus0.10;12 checks,1 failure. | Resolve before installation or obtain an explicitly recorded exception. Retain the owner-requested G1 material identity; do not silently bleach the exact reference finishes or lower the threshold. |
| G1R03 | Major | Grade progression | `runtime-v12/ladder_test.log`: G1/G2 silhouette difference19% versus20%;23 checks,1 failure. | Resolve grade silhouette before promotion or record an explicit owner-approved exception. This visual review does not waive the gate. |

## Revision finding re-check

| ID | Status | Evidence |
|---|---|---|
| G1R01 — Unsupported carrying canvas | Fixed in v12 | `early_belt()` now provides an iron slider bed atY.776, thickness.025, and transverse supports; canvas inner carrying face is approximatelyY.788. Lower return remains nearY.54, clear of the bed. |

## Owner objections checked

| Objection | Status at v12 | Evidence |
|---|---|---|
| Conveyors too advanced | Addressed, including carrying support | `early_belt()` uses the installed G1 canvas image, timber trestles/drums, plain iron bearings, tension screws and a hand crank. No polished roller conveyor or electric motor remains on G1. |
| Materials do not match other G1 manufacturing assets | Addressed | `early_finishes()` uses exact `ForgedIron`, `WorkingSteel` and `FineConcrete` with no albedo amplification; limits working steel to journals/shafts/working faces. Matches roles in `forming_finishes.rolling_g1`. Final metrics list the corresponding shared local tokens rather than the earlier bright PressIron/PressSteel tokens. |
| Sparse, below mockup detail | Substantially addressed | Thicker helve/head, riveted straps, split-bearing studs/flanges, stronger piers, masonry bond, forge arch/hood seams/latches, actual bench vice screw/jaws, toolboard, die fitting bench, quench angles/drain/tongs, open pail and Oliver treadle linkage. These are functional assembly details, not solely loose filler props. |

## Engineering checks and limits

- Cold billets lie on canvas; the only glowing stock remains inside the forge. The helve/anvil and quench are separate manual workstations. A separate iron hot-work rest is now placed between forge and anvil atX−3.32..−2.84,Z.36...98; no hot stock is shown resting on canvas.
- Raised cam centreY2.80 and follower centreY2.13/radius.07 keep nominal contact atY2.20 after thickening the helve. Parallel reduction axes are retained. No complete kinematic sweep was performed.
- The Oliver anvil now sits beneath the head atZ2.10, on a separate pedestal; the revised treadle link is visible.
- Workbench/vice/tool controls remain at plausible working height; new furniture stays inside the existing12×6m footprint. No installation or production animation is approved.

## Checks actually performed

- Read `forming_finishes.py` rolling G1 roles, `flat_conveyor_builder.py` G1 construction, `workshop_finishes.py`, workshop bench/vise/anvil source, `press_g1_detail.py`, relevant G1/shared-builder edits and belt/bearing helpers.
- Inspected approved Press G1 concept and rejected earlier renders; inspected v11 front/reverse plus final v12 front/mechanism images under `.asset-image/presses-2026-11-17/renders/`.
- Inspected installed-style references `.asset-image/rolling-mill-finishes/preview-g1-v4/captures/rolling_mill-sw.png` and `.asset-image/workshop-finishes/preview-v2/captures/workshop-sw.png`.
- Read v12 metrics/source checks:39,670/23,114/16,038 triangles near/medium/far; style and coverage problem lists empty; fresh-source reopen check passed with971 editable near objects.
- No builds, previews, source edits or installs performed by reviewer. Read final revision receipt and runtime evidence: contract36/0 and candidate549/0 pass; contrast and silhouette fail as recorded above. Nothing is installed.

## Keep

- Exact dark industrial material roles and restrained machined faces.
- Canvas/timber cold-stock handling with plain bearings and manual adjustment.
- Heavier helve and the now substantial split-bearing/pier assemblies.
- Forge masonry and purposeful workshop/maintenance detail.
- Existing cam, pipe, port and access corrections; no complete-motion claim.


## v13 conveyor-reference correction addendum

Verdict: **ready for owner visual review** of the corrected conveyor construction. This scoped addendum supersedes the earlier canvas/timber conveyor recommendation and its support finding; the owner clarified that Press G1 must follow raw-iron G1 forming conveyors. Previous text is retained as review history.

- **Corrected:** `tools/blender/press_g1_detail.py:24` now builds exposed black-iron cylinders, plain axle pins/bearings and open iron girders, legs, cross ties and soleplates. Roller crowns remain at0.80m. No canvas carrying surface, belt-return run, slider bed, end drums, take-ups or conveyor hand crank remain.
- **Reference checked:** `tools/blender/forming_builder.py:250` (`fixed_table`) and the G1 drawing inlet/outlet cradles around line698 use exposed transverse rollers over open frames. This is the applicable owner-corrected reference; the standalone canvas flat-conveyor family is not the selected Press G1 style.
- **Preserved:** exact dark iron material roles, thicker helve and bearing assemblies, forge/bench/vice/tooling/quench detail and separate iron hot-work rest. Canvas-like belts visible overhead are line-shaft power-transmission belts, not stock conveyors.
- **Evidence inspected:** v13 front and reverse renders in `.asset-image/presses-2026-11-17/renders/g1-v13/`, revised `early_rollers()` source, relevant forming reference source, final metrics and fresh-source reopen report. Source check passed with1068/762/687 editable near/medium/far objects; style/coverage problem lists are empty.
- **Scope:** no new critical, major or minor finding in this conveyor correction. No reviewer build or installation. Final v13 runtime report reviewed: contract36/0 and candidate543/0 pass; terrain contrast0.06 and G1/G2 silhouette19% remain below their targets. Earlier promotion findings remain open and are not waived. Production animation remains unauthored.
