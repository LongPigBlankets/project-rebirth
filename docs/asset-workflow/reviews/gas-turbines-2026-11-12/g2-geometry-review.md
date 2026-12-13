# Gas Turbine G2 — independent saved-source review

2026-11-13. Scope: approved modernised TL5 G2 Blender asset, not installation or operating/structural certification. G1 files are outside this review.

## Final status — v9 ready for owner review

No remaining critical or major findings. Exact v9 source passes all 1,404 independent checks at each of near, medium and far LOD (4,212 total). The three final Blender views and the G1/G2 Godot review sheet have been inspected. Strict build, source reopen, material coverage, asset contract, candidate, legibility, ladder and runtime gates pass. This closes the scoped independent model review; owner visual approval and installation remain separate.

The four baseline physical findings are corrected, including all 18 actual fuel feeds, both sealing sockets and a supported structural opening around the cooled-gas outlet. All sampled walking, climbing, starting-foot, side-exit, receiving-floor, onward-route, turn-space, control-reach and service-aisle checks pass. The model preserves eight articulated rest-pose groups and the 8×6m envelope with a 12m maximum height.

## Method and access route

The independent G2 helper reopens the exact saved `.blend`, refreshes hidden editable LOD transforms and checks real triangle meshes. It uses a 0.50 m shoulder / 0.30 m torso envelope, 1.84 m standing height, actual sole support and 0.64 m service reach. All obstacles remain included, including gates, cages, pipework, handles, kickplates and ladder extensions. It checks structural contacts, shaft axes/bores, ordered component connections, intended gas openings, actual guard separation and named parts in every LOD. Four zero-face wall remnants left by full-face Boolean openings are recorded and excluded from BVH construction; required physical selectors still fail if no physical member exists.

The HRSG route climbs at X−1.15/Z2.42 from ground to3m, side-steps west, crosses the supported rear corridor to the next flight atX−3.15, climbs to6m and side-steps east, then crosses toX−1.15 and climbs to9.4m. At each intermediate floor a separate route leads through the open bridge join to the actual service door. Drum glasses and the remote steam valve are reached from the upper floor. The filter has an independent ground ladder atX2.50/Z−2.37 with a westward side exit onto the4.4m north service landing. Normal fuel, feed-pump, oil, cabinet, diverter, exhaust-selector and turning-gear controls have explicit ground approaches.

## Baseline V4 measured findings — corrected in V5

1. All18 premix nozzle bodies remain about13–14mm from their staging manifold. Add genuine short radial fuel feeds joining the manifold and each nozzle.
2. The bypass inlet is about7.9mm from its diverter-wall bore edge. Add a sealing socket joining both pipe and chamber, preserving the reviewed normal route.
3. The drum steam takeoff is about5.9mm from the shell bore edge. Add an actual welded takeoff nozzle joining shell and steam line.
4. The north structural girt atY2.85/Z−1.55 crosses the cooled-gas outlet atX−3.1/Y2.78. Make a reinforced opening around the nozzle while retaining a real structural route to the columns.

Three apparent failures were resolved as review-configuration errors, without weakening tolerances or changing geometry. Exact body selectors avoid incorrectly treating oil pipes/manifolds as pump/tank feet. The export sealing collar joins the standard fitting sleeve, and that sleeve joins the internal export branch; it need not directly contact the internal branch. The short liquid changeover stub is wholly enclosed inside its manifold; the long liquid inlet directly enters the manifold wall and provides the real external contact. Corrected checks retain both of those actual connection paths.

## Visual review

The v4 front, reverse and southeast Blender renders were inspected. The modern light casing, satin drum, red upper filter/HRSG surfaces, restrained teal controls and orderly access distinguish G2 from G1. The hot-side mesh opening in the concept has been replaced by closed ductwork. The southeast view most clearly shows the low turbine, stepped gearbox and complete access system. The reverse camera requires more top margin for the final presentation; this is a framing issue, not a source-geometry defect.

## Evidence

Final v7 source and three 1,404-check passing reports are under `.asset-image/gas-turbines-2026-11-13/builds/gas_turbine_g2-v7/`. Exact source, builder, audit, layout, render and preview hashes are recorded in `g2-independent-review-v7.json`. These supersede the baseline geometry findings below.

- Source and all three reports: `.asset-image/gas-turbines-2026-11-13/builds/gas_turbine_g2-v4/`; reports named `access-audit-near.json`, `access-audit-medium.json`, `access-audit-far.json`.
- Inspected images: `.asset-image/gas-turbines-2026-11-13/renders/v4/gas_turbine_g2-{iso,reverse-iso,southeast-iso}.png`.
- Frozen helper: `tools/blender/gas_turbine_g2_access_audit.py`, SHA256 `197a4e80b23c039d22de3a7dd6565a9961dedb7f90c76ed1a6d9cbd4e08a29ef`.
- Independent layout: `gas_turbine_g2-audit-layout.json` beside this report.

The coordinator separately owns packaging and installation. This independent review approves readiness for owner visual review, not installation.

## Final visual/runtime closure

All three current v7 Blender views show the complete asset, including the stack cowl and upper rails. The final southeast image has SHA256 `4241009a95f63a914aace01cf6b893ee9e6879f6cbb48fe425a2fad447a3aa1a`; an earlier read caught its prior framing before the final image replacement. No rerender is pending. Clean light panels and silver machinery, dark-red power surfaces and restrained teal local status details preserve the approved modern TL5 appearance. The G1/G2 runtime sheet clearly distinguishes the taller HRSG/drum silhouette from G1's open-cycle arrangement.

Final geometry uses 64,658/40,250/25,748 triangles and 24 surfaces at each LOD, within the strict registered budgets. The coordinator-generated v7 preview report records 36 asset-contract, 571 candidate, 13 legibility and 18 ladder checks with zero failures, plus passing runtime measurements. The shared-colour warning is nonblocking; silhouette and contrast gates pass. No gameplay changes, extra power machine or new physical port were added by this review.

## Walkway finish revision — v8 (2026-11-13)

No critical or major findings. Independently inspected all three final v8 Blender views and the Godot review sheet: all three HRSG platforms and the filter landing have clearly charcoal walking surfaces with yellow toeplates and top rails. Silver posts/midrails, the red power-industry panels and light machinery remain visually consistent. All views show the complete asset.

Exact saved-source audits pass 1,404 checks per LOD (4,212 total). An independent comparison of every editable mesh name, parent, world transform, ordered vertex and polygon topology proves the v7 and v8 geometry identical at every LOD. Routes, ladder exits, guards, supports and process connections therefore retain the reviewed geometry. Strict build and all runtime gates pass (36 contract, 571 candidate, 13 legibility and 18 ladder checks, zero failures).

Current evidence is bound by source, builder, report and render hashes in `g2-independent-review-v8.json`; this supersedes v7 readiness while preserving its historical receipt. Geometry equivalence is recorded in `.asset-image/gas-turbines-2026-11-13/builds/gas_turbine_g2-v8/geometry-equivalence-v7.json`. No installation or operating/structural certification is implied.

## Black ladder finish — v9 (2026-11-13)

No critical or major findings. All four complete ladder assemblies now read as charcoal black in the three inspected final Blender views, including rungs, handholds, cages and supporting members. Yellow walkway edges/top rails and charcoal decks remain clear; the rest of the modern TL5 palette is retained. The full asset is framed in all three images. The current Godot review sheet also retains legible access accents.

Exact v9 saved-source access/mechanism checks pass 1,404 per LOD (4,212 total). Independent comparison confirms every editable mesh name, parent, world transform, ordered vertex and polygon topology is identical to v8 at all three LODs. Strict build and all Godot gates pass. Exact final hashes and results are recorded in `g2-independent-review-v9.json`, which supersedes the preserved v8 receipt. No installation is implied.
