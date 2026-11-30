# Joining G1/G2 material and hydraulic distinction — independent review

Reviewer: /root/joining_g1_review; author: /root. User revision after G2 v9 review.

Verdict: **ready for owner review — final v13**. S01–S05 are fixed; no open critical, major or minor findings. The approved installed G1 is to remain live until the revised appearance receives owner approval. Historical design criteria and findings follow.

## Design review requirements

- G1 timber jib must have enlarged timber sections, a triangulated load path and metal shoes/bolted straps at the slew and suspension joints. Recolouring a slender steel beam as wood is insufficient. Keep the loaded C-riveter, pressure cylinder, accumulator rings, bearing seats and pivot collars metal.
- Timber roller trestles need metal bearing seats/caps and braced feet. Retain bare iron conveying rollers; wood is the stationary support material.
- Revised G2 design is an upright hydraulic three-point bend/proof press, replacing the earlier tensile-bench proposal. It needs a closed H-frame: cylinder secured to the top beam, ram centred above the test bar, bar spanning two separated rollers, and the table attached to both columns.
- The downward ram needs a way to retract: visible return springs with a pressure-release path to tank, or a reversing selector supplying the rod chamber. A release valve alone cannot lift it. Controls, gauge and release valve must be reachable. Reservoir/hand pump and distinct pressure/return routes must connect to real ports without coincident paths.
- Preserve current main alligator crank/rod geometry, material handling, access, existing boundary ports and TL2 appearance; no electrical cabinet or automatic-cycle claim.
- Compare final G1/G2 renders and runtime lineup for actual silhouette/material distinction and verify terrain contrast after darkening G1. Do not install either revised appearance before owner approval.

These are implementation criteria, not claims of unseen defects. Awaiting source/render review. No build, git, Blender or Godot process run; only this record written.

## First source pass (v10 staging)

Read grade-specific material changes, timber jib and roller supports in `tools/blender/joining_builder.py`, and new `g2_proving()` in `tools/blender/joining_g2.py`. Enlarged timber members and metal bearing/collar roles are appropriate. H-frame, two supports, coupon, manual reservoir/pump and separate cylinder ports match the revised design. Findings:

| ID | Severity | Lens | Evidence | Required correction |
|---|---|---|---|---|
| S01 | Major | Hydraulic routing | G1 `Jib_TimberPost` spans x2.09..2.41; supply/return risers remain x2.39/2.11 with radii0.035/0.028 along the post. | Move both risers outside timber faces; update floor headers and swivels without crossing circuits. |
| S02 | Major | Hydraulic routing | G2 `ProofReturn` descends atx1.98,z2.47 through solid table y0.99..1.15 and right roller seat y1.13..1.23. | Route return on an external face clear of table/seat, then under the table to reservoir; support it. |
| S03 | Major | Return load path | G2 spring lugs sit away from central cylinder/crosshead without continuous anchors; author independently identified this before review. | Join upper lugs structurally to fixed cylinder/frame and lower lugs to moving crosshead, preserving spring clearance. |
| S04 | Major | Work contact | G2 rollers bottom1.19 intersect seat tops1.23; ram nose bottom1.405 intersects flat coupon top1.420 and seam1.431. | Seat rollers tangentially or on external axle bearings; raise ram nose to tangent contact (aboutcentre1.486 for radius0.055) unless actual coupon deformation is modelled. |
| S05 | Minor | Pipe support | Highest `ProofPressureStand` at2.28 has bottom2.26 above beam top2.22. | Extend/relocate bracket so it joins the top beam. |

No staged renders yet inspected. Verdict remains **revise** pending these corrections and final visual/runtime review.

## v12 geometry re-review

Inspected `renders/joining-material-split-v12.png`, `g1-v12/joining_g1-reverse.png`, and G2 mechanism/top/reverse views under `g2-v12`. Read final source corrections. **S01–S05 fixed**:

| ID | Closure evidence |
|---|---|
| S01 | Timber post ends3.35m; continuous steel kingpin bridges to slew sleeve. Risers atx2.49/2.01 clear timber, with wider basesx2.60/1.90 clearing the buttressed foot; swivels above timber. Separate main heights preserved. |
| S02 | G2 return on external front face z+0.36 clears table/column and connects reservoir below table. |
| S03 | Upper/lower spring anchor crossbars visibly join cylinder and crosshead. |
| S04 | Roller seats top1.19 match roller bottoms; ram nose bottom1.431 matches coupon seam. Mechanism view shows supported coupon and central die contact. |
| S05 | Upper pressure bracket moved to2.11m on top beam. |

G1 timber/black iron and G2 light cast machinery plus upright hydraulic tester now differ clearly. G2's new right-hand assembly remains separate from the main jaw bite. No new connection, work-contact or access finding. Geometry ready for owner review; v13 material-only darkening and runtime confirmation remain pending. Author reports v12 colour differenceΔE19.2, G2 contrast0.11 and G1 contrast0.07; reviewer has not rerun these measurements.

## Final v13 finish and runtime confirmation

Inspected `renders/joining-material-split-v13.png`. Final G1 dark stone/iron retains readable highlights, warm timber supports and orange hearth accents; G2's lighter cast machinery and upright hydraulic device remain strongly distinct. Geometry is unchanged from the inspected v12 according to author; no visual regression apparent in the final comparison.

Read `runtime-split-v13/preview-report.json` directly: overall passed,36 contract checks,650 candidate checks,11 legibility checks and23 ladder checks, all with zero failures. The report states `installs_into_game:false`; these are staged-preview results. No tests were rerun by reviewer and no live asset was installed.

Final open findings: **0 critical, 0 major, 0 minor**. Ready to show for owner approval. Only this independent review record was modified; no build processes or other repository edits performed. Review remains limited to the authored pose, not a complete production-cycle animation.
