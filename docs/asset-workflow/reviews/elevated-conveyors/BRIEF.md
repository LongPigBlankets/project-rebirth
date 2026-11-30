# Elevated flat and trough conveyors

Owner request: raised flat and trough conveyor versions at 2m, 4m and 6m. Interpret these as absolute carrying-surface heights above ground, not additional lift above the 0.8m ground kit or clear height for vehicles. Include all four approved grades (TL2–TL5), single/paired flat and single trough: 36 variants. No double trough.

Reuse the approved flat deck and approved build-v5 trough deck, including the level moving belt, fixed-height U-shaped sidewalls, and G3/G4 covers pointing along +Z. Translate deck geometry rigidly by height minus 0.8m. Replace the original low legs and shoes with grounded support structures. Keep input/output at (0,height,-2)/(0,height,2), 4m module length and existing horizontal footprint reservations: 2×4m single, 4×4m paired flat.

Use the shared conveyor_supports helper. Four anchored posts carry longitudinal girders and transverse heads. G1 timber posts use iron collars/straps; G2 uses steel I-section posts; G3 uses alloy box posts with knee braces; G4 uses thicker box posts, satin face plates and stronger upper knees. Brace both axes in bays no taller than 2m. Offset crossing braces into separate planes and join them with spacers. Supports must clear the moving return, contain no floating feet, and reach the ground without scaling the belt or motor geometry.

These are braced trestles: the space beneath is occupied by supports and is not a clear-span road or railway crossing. Ramps, elevators, height-changing connections and transport simulation are separate follow-up work. Size and throughput rules remain those of the base conveyor family.

Generate scoped editable Blender files, three-LOD GLBs, isometric review rows and height comparisons. Check every family/grade/height/LOD for ground contact, envelopes, belt intersections, correct carrying and return heights, unchanged trough side height, named port positions in four rotations, UV/weathering, runtime cost and paired phase synchronization. Inspect actual Godot renders, including the 6m G1/G4 supports. Record source, shared material, texture, tool and artifact provenance. No paid image generation or child agents.
