# Module candidate batch 1: shared brief

Read this whole file before starting. Your own prompt names the assets you own.

## Goal

Produce game-ready candidate 3D assets for new Project Rebirth modules: a reproducible Blender builder, staged GLB + .blend + metrics, review renders, and a short self-review. The owner reviews everything at the end, before anything is added to the game.

Assets in this batch (ladders from `design_summary.md` in this folder, the owner's design document):

| Family | Assets | Builder | Spec |
|---|---|---|---|
| retorts | `brick_retort`, `alloy_retort` (Copper Retort already exists) | `tools/blender/retort_family_builder.py` | `tools/candidates/retorts.json` |
| steam_engine | `steam_engine` | `tools/blender/steam_engine_builder.py` | `tools/candidates/steam_engine.json` |
| turbines | `steam_turbine`, `supercritical_turbine` | `tools/blender/turbine_builder.py` | `tools/candidates/turbines.json` |
| shops | `machine_works`, `assembly_hall` | `tools/blender/shop_builder.py` | `tools/candidates/shops.json` |
| forming | `rolling_mill`, `drawing_extrusion` | `tools/blender/forming_builder.py` | `tools/candidates/forming.json` |

## Hard rules

- Repository: `/Users/crisu/Project Rebirth`. Only create or edit: your family's builder, your family's spec (only `moving_groups`, `notes`, and `lineup`; see below), and files under `.asset-image/batches/modules-1/<asset_id>/` for your assets. Scratch work goes there too.
- Do NOT edit game code or data (`scripts/`, `scenes/`, `data/`, `shaders/`), shared tooling (`tools/asset-build`, `tools/asset-preview`, `tests/`, `tools/blender/candidate_kit.py`, `tools/blender/review_render.py`), other families' files, or docs. If tooling blocks you, stop and report exactly what you need.
- Never delete, rename or replace code, specs or files you did not write in this batch, even if it looks unfinished or unused: other sessions work in this worktree. Leave it in place and report it.
- Do NOT copy anything into the live `assets/` or `art_source/` folders, do NOT commit, and do NOT run `git` commands that change state.
- Footprint, ports (ids, offsets, directions, kinds, classes, heights) and budgets in the spec are the game contract set by the coordinator. If the design genuinely cannot work within them, propose the change with reasons in your report instead of editing them.
- No image-generation requests (`tools/asset-image`) in this batch. Blender runs only in background mode through the provided launchers.
- Keep geometry lean. Efficiency is a core objective of this batch: shared parts, tight triangle budgets, no new textures unless unavoidable, and every ladder step must show a physically credible efficiency gain over the previous one.

## Game conventions (verified in the codebase)

- Godot metres, Y up, +X east, +Z south. One tile is 2 m. A footprint `[w, h]` in tiles is centred on the model origin; ground at Y = 0. Example: `[4, 3]` spans X −4..4 m and Z −3..3 m.
- Ports: a `Port_<id>` empty sits exactly on the footprint edge, at the middle of the edge tile given by `offset` (unrotated), at the port's height. Tile `[i, j]` centre is `x = (i + 0.5)·2 − w`, `z = (j + 0.5)·2 − h`; the marker is that centre moved 1 m in the port's direction. Connections only form between facing ports on touching edge tiles with the same class and the same height (±2 cm).
- Heights already used by existing modules: mechanical 1.05; electricity 1.05; gas 0.45 (Retort → Condenser); coolant liquid 0.65 (Coolant Valve ↔ Condenser); boiler water in 1.05; steam 3.08 (Boiler steam out is a raised header); exhaust 3.2; air 1.05; heat 1.05; bulk 0.8 or 1.3; molten steel, hot cast steel and palletized 0.8; carbon 1.2.
- Shaft speeds (batch standard, set by the coordinator): the low-speed shaft network runs at a nominal **120 rpm** at the 1.05 m couplings, as a Victorian line shaft would. Prime movers gear to it (a steam engine drives it directly; a turbine needs reduction gearing, double reduction from typical turbine speeds) and consumers gear from it (line shafts, countershafts, roll and drum speeds). The Supercritical Turbine's 2.4 m high-speed coupling is **3000 rpm** for a future Turbogenerator. The game's spin animation is abstract, so these numbers set credible gear sizes and ratios, not animation rates.
- LODs: three meshes per model with suffixes `_near`, `_medium`, `_far`, strictly decreasing triangles, within the spec budget. Moving parts are separate pivot-local groups (see `docs/asset-workflow/examples/generator.md` and `tools/blender/shaft_builder.py`); everything static is merged into the family's static group.
- Materials follow the family's factory so the game binds the shared texture maps: `power` (Power_Iron, Power_Brick, Power_Stone, Power_Blue, Power_Timber bound; see `scripts/power_factory.gd`), `retort` (Retort_Brick, Retort_Stone, Retort_Fittings bound; `scripts/retort_factory.gd`), `workshop` (Workshop_Timber bound; `scripts/workshop_factory.gd`). The kit renames the helper materials for you.
- Timber must read as timber in game, not rusted iron. The factory sets the in-game wood tint (`Power_Timber` in `scripts/power_factory.gd`, brightened 2026-09-16 at the owner's request). Do not darken wood with vertex weathering or a red-brown base colour, and check it in the game captures against the iron beside it.
- Opaque materials only, except the kit's `glass` for guard and window panes; `Weathering` vertex colour for variation; no lights, particles or runtime scripts in the model.
- Style: `docs/asset-workflow/style.md`. Playbook: `docs/asset-workflow/blender.md`. Review format: `docs/asset-workflow/review-template.md`.

## Engineering realism

- Research the real machine from credible engineering, historical or manufacturer sources and cite them (URLs or book titles). Pick one coherent real-world type and era for each ladder step, then scale it to the footprint and write down every simplification.
- The mechanism must work: rods meet pins at every phase, shafts run through bearings, gears mesh on parallel or intersecting axes as appropriate, pipes connect at both ends with credible bends, drains, valves and supports, pressure parts look like pressure parts, hot parts are insulated or refractory where they would be, and humans can reach controls (handwheels about 1.0–1.5 m, platforms with ladders and rails above 2 m).
- Process-equipment legibility (owner standard, see `OWNER-FEEDBACK.md`): for any vessel or process module the player must be able to SEE heads suited to the duty, insulation or refractory on hot surfaces, supports that allow thermal expansion, separated feed / product / waste paths, relief devices, instrumentation, and the heat source with its flue. Detail that exists only in the design document does not count; judge it from the game's sw/ne/strategy captures.
- Separate circuits stay separate (fuel, flue gas, product gas, steam, exhaust steam, condensate, cooling water, lubricating oil).
- Mechanisms learned the hard way in this project: a crank needs a real throw with an offset pin (never a rod clamped round a straight shaft); a beam engine's beam rocks at right angles to its crankshaft; a turbine's high-speed rotor cannot drive a low-speed line shaft without reduction gearing.

## Existing assets to study for consistency

The adversarial reviewer will compare your asset with these. Study them before designing: proportions, detail density, bevels, material palette, brick courses, bolt and handwheel sizes, pipe radii, how far detail drops per LOD.

- Builders: `tools/blender/retort_builder.py`, `condenser_builder.py`, `boiler_internal_builder.py`, `shaft_builder.py`, `power_builder.py` (`waterwheel`), `magnetic_generator_builder.py`, `workshop_builder.py`, `casting_builder.py`, `steel_builder.py` (helper `Build` class), `exhaust_builder.py`.
- Docs: `docs/copper-retort-asset.md`, `docs/condenser-coolant-modules.md`, `docs/boiler-asset.md`, `docs/early-power-buildings.md`, `docs/steelworks-assets.md`, `docs/asset-workflow/examples/*.md`.
- Existing in-game renders (Godot): `/private/tmp/rebirth-retort/`, `/private/tmp/rebirth-retort-game/`, `/private/tmp/rebirth-condenser/`, `/private/tmp/rebirth-condenser-game/`, `/private/tmp/rebirth-boiler/`, `/private/tmp/rebirth-shafts/`, `/private/tmp/rebirth-water-wheel/`, `/private/tmp/rebirth-generator-robustness/`, `/private/tmp/rebirth-power/`, `/private/tmp/rebirth-steel/`, `/private/tmp/rebirth-blast-furnace/`, `/private/tmp/rebirth-chimneys/`, `/private/tmp/rebirth-workshops/`, `/private/tmp/rebirth-workshop-revision/`, `/private/tmp/rebirth-kiln/`. A uniform reference gallery will be added at `.asset-image/batches/modules-1/reference-gallery/`.

## Phase 1: design (do this first, then stop and report)

Write `.asset-image/batches/modules-1/<asset_id>/design.md` for each asset you own:

1. Gameplay role and contract: what it does in its ladder, the spec's ports and why their placement works, worker access side.
2. Real-world type, era and why it is the right step after the previous rung; the efficiency gain in physical terms.
3. Sources consulted.
4. Layout in Godot metres: a plan table of every major component with position, size and orientation, plus an ASCII top view marking north, ports and footprint edges. Include a side elevation for anything with height.
5. Mechanism and circuits: moving parts and pivots (with the kinematic relation), and every fluid path from port to port.
6. Materials: which family material each component uses; any new material and why.
7. LOD plan: what is dropped or simplified at medium and far, with a triangle estimate per LOD against the budget.
8. Builder self-checks you will assert (bounds, port markers, clearances, kinematics).
9. Simplifications and open questions for the owner.

Keep each design under about 250 lines. Do not write builder code in phase 1. Your final message should list the design files and the three biggest risks.

## Phase 2: build (instructions arrive after the design review)

You will get the kit API (`tools/blender/candidate_kit.py`), the launcher commands (`./tools/asset-build <asset_id>`, `./tools/asset-preview <asset_id>`, `tools/blender/review_render.py`) and the reviewer's design findings.

## Owner lessons so far (read before designing)
- **Connection forms (owner rule 2026-09-17), three kinds plus heat:**
  - **Pipes** for liquids and gases (water, coolant, acids, oil, fuel gas, oxygen, argon, steam, compressed air).
  - **Conveyors** (belt or roller) for solid objects (plates, bars, billets, coils, parts, crates).
  - **Chutes** for loose bulk (dust, powders, grains, nuggets, ore, coal, coke, lime).
  - **Heat** keeps the large square refractory outlet/inlet.
  - Rulings: Pure Carbon (powdered carbon) is a **chute**, not a pneumatic pipe. Drawing & Extrusion stock arrives **cold on a conveyor** and is heated inside. sCO2 turbines take pre-heated **sCO2 by pipe**, with no heat inlet.
  - **Electricity is never a visible connection.** Do not add electricity ports, cable risers to the edge or proposed `electricity_in` ports; power will come later via underground runs or poles.
- **No building roofs (owner rule 2026-09-17).** Only the Workshop, housing and storage have roofs. Every other module is open to the sky: no sheet roofs, rafters or wall-and-roof sheds, because modular industry walls and roofs come later as separate pieces. Equipment keeps its own tops (a furnace crown, a cabinet top, a hood).
- **Composition:** the defining process vessel or machine is the hero and takes a large share of the footprint. Pipes and services route around it and connect at real nozzles or exits on it. Every process output (a molten launder, a product conveyor) must start at a visible exit on the equipment that makes it, never out of nowhere.
- **Budgets:** near/medium/far triangle budgets may be exceeded by at most 20 % (textures will be baked later). Surface limits stay.
- **Size connections to what flows.** Gas, liquid, oxygen, steam and compressed air travel in round flanged pipes with credible valve trains. Only heat delivery uses a large square refractory outlet, and only low-pressure blast or ventilation air uses a duct. Oversized box ducts read as "huge intakes" and get sent back.
- **Everything visible must have an obvious purpose.** No unexplained tanks, boards or props.
  - Red is rare and deep: genuinely red pressure vessels at TL4 only. No fire points (owner, 2026-09-18): fire suppression becomes an amenity module.
  - No computers or control consoles unless the owner asks for one.
- **Industry paint marks the building but must not swamp it:** the frame and a few panels, not every surface. Motors and polished parts can be stainless.
- **Module ladders start with brick** (TL2 at the earliest). Visuals follow the rung's `tech_level`, not its grade number.
- **Legibility is judged from the game's sw/ne/strategy captures**, never from the design doc. Put the defining mechanism (burner front, rolls, stand, capstans, rotor) where those cameras see it.
- **Rungs of one ladder keep a drop-in contract** (same footprint and ports) unless the spec says otherwise. Each rung must look clearly different from its neighbours, not a re-dressed copy.
- **No dangling pipe or cable ends, and no pipes passing through solids.** Run the open-end check and look for pipes entering blocks without a nozzle or flange.
