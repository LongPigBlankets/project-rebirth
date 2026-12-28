# Condenser, G2 and G3: brief for the builder

![Free drafts, front and rear](draft.jpg)

Two grades on 12 x 18 m (today 6 x 6 m): Tech Levels 4 and 5, 13.1 and 17.7 m tall. G1 (`assets/buildings/retort/condenser.glb`) stays as it is. **Build to the mockups** `docs/plans/condenser-g2-mockup.jpg` and `-g3-` for finish and detail, to the draft `docs/plans/condenser_draft.py` for places and sizes. Where they differ, the draft wins unless this page says otherwise.

**Files.** `tools/blender/condenser_plant_builder.py` with a `_g3` wrapper, on `plant_kit.py`; models `assets/buildings/condenser_plant/condenser_g2..3.glb`; notes in `build.md` here. Do not touch the shared kit.

**The real machine.** An air-cooled condenser, as at power stations: vapour comes in through a thick pipe along the ridge, runs down inside sloping finned tubes, turns to liquid and gathers in a pipe along each eave. A fan in the gable blows air through. What drips down is parted by weight in a lying drum. The gas that is left goes through a water cooler and a column, at G3 through a cold tower that parts olefins.

**The mechanism: the large fan in the front gable** (3.6 m at G2, two of 2.8 m at G3), turning slowly enough to see the blades. Behind the drum's long pane two liquids lie one on the other, black below, amber above; their level may sway by 3 cm, if that is cheap.

**The outline is the tent.** It must never look like a house roof or solar panels: real round tubes standing off a dark ground, sloping beams proud of them, the thick ridge pipe with its flanges, a bent pipe in every bay.

## Places, metres from the south-west corner (x east, y north, z over the ground, slab top 0.25)

| Part | G2 | G3 |
|---|---|---|
| Tent | one, middle x 4.35, 7.3 m wide, y 1.25 to 13.15, foot z 5.4, ridge 10.75, five bays | two, middles x 3.16 and 8.84, 5.2 m wide, y 1.05 to 11.85, foot z 6.2, ridge 11.0, four bays |
| Floor and legs | dark steel, legs x 0.85, 4.35, 7.85 at y 1.5, 5.3, 9.1, 12.9 | pale beams, legs x 0.55, 6.0, 11.45 at y 1.3, 6.45, 11.6 |
| Vapour comes up | through the inlet drum (2, 15) | through the inlet body (1.95, 15), a branch to the second tent |
| Parting drum | x 10.05, y 1.7 to 9.6, z 2.15, radius 1.15 | x 9.75, y 2.2 to 10.2, z 2.35, radius 1.25 |
| Water cooler above it | z 4.85, radius 0.62 | z 5.0, radius 0.55 |
| Column | separator (10.05, 13.2), radius 1, 12 m | cold tower x 7.3 to 11.7, y 13.75 to 17.35, 16.6 m, corners cut 0.8 m; frosted plates behind panes on the south, east and north |
| Condensate tank | x 2.4, y 2.4 to 11.4 | x 2.5, y 3.6 to 11.2 |
| Others | two pumps, two small vessels under the tent, a day tank at the north edge | pump house, control cabinet, two solvent vessels at the north edge |

## Openings (exactly at the edge, z over the slab)

`gas_in` west y 15, 0.45 · `coolant_in` south x 7, 0.65 · `gas_out` east y 15, 0.45 · `liquor_out` east y 3, 0.65 · `condensate_out` north x 3 (G3: 2.6; bring it to 3 as well), 0.65 · `electricity_in` north x 9, 1.05. The same edges as today. Write tiles and heights into `build.md`.

## The way of every stream

Vapour: west edge, inlet drum, up behind the tent, ridge pipe, tubes. Liquid: eave pipes, down into the condensate tank (west slope) and the parting drum (east slope). From the drum tar and liquor go to the east edge; clean condensate goes from the tank through the pump and the small vessels to the north edge. Gas that is left: out of the drum's top, through the water cooler, column or cold tower, east edge. Coolant: front edge, up to the cooler, and back in the same pipe pair.

## Look

G2: stainless, white, dark steel; yellow only on rails and ladders; one teal motor. G3: off-white bodies with cut corners, brushed steel, pale beams, driverless; icy blue only behind the tower's glass. No purple, no terracotta. Amber and black only behind the drum's glass.

## Where the mockups are wrong

- Two workers stand in both: no people in the model.
- G3: a second pipe leaves beside `gas_out` at the tower's foot: there is only one.
- G3: the mockup's front pane is wider than the tower's flat front allows: use the draft's 2.4 m.
- The long pane's frame is one frame with four slim bars, all at one depth.

## Checks before you hand over

`--audit` without an open pipe end, `collisions.py`, three detail levels (the tubes are the heaviest part: the middle level may use a picture with normals, the far one flat walls), the fan free of its ring, pictures front and rear, close ones of: the gable with its fan, the ridge pipe with one bay's bend, the eave pipe, the drum's pane, the frosted panes, every pipe joint. A texture that differs between grades gets a name of its own, because the game shares materials by name. Then model and mockup side by side, compared shape by shape, and mend what differs.
