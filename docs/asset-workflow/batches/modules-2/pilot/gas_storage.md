# Sol worker: Gas storage

Read this file, `README.md`, and `gas_storage.json` in this directory. Assigned model: **gpt-5.6-sol / xhigh**. Own only `tools/blender/gas_storage_builder.py`. Do not launch until the coordinator supplies an isolated worktree and the launch revision.

## Scope

`gas_storage_g1`, `gas_storage_g2`, `gas_storage_g3`. Build the complete progression; do not work on other ladders or steam.

Keep G1's 5×5 and 7.8 m cap; G2's 6×6 and 14.2 m cap; G3's 6×6 and 14.8 m cap. Preserve the three 4.2 m pressure spheres at G3, their 1 m red girth bands, and the current north/south gas ports. Do not turn the signal-red band into a red hemisphere. Capacity balancing and ice/water gameplay are deferred. Author G1/G2 fully raised at rest; preserve separate bell/lift/ladder groups. Resolve any buried tank geometry with a narrow, named `below_ground` allowance in `export_candidate`, never a blanket bounds waiver. Full-to-empty travel, water seals, clearance sweeps and the stock-fill runtime driver are later motion work. Keep each governor/valve assembly visible and maintain access paths.

## Minimal reading and work order

1. Read the scoped packet and `tools/candidates/gas_storage.json`. Read `docs/asset-workflow/shared-contracts.md` and `tools/blender/candidate_kit.py` once. Follow a helper definition only when needed. Do not read all builders, global context or all briefs.
2. Run `./tools/asset-pilot preflight`. Confirm all assigned routes dry-run successfully. Replace the explicit `PILOT_NOT_AUTHORED` scaffold with real geometry using `build(b)`/`SPEC`, the shared materials, `moving()` and `export_candidate()`. Never generate a box proxy and label it finished.
3. Write a short design map in `.asset-image/pilot/design.md`: Hero_ objects, each Accent_ prefix and its actual assembly, named groups/pivots, rest pose, narrow underground allowances, component/port paths and LOD simplifications. Hero_ must describe the actual hero, not a chimney used to fake growth. Preserve `accent_brief_map` in the candidate contract.
4. Complete and preview the first rung; return its captures to the coordinator for an early visual check. Then build remaining rungs with consistent proportions/material vocabulary. Make small repairs using the exact failing checks; cap design repair rounds at two per rung.
5. Freeze the family builder, rebuild EVERY rung to new `*-final` folders, then run the full ladder preview below. Any later edit requires another consistent final rebuild. Do not change shared code/candidate contracts to make a check pass.
6. Return the result JSON, usage ledger, technical report, unresolved issues and commit containing only your builder. Do not promote or claim validated animation. Stop after delivery.

## Commands

Run from the worktree root. These final folder names must not already exist; use a fresh numbered suffix for subsequent verification attempts.

```sh
./tools/asset-pilot preflight
./tools/asset-build gas_storage_g1 --output .asset-image/pilot/builds/gas_storage_g1-final --run-id pilot-gas_storage-final --attempt 1 --ledger .asset-image/pilot/usage/gas_storage.jsonl --execute
./tools/asset-build gas_storage_g2 --output .asset-image/pilot/builds/gas_storage_g2-final --run-id pilot-gas_storage-final --attempt 1 --ledger .asset-image/pilot/usage/gas_storage.jsonl --execute
./tools/asset-build gas_storage_g3 --output .asset-image/pilot/builds/gas_storage_g3-final --run-id pilot-gas_storage-final --attempt 1 --ledger .asset-image/pilot/usage/gas_storage.jsonl --execute
./tools/asset-preview gas_storage_g1 --staging .asset-image/pilot/builds/gas_storage_g1-final --also gas_storage_g2=.asset-image/pilot/builds/gas_storage_g2-final --also gas_storage_g3=.asset-image/pilot/builds/gas_storage_g3-final --ladder --output .asset-image/pilot/previews/gas_storage-final --execute
```

For a single-rung checkpoint omit `--ladder`/`--also` and use a new preview folder. An initial run plus two repair runs uses attempts 1, 2, 3; record actual attempt numbers and distinct run IDs. The shared host lock serializes heavy jobs automatically.

## Handoff

Write `.asset-image/pilot/results/gas_storage.json` with `assets` entries for all assigned IDs; each has absolute `staging`, `preview`, and `ledger` paths (see README). Link the shared final ladder preview for every rung. Include failed/pending rungs with their failure log in the report instead of omitting them. Record each agent request once, with the assigned IDs in `asset_ids` if shared. Usage unavailable means `usage: null`, never zero.

The coordinator owns final isometric gallery generation, visual acceptance and any promotion.
