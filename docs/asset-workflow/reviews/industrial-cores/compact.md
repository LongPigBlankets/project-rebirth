# Industrial core studies

[Open the comparison gallery](compact.html) and choose **With attachments** to see four installed modules around any of the five proposed buildings. The two independent reviews for each plant are linked below each comparison. Read the final rechecks for the state of the saved models.

| Core | Selection | Height | Recessed panes | Model |
|---|---|---:|---:|---|
| Polymer Works | [Approved stepped tank bank](../production-module-pass/polymer-works/stepped-core.png) | 17.57 m | 104 | [Source](../../../../art_source/industrial_cores/polymer/polymer.blend) |
| Metal Refinery | [Left, electrorefining tankhouse](metals/concepts.png) | 12.10 m | 591 | [Source](../../../../art_source/industrial_cores/metals/metals.blend) |
| Petrochemical Plant | [Left, twin-stack cracking furnace](cracker/concepts.png) | 24.45 m | 189 | [Source](../../../../art_source/industrial_cores/cracker/cracker.blend) |
| Chemical Plant | [Left, jacketed batch reactors](chemical/concepts.png) | 15.04 m | 285 | [Source](../../../../art_source/industrial_cores/chemical/chemical.blend) |
| Petroleum Refinery | [Left, paired distillation columns](refinery/concepts.png) | 24.09 m | 228 | [Source](../../../../art_source/industrial_cores/refinery/refinery.blend) |

Each new concept sheet preserves both alternatives and has an accompanying prompt. The earlier [Polymer Works archive](../production-module-pass/polymer-works/brief.md) also includes the original and intermediate standalone and equipped designs.

## Footprint and status

The core uses 7 × 16 game tiles. Its local centre is 1 m north of the 50 × 50 m plot centre. That leaves 10 m in front, 8 m behind and 2 m along each outer edge when all four bays are occupied by 16 × 16 m modules. Each bay touches the host directly. The actual model bounds include the pipe flanges. The concrete pad is inset slightly.

These are editable visual studies. Each file contains one standalone core, named component meshes, four flange markers, four cameras and a review studio. The equipped images import existing near-detail game assets for comparison. No new runtime asset, automation, placement logic, internal pipe routing or recipe changes ship with these studies. The game still uses its existing pairwise connections. Future work includes routing through the host, larger bays for oversized modules, animation, level of detail meshes and playtesting. The metal refinery exposes its cell floor as a cutaway. The models simplify buried utilities and interior access. Fine dark seams remain on some cladding.

## Reproduction

Run from the worktree root with background Blender 5.2. Use one of `polymer`, `metals`, `cracker`, `chemical` or `refinery` as the final argument. The first command regenerates the source and four views, overwriting the corresponding study. Preserve any manual edits before rebuilding. The second reopens the saved file, validates it against the catalogue and renders a temporary equipped scene without saving it over the source.

```sh
blender -b --factory-startup -t 5 --python-exit-code 1 --python tools/blender/industrial_cores/build.py -- polymer
blender -b --factory-startup -t 5 --python-exit-code 1 --python tools/blender/industrial_cores/assemble.py -- polymer
```

The [scene builder](../../../../tools/blender/industrial_cores/build.py) checks mesh validity, extents and inset glazing. The [layout check](../../../../tools/blender/industrial_cores/assemble.py) inspects the saved flange rings and matches all 20 socket centres against module offsets and heights. The 17 available GLB port markers also match. The three process-column placements rely on supplemental catalogue positions. See each model's `checks.json` and `layout.json` for results. These tests do not simulate fluid flow or certify industrial safety.
