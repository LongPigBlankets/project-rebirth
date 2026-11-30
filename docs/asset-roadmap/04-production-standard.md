# 4. A standardised production process and the concept list for the remaining modules

**Verdict.** A repeatable process exists and has produced roughly forty candidate models in four days: shared brief, design phase, adversarial design review, kit-based build, isolated game preview, candidate test, adversarial asset review, owner approval. Its weaknesses are durability and mechanisation, not method: the batch instructions, grade language, design records and reviews live in a gitignored folder; four candidate routes on the committed branch point at builders that only exist uncommitted; promotion into the game is a manual copy; specs are not validated; `tech_level` has no consumer; the builders bootstrap by `exec`-ing each other's source. This document fixes the process in the repository, adds the three review artefacts the other documents need (ladder sheet, phase sheet, legibility check), and lists every module the design intends, with status and priority, as the concept list.

## 4.1 The process as it exists

| Stage | Instruction | Tool or artefact | Where it lives | Durable in git? |
| --- | --- | --- | --- | --- |
| Brief and style | `docs/asset-workflow/README.md` (10 agent rules), `style.md`, `brief-template.md` | — | `docs/asset-workflow/` | yes |
| Batch brief, build and reviewer protocol | `BRIEF.md` (phase 1 design, hard rules, game conventions, owner lessons), `BUILD.md` (kit API, commands), `REVIEWER.md` (three lenses, severity, output) | — | `.asset-image/batches/modules-1/` | **no** (gitignored) |
| Visual technology levels | `GRADE-LANGUAGE.md` | — | `.asset-image/batches/modules-1/` | **no** |
| Owner feedback and decisions | `OWNER-FEEDBACK.md`, `COORDINATION.md` (51 KB decisions log), `design_summary.md` | — | `.asset-image/batches/modules-1/` | **no** |
| Spec | `tools/candidates/<family>.json` (id, footprint, height, budget, ports with heights, moving groups, lineup, tech_level, category, notes) | `register_candidates()` in `tools/asset-build:51-76` | `tools/candidates/` | yes (3 families uncommitted) |
| Design | `design.md` per asset (role and contract, real type and era, sources, layout table, mechanism, materials, LOD plan, self-checks, open questions) | — | `.asset-image/batches/modules-1/<id>/` | **no** |
| Build | family builder + `candidate_kit.py`; `export_candidate()` refuses to export unless markers, bounds, pivots and budgets hold | `./tools/asset-build <id> --output <new dir> --execute` | `tools/blender/` | yes (4 builders uncommitted) |
| Blender review | three-quarter and orthographic views, `--show-ports`, several `--glb` side by side | `tools/blender/review_render.py` | renders in `.asset-image/` | tool yes, renders no |
| Game preview | isolated APFS clone, stand-in placement, sw/ne/strategy/lineup captures, `review-sheet.png`, `preview-report.json` | `./tools/asset-preview <id> --staging <dir> --execute` | `tools/asset-preview`, `tests/asset_preview_capture.gd` | yes |
| Candidate test | ports in four rotations, LOD budgets (+20 %), opaque mipmapped materials, bounds, moving groups | `tests/candidate_asset_test.gd` | `tests/` | yes |
| Adversarial review | `review-rN.md`, `design-review.md`, `self-review.md` | `docs/asset-workflow/review-template.md` | `.asset-image/batches/modules-1/<id>/` | **no** |
| Promotion | catalog entry, factory registration, port copy, file install, `--import`, asset tests, per-asset doc | manual | `data/catalog/`, `assets/`, `art_source/`, `docs/<asset>.md` | yes |
| Reference gallery | 21 installed kinds × sw/ne/strategy | `tests/asset_preview_capture.gd` | `.asset-image/batches/modules-1/reference-gallery/` | **no** |

## 4.2 Gaps

1. **The record is outside git.** Every design, review, the grade language, the owner's rulings and the decisions log are in `.asset-image/`, which `.gitignore` excludes. A fresh clone cannot reproduce why any candidate looks the way it does, and `candidate_kit.py:55` and `docs/retort-ladder-assets.md` cite files a clone does not have.
2. **Dead routes on the committed branch.** `tools/candidates/burners.json` names `burner_builder.py`; that file, `generator_family_builder.py`, `lance_builder.py`, `process_chamber_family_builder.py` and the specs `generators.json`, `lances.json`, `process_chambers.json` exist only as uncommitted files in the main checkout, along with ~2,900 changed lines in seven other builders and specs. `./tools/asset-build burner_g1` fails on the committed tree.
3. **Promotion is manual** and undocumented per family: `install_dir`/`source_dir` are in every spec and in `INSTALLS`, but nothing copies, registers the catalog entry, updates `building_finish.INDUSTRY`, adds the factory route or writes the per-asset doc. `forming.json` and `shops.json` install into `assets/buildings/metalworks`, which does not exist.
4. **Specs are unvalidated.** No schema; `category` vs `industry` vs `paint_industry` name one concept; `tech_level` is read by nothing; `ladder` is free text; budgets drift per family by hand.
5. **The builder library is an `exec` chain** with eight sentinel strings across twenty files (`steel_builder.py` → `heat_pilot_builder.py` → … → `candidate_kit.py`); renaming `BUILD=` or `report=` silently breaks descendants (`docs/asset-workflow/blender.md:62` already flags this).
6. **Review artefacts stop at the rest pose.** No ladder sheet by default, no phase sheet, no legibility measurement; candidates are photographed through `configure()` so moving groups are never posed.
7. **Test placement is inconsistent**: candidate checks in `tests/candidate_asset_test.gd`, installed checks in 18 `tests/*_asset_test.gd` files with per-kind literals, launcher tests in `tools/test_*.py`; nothing runs the installed assets through the candidate contract after promotion.

## 4.3 The standard pipeline (proposed)

Twelve stages, each with an input, an output, a gate and a home in git. Stages 1–4 and 9–12 are new or changed; 5–8 are the current tools with the additions from documents 01–03.

| # | Stage | Input | Output (artefact) | Gate | Tool / location |
| --- | --- | --- | --- | --- | --- |
| 1 | Ladder entry | design doc ladder | entry in `data/catalog/ladders.json` (contract, anchor, tall element, rungs, TLs) | owner agrees the contract | `templates/ladders.example.json` |
| 2 | Spec v2 | ladder entry | `tools/candidates/<family>.json` entry with `ladder`, `grade`, `tech_level`, `industry`, ports, budget, `animation`, `variants`/`vehicle` where relevant | `tools/validate_specs.py` passes (schema, height tiers, contract equality with the ladder, TL rules from `style_tokens.json`) | `templates/module-spec-v2.example.json` |
| 3 | Design | spec + `brief.md` | `docs/asset-workflow/candidates/<id>/design.md` incl. the phase table (`templates/phase-sheet-template.md`) | adversarial design review `design-review.md`: no critical findings | reviewer protocol |
| 4 | Build | design | staged `.glb`, `.blend`, `_metrics.json` (with `animation` and hero/tall-element metrics), `build-report.json` | `export_candidate` asserts (markers, bounds at every phase, budgets, TL material rules) | `./tools/asset-build` |
| 5 | Blender review | staged build | `renders-vN/` three-quarter, orthographic, `--show-ports`, `--ladder`, `--phases` | author inspects; open-ends check clean | `review_render.py` |
| 6 | Game preview | staged build | `preview-vN/`: `review-sheet.png` (sw/ne/strategy/lineup), `ladder-sheet.png`, `phase-sheet.png`, `preview-report.json` | `candidate_asset_test` + phase sampling + ladder test pass; legibility test passes | `./tools/asset-preview` |
| 7 | Self-review | previews | `self-review.md` (review template) | complete | template |
| 8 | Adversarial review | previews + design | `review-rN.md`, ≤ 3 rounds | `ready for owner review` | reviewer protocol |
| 9 | Owner approval | review sheet, ladder sheet, phase sheet | decision recorded in `docs/asset-workflow/candidates/<id>/decision.md` | owner | — |
| 10 | Promote | approved build | catalog entry (+ animation block), ladder rung marked installed, factory route, files installed, `--import`, per-asset doc generated from the design | `tools/asset-promote <id> --from <build>` runs asset, ladder, legibility and integration tests | new script |
| 11 | Regression | installed asset | installed assets re-run through the candidate contract (`tests/installed_asset_contract_test.gd`) | green | `tests/` |
| 12 | Record | everything | `docs/<asset>.md` short entry linking the candidate folder; `COORDINATION` becomes `docs/asset-workflow/candidates/LOG.md` | committed | git |

Rules carried over unchanged from the batch brief: one asset per Blender run; new output folder every time; never write into `assets/` or `art_source/` from a build; no image generation without approval; footprint, ports and budgets are the coordinator's contract; the mechanism must work; process-equipment legibility is judged from the game's sw/ne/strategy captures; three connection forms plus heat; no visible electricity; no roofs except workshop, housing and storage; red is rare; ladders start with brick; rungs keep a drop-in contract unless the spec says otherwise.

## 4.4 Mechanisation

- **`tools/validate_specs.py`**: JSON schema for spec v2; checks port heights against the tier table, contract equality with `ladders.json`, `tech_level` against `style_tokens.tech_levels` (materials and accents a builder may use), budget monotonicity along a ladder, and that every `builder` file exists. Run by `asset-build` before launching Blender and by CI.
- **`tools/asset-promote`**: the inverse of `asset-preview`'s install step, applied to the live tree with a backup: copies the GLB and source, writes the catalog entry from the spec (ports, animation, ladder, grade, tech_level, industry), registers the factory route, runs `--import`, runs the route's tests and the ladder and legibility tests, and generates `docs/<id>.md` from `design.md`. Refuses if the working tree is dirty outside the target paths.
- **`tools/blender/rebirth_kit/`**: a real package (`primitives.py` from `steel_builder.py:1-104`, `bake.py` from `heat_pilot_builder.py:13-68`, `parts.py`, `export.py`, `tokens.py`) replacing the `exec` chain; builders `import rebirth_kit`. Do this before adding phases, variants or tokens, otherwise every addition is threaded through eight sentinels.
- **Review tools**: `review_render.py --ladder`, `--phases`; `asset-preview --ladder`, `--phases`; both write beside the existing sheets.

## 4.5 Repository layout for the durable record

```text
docs/asset-workflow/
  README.md, blender.md, style.md, brief-template.md, review-template.md   (existing)
  grade-language.md              ← GRADE-LANGUAGE.md, with the paint trials recorded
  candidates/
    BRIEF.md, BUILD.md, REVIEWER.md, OWNER-FEEDBACK.md, LOG.md   ← from .asset-image/batches/modules-1/
    <id>/design.md, design-review.md, self-review.md, review-r1.md, decision.md
docs/asset-roadmap/              (this assessment; templates; backlog)
tools/candidates/<family>.json   (spec v2)
data/catalog/ladders.json, style_tokens.json
.asset-image/                    (builds, renders, previews only; stays ignored)
```

Renders and previews stay out of git (they are megabytes per version); everything textual moves in.

## 4.6 Concept list: every module the design intends

The full list is `module-backlog.csv` in this folder (one row per rung; columns: family, ladder, grade, rung, building id, tech level, industry, status, footprint, contract anchor, moving groups, priority, notes). It merges `docs/design/buildings-and-modules.md` §3–4, the vehicle and linear ladders from the goods catalogue, the installed catalog, the committed and uncommitted candidate specs, and the staged builds.

Totals: **213 rungs across 85 ladders**: 28 installed with real assets, 10 installed as placeholder geometry, 17 built candidates on the committed branch, 18 built candidates whose builder or spec is uncommitted, 140 not started.

| Family | Rows | Installed | Placeholder | Candidate built | Built, uncommitted | Not started |
| --- | --- | --- | --- | --- | --- | --- |
| thermal | 24 | 11 | 0 | 0 | 7 | 6 |
| separation | 30 | 2 | 0 | 0 | 0 | 28 |
| chemical | 7 | 1 | 0 | 0 | 2 | 4 |
| mechanical | 37 | 9 | 0 | 11 | 3 | 14 |
| water | 2 | 0 | 0 | 0 | 1 | 1 |
| linear | 14 | 0 | 0 | 0 | 0 | 14 |
| forming | 38 | 2 | 0 | 6 | 5 | 25 |
| buildings | 47 | 3 | 7 | 0 | 0 | 37 |
| vehicles | 13 | 0 | 2 | 0 | 0 | 11 |
| characters | 1 | 0 | 1 | 0 | 0 | 0 |

Priorities: **P1** finish and promote what is built or half-animated (closes the current batch); **P2** the next gates in progression and the animation retrofit of installed modules; **P3** the next ladders and the linear kit's later classes; **P4** the long tail (defence, farms, cleanroom, most vehicles). Counts: P1 35, P2 29, P3 71, P4 78.

### P1 — promote the batch and make it move (35 rungs)

| Ladder | G | Rung | Building id | TL | Industry | Status | Groups / notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Burner | 1 | Firebox / grate | `burner_g1` | 2 | metallurgy | candidate-built-uncommitted | none; Builder only in main checkout; replaces Heat Source; decide air_in side (G1 south vs G2-G4 north) |
| Burner | 2 | Forced draught | `burner_g2` | 3 | metallurgy | candidate-built-uncommitted | none; Octagonal chamber |
| Burner | 3 | Recuperative | `burner_g3` | 4 | metallurgy | candidate-built-uncommitted | none; Stainless + accents |
| Burner | 4 | Oxy-fuel | `burner_g4` | 5 | metallurgy | candidate-built-uncommitted | none |
| Heat Source (legacy) | 1 | Octagonal soot vault | `heat_source` | 2 | metallurgy | installed | none; Retire or map to Burner G1 once burners promote |
| Process Chamber | 1 | Steel-shell refractory vessel | `process_chamber` | 2 | metallurgy | installed | ChamberLid; ChamberHot; Binary pose today; give it tilting-vessel phases or keep lid-only |
| Process Chamber | 2 | Tilting open hearth | `process_chamber_g2` | 3 | metallurgy | candidate-built-uncommitted | Tilt; PourStream; Animation-ready groups exported; phases not authored |
| Process Chamber | 3 | Top-blown converter | `process_chamber_g3` | 4 | metallurgy | candidate-built-uncommitted | Tilt; PourStream |
| Process Chamber | 4 | Sealed AOD converter | `process_chamber_g4` | 5 | metallurgy | candidate-built-uncommitted | Tilt; CoverLift; PourStream; Surfaces 20 |
| Carbon Source | 1 | Grinder + screw feeder | `carbon_feeder` | 2 | metallurgy | installed | CarbonLoaderCrank; CarbonGrinderCrank; CarbonMillPinion; Port existing crank logic to phase keys |
| Injection Lance | 1 | Injection lance | `injection_lance` | 3 | metallurgy | candidate-built-uncommitted | none; Add LanceRam group + flare flipbook |
| Injection Lance | 2 | Electric injection lance | `electric_injection_lance` | 4 | metallurgy | candidate-built-uncommitted | none; Arc flipbook |
| Compressor | 1 | Brick blowing engine | `compressor_g1` | 2 | power | candidate-built | none; Static; add Flywheel/Crosshead loops |
| Compressor | 2 | Electric piston | `compressor_g2` | 3 | power | candidate-built | none; contract_delta vs G1 (shaft to electricity) |
| Compressor | 3 | Multistage centrifugal | `compressor_g3` | 4 | power | candidate-built | none |
| Compressor | 4 | Hyper / hermetic | `compressor_g4` | 5 | power | candidate-built | none |
| Cooling | 1 | Spray cooling conveyor | `cooling` | 2 | metallurgy | installed | CoolingBar; CoolingCrank; PumpCrank; PumpPiston; PumpLink; CoolingSpray; IncomingBar; Continuous lerp today; express as keys |
| Casting Mould | 1 | Three moulds + press + crane | `casting_mould` | 2 | metallurgy | installed | 14 groups (PressCarriage; PressRam; CraneYaw; CraneTrolley; CraneChain; CraneGrab; Stopper0-2; CastingFill; CastingStream; CastingBath; CastingBar; OutputBar); Reference 12-pose sequence; port to data |
| Hydro | 1 | Undershot water wheel | `water_wheel` | 2 | power | installed | WheelRotor; DriveRotor (+ froth shader); Reference loop + effect |
| Hydro | 2 | Francis flume turbine | `hydro_turbine` | 3 | power | candidate-built | DriveRotor; TurbineRotor; Timber forebay contradicts TL3 / ladders-start-with-brick |
| Steam | 1 | Steam engine | `steam_engine` | 2 | power | candidate-built | DriveRotor; PistonSlider; PistonRod; EccentricRod; ValveSlider; GovernorSpindle; Crank relations documented; needs power_model lines |
| Steam | 2 | Geared condensing turbine | `steam_turbine` | 3 | power | candidate-built | DriveRotor; PinionRotor; GovernorSpindle |
| Generator | 2 | Dynamo (DC) | `generator_g2` | 3 | power | candidate-built-uncommitted | DriveRotor; DriveRotorNorth; InputShaft |
| Generator | 3 | Alternator (AC) | `generator_g3` | 4 | power | candidate-built-uncommitted | DriveRotor; InputShaft |
| Generator | 4 | Hydrogen-cooled turbogenerator | `generator_g4` | 5 | power | candidate-built-uncommitted | DriveRotor; contract_delta (2.4 m input) |
| Rolling Mill | 1 | Three-high bar mill | `rolling_mill` | 2 | manufacturing | candidate-built | InputRotor; BullGear; WestTable; EastTable; HotStock |
| Rolling Mill | 2 | Two-high reversing | `rolling_mill_g2` | 3 | manufacturing | candidate-built | Manipulator; ExitManipulator; CraneJib; ShearBlade |
| Rolling Mill | 3 | Four-high Steckel | `rolling_mill_g3` | 5 | manufacturing | candidate-built | EntryReel; ExitReel; Downcoiler |
| Drawing & Extrusion | 1 | Multi-block drawing + press | `drawing_extrusion` | 2 | manufacturing | candidate-built | InputRotor; BlockRotor; SwiftRotor; PressRam; AccumulatorLoad |
| Drawing & Extrusion | 2 | Continuous drawing + hydraulic press | `drawing_extrusion_g2` | 4 | manufacturing | candidate-built | PressRam; Puller |
| Drawing & Extrusion | 3 | Modern line with robot loader | `drawing_extrusion_g3` | 5 | manufacturing | candidate-built | PressRam; Puller; BilletLoader |
| Assembly | 1 | Brick bench shop | `assembly_g1` | 2 | manufacturing | candidate-built-uncommitted | none; Baked burgundy ignores runtime paint |
| Assembly | 2 | Fitting shop with electric crane | `assembly_g2` | 3 | manufacturing | candidate-built-uncommitted | none (crane proposed) |
| Assembly | 3 | Production line with robots + office deck | `assembly_g3` | 4 | manufacturing | candidate-built-uncommitted | none (robots proposed) |
| Assembly | 4 | Clean / precision cell | `assembly_g4` | 5 | manufacturing | candidate-built-uncommitted | none |

### P2 — next gates, animation retrofit, first linear classes, dam stage 0 (29 rungs)

| Ladder | G | Rung | Building id | TL | Industry | Status | Groups / notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Furnace | 1 | Basic blast furnace | `furnace` | 2 | metallurgy | installed | none (LiftAxis markers only); Add Lift/Bell/Tap groups + batch-furnace phases |
| Furnace | 2 | Electric arc furnace | — | 4 | metallurgy | not-started | Tilt/RoofSwing/Electrodes; First metallurgy gate after burners |
| Retort | 1 | Copper alembic | `retort` | 2 | chemistry | installed | none; No recipes yet; add Hatch group + vessel phases |
| Retort | 2 | Brick bench | `brick_retort` | 2 | chemistry | installed | none; Add Lid groups |
| Retort | 3 | Electric inert vessel | `alloy_retort` | 5 | chemistry | installed | none; contract_delta (3 extra inputs) |
| Boiler | 1 | Internally fired shell | `boiler` | 2 | power | installed | none; Near-black value fails legibility; add FireDoor + gauge needles |
| Kiln | 1 | Rudimentary updraft kiln | `kiln` | 2 | civic | installed | none; Add Door + Plug groups + batch-furnace phases |
| Oven | 1 | Brick barrel vault | `oven` | 2 | civic | installed | none; Add Door + Peel groups |
| Coking Furnace | 1 | Brick coking ovens | `coking_furnace` | 2 | power | installed | none; Add Lids group |
| Condenser | 1 | Pipe-rack condenser | `condenser` | 2 | chemistry | installed | none; Silver reads TL5; repaint to painted steel + chemistry band |
| Coolant Valve | 1 | Grey tank + hand valve | `coolant_valve` | 2 | chemistry | installed | none; Repaint; Handwheel group |
| Ventilation | 1 | Salvaged blower | `rudimentary_ventilation` | 2 | metallurgy | installed | VentilationCrank; VentilationPinion; VentilationCoupling; MountedEngine; Move crank off wall-clock onto airflow phase accumulator |
| Water Pump | 1 | Wooden hand pump | `pump` | 1 | civic | installed | none; Add Lever group + hand-worked phases |
| Hydro | 3 | Pipe-fed Kaplan | `kaplan_turbine` | 4 | power | owner-review | KaplanRotor; preserves G1/G2 footprint and shaft port; new pipes need upgrade preflight |
| Mountain Dam | 1 | Arch + Pelton draft | `dam_4x2`, `hsw_turbine` | 4 | power | draft | Single G1 up to 80m; existing small geometry remains a study. River modular dams are a separate G1–G3 brief. |
| Steam | 3 | Supercritical turbine | `supercritical_turbine` | 5 | power | candidate-built | DriveRotor; 2.4 m coupling = turbogenerator contract |
| sCO2 turbine (own building) | 1 | Radial cartridge skid | `supercritical_co2_turbine` | 5 | power | candidate-built | DriveRotor + OutputRotor; owner-selected authoritative sCO2 design 2026-09-26 |
| sCO2 turbine (own building) | 1 | Radial cartridge skid (owner draft) | `supercritical_co2_turbine` | 5 | power | candidate-built | DriveRotor; OutputRotor |
| Pipe | 1 | Pipe (steam; water; hot water; CO2; CO; waste water) | — | 2 | power | not-started | none; Linear kit (doc 05) |
| Pipe | 2 | Reinforced pipe (all other fluids) | — | 4 | chemistry | not-started | none |
| Duct | 1 | Air / exhaust duct | — | 2 | metallurgy | not-started | none; First linear class: replaces one-hop exhaust lookup |
| Chute | 1 | Bulk / carbon chute | — | 2 | metallurgy | not-started | none |
| Conveyor | 1 | Canvas belt (1x) | — | 2 | manufacturing | not-started | Belt (shader phase) |
| Machine Works (building) | 1 | Roofless timber machine shop | `machine_works` | 2 | manufacturing | candidate-built-uncommitted | none |
| Workshop | 1 | Rudimentary workshop | `workshop` | 1 | manufacturing | installed | none; Add Grinder group; rename to ladder pattern |
| Workshop | 2 | Workshop | `advanced_workshop` | 2 | manufacturing | installed | none (static hot grate) |
| Digsite | 1 | Timber excavation station | `digsite` | 1 | civic | installed | none; Add Windlass group + hand-worked phases |
| Cart | 1 | Motorised cart (recovered) | — | 2 | civic | installed | Wheel_FL/FR/RL/RR; Cargo_*; Frontier cart model with driver seat and cargo markers |
| Truck | 2 | Pickup truck (+ wreck variant) | — | 3 | civic | installed-placeholder | Wheel_*; Cargo_*; Wreck; pickup_view.gd placeholder |

P3 and P4 rows are in the CSV. Two entries there deserve an early decision because they block others: **Gas Storage G1 (gasholder)**, which the gas works cluster needs before the retort ladder can process anything, and **Furnace G2 (electric arc furnace)**, the first metallurgy rung that consumes electricity and therefore the first real customer for the generator ladder.

## 4.7 Order of work

1. Commit the main checkout's uncommitted builders and specs (this makes the committed branch buildable again).
2. Move the batch documents and every `design.md`, `self-review.md` and `review-r*.md` into `docs/asset-workflow/candidates/`; add `grade-language.md`.
3. Package the builder library; add `validate_specs.py` and spec v2 fields; add `ladders.json` and `style_tokens.json` from current values.
4. Add the three review artefacts to the tools (ladder, phases, legibility).
5. Write `asset-promote`; promote the P1 candidates in this order: burners (retire Heat Source), process chambers, compressors, generators, steam engine and turbine, hydro G2, rolling mills, drawing & extrusion, assembly, lances.
6. Author phase sheets for the installed process modules (P1 and P2 installed rows) and the promoted candidates.
7. Start P2 not-started items: Furnace G2, duct and pipe classes, dam stage 0.
