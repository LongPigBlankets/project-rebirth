# Current direction — 2026-09-26

The bounded river simulation now exists. See [the current game completion audit](../water-system/GAME_COMPLETION.md) for verified remaining work; the historical measurements below predate it.

The historical plan below is superseded by [the scoped hydro briefs](../asset-workflow/briefs/hydro/README.md) and `water-system.json`. Pipes are the only constructed water transport. River dams have G1 1–2 m, G2 1–5 m and G3 1–10 m selectable heights and 1/2 m width segments; G1 wood, G2 brick/metal, G3 concrete/metal (TL3+). Former Pelton G3 is now a separate single-grade Mountain Dam draft up to 80 m; Hydro G3 is Kaplan. Intake/output connection elevations are separately adjustable in 0.5m steps; only output < input can be committed. See the scoped adjustable-heights contract and interactive review editor. Build briefs and Kaplan review first; simulation and western sloping river next. **Do not implement the old visual-only/flat-power Stage 0 or its canals/earthworks assumptions.**

---

# 6. Dams: river systems, water management and height management

**Verdict.** A dam asset already exists as a built candidate (five widths, a turbine chamber, a Pelton turbine designed to sit inside it), but the world it needs does not: water is a static set of tiles regenerated from a sine formula on every load, the water surface is one flat plane at a fixed height, flow direction is a hard-coded constant, terrain is forced flat within two tiles of water, the terrain mesh is built once, and hydro output ignores water entirely. A dam that changes the river therefore needs four new simulation layers before it needs more art. The plan below stages it so a placeable dam ships early (visual only, honest about it) and each later stage adds one layer with its own tests.

## 6.1 What exists (measured)

| Aspect | Today | Reference |
| --- | --- | --- |
| Water tiles | `water_tiles: Dictionary[Vector2i] -> true`, written once by `map_generator.gd:4-9` (river: `river_x = 23 + round(sin(y*0.075)*5)`, 4 tiles wide, rows 0–99; pond: radius-8 circle at (73,67)) and `map_expansion.gd:18-20`; not saved, regenerated on load | `scripts/world_state.gd:41,1106` |
| River vs pond | Same dictionary; distinguished only by boundary flood fill (`power_network.gd:9-21`, `water_access.gd:9-13`) and by `x < 40` / `x > 90` constants | `scripts/river_details.gd:19-21,30` |
| Flow | Direction always +Z with a lateral term from the channel centre; speed a wetness ramp 0.10–0.9; a 512² baked current map for the shader; "not a fluid simulation" | `scripts/river_details.gd:2,19-21,98-111` |
| Water surface | One un-subdivided `PlaneMesh(200, 520)` at y = −0.12; the shader discards where the shore mask < 0.49 | `scripts/terrain_layer.gd:174-179`, `shaders/river.gdshader:30-31` |
| Riverbed | Carved by the wetness mask, max depth 0.95 m, ground datum −0.035 | `scripts/terrain_layer.gd:81-101` |
| Elevation | Sparse 0.5 m lattice, four hand-authored hills; **every tile within 2 cells of water is forced to 0**; heights clamped to [0, 32] | `scripts/terrain_elevation.gd:3-9,22-24,47-58` |
| Terrain mesh | 401×401 grid built once at startup; only clearings update later | `scripts/terrain_layer.gd:137-148`, `scripts/world_view.gd:107,336` |
| Pathfinding | Water tiles are `set_point_solid`; hills block by missing edges and cost; nothing recomputes on water change | `scripts/world_state.gd:147-148`, `scripts/terrain_navigation.gd:27-50` |
| Bridge | Exactly 6 tiles: 1 dry + 4 water + 1 dry | `scripts/bridge_layout.gd:3-12` |
| Water wheel | Western 1-tile strip in flowing water, rest dry; output a flat recipe rate × condition, no flow or head term | `scripts/power_network.gd:22-29,54` |
| Schema | `cell.terrain` is `land`/`water`; `water_neighbours` declared and never filled; no level, depth, flow or reservoir field | `scripts/data/data_schema.gd:25` |
| Tests pinning this | water level stays 0 on every water tile (`tests/hills_test.gd:96-99`), pond profile exact (`tests/landscape_test.gd:40`), scenery never alters water tiles (`tests/river_detail_test.gd:19`), every bank tile has `x < 40` (`tests/river_water_test.gd:16`) | |

## 6.2 What the dam candidate assumes

From `.asset-image/batches/modules-1/dam/design.md`, `hsw_turbine/design.md` and the uncommitted `tools/candidates/hydro.json`:

- One parametric arch-gravity dam in five widths, footprint `[N, 2]` for N = 4…8, height ≤ 8 m, no ports, `preview_site: "river_crossing"`, previewed with the turbine dressed at dam tile offset (1, 0).
- Levels in dam-local metres: bed −0.99, tailwater −0.12, implied pond +3.90 (= spillway crest), chamber soffit 4.25, crest road 4.70, lamps to 7.6. Spillway bays on N ≥ 5. Intake block, embedded penstock, downstream portal, contraction joints.
- The High Power Hydro Turbine is a horizontal-shaft Pelton with a stated design head of 80 m, "which a ≤ 8 m game dam cannot give"; the dam stands in for a high reservoir. Output 172 kW at the runner, 120 rpm coupling east at 1.05 m.
- The previews (`dam/preview-4x2-v3/review-sheet.png`) show the 4×2 dam standing in the river with unchanged water on both sides, the turbine platform on the bank, and no reservoir. That is the honest current state: a static crossing.

Two mismatches to resolve at design time:

1. **Width.** The channel is a fixed 4 tiles wide. Only a 6×2 dam can obey the bridge-style rule (one dry tile each end); 4×2 sits entirely in water with no abutment tiles, and 7×2 or 8×2 need a wider channel that does not exist. Either the map generator gets variable channel widths (a reach table, 6.4 stage 2) or the first shipped dam is 6×2.
2. **Head.** An 8 m dam on a 1 m deep river gives ~4 m of head, not 80 m. The gameplay mapping must be explicit: either "head class" tiers (wheel < 1 m, run-of-river turbine ~1.5 m, dam 4 m) with a fictional multiplier that reaches the design doc's "dam-scale" tier, or the Pelton becomes a Francis unit rated for the head the map can give and the Pelton is reserved for a mountain expedition site (`docs/design/expeditions-and-comms.md` already lists hydro heads there).

## 6.3 The gap list

1. Water is not state: not saved, not mutable, no owner, no level (`world_state.gd:41,1084,1106`).
2. No flow graph: no reaches, discharge, gradient, source or mouth; downstream is a constant (`river_details.gd:19-21`); the boundary flood fill is the only topology (`power_network.gd:9-21`) and a dam would split it and silently strand upstream wheels.
3. The water surface is a constant in a shader, not data (`terrain_layer.gd:174-179`).
4. Terrain forbids relief near water (`terrain_elevation.gd:22-24`), so there are no banks, abutments or valley walls to hold a reservoir.
5. The terrain mesh, shore mask, flow map, bank list and navigation are built once; nothing rebuilds them when water changes.
6. Bridge and wheel placement hard-code the 4-tile channel (`bridge_layout.gd:10-11`, `power_network.gd:24-28`).
7. Hydro output has no water term (`power_network.gd:54`); recipes have no head or flow inputs.
8. No schema fields for level, depth, flow, upstream or reservoir (`data_schema.gd:25`).
9. Four tests pin the flat-water invariants (6.1).
10. The dam candidate has no catalog entry, no placement rule, no ports and no simulation.

## 6.4 Staged plan

### Stage 0 — placeable dam, visual only (small)

- Catalog entry `dam` (6×2 first), `module: false`, no workers, cost from the design doc's Construction Equipment gate or provisional, research after Hydro G2.
- Placement rule generalising `bridge_layout.gd`: the long axis spans the channel; end tiles dry, interior tiles water; both banks level. Reuse the `river_crossing` preview site logic.
- The turbine chamber accepts the `hsw_turbine` (2×2) at dam offset (1, 0) through the ordinary port rule: give the dam a `penstock_out` port (transport class `water_head`, height 1.05, facing the chamber) and the turbine a matching `penstock_in`, so the existing green-port feedback and `port_heights_test.gd` cover the pairing. Its `mechanical_out` joins the shaft network as today.
- Power: a flat "dam-scale" rate for a connected turbine (the same abstraction as the wheel's 10 kW), labelled in the inspector as provisional.
- Water stays unchanged. The inspector says so ("Reservoir simulation not implemented").

This ships the asset ladder (wheel → turbine → dam + turbine) without lying about hydrology, and it is the point at which the art of doc 02's hydro ladder can be finished.

### Stage 1 — water as data (medium)

Data model (`scripts/data/water_data.gd`, schema in `data_schema.gd`):

```text
WaterBody { id, kind: river_reach | pond | reservoir, tiles: [Vector2i], surface_level: float, bed_level: float, upstream: [body ids], downstream: [body ids] }
cell.water_level (float, absent on land), cell.water_body (id)
```

- `world_state.water_bodies` is authoritative and saved (save version bump with a migration that rebuilds bodies from today's generator); `water_tiles` becomes a derived index.
- The generator emits bodies: one river reach chain (north boundary → south boundary, split at the pond's latitude only if they ever join) and the pond.
- Rendering: one water mesh per body at its `surface_level` (a `PlaneMesh` per body is enough while levels are uniform per body), the shore mask built from `water_bodies` instead of `water_tiles`, `river_details.rebuild()` re-baking the current map on change (it already re-bakes on clearance change), banks rebuilt by `water_access.rebuild_banks()`.
- Navigation: `set_point_solid` from the derived index; a `water_changed` signal drives the rebuilds.
- Tests: bodies round-trip through save/load; derived tiles equal the old generator's tiles for an unchanged map (so `hills_test`, `landscape_test` and `river_water_test` keep passing with only their data source changed).

### Stage 2 — flow graph and head-based hydro (medium–large)

- Each river reach gets `discharge` (m³/s, authored in a new `data/catalog/water.json`, one base value plus optional tributaries) and `gradient`; `direction_at()` reads the reach chain instead of the +Z constant.
- A completed dam splits its reach: the upstream body becomes a `reservoir` whose `surface_level` rises from the river level toward the dam's `spillway_level` (3.90 above ground in the current design). Reservoir extent = flood fill upstream over tiles whose terrain height is below the level; with today's flat floodplain that is the whole valley, which is why stage 3 must precede any level above ~0.5 m. Fill time = reservoir volume / discharge; while filling, the downstream reach carries reduced flow; when full, flow passes over the spillway and the downstream reach recovers.
- Head = reservoir level − tailwater level. Turbine output = k · Q_turbine · head · efficiency mapped to game kW so that the wheel (≈0.5 m head) gives 10 kW and a full 4 m dam gives the "dam-scale" tier; the constant k is a balance value in `recipes.json`, not physics.
- Controls: a sluice/spillway gate stat on the dam (open fraction) so the player can pass flow downstream for the pump, drinking spots and fish; fishing and pump placement read `water_bodies`.
- Tests: reservoir fills and stabilises at spillway level; head and output scale; downstream flow during fill; the wheel's boundary-connected rule replaced by "on a live reach"; save/load of levels mid-fill.

### Stage 3 — height management (large)

- Lift the 2-cell zero rule: banks may hold relief up to `STEP` above the water level; the generator gives the river a valley profile (bank lip 0.5 m, valley shoulder 1–2 m) so a reservoir has a shape; keep the floodplain flat elsewhere.
- Earthworks: the digsite already removes 1 m cubes from a selected plot; add a `fill` counterpart (dirt as the input good) so the player can raise levees and lower spillway channels in 0.5 m steps on the existing lattice. Buildings still require level footprints (no automatic flattening), so earthworks become the way to prepare a dam site.
- Flooding rules: a tile with height below a body's level joins the body (becomes water, solid for navigation); buildings on it are disabled with a status; bridges need deck clearance above the level; drinking spots and pumps follow the new banks.
- Terrain mesh: chunk the 401×401 grid (e.g. 25 × 25 chunks of 16 × 16 cells) so a level change rebuilds only touched chunks; the shore mask and detail batches already accept partial updates.
- Tests: levee blocks flooding; over-topping floods a lower tile; buildings disable and re-enable; navigation updates; performance of a partial rebuild under a frame budget.

### Stage 4 — presentation (small, after 1–3)

Reservoir water uses the pond motion profile (already gentler), the dam toe gets the wheel froth shader at the tailrace, wet-bank blending follows the current level, the intake gate is a moving group for the phase sheet (doc 01), and the crest lamps use the TL4 lamp material.

## 6.5 Tests to change

`tests/hills_test.gd:96-99` (water level 0), `tests/landscape_test.gd:40` (pond profile constant), `tests/river_detail_test.gd:19` (water tiles unchanged), `tests/river_water_test.gd:16` (bank x < 40), `tests/power_buildings_test.gd` shoreline cases, `tests/water_wheel_render_test.gd` positions. Each stage above states which invariants it replaces; do not weaken them before the replacing test exists.

## 6.6 Decisions for the owner

1. Ship the dam at stage 0 (visual crossing with a flat "dam-scale" rate) or hold it until stage 2? Recommendation: stage 0 now, because the hydro ladder art is otherwise blocked and stage 0 costs little.
2. First dam width: 6×2 with the current channel, or add reach widths to the generator first?
3. Head model: fictional head classes (keeps the Pelton) or a Francis unit at real map head (keeps physics, moves the Pelton to expeditions)?
4. Reservoir scale: with the current flat floodplain any level above the bank floods the camp; stage 3's valley profile changes the map generator and every saved map. Decide whether new-map-only is acceptable.
5. Whether earthworks (fill) belong to the digsite or to a new Construction Equipment recipe as the design doc's gate suggests.
