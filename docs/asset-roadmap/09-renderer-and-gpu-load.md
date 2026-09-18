# 9. Renderer alternatives, cinematic effects and GPU load with 20+ modules

**Verdict.** The Compatibility renderer was chosen at project start (`6fcc601`) and never revisited; the project's own measurements sit at 6–16 ms per frame on an M5 Pro at native retina resolution, so it is not a performance choice under pressure. It is a look ceiling: no HDR framebuffer (emissives clip at 1.0 before glow), no volumetric fog (no lit steam), no screen-space reflections, no soft shadows, no depth of field, no indirect light. Forward+ on Apple's Metal driver is the only route to the cinematic set, and on the 4.6 engine it runs natively on Apple Silicon. The load question is separate from the renderer question: with 24 modules in view the module geometry is a minority of the frame; shadow cascades, grass and draw calls dominate, so "baked textures to reduce primitives" helps most where it merges surfaces, not where it removes triangles. Of the four proposals in the follow-up: SDFGI and lightmaps are not a fit for a game that places buildings at runtime under a moving sun; a stronger SSAO is worth a bounded trial; a midtone-desaturating LUT is cheap on both renderers and should be gated by the legibility test; a strict material library is exactly the token library already proposed, and eight is one or two too few.

## 9.1 What the renderer choice changes

Godot 4.6.2 on this machine reports the drivers as `OpenGL API 4.1 Metal` for Compatibility (Apple's GL-over-Metal layer, capped at GL 4.1), `Metal 4.0` for Forward+ and `Metal 4.0 - Forward Mobile` for Mobile. From the 4.7 renderer comparison and class references:

| Capability | Compatibility (current) | Mobile | Forward+ | Matters for |
| --- | --- | --- | --- | --- |
| Framebuffer | RGBA8, low dynamic range | RGB10A2 (RGBA16F with HDR 2D) | RGBA16F HDR, reverse-Z depth | glows: emissives above 1.0 clip before glow in LDR; in HDR they bloom and roll off in the tonemapper |
| Glow | yes (since 4.3) | yes | yes | ember, LED, molten steel, lamps |
| Volumetric fog and `FogVolume` | no | no | yes | lit steam plumes, haze under roofs, light shafts |
| Screen-space reflections | no | no | yes | wet ground, river, stainless |
| Decals, light projectors | no | yes (8 per mesh) | yes | puddles, soot stains, cloud shadows on the sun |
| Lights per mesh | 8 omni + 8 spot (raisable) | 8 + 8, 256 per view | 512 clustered per view | hearths, lamps, arcs inside enclosures |
| Soft shadows (PCSS, `light_size`) | no | omni and spot only | all lights | contact-soft building shadows |
| SSAO / SSIL | SSAO only | neither | both | contact shade; SSIL adds screen-space bounce |
| SDFGI / VoxelGI | no | no | yes | indirect light, but see §9.5 |
| Depth of field | no | yes | yes | close-up cinematic captures |
| Anti-aliasing and upscaling | MSAA 3D, SSAA | MSAA, FXAA, SMAA, SSAA | MSAA, TAA, FSR2, FXAA, SMAA; MetalFX on Apple | grass shimmer; rendering at 0.67–0.75 scale on retina |
| Particles | GPU without trails, collision or `emit_particle()` | trails, collision | trails, collision | steam, sparks, rain, snow |
| Per-instance shader uniforms | yes on 4.4+ (used by documents 07–08) | yes | yes | per-building state |
| Multiscatter specular | no | no | yes | brighter, rounder metal highlights |
| VRAM compression quality | S3TC | BPTC/ASTC | BPTC/ASTC | normal-map fidelity if textures move to VRAM compression |
| Platforms | everything, web | Vulkan/Metal/D3D12 | Vulkan/Metal/D3D12 | no web export; Windows needs Vulkan or D3D12 |

Everything the project's shaders and factories do today is portable: `StandardMaterial3D`, the custom spatial shaders, visibility ranges, the LOD naming contract and the material rebinding are renderer-independent. What is tuned for Compatibility is the shadow setup (`shadow_reverse_cull_face`, bias 0.5–1.5, normal bias 2.0 in `scripts/lighting_controller.gd:50-53,63`), the SSAO values, the sky-driven metal polish, and the assumption in the reflectivity study that probes bleed terrain (that is a render-layer problem, not a renderer one).

## 9.2 Measured: 24 modules in view on the three renderers

Method: `module_load_bench.gd` (scratch script, pattern of `tests/heat_pilot_compare.gd`) places 24 completed modules of 24 different kinds in a 6 × 4 grid on the cleared meadow at 09:00 in the balanced look, hides the UI, and measures 240 explicitly drawn frames after 90 warm-up frames at 1920 × 1080, VSync off, for three camera distances (35 m near LOD, 90 m strategy, 180 m far) with the default shadow settings, then repeats two views with the five shadow optimisations enabled. Timings are wall-clock frame intervals, not GPU timestamps.

Measured 2026-09-18 on the Apple M5 Pro, Godot 4.6.2, 1920 × 1080. Script: `tests/module_load_bench.gd`; raw output: `docs/asset-roadmap/benchmarks/bench-<renderer>.json`.

| View (24 modules) | Visible primitives | Shadow primitives | Compatibility (GL 4.1 over Metal) | Forward+ (Metal) | Mobile (Metal) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Near, 35 m, default shadows | 1.41 M | 7.58 M | 7.24 ms | 5.24 ms | 3.72 ms |
| Strategy, 90 m, default shadows | 2.64 M | 8.26 M | 12.23 ms | 9.18 ms | 5.90 ms |
| Far, 180 m, default shadows | 6.01 M | 7.60 M | 17.44 ms | 12.42 ms | 7.86 ms |
| Strategy, 90 m, five shadow optimisations on | 2.64 M | 0.34 M | 9.08 ms | 7.61 ms | 3.58 ms |
| Near, 35 m, five shadow optimisations on | 1.41 M | 0.41 M | 4.26 ms | 6.90 ms | 1.68 ms |

Mean of 240 frames; p95 was within 0.1–0.9 ms of the mean in every pass. Draw-call counts are not comparable across renderers (GL reports one draw per object and no separate shadow pass count: 1,301 / 3,147 / 3,823 objects for the three default views; Forward+ reports 182 / 761 / 1,124 visible plus 807 / 1,720 / 1,743 shadow draws).

What the numbers say:

1. **Forward+ is faster than Compatibility on this machine, not slower**: 25–30 % lower frame time in every default view with identical geometry, because Apple's GL 4.1 layer is itself a translation to Metal while Forward+ talks to Metal directly. Mobile is roughly half of Compatibility. The assumption that the cinematic renderer costs frame time does not hold on Apple Silicon; it needs re-measuring on a Windows Vulkan or D3D12 machine before it is treated as general.
2. **Shadows are the biggest single cost.** With default settings the shadow passes submit 3× the visible primitives (7.6–8.3 M against 1.4–2.6 M). The five existing optimisations cut shadow primitives by 20× and the frame by 25–40 % on Compatibility and Mobile. They are off by default today.
3. **Modules are not the problem.** The 24 modules contribute roughly 240 k of the 1.41 M near-view primitives (17 %) and about 90 k of the 2.64 M strategy-view primitives (3 %); the far view's 6 M is meadow, trees and hills, not buildings. Reducing module triangles by half would change the strategy frame by under 2 %.
4. **Draw calls are where modules cost**: 24 modules add about 150 visible surfaces and, with four cascades, up to 600 shadow draws; surface merging (§9.4) is the module-side lever.
5. One anomaly: Forward+ near view with shadow optimisations measured slower (6.90 ms) than without (5.24 ms) although its shadow work fell 18×; it was the last pass of that run and the other two renderers show the expected drop, so treat it as thermal or ordering noise and re-run ABBA before drawing conclusions from it.

**What the screenshots say** (`benchmarks/renderer-comparison-2026-09-18.jpg`, same scene, same balanced look, 09:00): the modules themselves render almost identically, with slightly brighter polished metal under Forward+ (multiscatter specular), but the world around them does not. Under Forward+ the meadow reads grey-green, the tree foliage goes pale, sun shadows lose contrast and the whole frame sits flatter, because the sky-driven ambient term is evaluated as real sky irradiance rather than the Compatibility approximation, the AgX curve now runs on an HDR buffer, and the grass `BACKLIGHT` and vertex-coloured foliage respond to that ambient. None of this is a defect; it is the tuned look failing to transfer. A switch therefore starts with a retune of `ambient_light_sky_contribution`, ambient energy, the sky colours and the tonemap white in `scripts/lighting_controller.gd`, a check of `shaders/foliage.gdshader` and `shaders/meadow.gdshader` under the new ambient, and a fresh capture of the reference gallery before any judgement of buildings is made on the new renderer.

## 9.3 Where the GPU load actually goes with 20+ modules

- **Module triangles are a minority.** The 39 installed models total 373 k near-LOD triangles, 134 k medium, 69 k far (`art_source/**/*_metrics.json`); a 24-module view at near LOD is about 240 k triangles, at strategy distance about 90 k. The terrain grid alone is 320 k (`scripts/terrain_layer.gd:137-148`), and the meadow passes submit 4–6 M primitives (`docs/terrain-detail.md`). Importer LODs are already on (`meshes/generate_lods=true` in every `.glb.import`), so within each visibility-range mesh the engine already drops triangles by screen size.
- **Shadow cascades multiply everything.** Four splits re-render every caster up to four more times; the shadow pass primitive count in the benchmark is the number to watch. The five existing optimisations (two cascades, 2048 map, zoom-dependent range, no small casters, tree proxies) are the biggest lever and are off by default "to preserve existing visuals" (`README.md`).
- **Draw calls, not triangles.** Modules carry 3–20 surfaces each (casting 18, cooling 11, generator 11); 24 modules are roughly 150 surfaces × (1 + cascades) draw calls. This is what texture baking reduces: merging a module's surfaces into two or three (base atlas, paint mask, emissive) cuts its draw calls by 3–6×. Removing rivets saves little.
- **Overdraw and resolution.** SSAO cost 1.5 ms at 3600 × 2025 in the lighting pass; grass fills the screen. On a retina display the cheapest 30 % is rendering at 0.75 scale with FSR2 or MetalFX (Forward+) or plain bilinear (`scaling_3d`, all renderers).
- **Textures.** All 283 PNGs import lossless (`compress/mode=0`); VRAM-compressed import cuts texture memory 4–6× and bandwidth with it, with RGTC for normal maps. This is independent of the renderer and of the duplication fix in document 03.
- **Occlusion culling** is CPU-side (Embree) and works on every renderer; with `OccluderInstance3D` boxes baked per module footprint it culls modules behind hills and enclosures at low tilt, and it is the natural companion of the roofs in document 08.

Levers in order of expected payoff for a 20+ module view: shadow optimisations on by default with a "quality" toggle · surface merging through baked atlases · VRAM texture compression · render scale with an upscaler · occlusion culling once enclosures exist · near-LOD triangle bake-down last.

## 9.4 The wish list, per effect

**Steam and smoke.** Three implementations, cheapest first: (1) a mesh plume: a tapered ribbon or two crossed sheets with a scrolling noise shader, `phase` driven by production state, no particles, works everywhere, consistent with the project's no-particles policy; (2) `GPUParticles3D` billboards with proximity fade (depth texture is available on all renderers), 40–120 particles per active stack, alpha-blended, lit by the sun; (3) a `FogVolume` ellipsoid per active stack with a `FogMaterial` (density, albedo, emission): true volumetric steam that receives sun shadows and drifts with the global wind; Forward+ only, cost proportional to screen coverage, so budget it to the four to eight nearest stacks. Recommendation: (1) now for every stack, (3) as the Forward+ hero effect.

**Lighting.** Clustered lighting makes a light per hearth, lamp, arc and beacon affordable; PCSS soft shadows on the sun read as "cinematic" at strategy distance; SSIL adds bounce off bright walls and hot metal. Keep the rules that already exist: fixed noon above 2×, freeze on pause, shadowless local lights, the adaptive bias.

**Reflectiveness.** SSR for the river, wet ground and stainless (rain state in document 07 gets its payoff here); reflection probes only with render layers so terrain is excluded; multiscatter specular brightens the polished metals without retuning materials.

**Glows.** In Compatibility the framebuffer is RGBA8, so the ember, LED and molten materials saturate at 1.0 and glow works on a low threshold with halos; in Forward+ (RGBA16F) emissives above 1.0 bloom naturally and the AgX tonemapper handles the roll-off. This is the single largest visible difference for the hot processes the phase sheets (document 01) rely on.

**Detail through baked textures.** Bake-down pipeline per module: keep the current near geometry as the bake source, bake normal, ambient occlusion and cavity from it onto the medium geometry on a unique UV2 atlas (1024² for 3 × 3 modules, 2048² for 5 × 5), pack occlusion, roughness and metallic into one ORM map, and ship medium-plus-maps as the new near LOD. Expected: near triangles −40–60 % (kiln 27 k → ~6 k with brick courses in the normal map), surfaces per LOD → 2–3, texture memory +12 MB uncompressed (+3 MB VRAM-compressed) per module, with the industry paint kept as a mask channel so the runtime tint still works. The builders already keep the detailed collections; the bake is a Blender "selected to active" step added to `export_candidate`. Do the surface merge for every module; do the triangle bake-down only where the benchmark shows geometry-bound frames.

**Anti-aliasing and upscaling.** MSAA 4× stays available everywhere; Forward+ adds TAA (which also calms grass shimmer) and FSR2/MetalFX upscaling that recovers the Forward+ base cost on retina displays.

## 9.5 The four proposals reviewed

**SDFGI or a baked lightmap.** Not a fit. SDFGI is Forward+ only, "among the most demanding" techniques, leaks, shifts cascades as the camera moves, and dynamic objects receive but do not contribute light, so newly placed buildings cast no bounce and moving groups do not either; at native retina resolution its cost would exceed the whole current frame. LightmapGI renders on every renderer but bakes only on Forward+/Mobile hardware and only for static geometry under fixed lights: buildings are placed at runtime and the sun moves through the day, so nothing that matters could be in the lightmap. What the game actually wants from GI is (a) sky occlusion under roofs and next to big masses and (b) colour bleed from hot metal; (a) comes from baked per-module occlusion in the atlas (§9.4) plus SSAO, and later the `enclosed_ambient` term (document 08); (b) comes from a shadowless orange `OmniLight3D` per hot vessel, which clustered lighting makes free. Revisit SSIL on Forward+ for bounce; it is dynamic, screen-space and cheaper than SDFGI.

**SSAO turned up further than feels natural.** Worth a bounded trial: the current radius 0.7, intensity 1.15, power 1.25 was tuned for contact at the ground; a "grounded, drawn" look uses radius 1.2–1.6, intensity 1.8–2.2, power 1.5, detail 0.5, and a non-zero `ssao_light_affect` (0.15–0.25) so the occlusion also dims direct sun, which is physically wrong and looks like ink. Two risks, both testable with the lighting harness: grass tufts and pebbles produce dark blotches at strategy distance (the reason the radius is 0.7 and small casters have their own toggle), and stronger AO darkens exactly the recesses where ports and accents sit, so run the legibility test with the new values. Keep it a look preset, not a hard-coded change, so the "soft" and "balanced" looks can carry different amounts. Under Forward+ pair it with SSIL rather than pushing intensity further.

**A colour-grading LUT pulling saturation out of the midtones.** Yes, on either renderer: `adjustment_color_correction` accepts a `Texture3D` LUT, works in Compatibility since 4.3, is applied after tonemapping (SDR range only), and would replace the per-shader `look_saturation` uniform hack in the ground and grass shaders with one post step. Author it as a 32³ cube from a neutral identity in Blender's compositor or any grading tool, desaturating luminance 0.3–0.6 by 15–25 % while keeping shadows and highlights, and gate it with the document 03 legibility test, because the industry paints live in exactly those midtones: the rule is that pairwise industry ΔE stays ≥ 25 through the LUT, which likely means the LUT desaturates green and brown more than the paint hues (a hue-selective cube does that). Ship it as part of the look presets so the owner can A/B it in the graphics menu.

**A strict material library of about eight PBR materials, variation from roughness and geometry.** This is the direction documents 03 and 07 already take with the shared library and the token file, and the pipeline already works this way (tiling shared maps, per-object weathering tint, accents as flat paints). Eight is too few by two: brick, refractory/concrete, black iron, painted steel, timber, copper/brass, stainless/glass, soot are the eight; emissive (ember, LED) and clay/plaster for the civic ladder make ten, plus the accent paints, which cost no textures. The risk of a strict library is sameness; three things prevent it without new base textures: geometry (courses, arches, ribs, rivets, which the builders already produce), roughness and tint ramps per material (the tokens), and **one shared grunge atlas** (soot gradient, rust streaks, rain streaks, moss, snow noise) sampled by the surface shader on a second UV or triplanar, which is also what the weather response in document 07 needs. Adopt the library as the rule, make the token file the only place a material is defined, and let the legibility test catch two buildings that have become the same brick.

## 9.6 Options and recommendation

**Option A — stay on Compatibility and fake the rest.** Mesh plumes, glow on a low threshold, sky reflections, shadowless hearth lights, SSAO, the LUT. Cheapest; web-capable; no migration; the look stays where it is with better effects.

**Option B — Forward+ on Metal/Vulkan as the desktop default, Compatibility kept as the fallback renderer.** One project setting per platform (`rendering/renderer/rendering_method` and `.mobile`), the same assets and shaders, a lighting retune (shadow bias, SSAO), then the cinematic set in order of payoff: HDR glow, FSR2/MetalFX at 0.75 scale, PCSS sun, SSR for water, `FogVolume` steam on the nearest stacks, SSIL, DoF for captures. The candidate and lighting tests capture both renderers so the fallback never rots.

**Option C — Mobile.** Buys decals, projectors, DoF and 10-bit colour, not the cinematic set (no SSR, no volumetric fog, no SSAO). Only worth it as a middle fallback for weak Windows GPUs; otherwise skip.

Recommendation: **B**, gated on the benchmark in §9.2 and one ABBA visual pass: if Forward+ with FSR2 at 0.75 scale costs no more than Compatibility at native scale in the 24-module strategy view, switch the desktop default; keep A's effects in the tree because every one of them also runs on Forward+.

## 9.7 Migration plan and risks

1. Add `--rendering-method` to the test runner and capture the reference gallery and the lighting fixture under both; keep the existing captures as the Compatibility baseline.
2. Retune `lighting_controller.gd` for Forward+: shadow bias and normal bias, `shadow_reverse_cull_face`, PCSS `light_size` 0.2–0.5°, SSAO values, glow threshold and strength, tonemap white; make the numbers per-renderer in the look table.
3. Switch textures to VRAM compressed with high-quality (BPTC) on Forward+; re-import; check the normal maps.
4. Enable FSR2 or MetalFX with `scaling_3d_scale` 0.75 on retina and re-measure.
5. Add the effects in the order of §9.6.
6. Keep the Compatibility path tested and selectable in the graphics menu; the shaders stay renderer-neutral (no `instance uniform` texture arrays, no compute).

Risks: Windows machines without Vulkan 1.0 drivers (D3D12 covers most); shader compilation stalls on first run (use the existing warm-up pattern and Godot's pipeline cache); test screenshots change (no test compares pixels today, so only the reviewers notice); two look tunings to maintain; no web export on Forward+.

## 9.8 Order of work

1. Keep the benchmark script in `tests/module_load_bench.gd` and run it on both renderers with the shadow optimisations on and off; record the numbers here.
2. Textures to VRAM compression; shadow optimisations on by default with a quality toggle.
3. Decide Forward+ from the numbers; if yes, steps 1–4 of §9.7.
4. Mesh plumes for stacks (all renderers), then `FogVolume` steam on Forward+.
5. LUT and SSAO look presets with legibility gating.
6. Surface-merging bake pass on the heaviest modules (casting, cooling, generator, chambers) and the token-library rule for every new module.
