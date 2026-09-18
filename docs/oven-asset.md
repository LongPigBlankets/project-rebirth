# Brick oven

The existing Oven now uses a Blender-authored wood-fired barrel vault: individual
radial brick courses, a thicker entrance arch, soot-dark inner lining, recessed
baking chamber, projecting hearth shelf, wood-storage recess and log stack,
brick chimney with hollow throat and iron cowl, baking tray and wooden-handled
peel. Props are decorative, not additional goods or usable inventory.

The 4m × 4m footprint, +Z entrance, 4m selection collider, two worker slots,
construction cost/time, research and three cooking recipes are unchanged.
The original non-shadow-casting hearth light is moved up to the new mouth at
local (0, 1.35, 1.45). Its existing production-only activation is preserved.
There are no extra lights, particles, active-fire meshes or per-frame scripts.
Construction still shows scaffolding until completion; labels and progress remain.

## Rendering budget

| LOD | Triangles | Material surfaces | Distance |
|---|---:|---:|---|
| Near | 15,112 | 4 | 0–35m |
| Medium | 2,792 | 4 | 35–85m |
| Far | 676 | 4 | 85m+ |

Only one LOD renders, with 2m hysteresis and opaque transitions. Mesh/material
resources are shared across instances. Four materials: porous fired brick,
soot, rough iron and firewood. Three 512px PBR images provide brick colour,
normal and roughness, with mipmaps. Per-brick vertex tint and UV variation avoid
uniform tiles. All brick surface noise is baked offline, not evaluated in-game.

`tools/blender/oven_builder.py` generates `brick_oven.glb`, `brick_oven.blend`,
textures and metrics under its `--output` directory. It reuses the same primitive
kit as the workshops (`--kit` overrides its path). The source contains editable
collections for each LOD and packed images. Store it under `art_source/oven`,
which is excluded from Godot import with `.gdignore`; only the GLB under
`assets/buildings/oven` is used at runtime.

`tests/oven_asset_test.gd` checks geometry budgets, bounds, shared PBR materials,
mipmaps and that only the improved Workshop has the new flue at every LOD.
`tests/oven_render_test.gd` checks actual rendered LOD switching, placement,
worker access, construction, rotations and the existing hearth light, with
close/inside/side/far previews. Reviews use disposable test buildings and Balanced
09:00 daylight; no player save or graphics preference is modified.
