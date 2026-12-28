# Recipe rulings of 26 December 2026

The owner's answers to the 28 points in `manufacturing-open-recipes.md`, now in the game. Points the owner did not mention went in as proposed there. A batch takes an hour unless the table says otherwise. Quantities marked *mine* still wait for the owner.

## Copper has five grades

| Grade | Name | From |
|---|---|---|
| 1 | Recovered | 6 E-Waste to 1 Copper G1 + 3 Metal Scrap + 1 Salvaged Plastic; 4 old contacts to 2 (*mine*) |
| 2 | Fire-refined | 12 ore + 1 Medium heat to 6 molten + 6 slag; **12 Copper G1 + 1 Medium heat to 8 molten + 4 Metal Scrap**; 6 Copper G1 + 2 Vinegar to 4 + 2 Metal Scrap (*mine*) |
| 3 | Electrolytic, from Tech Level 2 | 8 Copper G2 + 1 Acid G1 + 0.02 MWh to 8 + 1 Toxic Sludge in Electrolyser G1 (*mine*) |
| 4 | High-conductivity | the old grade 3 |
| 5 | Oxygen-free or silver-bearing | the old grade 4 |

- Every use moved up one grade with it: Wire G2 and copper pipe take Copper G3, Wire G3 takes Copper G4.
- Copper Plates take Copper G2: 6 to 12. Copper Foil is made only from plates, 2 to 8.
- Casting and cooling take 8 at a time.

## Wood, leather and lime

| Good | Batch | Where |
|---|---|---|
| Sawn Lumber | 16 wood to 12 + 4 Forestry Waste, or + 4 Woodchips | Machine Tool G1 to G5 (`machine-tool.md`), at half speed in a Workshop |
| Leather G1 | 8 hides + 2 Vinegar (or 2 Acid G1) + 4 water to 4 + 4 Wastewater (*mine*) | Leather works; a Workshop takes 2 hours |
| Lime | 6 limestone + 1 Medium heat to 4 lime + 2 CO2 (*mine*) | Kiln |
| Cement G1 | 4 lime + 2 sand to 4 | Kiln, Crusher |
| Bricks | 12 clay + 1 Low heat to 12 (*mine*) | Kiln |

Limestone and lime are two goods in the game. The other input to lime is heat and the other output is CO2, as in a real lime kiln.

## Alloys

Owner, 28 December 2026: "multiple routes into each alloy grade. Process chamber should make all of those combos". Every grade now has two to four routes, and the Process Chamber of that grade runs all of them. A chamber one grade lower runs them at half speed.

| Grade | Routes (those that give a molten alloy also take High heat) |
|---|---|
| Durable 1 | steel + carbon; steel + ferromanganese; **iron + ferrochrome** (white cast iron) |
| Durable 2 | steel G3 + tungsten + carbon G3; tungsten + carbon + cobalt; Durable G1 + tungsten + ferrochrome; **steel G2 + ferrochrome + vanadium** (chrome-vanadium steel) |
| Durable 3 | silicon + carbon; Durable G2 + molybdenum + cobalt |
| Durable 4 | Durable G3 + diamond G2; tungsten + titanium + carbon G3 + cobalt |
| Flexible 1 | copper G2 + zinc; copper G2 + tin |
| Flexible 2 | Flexible G1 + tin; copper G3 + nickel; **copper G2 + aluminium** (aluminium bronze) |
| Flexible 3 | steel G3 + nickel; Flexible G2 + nickel + titanium |
| Flexible 4 | nickel + titanium; Flexible G3 + cobalt + molybdenum |

- The three in bold are new. Their amounts, one of each metal to one of the alloy, follow the older recipes and are *mine*, as are their grades.
- Lightweight, High-Temperature and Conductive Alloy already had two to four routes per grade and stay as they were.
- Stainless steel is High-Temperature Alloy G1 from steel + ferrochrome.
- The Rolling Mill keeps its rebar from Durable Alloy G2. All routes to a grade give the same good, so the mill also rolls white cast iron and carbide, which no real mill could.

Check: `tests/alloy_routes_test.gd`.

## Vinegar and acid

Owner, later the same day: "separate vinegar from acid and make acid have only 3 grades not 4". Vinegar no longer turns into acid.

| Grade | Name | From |
|---|---|---|
| 1 | Sulfuric | 6 gypsum + 1 carbon + 1 water + 1 High heat to 3 + 2 lime, in a Process Tower G1 from Tech Level 2 (*mine*); or the contact process from sulfur, as before, from Tech Level 3 |
| 2 | Hydrochloric | the old grade 3 |
| 3 | Hydrofluoric | the old grade 4 |

- Every use moved down one grade with it: electrorefining, batteries, fertiliser and sand washing take Sulfuric, gold refining takes Hydrochloric, optics, fluorine and synthetic cryolite take Hydrofluoric.
- The gypsum recipe is an addition. Copper G3 opens at Tech Level 2, and sulfur for the contact process comes only from oil and gas, later. Gypsum can be dug at Tech Level 2.
- Limescale cleaner was made with the old acetic acid. It now takes 1 Vinegar + 2 water + 1 bottle to 2, and no longer leaves Toxic Sludge (*mine*).

## Glass

1. At the start, 12 Broken Glass + 1 Medium heat make 2 molten glass, in a kiln or a furnace. Gathering 20 Broken Glass opens it, as before.
2. 2 molten glass make 2 Glass G1, or 4 Window Glazing (*mine*).
3. After 10 Glass G1, 12 sand + 2 alkali + 1 lime + 1 High heat make 12 molten glass (*the 12 is mine*).

Glass Cullet and the step that sorted it are gone.

## Tools

| Tool G1 | Makes |
|---|---|
| 4 wood + 2 iron | 4 |
| 4 wood + 4 iron | 8 |
| 6 iron + 12 Fasteners G1 | 12 |
| 8 Metal Scrap + 2 wood | 4 |
| 6 broken tools, Workshop only | 3, at full speed |

The first four are Machine Tool work, so a Workshop does them at half speed. Tool G2 takes steel; its Iron G2 route is gone.

## Electrical goods and windows

| Good | Batch |
|---|---|
| Electrical Components G2 from plates | 4 plates + 4 insulators + 8 Wire G2 + 24 Fasteners G2 to 8 |
| Wire G3 | 8 Wire G2 + 1 rubber to 8; 8 Copper G4 + 2 rubber to 24 |
| Window G1 | 4 glazing + 4 frames + 4 hardware + 12 Fasteners G1 to 4 |
| Window G2 | 6 glazing + 6 frames + 12 hardware + 18 Fasteners G2 to 6 |

## Rules

- **Heat** passes only between machines that touch, or through a pipe with steam. See `furnace-heat.md`.
- The Rolling Mill takes glowing ingots; from grade 2 on it also heats cold metal (owner, 28 December 2026, `module-footprints.md`). Motors count as palletised goods.
- Electric orders for G1 goods take 0.01 MWh and for G2 goods 0.02.
- Carbide can be made in Furnace G2. The newer copies of the G1 steel steps are hidden.
- Ore Beneficiation takes 12 Mixed Ore at a time and needs Hydraulic Equipment G1.

## Still odd

- Some old one-piece repairs cost more than a new piece, such as rebuilding a Magnetic Core. They were not on the list.
- The new amounts were run in tests, not played.

Code: `tools/recipe_revisions.py` (`shift_copper`, `materials`, `alloys`), `data/catalog/recipes.json` for the older recipes.
