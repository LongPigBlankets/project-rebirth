# Goods catalogue: what is in the game, and what the design still has to say

Status on 2026-09-18, against [design/goods-recipes-catalogue.md](design/goods-recipes-catalogue.md).

## Owner decisions applied on 2026-09-18

1. **Salvage is the G1 rung** of the good itself, not a separate "Salvaged X" input: Motor, Engine, Hydraulic Equipment, Truck, Car, Electrical Components, Chips, Computers, Transformer, the three Robots, Drones, Communications Equipment, Armour, Melee and Ranged Weapons ("Salvaged and improvised"), and the fuels, where **Diesel G1 and Naphtha G1 are the stale fuel** and stale fuel recovery makes G2. `stale_diesel` and `stale_naphtha` are gone.
2. **Alloys are stocked goods.** The sentence saying otherwise is out of section 12.
3. **One Piping good**: G1 clay or lead · G2 steel or Thermoplastic G2+ · G3 Copper G3+ · G4 High-Temperature Alloy G2+. `plastic_pipe`, `copper_pipe` and `steel_pipe` are gone and section 10 points to Piping.
4. **Plastics have four grades.** The twelve thermoplastics and five thermosets are examples that guide the recipes for each grade (several recipes can make one grade). The PET carbonation rule is gone: either bottle works for every drink. Rubber reads the same way.
5. **Only the Compressor is both a module and a good**; the Compressor module costs that good plus other construction goods. Every other module is built from construction goods. `generator`, `pump`, `conveyor` and `vacuum_pump` are gone as goods; Motor, Engine, Drill, Lighting and Hydraulic Equipment stay as component goods because they are not modules.

## What was added

`python3 tools/seed_design_goods.py --write` maintains 216 catalogue goods and their grade rows in `data/catalog/goods.json` and `data/catalog/grades.json` (271 goods and 614 grade rows in total). The script's table is authoritative for every good tagged `catalogue`: a rerun rebuilds those rows, so removing or renaming a line there removes or renames it in the game data, while the game's own hand-formatted rows stay byte for byte.

- Every new good carries the tag `catalogue` plus a section tag (`fuel`, `metal`, `chemical`, `polymer`, `consumable`, `catalyst`, `petrochemical`, `construction`, `equipment`, `vehicle`, `alloy`, `part`, `electronics`, `crop`, `livestock`, `preserved_food`, `processed_food`, `fermentation`, `residue`, `textile`, `medical`, `robot`, `defence`).
- They are **inert**: no recipe makes or uses them, no deposit holds them, no settler need reads them. None carries the `food` tag, because that tag alone makes settlers eat a good.
- The Resources panel hides a catalogue good until the settlement holds, makes or uses some; "Show goods with none in the settlement" or the search box lists them all. `add <good> [quantity]` in the terminal works for every one of them.
- Six are waste goods (`spoil`, `black_water`, `slag`, `sour_water`, `oil_waste`, `perished_food`) and sit in the known-gaps ratchet of `tests/catalog_validation_test.gd` until they have sink recipes.

Goods the game already had keep their rows and only gained missing grades; a placeholder grade name (`G1`, `Standard`) was replaced by the catalogue's name (glass G1 is now "Bottle glass", armour G1 "Salvaged", ranged weapons G1 "Salvaged and improvised"): `coal` (G3, G4), `carbon` as Pure Carbon (G2–G4), `glass` (G2–G4), `concrete` (G2, G3), `fabric` (G2–G4), `leather` (G2, G3), `fish` (G2, G3), `mushrooms` (G2, G3), `armour` (G2, G3), `ranged_weapons` (G2–G4).

### Overlaps left for a design decision

| Game good | Catalogue good | Note |
| --- | --- | --- |
| `charcoal` | Coke G1 | both exist now; recipes still use `charcoal` |
| `iron`, `steel` | Iron G1–G3, Steel G1–G4 | the game's grade names differ (Cast / Forgeable / Refined / High-Purity; Basic / Standard / High-Quality / Precision) and iron has a fourth grade; left as they are |
| `parts`, `iron_parts`, `steel_parts`, `basic_tools` | the nine part goods, Tool G1–G6 | both exist |
| `plastic` | Thermoset, Thermoplastic, Salvaged Plastic | both exist |
| `fuels` | Diesel, Naphtha, Motor Spirit, Kerosene | both exist |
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
