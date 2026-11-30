# Gas Reactor G1–G3 independent design review

Verdict: **ready for owner review** of the paid-generation scope — zero open critical, major, or minor findings after re-reading the corrected prompts. This is a concept-stage review, not geometry, installation, or process-engineering certification.

Scope: three separate concepts; TL3/TL4/TL4; 6 × 6 m footprint; height limits 7.2/10.4/11.6 m. No images generated or builders run by this reviewer.

## Final prompt corrections verified

| ID | Prior severity | Status | Evidence / correction |
|---|---|---|---|
| GR-07 | Major | Fixed in prompt | G2 Local equipment now contains the complete local steam utility, NW equipment reservation, aqueous recovery/treatment, separate hydrocarbon draw, and explicit abstracted makeup/losses. The unseen addendum placeholder and generic product-to-stripper connection are removed. |
| GR-08 | Major | Fixed in prompt | G3 Circuit order explicitly recycles to a dedicated loop-circulator/final-stage suction, never the low-pressure make-up inlet; export/purge and liquid draw remain separate. Main silhouette limits the parked frame to head service and expressly requires off-module equipment for the 5.2 m basket. |

## Earlier findings and closure

| ID | Severity | Status | Evidence / correction |
|---|---|---|---|
| GR-01 | Major | Fixed in prompt | G1 Main silhouette replaces open hopper/weighted vent with capped catalyst maintenance hatch and davit; Pipe logic represents a heat receiver rather than an unvented combustion chamber. |
| GR-02 | Major | Fixed in prompt | G2 Local equipment reserves blower X[-2.6,-1.4], Z[1.25,2.05], wholly west of ladder X[-1.15,-.15]. Original 1 m blower at (-1.5,1.1) clipped the ladder frame. |
| GR-03 | Major | Fixed at design scope; mesh validation required | G2 Catalyst mechanism explicitly separates the two downhill standpipes into distinct X lanes with assembled diameter plus clearance and actuator access. Coplanar spent 4.6→3.0 and regenerated 3.6→2.6 routes would cross. |
| GR-04 | Major | Fixed in prompt | G3 Layout moves the 2.2×1 m compressor to Z1.45 and .8 m separator to X2.45, clearing the 2.6 m foundation at (.65,-.5). Reserve full foot/nozzle volumes and low pipe routes before mesh generation. |
| GR-05 | Major | Fixed in prompt | G3 shell grows to OD2.2; lifting frame clear span grows to at least2.5 m. Cold annulus is internal, not a decorative external spiral. Canonical bore/basket dimensions must be propagated consistently before geometry. |
| GR-06 | Major | Fixed in prompt | G3 Circuit order places heat recovery and air/trim cooling then high-pressure separation before export letdown. A sealed trim-cooling package avoids the original universal ambient-condensation claim. |

## Build-stage gates retained

- Propagate the resolved standalone prompts into canonical components, circuits, moving groups, state cues, and any applicable slot-form descriptions before modelling. Original snapshots intentionally remain historical, not builder instructions.
- Model actual port fittings and their full occupied volumes: the heat token uses a 1.1 m aperture; the old brief’s .5 m description must not shrink or obstruct the game connector. Keep port markers at specified tile/height locations.
- Check full assembled catalyst-line envelopes, independent product/air/flue/utility paths, grounded supports, level-control liquid draw, actual nozzle contact and orthogonal/tangent elbows.
- Verify complete ladder flights, open forward landing exits, ground approaches and usable control standing boxes. Half-height guardrails are the owner’s visual convention; do not describe them as real safety compliance.
- G3 cooler support feet, separator appendages, west heater and NW ladder approach must clear foundation/port/service lanes. Enlarged shell/basket wall dimensions and closure stud spacing need explicit geometry checks.
- No full basket-removal animation, maintenance swept-volume guarantee, real pressure rating, or process-performance certification follows from approval of a concept image.

## Checks performed

Read the three original entries in `docs/asset-workflow/batches/modules-2/briefs/process_column.json`, `docs/asset-workflow/batches/modules-1/REVIEWER.md`, the three prepared concept prompt files, `docs/asset-workflow/reviews/gas-reactors-2026-11-14/concept-plan.json`, and `research-and-corrections.md`; re-read both corrected G2/G3 prompt files to close GR-07/08. Compared rectangular/circular equipment envelopes using the proposed coordinates; checked intended circuit ordering and the unchanged footprint/height/TL/port scope. No new concept images, rendered geometry, triangle budgets, runtime checks, or reference image colour metrics were available/reviewed in this pass.

Primary background checks: [CSB FCC report](https://www.csb.gov/assets/1/6/Husky_Superior_Refinery_Report_2022-12-23_%281%29.pdf) describes steam stripping before air regeneration; [Topsoe ammonia-loop paper](https://www.topsoe.com/hubfs/DOWNLOADS/DOWNLOADS%20-%20Div/MISC/HasTrafficHT1-20/topsoe_ammonia_4_start_up_worlds_largest_ammonia_plant.pdf) shows recycle/compression, cooling, separation and purge. The proposed compact utility layouts are game-asset abstractions inferred from these relationships, not designs supplied or certified by those sources.

## Preserve

Keep the distinct raised riveted G1, unequal circulating G2 towers, and wider forged G3 shell.
Keep chemistry-green identity, restrained red pressure accent and black/yellow access language.
Keep visible purposeful flanges, lagging seams, brackets and analog instruments at mockup detail density.
Keep closed equipment, independent circuits and the original game interfaces.
Keep separate owner concept review before modelling or installation.
