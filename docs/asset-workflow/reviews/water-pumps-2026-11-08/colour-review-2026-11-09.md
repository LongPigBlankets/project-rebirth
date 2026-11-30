# Water Pumps — colour review, 2026-11-09

Owner-requested palette revision; no installation or gameplay changes.

- G1 pipe surfaces reuse the pipeworks ClayBrown and ClothWater maps, brown `#644931` and water-blue `#58B9DC`. The pressure riser, gravity downcomer and overflow carry blue markings; the tower and header remain timber.
- G2 retains the shared ForgedIron finish. Its pressure riser now has 0.27 m water-blue rings at each metre from 2 through 9 m. Bands occupy actual split pipe faces, without overlay geometry.
- G3 landing guardrails, posts, toe boards and service gates use the shared safety-yellow token. Ladder flights and structural framing remain metal.

Self-review: front and reverse Blender renders inspected. No new routing, silhouette or access defects observed. The existing independent access-audit script was rerun on each exact revised saved source: G1 559, G2 604, G3 647 checks passed (1,810 total). Strict material/coverage, footprint/height, all three LOD budgets, source reopen and current provenance pass. No acceptance thresholds changed. Fresh family-local tokens register the existing pipeworks palette; identification colour is separate from industry paint.

The prior independent geometry review applies to the earlier sources and remains preserved. This revision is self-reviewed. Godot preview, runtime acceptance, animation and installation remain pending.

Exact stages: `pump-v7`, `pump_g2-v5`, `pump_g3-v5` under `.asset-image/water-pumps-2026-11-08/builds/`. See [manifest](build-manifest.json) and [previous review](blender-review-before-colours.md).
