# Process Heat Recovery G2: concept pass

Concept pass for the second rung, from the brief `process_heat_recovery_g2` in
`docs/asset-workflow/batches/modules-2/briefs/thermal_chemical.json`, which stays the authority for geometry.

| Step | File | What it established |
|---|---|---|
| Brief | [brief.md](brief.md) | TL3 induced-draught heat main; budget agreed with the owner: one high generate plus up to two edits |
| v1 | [prompt-v1.md](prompt-v1.md), [review-v1.md](review-v1.md) | The steel T of ducts with actuators and cables, the slate-blue chamber and fan, the guyed stack and the cabinet all read at once; the inlet regressed to the arrangement the owner rejected in G1 build v7, because its G1 reference predates the rake ruling |
| v2 | [revision-v2.md](revision-v2.md), [review-v2.md](review-v2.md) | With the built G1 as reference, the rake is right: collars at the edge, outer two lidded, tines turning in to a manifold that ends in the outer tines. **Concept of record** |
| v3 | [revision-v3.md](revision-v3.md), [review-v3.md](review-v3.md) | Moving the fan's discharge made it slope and turned the cone into a dome; not adopted |

The build follows v2's fan after the owner's review of build v1: an upright scroll on a stand, discharging onto the
crown (the brief's first override, a flat fan discharging into the chamber's side, hid behind the chamber).

- Model: `gpt-image-2.5-sunburst-2026-09-08` via `./tools/asset-image`, run in the owner's terminal; 1536x1024, high.
- Requests: 3 (1 generate with the G1 v4 concept as reference, 2 edits), no retries. Tokens 3,939 / 5,065 / 3,422.
- Images and request records: ignored `.asset-image/concepts/process_heat_recovery_g2/`.

**State:** installed 2026-09-23 ([module page](../../../modules/process_heat_recovery_g2.md)); build record below.

## Build, 2026-09-23

Builder `tools/blender/process_heat_recovery_builder.py` (`build_g2`), spec `process_heat_recovery_g2` in
`tools/candidates/process_heat_recovery.json`; builds and previews in the ignored `.asset-image/`.

| Build | What changed | Result |
|---|---|---|
| v1 | First build from the brief: weathered-iron steelwork, a flat vertical-shaft fan on a platform at 2.1 m | Budgets, candidate, ladder and contract tests pass; strict legibility fails (0.28 against grass 0.29). Owner: the fan lacks the concept's ventilation plant on top |
| v2-v3 | Steelwork in a new family plate, `Local_SteelPlate`, at albedo 0.25 and then 0.175 | 0.25 passes strict legibility (0.40); the owner chose darker; 0.175 gives 0.37 |
| v4-v6 | The concept's fan: upright Sirocco scroll on an east-west shaft, top discharge dropping onto the crown, motor behind a guarded coupling; plate at 0.10 ("darker metal") | 0.34: legibility report-only by the owner's choice, with the reason in the spec |
| v7-v10 | Owner review of v5: a bigger scroll on an open steel table | The larger model diluted the port bands below their floor (0.75 % against 0.755 %) |
| v11-v12 | Heat-class orange on the three duct-mouth flanges, as v2 rims them, and on the stack's middle section (owner) | Candidate test 44,926 checks, ladder, contract and report-only legibility (0.36) pass; v12 (the spec's final waiver reason) promoted with `asset-promote --new` |
