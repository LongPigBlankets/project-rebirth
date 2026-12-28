# Electrolyser: what the game has today

Worked out from the catalogue on 27 December 2026. Offsets are tiles of 2 m from the north-west corner: (east, south).

| Id | Tech Level | Plot | Height | Openings |
|---|---|---|---|---|
| electrolyser_g1 | 2 | 8 x 6 m | 5.5 | brine_in in liquid at (0, 1) west h 1.05; liquor_out out liquid at (3, 1) east h 0.65 |
| electrolyser_g2 | 3 | 8 x 6 m | 6.6 | brine_in in liquid at (0, 1) west h 1.05; liquor_out out liquid at (3, 1) east h 0.65 |
| electrolyser_g3 | 5 | 12 x 6 m | 6.0 | brine_in in liquid at (0, 1) west h 1.05; liquor_out out liquid at (5, 0) east h 0.65; feed_in in bulk at (0, 0) west h 1.3; offgas_out out exhaust at (4, 0) north h 3.2; inert_gas_in in air at (4, 2) south h 1.05; molten_out out molten_steel at (5, 1) east h 0.8 |

## Recipes, a batch

| Order | Grades | Takes | Makes | Works together with |
|---|---|---|---|---|
| Copper G3 · Basic electrolysis (Basic electrolysis) | g1, g2, g3 | 8 copper G2, 1 acid, 0.02 electricity | 8 copper G3, 1 toxic sludge | - |
| Molten Copper G4 · Electrorefine remelted stock (Electrorefine remelted stock) | g3 | 1 copper G3, 1 acid, 1 electricity, 1 heat G2 | 1 molten copper G4, 1 toxic sludge | - |
| Molten Aluminium · Primary aluminium (Primary aluminium) | g1, g2, g3 | 2 alumina, 0.1 flux G3, 0.2 electricity, 1 nitrogen, 0.4 coke G2, 0.1 tar G3, 1 heat | 1 molten aluminium | - |
| Molten Silver · Precious metals works (Precious metals works) | g1, g2, g3 | 1 silver ore, 1 heat G2 | 1 molten silver | - |
| Molten Gold · Refine gold concentrate (Refine gold concentrate) | g1, g2, g3 | 1 gold ore, 1 water, 1 acid G2, 1 heat G2, 0.01 electricity | 1 molten gold, 1 toxic sludge | - |
| Molten Lithium · Electrolyser (Electrolyser) | g1, g2, g3 | 1 lithium salt G2, 0.01 electricity, 1 heat | 1 molten lithium | - |
| Molten Sodium Metal · Electrolyser (Electrolyser) | g1, g2, g3 | 1 industrial salt, 0.01 electricity, 1 heat | 1 molten sodium metal | - |
| Hydrogen · Electrolysis · later (Electrolysis · later) | g1, g2, g3 | 1 water, 0.01 electricity | 1 hydrogen, 1 oxygen | - |
| Oxygen · Separate air (Separate air) | g1, g2, g3 | 1 air gas, 0.01 electricity | 1 oxygen, 1 nitrogen | - |
| Acid G3 · Specialist chemical works (Specialist chemical works) | g3 | 1 flux G2, 1 acid, 1 electricity | 1 acid G3, 1 toxic sludge | - |
| Alkali G3 · Chemical plant (Chemical plant) | g1, g2, g3 | 1 industrial salt, 1 water, 1 electricity | 1 alkali G3 | electrolyser → settling_tank (by liquor_out into feed_in) |
| Chlorine · Electrolyser co-product (Electrolyser co-product) | g1, g2, g3 | 1 industrial salt, 1 water, 0.01 electricity | 1 chlorine | - |
| Fluorine · Fluorine supply (Fluorine supply) | g1, g2, g3 | 1 acid G3, 0.01 electricity | 1 fluorine, 1 toxic sludge | - |

The pictures of the old models: `res://assets/buildings/electrolyser/electrolyser_g1.glb`, `res://assets/buildings/electrolyser/electrolyser_g2.glb`, `res://assets/buildings/electrolyser/electrolyser_g3.glb`
