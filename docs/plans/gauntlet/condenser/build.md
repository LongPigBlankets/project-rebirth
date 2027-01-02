# Condenser, G2 and G3: the build

**In the game since 2 January 2027:** see [`../installed.md`](../installed.md).

Models `assets/buildings/condenser_plant/condenser_g2.glb` and `condenser_g3.glb`, builder `tools/blender/condenser_plant_builder.py` (with `condenser_plant_g3_builder.py`), motion `scripts/condenser_plant_model.gd`. Places after `brief.md` and `docs/plans/condenser_draft.py`, finish after the mockups.  Pictures: `front_g*.jpg`, `rear_g*.jpg`, `review.jpg` (beside the mockups), `lod.jpg` (near, middle, far).

| Grade | Height | Near | Middle | Far | Parts that hang | Places cut |
|---|---|---|---|---|---|---|
| G2 | 13.10 m | 109,646 | 35,631 | 12,894 | 0 | 190 |
| G3 | 17.74 m | 128,411 | 40,911 | 14,859 | 0 | 183 |

Limits: 130,000, 60,000 and 22,000 triangles. G3 is 4 cm taller than the brief's 17.7 m. The cuts between different parts were read through; those left are meant: pipes in vessels and walls, fins on their tubes, beams in the floor, feet, cables in legs.

## Openings
Tiles are 2 m, counted east and south from the north-west corner. **Heights count from the ground**; the kit's slab is 0.15 m thick. The same at both grades.

| Opening | Place | Tile | Height |
|---|---|---|---|
| `gas_in` | west, y 15 | (0, 1) | 0.45 |
| `coolant_in` | south, x 7 | (3, 8) | 0.65 |
| `gas_out` | east, y 15 | (5, 1) | 0.45 |
| `liquor_out` | east, y 3 | (5, 7) | 0.65 |
| `condensate_out` | north, x 3 | (1, 0) | 0.65 |
| `electricity_in` | north, x 9 | (4, 0) | 1.05 |

## Moving parts
`CondenserFan1` (eight blades at G2, seven at G3) and `CondenserFan2` (G3): 2.2 radians a second. `CondenserLevel`: the two liquids behind both windows of the drum rise and fall together by 3 cm. All start and stop within 4 s; `rest()` puts everything back exactly as drawn; the pose depends on the clock alone.

## Checks
- **Clearance** (15 moments of 20 s): the fans touch nothing. `CondenserLevel` touches its frames, as meant: the picture runs on behind them, so that no edge shows when it moves.
- **Motion script** run in Godot without a window: idle stays still, runs up, runs down, same clock gives the same pose, rest gives the drawn pose.
- **Audit**: no pipe end left open. No slanted pipe. Two lines about angles: `inlet2` (G2) meets the round inlet drum square on, the tool measures against a rib beside it; `coolant` (G2) enters the cooler 7 cm below its middle, to clear the floor's beam. The THROUGH and SIDE lines are bends that join the ridge pipe, and tees.
- **Three distances** looked at in Godot (`lod.jpg`): outline, colours, fans and windows hold.
- **Close pictures** looked at: gable and fan, ridge pipe with one bay's bend, eave pipe, both windows of the drum, frosted panes, shared plate in the valley, pumps, coolant pipes, column top, tower roof, inlet, solvent vessels, cold machine.

## Where it differs from the draft
- **G2 floor** x 0.12 to 8.98, with a landing behind the tent, a ladder and a door in the rear gable. The column's walk is a little smaller, so that the outlet pipe passes it. The small vessel by the column is now a catch pot at (8.62, 11.2) that returns the column's drops to the drum. The second pump is a reserve pump in dark grey, because only one motor may be teal.
- **G3 legs** at x 0.6, 6, 11.4; the middle one stands on the pump house's roof. **Drum** at x 9.70, so that its window clears the leg. The tower's windows lie back in the wall. The inlet body is narrower, so that the condensate pipe runs straight to x 3. The draft's condensate box is left out. Solvent vessels 1.28 m across.
- **Both**: coolant goes in and comes back through one flange block. Drum feet moved away from the liquor outlet. The bends leave the ridge pipe sideways and drop straight into the headers.

## Where it differs from the mockups
- No people; no second pipe beside `gas_out`; four wall boxes at G3 (three on the legs, one on the tower), each with cables that end at its foot.
- The bends at the ridge are plain quarter bends, not swan necks; the headers lie a little lower.
- G3 fins are paler than in the mockup: the brief asks for pale satin aluminium, lighter than the vapour pipes. Fan blades are pale grey, so that one sees them turn.
- G3 tower window: darker, thicker frame; the plates look bluer.
- G2: no safety hoops on the column's ladder. Slab cleaner, no stains.

## For whoever installs it
- `scripts/shared_finish.gd` already has a `PAINTED` entry "CleanEnamel" for `condenser_g2` and `condenser_g3`; these models have no such material, so it does nothing.
- The game lays its wear over every material whose name does not begin with `Machine_`. On thin fins that looked like mould, so tubes, fins, blades and the two painted pictures are named `Machine_Condenser...`.
- The frosted plates and the liquids give a little light of their own (0.10 and 0.50), judged on the picture stage only.

## Still weak
- G3 is 1,600 triangles under the near limit: there is no room for more detail.
- The frosted plates come out nearly white in full sun. Under the game's light, and at night, they are not checked.
- The cold machine's box at G3 stands 33 cm into the tower's wall and foot ring, as if built onto it.
- The long bottom edges of the tents show a dark wedge at the corners, where the ground under the fins runs on past the rounded front plate.
- The fans are the only thing that moves plainly; the 3 cm of the liquids are hard to see.

## After the review
- **G3, the three serious points:** the cross tubes over the fins are gone (they ended open and led nowhere), the dark sheet under the fins no longer sticks out at the corners, the rod round each front plate clears the fan's collar.
- **G3's fins and fans** have dark roots and bright rims now, as in the mockup. They are darker than the brief's "pale satin aluminium"; the approved mockup decided.
- **Also mended:** the flange that touched the rear fins, the two solvent vessels' foot rings (G3); fan blades of metal, a blue motor on the reserve pump, a safety cage on the column's ladder (G2).
- **Now:** G2 110,090 triangles close up, G3 127,931 (limit 130,000); middle and far as before. Nothing hangs in the air (190 and 180 places cut), nothing outside the plot, no open pipe end reported.
- **Not repeated:** the pictures of the three distances (`lod.jpg` shows the paler fins) and the clearance of the turning fans.
- **Mended on 2 January 2027, before the set went into the game:** points 6 to 9 and 11 of the review's second list. The inlets drain into the condensate tank, G2's catch pot is taller and its pipes lie above the drum's liquid, G3's solvent vessels are joined at the foot, the cold machine has a grille, `gas_out` has a flange on the wall. G2 now has 111,736 triangles close up, G3 129,567.
- **Left as they are:** no valves on G3's coolant pipes, and the frosted plates a little darker from the middle distance.
