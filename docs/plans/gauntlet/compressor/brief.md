# Compressor, G2 to G4: brief for the builder

![Free drafts, front and rear](draft.jpg)

Three grades on 12 x 18 m, the plot of the finished G1 (`assets/buildings/steelworks/salvage/compressor_beam.glb`, which stays as it is). **Build to the mockups** `docs/plans/compressor-g2..4-mockup.jpg` for finish and detail, to the draft `docs/plans/compressor_draft.py` for places and sizes. Where they differ, the draft wins unless this page says otherwise.

**Files.** `tools/blender/compressor_plant_builder.py` with `_g3`, `_g4` wrappers, on `plant_kit.py`; models `assets/buildings/compressor_plant/compressor_g2..4.glb`; notes in `build.md` here. Do not touch the shared kit.

## What it is

A great wheel in front drives pistons (G2, G3); at G4 fast motors drive four turbo stages and the wheel is a power store. Air is pressed twice, cooled between, dried and sent on. Owner, 28 December: "an oversized 4 fan setup with a widened rectangular funnel above instead of the smaller fans to give the building 7-10m more height and indicate the compressor nature. Otherwise we could increase the size of the snail" and "put the fans at the top of the funnel so they re visible".

| | G2, Tech Level 3 | G3, Tech Level 4 | G4, Tech Level 5 |
|---|---|---|---|
| Height | 13.35 m | 15.15 m | 16.95 m |
| Wheel, centre (6, 4.9, 3.0 to 3.2) | open, 5 m, six or more spokes, five belts to a teal motor | in a closed case behind a round window; its belt cover runs left | carbon wheel in a vacuum case behind a round window |
| Stages | one large piston left, one small right, y 8.2 | two rows, y 7.75 and 10.95 | four snail shells of 3.2 m, two shafts along x, y 7.6 and 11.0, each with its own motor in the hull |
| Coolers above | one | two | two |
| Air tank, back right | 10 m | 10.5 m | two slim towers with one walkway |
| Adds | | CO2 line along the front edge | runs without people |

**Moves:** the wheel and the four fans at every grade; at G2 also the belts' small pulley. The fans turn slowly enough to see the blades. At G3 and G4 the wheel turns behind really clear glass.

## The funnel, the building's mark

Louvred intake house, dark finned block on it, then a rectangular funnel that widens evenly to x 0.15 to 8.3, y 11.4 to 17.87. In its open mouth **four fans, two by two, 2.7 m across, level with the rim**, seen from above. Collars stay inside the funnel's walls. At G4 the funnel's corners are cut.

## Openings (exactly at the edge, z over the slab)

`electricity_in` west y 7, 1.05 · `air_out` east y 3, 1.05 (as at G1) · `coolant_in` south x 7, 0.65 · from G3 `gas_in` (carbon dioxide) west y 1, 0.45; `heat_in` south x 5, 1.05; `supercritical_out` south x 9, 0.65. Supercritical carbon dioxide leaves only by touch into the neighbour. Write tiles and heights into `build.md`.

## The way of every stream

Air: louvres of the intake house, through the filter, low pipe to the large stage; up into the cooler; down into the small stage; low pipe back to the finned block, whose fans take the last heat; tank; low pipe along the east edge; two dryers in turn; `air_out`. Coolant: front edge, pump, front cooler, at G3 and G4 on to the second. CO2: west edge, pump block, heater drum, front edge.

## Where the mockups are wrong

- Two workers stand in every one: no people in the model.
- G2: the switch cabinet's small second motor is not needed; the belts run from the teal motor to the wheel and nowhere else.
- G4: the pipe from the front cooler to the right-hand snail must end on the shell's middle, and the shell's outlet leaves at its rim.
- G3: the crank ladder at (7.56, 9.35) starts on the concrete base, not in it.

## Checks before you hand over

`--audit` without an open pipe end, `collisions.py`, three detail levels, wheel, belts and fans free of every wall while they turn, pictures front and rear, close ones of: wheel and window, one piston or snail with its pipes, the funnel's mouth from above, every pipe joint. A texture that differs between grades gets a name of its own, because the game shares materials by name. Then model and mockup side by side, compared shape by shape, and mend what differs.
