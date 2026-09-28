# Water pipe G1 — preparation and interface decisions

Correction, 2026-09-27: the formerly iron routing kit below is now **G2 copper** with iron flanges and supports. G1 is brown clay with lead lining gravity drainage; G2 copper with iron fittings; G3+ machined alloys. The current review includes G1 brown clay with lead lining samples and the full G2 copper geometry kit. Grade labels in the historical preparation below are superseded; recipes and service compatibility are unchanged.

Historical status, 2026-09-27: a G1 visual candidate now exists following the owner's direct build request. See the [review](../../reviews/pipe-g1/REVIEW.md) and `data/catalog/pipe_visuals.json` for its scoped visual contract. It is **not an approved model or hydraulic runtime contract**. One active grade: G1. The preparation decisions below remain relevant to integration.

## Purpose and geometry

A reusable water distribution kit connecting pumps, storage and consuming modules. Follow the existing linear-kit proposal's 1×1 tile (2×2 m) routing cell, zero permanent workers and no building entry apron. This is a utility pipe; the dam-mounted turbine's large intake/tailwater manifold remains a distinct hydraulic connection.

Required pieces: straight, smooth elbow, tee, connected cross, end cap, isolation valve, support, riser and module adapter. A crossing without a junction must remain two separate routes and have real vertical clearance. Unused ends are capped. Intake/outfall openings are explicit terminal pieces. Curved elbows keep an open bore and continuous radius; supports cradle the pipe rather than pass through it. Check valve operating clearance and access to joints.

Use reusable half-metre extension lengths where useful, with exact endpoint adapters for existing ports. The 0.5 m extension increment must not round or move an existing connector. Establish origin, cardinal directions, endpoint tangents, circular bore and outer/flange envelopes in JSON before authoring geometry. Select a provisional utility bore and bend radius together with head-loss and clearance tests; do not infer a certified pipe pressure rating from its visual style.

## Current connector sources

The source of truth is `data/catalog/style_tokens.json`, not the older linear-asset roadmap:

| Connection | Current source dimensions | Consequence |
| --- | --- | --- |
| Individual liquid port | Heights 0.65 or 1.05 m; stub radius 0.067 m | Adapter preserves the specific installed port's height and fitting. |
| Pipe area | 3 columns × 2 rows; column pitch 0.6 m; row heights 0.65 and 1.25 m; stub radius 0.09 m | Six independently identified possible connections, each with its own route and class band. Never join the bank implicitly. |
| Dam turbine manifold | Existing hydro contract and geometry | Not interchangeable with small utility pipe; retain direct dam mounting for G2/G3. |

Do not flatten a connector area into overlapping ordinary ports. The 0.2 m difference between the upper area row and the ordinary 1.05 m tier requires an exact adapter, not a snapped half-metre riser. Verify all four rotations, flange clearance between adjacent bank stubs and routes leaving both rows. Preserve port IDs, fluid compatibility and route identity across upgrades.

## Water behaviour to implement with the kit

Use physical seconds, m³ and metres of hydraulic head. Passive pipes consume head; pumps add it. Account for length, bore, roughness and fitting losses. Reject delivery when available head is insufficient, including elevated destinations. Gravity supply remains possible from sufficient source head. Base the first bounded hydraulic model on documented assumptions and report its limits; do not claim water-hammer or air-pocket simulation.

Supply must be withdrawn once from the existing finite water source, shared across branches and delivered once. Preserve sediment and pollutant mass with the transferred water. The existing pump emits hauled Water goods; routed mode must replace that emission for the routed fraction, preventing double production. Closed valves, disconnected routes, exhausted sources and stopped pumps must not provide free water.

Decide explicitly whether the first model treats pipes as instant full conduits or stores their geometric liquid volume. Either approach needs conservative save/load and removal behaviour. Storage is finite and separate from a junction. A loop must not multiply delivery or pump energy; later networks must not inherit an undocumented whole-network capacity shortcut.

Primary hydraulic reference: [EPA EPANET](https://www.epa.gov/water-research/epanet) and its [network model documentation](https://github.com/USEPA/EPANET2.2/blob/master/User_Manual/docs/3_network_model.rst). These support the head/loss/network model, not the artistic dimensions proposed for this game.

## Materials and review

For G1 use brown clay sockets over a lead-lined bore and tied coloured cloth identifiers; reserve the existing dark forged iron for G2, with restrained working-metal faces and appropriate water identification bands. Use `tools/blender/industrial_finishes.py` roles. Determine technology level from the catalog/research contract before adding a new building entry; do not infer TL from grade alone. No universal polished chrome or concrete-like paint texture.

The first review should show the G1 kit in isometric view and one assembled pump-to-consumer example, plus close views of the elbow bore, tee junction, valve, disconnected crossing and a populated two-row connector bank. Use actual Godot lighting alongside source renders. Measure draw calls/surfaces, triangles, texture use and runtime cost. Required verification covers endpoint alignment, unobstructed bores, supports, valve access, all rotations, shared supply, uphill head, pollution conservation and save/load without duplication.

The owner subsequently requested direct geometry, contents indicators for every liquid/gas, and supported 1–5 m tiers. Those visuals are built for review using the existing finish scheme; no new image API request was made. Model/integration approval remains pending. G2–G4 and steam simulation are not part of this active build step.
