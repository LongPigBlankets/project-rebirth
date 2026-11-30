> Historical audit: superseded by the 13 October [module coverage audit](http://127.0.0.1:8734/module-coverage/), which includes installed updates and recovered pilot source.

# Remaining module materials — refreshed 27 September 2026

G4 coolant bank v8 has owner appearance approval at the exact hash in [its approval receipt](../coolant-tanks/approval.json). This audit changes no asset materials and promotes nothing.

**Recommended next: casting, then billet cooling, one asset at a time.** They are active game modules with clear source ownership and no located shared-finish replacement. Follow with carbon/exhaust/ventilation, then generators, assembly and forming.

Follow-up: generator G1–G4 appearance is now approved ([current review](../generator-finishes/CURRENT-REVIEW.md)). Owner selected mechanicals next; [rolling mill G1–G3](../rolling-mill-finishes/CURRENT-REVIEW.md) now have shared-finish candidates: G1 orange reduced, G2 orange accents increased per owner direction, G3 ready for appearance review (production surface gates 13/8, 17/10 and 14/10 remain open). The inventory counts below describe the earlier audit snapshot.

## Evidence

Scanned 53 GLBs in the current game asset tree: 3 embed the shared industrial maps, 19 still use legacy/custom maps but have staged shared-finish versions, and 31 have no located staged shared-finish replacement. These are file counts, not building counts: several files are fallback/pilot alternatives. The inventory includes 16 additional staged asset IDs and 26 available historical exports.

`steel_factory.gd` currently routes casting to `casting_press`, cooling to `cooling_spray`, carbon feeding to `carbon_grinder`, ventilation to `ventilation_salvaged`, the old process chamber to `process_chamber_industrial`, and the old heat source to `heat_source_octagonal`. Do not count their legacy fallback files as separate mandatory updates.

The scanner now discovers material-refresh, condenser and coolant-tank stages, which the previous path filter omitted. It also excludes preview project copies. A latest-file timestamp or shared texture name establishes only that a candidate exists; exact-hash review receipts determine acceptance. Known concrete-only legacy slots may already receive FineConcrete through `building_finish.gd`; mixed refractory/concrete slots still need component separation.

## Material passes already exist

- Machining G1–G4; mechanical transmission; retorts; steam/radial sCO2: shared-finish candidates exist. Reconcile reviewed hashes and later dark-iron revisions for integration. Radial sCO2 is authoritative; historical axial sCO2 is excluded.
- Process Chamber G2–G4, Burner G1–G4 and both lances: refreshed and appearance-approved in the metallurgy review. They are not new repaint jobs.
- Compressors G1–G4: chemistry-green/shared-finish candidates exist. Concrete and category follow-up is already reflected in the review artifacts.
- Condensers G1–G3 and coolant tanks G1–G4: shared-finish candidates exist, including the newly approved G4 tank bank. New geometry and liquid-phase/gameplay work are separate.
- Hydro G1–G3: shared-finish exports are already in the game asset tree.
- Pipes: shared finish/indicator work exists in its separate routing study; pipe gameplay is outside this audit.

## Still requiring a material pass or source recovery

| Order | Family | Current evidence | Next work |
|---|---|---|---|
| 1 | Casting and billet cooling | casting_press; cooling_spray (active replacements for casting_mould/cooling) | Separate concrete feet, dark cast frames, working rollers/rods, satin wet plumbing and rough cabinets. Preserve mould coating, hot metal and water effects. |
| 2 | Carbon handling; exhaust and ventilation | carbon_grinder + carbon_chamber_adapter; exhaust_tower/chimneys; ventilation_salvaged | Component mapping remains undone. Exhaust Foundation currently uses refractory; distinguish foundation concrete from hot lining. Preserve coal, soot, duct insulation and working machinery. |
| 3 | Generators | generator_g2–g4 historical GLBs and generator_family_builder.py | New satin/dark/working-metal roles are absent. Preserve copper windings, porcelain, insulation and hydrogen-service distinctions. Resolve G1 source separately. |
| 4 | Assembly and forming | assembly_g2–g4; rolling_mill_g2/g3; drawing_extrusion_g2/g3 | Available historical exports still have legacy finishes; builders have no family finish pass. Polish contact rolls/dies and shafts selectively, distinguish frames and cabinets. Locate G1 outputs before authoring all grades. |
| 5 | Legacy furnace, boiler, chamber and workshops | basic_blast_furnace variants, coal_boiler, coking_furnace, process_chamber_industrial, heat_source_octagonal, workshop variants | Old active families coexist with refreshed chamber/burner ladders. Decide which stay before duplicating work. Review concrete, brick/refractory and dark iron; preserve wood and copper where appropriate. Steam behaviour stays deferred. |
| 6 | Gasholder and particulate filter | G1–G3 gas storage; G1–G4 particulate filter: historical reviews, missing pilot worktrees | Recover authoritative source/artifacts and close earlier geometry/access issues first. No claim that these have received the shared finishes. |
| 7 | Dam variants and process heat recovery | Historical dam_4x2–8x2, hsw_turbine, process_heat_recovery_g2 | Reconcile the newer dam/Mountain Dam scope and heat-recovery ownership before a finish pass. The axial sCO2 alternative is superseded and excluded. |

## Integration and budget work, not missing material design

The game tree still has legacy GLBs for many already-reviewed modules. Installing the chosen accepted artifacts is a separate queue; this audit has not replaced them. Appearance approval does not erase the recorded production surface gates:

- Process Chamber G2: 18/16 surfaces; G4: 25/20.
- Burner G3: 12/10; electric injection lance: 12/10.
- Compressor G2: 11/10; G3: 14/10.

These figures use their review's accounting convention (excluding the port-band surface where specified). Resolve material consolidation or an explicitly accepted allocation; do not silently widen limits. G4 coolant bank passes its own current production geometry/material budget.

## Lower-priority and missing geometry

Hand pump, campfire, digsite, kiln/oven, timber store, tent and early workshops also lack embedded shared industrial maps. That is not evidence they should all acquire the industrial metal palette. Review their concrete/stone, brick and iron components only where applicable; preserve natural wood, canvas and copper.

Scrubber (`contactor_g1`) and the modular process column remain the subsequent chemical geometry/contract work. Missing models are not finished assets awaiting repaint. Historical Mountain Dam/HSW and old dam variants also require reconciliation with the newer water briefs.

## Limits

Read-only material/source/factory audit; no fresh geometry or image review, no Blender rebuild and no installation. It does not certify historical engineering, animation or live rendering. Gasholder/filter original pilot source paths remain absent; the old independent review supplies evidence of earlier work, not recovered editable assets or closure of its defects. Agent tokens are unavailable; no subagents or image API calls were used.

Sources: `assets/buildings`, `.asset-image` (excluding copied preview projects), `tools/candidates`, family builders, `scripts/steel_factory.gd`, `scripts/building_finish.gd`, current review/approval manifests, and the historical pilot independent review. Exact available artifact paths and hashes are in [inventory.json](inventory.json).
