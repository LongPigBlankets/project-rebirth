# Gas Turbine G2 v9 — approved and installed

Built from the approved modernised concept. TL5 is unchanged. The 8 × 6 m module has a 12 m stack, clean grey casings, silver structure and drum, restrained power-red cold-side panels, a complete heat-recovery steam circuit and staggered usable service ladders. A separate Steam Turbine completes combined cycle.

The owner requested stronger walkway contrast after v7. V8 uses charcoal decks and door bridges, yellow top handrails, gate top rails and toeplates, with silver posts and midrails. Exact mesh, hierarchy and transform comparison confirms geometry is unchanged from v7 at all three LODs.

V9 follows the owner’s next request: all four ladders, including cages, handholds and supports, are charcoal black. Geometry is exactly unchanged from v8, and all strict checks pass.

G2 v9 was approved and installed on 13 November 2026. The earlier staged review below is retained as evidence. G1 v7 was approved and installed on 13 November; its installation record is in `../../installations/gas-turbine-g1-2026-11-13/installed.json`.

## Validation

- 4,212 saved-source geometry checks pass across near, medium and far, including body/feet clearance, side exits, reachable controls, physical connections, bores and supports.
- Fresh Blender reopen passes with all editable LODs, eight articulated assemblies and 33 packed image references.
- LOD triangles: 64,658 / 40,250 / 25,748. All have 24 surfaces, within unchanged budgets.
- Strict paint coverage: 8.58%; accents: 6.69%.
- Full G1–G2 Godot preview: contract 36, candidate 571, legibility 13 and ladder 18 checks; zero failures.
- Terrain luminance gap: approximately 0.10, passing the 0.10 minimum. Adjacent silhouettes differ by 44%; hero dimension grows from 3.20 to 6.52 m.
- Measured visible draw-call increase: 120, below the predeclared 160 budget.
- The shared power palette produces a non-blocking mean-colour difference warning; the required silhouette and industry-identity checks pass.

This is an articulated rest-pose art asset. It adds no power simulation, recipes, operating-state animation or commercial performance claims. No paid image requests were made during this build. Agent token usage is unavailable; build and preview tool events are retained without estimating it.

Exact sources, render hashes, independent review and preview evidence are recorded in [the review manifest](g2-review-manifest.json).
