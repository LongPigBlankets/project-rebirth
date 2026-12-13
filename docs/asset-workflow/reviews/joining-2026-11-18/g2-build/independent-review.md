# Joining G2 independent review — final v9

Reviewer: /root/joining_g1_review; author: /root. 18 November 2026.

Verdict: **ready for owner review**. Final v9 has no open critical, major or minor findings; G2-01–12 are closed. Nine component groups are appropriate, none padded. Historical findings and re-review evidence follow.

| ID | Severity | Lens | Evidence | Required correction |
|---|---|---|---|---|
| G2-01 | Major | Mechanism | `docs/asset-workflow/batches/modules-2/briefs/forming_a.json`, joining_g2 hero and moving_groups: jaw reaches west from east pivot, while HammerFlywheel axis is east-west. An ordinary planar crank/connecting rod needs parallel crank and jaw pivot axes. The approved concept also incorrectly appears to attach the rod at the main pivot. | In the build use parallel north-south/Z axes for jaw pivot, offset jaw lug, crankshaft and rod pins, or model an explicit motion-redirection linkage. Keep the rod attachment away from the main pivot. |
| G2-02 | Major | Material flow | Same brief, `Scale, flux and scrap hopper with chute`: grate between anvils, hopper beneath and chute to y0.80 scrap port. A floor-level collection point cannot gravity-feed that raised mouth. | Raise the collection grate/hopper sufficiently for a continuously descending chute to the0.80m port, with operator access and no collision with drive, or show an actual lifting mechanism. |
| G2-03 | Major | Human access | Same brief, `Brick hood, flue and exhaust branch`: hand damper at3.20m, no access platform or remote operator linkage specified. | Place its operator lever at roughly1.0–1.5m and connect it visibly to the high spindle; preserve distinct exhaust branch and relief-stack paths. |

## Component discipline

| Module | Physical groups | TL / grade | Judgement |
|---|---:|---|---|
| joining_g2 | 9 | TL2 / G2 | Right. Foundation, twin hearths, hood/flue, hammer/drive, scarfing/cooling tooling, flux supply, material transfer, proving rig and scrap removal all serve the process; no padded groups. |

The candidate spec's four capital-component names describe cost categories, not its nine physical assemblies.

## Checks performed

- Read the full authoritative joining_g2 JSON object in `forming_a.json`, candidate G2 in `tools/candidates/joining.json`, G2 concept brief/prompt, and modules-2 reviewer protocol.
- Inspected `.asset-image/joining-2026-11-18/concepts/joining_g2-v1.png` against the planned low jaw, separate hearths and tall chimney arrangement.
- Traced parts, flux, heat, exhaust, mechanical drive and scrap descriptions; compared current G1/G2 candidate footprints and ports.
- The scoped `build_review_repairs` port correction overrides stale prose: mechanical input west[0,2], exhaust output east[3,0]. Both grades now share4×3 tiles and the corresponding heights/classes; inherited south-drive/north-exhaust text must not dictate geometry.
- The G2 static candidate placeholder must be updated if separate articulated source groups are built. No full animation or complete production-cycle claim is accepted by this review.
- No git, Blender or Godot processes run. Only this review record written. Awaiting staged design/source and renders for actual clearance, detail, shape, material and runtime review.

Keep the long low west-facing jaw, obvious fixed lower die and offset crank drive; the twin brick hearths and chimney; raw-black iron material rollers; hot scarfed workpiece, useful tooling and proving rig. This is a visibly different process from G1's hanging riveter and accumulator.

## First source review

Read `tools/blender/joining_g2.py` in full. G2-01–03 are **fixed in source**, pending renders: parallel Z linkage axes and offset lug; descending raised scrap chute1.27→0.77m; damper reach rod/lever at1.32m. The new issues below are analytic geometry/connection findings; no build process run by reviewer.

| ID | Severity | Lens | Evidence | Required correction |
|---|---|---|---|---|
| G2-04 | Major | Collision | `g2_hammer`: connecting rod plane z−0.48 overlaps north pivot standard z−0.50..−0.36 around x1.9–2.3,y1.6–1.7 and its pivot boss. | Move complete rod/eyes/pins/crank to a clear axial plane, retaining correct offset lug and checking fixed bearing clearance. |
| G2-05 | Major | Collision | `g2_hammer`: Countershaft x0.62,y0.62 runs through bedplate y0.53..0.71,z−0.51..0.67 and oak grillage. | Route shaft around the machine, or provide an explicit clearance tunnel/underpass through separated supporting structure. |
| G2-06 | Major | Access/collision | `g2_proving` z−2.43 fulcrum/lever/weight overlaps second `g2_tools` tong rack at z−2.35; fulcrum depth reaches z−2.26. | Separate proving station from rack, preserving reachable tool faces and test work envelope. |
| G2-07 | Major | Work contact | `g2_hammer`: vertical heated chain link j1 spans y1.205..1.415 including bar radius; lower die top1.275 and upper die bottom1.34. Link penetrates both solid dies. | Put heated scarf in a horizontal workpiece at the die bite and suspend adjacent links clear, or model shaped/slotted dies that clear the vertical link. |
| G2-08 | Major | Test load path | `g2_proving`: balance rod runs upward from lever1.25→1.80, while anchor eyes stop1.085; no test piece connection. Weightx2.08 and loadx3.02 are both right of fulcrumx1.20. | Place specimen and weight on opposite fulcrum sides; visibly join lever, spring balance/test link and anchor so applied weight lifts the specimen end. |
| G2-09 | Major | Collision | `g2_transfer`: second trestle x−0.50 has roller y0.85..1.01,z−0.16..0.34 inside lower frame y0.70..0.91,z−0.26..0.42; trestle legs cross the bedplate too. | Move that trestle to clear material approach/outfeed space, or omit it. First trestle x−1.95 is clear. |

Verdict remains **revise** pending corrections and staged renders. Physical component count remains appropriate; adding arbitrary scenery is unnecessary.

## Intermediate source and v1 image pass

Inspected all four `renders/g2-v1/joining_g2-{front,reverse,mechanism,top}.png` views. Revised source resolves G2-05–09 analytically: explicit bedplate/oak underpass, proving station moved to front-right, opposed lever arms and attached balance, horizontal hot link touching the lower die, and buried trestle removed. G2-04 initially persisted after shifting rod to z−0.28 because it still crossed the full pivot axle; author now reports an east-tail lug and relocated flywheel, awaiting rebuilt inspection.

| ID | Severity | Lens | Evidence | Required correction |
|---|---|---|---|---|
| G2-10 | Major | Human access | v1 top view and `g2_tools`/`g2_hammer`: front drive guard z1.8..2.2 and countershaft x0.62 enclose the central operator area. West barrel x−3.40,z1.25 occupies the flank between feed-bank edge z0.85 and guard z1.80, leaving only about0.05m/0.18m gaps. | Move the barrel or rearrange the flank to leave an unobstructed roughly0.6m or wider access path into the anvil/jaw work area without stepping over rotating shafts. |

The corrected brick UV/detail pass is pending in these v1 images. No request to add scenery: the equipment mix already supplies the approved process detail.

## Access-routing revisions through v6 source

G2-04 is fixed analytically by an actual east tail: jaw lugx2.55, crankx3.00, both east of fixed pivotx2.06; the rod no longer crosses the pivot axle. G2-10 is addressed by moving transmission to the west/rear perimeter, relocating barrel to front-left and removing the front shaft/guard obstruction. Rear route initially intersected masonry but current z−2.90,y0.50 shaft and reduced footing/plinth now clear: shaft bottom0.455 above lower footing0.40; shaft front−2.855 and bearing front−2.83 north of upper plinth−2.80. Rebuilt images still pending.

| ID | Severity | Lens | Evidence | Required correction |
|---|---|---|---|---|
| G2-11 | Major | Rotating clearance | `g2_hammer` revised source: small pulley(.62,.62,−1.25), radius0.18, lower surface0.44. `CountershaftStand` reaches0.54 in its plane and `CountershaftRiser` occupies y0.44..0.68,z−1.375..−1.125. Both fixed blocks overlap the pulley disk. | Place riser/gearcase axially behind pulley, extend the output shaft, and support bearings outside pulley faces with cross-foot below its swept circle. |

Author must retain the honest posed-only scope and matching engineering JSON coordinates after these changes. No new process runs by reviewer.

## v7 re-review

Inspected all four `renders/g2-v7/joining_g2-{front,reverse,mechanism,top}.png` images, current source, `builds/g2-v7/source-check.json` and `joining_engineering.json`. **G2-01–11 fixed**, with no regression found. Source reopening passes1,364/837/701 editable objects and26 packed images. Engineering JSON now matches actual east-tail lug/crank coordinates and posed-only scope.

| Earlier findings | Closure evidence |
|---|---|
| G2-01 /04 | Parallel Z pins, east tail and rod entirely east of fixed pivot; mechanism/top show connected clear linkage. |
| G2-02 | Raised collection grate and continuously descending chute to south output visible in front/top. |
| G2-03 | High damper linked to waist-height lever, visible front. |
| G2-05 | Drive moved around west/rear perimeter; clear of bed, narrowed rear footing and masonry. |
| G2-06 /08 | Proving station relocated front-right; opposed weight/specimen arms and visible ties to anchor through balance. |
| G2-07 | Horizontal glowing link sits on die surface; no vertical link penetrating dies. |
| G2-09 | Buried trestle removed; remaining approach support clear. |
| G2-10 | Front shaft/guard removed; barrel/cooling/anvil arrangement leaves clear front entry and work area in top view. |
| G2-11 | Riser axially behind pulley, outboard bearing supports, cross-foot top0.36 below rotating disk bottom0.44. |

One minor remains: **G2-12**, rear-drive guard rails (`RearDriveGuardRail`, reverse/top views) lack supporting posts. Add fixed posts joining ground/stands to rails, clear of the shaft. Author identified the same item. No additional major defect found; no further layout rearrangement requested.

The low long jaw, separate flywheel, twin hearths and tall brick stack read distinctly from G1. Detail level and grey castings are consistent with the approved G1 model's stylised game-art treatment. V7 runtime results are still pending this review; owner visual approval and installation are separate.

## Final v9 confirmation

Inspected all four `renders/g2-v9/joining_g2-{front,reverse,mechanism,top}.png` images and `runtime-g2-v9/review-sheet.png`, including the G1/G2 lineup. Read the final rear-post source: six posts join the rear rails to feet, with no shaft intersection. **G2-12 fixed**; G2-01–11 remain fixed, with no visible regression. Front access, waist-height controls, rear transmission, tail-driven jaw and proving rig remain readable. The runtime lineup clearly distinguishes G2's brick chimney and low jaw from G1's accumulator and suspended riveter.

Read v7 metrics independently:47,170/22,078/13,426 triangles,25 surfaces per LOD, bounds8×6×5.46m, hero4.58m and no strict style/coverage problems. Final v9 changes only guard supports according to author. Author reports720 final runtime checks passing; prior v7 comparison measured23% silhouette difference and about0.11 terrain contrast. Numeric runtime checks were not rerun by this reviewer; the final actual-runtime sheet was visually inspected.

Final open counts: **0 critical, 0 major, 0 minor**. No padded component groups. This review is for owner approval of the detailed model; it does not certify a full animated production cycle or authorize installation. Only the review record was modified; no git, Blender or Godot process was run by reviewer.
