# Typed recipe definitions

`scripts/data/recipe_def.gd` implements the supplied RecipeDef resource and its IOEntry, EmitEntry, CapitalEntry, LabourNeed and CapabilityReq value types. The supplied JSON is preserved in `data/examples/recipes_example.json` as reference/test data. Its industrial recipes are not activated: their goods are absent from this game's catalog.

`RecipeDef.load_json(path)` reads a JSON array. `from_dict` accepts missing/null values and legacy aliases; invalid arrays become empty. Helpers include `primary_output`, `total_energy`, `yield_multiplier`, `validate` and a JSON-compatible `to_dict`. Zero learning runs return full yield without division by zero. No runtime progress lives in these resources.

`Definitions.RECIPE_DEFS` exposes typed versions of the playable recipes. The existing simulation and graph still read normalized dictionaries through `to_runtime(building_type, seconds_per_tick)` and `DataSchema.normalize`. RecipeDef uses `good_id`; the adapter supplies legacy `good` keys. Energy remains a per-utility dictionary in RecipeDef and `energy_channels` in the adapter; its total also supplies the legacy numeric energy field. Capabilities, labour, optional inputs, emissions routing and progression metadata survive the adapter.

One simulation tick is 60 game-seconds. Cooking takes 480 ticks (eight baseline work-hours), preserving the game's established work-cycle rate. It is independent of the real-time speed setting.

## Active behavior and boundaries

Cooking, optional-input yield penalties, per-recipe learning runs, basic capability-level checks and ordinary emissions accumulating in cell pollution fields are supported. Recipes requiring utility energy, capital inventory, higher-grade goods/tooling, skilled-role assignment, a material-specific lining or mandatory captured emissions pause with an explanatory status until those systems exist. These fields are retained, never silently satisfied. Production/research knowledge rewards, sample discounts and recipe adjacency are data contracts for future knowledge execution; research mode remains paused.

## Oven and food

Oven is the third milestone: dig 10 clay. It unlocks the Oven building and three selectable recipes:

- 3 Mushrooms + 1 Wood → 3 Cooked Mushrooms.
- 3 Wild Game + 1 Wood → 3 Cooked Meat.
- 3 Fish + 1 Wood → 3 Cooked Fish.

Each takes eight baseline work-hours. Recipe switching resets incomplete work; inputs are consumed at completion. Counters for learning are stored per recipe on the building. Raw and cooked stocks stay separate. Cooked foods are preferred for daily meals and count toward the HUD food total. Wild Game is a raw cooking ingredient, not an edible meal; it can be gathered/carried and replenishes at 0.5 per day. Hides remain non-food. Legacy wildlife/hides deposits migrate to Wild Game, while stored hides stay hides.

## Bridges

New maps include a wooden bridge near the starting camp. Additional bridges can be placed through Build and rotated with R. A bridge covers six by two tiles, with four water tiles between dry bank tiles in both lanes. Walkable deck cells override water blockage; disabling or damaging a bridge closes the route. Geometry, pathfinding and save/load are tested. Existing settlements can place the new bridge from Build.
