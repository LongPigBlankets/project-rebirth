# Salvaged ventilation — installed asset

Rudimentary Ventilation now uses a Blender-authored curved blower, recessed intake
grille, bolted casting, brick piers, exhaust riser, geared human-scale hand crank,
slotted mounting bed and a drive coupling. The existing car-engine upgrade fills
the bay and aligns with that coupling. The physical bay also anticipates a motor;
no electric-motor recipe or gameplay was added.

## Files and rebuild

- Runtime: `assets/buildings/steelworks/ventilation/ventilation_salvaged.glb`.
- Editable source: `art_source/steelworks/ventilation/ventilation_salvaged.blend`.
- Metrics: `art_source/steelworks/ventilation/ventilation_salvaged_metrics.json`.
- Metal albedo source: `art_source/steelworks/ventilation/cast_iron_source.png`.
- Builder: `tools/blender/ventilation_builder.py`.
- Runtime: `scripts/steel_factory.gd`, `scripts/ventilation_model.gd`, existing
  snapshot update in `scripts/world_view.gd`.

Run Blender in background mode with `--python tools/blender/ventilation_builder.py`
and arguments after `--`: `--kind rudimentary_ventilation --output <output-dir>
--project <repo>`. The builder reuses the established shared builder helpers,
Carbon and Capital sprite kit and approved masonry maps. Export GLB into the
runtime directory and Blender source/metrics into the authoring directory, then
run Godot import. Generated authoring files are outside the runtime importer.

## Runtime and performance contract

The 6×6 m footprint, existing ports, four placement rotations, staffing, construction
and recipes are unchanged. Crank, counter-rotating pinion and coupling use the
existing airflow-driven snapshot phase; there is no additional per-frame timer.
Engine visibility continues to follow the existing installed-engine state.

| LOD | Range | Triangles, no engine | Triangles, installed engine |
| --- | --- | ---: | ---: |
| Near | 0–40 m | 11,064 | 12,844 |
| Medium | 40–100 m | 5,568 | 6,660 |
| Far | 100 m onward | 3,080 | 3,356 |

Seven opaque surfaces without an engine, nine with one, at every LOD: the same
surface-count budget as the legacy model. Meshes/materials are shared. Exact
renderer-managed distance boundaries avoid LOD gaps; there are no transparency
fades or added lights. Albedo 1024², normal 512² and roughness 256² maps retain
mipmaps and anisotropic filtering. More geometry than the legacy model is an
intentional visual trade-off; no FPS or GPU-temperature benchmark is claimed.

## Validation and visual review

- Dedicated ventilation asset test: 165 checks, zero failures.
- Steel render test, ventilation: 54 checks, zero failures.
- Shared steel asset test: 396 checks, zero failures.
- Steel production integration: 30 checks, zero failures.
- Connected compound render test: 22 checks, zero failures.
- Construction test: 204 checks, zero failures.

Checks cover all moving LOD assemblies, mesh sharing, opacity/mipmaps, footprint,
empty mounting clearance, engine/coupling alignment, animation and stopped-drive
state, installation/removal, cold-start LOD boundaries, construction, rotated
ports and completed steel production. macOS headless runs emitted a system CA
certificate lookup warning after the passing test result; it is unrelated to asset
rendering or simulation assertions.

Self-review corrected a twisting exhaust cross-section, overly dark shaded metal
and a stone-like initial procedural texture. Tube rings now use parallel transport;
the final metal uses a generated worn-iron albedo and subtle separately baked
micro-normal detail. No independent reviewer score is claimed for this revision.

Actual Godot captures and logs are preserved at
`/Users/crisu/Documents/ChatGPT/Project Rebirth/ventilation-build/previews/`.
`rudimentary_ventilation-afternoon.png` and `-afternoon-engine.png` show matching
15:00 views; front/back/drive-side use 09:00. These use the game's Balanced
lighting, not Blender studio lighting. The unscaled settler is a control-height
reference, not a new hand-contact IK implementation.

For session-only rollback, append `-- --ventilation-legacy` when launching Godot.
The original GLB is retained. The approved Heat Source is not changed.

## Texture provenance

The imagegen skill was used in built-in mode to author only the worn cast-iron
albedo, replacing the initial stone-like procedural color. Geometry, normals,
roughness, LODs and all screenshots are Blender/Godot outputs. Source image:
`/Users/crisu/.codex/generated_images/01a08550-629d-7c12-9cda-777aaaa38f26/exec-0ce8a2ad-223b-477f-818d-6f48f28d4b5f.png`.
The source is also copied into the authoring directory above.

Prompt:

Use case: stylized-concept. Asset type: seamless square PBR base-color texture, not a beauty render.
Create a photorealistic tileable surface texture of aged dark cast iron from a salvaged industrial forge blower. The image is ONLY the material surface viewed orthographically flat, no machinery or borders. Mostly smooth charcoal-gray gunmetal with subtle fine foundry pits, irregular black oily wipe marks, tiny hairline scratches and small scattered muted reddish-brown rust islands covering only 10 percent of the area. Broad calm patches of intact metal between wear marks. Surface variations must read as scratched, oiled, oxidized IRON rather than granite, stone, camouflage, clouds or concrete. Neither solid pure black nor light gray: base metal sRGB roughly 65–95, with rust muted. Neutral flat diffuse illumination, no baked directional lighting, no reflected objects, no bright specular highlights, no cast shadows, no vignette, no perspective. No bolts, no seams, no panels, no rivets, no holes, no lettering or branding: those details are already modeled in 3D. Seamless opposite edges, fine realistic texture detail, square 1024x1024.
