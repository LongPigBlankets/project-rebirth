# Transmission G2–G3: design review and concept preparation — 9 November2026

Verdict: **ready for owner review of the two-request concept plan**, with the scoped prompt corrections below. The old source briefs still require coordinator amendments before modelling. No concept images generated, no model built, no shared tooling/catalogue/brief changed.

This agent independently reviewed the existing briefs and installed G1; it then authored the corrected concept prompts. That is a design review of the existing briefs, not an independent review of images which do not exist yet.

| Finding | Severity in source brief | Evidence | Resolution in prepared prompts / required follow-up |
|---|---|---|---|
|T01 Stale G1 comparison|Major|mechanical_power.json transmission_g2 differs_from_previous describes a crank engine/flywheel. Current shaft_builder.py straight() and installed reviewed/piston_chamber.glb show one shaft, two bearings and a short half-round guard, no crank/flywheel.|Use the actual installed G1 as reference. Correct source comparison before modelling.|
|T02 High service points|Major|G2 pedestal/lubrication component filler at2.6m; G3 instrument component box2.2–2.8m without access.|G2 reachable remote fill/level service point1.1–1.4m. G3 cabinet1.1–1.7m while beacon mast remains3.2m.|
|T03 Incomplete oil-mist supply and seals|Major|G3 states sealed bearings and oil mist, lists no air source or mist handling.|Use open bearings in labyrinth-sealed housings and an integrated local air/oil unit, intake, metering, distribution and collection/breather. Add relevant counted motor/compressor capital components when coordinator amends source brief.|
|T04 Disconnected overspeed action / bare stubs|Major|G3 trip component claims stopping the line; brake has hand release only. Central2.8m hood leaves outer stub lengths exposed.|Visible trip-to-brake-release mechanical linkage; low mesh guards over both stubs, local brake and resilient coupling. Do not claim a rated safety stop from concept art.|
|T05 Paint and signal-red role|Major for build acceptance|G2 paint paragraph paints whole5.6m guard; shared TL3 paint cap25%. G3 catches use signal_red though current token reserves it for pressure vessels.|Two-tone guard, selected dark-red panels targeting15–20% visible area, neutral body. Plain steel catches, retain legitimate yellow/cable/beacon cues. Measure actual coverage later.|
|T06 G1 registry metadata needs reconciliation|Minor/source-contract|Installed piston_chamber catalogue says grade1/TL3/hit_height8.1; measured GLB and approved source describe a roughly1.38m G1 and old review labelsTL2.|Do not silently change existing G1 while pumps install. Register/reconcile ladder deliberately before modelling; avoid false era-growth claims if G1 and G2 both remainTL3. Hero/accent/silhouette evidence can provide progression.|

Keep: both6x6m plots; collinear west/east coupling faces atY1.05; straight-only scope; G2 long3-bay hood with flywheel vs G3 short2-bay spindle hood; real supported control access. No pump-derived10m height requirement applies.

## Engineering references checked

- [SKF self-aligning ball bearings](https://cdn.skfmediahub.skf.com/api/public/0901d196802809de/pdf_preview_medium/0901d196802809de_pdf_preview_medium.pdf): spherical outer race accommodates shaft/housing misalignment and low friction. This supports the G2 bearing choice, not numerical efficiency or maintenance claims.
- [Flender ZAPEX operating instructions](https://www.flender.com/en/media-download/media/ba3503): gear coupling installation/alignment context. Precise coupling sizing remains later engineering work.
- [SKF lubrication methods](https://cdn.skfmediahub.skf.com/api/public/0901d1968024f02a/pdf_preview_medium/0901d1968024f02a_pdf_preview_medium.pdf): oil mist uses clean/dry air with atomized oil; stray mist requires handling. Supports an actual local air source and collection instead of an unexplained closed liquid circuit.
- [SKF bearing-housing sealing](https://cdn.skfmediahub.skf.com/api/public/0901d19680054a8a/pdf_preview_medium/0901d19680054a8a_pdf_preview_medium.pdf): labyrinth housing seals can allow mist ventilation. Distinguish housing sealing from contact-sealed bearings.
- [Dodge coupling guidance](https://dodgeindustrial.com/wp-content/uploads/2023/01/34f6107f-40aa-42f5-95f6-af2c0133a411.pdf): rotating components require guards; used to require guarding beyond only the central spindle hood.

Checks: source briefs/components/ports; current shaft builder and finish policy; actual installed G1 GLB node/material/bounds data; approved G1 Blender image; current token material roles; existing queue. No capacity, vibration, brake rating, bearing life or quantitative efficiency claim is certified. The concepts are visual decisions, not engineering validation.

## Concrete request plan

Exactly **two medium1536×1024 opaque concept requests**, one per grade, one image each, one installed-G1 reference each. No automatic retries, extra views or variants. Planned outputs are `.asset-image/transmission-2026-11-09/concepts/transmission_g2-v1.png` and `transmission_g3-v1.png`. Only the repository Sunburst wrapper may execute after owner approval. Both draft prompts include reachable controls and corrected routing.

Runtime budgets are not invented by concept art; establish them in candidate specs before modelling. The authoritative source JSON remains unchanged during pump provenance work; the saved source-brief snapshots show exactly what was reviewed. The corrected prompts are a proposed design delta, to be folded into authoritative briefs before builds.
