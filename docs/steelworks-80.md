# The dense steelworks on 80 by 80 m

The owner's plan of 25 December 2026. The "steel mill" command builds it (`scripts/cheats.gd`, `MILL`) and
`tests/dense_steelworks_test.gd` runs it. Every module touches its neighbour, so nothing has to be laid between them.

Tiles are 2 m, from the north-west corner of the plot. The third number is quarter turns.

| Module | Tile | Turn | Plot |
| --- | --- | --- | --- |
| Basic Furnace, north | 0, 0 | 0 | 20 x 24 m |
| Basic Furnace, south | 0, 28 | 0 | 20 x 24 m |
| Large Exhaust Chimney | 5, 13 | 0 | 10 x 10 m |
| Rudimentary Ventilation | 0, 18 | 0 | 20 x 20 m |
| Process Chamber | 10, 10 | 0 | 40 x 40 m |
| Heat Source, north furnace | 10, 3 | 0 | 20 x 14 m |
| Heat Source, chamber | 21, 0 | 3 | 14 x 20 m |
| Heat Source, south furnace | 10, 30 | 0 | 20 x 14 m |
| Injection Lance | 28, 0 | 0 | 12 x 20 m |
| Carbon Source | 34, 0 | 0 | 12 x 20 m |
| Casting wheel | 30, 10 | 0 | 20 x 36 m |
| Rolling Mill | 30, 28 | 0 | 20 x 24 m |
| Loose Store, four | 10, 0 · 15, 0 · 15, 37 · 22, 37 | 0 | 10 x 6 m |
| Exhaust Chimney | 10, 37 | 2 | 6 x 6 m |

Since 28 December a Rolling Mill stands in the place of Cooling, its Coolant Tank and the Liquid Storage. It takes the ingots while they
glow, so it must touch the casting wheel, whose outlet does not slide. To make cold Steel for Storage, build Cooling there instead.

The fumes of the north furnace and its two Heat Sources go through the Process Chamber to the Large Exhaust Chimney. The south furnace
and its Heat Source have the small one to themselves.

The Ventilation needs a cable or an Engine. A cable comes in from the west over the low strip in front of its fan and over the
south furnace's bins (`LOW` in `scripts/power_lines.gd`).

## The furnaces

`tools/blender/tall_furnace_builder.py` builds both from the approved 19 m furnace, enlarged evenly: 1.6 times for grade 1 (30 m)
and 2.4 times for grade 2 (45 m), with bricks at their real size. Both use the same 20 x 24 m plot.

Grade 2 is Tech Level 3 and has no brickwork (owner, 25 December 2026). It wears the grey steel plate, cooling rings and steel bins
of the prototype "furnace B" of 23 December, and leaves out the tanks that stood beside that one. Its hearth is pale refractory.

- There are two taps, south-east and north-east. The iron leaves by whichever is nearer the Process Chamber, so two unturned
  furnaces mirror each other. The other tap lets off slag into a pit (`Yard_slag_ne`, `Yard_slag_se`).
- `scripts/molten_runners.gd` lays the iron's trough. Run `tools/bake_molten_ways.gd` again after a change to the model.
- Slag goes straight to Storage. It has no port of its own yet.
- Workers may stand on any side, as at the modules. The first two places are in the south yard.
- Grade 2 is still a prototype without recipes.
