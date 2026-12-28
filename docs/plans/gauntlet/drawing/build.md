# Drawing & Extrusion, grades 1 to 3: the build

Models `assets/buildings/drawing_plant/drawing_g1.glb` to `_g3.glb`, builder `tools/blender/drawing_plant_builder.py` with the wrappers `drawing_plant_g2_builder.py` and `_g3_builder.py`, motion `scripts/drawing_plant_model.gd` (called by nothing). Seven pictures `drawing_*.png` lie beside the models. The shared kit and the other builders are unchanged. Nothing is installed.

| | Height (brief) | Near | Middle | Far | Surfaces | Parts that hang | Places cut |
|---|---|---|---|---|---|---|---|
| G1 | 8.72 m (8.8) | 66,739 | 22,304 | 10,246 | 37 / 36 / 35 | 0 | 171 |
| G2 | 16.37 m (16.4) | 67,812 | 23,387 | 11,654 | 34 / 34 / 26 | 0 | 201 |
| G3 | 23.89 m (23.9) | 73,033 | 22,064 | 10,464 | 34 / 34 / 33 | 0 | 231 |

Limits: 130,000, 60,000 and 22,000 triangles. Pictures: `front_g1..3.jpg`, `rear_g1..3.jpg`, `review.jpg` (beside the mockups), `lod.jpg` (near, middle, far).

**Keep the three `.glb.import` files.** They switch off Godot's automatic mesh LODs (`meshes/generate_lods=false`), as at the Settling Tank and the salvage Granulator, so that strands and coils are never thinned out.

## Moving parts

Pivots in game axes from the middle of the plot (x east, y up, z south). The pose depends on the clock alone; at 0 everything stands as drawn. The constants in the script repeat sizes from the builder: change both.

| Node | Pivot | Motion |
|---|---|---|
| `DrawingDrum1..` 4 at G1, 5 at G2, 6 at G3 | in a row at z 2.7 (G3: 3.0) | upright axis; each pulls the wire 1.16 times as fast as the one before |
| `DrawingWheelTop`, `DrawingWheelLow` | G1 (5.35, 7.17 / 2.32, 3.24), G2 (6.1, 14.24 / 2.75, 2.93), G3 (6.1, 21.45 / 3.3, 2.92) | with the wire of the last drum: 0.8, 1.2, 1.5 m/s |
| G1 `DrawingCarriage`, `DrawingChainTop/Low`, `DrawingGear`, `DrawingPinion`, `DrawingIdler`, `DrawingRod` | bench at z -0.55, gear at z -2.45 | 23 s: the chain draws the carriage 4 m east and the rod through the die (14 s), the rod falls into the trough, the carriage returns. The motor therefore runs both ways |
| G2 `DrawingRam`, `DrawingLoader`, `DrawingBillet` | (0.75 / 0.23 / 0.23, 3.05, -0.75) | 21 s: the ram presses 1.38 m; the loader sinks, backs 2.45 m into the oven, brings the next billet |
| G3 `DrawingRam`, `DrawingBillet`, `DrawingBilletNext`, `DrawingRobot`, `DrawingRobotArm`, `DrawingRobotHand` | press axis 4.55 up, shoulder (0.18, 7.3, -1.0) | 18.5 s: the ram presses 1.15 m, the robot fetches the next billet from the glowing hatch. The pressed billet, out of sight, comes back through the glow as the one after |
| G3 `DrawingReel`, `DrawingFan` | (-6.64, 3.15, -1.3), (3.1, 8.36, -1.55) | 1.7 and 9 radians a second |

## Openings

All grades, game axes: `Port_solids_in` (-8, 0.8, -4), `Port_goods_out` (8, 0.8, -4), both on the back edge.

## Checks

All on the final models, except that the last change of the script (G3's billet) came after the cut test, which does not use it.

- **Collisions:** nothing hangs. I read the cuts between different drawings: shafts in bearings, rods in glands, pipes and beams entering what they meet, belts on casings, walls that join. The wire leaves the drum guard of G2 and G3 straight through the end pane; no slot is drawn.
- **Audit of pipes:** nothing loose or leaning. It says little here: it follows only pipes drawn with the kit's own function, none at G1, 15 at G2, 1 at G3.
- **Ends of rods, wires and pipes, a test of my own** that makes up for this: 151, 200 and 185 lines, both ends each. 11, 9 and 2 ends touch nothing at their middle; all are meant: ends of beams, rods lying on supports, the cold ends of heated bars, capped shafts and headers.
- **Clearance** over a whole cycle: G1 46 moments, 14 pairs touch; G2 63 and 4; G3 74 and 9. All are bearings, chains on wheels, rod in trough, ram in gland or on billet, robot joints, and the billet passing the hatch's glow. **The drums touch nothing; the wheels only their shafts.**
- **Motion in Godot** (headless): the rest pose equals the file, everything stops and returns to it exactly, slides close their loop. No jumps: fastest slides 3.9 m/s (the falling rod), 1.5 and 1.0. The robot's joints stay together.
- **Strands at a distance:** 5 / 7 / 8 are drawn in the middle version and 3 / 4 / 5 in the far one, thicker. With the camera moved by quarter pixels, a box of 4.4 x 3 m round the harp changes its brightness by under 1 %, its worst row by 2.4 %. The box includes background, so the strands alone change somewhat more.
- **Eye:** close pictures of coils, drums, harp wheels, press and joints, and three moments of each cycle.

## Other than the mockups

- No people. G3 has cameras on short masts and a terminal at the gallery instead.
- G1: one trolley on each hoist, the west one clear of the hot coil; the second hoist and the ladder stand apart.
- G2: the wire runs to the harp's lower wheel and ends in a coil. Clearer panes at G2 and G3.
- G3: louvres and a hatch on the tower's east side.

## Other than the draft, my choice

- G1: seven strands instead of six; two chains, one on each side of the rod, so that the rod is seen.
- G2: the oven's door stands over the loader, the chamber is deep enough to hide the next billet, and two oil lines run from the pump house to the door's lift.
- G3: the robot hangs from the roof and takes billets from a glowing hatch in a brushed steel wall; the press rods stand closer together, to clear the sloping window; the platform carries cabinets and the wire's guide wheels.

## For the game's texts

- The coils soften the iron rod, they do not melt it. Only the plastic melts.
- G2's harp has no way up: its upper wheel comes down for repair.

## When installed

The plot grows from 12 x 6 to 16 x 10 m, ports move to the back edge, G1's shaft port gives way to its own motor, and salvaged plastic comes in. Nothing is taken away from today's recipes.

## Weak or not proven

- The models have never stood in the game; all pictures are from the photo studio. Nothing calls the script, and all speeds are mine.
- **From the game's usual side (south-east) the harp stands in front:** it hides part of the drums' east end, at G2 and G3 also part of the press. The mockups look from the south-west. G1's coils are seen from both.
- G1 has 37 surfaces near, among the most of all sets: many old materials.
- The studio's light is stronger than the mockups', so cream and steel come out paler.
- Flat brushed steel (G2's trough and hood, G3's bay wall and roll door) uses the Granulator's banded plates, not the newer `steel_face` of the Contactor.
- Coil, billets and hatch glow steadily; they do not dim when the works stands still.
- The number of strands drops visibly when the middle version changes to the far one, if one looks for it.

## After the review
- **Serious points mended:** G2's pump house no longer has a door that opens into the air 6 m up. G3: two flat grey "roof lights" are gone from the rear roof, the cabinet on the tower stands on a base that covers the roof's edge, and the robot has an orange of its own with a little light (`Drawing_Robot`), because in the shade behind glass it looked like terracotta.
- **Cheap ones taken along:** G3's tower door that opened against the goods line, G2's last die ring at the place where the wire leaves, a post behind G2's louvre, the lowest ring of G1's tub, an upright on every corner of the dark bands, and a wider way to G1's drive house (0.54 m).
- **Now:** 66,747, 68,630 and 74,161 triangles close up; middle 22,304, 23,929 and 22,644; far 10,246, 11,652 and 10,394. Nothing hangs in the air (173, 218 and 250 places cut).
- **Pictures** beside the mockups from the same side: `compare.jpg`.
- **Not repeated:** clearance and motion checks (no moving part changed its shape) and `lod.jpg`. **Left as they are:** the review's other points, among them no water supply or drain for the cooling baths and no visible drive for G1's drums.
