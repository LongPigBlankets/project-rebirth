# Gas Reactor finish review — 2026-11-15

Verdict: **contrast-v2 is ready for owner appearance review**. No critical or major finding remains in this focused finish review. This is not installation authorization.

## Reviewed scope and appearance

Inspected all nine actual studio images under `.asset-image/gas-reactors-2026-11-15/renders/g{1,2,3}-contrast-v2/`: front, reverse and junction-detail for each grade. Also inspected the `runtime-contrast-v2/review-sheet.png` terrain views and lineup.

The satin hardware, concrete and lagging are visibly lighter than the earlier approved geometry versions. Curved highlights, flange gaps, panel seams and G1 weathering remain readable. The satin is very pale in studio lighting and its colour texture variation is subtle; the reviewer is not claiming conspicuous grain. Black ladders, grating and frames, yellow rails, chemistry green and G3's red collar remain distinct. In the runtime sheet, the lighter structures separate from terrain while the single early column, twin G2 vessels and wide G3 converter remain distinguishable. No new visible finish or junction defect was found. The owner should review this deliberately lighter appearance before promotion.

## Source and saved evidence

Read the current family builder, the four family-scoped `Local_GasReactor*` tokens in `data/catalog/style_tokens.json`, the geometry comparison script/results, all three completed strict build reports and runtime report/logs. The local helper now decodes sRGB, scales linear values and re-encodes; it saves new packed colour maps within each staged build. It does not rewrite shared source textures or adjust scene lighting. Normal/roughness inputs and the black/chemistry finishes remain as bound by the existing finish implementation. All three build reports have empty `coverage_problems` and record the exact builder hash inspected.

Independent read of exported texture pixels confirms non-flat outputs: satin per-channel extrema R237–238/G244–246/B249–250; lagging R239–240/G236–237/B226–228; concrete R221–235/G218–232/B209–223. G1's plate retains substantial weathering variation. These are subtle satin/lagging variations, not a 13-level within-channel grain claim.

`finish-geometry-comparison-v2.json` reports no differences across 2,247 + 2,759 + 3,079 = **8,085 meshes** against G1 final-v1, G2 final-v2 and G3 final-v3. The comparison covers names, world transforms, vertex positions and polygon indices. PJ-01/PJ-02/PJ-03 therefore remain closed: the finish change has not altered the corrected circular elbows, positive tees, protected nozzles, G2 portal opening or access geometry. No additional mesh build or preview was launched by this reviewer.

## Runtime acceptance and limits

`runtime-contrast-v2/preview-report.json` records successful import/capture and **664 checks with zero failures**: 36 contract, 582 candidate, 18 legibility and 28 grade-ladder checks. The terrain contrast gate passes for all three. Rounded logged foreground/background luminances are G1 0.42/0.31 and 0.44/0.31, G2 0.45/0.31 in both tested views, and G3 0.42/0.32 and 0.42/0.31. G3 is closest to the target; no extra margin beyond the actual test result is claimed.

Adjacent grade silhouette differences are32% and30%. Mean-colour separation warnings remain advisory (dE about2.4–3.3 against target12); the common family palette is visually similar, so grade distinction relies on the retained silhouettes and equipment arrangement. Other shared industry-palette warnings are also present. Thus “all required tests pass” is accurate; “no warnings” would not be. Runtime timing is measured only and is not a per-asset GPU budget certification. The report explicitly sets `installs_into_game: false`.

## Superseded iteration

Contrast-v1 was withheld after the G1 studio view and source inspection exposed excessive colour-map clipping. Its numerical passes did not constitute finish approval. The corrected linear-light v2 maps and all nine replacement renders supersede that appearance review.
