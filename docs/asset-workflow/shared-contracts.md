# Shared asset contracts and acceptance

The batch-2 pipeline preserves connector banks, supports all three factories, and records what was actually checked. Build and preview outputs are staging artifacts. Visual approval is still required for promotion.

## Give each worker a scoped source

```sh
python3 tools/component_briefs.py packet cleanroom_g1 > /tmp/cleanroom_g1-packet.json
```

Use an actual ID from the index. The packet copies that asset's JSON verbatim, adds derived endpoint positions and the relevant material/TL/industry/ladder context, and hashes the source brief and style tokens. The original `briefs/*.json` remains authoritative. The rendered Markdown includes connector-area tables and slot-form prose; the index counts single ports, areas and total connections separately. Cleanrooms use the JSON's 6×6 footprint.

Workers read their packet, this contract and the kit API; they do not need to repeatedly ingest all nine group files. Register the resulting candidate and ladder before building. `validate_specs.py` refuses batch-2 candidates whose footprint, ports/banks, kind, height, TL, industry, slot form or moving-group names drift from their authoritative brief. A prose moving-group description still needs an explicit executable motion contract.

## Connector areas

Keep `port_areas` in the spec, ladder and catalog. An area has `id`, `area` (`pipe`, `conveyor`, `chute`), `offset`, `direction`, `kind`, and `connections`. Each connection keeps its `id`, `transport_class` and `carries`; optional zero-based `slot` preserves a connection's position when other connections are removed. Slots are row-major across the **full token grid**, not centred around the number currently occupied.

`asset_contract.ports()` / `asset_contract.gd.ports()` produce derived endpoints named `area__connection`. They retain the bank identity, row, column, lateral spacing and token row height. The builder uses the same positions for geometry, markers and fittings; coverage uses the bank-specific fitting area. Pipe banks use individual 0.09 m stubs, including liquids; they do not use the legacy twin-liquid fitting. Runtime marker, import and catalog checks consume the derived endpoints. The catalog never stores a lossy flattened substitute.

Banks are independently routed endpoints. They do not auto-connect an entire neighbouring building through the old adjacency matcher. A linear pipe/belt/chute routing system and its UI remain separate gameplay work. Adjacency classes retain their single-port contracts. Areas cannot share a tile edge with another port, exceed capacity, reuse slot/connection IDs or override their row heights.

## Mounts, slots and factories

`kind` is `module`, `building`, `attachment` or `slot_section`. Mounted parts require:

```json
{"kind":"attachment","ports":[],"mount":{
  "interface":"farm/tool-v1","position":[0,0,0],"rotation_deg":[0,0,0]
},"preview_mount":{"host":"farm_g1","socket":"tool"}}
```

The host declares `sockets`, each with an `id`, matching `interface`, transform and a positive `clearance: {min:[x,y,z], max:[x,y,z]}` box. Positions are Godot metres; rotation is XYZ Euler in degrees. The clearance box is in socket-local coordinates. Exported markers are `Mount` and `Socket_<id>`. `module_assembly.gd` checks their transforms, interface, occupancy and transformed mesh bounds before aligning the mount to the socket. Preview a part with its host staged via `--also host=STAGING`; imported tests check every declared pose and every LOD inside the socket envelope.

Host collision-free space is an authored contract, not inferred from a socket name. Review the assembled captures: the envelope test proves the part stays in its declared space, not that a poorly placed host socket avoids all host geometry. Mounts attach to the static host frame in this version. Do not promise moving-parent sockets.

`asset-promote --new` supports `power`, `retort` and `workshop`. The candidate kit allows moving groups with retort materials and LOD configuration. Attachments and slot sections get catalog entries with `placeable:false`, are excluded from the ground build menu, and use host services instead of ground ports. Attachment selection, save-state composition, recipes and grade effects remain gameplay integration work; promotion does not invent them.

## Articulation versus animation

- `static`: no moving groups.
- `articulated`: named pivot groups and rest geometry. **No working animation claim.** Legacy groups without a `motion` declaration are reported this way.
- `animated`: named groups plus an `animation` contract, passing sampled sweep and phase captures.

An animation declares `driver` (`recipe_progress` or `power_phase`), ascending `keys` with `phase` in [0,1] and `groups: {name: {pos, rot_deg, scale}}`, optional `loops: [{group,rotation_deg}]`, and explicit `states` for idle, blocked and disabled (construction may also override channels). An empty state map holds the supplied phase. Every channel is an offset from the authored rest transform. Keys interpolate linearly, hold their last value and start at the identity if not keyed at zero. A loop's rotation is whole turns per authoritative cycle; one loop per group. Runtime consumes saved recipe progress/batch count or saved power phase, never wall time. Tests and captures call the same pose sampler; the Python sampler mirrors it.

Declare `clearances: [{moving:"Rotor",against:["Static"],minimum_m:0.1}]`. An intentional exception needs a `clearance_waiver` reason. The build samples all five states, every key, and intervals no larger than 5 degrees, 5 cm translation or 5% scale, with at least 32 intervals per cycle. It checks all-LOD bounds, near-mesh triangle intersection and connected-component containment. Positive minimum distances use conservative component-box separation; close curved/interlocking shapes can be rejected and need a more specific contract/check. The reported sample density is **not a continuous collision proof** and cannot replace review of high-speed or thin-part motion. Contact pairs that deliberately touch must be designed/reviewed explicitly.

Preview captures phases 0, .25, .5, .75 and 1 in active, idle, blocked, disabled and construction states and includes them in the sheet. These are deterministic pose evidence, not video or proof of recipe correctness. Imported GLBs are posed again across the recorded sweep to verify bounds and mounted clearance. Baked GLB clips remain disabled.

## Switch parts: optional pieces shown by state

Some modules change what they show with their state rather than move: the Process Heat Recovery's inlet shows a
tine for each buried run the player has connected, and its manifold reaches exactly the outermost one. Declare
`switch_parts` in the spec (and in the authoritative brief, which `validate_specs.py` compares):

```json
"switch_parts": {"selector": "edge_manifold", "reason": "what state drives them",
  "slots": {"west": ["W1","W2","W3"], "east": ["E1","E2","E3"]}, "default": [], "preview": ["W1","E1","W2","E2"]}
```

The selector names the rule that turns a set of enabled slots into the pieces to show; `tools/asset_contract.py`
(`switch_groups`, `switch_visible`) and `scripts/module_switch_parts.gd` implement it identically. `edge_manifold`
needs, per slot innermost first, `Switch_Lid_<slot>`, `Switch_End_<slot>` and, except for the outermost slot,
`Switch_Tee_<slot>` and `Switch_Run_<slot>`, plus `Switch_Hub_T`, `_W`, `_E` and `_0`. A builder authors each with
`switch(b, group, fn)`; the kit exports every piece as its own node at the model origin (never joined into the static
model) and refuses a build that lacks one at any LOD. Budgets count the static model plus the **worst** state over
all 2^n combinations, in triangles and in surfaces; the metrics record that state. The coverage pass and
`review_render.py` show the `preview` state (`--switch W1,E3` or `none` renders any other), the preview capture shows
it in game, the Godot candidate test checks every piece at every LOD and applies three states, and the power factory
applies `default` to a newly placed module. Which slots are enabled at run time belongs to the module's own
interface; call `module_switch_parts.gd` `apply(model, contract, enabled)` when it changes.

## Explicit acceptance

New families default to `acceptance: {triangle_multiplier:1.0, exclude_port_band_surface:false, legibility:"strict"}`. Exceptions require a reason and appear in metrics/reports. Existing families explicitly preserve their historical 1.2 multiplier, band-surface exclusion and report-only legibility; those are legacy exceptions, not new defaults. Style-report families retain the legacy fitting-triangle exclusion and report the full total. Promotion still rejects reported style/coverage defects.

For ladder comparison, declare `hero: {objects:["Drum"],growth_axis:"x"}` (`x`, `y`, `z` or `max`) and `accent_objects:["Gauge","Cable"]`. The kit measures the named hero geometry and counts distinct declared accent assemblies; height of an unrelated chimney and material-class count are no longer proxies. Strict ladder previews fail missing metrics/masks or fewer than two measured growth/era/accent cues. Historical missing metrics warn; they are not presented as measured success.

Preview records 60 frame samples after warm-up at the strategy camera: median/p95 frame interval, scene draw calls/primitives, visible-versus-hidden draw-call delta, texture memory, renderer, device and viewport. Mounted measurements include the host. These are real scene measurements, include vsync and other scene costs, and are not isolated per-asset GPU timings. Optional `runtime_budget` specifies positive limits using those metric names. An absent budget means measured/report-only, not a calibrated performance pass. Use a representative crowded-scene benchmark before shipping a batch. Review visual quality separately and retain the reviewer and approval in the promotion record.

## Source and usage records

`asset-build` reopens the saved `.blend` in a fresh Blender process to check editable LODs, assembly tags and texture references. It records `source-manifest.json`, embeds it in metrics and writes output hashes to `build-report.json`. The manifest covers the brief, candidate family, builders/helpers, external geometry kit, style tokens, runtime scripts, texture inputs and Blender executable/version. Preview records the Godot version, acceptance rules, motion status, runtime metrics and capture hashes. Source changes after build require rebuilding before promotion.

```sh
./tools/asset-build ASSET --output .asset-image/builds/ASSET-v1 \
  --run-id batch2-ASSET-v1 --attempt 1 --ledger .asset-image/usage/batch2.jsonl --execute
./tools/asset-usage --ledger .asset-image/usage/batch2.jsonl --record /tmp/agent-event.json
./tools/asset-usage --ledger .asset-image/usage/batch2.jsonl --asset ASSET
```

A measured agent event is one provider request, excluding any child request totals:

```json
{"event_id":"unique-provider-request-id","asset_id":"ASSET","run_id":"batch2-ASSET-v1",
 "stage":"build","actor":"agent","attempt":1,"outcome":"passed",
 "agent_id":"builder-1","parent_agent_id":null,"model":"MODEL","effort":"EFFORT",
 "source_sha256":"SOURCE_MANIFEST_HASH",
 "usage":{"input_tokens":1200,"cached_input_tokens":800,"output_tokens":400,"reasoning_tokens":300}}
```

Use `stage` build/review/repair/retry/promote. Record builder, reviewer and child calls separately, retaining agent and parent IDs. Reasoning tokens are already in output tokens; cached input is already in input. Use `usage:null` when unavailable. The CLI locks append operations, rejects duplicate event IDs and invalid counts, and reports missing usage honestly. It does not scrape personal sessions or guess provider counters. Tool build/preview events record elapsed time; these are not agent tokens. A shared ledger can span retries, while each attempt uses a new staging folder.

Promotion stores `<id>_acceptance.json` beside installed metrics with source provenance, recorded usage/unknowns, runtime evidence, reviewer approval, staged `.blend`/GLB hashes and the **installed** GLB hash after texture externalisation. The editable `.blend` remains in staging under the existing no-Blender-files-in-git policy. Keep staging or archive it using its recorded hash. The journal also retains rollback/results evidence. No missing token event is silently reported as zero consumption.

## Regression entry points

```sh
PYTHONPATH=tools python3 -m unittest test_asset_contracts test_asset_build test_asset_preview test_asset_promote test_validate_specs test_style_tokens
PYTHONPATH=tools python3 -m unittest test_kit_enforcement
GODOT --headless --log-file /tmp/asset-contract.log --path . --script res://tests/asset_contract_test.gd
```

`tools/fixtures/pipeline.json` and `pipeline_builder.py` exercise all factories, connector banks, mounting, motion, mid-cycle collision and bounds failures in throwaway projects. They are test geometry, not production designs or registered candidates.
