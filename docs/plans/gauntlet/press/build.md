# Press, grades 1 to 4: the build

![All four, front and rear](models.jpg)

Models `assets/buildings/press_plant/press_plant_g1.glb` to `_g4.glb`, builder `tools/blender/press_plant_builder.py` with a wrapper for each grade from 2 to 4, motion `scripts/press_plant_model.gd`. The old 6 x 3 m Press in `assets/buildings/press/` is untouched and still the one in the game.

| | Height | Near | Middle | Far | Surfaces |
|---|---|---|---|---|---|
| G1 | 13.4 m | 52,194 | 18,072 | 7,340 | 27 / 27 / 26 |
| G2 | 12.97 m | 58,782 | 28,304 | 6,606 | 20 / 19 / 18 |
| G3 | 15.32 m | 42,038 | 24,782 | 6,234 | 18 / 18 / 18 |
| G4 | 17.44 m | 62,140 | 29,474 | 7,012 | 19 / 19 / 17 |

Limits: 90,000, 36,000 and 12,000 triangles. Build again with
`python3 .claude/skills/project-rebirth-module-blender/scripts/module.py build press_plant press_plant_g2 press_plant_g3 press_plant_g4 --out assets/buildings/press_plant`.

Seen from near, middle distance and far: [`lod.jpg`](lod.jpg). The four `.glb.import` files switch off Godot's automatic mesh LODs, as at the Rolling Mill; keep them.

## Materials and finish (third pass, 28 December)
![Grades 2 to 4, before and now](finish.jpg)

Owner on the second pass: "g3 and g4 dont need to be that grimy. G2 needs fewer panels and less rust. Only a little bit." So Grade 2 has one tall plate on each column face, one wide plate on the crown and the bed, and a trace of rust; Grades 3 and 4 are clean. Grade 1 stays as it was.

Then: "g3 still has too many plates with screws", with Machine Tool Grade 4 as the target. Grade 3 now has one white shell on each face of a column and of the crown, a small pale screw in each corner, dark bands between the shells, a drum roof of six plates instead of twelve, and no rows of rivets on the ram, the cabin or the drum ([comparison](g3-shells.jpg)). This departs from the mockup on purpose.

`tools/blender/press_finish.py` paints the Press's own pictures and `wear_kit.py` the shared ones, once, when they are missing; delete a picture to have it painted again.

| Picture | What it is for |
|---|---|
| `press_salvage` (G1), the shared `advanced_plates` (G2 to G4) | sixteen worn plates of 2.4 m, four kinds by four samples. Every flat plate gets one of them, with its outer 0.16 m at true size, so chips, bolt rust and dirt sit on the real edges of that plate |
| `press_worn_old` (G1), the shared `advanced_paintused` (G2) and `advanced_paintneat` (G3, G4) | the same paint for round and small parts |
| `press_yard_g1` to `_g4` | the slab of each grade, with oil under its own machines; the footings use it too |

- At G1 walls over 3.9 m tall are made of several plates with a lapped joint; floors and tops are plates of about 2.4 m.
- Colours moved towards the mockups: G2 greyer blue, dark gear cases and hub, worn grey steel for the ring; G3 warm covers on darker grey; G4 ivory in place of white.
- G4 also got fine seams with small bolts, lit work lamps in front of the glass, two switch boxes with conduits, darker windings.
- **When these go into the game:** `scripts/shared_finish.gd` lays its own wear over materials it does not know. The shared pictures start with `Advanced_` and are known; the Press's own (`Press_Yard`, `Press_Salvage`, `Press_Paint`) are not. Add the prefix `Press_` to those that `building_finish.gd` treats as finished, or the wear is drawn twice.

Checked again after this pass: loose parts (only the known false alarms: caps on flat faces, a fan on its hub, a bar on its rollers, lamp faces), 64 moments of the motion for each grade, and the middle and far versions.

## What differs from the mockups on purpose
- Owner, 28 December: no ladders at G3 and G4; the tyre mould of G1 is larger and has no roof.
- G1: the lying wheel goes down with the screw and the ram, so its hub must clear the deck. The ram therefore hangs 0.64 m over the piece, lower than in the picture.
- G1: grey-brown brick for the furnace. G2 and G4: no gas cylinder beside the workers. G3: the conveyor ends at the plot's edge. G4: seven argon bottles and the conveyor at the back.

## Moving parts
One piece gets three blows, leaves by the chute to the conveyor, and the next one comes in from the heater: 16 seconds in all. The pose depends on the clock alone; at 0 everything stands as drawn.

| Node | Grades | Motion |
|---|---|---|
| `PressRam`, `PressPiece` | all | the ram goes down 0.64 m (G1) or 0.92 m to the piece and then on as the piece gets thinner |
| `PressWheel` | all | G1: turns and goes down with the ram, one turn for each 0.24 m. G2 to G4: the ring turns in its place, one turn for each 0.30 m |
| `PressShaft`, `PressPulley`, `PressEngine` | G1 | turn all the time; the shaft slides 6 cm, so that the west disc drives the wheel down and the east disc brings it up |
| `PressMould`, `PressCrank` | G1 | the lid closes on the tyre once in a cycle; the bolt maker's wheel turns |
| `PressPinion1`, `2`, `PressPunch` | G2 | the pinions turn six times as fast as the ring; the punch strikes 1.25 times a second |
| `PressArm`, `PressFan` | G3 | the arm draws back 0.62 m before the first blow and returns for the next piece |
| `PressRobot1`, `2` | G4 | turn 31 degrees aside before the first blow and come back for the next piece |

The finished piece tips onto the chute and is gone when it touches the conveyor.

`PressHoist` (G2) is a part of its own but stands still.

Not checked: the models in the running game, night light, and the motion as a film. Only single moments of it were photographed, and 64 moments of each cycle were tested for parts that hit each other.
