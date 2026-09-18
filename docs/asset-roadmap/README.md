# Asset roadmap: assessment of animation, ladders, visual language, process, linear assets and dams

Assessment date: 2026-09-18. Basis: branch `codex/project-rebirth-prototype` at `7d524e2` plus the uncommitted work in the main checkout (`/Users/crisu/Project Rebirth`: four new builders, three new candidate specs, ~2,900 changed lines in seven builders and specs, two colour trials) and the gitignored staging area `.asset-image/` (batch brief, grade language, coordination log, ~40 built candidates, previews and ladder renders). Nothing in this folder changes game behaviour; it is a plan with file-level evidence.

## The six questions, answered in one line each

| # | Question | Verdict | Document |
| --- | --- | --- | --- |
| 1 | Every sprite animation-ready with 10–20 frames of process | Right architecture (pivot groups + poses from recipe progress), one worked example, no reusable driver or data format. Define a 16-phase + 4-state **phase sheet**, one generic pose driver, and a generated contact sheet. | [01-process-animation.md](01-process-animation.md) |
| 2 | Clear G1 → G4+ progression per ladder | Strong rules (drop-in contract, TL1–TL5, industry paint) that are not in git, not in the catalog and not tested. Add a ladder registry, catalog fields, a three-cue rule, a ladder sheet and a ladder test. | [02-grade-ladders.md](02-grade-ladders.md) |
| 3 | Colours, shapes, materials clear between assets | Three colour layers with three names, values in an ignored folder, no legibility measurement, 5× texture duplication. One token file for Blender and Godot, archetype per role, numeric legibility test, texture consolidation. | [03-visual-language.md](03-visual-language.md) |
| 4 | Standardised process and concept list for remaining assets | The process works but its record and half its inputs are outside git; promotion is manual; specs are unvalidated. Twelve-stage pipeline in git, spec v2, `asset-promote`, and a 213-rung backlog. | [04-production-standard.md](04-production-standard.md), [module-backlog.csv](module-backlog.csv) |
| 5 | Pipes, cables, conveyors, vehicles with variations | Shafts are the only connector family; vehicles are dictionaries drawn as boxes. Build one linear kit (1-tile pieces, mask-derived variants, one builder, one network model) and a vehicle contract. | [05-linear-assets-and-vehicles.md](05-linear-assets-and-vehicles.md) |
| 6 | Dams with river systems, water and height management | The dam asset exists; the world cannot support it (static water tiles, flat water plane, no flow graph, flattened banks, one-shot terrain mesh). Ship a visual-only dam now, then four staged simulation layers. | [06-dams-and-water.md](06-dams-and-water.md) |
| 7 | Materials, surfaces, lighting; rain, clouds and snow (follow-up) | Surfaces are plausible but static `StandardMaterial3D`; the terrain already has a wetness model that buildings lack; lighting has no weather state; the renderer forbids decals, projectors and SSR. Split identity channels from response channels, one shared surface shader with per-material response tokens and per-instance shelter state, weather presets built like the lighting looks, particles for precipitation. Five options compared. | [07-materials-lighting-weather.md](07-materials-lighting-weather.md) |
| 9 | Renderer alternatives, cinematic effects, GPU load with 20+ modules (follow-up) | Measured: Forward+ on Metal is 25–30 % faster than Compatibility on the M5 Pro with identical geometry; shadows submit 3× the visible primitives and the existing optimisations cut them 20×; modules are 3–17 % of primitives, so baking helps through surface merging, not triangle removal. Forward+ unlocks HDR glow, volumetric steam, SSR, soft shadows, SSIL. SDFGI and lightmaps: no; stronger SSAO: bounded trial; midtone LUT: yes with the legibility gate; strict material library: yes, ten not eight, plus a grunge atlas. | [09-renderer-and-gpu-load.md](09-renderer-and-gpu-load.md), [benchmarks/](benchmarks/README.md) |
| 8 | In/out ports and player-built walls and roofs (follow-up) | Direction is invisible on the model and pads only show for the selection; enclosures do not exist. A kit-generated port language (class band, male/female fitting, chevron, token colours), a Ports toggle, and spec fields now (`tall_elements`, `enclosable`, clearance) so generated roofs, cutaways, interior light and shelter work later. | [08-ports-and-enclosures.md](08-ports-and-enclosures.md) |

Templates for the proposed data: [templates/module-spec-v2.example.json](templates/module-spec-v2.example.json), [templates/phase-sheet-template.md](templates/phase-sheet-template.md), [templates/ladders.example.json](templates/ladders.example.json), [templates/style-tokens.example.json](templates/style-tokens.example.json).

## Terminology

The game is 3D (Godot 4.6, Blender-built GLB models with baked PBR textures, three LODs per model), so the 2D words in the questions map as follows: a **frame** is a keyed pose of a module's moving groups at a progress value; a **sprite sheet** is a rendered contact sheet of those poses plus the state frames; **animation-ready** means the model exports pivot-local moving groups and carries a phase table the game can sample from recipe progress; a **flipbook** (mesh swap, as the campfire does) is reserved for effects. Baked animation clips stay out of the pipeline on purpose.

## State of play in numbers

| Measure | Value |
| --- | --- |
| Building kinds in the catalog | 40 (28 with real models, 10 with placeholder geometry, plus bridge and crucible drawn procedurally) |
| Modules receiving progress-driven motion | 6 (casting, cooling, carbon source, process chamber lid, power rotors, ventilation crank); only casting has a staged sequence |
| Built candidate models in staging | 34 ids, up to 25 versions each; 21 specs committed, 13 more rungs specified only in the main checkout |
| Rungs in the design, total | 213 across 85 ladders; 140 not started |
| Textures under `assets/buildings/` | 242 PNGs, 46 unique (each GLB embeds its own copy of the shared maps); `assets/` 349 MB, `art_source/` 296 MB |
| Linear assets | 4 shaft kinds; no pipe, duct, chute, conveyor, rail or road; cable ruled invisible by the owner |
| Water model | one static tile set from `sin()`, one flat plane at −0.12 m, flow direction constant, hydro output ignores water |

## Cross-cutting fixes (do these first, they unblock every document)

1. **Commit the main checkout's work.** The committed branch has four dead candidate routes (burners, generators, lances, process chambers) because their builders and specs are uncommitted; the dam entries in `hydro.json` and the colour trials are also only there.
2. **Bring the record into git.** Move `BRIEF.md`, `BUILD.md`, `REVIEWER.md`, `GRADE-LANGUAGE.md`, `OWNER-FEEDBACK.md`, the decisions log and every `design.md` / `self-review.md` / `review-r*.md` from `.asset-image/batches/modules-1/` to `docs/asset-workflow/candidates/`. Renders stay ignored.
3. **Package the builder library** (`tools/blender/rebirth_kit/`) instead of the eight-sentinel `exec` chain, before adding phases, tokens or variants.
4. **One vocabulary for industry**: rename spec `category` to `industry`, derive `building_finish.INDUSTRY` from the catalog, and put every colour and material value in `data/catalog/style_tokens.json`.
5. **Texture consolidation**: 46 shared maps in `assets/shared/materials/`, GLBs exported without embedded images; rebuild the installed assets from their builders (all are reproducible).
6. **Spec v2 + validation + `asset-promote`** so a candidate moves into the game by one command with tests, and every spec is checked before Blender starts.

## First ten actions, in order

1. Commit the uncommitted builders, specs and kit changes (fix 1).
2. Move the batch documents and design records into `docs/asset-workflow/` (fix 2); add `grade-language.md` with the two paint trials listed as pending decisions.
3. Add `phase_state` to the building snapshot and the `animation` block to the spec schema; write `scripts/module_pose_model.gd`; port the casting mould's 12 poses to data with its tests green (doc 01 §1.5).
4. Add `--phases` and `--ladder` to `review_render.py` and `asset-preview`; extend `candidate_asset_test.gd` to sample every phase (doc 01 §1.8–1.9, doc 02 §2.6).
5. Add `data/catalog/ladders.json`, the `ladder/grade/tech_level/industry` catalog fields and `tests/ladder_test.gd` (doc 02 §2.4–2.5).
6. Write `style_tokens.json` from current values, point both consumers at it, then decide the paint trials with the numeric rules (doc 03 §3.3–3.4).
7. Package the builder library and add `validate_specs.py` and `asset-promote` (doc 04 §4.4).
8. Promote the P1 candidates (burners replacing the Heat Source, process chambers, compressors, generators, steam engine and turbine, hydro G2 after its forebay fix, rolling mills, drawing & extrusion, assembly, lances) and author their phase sheets.
9. Engine support for line pieces (1×1, no aprons, mask-derived visual, `LineNetwork`), proven on ducts, then pipes (doc 05 §5.9).
10. Dam stage 0: catalog entry, river-crossing placement, penstock port pairing with the turbine, flat dam-scale rate, honest inspector text (doc 06 §6.4).

## Evidence and method

- Read: the README, all 64 markdown documents, the nine catalog files, the committed and uncommitted candidate specs, the batch brief, build and reviewer protocols, grade language, owner feedback, the coordination log, the dam and turbine designs, the reflectivity and cabinet-grey reports.
- Scanned by four read-only code surveys: animation and process visuals (all `sync_*` sites, shaders, GLB node lists), terrain/river/water (generator, elevation, mesh, shaders, navigation, tests), logistics and networks (ports, shafts, exhaust, carts, schema), Blender tooling (36 modules, launchers, candidate kit, tests, texture duplication).
- Viewed: the reference gallery sheets (steam and power, retorts, forming), the dam and turbine preview sheet, and the ladder renders for burners, compressors, retorts, process chambers, rolling mills and hydro.
- Not done: no Blender builds, Godot runs or tests were executed for this assessment; line references are to the committed tree at `7d524e2` unless marked as main-checkout state. Staged renders were judged as images, not re-rendered.

## Decisions the owner has to make

Listed at the end of each document; the ones that block the most work: the dam head model and first width (doc 06 §6.6), the two paint trials (doc 03 §3.4), which sCO₂ design ships (doc 02 §2.8), whether the Heat Source is retired when burners promote (doc 02 §2.8), and whether a particle budget exists for stack plumes (doc 01 §1.5). From the follow-up: which weather option set to build (doc 07 §7.5 recommends the shared surface shader plus environment presets and particles), the port direction cue and the mechanical port colour (doc 08 §8.7), and the roof cutaway policy and height classes for enclosures (doc 08 §8.7).

## Follow-up pass (materials, lighting, weather, ports, enclosures)

Documents 07 and 08 extend the assessment with the material and surface inventory, the lighting setup, renderer limits verified against the Godot documentation (decals, light projectors, screen-space reflections and volumetric fog are unavailable under Compatibility; per-instance uniforms and GPU particles are available on 4.6), five weather-response options, the port readability language, and the enclosure design constraints that module specs must carry now. The style-token template gained a `weather` section and per-material `weather_response` fields.

Document 09 answers the renderer question with a measurement: `tests/module_load_bench.gd` places 24 completed modules and times three zoom levels under Compatibility, Forward+ and Mobile (raw results and a screenshot comparison in `benchmarks/`). It also reviews SDFGI and lightmaps, a stronger SSAO, a midtone-desaturating LUT and a strict material library. The renderer decision (Forward+ on Metal as the desktop default, gated on a Windows measurement and a lighting retune) is the largest open decision after this pass.
