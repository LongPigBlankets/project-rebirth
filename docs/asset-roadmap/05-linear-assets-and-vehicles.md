# 5. Linear assets (pipes, cables, conveyors, rails) and vehicles

**Current owner amendment (2026-10-12):** overground electricity visuals now begin with G1 timber poles, G2 100kV lattice pylons, G3 400kV pylons and G4 800kV portal pylons. Four Blender/GLB appearance candidates are in [the pylon review](../asset-workflow/reviews/pylons/REVIEW.md), with explicit elevated phase and shield-wire anchors. G1 voltage remains unspecified. The older invisible G1–G3 cable proposal below is superseded for appearance and grade count; spans, route mechanics and installation are still follow-up work. Underground cables are outside this pass. Other implementation statements below are the historical roadmap, not a current completion audit.

**Verdict.** The shaft family is a complete, tested precedent for a family of connector pieces, and the port system already carries the two things a linear network needs (two-way ports and per-class heights). Nothing else exists: pipes, cables, conveyors, rails and roads are prose in the design doc; vehicles are dictionaries drawn as boxes. The right move is not to clone the shaft family per class but to build one **linear kit**: 1-tile segments with a single catalog kind per class, a connection mask that picks the visual variant automatically, one parametric builder that emits the piece set for every class, and one network model that generalises `power_network.gd`. Vehicles need their own asset contract because the module contract (footprint-centred origin, static tile bounds) cannot describe a moving object.

## 5.1 What exists

- **Ports and adjacency**: `scripts/industrial_modules.gd:10-20` connects two ports when they face each other on touching edge tiles with the same transport class, compatible kinds (`in`/`out`, or `two_way` with anything) and heights within 2 cm. The link table is rebuilt on placement changes (`:120-133`). There is no segment, length, path or capacity concept.
- **Shafts**: four kinds (`piston_chamber`, `shaft_corner`, `shaft_tee`, `shaft_cross`) at 3×3 tiles with `two_way` mechanical ports at 1.05 m mid-side; rotation gives the 2 + 4 + 4 + 1 layouts (`tests/shaft_network_test.gd:23,40`); `scripts/power_network.gd:36-52` flood-fills components, derates by the worst piece's condition and splits supply proportionally. `tools/blender/shaft_builder.py` generates all four from one `junction(kind)` function with blank covers on closed sides and asserts edge reach and rotor sweep.
- **Exhaust**: a one-hop lookup from a ventilation module to a directly adjacent tower (`scripts/exhaust_network.gd:30`); no ducts.
- **Height tiers in use**: 0.45 gas · 0.65 coolant liquid · 0.8 solids (bulk, palletized, hot cast) · 1.05 mechanical, air, electricity, heat · 1.2 carbon · 1.3 boiler fuel · 2.4 high-speed mechanical · 3.08 steam · 3.2 exhaust.
- **Dead fields**: `transport_class.vehicles` and `.roads` (`scripts/data/data_schema.gd:26`, instantiated empty in `definitions.gd:101-105`), `utility_hookups` (`data_schema.gd:21`, `[]` everywhere), the `transport` build-menu section (`data/catalog/build_menu.json`, empty). `Definitions.can_transport("pipe"|"conveyor")` is only ever tested for rejection (`tests/utilities_spawn_test.gd:67-77`).
- **Vehicles**: carts are dictionaries in `frontier.carts` (`scripts/frontier.gd:17`), two kinds (`cart`, `pickup`), snapped to the driver each tick (`scripts/cart_logistics.gd:174-175`), speed on the settler (`scripts/data/settler_data.gd:90-91`), fuel 1 unit per 1000 m, cargo 50. Rendering is boxes and cylinders (`scripts/frontier_view.gd:103-109`, `scripts/pickup_view.gd`), wheels never rotate. The crucible link is a stretched box between two building positions (`scripts/frontier_view.gd:134-144`).
- **Kit primitives already present**: `pipe()` with filleted bends, `lean_tube()`, `belt()`, `striped_cable()`, `ladder()`, `handrail()`, `rails` and `platform()` in `tools/blender/candidate_kit.py`.

## 5.2 Owner rules that fix the design (2026-09-17)

- Three connection forms plus heat: **pipes** for liquids and gases, **conveyors** (belt or roller) for solid objects, **chutes** for loose bulk, **heat** through the large square refractory outlet.
- **Electricity is never a visible connection**; power arrives later by underground runs or poles. So no cable asset now; the cable ladder is a network without geometry until poles are designed.
- Size connections to what flows: round flanged pipes with valve trains for gas, liquid, steam and compressed air; ducts only for low-pressure blast or ventilation air.
- Pipe carries steam, water, hot water, CO₂, CO and waste water; Reinforced Pipe carries every other liquid or gas (`docs/design/buildings-and-modules.md`). Conveyor grade is throughput only: 1×, 3×, 6×, 12×.

## 5.3 Class catalogue

| Class | Transport classes carried | Height | Direction | Pieces | Grades |
| --- | --- | --- | --- | --- | --- |
| `pipe` | steam (3.08), hot_water and liquid water (1.05), waste water, CO₂/CO gas (0.45) | tier of the carried class | two-way | straight, corner, tee, cross, end cap, riser, crossing, module adapter | G1 Pipe, G2 Reinforced (adds acids, fuel gas, oxygen, coolant) |
| `duct` | air (1.05), exhaust (3.2) | 1.05 / 3.2 | two-way | same set, rectangular or large round section | one grade; replaces the one-hop exhaust lookup |
| `chute` | bulk (0.8), carbon (1.2) | 0.8 / 1.2 | directed (gravity) | straight, corner, drop, hopper end, module adapter | one grade |
| `conveyor` | palletized, hot_cast_steel (0.8) | 0.8 | directed, reversible flag | straight, corner (turntable), merge tee, end, incline (0.8 ↔ 1.6), crossing | G1 canvas 1×, G2 rubber + motor 3×, G3 6×, G4 12× |
| `rail` | vehicles (locomotive ladder) | ground | two-way | straight, curve, switch, crossing, buffer, level crossing | one grade; catenary later |
| `road` | vehicles (carts, trucks) | ground | two-way | straight, corner, tee, cross, end | G1 gravel, G2 tar (design doc: Tar G2 "roads") |
| `cable` | electricity (1.05) | invisible | two-way | none until poles are designed | G1–G3 as capacity only |

Chutes and conveyors are directed; the port kinds `in`/`out` on the module ends already express that, and a segment's flow direction follows the mask (5.4).

## 5.4 Placement model: one kind per class, mask-derived visual

Do not create one catalog kind per piece as the shafts did. A line class is **one catalog entry** with a 1×1 footprint, `worker_slots: 0`, no entry apron, and four `two_way` ports at the class height, one per side. Adjacent pieces of the same class connect through the existing rule with no new matching code. The visual variant is derived, not chosen:

1. `LineNetwork.rebuild()` computes a 4-bit connection mask per piece from `industrial_modules.links` (N/E/S/W bits).
2. The mask selects the piece GLB and rotation: 0 open → end cap on all sides (isolated), 1 → end cap, 2 opposite → straight, 2 adjacent → corner, 3 → tee, 4 → cross. Same eleven layouts the shaft tests enumerate, chosen automatically.
3. Unconnected sides show a closed flange or cap (the shaft `Blank_cover` rule) so the open-end check (`checks/open_ends_check.py`) holds by construction.
4. A piece adjacent to a module port of its class is an **adapter** side: the same GLB, but the flange faces the module port at the port height.
5. **Risers** join tiers: a piece with `height_from`/`height_to` on one side (0.45 ↔ 1.05 ↔ 3.08) is a distinct visual (`pipe_riser`) selected when the neighbour's port height differs; the catalog port height on that side is the neighbour's tier. This is the only place the 2 cm rule needs a second height on one piece.
6. **Crossings**: a piece whose mask is a cross but whose two axes belong to different networks (or different classes stacked, e.g. a pipe over a conveyor) renders the bridge variant. Stacked classes on one tile need `footprint` to allow overlap for line classes only; simplest first version: no stacking, use a riser and a `crossing` piece of the upper class.

Engine changes this needs: a `line: true` building flag that skips entry aprons, worker stands, level-ground checks for 1×1 pieces; drag placement in the build UI (repeat placement along a drag path with auto-rotation); the `transport` menu section populated. Costs stay per tile (the design doc's "pipe runs cost material").

Why 1×1 and not 3×3: a straight run of shaft costs three tiles of pitch and a 6 × 6 m brick bed per piece, which is right for a Victorian line shaft and wrong for a pipe rack. Shafts stay as they are (they are machines with gearboxes and an iron cost per junction); pipes, ducts, chutes, conveyors, rails and roads are tiles.

## 5.5 Network model

`scripts/line_network.gd` generalises `power_network.gd`:

- Components per class by flood fill over mutual links (the shaft rule). Sources are module `out` ports, sinks are module `in` ports; a component with both is live.
- **Capacity**: per piece by grade (conveyor 1/3/6/12 units per hour; pipe by class), component throughput = min over pieces, derated by the worst condition as shafts are.
- **Direction**: conveyors and chutes carry from the source port toward sink ports; a component with two sources needs a merge tee (allowed) and two sinks split proportionally (the power rule).
- **Loss**: heat carriers (hot water, steam) lose a fraction per piece; the design doc promises heat loss over distance and this is where it is computed. Electricity has no loss at G1–G2.
- **Buffering**: pipes hold nothing; steam cannot be stored (design rule), so a component without a live sink stalls its source as the boiler's 8 kg buffer does today; gas holders are separate buildings.
- **Exhaust** migrates onto ducts: a tower connected through any duct path counts as connected; the one-hop lookup in `exhaust_network.gd:30` becomes a component query.
- Snapshot fields per piece: `stats.line_mask`, `stats.line_flow` (for the belt animation phase), `stats.line_network`.

Tests: port a copy of `tests/shaft_network_test.gd` per class (layouts, polarity, split, merge, loops, worst piece, save/load), plus riser and adapter cases and the mask-to-variant table.

## 5.6 Asset generation: one builder, one spec, expanded variants

Add a `linear` family to `tools/candidates/linear.json`:

```json
{
  "family": "linear", "builder": "linear_builder.py", "factory": "line",
  "candidates": [
    {"id": "pipe", "name": "Pipe G1", "class": "pipe", "grade": 1, "tech_level": 2,
     "profile": {"radius": 0.084, "wall": 0.006, "material": "Shared_Iron", "supports": "brick_pier", "support_spacing": 2.0},
     "heights": [0.45, 1.05, 3.08],
     "variants": ["straight", "corner", "tee", "cross", "end", "riser", "crossing", "adapter"],
     "budget": {"near": 1200, "medium": 600, "far": 200, "surfaces": 3}}
  ]
}
```

`register_candidates()` in `tools/asset-build` expands `variants` × `heights` into routes (`pipe_straight_105`, `pipe_riser_045_105`, …) and one preview lineup that lays all pieces in a snake so every mating face is photographed. `linear_builder.py` uses `pipe()`, `flange()`, `valve()`, `belt()`, `brick_pier()` and a shared **end-face contract**: the mating face sits exactly on the tile edge at the class height with the class radius, asserted before export as `shaft_builder.py:145-165` asserts edge reach. LOD budgets are small (a pipe piece is a few hundred triangles) so hundreds of pieces stay cheap; all classes share `Shared_Iron`, `Shared_Stainless` (reinforced pipe), `Shared_Timber` (G1 conveyor frame) and one belt texture.

**Superseded for pipe appearance by the owner on 2026-09-27:** G1 brown clay with lead lining, G2 copper with iron fittings, G3+ machined alloys; see `../design/buildings-and-modules.md`. The historical proposal follows and must not drive new pipe materials.

Grades are visual as well as numeric: G1 pipe is riveted black iron on brick piers (TL2); Reinforced Pipe is flanged stainless on steel stands with pipe colour bands (TL4, and the bands double as the transport-class colour from the style tokens). Conveyor G1 is timber frame and canvas belt with a hand or shaft drive; G2 steel frame, rubber belt, motor at the head; G3 adds guards and hazard bands; G4 adds a cabinet and stack light.

## 5.7 Motion

- Conveyor belts scroll through a `phase` shader uniform driven by `stats.line_flow` (the cooling spray pattern); items on the belt are the transferred goods rendered as the existing pile visuals at interpolated positions between source and sink ports.
- Pipes are static; steam and hot-water lines may show a 4-frame vent wisp flipbook at valves when the line is live (doc 01 effects).
- Rails and roads are static; vehicles carry the motion.

## 5.8 Vehicles

Vehicles need a contract of their own; `export_candidate` would reject one today because it asserts a tile footprint envelope (`candidate_kit.py:333-346`).

**Vehicle asset contract** (`vehicle_kit.py`, `export_vehicle()`):

- Origin at ground level under the wheelbase centre; local +Z forward, +X right, Y up; the envelope is length × width × height in metres, not tiles.
- Moving groups: `Wheel_FL`, `Wheel_FR`, `Wheel_RL`, `Wheel_RR` (rotate about X; front pair may also yaw for steering), `Body` (for suspension pitch), optional `Bed`/`Tipper`, `Door`.
- State variants as visibility groups: `Cargo_empty`, `Cargo_partial`, `Cargo_full` (the 50-item load in three steps), `Wreck` (the broken pickup: sagging body, missing wheel, soot), `Powertrain_<tag>` props (stack for steam, battery box for electric, tank for hydrogen) matching the design doc's powertrain tag.
- LODs `_near/_medium/_far` at 30/75 m (a moving object needs a closer far band than a building).
- Metrics: wheel radius, ground clearance, envelope, group list; `tests/vehicle_asset_test.gd` checks wheels touch the ground plane, groups exist, bounds and LOD budgets.

**Runtime**: a `VehicleView` replaces the box drawing in `frontier_view.gd:96-125`: yaw from velocity, wheel rotation from `distance_driven` divided by wheel radius, cargo variant from load, wreck variant from `broken`, terrain pitch/roll as today. Simulation stays as it is (driver-snapped) until roads exist; a later `VehicleAgent` gives vehicles their own paths, road-speed bonus from `transport_class.roads`, and traffic.

**Order**: motorised cart (G1 recovered cart, TL2), pickup truck G2 and its wreck (both already in the game as placeholders), then Truck G3–G5, Agricultural Equipment G1–G4, Locomotive G1 (motorised cart on rails) with the rail class, ships when a shore exists (`docs/concepts/sea-shores/`).

## 5.9 Order of work

1. Engine: `line: true` building flag, 1×1 line placement without aprons, `LineNetwork` with mask, `transport` menu, drag placement. Prove it with `duct` by moving the exhaust lookup onto ducts (smallest network, one grade, two existing endpoints).
2. `linear.json` + `linear_builder.py` + variant expansion + end-face assert; build `duct` and `pipe` piece sets; adapt `candidate_asset_test.gd` for line pieces (ports on all sides, no aprons).
3. `pipe` for the boiler steam and hot-water outlets to the first consumers (steam engine, steam turbine candidates already declare `steam_in` at 3.08), then `chute` for carbon and bulk, then `conveyor` G1 between casting, cooling and the forming candidates.
4. Vehicle contract and `VehicleView`; replace the cart and pickup placeholders; wreck variant.
5. `rail` + Locomotive G1, `road` + movement bonus, cables as an invisible network with poles later.
