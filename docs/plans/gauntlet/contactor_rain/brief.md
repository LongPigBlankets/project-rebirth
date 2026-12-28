# Contactor as a glass rain tower: brief for the builder

![Free drafts, front and rear](draft.jpg)

The owner found the first Contactor too like the Gas Reactor. All four grades are drawn again as a **square glass rain tower**, and the owner has approved the four mockups `docs/plans/contactor-rain-g1..4-mockup.jpg` (28 December). **Build to the mockups** for finish and detail, to the draft `docs/plans/contactor_rain_draft.py` for places and sizes. Where they differ, the draft wins unless this page says otherwise.

What stays from the first design, `../contactor/brief.md`: the recipes of each grade, the way of every stream, the openings and the notes for the builder on ladders and pipes. Its outline, its dome, its bent pipe over the top and its purple are gone.

**Files.** `tools/blender/contactor_rain_builder.py` with `_g2`, `_g3`, `_g4` wrappers (`contactor_rain_g2_builder.py` and so on) as at the Electrolyser, on `plant_kit.py`; models `assets/buildings/contactor_rain_plant/contactor_rain_g1..4.glb`; motion `scripts/contactor_rain_model.gd`; notes in `build.md` here. **Do not change `tools/blender/contactor_plant_builder.py`:** it draws the first version, and the Electrolyser and both Granulators borrow its parts (`con.beam`, `con.FADE`, `con.weighted` and more). Import it for the same purpose, as `electrolyser_plant_builder.py` does. The old models in `assets/buildings/contactor_plant` stay as they are. Do not touch the shared kit.

**The mechanism: falling rain** behind real panes. Inside stand grey wet packing, thin slanting mist sheets and thousands of drops. The rain is one sheet (or two) of drops that sinks by exactly one pattern length and starts again; head and basin hide both ends. The blower turns with it. Nothing else moves, except the big cooler fans if they are cheap.

## The tower

Centre (4.3, 9.4), frame half width 2.75 m, all grades. Heights over the ground: 13.5, 15.1, 19.6 and 22.4 m.

| Grade | Frame | Glass | Head |
|---|---|---|---|
| G1, Tech Level 2 | old timber, leaning in slightly to the top | south and east: salvaged windows of every size in many faded colours, odd sheets between; north and west boarded | plank head with slats, gallery with railing |
| G2, Tech Level 3 | white steel | three panes a storey, four storeys, north closed | white louvres |
| G3, Tech Level 4 | stainless | larger panes, five storeys | white, taller |
| G4, Tech Level 5 | off-white lattice, **square with four cut-off corners** | two stages, one on the other | cut corners as well |

**G4's corners are the owner's own wish:** "give it chamfered corners at the higher grade. This should show as cut off corners on the main building". The cut goes through basin, glass, frame, belt and heads: K = 0.8 m on the lower stage, 0.58 on the upper. It must read as a square with cut corners, not as eight equal sides.

Other places are in `g1()` to `g4()` of the draft, in metres from the south-west corner. The two side columns keep the places of the first design: drum or guard bed at (10.2, 9.4), stripping column at (10, 13.2).

## Openings (exactly at the edge, z over the slab)

`gas_in` west y 5, 0.45 · `gas_out` east y 5, 0.45 · `media_in` south x 7, 0.65 · `liquor_out` east y 3, 0.65 · `spent_out` north x 1, 0.65 · from G2 `heat_in` north x 7, 1.05 and `carbon_dioxide_out` north x 5, 0.45. Write tiles and heights into `build.md`.

## Look

White, off-white and steel; **water is the only colour** at G2 to G4. No purple, no dome, no terracotta. G1: old timber, grey-brown brick, rusty and many-coloured recovered metal and window frames. Glass is really clear, with the packing and the drops behind it lit: nothing opaque or milky. No people in the model.

## Known faults of the drafts, to mend

- G4: the lowest ladder at (11.2, 15.03) touches the stripping column's foot: move it 0.3 m north or east.
- G1: the gallery's railing needs a gap where the ladder arrives.
- A picture that shows the same texture name in two grades must carry two names: the game shares materials by name, and the second grade would show the first one's picture.

## Checks before you hand over

`--audit` without an open pipe end, `collisions.py`, three detail levels, one frame loop of the rain without a jump, pictures front and rear, close ones of: the glass front, the basin's rim, G4's cut corners from above, every pipe joint. Then model and mockup side by side, compared shape by shape, and mend what differs.
