# Furnace G3 — twin electric arc furnace

Appearance approved by owner on 2026-10-14; not installed. Revision 6 repairs pipe/channel joins and collisions. [Review gallery](http://127.0.0.1:8734/furnace-g3/).

The revised ladder is G1 blast furnace at TL2, 10×10 m; G2 hot-blast furnace at TL3, 10×10 m (planned, not built in this pass); G3 twin EAF at TL4, 12×10 m. The previous single-vessel EAF is preserved as historical source. It no longer represents current G2.

G3 has two 3.036 m shell diameters, spaced 4.8 m centre to centre. Each has three electrodes, a regulating mast, a cooled lid, its own rocker cradle, charge skip and tapping spout. Transformer enclosure, exhaust header, cooling connections, flux elevator and external ports are shared. Access decks remain 1.15 m wide with full-scale steps, guardrails and controls; the whole module is not a scaled duplicate.

Twin-shell EAFs are a real industrial arrangement ([Primetals](https://www.primetals.com/en/portfolio/solutions/steelmaking/electric-steelmaking/)). They do not imply a universal 2:1 size advantage: furnace capacity and the surrounding meltshop matter. This compact game representation is not an industrial plant layout. No production-rate or power multiplier was introduced.

All nine external port anchors exactly match the previous 12×10 EAF candidate. G1→G2 preserves 10×10 m occupancy; G2→G3 needs a 2 m strip westward and a 1 m westward centre shift to hold the east ventilation dock fixed. Other G1/G2 recipe/port details will be resolved during the hot-blast build. CONTRACT.json is the authoritative scoped geometry; the old batch EAF draft is superseded, not a worker brief for current G2.

Validation: 701 Godot checks passed across G1 and G3, covering import, all markers under four rotations, actual geometry bounds, shared finish maps, opacity, LOD counts, surface budgets and ventilation docking. G3 targeted rest-pose triangle-pair checks: 961 near, 857 medium, 857 far. These cover service runs against masts, decks, charging gear, foundations and transformer enclosure, plus electrode clearance; separate coolant/injection circuits, pipes against channels, and coolant rings/hoses against both tapping spouts. They are not exhaustive swept-motion validation. Seven style-token tests passed.

The molten and slag networks now use continuous floors and inset corner walls, including their branches. Exhaust and flux ducts have unioned branch shells and continuous bores. Coolant supply/return cross at different heights; air and carbon injection follow separate lanes above the slag mouths. The carbon hopper now sits clear of the scrap channel. Front cooling hoses flank the tapping spouts and the two welded cooling rings sit below them. Original external anchors and 12×10 m footprint are preserved.

Saved-source inspection checks 14 repaired near-LOD meshes: every mesh is manifold with zero nonadjacent triangle intersections. Connectivity and closed-volume checks also run during all three LOD builds. Inspection renders isolate channel undersides and exhaust junctions; these are diagnostic views, not alternate assets.

| LOD | Triangles | Material surfaces |
|---|---:|---:|
| near | 75,986 | 58 |
| medium | 35,142 | 57 |
| far | 19,044 | 57 |

These are measured geometry costs, not FPS/GPU timings. Near geometry fits the predeclared 100k triangle / 60 surface authoring limits. Sources, kit, brief, contract, packed textures, Blender/Godot versions, artifact hashes and capture hashes are saved in manifest.json. Editable source and runtime GLB are linked in the gallery. Author reviewed Blender and Godot isometric/reverse/top and the connected assembly.

Two independent sets of articulated groups are present. Animation, flexible-service motion, charging/lid sequencing, placement/save migration and runtime installation remain pending. A named group is not evidence of working motion.

Rebuild using tools/blender/furnace_twin_g3.py in background Blender, --kind furnace_g3 --output NEW_DIR --project REPO. The builder reuses the earlier vessel geometry and the shared finish/curve helpers; furnace_twin_export.py assembles world-space meshes explicitly, retaining materials, UVs, weathering and sharp edges. Update selection.json, run tests/furnace_finishes_review.gd through the render shim, then tools/blender/review_render.py in background Blender and this packager.
