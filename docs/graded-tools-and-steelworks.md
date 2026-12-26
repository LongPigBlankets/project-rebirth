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
| Process Chamber | 0, 0 | 5 × 5 |
| Heat Source | -3, 1 | 3 × 3 |
| Carbon Source | 1, -3 | 3 × 3 |
| Rudimentary Ventilation | 5, 1 | 3 × 3 |
| Casting Mould | 1, 5 | 3 × 3 |
| Cooling | 1, 8 | 3 × 3 |

The chamber's separate iron inlet remains accessible in the northwest corner. Heat has a north fuel inlet and heat connectors on its other three sides. Every module has two worker slots and needs one present operator (a second adds 25% throughput). Perimeter stands are chosen from reachable, unoccupied alternatives, keeping ports free and existing compounds accessible. Ventilation has an air connector and an exhaust; its optional Car Engine replaces manual operators with six-worker airflow and does not stack with manual power.

The Heat Source and Carbon Source each offer Coal and Charcoal recipes. A source reserves one fuel from storage and produces one unit of Heat or Carbon into its local buffer after eight effective hours (6.4 game-hours with two baseline workers). Both outputs have a twelve-unit local buffer limit. The chamber reserves Iron from storage and actual Heat/Carbon from matching connected sources; it never burns the source fuel again. Heat stays in connected modules. Settlers and vehicles can haul loose Carbon. The process chamber still draws every grade of Carbon from its connected feeder. Every required module must be connected and enabled. Disconnection pauses a batch without discarding reservations. Older version-7 batches finish their original reserved coal/charcoal once; subsequent batches use the new utility chain.

Casting and cooling automatically choose the incoming grade, but both need one present worker. Each stage takes one game hour with one baseline worker, or 0.8 hours with two. Chamber speed is limited by the lower of its crew throughput and effective airflow; staffing bonuses do not multiply between modules. Unstaffed chamber or unpowered ventilation pauses smelting without losing progress or reserved materials. Heat/Carbon producers need staff to replenish outputs, not to consume existing buffers. All workplaces use the strongest present qualified worker at full contribution plus 25% of each assistant's health/skill-adjusted rate; practice still counts actual work hours. Digsite shifts now share building progress, migrating old workers' saved progress once. Worker slots and zero-worker facilities are unchanged. Cooling drops finished steel at its output port, where settlers can collect it. It only reaches storage once hauled. Buffers, reservations, progress, grades and installed engines persist in saves.

The inspector shows assigned and present staff, a worker reassignment picker, all missing inputs, grade-specific stock and batch reservations. Workerless buildings explicitly say “This building doesn't need workers”; rest assignment is offered only at tents and campfires. Industrial status transitions and command rejection messages are logged. Matching input/output ports pulse green with a raised unshaded beacon during valid placement and inspection; the visual uses the same direction/type/adjacency predicate as simulation connections. No extra scene lights or shadow maps are added.

## Initial balance assumptions

These are editable JSON values, not real-world metallurgical ratios:

- Kiln charcoal: 3 Wood → 2 Charcoal. Coal and Charcoal retain separate identities and are alternative feedstocks at either source module.
- Basic Furnace refining: 2 Iron G1 + 1 Coal → 1 Iron G2 + 1 Waste Metal, enabled by Workshop research.
- Heat Source: 1 Coal or 1 Charcoal → 1 Heat. Carbon Source: 1 Coal or 1 Charcoal → 1 Carbon, selected in the recipe dropdown.
- Steel G1: 2 Iron G2+ + 1 Carbon + 2 Heat → 2 Steel G1, through molten/cast intermediates. Chamber: 8 worker-equivalent hours.
- Steel G2: 3 Iron G2+ + 2 Carbon + 3 Heat → 2 Steel G2. Chamber: 16 worker-equivalent hours; enabled at the 10-Steel milestone.
- Ventilation engines currently consume no operating fuel. The existing cart rule of one fuel per kilometre does not define a stationary-engine rate.
- New modules use simple low-cost prototype geometry. Construction costs remain unspecified, as for most existing sandbox buildings.

## Northeast exploration and compatibility

The map extends 50m north and 50m east. A small forest surrounds a hidden cache at tile `(115,-15)`, containing 20 Broken Weapons. A settler with Exploration reveals it within 10m, using the existing flash/discovery flow. It cannot refill on reload.

Save schema 7 preserves the `basic_tools` and `workshop` IDs: old tools are G1 and old workshops remain Rudimentary Workshops. Higher grades use `good@grade` inventory keys, while loose piles and settlers store the good and grade separately. Old version 6 saves receive the additive northeast expansion without restoring their depleted old resources.

Run `tests/industry_test.gd` for grade, connection, conservation, research and persistence checks; `tests/industry_render_test.gd` checks the actual module, graph, research and inventory UI. Both are registered in `Test-Rebirth.ps1`.
