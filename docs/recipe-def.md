# Typed recipe definitions

`scripts/data/recipe_def.gd` implements the supplied RecipeDef resource and its IOEntry, EmitEntry, CapitalEntry, LabourNeed and CapabilityReq value types. The supplied JSON is preserved in `data/examples/recipes_example.json` as reference/test data. Its industrial recipes are not activated: their goods are absent from this game's catalog.

`RecipeDef.load_json(path)` reads a JSON array. `from_dict` accepts missing/null values and legacy aliases; invalid arrays become empty. Helpers include `primary_output`, `total_energy`, `yield_multiplier`, `validate` and a JSON-compatible `to_dict`. Zero learning runs return full yield without division by zero. No runtime progress lives in these resources.

`Definitions.RECIPE_DEFS` exposes typed versions of the playable recipes. The existing simulation and graph still read normalized dictionaries through `to_runtime(building_type, seconds_per_tick)` and `DataSchema.normalize`. RecipeDef uses `good_id`; the adapter supplies legacy `good` keys. Energy remains a per-utility dictionary in RecipeDef and `energy_channels` in the adapter; its total also supplies the legacy numeric energy field. Capabilities, labour, optional inputs, emissions routing and progression metadata survive the adapter.

One simulation tick is 60 game-seconds. Cooking takes 480 ticks (eight baseline work-hours), preserving the game's established work-cycle rate. It is independent of the real-time speed setting.

## Active behavior and boundaries

Cooking, optional-input yield penalties, per-recipe learning runs, basic capability-level checks and ordinary emissions accumulating in cell pollution fields are supported. Recipes requiring utility energy, capital inventory, higher-grade goods/tooling, skilled-role assignment, a material-specific lining or mandatory captured emissions pause with an explanatory status until those systems exist. These fields are retained, never silently satisfied. Production/research knowledge rewards, sample discounts and recipe adjacency are data contracts for future knowledge execution; research mode remains paused.

## Kitchens and gardens

A Rudimentary kiln can cook three wild foods before kitchen research. Select a cooking recipe to let idle cooks use the kiln. They leave kilns set to industrial production alone.

After Coal Mining and Clay Digging, dig 10 clay to unlock all three kitchens in Amenities. The Improvised Kitchen, Kitchen and Food Hall have two, four and six worker slots. Old ovens become Improvised Kitchens and retain their staff, selected recipe and progress.

| Ingredients | Output | Where |
|---|---|---|
| 3 Mushrooms + 1 Wood | 3 Cooked Mushrooms | Kiln or any kitchen |
| 3 Wild Game + 1 Wood | 3 Cooked Meat | Kiln or any kitchen |
| 3 Fish + 1 Wood | 3 Cooked Fish | Kiln or any kitchen |
| 10 Vegetables + 5 Meat + 5 Flour + 5 Water | 5 Cooked Food | Any kitchen |
| 1 Water + 1 Flour | 1 Bread | Any kitchen |
| 1 Rice | 1 Cooked Rice | Any kitchen |
| 1 Wild Game | 1 Meat | Any kitchen, Butcher Wild Game |

Cooking takes eight baseline work-hours. Butchery takes one. Hunting already supplies hides. Raw Meat and Wild Game are ingredients. All six prepared foods count towards food supplies and daily meals. Inputs are consumed at batch completion. Changing recipes resets incomplete work. Supermarket dry groceries supply flour and rice.

The 20 southwest back gardens each hold up to 10 kg of vegetables. Select a raised bed and assign a gatherer. Each replenishes 1 kg per day until fully stripped, following the existing deposit depletion rule.

Build gardens under Extraction. Use the recipe picker to grow one crop at a time. Changing the selection replaces the plants and resets work on the current harvest.

- Vegetables grow as leafy greens, tomatoes, onions and carrots.
- Starch Roots grow as potatoes and sweet potatoes.
- Fruit grows on low strawberry patches and dwarf apple trees.

Each mix yields a single inventory good. One baseline harvest takes 24 work-hours. Each additional present worker adds 25% of their work rate. G4 runs unattended once construction is complete.

| Grade | Size | Map tiles | Operator slots | Water per harvest (L) | Yield | Equipment |
|---|---|---|---:|---:|---:|---|
| G1 | 3 × 3 m | 2 × 2 | 2 | 0 | 1 kg | Raised beds |
| G2 | 6 × 6 m | 3 × 3 | 2 | 1 | 4 kg | Irrigation |
| G3 | 12 × 12 m | 6 × 6 | 4 | 4 | 16 kg | Irrigation, glass and grow lights |
| G4 | 30 × 30 m | 15 × 15 | 0 | 12 | 100 kg | Irrigation, glass, grow lights and automated gantry |

A pump's east outlet feeds a G2–G4 garden's west inlet. Rotate straight pipes or elbows with R until the ports match. Each inlet holds one harvest's water. Pump surplus lands at its entrance for hauling. Disabled or unfinished links interrupt delivery. Harvesting draws on the inlet first, then settlement water, and pauses if the total is insufficient. Grow lights and the gantry operate during production without an external electricity requirement.

## Bridges

New maps include a wooden bridge near the starting camp. Additional bridges can be placed through Build and rotated with R. A bridge covers six by two tiles, with four water tiles between dry bank tiles in both lanes. Walkable deck cells override water blockage; disabling or damaging a bridge closes the route. Geometry, pathfinding and save/load are tested. Existing settlements can place the new bridge from Build.
