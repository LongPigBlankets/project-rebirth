# Goods catalogue: what is in the game, and what the design still has to say

## Installed production catalogue

The runtime combines the original catalogue with `data/catalog/production.json` in `scripts/data/catalog.gd`. The 321 reviewed goods and 637 grades are joined by 47 internal metal states with 87 grades for casting and cooling. The 1,125 recipes include 80 original recipes, 957 review orders, 87 casting and cooling stages and one generator conversion. See [module coverage and current hosts](design/production-facilities.md) and the [recipe index](design/production-orders.csv).

The production file is checked in. The game requires no external review export. Later changes to the reviewed recipes live in `tools/recipe_revisions.py`, which every import applies. Run it alone to update the checked-in file. To regenerate it from the reviewed snapshot, run `python3 tools/install_recipe_review.py /path/to/recipe-source/data.json` with its sibling review folder containing `Source-review.csv`, followed by `python3 tools/production_facilities.py` and `python3 tools/production_dependencies.py`. The latter runs Godot headless to refresh the [dependency review](design/production-dependencies.md), CSV and advisory in-game tooltips. Missing goods quantities default to one. Initial cycle duration for added orders is one game hour. Grade windows, coproducts, fractional quantities and one-time installations come from the draft.

The module report uses a checked-in snapshot of the mine review branch. To verify the models and refresh that snapshot, run `python3 tools/reviewed_modules.py <review-commit> <checkout-with-LFS-models>` before rebuilding the report. The defaults use the pinned review commit and the sibling `mine-module-pr-series` checkout.

### Provisional behaviour

- 134 building types host production. 182 orders use temporary sites. Field orders abstract harvesting, extraction and salvage. Mixed Ore uses one finite deposit with 100 parcels, each representing 100 kg. The first matches the review example and later parcels vary by seed. Site reservations are settlement-wide. Recovered vehicles use inventory entries until the dedicated vehicle sites and fleet systems are available.
- Workshop repairs require a Mechanic at L3 or a fitted G2+ attachment. Fitting costs one Tool G2+ as a temporary cost. The six incoming goods use existing visual assets.
- Reviewed orders draw from settlement stock. Utilities and hot metals use a shared, non-haulable supply pool. Original port-based recipes retain their own buffers. Graded construction, equipment loans and robot operation are active. The catalogue also carries proposal data for service coverage, expeditions, settler demand and healthcare. Those systems still need individual runtime integration. Named research requirements and production sites in the draft are descriptive until their gameplay unlocks are available.
- Use `godot --headless --script res://tests/production_orders_test.gd` for supplied batch checks and `godot --headless --script res://tests/production_selection_test.gd` for the picker, simulation, snapshot and save path.

## Earlier catalogue assessment

The following notes describe the base tables before the production import.


Status on 2026-09-18, against [design/goods-recipes-catalogue.md](design/goods-recipes-catalogue.md).

## Owner decisions applied on 2026-09-18

1. **Salvage is the G1 rung** of the good itself, not a separate "Salvaged X" input: Motor, Engine, Hydraulic Equipment, Truck, Car, Electrical Components, Chips, Computers, Transformer, the three Robots, Drones, Communications Equipment, Armour, Melee Weapons, and the fuels, where **Diesel G1 and Naphtha G1 are the stale fuel** and stale fuel recovery makes G2. `stale_diesel` and `stale_naphtha` are gone.
2. **Alloys are stocked goods.** The sentence saying otherwise is out of section 12.
3. **One Piping good**: G1 clay · G2 steel with a ceramic lining, or lead · G3 Copper G3+ · G4 High-Temperature Alloy G2+ with a porcelain lining. `plastic_pipe`, `copper_pipe` and `steel_pipe` are gone and section 10 points to Piping.
4. **Plastics are two ladders of four grades each: Thermoset Plastics and Thermoplastics.** The twelve thermoplastics and five thermosets are examples that guide the recipes for each grade (several recipes can make one grade). The PET carbonation rule is gone: either bottle works for every drink. Rubber reads the same way.
5. **Only the Compressor is both a module and a good**; the Compressor module costs that good plus other construction goods. Every other module is built from construction goods. `generator`, `pump`, `conveyor` and `vacuum_pump` are gone as goods; Motor, Engine, Drill, Lighting and Hydraulic Equipment stay as component goods because they are not modules. **A Generator is built with a Motor of its grade, not an Engine**: its shaft power comes from a prime mover outside the module.
6. **Broken Tools and Broken Ranged Weapons are separate goods**, repaired into Tool and Ranged Weapons; those two ladders have no salvaged rung. `broken_tools` was already a game good; `broken_ranged_weapons` is new.
7. **Ranged Weapons, five rungs**: G1 air-pump weapons · G2 black-powder firearms · G3 simple bolt rifles · G4 advanced modern rifles · G5 night-capable weapons. G1–G4 take a 75 % damage malus against a target in the dark (19:00–05:00 with no lit building within 10 m of the target); G5 takes none. This one is implemented in the combat system, not only recorded: see [combat-and-defence.md](combat-and-defence.md).
8. **What burns where** (revised the same day). The **Burner is the generalist**: any fuel, solid, liquid or gas, to heat; each rung keeps the fuels of the rung below. The **Gas Turbine (G1 Open Cycle, G2 Combined Cycle) and later the Hydrogen Turbine are the specialists**: gas and liquid fuels, or hydrogen, straight to shaft power at much better efficiency. A future **District Heating** module may burn gas for heating hot water or steam, a little less efficiently than a Boiler on a Burner. The earlier "burners burn solids only" wording is withdrawn from both design documents.

### What that means for the burner models

The promoted burners fit a generalist for gas: `fuel_in` is a `gas` port on every rung and G2–G4 carry gas trains. What they lack is the **solids route the ladder text gives G1** ("Firebox/grate, solids + ash"): no rung has a bulk fuel port, a stoking door, a grate or an ash door, and the Burner's second output (ash, slag, dross) has no port at all. A generalist therefore needs one added port for solid fuel (a `bulk` chute at 0.8 m), an ash outlet, and on G1 the grate and stoking door; liquid fuel can share the gas flange's position as a second `liquid` port or wait. Nothing was changed yet.

## What was added

`python3 tools/seed_design_goods.py --write` maintains 218 catalogue goods and their grade rows in `data/catalog/goods.json` and `data/catalog/grades.json` (273 goods and 617 grade rows in total). The script's table is authoritative for every good tagged `catalogue`: a rerun rebuilds those rows, so removing or renaming a line there removes or renames it in the game data, while the game's own hand-formatted rows stay byte for byte.

- Every new good carries the tag `catalogue` plus a section tag (`fuel`, `metal`, `chemical`, `polymer`, `consumable`, `catalyst`, `petrochemical`, `construction`, `equipment`, `vehicle`, `alloy`, `part`, `electronics`, `crop`, `livestock`, `preserved_food`, `processed_food`, `fermentation`, `residue`, `textile`, `medical`, `robot`, `defence`).
- [Kitchens and gardens](recipe-def.md#kitchens-and-gardens) use Vegetables, Meat, Rice and Flour. Bread, Cooked Rice and Cooked Food carry the `food` tag and satisfy daily meals.
- The Resources panel hides a catalogue good until the settlement holds, makes or uses some; "Show goods with none in the settlement" or the search box lists them all. `add <good> [quantity]` in the terminal works for every one of them.
- Six are waste goods (`spoil`, `black_water`, `slag`, `sour_water`, `oil_waste`, `perished_food`) and sit in the known-gaps ratchet of `tests/catalog_validation_test.gd` until they have sink recipes.

Goods the game already had keep their rows and only gained missing grades; a placeholder grade name (`G1`, `Standard`) was replaced by the catalogue's name (glass G1 is now "Bottle glass", armour G1 "Salvaged", ranged weapons G1 "Air-pump weapons"): `coal` (G3, G4), `carbon` as Pure Carbon (G2–G4), `glass` (G2–G4), `concrete` (G2, G3), `fabric` (G2–G4), `leather` (G2, G3), `fish` (G2, G3), `mushrooms` (G2, G3), `armour` (G2, G3), `ranged_weapons` (G2–G5).

### Overlaps left for a design decision

| Game good | Catalogue good | Note |
| --- | --- | --- |
| `charcoal` | Coke G1 | both exist now; recipes still use `charcoal` |
| `iron`, `steel` | Iron G1–G4, Steel G1–G3 | Steel uses Basic, Structural and Engineering grades. Tool steel belongs to Durable Alloy G2. |
| `parts`, `iron_parts`, `steel_parts`, `basic_tools` | the nine part goods, Tool G1–G6 | both exist |
| `plastic` | Thermoset, Thermoplastic, Salvaged Plastic | both exist |
| `fuels` | Diesel, Naphtha, Kerosene | both exist (Motor Spirit was removed from the game by the owner, 6 December 2026) |
| `weapons`, `blunt_weapons` | Melee Weapons | both exist |
| `pickup_truck`, `motorised_cart`, `car_engine` | Truck G2, Locomotive G1, Engine G1 | both exist |
| `wood` | Solid Biofuel G3, Sawn Lumber | both exist |
| `bottles`, `medicine`, `copper_plates` | Bottle, the medicine ladders, Copper / Sheet | left |
| `scrap`, `broken_tools`, `broken_weapons`, `car_engine` | salvaged G1 rungs (Tool, Melee Weapons, Engine) | the game's salvage goods and the catalogue's G1 rungs now mean the same thing; merging them touches recipes and saves |

### Not added, and why

- **Buildings listed among the goods**: Heat Battery, Fortification, Manned Defences, Surveillance Towers, Armoury, Training Grounds. They belong in `buildings.json`.
- **Modules, not goods** (decision 5): Generator, Pump, Conveyor, Vacuum Pump.
- **Patterns, not goods**: Bottled X, Genset (a Generator module with an Engine in its cost), powertrain, food-safe, Demolition (folded into Large Munitions G1).
- **Ores and raw minerals the recipes name but the catalogue never defines as goods**: galena, cassiterite, quartz, dolomite, fluorspar, pyrite, bauxite or alumina, seaweed ash, iodine brine, lithium brine. The game has `hematite` only.
- **Inputs named once with no definition**: Nd-Fe-B magnets, germanium, lock, control unit (presumably Computers G2), spices, down, hydraulic fluid (its three grades are Lubricant's three grades, yet the text calls it "its own consumable").

## Is it clear which good comes from which recipe on which module?

For goods and grades: yes. For recipes: only for about a quarter of the goods. Nothing in the document has quantities, durations, energy or labour, so no recipe can be written into `recipes.json` from it without inventing numbers.

| Clarity | Goods | What is there |
| --- | --- | --- |
| **Recipe with inputs, outputs and modules** (about 45 goods) | Coal washing, Solid Biofuel G4, Coke, Tar, Pure Carbon, Glass, Sugar, Flour, Bread, Cooked Rice, Vinegar, Vegetable Oil, Cooked Food, the four preserved foods, Perished Food sinks, Fabric, Leather, Bottle, Iodine, IV Fluid, Anaesthetics G1–G2, Antibiotics G1–G2, Painkillers G2–G3, Bandage G2, Flux G1, Filter Media G2, Sand G2, stale fuel recovery | enough to write a recipe once numbers exist |
| **Modules named, inputs or outputs loose** (about 40) | the metals by tier (a process name and a module list, no input goods beyond "ore" or "scrap", no byproducts except for iron), Acid, Alkali, Chlorine, Fluorine, Oxygen, Nitrogen, Magnetic Core, the nine part goods (modules per part, alloy family as input), Optics, Munitions, Large Munitions | who makes it is clear; the bill of materials is not |
| **Inputs named, no module** (about 45) | Compressor, Motor, Engine, Generator, Hydraulic Equipment, Conveyor, Construction Equipment, Agricultural Equipment, Tool, Vessel, Wire, Electrical Components, PCB, Transformer, Robots, Melee and Ranged Weapons, Armour, Military and Flying Vehicles, Drones, Communications, Medical Equipment and Imaging, IPE, Clothing, Rations, Field Supplies, Cement, Concrete, Concrete Block, Windows | the text says equipment is "manufactured in an Assembly shop", which may cover the equipment rows; the rest name no module |
| **A chain and a module count, not the modules** (about 20) | every Thermoset, Thermoplastic and Rubber grade ("Coal + salt + oil · 10 modules") | the five-routes paragraph names eras, not modules |
| **Grade names only** (about 60) | Air Gas, Mineral Salts, Lithium Salt, Fertiliser (apart from the compost and digestion sinks), Explosive (G1 appears only in a design note), Solvent, Pigment, Toiletries and Cleaning Products (inputs only), Rebar, Roof Tiles, Insulation, the three pipe ladders (module only), Pump, Drill, Lighting, Truck, Car, Locomotive, Ship, Iron, Steel, Durable, Conductive, Flexible, Lightweight and High-Temperature Alloy, Chips and Computers (requirements, no inputs), every crop and livestock good, Beer, Wine, Yeast, Antibacterials, Vaccines, Wool, Silk, Fibre Crops, Leather Goods | nothing to build a recipe from |

### Specific gaps and contradictions

1. **Modules the recipes name that no document defines as buildable modules**: Separator, Contactor, Column, Electrolyser, Reactor, Crusher, Liquid filter, Particulate filter, Press, Machine Tool, Joining, Injection mould, Electric Condenser, Shaft furnace, Additive Works, Vacuum Pump (a module by decision 5, so Lighting G3, Optics G2–G3, Chips and X-ray name it as a required module, not an input), Cleanroom, Farm, Gasholder, Claus unit, hydrotreater. With decision 5 each of these also needs a construction cost in goods. Check each against [design/buildings-and-modules.md](design/buildings-and-modules.md) and give it a ladder there.
~~2. Alloys: goods or not?~~ resolved by the owner, see above.
3. **Copper twice**: section 2 keeps a Copper G1–G4 ladder whose grades are the same as Conductive Alloy G1–G3, after saying Conductor was renamed. One of the two should go.
~~4. Pipe twice~~ resolved by the owner, see above.
5. ~~Two goods on one grade~~ resolved for plastics and rubber: the polymers are examples, the grade is the good. Still open for PTFE, which Insulator G4, Piping and the fluorine chain name specifically, and for Magnetic Core G3 (GOES versus ferrite do different jobs).
6. **Grade is sometimes not a quality ladder**: Crude Oil (the text says so), Coal (routes differ by grade), Olefins (light versus heavy are different chemicals). These need an exact-grade input, which the recipe schema supports through `max_grade`.
7. **Byproducts named in one place only**: wood tar, light oil, coker naphtha, creosote, phenol, naphthalene, benzene, toluene, glycerine, lanolin, pomace, press cake, bagasse, bone, manure, fermentation CO₂. Some are folded into Aromatics, Tar or Animal Feed by a later sentence; the rest need the same treatment or a good.
8. **Catalysts**: nine named, "capital, not consumed", with a grade only for iron. They were added as nine goods; whether catalyst grade is a good grade or a recipe variant is open.
~~9. Salvage~~ resolved by the owner, see above.

## Suggested next step

Pick the first chain to make real rather than adding recipes across the board. The carbon and fuel chain (section 1) is the only one where goods, recipes, modules and byproducts are all written down, its modules (Retort, Condenser, Burner) already exist in the game, and it feeds the burners and process chambers that are being promoted now. It needs from the owner: quantities and durations per recipe, and a decision on `charcoal` versus Coke G1.

## Are we in a position to add recipes? (review, 2026-09-18)

**For single-building recipes fed from storage: yes. For the module chains the catalogue describes: not yet.** Three things are missing, in this order of cost.

### 1. What the simulation executes today

| Recipe field | State in the simulation |
| --- | --- |
| `consumes` with `min_grade` / `max_grade`, `produces` with a grade, `duration`, `labour`, `research`, `optional` inputs | work (`world_state.gd`, `graded_inventory.gd`); 60 recipes use them |
| `emits` | works: adds to the cell's pollution field; no recipe uses it yet |
| `capital`, `energy` | **a recipe that has either is refused** with "Requires tooling, capital or utilities" (`world_state.gd:966`). Catalysts, IPE, Tool as capital and every electric recipe depend on these |
| `required_modules` | **never read.** The one module chain (steel) is hard-coded in `industrial_modules.gd` (`supply`, `smelt`, `cast`, `cool`): `smelt` looks up its Heat Source, Carbon Source, Ventilation and Casting Mould by name. There is no general "this recipe runs on module A with B and C connected" |
| Gas and liquid between modules | not implemented: the boiler keeps its steam in a local buffer and the retort, condenser and all four burners have **no recipes** |
| `runs_per_unit`, `depreciation_per_run`, `energy_channels` | schema only |
| `perishable`, `decay_rate` | schema only, so none of the food chain's spoilage, Perished Food or freezing can run |
| Deposits | four resource types; none of the ores, limestone, salt, sand or crude the chains start from |

So today a new recipe can only be of the kiln / workshop / kitchen kind: one building, inputs from settlement storage, outputs to storage.

### 2. What the design still has to supply

- **Numbers.** No recipe in the catalogue has quantities, durations or labour. The existing 60 recipes give a house scale (1, 8 or 16 game-hours; 1–3 units in, 1–2 out) that can be proposed from, but they are the owner's to set.
- **Modules.** About twenty modules the recipes name have no definition, and since only the Compressor is a good, each needs a construction cost in goods.
- **Conflicts with recipes already in the game.** `coke_coal` and `coke_charcoal` turn coal or charcoal into **Coal G2**, which the catalogue now calls Lignite; `make_charcoal` makes `charcoal` on the **kiln** where the catalogue makes Coke G1 on a **Retort with a Condenser**; `heat_coal` burns Coal where the catalogue says Coal is never burned directly (Fuel Coal is).

### 3. Recommended order

1. **A generic module-recipe executor**: a recipe names its host module and the modules that must be connected by port class; inputs arrive from storage or from a connected module's buffer; outputs go to the host's buffer or out through a port. Re-express the steel chain in it first, so the existing tests prove it. This unblocks every chain in the catalogue and gives the retort, condenser and burners something to do.
2. **Carbon and fuel chain as the first content** (section 1 of the catalogue): its modules exist (Retort G1–G3, Condenser, Burner G1–G4), its recipes list inputs, outputs and byproducts, and it resolves the `charcoal` / Coke G1 and Coal-grade conflicts above. Needs numbers from the owner.
3. **`capital` and `energy`** in the simulation, before anything with a catalyst, a Tool requirement or electricity.
4. **Decay**, before the food chain.
5. **Deposits** for the raw inputs each new chain starts from.

What can be added right now without any of that: storage-fed recipes on existing buildings, for example Flux G1 (Limestone on a crusher-like building does not exist, so not even that), Lime mortar, Sawn Lumber on the Workshop, Bandage G1 and Clothing G1 on the Workshop, Preserved Meat by drying on the Oven. They would be real but isolated, and most still lack a source for one input.

