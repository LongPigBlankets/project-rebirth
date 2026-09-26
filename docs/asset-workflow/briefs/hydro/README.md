# Rivers, dams and pipe-fed hydro

Owner direction, 2026-09-26. This pass changes briefs and builds Kaplan G3 for review. River simulation, terrain generation, dam placement and hydraulic gameplay are the next pass.

Authoritative scoped packets: [water-system.json](water-system.json), [kaplan-g3.json](kaplan-g3.json). Runtime candidate contracts: `tools/candidates/hydro.json`; ladder membership: `data/catalog/ladders.json`.

Constructed water transport uses pipes only. No canals, channels or open headraces. Natural river water still redirects over terrain when a weir/dam blocks it. Direct spill over a dam is not an artificial transport channel. Both the displayed surface and power calculation must use conserved simulated water, never decorative elevated water attached to an asset.

| Ladder | G1 | G2 | G3 |
|---|---|---|---|
| Hydro machinery | Approved undershot water wheel | Reaction turbine; pipe-feed revision still needed | New pipe-fed Kaplan |
| Modular river dam | Wood, TL2 | Brick and metal, TL2 | Concrete and metal, TL3+ |
| Mountain Dam | Draft arch dam + former Pelton machinery, up to 80 m in future | — | — |

River dam heights: 1, 2, 3, 4 or 5 m above the local bed. Horizontal modules: 1 m and 2 m widths; pillars on the same spacing, shared at joins. The existing game grid is 2 m, so barrier placement must support a separate 1 m snap/edge representation. Width, retained height and material grade are separate parameters. Provide solid, gated spill and pipe-intake variants; hydraulic collision must match openings. Wall batter, crib width, buttresses and foundations must scale appropriately with retained height. Do not stretch a thin panel vertically.

Western river proposal: at least 10 m wet width, a 3° sloping reach (about 5.24 m fall per 100 m), faster visible water, rocky banks/cliffs 2–5.5 m above the local bed. Flow speed is calculated, not selected from slope alone. Provide several potential cross-river dam sites. A low bank lets water escape before a taller dam fills; the best 5 m site needs continuous high banks and freeboard. Do not flatten the banks to satisfy the old shoreline rule. Preserve existing saves; first implement a test/new-map reach.

Kaplan is a machine beside/below a dam, connected by pressure pipe and return pipe; it is not the whole river barrier. Actual power uses transferred flow and net head. The former Hydro G3 Pelton and arch variants are preserved as Mountain Dam drafts, with stable IDs and artifact hashes. They no longer define Hydro G3. The old 4x2 dam is not an 80 m model.

G2's existing review is historical: its open forebay/off-site-weir assumption is incompatible with the new transport direction. Keep the candidate until its separate pipe-feed revision; do not promote it as hydraulically complete.

## Upgrade compatibility

G1/G2/G3 retain the same 3x3 (6x6m) envelope, west wet strip and east mechanical port at (3,1.05,0). G3’s initial 4x3 review was rejected for breaking this contract. The pipe-fed G2 revision must match G3’s west intake (-3,1.05,0) and south discharge (0,1.05,3). G1 to pipe-fed G2 adds prerequisites; it is not automatically ready because a wheel was running. Validate both pipe routes, head/flow and shaft neighbours before replacing the asset or consuming upgrade goods. Missing connections return a specific placement error and leave the working building intact. No extra ground tiles or neighbouring shaft moves may be required. River simulation/upgrade implementation remains next phase.
