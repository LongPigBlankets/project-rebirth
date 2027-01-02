# The six sets in the game (2 January 2027)

Sixteen models: [Electrolysers](../electrolysers-in-game.jpg), [Granulators, Settling Tanks and Condensers](../granulators-settling-condensers-in-game.jpg), [Compressors and Drawing & Extrusion](../compressors-drawing-in-game.jpg). Tests: `tests/new_works_test.gd`, `tests/process_lines_test.gd`.

Every grade makes what the grade before it makes, twice as fast. What it adds needs its new equipment.

| Building | Grade | Tech Level | Hours to build | Adds |
|---|---|---|---|---|
| Electrolyser, 12 x 18 m | 1 | 2 | 48 | Copper G3, hydrogen, oxygen; Alkali G3 at half speed |
| | 2 | 3 | 72 | chlorine, Alkali G3; Copper G4 and Acid G3 at half speed |
| | 3 | 5 | 120 | molten aluminium, lithium, sodium, silver and gold in a hot cell; Copper G4, fluorine, Acid G3 |
| Granulator, 18 x 18 m | 1 | 2 | 48 | industrial and lithium salt, Alkali G2; helps with salvaged plastic |
| | 2 | 4 | 96 | Fertiliser G2, Alkali G4, grains of Thermoplastics G1 to G3 |
| | 3 | 6 | 144 | Fertiliser G3, Thermoset Plastics G2 in its fluid bed |
| Settling Tank, 20 x 26 m | 1 | 2 | 48 | all simple settling, diesel freshening |
| | 2 | 4 | 96 | Thermoset Plastics G4, polycarbonate, Alkali G3 from bauxite residue |
| Compressor, 12 x 18 m | 2, 3, 4 | 3, 4, 5 | 72, 96, 120 | recipes as before |
| Condenser, 12 x 18 m | 2, 3 | 4, 5 | 96, 120 | recipes as before |
| Drawing & Extrusion, 16 x 10 m | 1, 2, 3 | 2, 4, 5 | 48, 96, 120 | recipes as before, salvaged plastic, the plastics line from grade 2 |

**From the owner:** the Granulator's first grade at Tech Level 2; every Granulator dries Alkali G2, and Alkali G4 from the Tech Level 4 machine on; salvaged plastic in Drawing & Extrusion, at half speed alone and at full speed with a Granulator of any grade against it, without Waste Treatment.

**Provisional, and mine:** all other lines between the grades, all building costs, hours and unlocks.

What it changed in the earliest Tech Level at which a good can be made: aluminium's alloys with lithium or titanium, lithium, sodium and silver came at 2 and come at 4 now, gold and fluorine from 3 to 4, chlorine from 2 to 3, Fertiliser G3 from 4 to 6. Recovered plastics come at 2 instead of 4, and with them simple circuit boards and radios. No good has become impossible to make.

**How it works in the code:** `new_works()` in `tools/recipe_revisions.py` writes the split. A line may end in an edge with `optional` (`scripts/process_lines.gd`): without that machine the order runs at half speed instead of not at all. Metal, fire and melt lose their glow within 8 seconds when the work stops (`scripts/cooling_glow.gd`).

**Mended on the Condensers before they went in:** the inlet drains into the condensate tank, G2's catch pot stands above the drum's liquid, G3's cold machine has a grille for its heat, and its two solvent vessels are joined at the foot.

**In the works near camp** the repairable Drawing & Extrusion G3 takes one more row of tiles, so the belts beside it moved by one row.
