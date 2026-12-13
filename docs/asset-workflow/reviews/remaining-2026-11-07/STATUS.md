# Remaining asset build queue — updated 8 November 2026

Owner scope: non-agricultural, non-military backlog. Boiler G2 and filters G1–G4 are installed. Latrine is built and reviewed, awaiting owner approval. There are 57 entries still without Blender sources (54 have briefs; bridge, crucible and medical station need briefs). Water Pumps G1–G3 are built and ready for Blender render review. Next queued family: Transmission G2–G3.

Water Pumps: three authorized medium concepts completed; owner likes the elements and requests ≥10 m tower forms. All three additional medium tall edits were approved and generated; all three are built with corrected pipes/ladders and await Blender render approval. Separate concepts are explicitly required before pump modelling. The general concept-approval waiver for other families remains pending.

| Family | Assets | State |
|---|---|---|
| additive_works | additive_works_g1, additive_works_g2, additive_works_g3, additive_works_g4 | awaiting-batch-concept-waiver |
| bridge | bridge | needs-brief |
| cleanroom | cleanroom_g1, cleanroom_g2, cleanroom_g3, cleanroom_g4 | awaiting-batch-concept-waiver |
| crucible | crucible | needs-brief |
| crusher | crusher_g1, crusher_g2 | awaiting-batch-concept-waiver |
| dense_housing | dense_housing_g1, dense_housing_g2, dense_housing_g3 | awaiting-batch-concept-waiver |
| dry_storage | storage_g2, storage_g3 | awaiting-batch-concept-waiver |
| electrolyser | electrolyser_g1, electrolyser_g2, electrolyser_g3 | awaiting-batch-concept-waiver |
| frozen_storage | frozen_storage_g1 | awaiting-batch-concept-waiver |
| gas_reactor | gas_reactor_g1, gas_reactor_g2, gas_reactor_g3 | awaiting-batch-concept-waiver |
| gas_turbine | gas_turbine_g1, gas_turbine_g2 | awaiting-batch-concept-waiver |
| generator | generator_g5, generator_g6 | awaiting-batch-concept-waiver |
| heat_battery | heat_battery_g1, heat_battery_g2, heat_battery_g3, heat_battery_g4 | awaiting-batch-concept-waiver |
| housing | housing_g2, housing_g3, housing_g4 | awaiting-batch-concept-waiver |
| joining | joining_g1, joining_g2, joining_g3, joining_g4 | awaiting-batch-concept-waiver |
| latrine | latrine | ready-for-owner-review |
| liquid_reactor | liquid_reactor_g1 | installed 2026-11-16: 14×20m TL5+ four-column v10 with dark anti-slip floor |
| liquid_storage | liquid_storage_g1, liquid_storage_g2, liquid_storage_g3 | awaiting-batch-concept-waiver |
| mechanical_power | weir_gate | awaiting-batch-concept-waiver |
| mechanical_transmission | transmission_g2, transmission_g3 | awaiting-batch-concept-waiver |
| medical_station | medical_station | needs-brief |
| particulate_filter | particulate_filter_g1, particulate_filter_g2, particulate_filter_g3, particulate_filter_g4 | G1–G4 owner-approved and installed |
| press | press_g1, press_g2, press_g3, press_g4 | awaiting-batch-concept-waiver |
| smithy | smithy | awaiting-batch-concept-waiver |
| surface_treatment | surface_treatment_g1, surface_treatment_g2, surface_treatment_g3, surface_treatment_g4 | awaiting-batch-concept-waiver |
| waste_sink | public_toilets | awaiting-batch-concept-waiver |
| water_pump | pump (G1 rebuild), pump_g2, pump_g3 | Blender sources/renders ready; awaiting owner review |

Legacy entries still needing briefs: bridge, crucible, medical_station. The latrine was recovered from its existing procedural model. Defence-related civic entries are explicitly excluded.

Validation for new work includes strict contracts/materials, editable source reopen, multi-view inspection, Godot preview and ladder comparison. Final game integration approval is separate from staging new models.

All 60 selected existing component briefs now pass scoped structural validation after 26 recorded repairs across 23 entries. Dimensional blockout and geometry review remain required; see design-review.md and brief-repairs.json.

Current result: Boiler G2 and filters G1–G4 installed; latrine ready for owner approval; 57 entries still without a source. The batch concept-approval waiver for new families remains pending.

G4 installation uses approved access-v3. All 4,655 broad installation checks and 825 full-family strict checks pass; the unrelated existing burner_g3 style assertion remains documented. Installed G1–G3 files remain unchanged. See [G4 installation](../../installations/particulate-filter-g4-2026-11-08/README.md).

9 November pump update: G1/G2 legibility-v5 meets all strict Godot targets and awaits owner review of the new renders. G3 appearance is unchanged. None installed; previous installation plan superseded.


## 2026-11-09 — water pumps installed

Owner-approved G1–G3 installed and tested through actual runtime routes, with recoverable backups. See `docs/asset-workflow/installations/water-pumps-2026-11-09/installed.json`. Transmission G2/G3 are next at the separate concept gate.


## Transmission G2/G3 — 2026-11-11

Both approved concepts are now built as v4 Blender/GLB candidates with front and reverse renders. Ready for owner review, not installed. All 567 source access/mechanism checks and all scoped Godot preview gates pass. See `../transmission-2026-11-09/build-review-2026-11-11.json` and the independent geometry review. Remaining queue entries without Blender sources: 55.


2026-11-11 revision: G3 v6 has a silver centre with four reinforcing rings; G2 appearance unchanged. Strict source and Godot checks pass again. Both remain staged for owner review.


2026-11-11 revision: G3 v9 adds dark-red rings and a supported raised south walkway with three steps and handrails. Strict source, stair/support and Godot checks pass. Both sources remain staged for owner review; G2 appearance unchanged.


## Transmission installed — 2026-11-11

Owner-approved G2/G3 v9 installed with backups and passing focused runtime checks. Placeable art prototypes; power simulation integration remains separate. Six junction variants identified (corner/tee/cross for each grade), with no concept-image requests authorised yet. See installation receipt and junction backlog.


## Transmission junctions installed — 2026-11-12

Six owner-approved G2/G3 corner/tee/cross assets installed and validated; no-platform G3corner retained. See transmission-junctions installation receipt. Next recommended unmodelled power family: Gas Turbines G1/G2.
