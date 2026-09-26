# Machine Tool material diagnosis

The reference reads as machined/brushed metal and clean enamel. The current asset combines visibly mottled old paint with an almost featureless silver material. The major silver mismatch is reflection contrast and missing finish detail, not a lack of brightness.

[Controlled comparison](http://127.0.0.1:8730/review/material-study/) — unchanged geometry, camera, sun, exposure and view transform. Four renders isolate material changes from environment changes. These are diagnostic Blender renders, not revised GLB assets or proof of equivalent game performance. The generated reference does not supply a BRDF or known lighting setup, so its exact roughness/reflectance cannot be recovered from the image.

## Evidence from the source and GLB

- `Shared_BlueShell` uses the same 1024px weathered colour map, 512px normal map and 256px roughness map across TL2–TL5. There is no technology-level finish selection. Machine Tool G2 is TL3, G3 is TL4 and G4 is TL5.
- Saved paint: metallic 0.30, normal strength 0.18. The roughness socket's nominal 0.78 is linked to a texture: changing that number alone does not replace the texture. The GLB's actual green roughness channel averages 0.735, with its central 90% between 0.690 and 0.776. No roughness factor is written, so the glTF default multiplier is 1. The visible mottling is primarily colour-map variation, not a need for extra geometry.
- Saved/exported stainless: linear RGB (0.72, 0.73, 0.74), metallic 0.90, roughness 0.22, and no colour, normal, roughness-variation or occlusion texture. It is already bright and glossy. Cabinets, ducting, shafts and fixtures all share this finish.
- The gallery uses one sun, a spatially uniform world colour (0.36, 0.40, 0.39), world strength 0.9, Eevee and Standard colour management. That environment returns almost the same reflection colour across a curved metal surface, apart from the narrow sun highlight.
- The game uses a procedural sky for reflections. No ReflectionProbe appears in the searched game scripts/scenes. It has more directional variation than the gallery, but lacks nearby machinery/ground detail in reflections. Its lighting controller requests ACES/AgX and SSAO; the actual renderer is Compatibility, so feature support must be checked rather than assuming every requested setting is active.
- The reference also contains panel joins, duct rings, fasteners, bevel catches and stronger local contact shade. Material maps can supply small finish detail, but cannot fully substitute for those structural cues.

## Controlled result

The lighting-only render produces obvious metal bands on the existing ducts and tanks, without changing their material at all. The alternative world has the same solid-angle mean RGB and strength as the flat baseline; its brightness is distributed into broad directional bands. The darker roof alongside brighter rounded highlights demonstrates why higher average brightness is not the main fix.

The materials-only render cleans up the orange but leaves metal flat under the uniform environment. The combined render supplies clean paint, subtle directional metal variation and shaped reflections. Its intentionally visible brushing is a diagnostic starting point; grain scale/orientation and highlight strength need tuning in the game before acceptance.

The paint trial keeps 10% of the old colour-map variation around neutral linear 0.5, uses roughness 0.40, normal strength 0.035 and metallic 0. Painted enamel should respond as a coating, not as partially exposed metal everywhere. The metal trial uses linear RGB (0.56, 0.58, 0.60), metallic 1, roughness 0.24–0.36 and a very fine directional bump. These are trial values, not measured reference properties. The procedural metal nodes must be baked into portable maps before GLB export.

## Finish direction

1. Keep the early finish available for TL2. Add a shared finish profile for TL3 and above: far less broad colour mottling, modest wear concentrated at edges/joints, and fine surface/roughness detail. G2 onward should read maintained rather than uniformly corroded. The G4 trial demonstrates a 90% reduction in broad mottling; TL3 can retain more wear than TL5.
2. Split exposed metals by use: brushed/satin sheet for cabinets and ducting, polished steel for rollers, shafts and machined fixtures. Chrome-like highlights should be selective. G4 currently uses 22 surfaces against 24, so any extra material assignments need a draw/surface check across moving assemblies.
3. Bake consistent neutral albedo, roughness and normal maps with physical grain scale and per-part orientation. Resolve finish selection from technology level in the Blender builder and runtime material handling. Preserve industry tint, exact ports, geometry budgets and old approved artifacts.
4. Improve the review reflection environment and test a bounded, update-once local reflection probe in the game. Do not solve the entire scene by increasing exposure or globally polishing every metal; the current `polish_metal` helper already clamps known metals to roughness <=0.32.
5. Validate under ordinary game lighting and strategy zoom. Check reflection shimmer, normal-map mipmaps, hue/coverage, luminance contrast and actual runtime cost. The material study itself does not change the measured 110 draws of the original candidate.

Godot documents sky reflection as the fallback and probes as a source of local reflected/ambient light. Update-once probes are cheaper than continuously updated ones; Compatibility supports at most two probes per mesh. [Godot 4.6 reflection probes](https://docs.godotengine.org/en/4.6/tutorials/3d/global_illumination/reflection_probes.html). Screen-space reflection and ambient-occlusion support is renderer-dependent. [Godot 4.6 environment and post-processing](https://docs.godotengine.org/en/4.6/tutorials/3d/environment_and_post_processing.html).

Source locations: `data/catalog/style_tokens.json`, `tools/blender/candidate_kit.py`, `scripts/building_finish.gd`, `scripts/workshop_factory.gd`, `scripts/lighting_controller.gd`, and the local gallery's `review/render_tinted.py`. Exact material values and map statistics are in `source-materials.json` and `exported-materials.json`.

No source model, GLB, shared token, approved earlier grade or game lighting was modified by this study.
