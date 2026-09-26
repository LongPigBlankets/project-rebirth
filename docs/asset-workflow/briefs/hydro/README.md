# Rivers, dams and pipe-fed hydro

Owner direction, 2026-09-26. This pass changes briefs and builds Kaplan G3 for review. River simulation, terrain generation, dam placement and hydraulic gameplay are the next pass.

Authoritative scoped packets: [water-system.json](water-system.json), [kaplan-g3.json](kaplan-g3.json). Runtime candidate contracts: `tools/candidates/hydro.json`; ladder membership: `data/catalog/ladders.json`.

Constructed water transport uses pipes only. No canals, channels or open headraces. Natural river water still redirects over terrain when a weir/dam blocks it. Direct spill over a dam is not an artificial transport channel. Both the displayed surface and power calculation must use conserved simulated water, never decorative elevated water attached to an asset.

| Ladder | G1 | G2 | G3 |
|---|---|---|---|
| Hydro machinery | Approved undershot water wheel | Reaction turbine; pipe-feed revision still needed | New pipe-fed Kaplan |
| Modular river dam | Wood, TL2 | Brick and metal, TL2 | Concrete and metal, TL3+ |
| Mountain Dam | Draft arch dam + former Pelton machinery, up to 80 m in future | — | — |

River dam crest heights above the local bed: **G1 1–2 m, G2 1–5 m, G3 1–10 m**, selectable in 1 m steps. A grade upgrade keeps the selected height and water levels; raising the crest is a separate construction action. Reserve the final-grade structural envelope when placing a dam to keep same-height upgrades compatible. Horizontal modules: 1 m and 2 m widths; pillars on the same spacing, shared at joins. The existing game grid is 2 m, so barrier placement must support a separate 1 m snap/edge representation. Width, chosen height and material grade are separate parameters; grade sets the allowed height range. Provide solid, gated spill and pipe-intake variants; hydraulic collision must match openings. Wall batter, crib width, buttresses and foundations must scale appropriately with retained height. Do not stretch a thin panel vertically.

Western river proposal: at least 10 m wet width, a 3° sloping reach (about 5.24 m fall per 100 m), faster visible water, rocky banks/cliffs 2–5.5 m above the local bed. Flow speed is calculated, not selected from slope alone. Provide several potential cross-river dam sites. A low bank lets water escape before a taller dam fills; the best 5 m site needs continuous high banks and freeboard. Do not flatten the banks to satisfy the old shoreline rule. Preserve existing saves; first implement a test/new-map reach.

Kaplan is a machine beside/below a dam, connected by pressure pipe and return pipe; it is not the whole river barrier. Actual power uses transferred flow and net head. The former Hydro G3 Pelton and arch variants are preserved as Mountain Dam drafts, with stable IDs and artifact hashes. They no longer define Hydro G3. The old 4x2 dam is not an 80 m model.

G2's existing review is historical: its open forebay/off-site-weir assumption is incompatible with the new transport direction. Keep the candidate until its separate pipe-feed revision; do not promote it as hydraulically complete.

## Upgrade compatibility

G1/G2/G3 retain the same 3x3 (6x6m) envelope, west wet strip and east mechanical port at (3,1.05,0). G3’s initial 4x3 review was rejected for breaking this contract. The pipe-fed G2 revision must match G3’s west intake (-3,1.05,0) and south discharge (0,1.05,3). G1 to pipe-fed G2 adds prerequisites; it is not automatically ready because a wheel was running. Validate both pipe routes, head/flow and shaft neighbours before replacing the asset or consuming upgrade goods. Missing connections return a specific placement error and leave the working building intact. No extra ground tiles or neighbouring shaft moves may be required. River simulation/upgrade implementation remains next phase.

G2→G3 hydraulic height contract: [shared scoped JSON](g2-g3-hydraulics.json), authoritative in the candidate family’s `hydraulic_contracts`. Keep the same foundation datum, -0.99 m wet-bed limit, 1.05 m pipe axes, 1.24 m bores and 4.5 m reserved overhead envelope. The existing reference site is +1.40 m upstream / -0.12 m downstream: 1.52 m gross head, minus network losses. This is a reference, not a universal minimum head. G3 must operate at every valid revised pipe-fed G2 hydraulic state, retaining delivered power without raising the dam, lowering the tailwater, resizing pipes or changing priming requirements. Extra capacity may use optional site improvements. The former G3-only 3 m example is withdrawn. Simulation must verify this for working G2 sites at every selectable dam height before promotion.

G3’s normal model intentionally exposes the front of its rotor, with rear casing and pipes retained. Future hydraulic boundaries must model the sealed pressure envelope independently of this visual cutaway.

Ordinary river depth is capped at 10 m; Mountain Dam/reservoir sites are separate. The proposed 2–5.5 m cliffs do not contain a 10 m reservoir: higher retention needs a suitable high-bank site and freeboard. Preserve side bypass rather than adding invisible banks.

## Adjustable inlet and outlet elevations

[Interactive height editor](http://127.0.0.1:8732/height-editor/) · [authoritative editing contract](adjustable-heights.json). Both values use one shared dam-local bed datum and the grade range (G1 1–2m, G2 1–5m, G3 1–10m), in 0.5m steps. The owner’s final save rule is strict: **outlet < inlet**, so equality is not saveable. Both controls remain freely editable through their supported range; validation happens before saving the pair atomically. Cancel restores the saved pair. Grade upgrades retain the heights and unlock higher values.

Move each opening, gate and collar with the preview; rebuild continuous supported risers and bends to the fixed turbine connection. The dam crest, foundation, rotor and shaft stay fixed. Saved geometry, hydraulic endpoints, collision and mating heights must agree when game integration is implemented. A changed connection height never teleports river levels or guarantees head/power. External adjustable pipe assemblies avoid leaving openings behind in a solid wall. The review is schematic: actual port clearance, submerged intakes and pipe routing still require site validation and a 3D asset pass. Mountain Dam uses a separate future range contract.

Scope confirmed: interactive review editor and contracts now; game integration with simulation. Browser Save affects the preview only.

## Runtime data and component assembly

The editable-height authority now lives in `data/catalog/hydro_connections.json`, shared by draft dam G1–G3 and turbine G2–G3 profiles. Building instances persist validated heights and a revision. Local endpoint transforms and the procedural pipe assembler consume the same data. [Actual component comparison](http://127.0.0.1:8732/components/) shows 0.5 m extension using shared tubes, mouths and bends, with the unchanged Kaplan body. These adapters reserve 4.5 m external pipe corridors; the foundation and shaft remain fixed. The passive wheel is unchanged. Site approval, in-game controls, G2 pipe-body conversion and water simulation remain pending.
