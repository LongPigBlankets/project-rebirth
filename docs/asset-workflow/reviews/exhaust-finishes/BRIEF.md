# Exhaust G1–G2 material refresh

- Purpose: passive outlets for the existing Ventilation exhaust, not scrubbers or filters. Preserve existing capacity and gameplay.
- Source contracts: docs/metal-grades-and-exhaust.md, docs/exhaust-chimneys.md and the current catalog; preserve the existing editable Blender geometry and runtime hierarchy.
- G1: exhaust_tower / Rudimentary Exhaust, visual TL2. Shared dark ForgedIron replaces brown/rusty metal, WorkingSteel on operated/contact hardware, FineConcrete on foundation and coping only. Preserve the established brick maps, brick UVs and gauge faces. Three capped stacks and solid brick base remain.
- G2: exhaust_chimneys / Exhaust Chimneys, visual TL3. SatinSteel shells, seams and hatches with a reflective PolishedMetal intake header, DarkAlloy ladder and structural anchor fittings, FineConcrete pads. Preserve the existing localized soot distribution and its UVs on the open mouths; rebase its clean metal colour/roughness onto SatinSteel. These are material-era assumptions for review; no research unlock or gameplay grade change.
- 6×6 m footprint, ground Y=0, southwest isometric camera. Height limits remain G1 8 m, G2 11.3 m. G2 stack mouths 9.4, 10.3, 11.2 m.
- Exactly one south inlet at (0, 3.2, 3), no side ports. Preserve all outlet/stack markers and verify connection with the approved ventilation outlet in four rotations.
- Preserve access ladders, cleanout doors and reachable controls. No active mechanics, new lights or particles.
- Source geometry and unchanged-surface UV/weathering guards must pass; no blanket smoothing or new brick textures. Smooth existing round geometry is retained.
- Triangle ceilings retain existing 16k/8k/4k; actual triangles must match each baseline. Explicit material refresh surface ceilings: G1 6, G2 7, allowing physically distinct finishes. Measure all three LODs and texture references. Counts are not an FPS benchmark.
- Review as one common-scale row plus before/after, reverse/top/LOD captures in ordinary Godot lighting and background Blender.
- Appearance candidates only, kept separate from installed files. No new concept-image request for this bounded material revision. Owner approval pending; review by the author, not independent.

Author review correction: full mirror-polish on the tall shells reflects the dark lower sky and reads almost black in the existing Godot environment. Use the shared satin finish for these broad welded shells and retain brighter polish on the curved header/couplings; no global lighting change. Keep the original soot mask but match its clean base to satin so there is no pale ring at the transition.
