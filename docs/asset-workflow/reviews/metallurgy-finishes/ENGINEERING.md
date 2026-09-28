# Chamber, burner and lance finish decisions

Scope: existing Process Chamber G2–G4, Burner G1–G4 and Injection Lance G1–G2. One asset is built and visually checked before progressing. Candidates only; preserve installed predecessors. No image-generation request. The follow-up changes Burner G1 to an octagonal brick body with matching open iron straps, and Process Chamber G2 to a stepped brick dome following a spherical envelope. These are authored geometry revisions, not material-only changes. The dome is a stylized masonry crown with bonded rectangular shoulders; it is not a structural engineering calculation. Burners now use the existing power/heating burgundy across industries, while the process chambers and lances retain metallurgy blue.

## Evidence and inference

- [Fives Hot Spot burner](https://www.fivesgroup.com/energy-combustion/burners-systems/north-american-hot-spot) describes heat-resistant cast-iron burner bodies, fabricated steel mounting plates and dense castable refractory tiles. Preserve quarl/throat ceramics, distinguish dark metal bodies from cooled or insulated outer casings. This supports material classes, not the exact alloy of these fictional modules.
- [ALBA oxygen lances](https://www.albacut.com/en/products/machines/oxygen-lances/) distinguishes consumable lances and reusable water-cooled assemblies with replaceable copper tips. The existing G1 brief explicitly uses a consumable refractory-coated tube; retain its coating, glow and blackened ferrous tube. G2 has separate cooled metal tubing and a hot tip. Do not turn the entire lance into copper merely because some industrial designs use copper tips.
- [SMS CONVAC](https://www.sms-group.com/insights/all-insights/vacuum-converter-convac-superb-stainless-steel-and-ferroalloy-refining-power-for-demanding-applications) describes a cooled converter-cover flange. Preserve the G4 distinction between sealed cover, cooled fittings, refractory and the external structural frame.

## Surface interpretations

| Components | Interpretation | Finish and confidence |
| --- | --- | --- |
| Chamber foundation slab, roller piers, motor/reducer plinths, fan bases | Structural foundations outside the hot face | FineConcrete; strong geometric/source evidence, concrete composition inferred |
| Launder bed, throat lining, furnace roof/coping and vessel lining | Heat-resistant masonry/castable | Retain refractory/brick; source-backed |
| Lagged hot-air main, clad heat riser and G3 lined heat riser | Thermal insulation covering a hot duct | InsulationLagging; explicit builder comments/names for lagged/clad ducts; the external covering of G3’s lined duct is an inferred thermal cover |
| Bare shaft, roller, lift rod, trolley/hoist running surfaces | Machined contact surfaces | WorkingSteel; functional inference, restrained reflection |
| Dark ferrous body, frame, slag pot, cast burner body | Cast/forged/fabricated ferrous machinery | ForgedIron visual role; no claim all parts were literally forged |
| Existing stainless pipework, cooled lance tube and hardware | Bare corrosion-resistant/working metal | SatinSteel; preserve original material intent, exact alloy unspecified |
| Cool outer frame, drive housing and controls | Protective coating on steel | CleanEnamel or CoatedCabinet; preserve industry tint |
| Burner G3 recuperator shell | Hot-air heat exchanger outer shell | DarkAlloy instead of ordinary enamel; temperature/service inference, no titanium claim |
| Lance G2 preheater lagging | Sheet-metal jacket over insulation | SheetGrey; existing builder explicitly describes metal lagging |
| Gauge face, sight glass, probe cartridges, wire insulation, port markings, soot and hot glow | Functional/semantic materials | Retained explicitly |

The G3 trunnion carrier and converter shell are assigned dark ferrous finishes; the latter was incorrectly using the legacy soot token for a physical steel shell. This also avoids treating the hot support ring as freshly enamelled machinery.

Existing shared finishes cover these engineering roles. No new texture family is warranted for this pass. Ambiguous components retain their original token unless the scoped policy above supports a replacement. Per-object decisions are emitted in each build's `*-surfaces-<lod>.json`.

## Acceptance and costs

Material separation can increase surfaces without adding triangles. Any candidate surface allocation above its recorded baseline is a pending optimization/owner-review item, not approval for runtime installation. Triangle multipliers, legibility warning policy, ports, footprint and movement checks remain explicit. Existing source builders can differ from installed historical GLBs; installed-versus-candidate triangle deltas must not be described as material-only topology changes.

Reviewer: primary author, not independent. Builder/reviewer token counts unavailable; no child agents or paid image requests. Tool/source/texture hashes and build attempts are recorded in each asset-build manifest and usage ledger.
