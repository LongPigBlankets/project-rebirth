# Cooling: narrow spray conveyor

Implemented 2026-09-13 from the approved narrow spray-cooling concept.

## Asset and runtime

- Editable source: `art_source/steelworks/cooling/cooling_spray.blend`.
- Export: `assets/buildings/steelworks/cooling/cooling_spray.glb`.
- Builder: `tools/blender/cooling_builder.py` (uses existing Casting builder helpers and SpriteKit).
- Controller: `scripts/cooling_model.gd`; spray: `shaders/cooling_spray.gdshader`.
- Shared existing steelworks textures, mipmaps and anisotropic filtering; no new texture bakes.

Single-file supported rollers feed a central overhead/side spray zone, then a straight outlet. Includes guards, catch pan, drain, scale sump, supply tank, manual crank and a connected pump eccentric/slider. The ingot moves and darkens with recipe progress; paused or unstaffed modules stop spraying. Incoming Casting geometry is not duplicated. There is no wall-time animation loop, fluid simulation, particle system or additional light.

Existing 3×3-tile placement footprint and port coordinates are preserved for saved compounds. The actual conveyor is narrow. Existing construction costs, research, one-worker minimum, second-worker +25% bonus and nominal one-hour recipe duration remain unchanged.

## Production and saves

Both cooling recipes in `data/catalog/recipes.json` consume **2 Hot Cast Steel + 2 Water → 2 Steel**, preserving steel grade. Water quantities are tunable in that database. Water must be delivered to Storage; upstream Casting water is not accepted as a substitute.

Water is reserved once per batch and consumed/accounted at completion. Missing water displays **Needs Water from Storage for spray cooling**. An unfinished legacy saved batch without reserved water keeps its ingots and progress, then resumes after water arrives. Reserved water survives save roundtrips. The recipe row includes water readiness and its Storage source.

The manual pump adds no electricity or fuel requirement. Visual motion follows normalized production progress, not simulated engineering flow rates.

## Rendering budgets

Full exported assemblies, including hidden incoming ingot and effects:

| LOD | Triangles | Surfaces |
| --- | ---: | ---: |
| Near | 11,692 | 11 |
| Medium | 4,740 | 10 |
| Far | 2,820 | 10 |

IncomingBar remains hidden. Idle hides both bars and sprays; active close views have at most ten visible surfaces. Spray uses 32 triangles and one surface, fades between 22–31 m and is culled at 32 m. Shared mesh resources are reused across instances. These are asset budgets, not measured FPS or GPU-temperature improvements.

Visual-only rollback: launch with `-- --cooling-legacy`. The original model is retained; this switch does not remove the recipe's Water requirement.

## Verification

Passing checks: cooling asset 266; cooling production 31; steel integration 30; cooling render/UI 54; compound render 24; steel assets 356; schema 1,017; recipe row 82; construction 204; Casting assets 1,047; legacy cooling visual rollback 363.

Actual Godot captures cover animation phases, missing-water UI, LODs and assembled Casting/Cooling alignment. Production coverage includes both grades, reservation/accounting, legacy active batches, save roundtrip, unstaffed pauses and second-worker bonus.

Known unrelated test limitation: `tests/industry_test.gd` stops before cooling because its old workshop fixture uses construction without sufficient materials, then dereferences a null building. That test was left unchanged; it is not a passing regression result.
