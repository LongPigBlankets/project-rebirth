# Hydro connection data and reusable geometry

[Review the actual assemblies](http://127.0.0.1:8732/components/).

Authoritative configuration: `data/catalog/hydro_connections.json`. It binds draft `river_dam_g1/g2/g3` and `hydro_turbine/kaplan_turbine` to shared ranges and attachment layouts. These profiles do not register placeable catalog buildings. The existing passive `water_wheel` gains no invented pressure ports; Mountain Dam remains separate.

`BuildingData.hydro_connections` stores version, input/output heights, shared bed height relative to the foundation, and revision. The setter validates finite values, grade bounds, half-metre steps, strict output < input and stale revisions, then swaps the pair atomically. A height edit cannot move the bed datum. Missing data remains unconfigured; invalid saved records are preserved for repair and never activated. Grade is resolved from the current building profile rather than trusting a saved grade. Valid JSON records restore canonical integer version/revision values.

`hydro_connections.gd` supplies external mating positions. The immutable casing docks remain at 1.05 m above the foundation. Configured external endpoints are routed ports, not automatic neighbour connections. `hydro_connection_visual.gd` uses the same profile and record to assemble geometry; `world_view.gd` adds it when rebuilding a configured building. The future game editor must trigger the existing view/topology refresh after a valid commit. Foundation world placement and hydraulic state still belong to the coming terrain/river integration; this pass validates local assembly transforms and all four rotations at the foundation datum.

The half-metre resolution is relative to one stored bed datum, so a short fixed trim is needed when it does not align with a body dock (the current bed is -0.99 m and dock is +1.05 m). Large rises use two 2.25 m-radius elbows, repeated 0.5 m tubes and a trim shorter than 0.5 m. Low rises cannot fit those elbows; one smooth cubic adapter preserves the full 1.24 m bore. Mouths use shared open flanges; supports extend to their selected height. Shared SatinSteel, CleanEnamel, ForgedIron and FineConcrete texture maps are reused. Pipe walls and optional collision have real bores. End rings align at joins and no whole machine is stretched.

External corridor length is explicitly 4.5 m for all settings. It is reserved pipe space, not a claim that these assemblies fit inside the 6×6 m foundation. Site collision/route approval is mandatory before placement activation. Dam profiles are attachment layouts only, not a structural dam design. G2's old forebay asset still needs its separate pipe-fed replacement. No rivers, water levels, power curves, placement unlocks or game UI are added here.

## Validation

- 1,591 Godot hydraulic checks: all supported height pairs, atomic failed edits, stale edits, unchanged datum, save/load, invalid records, grade upgrades, existing wheel compatibility, local geometry/endpoint position and direction alignment in four rotations, collision bore rays, texture loading, face winding and bounded cache.
- 1,294 existing schema/persistence checks and 301 existing port-height checks passed.
- The interactive review policy still passes all 451 pairs; five Python hydro contract checks passed.
- Rendered 2/1, 5/2, 9.5/1 and 10/1 m configurations against the unchanged Kaplan GLB. The 9.5→10 step adds one shared tube instance and 256 triangles.
- Eight cached pipe meshes cover the reviewed configurations. Individual connection pairs contain 13,152–15,120 triangles and 12–24 mesh instances including supports. These are geometry counts, not isolated GPU timings. Component LODs/batching are future optimisation before mass placement.

Godot can export the assembled connections to GLB for review/sprite tooling; runtime uses the parametric assembler, not a full model for every pair. The four exported GLBs and PNGs are in the served review directory. Editable source is the shared GDScript mesh generator; this pass does not create redundant Blender copies of every height variant. Existing Kaplan Blender/GLB sources remain unchanged.

Reproduce from the worktree root after Godot imports:

```sh
godot --headless --path . --script tests/hydro_connections_test.gd
godot --headless --path . --script tests/schema_test.gd
godot --headless --path . --script tests/port_heights_test.gd
godot --path . --script tests/hydro_components_capture.gd
python3 docs/asset-workflow/reviews/hydro-components/package_review.py
```

Review by the builder; no independent agent, generated images or image API calls. Usage counts unavailable.
