# Reusable industrial finishes

Owner-approved rollout, 26 September 2026. Roles are named and labelled in `data/catalog/style_tokens.json`; all runtime prefixes resolve to the same token. Their explicit family allowlist covers machine_tool, shops, process_chambers, burners, lances, retorts, gas_storage, particulate_filter, compressors, generators, forming, hydro, turbines, steam_engine and mechanical_transmission. Eligibility does not automatically repaint existing assets or approve them. Steam and transmission material refreshes are staged for review; mechanism changes remain outside this pass.

| Builder name | Intended role | TL |
|---|---|---|
| WorkingSteel | Restrained polish for machined shafts/rods; steam, transmission and turbines only | 2–5 |
| SatinSteel | Soft broad steel reflections on hardware | 3–5 |
| DarkAlloy | Dark grained machinery and castings; no titanium claim | 3–5 |
| PolishedMetal | Strong highlights on working shafts, rollers and tools | 3–5 |
| SheetGrey | Rough bare sheet metal; partly metallic | 3–5 |
| CleanEnamel | Clean industry-tinted coating | 3–5 |
| CoatedCabinet | Rough non-metallic grey coating; cabinet accent retained | 3–5 |
| ForgedIron | Fine pitted dark iron; earlier machinery/structure | 1–5 |
| FineConcrete | Matte aggregate concrete with restrained mottling | 1–5 |

The library is `tools/blender/industrial_finishes.py`. It binds portable albedo, roughness and tangent normal maps, which work in editable Blender, exported GLB and rendered sprites. Generate the committed textures explicitly with Blender `--background --python tools/blender/industrial_finishes.py -- --project REPO --generate` under the host asset-job lock, before building so source hashes include the maps. No external image/API call is involved.

Use before joining the editable objects:

```python
import industrial_finishes

def role(ob, old):
    if old.get('token') == 'Shared_Iron' and ob.name.startswith('Drive_'):
        return 'DarkAlloy'
    return None  # do not touch this surface

industrial_finishes.apply(b.col.objects, project, paint, role,
                          uv_scale=2.0, weathering_retention=.25)
```

`uv_scale` can be a function `(object, old_material, finish_name) -> multiplier`; account for prior scaling in the builder. This helper has no implicit global UV or weathering pass. Only polygon corners with a changed material slot are edited. Neutral weathering is softened only on those corners; chromatic semantic colours remain unchanged. Shared POINT vertices bordering untouched faces retain their original colour. Shared mesh data is copied before mutation. Applying the same assignment twice is a no-op. Avoid manually editing token materials outside this helper.

The relevant role must be mapped explicitly by a family builder. Do not reuse another family's object-prefix map. Preserve abrasives, brick, refractory, soot, insulation, wood, safety markings and glass unless they are specifically selected for their own material revision. New role variants need their own token/name because the power and retort factories cache by name and industry.

`preserve_finish` stops runtime polishing from clamping authored roughness. The power factory now also preserves their authored normal amplitude. Material tests inspect actual imported map channels, not just socket labels.

## Sprite and mesh previews

`tools/blender/review_render.py` supports `--finish-environment --industry manufacturing` (or another catalogue industry) for a reusable matching reflection rig and paint tint. These are opt-in presentation settings, do not edit the GLB, and are disabled for flat coverage passes. Fixed `--ortho-scale`, `--target`, resolution and camera must be the same across each ladder row. Use the same role library for sprite construction; no separate painted-on highlights are needed.

## Authoring detail and later optimization

The owner permits triangle increases where shapes/details require them, followed by later runtime mesh/LOD optimization. These Blender and GLB assets already contain meshes. Record any increased authoring triangle cap explicitly in the affected candidate's spec and review manifest with the old/new counts and reason; do not silently switch off geometry checks or change unrelated families. Keep the accepted reference and an unoptimized source copy. Runtime surfaces, draw calls, texture memory, ports and engineering checks still need measurement. This machining material revision needs no triangle-cap increase: topology and all three LOD triangle totals are unchanged. Material consolidation actually reduces G2/G3 surfaces.

Regression: `tests/blender_finish_guards.py` tests mixed faces, shared vertices, semantic colours, instancing and idempotence in Blender. `tests/material_finish_test.gd` tests the real imported G4 GLB in an asset-preview fixture, including the power/retort/workshop finish paths and day/night sky fade.

Legacy builders can use `industrial_finishes.material(project, name, factory, family, tech_level)` as the material factory passed to `apply`; it validates explicit family/TL eligibility and sets the token and human-readable label. `tools/blender/power_finishes.py` provides component policies for steam and transmission. Early machinery keeps forged iron and brass with WorkingSteel on sliding/rotating working surfaces; later machinery gains clean enamel, alloy and differentiated steel. Original brick and refractory/insulation remain unchanged.
