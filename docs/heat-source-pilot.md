# Heat Source: reversible target-led material pilot

This is an experimental **actual Blender/GLB asset**, not an image replacement.
The approved default Heat Source and all game rules remain unchanged.
The target image is a concept generated with the built-in image-generation tool;
it is not the implemented result.

## Five-step pilot
1. Generated a target from the existing in-game Heat Source screenshot, constraining camera, footprint, scale, firing mouth and the three heat connectors.
2. Reused the approved procedural Blender dimensions and authored improved front masonry, door hinges/fasteners/latch, worn iron, crown edges, localized soot and clustered ash.
3. Baked tileable procedural colour, roughness and tangent normal maps with Blender Cycles. No illumination baked into colour, no runtime noise shader and no added dynamic lights.
4. Compared A and B in the same paused Godot game scene: same camera, lighting look, time, grass, settler and viewport. Front, back, forced-medium close view, real medium/far and night comparisons. ABBA uncapped frame-time benchmark.
5. Kept the material recipe reusable, but **did not propagate it to the other steel modules**. Broader adoption remains gated on visual approval; this pilot does not fully match the target's localized wear.

## Try or revert
Normal launches use A. To opt into B for one session:

```sh
"/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot" --path "/Users/crisu/Project Rebirth" -- --heat-source-pilot
```

Restart without the argument to return to A. No settings or save migration.
The switch affects only Heat Source; construction scaffolds, rotations, recipes and port matching are unchanged.

## Assets and reproduction
- Default: `assets/buildings/steelworks/heat_source.glb` (untouched).
- Pilot: `assets/buildings/steelworks/pilot/heat_source_pilot.glb`.
- Editable source: `art_source/steelworks/pilot/heat_source_pilot.blend`.
- Builder: `tools/blender/heat_pilot_builder.py`; reuses shared `steel_builder.py` shape helpers and the established sprite kit.
- Opt-in material/LOD setup: `scripts/heat_pilot_factory.gd`.
- Comparison and benchmark: `tests/heat_pilot_compare.gd`; output in `/private/tmp/rebirth-heat-pilot`.
- Persistent review copies: `/Users/crisu/Documents/ChatGPT/Project Rebirth/heat-source-dream-pilot/previews`.
- Texture maps are embedded in GLB and packed in Blender source. Godot extracts/imports them with mipmaps. Colour 1024², normals 512², roughness 256².
- Four baked material families, six opaque material surfaces total. Shared between instances. Measured unique imported map data including mipmaps: 22,020,084 bytes (~21 MiB). This is texture data size, not a whole-game VRAM measurement.
- Pilot GLB about 8.1 MiB versus original about 1.6 MiB; the baseline also uses external shared masonry maps.

```sh
"/Applications/Blender.app/Contents/MacOS/Blender" --background --python tools/blender/heat_pilot_builder.py -- --kind heat_source --output /private/tmp/rebirth-heat-pilot --project "/Users/crisu/Project Rebirth"
"/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot" --path "/Users/crisu/Project Rebirth" --script res://tests/heat_pilot_compare.gd
```

## Geometry
| LOD | A triangles | B triangles | Surfaces A/B |
|---|---:|---:|---:|
| Near | 14,644 | 8,268 | 6 / 6 |
| Medium | 2,456 | 3,088 | 6 / 6 |
| Far | 868 | 868 | 6 / 6 |

Near reduction 43.5%; medium increases 25.7% to retain the front masonry/hardware.
Exact 40 m and 100 m renderer-managed LOD boundaries retained, without fade or hysteresis gaps.
Four connector positions, all footprint bounds and max height remain within baseline constraints.
Bevelled per-brick faces were removed; fine surface relief is baked instead.

## Review history
- First actual pilot: reviewer 7.5/10. Harsh normal-map stippling, cloudy concrete, uniform dirt.
- Second: 7.9/10. Stippling substantially reduced; calmer concrete, staggered front masonry. Useful as selectable pilot, but not target-matched realism.
- Final refinement localizes soot around the door and clusters the ash against the firebox. See final review/benchmark below.
- Remaining artistic gap: irregular chipped slabs, gray recessed mortar, and physically localized edge wear still less convincing than the generated concept.
- Target framing/render is **not** used as the B comparison. Side-by-sides are direct copies of actual A/B viewport images with labels, no retouching.

## Target generation record
Mode: built-in image generation; one baseline-referenced edit. No Dream Loop installation, external image-to-3D service or CLI image API.
Reference: `steel-art-pass/previews/heat_source-front.png`.
Generated source: `/Users/crisu/.codex/generated_images/01a08550-629d-7c12-9cda-777aaaa38f26/exec-8aecf429-0c5e-49b7-847d-7322ffb6f2c1.png`.
Project-bound copy: `heat-source-dream-pilot/previews/target-concept.png`.

Final target prompt:
> Edit Image 1 as a visual target for a game-ready realistic heat-source furnace asset. Change ONLY the furnace material quality and small construction details: weathered dark cast iron with subtle oxidation, rough mottled fired brick, visible fine mortar and brick face wear, dirty refractory concrete crown slabs with small chips, restrained soot around the firing door, rivets and functional hinges on the door, ash in the existing loading apron. Photorealistic surface craftsmanship but readable in a strategy game. Preserve EXACT camera, scene lighting and shadows, grass, cuboid person, overall rectangular silhouette, 6m square foundation footprint, overall height, top lid, firing aperture and all existing connector duct positions, heights, hollow openings and dimensions. No chimney, new pipes, extra buildings, signage, text, bloom, cinematic relighting or vegetation changes. Preserve all functional geometry. Materials should be medium-dark, textured and tactile, not uniformly rusty or noisy. This is a target concept, not a claim of an implemented render.

## Measurement limits
The benchmark measures wall-clock frame intervals, **not isolated GPU timestamps** or temperature.
Godot 4.6.2 Compatibility on Apple M5 Pro, 1920×1080 internal render resolution, VSync disabled only in the test, paused simulation, 100 warm-up + 240 sampled frames per pass, A-B-B-A order.
Both variants are resident; memory comparison is not obtained by subtracting total renderer VRAM.
One building in a grass-heavy game view is not a large industrial settlement stress test. Small timing differences should not be over-interpreted.

## Final results
- Independent visual review: **7.9/10**. Suitable for experimental opt-in, not a passed target-fidelity result. Do not propagate automatically.
- Final 98 render/asset/mipmap/LOD/benchmark checks passed. Baseline steel asset checks 417/417; pilot opt-in asset checks 411/411; opt-in gameplay integration 30/30.
- Explicitly scheduled render-loop ABBA means: A **6.94 ms**, B **6.90 ms** (480 measured frames each). Effectively equal in this fixture, not evidence of a meaningful GPU speedup.
- Full-scene draw calls **810 for both**. Primitives A **1,106,710**, B **1,100,334**; the difference equals the near asset triangle reduction.
- The benchmark disables automatic drawing and explicitly draws each sample. This avoids macOS occlusion skipping frames; a primitive-count guard rejects stale variant statistics. Earlier obscured-window samples were discarded.
- Full-resolution comparisons and unchanged raw renders are preserved beside the target. Detail comparisons are pixel-for-pixel crops at rectangle (460,150,1020,760), concatenated A-left/B-right; no material, colour or lighting retouching.
