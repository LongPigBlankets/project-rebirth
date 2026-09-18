# Rudimentary kiln model

The existing `kiln` uses a small round updraft brick kiln, distinct from the
barrel-vault cooking oven and the still-unchanged furnace prototype.

## Art and source

- `assets/buildings/kiln/rudimentary_kiln.glb`: merged runtime mesh, three LODs.
- `art_source/kiln/rudimentary_kiln.blend`: editable brick courses, corbelled
  crown, hollow chimney, rain cap, loading plug/iron straps, recessed arched
  stoking tunnel, grate, ash apron, inspection bung, poker and fuel logs.
- `tools/blender/kiln_builder.py`: deterministic Blender builder using the
  shared Carbon and Capital `sprite_kit.py`; override its path with `--kit`.
- Source texture maps are packed. The source directory is ignored by Godot
  to avoid importing Blender source scenes, cameras or review lights.

Example rebuild (output directory may be anywhere writable):

```sh
Blender --background --factory-startup --python tools/blender/kiln_builder.py -- --output /private/tmp/rebirth-kiln --project "$PWD"
```

Copy the resulting GLB into the runtime asset directory and the `.blend` and
metrics JSON into the source directory. Godot reimports the GLB normally.

## Runtime budget

| LOD | Distance | Triangles | Surfaces |
| --- | --- | ---: | ---: |
| Near | 0–40m | 27,096 | 4 |
| Medium | 40–100m | 4,372 | 4 |
| Far | 100m onward | 1,896 | 4 |

Two-metre hysteresis at transitions avoids flickering between levels; opaque
LODs do not crossfade or draw simultaneously. Meshes and brick material are
shared between instances. The brick material reuses the oven's mipmapped
colour, normal and roughness maps, with anisotropic filtering and restrained
per-brick vertex colour variation. No additional texture set is allocated.

No additional lights, particles, shadows or per-frame model scripts. The
existing non-shadowed production hearth light is moved down to the new firing
mouth; it remains off when idle. The model fits the existing 6×6m footprint
and 4m-high selection collider. Construction scaffolding, rotation, two worker
slots, 15-brick cost and 48-hour construction duration remain unchanged.
Recipes, research and saves are unchanged.

## Verification

- `tests/kiln_asset_test.gd`: 48 checks for dimensions, triangle budgets,
  shared meshes/materials, opaque surfaces, LOD ranges and mipmapped PBR maps.
- `tests/kiln_render_test.gd`: 35 checks, including single-LOD draw counts at
  and around both transitions, four rotations, production light and scaffold
  completion. Captures front/rear and near/medium/far views in the game's
  Balanced daylight look without saving user preferences.
- `tests/kiln_recipe_test.gd`: 22 checks exercising brick firing, glass melting,
  scrap smelting and charcoal production through complete work cycles.

Rendered tests write previews to `/private/tmp/rebirth-kiln/` (create it first).
