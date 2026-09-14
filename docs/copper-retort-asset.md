# Copper retort — first visual pass

Large rounded copper vessel for the game's pyrolysis / coal-gasification visual family. Available in **Build → Production → Retort (Copper)** after Basic Furnace research. It costs **10 Copper Plates** and uses the normal 48-hour, two-builder construction system. Existing saves can place it without starting a new game. Its gas outlet now mates with the Condenser; see `docs/condenser-coolant-modules.md`.

This is a placeable prototype, not an engineering design or a new simulated process. Processing recipes, resource conversions and the steel variant are still pending. The inspector explicitly says “Processing not configured”; it does not consume fuel, generate gas or require operators. Construction workers are released normally when construction finishes. The gas connector is registered for placement/rotation/selection, but no gas-processing chain is invented in this pass.

- 8×6m model envelope; height below 5m.
- Hammered copper colour, roughness/metallic and normal maps at 512px; mipmaps retained.
- Reference-shaped pear body and top-emerging neck formed as a single continuous loft. No separate side pipe, upper nozzle or top lid.
- Reinforced belly seam, copper rivets, sealed front charging/service hatch, handwheel and temperature gauge.
- Soot-darkened lower shell sits on a brick firing cradle with a recessed grille.
- Broad curved crown flows into a long tapered, downward-sloping beak. A short terminal transition meets the low horizontal connector on a single support.
- One open bolted connector: `Port_gas_out`, east boundary `(4, 0.45, 0)` in Godot metres. Ground clearance below the connector is approximately 2cm; pipe centreline is 45cm high.
- Near / medium / far meshes: 9,910 / 4,698 / 1,794 triangles; 8 opaque material surfaces. LOD ranges 0–40m, 40–100m and 100m+.

Editable source: `art_source/retort/copper_retort.blend`. Runtime asset: `assets/buildings/retort/copper_retort.glb`. Reproducible builder: `tools/blender/retort_builder.py`. Both preview and in-game placement use `scripts/retort_factory.gd` through the industrial view.

`tests/retort_asset_test.gd` checks LOD budgets, bounds, material maps/mipmaps and the single low connector. `tests/retort_render_test.gd` renders front, outlet and rear views in Godot to `/private/tmp/rebirth-retort/` without loading or altering a player save.
