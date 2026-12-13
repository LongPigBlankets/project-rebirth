# Recovered particulate filters G1–G4 — independent review

## Final verdict — v9

**G1–G3 are ready as recovered-source candidates. G4 remains a deferred design draft requiring stronger silhouette distinction from G3.** This is the independent technical review; it does not claim that the candidates have been installed or that the full four-grade ladder passes.

Final sources: `.asset-image/remaining-2026-11-07/filters/g1-v9` through `g4-v9`. Passing preview: `preview-prefix-v9/preview-report.json`. Manifest: `docs/asset-workflow/reviews/particulate-filter-recovery/manifest.json`.

The prefix report explicitly includes G1, G2 and G3 and defers G4. Import/capture pass, with **613 checks / 0 failures**: asset contract 36, candidate 527, strict legibility 17, ladder 33. No strict threshold was weakened. The prefix success must not be represented as full-ladder acceptance.

| Asset | Verdict | Editable objects near / medium / far | Triangles near / medium / far |
| --- | --- | --- | --- |
| G1 | Ready | 217 / 175 / 136 | 5532 / 2996 / 1948 |
| G2 | Ready | 137 / 105 / 75 | 8128 / 4092 / 1960 |
| G3 | Ready | 257 / 199 / 112 | 7320 / 3816 / 1888 |
| G4 | Revise — deferred | 306 / 241 / 143 | 7948 / 4588 / 2388 |

All four fresh Blender reopen checks pass; all measured geometry counts are within their candidate budgets. Existing exact ports remain west/east gas at 0.45 m and south dust at 0.8 m. The nominal footprint remains 3 × 3 tiles. G1's foundation now reaches ±2.95 m, inside that plot, and covers the full stair tread footprint. Geometry contract checks pass, including the standard connector geometry.

### Resolved findings

- **F01 fixed:** G1's transverse shoulder-bearing beams join the cage side members to the collector shoulder. The sheet-metal hopper is visibly distinct from the masonry settling body. Full-height SW/NE renders show the body carried by its frame; the dust chute is no longer the only apparent connection below it.
- **F02 fixed:** G2 rear deck brackets now anchor to actual frame posts and meet the deck. The rapper shelf/tie meets its motor and cone walls. The full-height NE view confirms a continuous supported ladder/deck arrangement.
- **F03 fixed:** G1 shallow door jambs bridge the masonry-to-door gap. The door deck and stair landing remain joined and supported. V9's slightly larger raft now also extends beneath the whole bottom tread.
- **F04 partly fixed:** G1 and G3 strict ground contrast now pass. Final strategy luminances are G1 0.43, G2 0.49 and G3 0.43 against ground 0.31. Prefix silhouettes differ by 40% (G1→G2) and 33% (G2→G3). The remaining G3→G4 failure is explicitly retained below.

### Remaining G4 finding — revise

The final G4 GLB is byte-identical to the v8 GLB, which measured **19% silhouette difference from G3**, below the unchanged **20% minimum**. G4 must stay a draft and out of the ready prefix until a reviewed geometry revision passes the full-ladder test. Further editing should strengthen the actual precipitator/equipment silhouette rather than reduce the threshold. Its source is recovered and editable; that is distinct from acceptance readiness.

G4 full-height SW/top views show the elevated HV equipment, deck and outlet route without the former transformer/duct collision. No additional substantial support, port-join or access defect was found within this scoped visual review. This does not negate the remaining silhouette failure.

### Review coverage and limits

Independently inspected current builder/specification, v9 source checks/metrics and passing prefix reports; full-height SW/NE Blender views for G1–G3 and SW/top for G4; final Godot strategy views and prefix lineup. G2/G3/G4 v9 GLB hashes exactly match their inspected v8 geometry. G1 v9's final SW render and final gameplay captures verify the raft extension. Godot close views crop tall roofs, so roof checks use the full-height Blender views as well as strategy captures. No reviewer build or new test was necessary.

The approved scope is recovered historical pilot geometry with corrected supports, access and visible process connections. It is not conformance to superseded 2.4 m slot-form brief prose or a certification of internal performance/animation. Soft mean-colour and naming warnings remain in the logs; the actual prefix silhouettes and strict acceptance checks pass.

## Final source hashes

- G1 Blender: `65afa8b4a5147a13c4b65ff659c3936791127abc832806b1660b24614c04ee0d`; GLB: `ad7217ae2346df370887ea651e3c668f1624fcea40f26ef330ae8d5cde07d36a`.
- G2 Blender: `a4538e1b77fc63a7dc4b2ecccfb9a1fba7ccffb7ec92c518dc4a07beec90b9cd`; GLB: `1788bd681e2faa66fd3e2d0c128a5757388265d182f2f910be98e03b1caadeab`.
- G3 Blender: `1c607367fb9ea933fc88eb7923f66ac51d685b3481f966be70a24f1d58d947b6`; GLB: `fcbba679c53d0bfc31728917157e699bc3f434d1c43e5de9289b9ed680c62038`.
- G4 Blender: `923e4c4ce9b97329aed9b249f2ec41225b376d0911085ae71a1caf95cc8a7098`; GLB: `de3db63f10216e5b57408519d51696c33ef86519864966595c4c695c7f4ef39e`.

The historical findings below are retained for traceability and superseded by the split verdict above.

---

# Historical findings: v5–v7

Reviewer: batch design reviewer, 2026-11-07. Review basis is the actual recovered pilot geometry and its current visual contract, not the superseded 2.4 m slot-form prose. Read-only inspection of builder/specification, source checks, metrics, candidate preview logs and renders. No build or test was run by this reviewer.

## Historical status

Pending final repaired build/preview from the recovery agent. The first independent pass examined g1-v5 through g4-v5 and preview-v5. That version is **not approved**: three substantive support/attachment findings and existing strict legibility/ladder failures require the final iteration. The recovery agent has accepted the joint repairs below.

## Findings from v5, awaiting final verification

- **F01, major — G1 collector-to-cage load path missing.** The masonry shoulder extends to x ±1.42, z ±1.07 while the cage ring lies at x ±1.78, z ±1.34. Existing ring members, lower diagonals and short tie rods do not contact the vessel. Add transverse bearing members at the shoulder that meet the cage side rails and overlap the masonry. Proposed x ±1.78 at z ±0.72, y 1.86, width 0.12 m.
- **F02, major — G2 access deck and rapper shelf ties do not reach their supports.** Access bracket starts x ±1.15, y 4.18, z −1.15 are away from the frame posts x ±1.9 and top crossbeam y 4.58. Anchor them into the rear posts and end inside the platform. Rapper tie x −0.42, z ±0.46 at y 3.0 misses both cones. Agreed repair: x −0.24, ends z ±0.56 intersect the inner cone walls; raise the shelf by 20 mm to meet the motor underside.
- **F03, minor — G1 cleaning-door backs float 90 mm off the chamber.** Door centre z 1.19 and thickness 0.10 puts the back at 1.14; masonry face is 1.05. Add a shallow backing/jamb or consistently move the closed door and pivot.
- **F04, acceptance failure — v5 strict legibility fails G1 and G3 ground contrast, and G3→G4 silhouette differs by 16%, below 20%.** Recovery agent is revising material coverage and actual G4 roof equipment/profile; thresholds must remain unchanged.

## Initial geometry findings without a new blocker

All four have consistent west inlet and east outlet at 0.45 m and south dust outlet at 0.8 m, using standard port backs. Current covered dust chutes explicitly reach the port backs. G2 cyclone tips meet their receiving hopper, the tangential branches enter the barrels and both vortex finders meet the common clean-gas header. G3 hopper boots reach the screw trough and airlock/chute assembly. G4 dust uses an enclosed auger and central drop to its airlock. These are visual connection checks, not flow-performance simulations.

G3/G4 main casings bear on transverse frame members and have visible legs to the slab. Their south service decks have posts and ladders, north walkways are reachable from ground ladders, and roof equipment has an upper access route. G1 door deck has supported stair landing and trestles. G2 service access becomes supported after F02. No demand for redesigned internals, inferred industrial certification, animation implementation or unmodeled utility ports is part of this review.

The v5 strategy and batch lineup views distinguish squat masonry G1, twin tapered cyclones G2, broad baghouse G3 and higher equipment-crowned G4; the last pair still fails the explicit silhouette test. SW/NE Godot close views crop the roofs of G2–G4, so they cannot alone establish roof clearance. Final full-height source views are requested to supplement strategy captures.

V5 source reopens all pass. Editable near/medium/far counts: G1 207/165/126; G2 137/105/75; G3 256/198/111; G4 304/239/141. Preview import/capture, 36 asset-contract and 764 candidate checks pass. Legibility has 2 failures and ladder has 1; do not describe v5 as all-checks-pass.

## Interim v7 re-review

F01–F03 are fixed in the current builder: G1 has two transverse shoulder bearers at y 1.82, width 0.14 m, contacting the cage side rails and shoulder course; shallow jambs overlap both masonry and door backs. G2 access brackets now start on the rear posts and end inside the deck; rapper tie ends intersect the cones and the shelf meets the motor underside. G4 clean outlet runs behind the taller transformer at z −1.20 with a positive visual clearance (~30 mm between the duct and tank), preserving its standard outlet.

Preview-v7 contract and candidate checks pass (36 + 764). G3 contrast now passes. **F04 remains open:** G1 contrast still falls just below 0.10 despite rounding to 0.10 in the log; G3→G4 silhouette reaches 19% against the unchanged 20% threshold. Await the recovery agent's final iteration and full-height source renders before approving the set.
