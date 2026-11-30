> 17 November 2026: Press G1–G4 revised terrain contrast and adjacent silhouettes pass all required checks. [Final family review](../presses-2026-11-17/family-legibility/review.json). Updated appearances await owner review; none installed. Earlier open-gate entries below are historical.

> 17 November 2026: Owner approved Press G3 v20 appearance (“looks goodm G4 next at TL5”). Source and render hashes verified unchanged. Installation remains pending contrast and silhouette gates.

> 17 November 2026 G4 TL5 detail revision: Press G4 now has detailed pressure-frame, robotic handling, gas-recovery and inspection equipment. [G4 renders, source and checks](../presses-2026-11-17/g4-revision/review.json). Awaiting appearance approval; not installed. Contrast and silhouette gates remain open.

> 17 November 2026 G3 detail revision: Press G3 now has detailed hydraulic/tool-handling assemblies and corrected external pipe/support routes. [G3 renders, source and checks](../presses-2026-11-17/g3-revision/review.json). Awaiting appearance approval; not installed. Contrast and silhouette gates remain open.

> 17 November 2026 G2 detail revision: Press G2 now has fitted casting/drive/furnace hardware and detailed workstations comparable to approved G1. [G2 renders, source and checks](../presses-2026-11-17/g2-revision/review.json). Awaiting appearance approval; not installed. Contrast and silhouette gates remain open.

> 17 November 2026 G1 revision: Press G1 now has exposed raw black iron roller tables following G1 manufacturing, with denser workshop detailing. [Revised source, renders and checks](../presses-2026-11-17/g1-revision/review.json). G1 appearance approved after the orange right-hand storage box change; not installed. Terrain contrast and silhouette checks remain open.

> 17 November 2026 update: Press G1–G4 now have staged editable Blender sources and renders awaiting owner visual review. They are not installed; adjacent strategy silhouettes still miss the separation target. See [Press build review](../presses-2026-11-17/build/review.json). The historical audit below is retained.

> **3 November 2026 update:** The owner approved all 21 older/draft assets shown in the audit and Furnace G1. Eleven historical models are now installed as placeable prototypes, Furnace G1 uses the approved 5×5 layout for new placements, and ten existing legacy visuals are retained with approval. Saved compact/long furnaces keep their original layouts. [Installation receipt and validation](../../installations/2026-11-owner-approved/installed.json). The historical queue below predates this installation; use the updated inventory for current status. Approval does not mean these older assets received new materials or that prototype processing is implemented.

# Module visual coverage — 13 October 2026

The six approved mixed transport stacks are saved under `assets/transport/approved-stacks`, with editable Blender and three-LOD GLB pairs and exact approval hashes. The library is excluded from automatic Godot import; saving it has not installed route placement or simulation.

This replaces the **current-status conclusions** of the 27 September materials audit and the old CSV backlog. Those historical documents still label many completed modules as unbuilt. Here, “sprites” means the module's finished visual asset; the project renders GLB meshes, and this is not a separate 2D sprite-atlas audit.

## Material candidates now ready

**Process Chamber G1 and Gas Holder G1–G3 have owner-approved material refreshes, recorded on 13 October 2026.** [Before/after gallery](http://127.0.0.1:8734/chamber-gasholder-finishes/). Their old live/staged status is preserved in the inventory; refreshed candidates are not installed yet.

## Next material work

1. **Process Chamber G1 and Gas Holder G1–G3** are refreshed and approved, awaiting installation. G2–G4 are refreshed and installed; do not redo them.
2. **Ventilation G1–G3** now has review candidates: G1 refreshed; G2/G3 newly built. **Exhaust G1–G2** is next for material work. [Ventilation gallery](http://127.0.0.1:8734/ventilation-ladder/).
3. **Drawing & Extrusion G1–G3 and Assembly G1–G4** all have historical GLBs in the old worktrees. Recover the chosen source, review geometry, update component finishes and then promote. None is currently routed to a catalog asset.
4. **Process Heat Recovery G1–G2** also has recoverable old GLBs; it is not wholly unbuilt. Reconcile the current heat-only connector specification before reusing them.
5. **Blast Furnace G1, Coal Boiler G1 and Coking Furnace** need component/material review. The legacy Heat Source remains active separately from the refreshed Burner ladder; decide whether to retain it or retire it before repainting it. The separate Machine Works building also has an older candidate.
6. Lower-priority natural-material buildings: hand pump, kiln, oven, campfire, digsite, tent and timber storage. Preserve their wood, canvas, stone and brick identity; absence of a new alloy finish is not itself a defect.

Runtime concrete substitutions do not establish a full component-aware material refresh. No claim that all old material slots must change.

## Historical builds recovered from Git

**Gas storage / gasholder G1–G3** (including G3 pressure spheres) has its authored builder at `2f98b17`; **Particulate Filter G1–G4** at `025b198`. The user’s commit pointer exposed these branch sources, which the current checkout still represents with unimplemented scaffolds. Exact builders, candidate briefs and kit/style snapshots are now saved under `art_source/recovered-pilots`, with commit IDs and SHA-256 receipts. `025b197` does not resolve locally. Neither relevant commit contains final Blender/GLB exports. Gas-storage G1–G3 has now been regenerated and material-refreshed for review; particulate filters still require regeneration and material review. These are recoverable builds, not missing designs or a reason to rebuild from scratch. Particulate filtration is distinct from the completed liquid-filtration ladder.

| Family | Grades / IDs | Evidence |
|---|---|---|
| particulate_filter | G1, G2, G3, G4 | `docs/asset-workflow/batches/modules-2/briefs/separation.json` |

### Owner-approved assets awaiting installation

| Family | Grades / IDs | Evidence |
|---|---|---|
| exhaust_chimneys | exhaust_chimneys | `/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/exhaust-finishes/build-v1/exhaust_chimneys` |
| exhaust_tower | exhaust_tower | `/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/exhaust-finishes/build-v1/exhaust_tower` |
| gas_storage | G1, G2, G3 | `/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/chamber-gasholder-finishes/baseline/gas_storage_g1` |
| process_chamber | G1 | `/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/.asset-image/generator-finishes/g2-study-source-v1/assets/buildings/steelworks` |
| rudimentary_ventilation | rudimentary_ventilation | `/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/.asset-image/generator-finishes/g2-study-source-v1/assets/buildings/steelworks` |
| ventilation | G2, G3 | `/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/ventilation-ladder/build-v1/ventilation_g2` |

### Refreshed/new candidates awaiting approval

| Family | Grades / IDs | Evidence |
|---|---|---|
| furnace | G1, G2, G3 | `docs/asset-workflow/reviews/furnace-finishes/LADDER.json` |

## Industrial modules with no located visual model

These entries have scoped JSON briefs but no matching GLB, reviewed catalog asset or identified historical source in the searched roots. This is the new-build queue, not merely a texture queue.

| Family | Grades / IDs | Evidence |
|---|---|---|
| additive_works | G1, G2, G3, G4 | `docs/asset-workflow/batches/modules-2/briefs/forming_b.json` |
| armoury | G2 | `docs/asset-workflow/batches/modules-2/briefs/defence_farm.json` |
| boiler | G2 | `docs/asset-workflow/batches/modules-2/briefs/thermal_chemical.json` |
| brewery | G1 | `docs/asset-workflow/batches/modules-2/briefs/workshop_craft.json` |
| cleanroom | G1, G2, G3, G4 | `docs/asset-workflow/batches/modules-2/briefs/forming_b.json` |
| crusher | G1, G2 | `docs/asset-workflow/batches/modules-2/briefs/mechanical_power.json` |
| dense_housing | G1, G2, G3 | `docs/asset-workflow/batches/modules-2/briefs/civic_storage.json` |
| digester | G1 | `docs/asset-workflow/batches/modules-2/briefs/workshop_craft.json` |
| dry_storage | G2, G3 | `docs/asset-workflow/batches/modules-2/briefs/civic_storage.json` |
| electrolyser | G1, G2, G3 | `docs/asset-workflow/batches/modules-2/briefs/thermal_chemical.json` |
| farm | G1, G2, G3, G4, G5 | `docs/asset-workflow/batches/modules-2/briefs/defence_farm.json` |
| fortification | G2, G3 | `docs/asset-workflow/batches/modules-2/briefs/defence_farm.json` |
| frozen_storage | G1 | `docs/asset-workflow/batches/modules-2/briefs/civic_storage.json` |
| gas_reactor | G1, G2, G3 | `docs/asset-workflow/batches/modules-2/briefs/process_column.json` |
| gas_turbine | G1, G2 | `docs/asset-workflow/batches/modules-2/briefs/mechanical_power.json` |
| generator | G5, G6 | `docs/asset-workflow/batches/modules-2/briefs/mechanical_power.json` |
| heat_battery | G1, G2, G3, G4 | `docs/asset-workflow/batches/modules-2/briefs/thermal_chemical.json` |
| housing | G2, G3, G4 | `docs/asset-workflow/batches/modules-2/briefs/civic_storage.json` |
| joining | G1, G2, G3, G4 | `docs/asset-workflow/batches/modules-2/briefs/forming_a.json` |
| liquid_reactor | G1 | `docs/asset-workflow/batches/modules-2/briefs/process_column.json` |
| liquid_storage | G1, G2, G3 | `docs/asset-workflow/batches/modules-2/briefs/civic_storage.json` |
| manned_defence | G1, G2, G3, G4 | `docs/asset-workflow/batches/modules-2/briefs/defence_farm.json` |
| mechanical_power | G1 | `docs/asset-workflow/batches/modules-2/briefs/mechanical_power.json` |
| mechanical_transmission | G2, G3 | `docs/asset-workflow/batches/modules-2/briefs/mechanical_power.json` |
| press | G1, G2, G3, G4 | `docs/asset-workflow/batches/modules-2/briefs/forming_a.json` |
| smithy | G1 | `docs/asset-workflow/batches/modules-2/briefs/workshop_craft.json` |
| surface_treatment | G1, G2, G3, G4 | `docs/asset-workflow/batches/modules-2/briefs/forming_b.json` |
| surveillance | G2, G3, G4 | `docs/asset-workflow/batches/modules-2/briefs/defence_farm.json` |
| training | G1, G2, G3 | `docs/asset-workflow/batches/modules-2/briefs/defence_farm.json` |
| waste_sink | G2 | `docs/asset-workflow/batches/modules-2/briefs/civic_storage.json` |
| water_pump | G2, G3 | `docs/asset-workflow/batches/modules-2/briefs/mechanical_power.json` |

For chemical/process-column work, the main gaps are **Gas Reactor G1–G3, Liquid Reactor G1, Electrolyser G1–G3, Heat Battery G1–G4, and Liquid Storage G1–G3**, plus regeneration/material review of the recovered particulate filters (gasholder refreshes are approved). **Digester and Brewery/Distillery G1** are also unbuilt.

Manufacturing gaps are **Press, Joining, Additive Works, Surface Treatment and Cleanroom — G1–G4 each**, plus the standalone Smithy. Power/mechanical gaps include **Crusher G1–G2, Water Pump G2–G3, Mechanical Transmission G2–G3, Gas Turbine G1–G2 and Boiler G2**. The brief also lists Generator G5–G6; those are future design entries, not missing members of the approved G1–G4 ladder, and their progression needs confirmation before building.

Civic/storage/defence/farm entries are included in the table for completeness, but lie outside the current industrial-material pass.

## Models exist, but need material/source reconciliation

| Family | Grades / IDs | Evidence |
|---|---|---|
| assembly | G1, G2, G3, G4 | `/Users/crisu/Project Rebirth/.claude/worktrees/style-tokens-kit-enforcement-77f01e/.asset-image/builds/mig10/assembly_g1` |
| drawing_extrusion | G1, G2, G3 | `/Users/crisu/Project Rebirth/.claude/worktrees/style-tokens-kit-enforcement-77f01e/.asset-image/builds/survey/drawing_extrusion` |
| machine_works | G1 | `/Users/crisu/Project Rebirth/.claude/worktrees/style-tokens-kit-enforcement-77f01e/.asset-image/builds/mig11/machine_works` |
| process_heat_recovery | G1, G2 | `/Users/crisu/Project Rebirth/.claude/worktrees/rebirth-sprite-animation-assessment-709153/.asset-image/builds/process_heat_recovery-v11` |

Mountain Dam has existing draft geometry (`dam_4x2`, with the historical HSW turbine), not a finished current-spec dam kit. Treat it as a design reconciliation rather than a missing sprite. Modular dam material grades and adjustable-height visuals likewise need their own scope; the hydro contract/editor does not prove a completed dam asset ladder.

## Legacy installed assets

| Family | Grades / IDs | Evidence |
|---|---|---|
| boiler | boiler | `/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/assets/buildings/boiler/coal_boiler.glb` |
| campfire | campfire | `/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/.asset-image/generator-finishes/g2-study-source-v1/assets/buildings/campfire` |
| coking_furnace | coking_furnace | `/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/.asset-image/generator-finishes/g2-study-source-v1/assets/buildings/power` |
| digsite | digsite | `/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/assets/buildings/digsite/rudimentary_digsite.glb` |
| heat_source | heat_source | `/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/.asset-image/generator-finishes/g2-study-source-v1/assets/buildings/steelworks` |
| kiln | kiln | `/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/assets/buildings/kiln/rudimentary_kiln.glb` |
| oven | oven | `/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/assets/buildings/oven/brick_oven.glb` |
| pump | pump | `/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/assets/buildings/pump/hand_water_pump.glb` |
| storage | storage | `/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/assets/buildings/storage/timber_storage.glb` |
| tent | tent | `/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/assets/buildings/tent/communal_tent.glb` |

## Placeholder visuals, not finished bespoke assets

| Family | Grades / IDs | Evidence |
|---|---|---|
| armoury | armoury | `catalog / world_view.gd` |
| bridge | bridge | `catalog / world_view.gd` |
| crucible | crucible | `catalog / world_view.gd` |
| fortification | fortification | `catalog / world_view.gd` |
| latrine | latrine | `catalog / world_view.gd` |
| medical_station | medical_station | `catalog / world_view.gd` |
| palisade | palisade | `catalog / world_view.gd` |
| trap | trap | `catalog / world_view.gd` |
| watchtower | watchtower | `catalog / world_view.gd` |

These catalog entries may render procedural placeholders in `world_view.gd`; no dedicated GLB does not mean invisible. Check the individual gameplay representation before replacing it.

## Already refreshed and installed

Current catalog paths and review records cover machining G1–G4, rolling G1–G3, casting G1–G3, billet cooling G1–G2, carbon G1–G2, retorts G1–G3, burners G1–G4, chambers G2–G4, both lances, compressors G1–G4, generators G1–G4, steam/radial sCO2, hydro G1–G3, condensers G1–G3, coolant tanks G1–G4, workshops G1–G4 and their six room chains, separators G1–G4, fractionating trays G1–G4, contactors G1–G4, liquid filters G1–G4 and process columns G1–G3. Mechanical transmission's existing shaft/piston kit and the transformer pair also have reviewed assets.

The workshop and column aliases were explicitly resolved: `column_g*` briefs map to `process_column_g*`, and old `workshop_g3` maps to `modern_workshop`. This avoids incorrectly counting approved assets as absent. Existing reviewed status does not claim functional recipes, routing or production performance are complete.

## Transport and enclosure work

Flat belts are installed as prototypes. Trough belts, raised belts and mixed racks have approved visuals; gameplay routing and the full placement variants remain integration work. Pipes and overhead/underground cable visuals, pylons and transformer ruins also have reviewed libraries. These must not be counted as wholly missing because the old backlog CSV says not-started. Ducts, separate gravity chutes, roads/rails and vehicles need a separate transport coverage review. Enclosure walls/roofs remain concept images, not finished Blender/GLB kits.

## Recommendation

Review the refreshed **Process Chamber G1 and Gas Holder G1–G3** candidates, then continue **Ventilation G1 → Exhaust G1/G2**, one module at a time. For the next completely new chemical module, start **Gas Reactor G1**, keeping the process-column/socket contract explicit. Gas-storage source has been regenerated and refreshed. Particulate-filter source is recovered but still needs regeneration and material review.

## Evidence and limits

221 deduplicated catalog/brief entries checked. Counts: {"no-model-located": 77, "placeholder-or-no-routed-model": 9, "historical-candidate": 10, "legacy-installed": 10, "reviewed-installed": 98, "approved-staged": 9, "refresh-awaiting-approval": 3, "draft-reconcile": 1, "source-recovered-no-export": 4}. Every record contains installed-file hashes and materials or candidate paths. Available historical candidates are discovery evidence only; first path is not an approved selection. “No model located” is bounded to the listed search roots, not a claim that no backup exists anywhere. No material edits or new module builds were made by this audit. Exact agent token usage is unavailable; no child agents or image API calls.

[Machine-readable inventory](inventory.json)


## 18 November 2026 — Press G1–G4 installed

Owner approved the revised family. Exact reviewed builds G1 v27, G2 v30, G3 v27 and G4 v30 installed through a backed-up transaction. Catalog, port, routing and installed candidate checks pass; contrast and adjacent silhouettes pass in the final preview. The pre-existing Burner G3 style-tag failure is unchanged. See `../../installations/presses-2026-11-18/installed.json`.


## 18 November 2026 — Joining G1 installed, G2 built

G1 v7 was approved and installed with a backed-up transaction. Live import, routing, catalog, ports and installed candidate checks pass; the pre-existing Burner G3 style-tag failure is unchanged. G2 v9 is built and validated with720 passing checks across the G1/G2 preview; terrain contrast and23% silhouette separation meet the unchanged targets. G2 awaits owner appearance approval. G3/G4 remain concepts. See joining-g1-2026-11-18 installation receipt and joining-2026-11-18/g2-build review.
