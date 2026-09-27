# Three-ladder production pilot

Prepared for **three Sol workers at Extra High**, one complete ladder per worker: gas storage (3 assets), machine tools (4), particulate filters (4). This is a launch package; no worker has been started and no pilot asset has been accepted. Steam work is deferred.

The first gate is **editable, articulated geometry**: source Blender files, three-LOD GLBs, real Godot import/runtime measurements and visual review. Working animation, storage-fill binding, maintenance cycles, recipe logic, particles and sound are separate gates. A named group never counts as validated animation. Do not promote these assets as animation-complete.

## Launch procedure — coordinator

1. Run `./tools/asset-pilot preflight` from the committed branch. It checks the frozen shared files, scoped briefs, candidate contracts and pinned Blender/Godot/geometry-kit hashes. `toolchain.json` records executable versions and content hashes. Any mismatch must be explained and the package deliberately regenerated before launch.
2. Create three isolated Git worktrees from **the same preparation commit**, with branches `asset-pilot/gas-storage`, `asset-pilot/machine-tool`, and `asset-pilot/particulate-filter`. Record `git rev-parse HEAD` as the launch revision. Each worker reads its named `.md` instruction file and `.json` packet here. Do not dispatch the full conversation, all nine brief files, or the generated global context. Do not ask a worker to rediscover the pipeline.
3. Launch exactly one `gpt-5.6-sol` / `xhigh` worker in each worktree. Only the worker's assigned builder file is editable; stage/output files go under its ignored `.asset-image/pilot/` tree. Shared tools, tokens, candidate budgets, registry, briefs, tests and factories are coordinator-owned. No child agents, paid concept generation or promotion. A change to a frozen contract requires coordinator review; it is not a worker repair.
4. Let all three reason/model in parallel. `asset-build`, `asset-preview`, and gallery rendering automatically share a host/user file lock, so only one heavy Blender/Godot job runs at once. Workers must use these wrappers. Do not run raw Blender/Godot jobs concurrently. Wait time consumes no model work.
5. Inspect the first rung from each worker before investing in later rungs: port placement, hero readability, materials, proportions, source editability. This is an intermediate checkpoint; after family code is frozen, **rebuild every rung** and preview the whole ladder. Editing a family builder invalidates earlier builds of that family.
6. Merge only the three owned builder changes into the coordinator checkout. Final source manifests exclude unrelated family builders, so merging a sibling builder does not invalidate finished assets. The builder dependency scanner follows literal Python paths and local imports; use the shared kit and literal helper paths, not computed external imports. Shared helpers remain pinned; if one changes, rebuild affected assets. Re-run preflight and inspect each source manifest. Do not rewrite provenance hashes to make stale results pass.
7. Combine the three result files using the gallery command below. Review all 11 models at a shared scale within each ladder. Keep failed/missing cells visible. Approve geometry explicitly after visual review; working animation remains pending. Only then decide whether to expand production or commission the motion pass.

## Acceptance and bounded repairs

- All three LOD triangle caps are hard caps: multiplier **1.0**. Surface cap **24**, including port bands. Near caps: gas storage 24k/32k/32k; machine tools 24k/24k/28k/32k; particulate filters 16k/18k/22k/24k. Medium is half near; far one quarter. These are ceilings, not targets.
- Coverage, port positions/bank identity, boundaries, editable source, imported GLB and strategy legibility must pass existing checks. Ladder preview requires two measured progression cues per step; `Hero_` excludes unrelated masts/chimneys, and `accent_brief_map` maps each required prefix to a real assembly. Do not inflate accent counts with arbitrary subdivisions.
- Runtime captures must record actual frame intervals, draw calls and texture memory. The pilot's explicit visible draw-call delta ceiling is **128** in the existing preview scene. This is an initial containment limit, not a shipping performance claim. Frame time and texture memory remain measured/report-only until a crowded scene target is calibrated. No new texture generation for this pilot.
- One initial build plus at most **two repair rounds per rung**. Before a repair, write the failed checks and the proposed correction in the ladder log. After two unsuccessful repairs, stop that rung and report the blocker; do not silently relax thresholds or regenerate everything. Final deterministic rebuilds after freezing the family are verification, not extra design retries.
- The Blender source must reopen in a fresh process; all editable LOD collections, assembly tags and packed/resolvable images must pass `check_source.py`. Exported geometry must retain the intended pivots. A rest-pose pass is explicitly insufficient for working-motion approval.
- Visual reviewer checks SW/NE/game-distance captures plus the isometric row: hero silhouette, TL cues, sensible engineering paths, no clipping or floating detail, correct connections, useful LOD simplification. A failed technical check or a missing image cannot be hidden by a good-looking gallery tile.

## Brief decisions for this pilot

The source JSON is authoritative for geometry and connections. Its open questions remain in each packet, with the bounded dispositions in the worker instructions. Keep the currently specified rungs, footprints, heights, port/carries lists and component forms. Recipe balance, new goods, consumption and capacity questions do not require asset workers to change geometry. These pilot dispositions are implementation choices, not invented owner rulings. If components cannot fit together consistently, report the specific conflict before changing a dimension or port.

Gas storage is shown in the **full, raised rest pose** at G1/G2. This keeps the intended scale readable. The telescoping groups remain independent for a later stock-driven motion pass. Do not use recipe phase as a fake storage-fill driver. Machine maintenance motions and dust/cloth effects likewise remain descriptions for the separate motion pass.

## Review output

The checked-in [HTML](review/index.html) and [Markdown](review/index.md) currently contain three rows and 11 honest pending cells. Production results use this shape (absolute paths, no shell interpolation):

```json
{"assets":{"gas_storage_g1":{"staging":"/absolute/staging/gas_storage_g1-final","preview":"/absolute/previews/gas_storage-final","ledger":"/absolute/usage/gas_storage.jsonl"}}}
```

Include every rung in its ladder's result file. The tool checks build artifact hashes, source provenance, editable-source status, matching preview provenance and capture hashes before reporting technical success. It renders actual exported near-LOD GLBs with the same orthographic SW isometric camera, lighting, target and metres-per-pixel within each row. It copies models/reports/captures into a portable local bundle; `.blend` and generated media stay outside Git.

```sh
./tools/asset-pilot gallery --render --output .asset-image/pilot/review-final \
  --results /absolute/gas-storage-results.json \
  --results /absolute/machine-tool-results.json \
  --results /absolute/particulate-filter-results.json
```

Open `index.html`; `index.md` is the portable companion. HTML rows scroll horizontally on small screens and preserve equal image dimensions. Blender isometric captures show the exported materials; the linked Godot captures/runtime report remain required evidence of the actual game renderer. The gallery never marks appearance accepted automatically.

## Usage and provenance

Keep one append-only ledger per ladder. Import actual provider request counts with `tools/asset-usage --record`, including builder/reviewer calls and repairs. Use `asset_id: "ladder:gas_storage"` plus `asset_ids: ["gas_storage_g1", "gas_storage_g2", "gas_storage_g3"]` for a request shared across that ladder. Record one event per request; do not duplicate it per rung or include child totals in a parent. Global comparisons deduplicate by `event_id`; per-asset totals can include shared requests and must not be added together. There are no children in this pilot.

Record model `gpt-5.6-sol`, effort `xhigh`, agent ID, run ID, attempt, stage, outcome and source hash. Reviewer events are separate. Reasoning tokens are included in output; cached tokens are included in input. If the agent host does not expose per-request usage, write `usage: null` and say so. The tooling does **not** automatically obtain provider telemetry; no estimates count as measured usage. A pilot with unknown usage can be reviewed for geometry but cannot establish comparative token efficiency. Tool wall time and token consumption are different measurements.

Every accepted artifact retains the brief, family spec, transitive builder/helper, kit, texture and tool hashes. Archive the full gallery/staging/ledger bundle, including source Blender files, outside Git. Check in builder source, decisions and review summary. Expand beyond three ladders only after visual quality, repair rate, actual resource cost and usage completeness have been reviewed.
