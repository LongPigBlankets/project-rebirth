# Steelworks models

Process Chamber now defaults to the steel-shell, refractory-lined vessel with a
geared lid and independent open exhaust. See [Process Chamber asset](process-chamber-asset.md)
for budgets, snapshot states, connections and rollback. The original chamber and
its temporary carbon adapter below are legacy assets.

Carbon Source now defaults to the manually loaded grinder and thin round powder
feeder. See [Carbon Source asset](carbon-source-asset.md) for current model budgets,
drive behavior, the chamber adapter and rollback. The original Carbon Source
description and review below refer to the legacy asset.

Rudimentary Ventilation now defaults to the salvaged curved-blower model with geared
crank and an empty engine/motor mounting bay. See [Ventilation asset](ventilation-asset.md)
for current budgets, implementation and rollback. Ventilation descriptions and review
scores in the original six-module pass below describe the legacy asset, not this revision.

The Heat Source now defaults to the approved flat-roofed octagonal soot vault with
three cardinal brick ground channels. See [Octagonal Heat Source](octagonal-heat-source.md)
for current geometry, bake source, measurements and rollback. The original six-module
pass below is retained as historical documentation; its Heat Source budget is the legacy asset.

Presentation-only replacements for the six modular steelmaking buildings. JSON
recipes, costs, construction, staffing, buffers and connection rules are unchanged.

## Rebuild

Run `tools/blender/steel_builder.py` with Blender in background mode and arguments
after `--`: `--kind heat_source --output /private/tmp/rebirth-steel --project <repo>`.
The builder uses the established Carbon and Capital `sprite_kit.py`; override its
location with `--kit`. Each module exports one GLB, an editable Blender source and
a metrics JSON. Install GLBs under `assets/buildings/steelworks/` and source/metrics
under `art_source/steelworks/` (ignored by Godot's importer).

## Runtime contract

- Three merged static LOD meshes, `Steel_near`, `Steel_medium`, `Steel_far`, at
  0–40 m, 40–100 m and 100 m onward. Renderer-managed, exact boundaries, no transparency
  fade or per-building distance polling. Mesh resources are shared across instances.
- Opaque materials; existing mipmapped masonry textures are shared. Steelworks use
  a separate low-normal-strength masonry material so other approved buildings are
  unaffected. Small ember surfaces add no lights or shadow passes.
- Footprints remain 6×6 m, except the 10×10 m Process Chamber. Geometry stays below
  the existing 4 m selection collider and clear of the staff/progress labels.
- Named `Port_*` anchors derive from catalogue positions and rotate with the model.
  Heat/air connector centres are 1.05 m high; Carbon 1.20 m; steel transfer 0.80 m.
  Hollow collars terminate at the footprint edge. The gameplay port markers and
  flashing green connection confirmation remain separate and unchanged.
- Ventilation keeps the existing `VentilationCrank` pivot and `MountedEngine`
  visibility hook. Each has three separate shared LOD meshes; the main assembly
  has five surfaces, the crank two, and an installed engine two. The existing
  snapshot update drives the crank; there is no additional per-frame controller.
- Screenshots use the actual game's Balanced daylight preset and unscaled settler
  rig as an art scale reference, standing on the 0.24 m pad. This is not new IK or
  a claim that existing perimeter-slot workers animate exact contact with controls.

## Verification

`tests/steel_asset_test.gd`: shared meshes, opaque surfaces, bounded/decreasing LODs,
footprints, collider height, texture mipmaps, catalogue anchor alignment in all four
rotations. `tests/steel_render_test.gd -- <kind>`: renderer LOD switching, actual
world integration, both sides, forced same-framing middle LOD, construction visibility,
rotation and staffing. `tests/steel_compound_render_test.gd`: actual 3D mating anchors
and green preview feedback. `tests/steel_integration_test.gd`: completed-building
fixture running Coal/Charcoal through Heat/Carbon, chamber, casting and cooling to
a haulable steel pile with one worker per module.

The older `industry_test.gd` is not a valid construction-era regression fixture:
it creates buildings without resources or the completed-fixture flag and stops on
a null workshop. This art pass leaves that existing test unchanged and supplies
the focused completed-construction steel-chain test instead.

## Sequential adversarial review

The user requested each module be reviewed before starting the next. Review scores
are art acceptance judgments, not measured FPS or independently rerun benchmarks.

- **Heat Source:** first review rejected blurred masonry/roof, weak firing cue and
  misplaced reference feet. Corrected UV frequency/normal intensity, alternating
  masonry joints, slab crown, soot/embers and reference grounding. Second review
  accepted at 8/10 in silhouette, materials, assembly, scale and connectors; 8.5/10
  performance architecture. Connected mating is checked separately with the compound.
- **Carbon Source:** self-check corrected a rim-support gap and replaced a regular
  grid of fuel blocks with irregular coal. Independent review accepted: silhouette
  8.5, materials/assembly/scale/connectors 8, performance architecture 8.5. Updated
  geometry and renderer tests passed before starting Process Chamber.
- **Process Chamber:** individual model accepted at 8.5 silhouette/performance,
  8 materials/assembly/scale/connectors. Reviewer also spotted a disappearing Heat
  Source in one oblique compound view. Removed independent LOD hysteresis margins
  (which can leave no LOD active on a cold start) and added cold-start angled-camera
  renderer tests around both thresholds. This change is confined to steelworks.
- **Rudimentary Ventilation:** self-check lowered the exhaust to contact its pier.
  Independent review accepted at 8.5 silhouette; 8 materials, assembly, control
  scale, connections and performance architecture. Revised asset tests and 47
  rendered checks passed, including optional engine cold-start LODs, installation,
  removal and the existing airflow-driven crank rotation.
- **Casting Mould:** corrected the bed elevation to match the incoming channel,
  kept outlet rollers inside the footprint, and added actual runner/feed notches.
  Independent review accepted at 8.5 silhouette/performance and 8 materials,
  assembly, controls and chamber-to-casting mating. Geometry and rendered tests
  passed before starting Cooling.

- **Cooling and final compound:** Cooling accepted at 8.5 silhouette/performance;
  8 materials, assembly, control scale and mating. Final six-module consistency
  scored 8.5/10 and physical mating 8/10. No visible blockers remained. Review was
  based on rendered images and inspected architecture, not independent test runs.

## Final regression

895 targeted checks passed: 417 asset checks, 222 single-module rendered checks
(35 each, except Ventilation's 47), 22 connected-compound checks, 30 complete
steel-chain simulation checks and 204 existing construction checks. The six-module
renders include normal and cold-start LOD transitions. No saves or player settings
were written. This pass adds no extra dynamic lights, changes no recipes or data
catalogues, and retains the existing hand-crank/engine behavior.

## Geometry budgets

| Module | Near triangles | Medium | Far | Surfaces near / medium / far |
| --- | ---: | ---: | ---: | --- |
| Heat Source | 14,644 | 2,456 | 868 | 6 / 6 / 6 |
| Carbon Source | 4,644 | 1,280 | 848 | 5 / 5 / 5 |
| Process Chamber | 15,104 | 2,776 | 1,824 | 6 / 6 / 6 |
| Ventilation, including optional engine | 4,372 | 1,304 | 1,000 | 9 / 9 / 9 |
| Casting Mould | 7,400 | 2,256 | 1,316 | 6 / 6 / 6 |
| Cooling | 5,836 | 1,716 | 1,120 | 5 / 4 / 4 |

Ventilation without an engine uses seven surfaces. The old hidden primitive pad is
not drawn beneath detailed models. These are asset/draw budgets, not a whole-game
FPS or GPU-timing benchmark; those have not been measured in this art pass.
