# Reusable industrial finishes

Owner-approved rollout, 26 September 2026. Roles are named and labelled in `data/catalog/style_tokens.json`; all runtime prefixes resolve to the same token. Their explicit family allowlist covers machine_tool, shops, process_chambers, burners, lances, retorts, gas_storage, particulate_filter, compressors, generators, forming, hydro, turbines, steam_engine and mechanical_transmission. Eligibility does not automatically repaint existing assets or approve them. Steam and transmission material refreshes are staged for review; mechanism changes remain outside this pass.

| Builder name | Intended role | TL |
|---|---|---|
| WorkingSteel | Restrained polish for machined shafts/rods; explicit steam, transmission, turbine, pipe, chamber and lance components | 2–5 |
| SatinSteel | Soft broad steel reflections on hardware | 3–5 |
| DarkAlloy | Dark grained machinery and castings; no titanium claim | 3–5 |
| PolishedMetal | Strong highlights on working shafts, rollers and tools | 3–5 |
| SheetGrey | Rough bare sheet metal; partly metallic | 3–5 |
| CleanEnamel | Clean industry-tinted coating | 3–5 |
| CoatedCabinet | Rough non-metallic grey coating; cabinet accent retained | 3–5 |
| ForgedIron | Fine pitted dark iron; earlier machinery/structure | 1–5 |
| InsulationLagging | Fine off-white lagging cover, distinct from concrete; explicit steam/turbine/retort/chamber/burner eligibility | 2–5 |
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

Legacy builders can use `industrial_finishes.material(project, name, factory, family, tech_level)` as the material factory passed to `apply`; it validates explicit family/TL eligibility and sets the token and human-readable label. `tools/blender/power_finishes.py` provides component policies for steam and transmission. Early machinery uses the same dark ForgedIron as machining G1, retaining brass; motion alone never selects a brighter finish; later machinery gains clean enamel, alloy and differentiated steel. Original brick and refractory/insulation remain unchanged.

Owner revision, 26 September 2026: shared ForgedIron darkened to linear RGB (0.035, 0.042, 0.045), roughness 0.72. TL2 power and retort use the machining G1 baseline with neutral-weathering retention 0.70. WorkingSteel remains available for suitable later exposed machined components. `retort_finishes.py` maps G1/G2 iron and G3 satin shell, dark alloy hardware and clean enamel while preserving copper, brick, refractory and hot-zone materials. Radial `supercritical_co2_turbine` is the authoritative sCO2 source; the axial candidate and builder have been removed.

## Curved construction

Use `curved_shapes.segments(radius, lod, minimum, span)` for round silhouettes and `curved_shapes.smooth(object)` for smooth walls with hard rims and profile transitions. The shared cylinder, pipe and revolved-shell paths use these helpers. Split normals blend coincident corners within each authored curved object without welding UVs or modifying materials. Do not apply it globally to intentionally faceted structures; hexagonal fasteners retain flat faces. `tests/blender_curved_shapes.py` verifies walls, caps, disconnected panel seams, UV preservation and GLB normal round trips. The current audit covers retort, steam, transmission and machining G1.

G3 steam separates structural slab/deck/columns (FineConcrete) from off-white thermal lagging (InsulationLagging); instrument faces remain unchanged. Do not infer all pale surfaces are concrete or use the foundation material for thermal covers. The insulation map has fine uniform texture with low normal amplitude, without concrete aggregate mottling.

Radial sCO₂ explicitly assigns Base_plinth to FineConcrete: its legacy DurableAlloy_Base token does not describe the foundation's intended material. `RADIAL_PAINTED_ENCLOSURES` scopes CleanEnamel to the cool gear housings, inspection cover, oil tank/pump motor and control panel, tinted with the shared power colour. Hot pressure machinery, pipes, lagging and instruments retain their separate finishes. `power_finish_test.gd -- supercritical_co2_turbine` checks the focused staged model, including exact runtime power tint. See [the correction review](reviews/radial-power-finish/README.md).

Chamber, burner and lance policies live in `tools/blender/metallurgy_finishes.py`. They emit an object-by-object surface decision ledger and assert geometry/assembly transforms are unchanged by assignment. See [engineering interpretations](reviews/metallurgy-finishes/ENGINEERING.md). The converter steel shell must not inherit a soot-only finish; trunnion carriers retain dark ferrous surfaces. Lagged hot-air ducts are distinct from structural concrete and hot-face refractory. The lance preheater uses a metal sheet jacket; ceramic lance coatings and gauge faces remain unchanged. New material-surface allocations are explicitly marked as candidate review costs, not installation approval.

## Compressor and cooling rollout

`tools/blender/compressor_finishes.py` assigns finishes by component role and source token; its per-LOD ledger verifies material assignment preserves geometry. G1 retains black enamel, brass and masonry. G2 retains coated machinery; G3/G4 separate concrete, satin steel, sheet enclosures, coated cabinets and polished shafts. G4 uses power burgundy on the gearbox.

The legacy condenser/tank builder now uses the same portable maps through an explicit `cooling` family allow list (SatinSteel, WorkingSteel, ForgedIron, CoatedCabinet). No new texture sets. Its finish-vocabulary selection does not add a research tier to these ungraded utilities. See [the material review](reviews/compressor-cooling-finishes/REVIEW.md) for geometry corrections, measured costs and the unresolved G3 surface budget.

### Rolling mill G1

`forming_finishes.rolling_g1` selects WorkingSteel for contact rolls/rollers and shafts, ForgedIron for unpainted cast machinery and wet-service hardware, and FineConcrete for machine beds/supports and wet collection structures. Furnace brick, early-grade category paint and hot-stock materials retain their existing UVs and weathering. WorkingSteel now explicitly allows the forming family at TL2–5. Geometry/assembly and untouched-surface hashes guard the assignment. See [the G1 review](reviews/rolling-mill-finishes/REVIEW.md) for the isolated 13/8 surface study and declared curve/support/fitting repairs.

Rolling mill G1 v3 reduces orange coverage to about 14.5% by assigning table frames, tank supports, cooling-bed framing and gear guards to ForgedIron; shape hashes remain unchanged. `forming_finishes.rolling_g2` reuses the guarded assignment helper for clean housing trim, WorkingSteel contact surfaces, SatinSteel casings/plumbing, DarkAlloy structure, SheetGrey cabinets and FineConcrete supports. Furnace brick/hot-face refractory, copper and black cable insulation remain distinct. See [the current ladder review](reviews/rolling-mill-finishes/CURRENT-REVIEW.md).

Rolling mill G2 v3 adds modest orange accents to the screwdown boxes and shear head. G3 uses `rolling_g3` for clean category paint, sheet casings, working rolls and polished hydraulic rods. `forming_shapes.slotted_drum` supplies reusable hollow casings with real stock slots; `drum_saddle` follows the same circular profile. G3 final review verifies 90 coiler/shaft/motor-support checks and selected hydraulic/cooling route contacts. Production surface acceptance remains 14/10; see the current ladder report.

## Ventilation ladder

`tools/blender/ventilation_ladder_builder.py` refreshes the saved G1 source and builds separate G2/G3 review candidates. The explicit ventilation family reuses ForgedIron, WorkingSteel, FineConcrete, SatinSteel, DarkAlloy, SheetGrey, CleanEnamel, CoatedCabinet and InsulationLagging. No new textures. G1 preserves masonry/wood and guards untouched UV/weathering; G2/G3 differentiate cool machinery, sheet intake/cabinet surfaces, lagged exhaust and process steel. The scoped brief and exact measured costs are in [the ventilation review](reviews/ventilation-ladder/REVIEW.md).

## Exhaust G1–G2

The explicit `exhaust` family uses shared ForgedIron, WorkingSteel, FineConcrete, SatinSteel, DarkAlloy and PolishedMetal. `tools/blender/exhaust_finishes.py` maps component roles before joining: preserve G1 brick, separate foundations/coping from gauge faces, use satin on G2 stack shells and polish on its header, and darken structural fixtures. The contextual chimney soot bake retains its mask/UVs while transitioning into satin; the runtime factory must preserve its authored roughness. Reusable maps and component labels apply equally when rendering sprites. See `reviews/exhaust-finishes/BRIEF.md` and `REVIEW.md`.
