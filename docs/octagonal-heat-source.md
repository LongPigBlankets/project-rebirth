# Octagonal Heat Source

Implemented 12 September 2026 as the default Heat Source visual. This is an art-only replacement: recipes, costs, workers, ports, simulation and saves are unchanged.

Follow-up: the top is now completely coated in matte neutral-black soot at every LOD, with no exposed brick pattern. It reuses the existing charcoal material, so triangles, textures and surface counts are unchanged. Wall caps and coping are recessed slightly below the coating to prevent coplanar flicker. `tests/soot_roof_test.gd` checks coverage, neutral-dark linear reflectance, roughness and the unchanged five-surface budget. Final roof previews are in `/Users/crisu/Documents/ChatGPT/Project Rebirth/octagonal-heat-source/sooted-roof-previews/`.

The roof check passed 71 assertions. The final charcoal base is neutral linear RGB (0.006, 0.006, 0.006), roughness 1.0. Storing this in the shared material avoids relying on roof vertex tint: the inspected multi-surface GLB supplied white colors on that surface. Charcoal inside the hearth and ash also becomes neutral black; the brick albedo, channels and glowing ember material are unchanged.

## Shape and integration

Flat-topped octagonal soot vault, 3.08 m roof height, with three straight, hollow brick channels in a cardinal T layout. Channels terminate at the existing 6×6 m footprint boundaries: left, right and rear. The front has an outward-opening iron firing door, glowing coals, an ash cleanout and human-scale controls. Channel walls, arches and floors contain no metal. The body retains iron restraints and door fittings.

Existing inlet anchors are unchanged. Ray tests check the full rectangular chamber inlet envelope against all three arched channels at every LOD, including the upper corners. Actual connected-compound captures and four-rotation checks verify compatibility. Embers are static emissive surfaces, not extra lights.

## Source and rollback

- Editable model: `art_source/steelworks/octagonal/heat_source_octagonal.blend`
- Runtime model: `assets/buildings/steelworks/octagonal/heat_source_octagonal.glb`
- Rebuild script: `tools/blender/octagonal_heat_builder.py`
- Runtime selection: `scripts/steel_factory.gd`
- Source material: `art_source/steelworks/octagonal/sooty_brick_source.png`

Rebuild with Blender in background mode using the script and arguments after `--`: `--kind heat_source --output /private/tmp/rebirth-octagonal-heat --project <repo>`. The script reuses the existing pilot/shared baking helpers, not the legacy box geometry. Copy the exported GLB into the runtime location and the Blender source/metrics into the authoring directory.

The original GLB and previous pilot remain intact. Launch Godot with user argument `--heat-source-legacy` (after `--`) to restore the original model for that session. `--heat-source-pilot` still selects the earlier pilot and takes precedence if both flags are supplied.

## Rendering budget

| LOD | New triangles | Legacy triangles | New surfaces |
| --- | ---: | ---: | ---: |
| Near, below 40 m | 11,056 | 14,644 | 5 |
| Medium, 40–100 m | 5,032 | 2,456 | 5 |
| Far, 100 m onward | 2,848 | 868 | 5 |

Near geometry is about 24.5% smaller; medium and far geometry are higher than legacy to retain hollow octagonal forms. All five surfaces are opaque. LOD meshes and texture resources are shared across instances. Mipmaps and anisotropic filtering remain enabled; there is no additional per-frame controller or procedural texture shader. Baked maps use 1024² albedo, 512² normals and 256² roughness. Unique texture data including mipmaps is 16,515,063 bytes (about 15.75 MiB); this is not whole-game VRAM usage.

## Verification and measured performance

All checks passed:

- `steel_asset_test.gd`: 408 checks.
- `steel_integration_test.gd`: 30 checks, including completed steel production.
- `construction_test.gd`: 204 checks.
- `octagonal_heat_compare.gd`: 177 checks, including 81 channel-clearance rays and rendered LOD boundaries.
- `steel_compound_render_test.gd`: 22 checks, including connected ports and green matching feedback.
- `steel_render_test.gd -- heat_source`: 35 checks, including construction visibility and rotations.

ABBA comparison on Apple M5 Pro, Godot 4.6.2 Compatibility renderer, 1920×1080 internal render, VSync off, paused identical game scene, 100 warm-up frames and 240 measured frames per pass:

| Model | Mean rendered-frame interval | Full-scene draw calls | Full-scene primitives |
| --- | ---: | ---: | ---: |
| Legacy A | 6.165 ms | 865 | 1,145,418 |
| Octagonal B | 6.210 ms | 861 | 1,141,830 |

The new model measured +0.045 ms (about 0.7%) in this fixture. These are wall-clock rendered-frame intervals, not isolated GPU timestamps or a thermal measurement. This is a single-building comparison, not a many-building stress test. The historical benchmark JSON key `pilot_unique_texture_bytes_including_mips` now describes variant B, the octagonal model.

## Material generation provenance

The imagegen skill was used in built-in image-generation mode to author a weathered brick albedo. It materially replaced the initial overly clean procedural brick appearance. Blender rebaked that bitmap into the runtime maps; luminance-derived micro-normal detail is an artistic approximation, not measured surface height. Additional iron and stone maps were baked from procedural Blender materials. No generated concept image is presented as an in-engine screenshot.

Original generated image: `/Users/crisu/.codex/generated_images/01a08550-629d-7c12-9cda-777aaaa38f26/exec-f07d44d7-d2ba-4156-aa22-01cc515c8141.png`. The source is preserved in the authoring path above.

Final generation prompt:

> A seamless square game PBR BASE COLOR texture of aged industrial furnace brickwork, straight orthographic front-on, filling the entire image edge to edge. Photorealistic irregular fired red-brown and ochre firebricks in running bond, about four whole brick lengths across and twelve horizontal courses tall, with narrow recessed rough gray lime mortar. Rich fine pitting, chipped brick edges, ash in mortar, blistered heat discoloration, irregular patchy matte black soot across about 35 percent of the surface, not an all-black wall. Every brick has subtle natural variation. No perspective, no directional light, no shadows cast across the wall, no specular highlights, no vignette, no ambient-occlusion-heavy black outlines, no objects or text. Even neutral flat illumination suitable for diffuse/albedo, not a beauty render. Brick courses and half-brick offset must seamlessly wrap across opposite edges; soot and color distribution similarly tileable. High detailed square 2048x2048 texture. This bitmap will be mapped onto the approved soot-vault heat source and brick arched channels; DO NOT depict a building or channels, only the material surface.

## Review artifacts

Actual Godot screenshots, A/B comparisons, benchmark data and test logs are preserved at `/Users/crisu/Documents/ChatGPT/Project Rebirth/octagonal-heat-source/previews/`. The implementation was visually reviewed from front, rear, above, at multiple LODs, at night and within the connected compound. No independent reviewer score is claimed for this pass.
