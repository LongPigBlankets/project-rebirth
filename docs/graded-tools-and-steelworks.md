# Graded tools and modular steelworks

The runtime catalogues are `data/catalog/goods.json`, `grades.json`, `recipes.json`, `buildings.json`, `research.json` and `map_features.json`. These are the source for production, the build menu, goods graph, inventory grade rows and research cards. Recipe inputs support a minimum grade and optional maximum grade (0 means no upper bound). Outputs always specify an exact grade.

## Progression

- Tools G1: repair 3 Broken Tools, or use 2 Scrap + 1 Wood. Repair retains the Mechanical level 1 requirement; scrap tools allow beginners.
- Tools G2: 1 Iron G1 or 1 Steel G1, plus 1 Wood.
- Tools G3: 1 Iron G2+ or 1 Steel G2+, plus 1 Wood.
- Ten newly produced Iron G1 unlock Workshop and Modular Steelmaking. Starting stock, cheats and hauling do not count.
- Workshop inherits every Rudimentary Workshop recipe. It can form metal parts, and make Tools G1 from 1 metal part G1 + Wood, or Tools G2 from 2 metal parts G1 + Wood. Iron and steel have separate recipes.
- Ten produced Steel unlock Weapon Repair: 1 Broken Weapon + 1 Steel Part G1 → 1 Weapon G1. This does not introduce combat.

All three tool grades currently retain normal work speed; grade describes capability, not an extra speed bonus. Existing skill and health modifiers still apply. Higher raw-metal grades cannot accidentally be consumed by exact-G1 tool recipes.

## Connect a steelworks

Ports must face each other on adjacent tiles, with matching transport types. Rotate modules with R. Selected buildings and placement previews show labelled connectors.

An unrotated example, using the Process Chamber's northwest tile as `(0,0)`:

| Module | Tile offset | Footprint |
|---|---|---|
| Process Chamber | 0, 0 | 20 × 20 |
| Heat Source, turned three quarters | 3, -10 | 7 × 10 |
| Carbon Source, turned three quarters | 10, -6 | 10 × 6 |
| Rudimentary Ventilation, turned half round | 20, 0 | 10 × 10 |
| Large Exhaust Chimney, turned half round | 20, 10 | 10 × 10 |
| Casting Mould, turned a quarter | -10, 20 | 18 × 10 |
| Cooling, turned a quarter | -21, 20 | 7 × 11 |
| Coolant Tank G1, touching Cooling | -16, 27 | 6 × 3 |
| Liquid Storage G1, touching the tank and Cooling | -21, 27 | 5 × 3 |

The grade 1 chamber is a 40 m drum (docs/process-chamber-asset.md); grades 2 to 4 keep the old 5 × 5 plot. It is too tall for a steel hall, and so are the casting wheel and Cooling.

Steel G1 takes molten iron through the inlet at the north end of the chamber's west side: the Basic Furnace must stand against it, where the tap and the inlet move to the shared edge (docs/snap-pipes.md), or reach it along a Molten Metal Channel. The furnace holds 24 and then waits. The chamber's separate solid iron inlet, for Steel G2, remains accessible on the north side. Heat has a north fuel inlet and heat connectors on its other three sides. Every module but Ventilation has two worker slots and needs one present operator. Perimeter stands are chosen from reachable, unoccupied alternatives, keeping ports free and existing compounds accessible. Ventilation has an air connector and an exhaust. An electric motor on the settlement's electricity turns it, or an Engine from Storage (docs/ventilation-asset.md).

The Heat Source and Carbon Source each offer Coal and Charcoal recipes. A source reserves one fuel from storage and produces one unit of Heat or Carbon into its local buffer: Heat one unit in eight effective hours, Carbon two in one. Both outputs have a twelve-unit local buffer limit. The chamber reserves Iron from storage and actual Heat/Carbon from matching connected sources; it never burns the source fuel again. Heat stays in connected modules. Settlers and vehicles can haul loose Carbon. Every required module must be connected and enabled, except that a chamber with nothing at its carbon inlet is fed by hand (below). Disconnection pauses a batch without discarding reservations. Older version-7 batches finish their original reserved coal/charcoal once; subsequent batches use the new utility chain.

Casting and cooling automatically choose the incoming grade, but both need one present worker. Each stage takes one game hour with one baseline worker, however many are present. Chamber speed is limited by the lower of its crew throughput and effective airflow; staffing bonuses do not multiply between modules. Unstaffed chamber or unpowered ventilation pauses smelting without losing progress or reserved materials. Heat/Carbon producers need staff to replenish outputs, not to consume existing buffers. All workplaces run at the rate of the strongest present qualified worker, by health and skill. Extra workers give no bonus (owner, 24 Dec 2026): they keep a building running while the first is away, and practice still counts actual work hours. At the Digsite each of up to eight workers digs a full share. A Tool in hand adds 5% to its owner's work anywhere; settlers with a workplace pick up a spare one when they are at Storage for food or water. A kit of Mining Equipment set up at a Digsite adds 10% per grade, on top of the Tools; the Digsite's panel has the button, and the best kit in Storage is used. Digsite shifts now share building progress, migrating old workers' saved progress once. Worker slots and zero-worker facilities are unchanged. Cooling drops finished steel at its output port, where settlers can collect it. It only reaches storage once hauled. Buffers, reservations, progress, grades and installed engines persist in saves.

The inspector shows assigned and present staff, a worker reassignment picker, all missing inputs, grade-specific stock and batch reservations. Workerless buildings explicitly say “This building doesn't need workers”; rest assignment is offered only at tents and campfires. Industrial status transitions and command rejection messages are logged. Matching input/output ports pulse green with a raised unshaded beacon during valid placement and inspection; the visual uses the same direction/type/adjacency predicate as simulation connections. No extra scene lights or shadow maps are added.

## Initial balance assumptions

These are editable JSON values, not real-world metallurgical ratios:

- Kiln charcoal: 3 Wood → 2 Charcoal. Coal and Charcoal retain separate identities and are alternative feedstocks at either source module.
- Basic Furnace refining: 2 Iron G1 + 1 Coal → 1 Iron G2 + 1 Waste Metal, enabled by Workshop research.
- Heat Source: 1 Coal or 1 Charcoal → 1 High heat in 1 hour, for the Basic Furnace and Steel G2 (`furnace-heat.md`). Carbon Source: 4 Coal or 4 Charcoal → 4 Carbon in 1 hour, selected in the recipe dropdown.
- Steel G1, all with one worker and per game hour (owner, 24 Dec 2026): Digsite 6 Iron Ore for each worker, 48 with a full crew of eight · Basic Furnace 12 Iron Ore → 12 Molten Iron · Carbon Source 4 Coal or Charcoal → 4 Carbon · Process Chamber 12 Molten Iron + 2 Carbon → 6 Molten Steel · Casting Mould 6 → 6 · Cooling 6 → 6 with 5 Coolant · Rolling Mill 6 glowing ingots → 30 Rebar (28 Dec). Two workers in the pit feed one furnace, a full crew four. No Heat Source: the iron arrives molten. `tests/steel_chain_test.gd` runs the whole chain.
- The Rolling Mill takes 6 ingots a batch, still glowing, and gives Waste Metal as well (owner, 28 Dec 2026): from steel 30 Rebar, 10 Sheet G2 or 4 Frame G2. All amounts: `module-footprints.md`.
- An ore block is 1,920 Iron Ore, which keeps the pit at one metre per 40 hours of work for a full crew.
- Carbon into a chamber on Steel G1 (owner, 24 Dec 2026). Two furnaces of one metal may pour into one Molten Metal Channel through a splitter; two metals may not.

| How | Carbon an hour | Molten Iron | Molten Steel |
| --- | --- | --- | --- |
| By hand, from Storage, by the chamber's own worker | 1 | 6 | 3 |
| Trough: a Carbon Source touching the inlet, or at the other end of a single conveyor | 2 | 12 | 6 |
| Injection Lance, fed by a Carbon Source that touches it or by a single conveyor | 4 | 24 | 12 |

The chamber found near the camp has a small lance that blows in 2 an hour from Storage, and a small flue that gives half the
air, until the real modules replace them: 3, then 6, then 12 Molten Steel an hour ([how](process-chamber-asset.md#the-found-chamber-and-the-built-one)).

Carbon is a loose bulk good like cement, lime, flux and flour, so it travels in the open (owner, 24 Dec 2026: a pipe for
gases and liquids, a trough for anything loose). A single conveyor that meets a carbon port gets side boards and a moving
bed of powder (`scripts/carbon_trough.gd`), and its last section climbs 0.5 m to tip into the hopper, whose rim is at
1.2 m on every chamber and lance. A merge cannot climb, so it cannot stand at an inlet. Only two closed pipes are left:
the lance, which blows carbon in with gas, and the short screw feeder of a Carbon Source that touches what it feeds. The
Process Chamber shows its open hopper unless a module touches its carbon inlet.

  A Tool does not raise these limits. A Carbon Source makes 4 an hour, so one of them and one lance keep one chamber at full speed (owner, 24 Dec 2026). Without a lance it fills up and waits. One joined to nothing sets its Carbon down, up to 12, to be hauled to Storage. Molten Steel orders take Carbon from Storage and so run at the pace of hand feeding. Belts show no carbon on them yet, and other goods do not travel on conveyors. `tests/steel_chain_test.gd` measures each way.
- Steel G2: 3 Iron G2+ + 2 Carbon + 3 Heat → 2 Steel G2. Chamber: 16 worker-equivalent hours; enabled at the 10-Steel milestone.
- Ventilation engines currently consume no operating fuel. The existing cart rule of one fuel per kilometre does not define a stationary-engine rate.
- New modules use simple low-cost prototype geometry. Construction costs remain unspecified, as for most existing sandbox buildings.

## Northeast exploration and compatibility

The map extends 50m north and 50m east. A small forest surrounds a hidden cache at tile `(115,-15)`, containing 20 Broken Weapons. A settler with Exploration reveals it within 10m, using the existing flash/discovery flow. It cannot refill on reload.

Save schema 7 preserves the `basic_tools` and `workshop` IDs: old tools are G1 and old workshops remain Rudimentary Workshops. Higher grades use `good@grade` inventory keys, while loose piles and settlers store the good and grade separately. Old version 6 saves receive the additive northeast expansion without restoring their depleted old resources.

Run `tests/industry_test.gd` for grade, connection, conservation, research and persistence checks; `tests/industry_render_test.gd` checks the actual module, graph, research and inventory UI. Both are registered in `Test-Rebirth.ps1`.
