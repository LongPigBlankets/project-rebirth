# Granulator: the build

Models `assets/buildings/granulator_plant/granulator_g1.glb` and `granulator_g2.glb`, builder `tools/blender/granulator_plant_builder.py` (with `granulator_plant_g2_builder.py`), motion `scripts/granulator_model.gd` (called by nothing). Two pictures of granules lie beside the models. Nothing is installed.

| Grade | Height (limit) | Near | Middle | Far | Parts that hang | Places cut | Open pipe ends in the audit |
|---|---|---|---|---|---|---|---|
| G1 | 16.6 m (17) | 124,013 | 51,859 | 20,748 | 0 of 2,913 | 682 | 1: the spin dryer's water outlet, which starts 28 cm inside the dryer |
| G2 | 20.5 m (21) | 129,792 | 58,850 | 21,437 | 0 of 3,562 | 746 | 1: the second lift's chute, which ends inside the silo |

Limits: 130,000, 60,000 and 22,000 triangles; G2 has 208 left in the near version. Pictures: `front_g1.jpg`, `rear_g1.jpg`, `front_g2.jpg`, `rear_g2.jpg`, `review.jpg` (beside the mockups), `lod.jpg` (near, middle, far; front and rear; now with the game's finish). Views `1:30/7 2:34/9`; the suggested `1:27/6 2:30/8` cut the stack off.

## Moving parts

Places in game axes from the middle of the plot (x east, y up, z south). The drum and the pinion turn about their own upright axis, which lies along (0.998, -0.061, 0), 3.5 degrees down to the east.

| Node | Pivot G1 | Pivot G2 | Motion |
|---|---|---|---|
| `GranulatorDrum`: shell, tyres, gear ring, seams, knockers, lip, lifters | (-5.15, 4.80, 5.50) | (-5.15, 5.05, 5.50) | one turn in 7 s; the north wall goes up |
| `GranulatorPinion` | (-0.352, 3.250, 7.289) | (-0.359, 3.384, 7.454) | against the drum, 80/13 (G2: 88/13) times as fast |
| `GranulatorBuckets`, behind the lift's window | (6.00, 4.20, 2.01) | (6.00, 3.60, 2.01) | up at 0.45 m/s, repeats every 0.5 m |
| `GranulatorFall`, grains from the lip onto the heap | (4.60, 4.20, 5.50) | (4.60, 4.45, 5.50) | down at 1.9 m/s, repeats every 0.36 m; fades with the speed, hidden at rest |

The bed in the drum and the heap stand still. The rollers under the tyres do not turn. The script tells the grades apart by the height of the drum's pivot: whoever moves the drum must change it there.

## Openings

`Port_slurry_in` (-9, 0.65, 6), `Port_powder_out` (9, 0.80, -4), `Port_heat_in` (9, 1.05, 0), `Port_ammonia_in` (-6, 0.45, 9): places and heights of the brief, the same at both grades.

## Checks on the final files

- **Audit:** the two ends in the table lie inside a machine, beyond the reach of the audit's search. What it marks as leaning or slanting are the steep chutes and branches that end on a header; what it marks as passing something are the pipes' own saddles, posts and curbs.
- **Collisions:** nothing hangs. I read the whole list, pairs between parts and pairs within one part, except 97 pairs within one part whose crossing is smaller than 9 cm. What is left are flanges in walls, chutes in floors and hoods, ties, frames and feet on what they stand on, grains in their heap.
- **Ends, a new test of my own:** round every pipe end 16 points look out in all directions, and every bar must have something other than itself at both ends. No pipe end is open except the openings of the plant. No bar ends free except the three spray lances behind the west hood's window, which are meant to.
- **Clearance** (`--cycle 7 --moments 24`, both grades): the drum touches the bed (lifters and lip), its rollers and the falling grains; the pinion's shaft sits in its bearing and gearbox. The buckets touch nothing.
- **Air round what turns** (measured on the near model): the tyres rest on their rollers; the soft lips of the two seal rings keep 3.4 to 4.0 cm. The thrust rollers are unchanged (the review measured 4.2 cm). Everything else that stands still keeps 5 cm or more.
- **Ladders:** the climber's space is free at every ladder (in caged ladders only the cage itself is in it).
- **Motion in Godot** (headless): axis, sense and gear ratio right (6.154 and 6.769), everything back in place after a stop, also when `fit()` is called while it runs.
- **Surfaces in one plane:** two specks of 50 cm2 at G1; at G2 18 places, together 0.37 m2, nearly all of them crossing bars of one grey in the cyclones' frame.

## Other than the mockup, as the task or the brief asks

- Drum's mouth: a real opening with lip, dark inside, lifters, and a slanting bed that fills about a fifth of the circle, low on the side the drum carries it up, instead of a flat speckled disc.
- G2: closed sulfur tank instead of a basket of granules; the round conveyor hangs from the crusher floor instead of ending in the air.
- The heap is broad with loose grains, not a cone; its tip stays 10 cm below the lip, and the steel slopes of the hopper show round it.
- No people.

## Other than the brief, my choice

- **Slab** 0.15 m instead of 0.25, as in the other sets.
- **G1's screen is open** and shows the grains on it; the mockup paints a closed box.
- **G2 screen house:** glass 0.45 m taller and roof higher, so that the grains on the screen can be seen; the lift's chute enters a dormer on the roof instead of a square collar. The lift's tie to the house sits lower, 0.6 m above its floor.
- **G2 cradle:** the closed head over the cradle is only 1.4 m long now (x 6.52 to 7.92), beside the drive; both roller stations are open.
- **Spin dryer:** its chute enters the glass hood through a steel panel in the east pane, at z 2.75.
- **Washer:** the overflow ends on the slurry tank at (1.86, 9.98, 0.65), not on the pipe.
- **Condensate pipe** runs at z 2.25 past the foot of the filter's ladder, at both grades.
- **G2 cutter:** the water returns into its east side (15.28, 0.88, 0.65) instead of the south side; there the pipe ran through the case.
- **G2 bed ladder** at x 10.92 instead of 11.2: the pipes for sulfur and wax pass there.
- **Drive:** motor and gearbox a few centimetres further out, for the 5 cm of air.
- **Drum:** light and dark on it are real gloss, not painted bands, which would turn with it. Its paint is a pale grey-white: pure white burnt out in the sun.
- **Not to be seen:** the long lance for sulfur inside the coating drum, and the electric coil inside the heater.
- **Middle version:** the ladders' cages are gone, at G2 too. **Far version:** thin pipes are square bars, and the ladders are two uprights.

## Unproven

- The model has not stood in the game: neither light at night, nor weather, nor the joining of its openings with neighbours is tested.
- The free way on foot to each ladder was checked in the draft, not again on the model.
- The speed of the drum (7 s) and of the buckets is a guess by eye, and I judged the motion from still pictures, not from a film.
- **Same ids as an older building:** the game already has `granulator_g1` and `granulator_g2`, 16 x 16 and 26 x 20 m, with models in `assets/buildings/granulator/`. The new models lie in `granulator_plant/`, so nothing is overwritten, but the installation has to change plots, openings, and the places in `scripts/main.gd` and `tests/` that name `granulator_g1`.

## Added to `plant_kit.py`

`rod` (a bar without ends), `gear` (toothed wheel), `spring`, `manhole` (bolted lid), `grains` (loose round grains, now balls with 20 faces). Only additions. `bolts` in the kit is unchanged; the low heads are a second shape in the Granulator's own builder. All four grades of the Contactor and all three of the Electrolyser were built again with the final kit: geometry, colours and materials are the same, byte for byte.

## Changed after the review

Light values are measured in the pictures, 0 to 255.

**Look, must**

1. G2 cradle: head cut away at both roller stations, closed pedestals with a hatch instead of the braced trestles, dark back wall and floor, lamplight, an oil unit with motor, filter and two pipes to the bearings.
2. Grains: balls with 20 faces everywhere; the screen of G1 has 5 per cent of its grains at 250 or more (63 before), mean 218.

**Look, should**

1. Heap: the flat floor of grains is gone; the heap runs down to where it meets the hopper, whose dark slopes stay in sight all round.
2. G2 fluid bed: the bed reaches the walls and goes down behind the sill, with a calm edge; it bubbles only in the middle. The stretched grains beside the dividing wall are gone too.
3. Glass hood: slanting light streaks on two panes (and on three of the cradle), sheet joints and a gradient on the inside of the north wall, dark ceiling.
4. Bolts: low four-sided heads in the flange's own steel, about 55 per cent as many; rivets on the drum likewise.
5. Gear teeth: dull material without gloss; the brightest tooth is at 144 (254 before).

**Look, could:** springs are rings with gaps; the air vessel stands at (3.45, 17.1) with its outlet to the west (the tip of the valve still crosses the round window); the far knockers are eight-sided in one dull grey; `lod.jpg` taken again with the finish.

**Engineering, must**

1. Cyclone inlets: flat-sided boxes that run into the wall along its tangent, the round duct flanged to the box.
2. G1 chute from lift 1: ends in an upright piece at x 12.66, z 13.97, inside the screen and clear of its wall.
3. G2 hot-air duct: a square steel neck at the heater (x 9.5 to 10.05, y 7.74 to 8.66) carries the round duct. Not moved to y 8.6: the steam pipe at y 9.0, z 3.68 stands in the way.
4. Washer's overflow: ends on the slurry tank.
5. Washer's pump: draws at z 1.05, below the water.
6. Hood legs: end at z 2.04 under a ring beam, outside the hopper.
7. Bag filter: the loose brace is gone.
8. G1 crusher floor: gap in the north rail at x 10.40 to 11.30 between two posts; the knee rail runs through below the chute.

**Engineering, should**

1. G1 strut under the gas duct: ends in a clamp on the straight duct, y 4.22.
2. Platform at lift 1's head: rail and knee rail on the south edge at both grades, on the north edge at G1.
3. G2 chute from lift 1: falls at about 50 degrees.
4. G2 filter ladder: the condensate pipe is raised to z 2.25, so the foot can be reached.
5. G2 spin dryer: the outlet starts at y 4.32, inside the cone.

**Engineering, could:** 1, 2, 3, 4, 5, 6, 8, 9, 10 and 11 are done. Not done: 7, the step-off at lift 1's head ladder.

**The coordinator's own points**

- Drum's mouth: dark opening, white bed, falling grains and heap are four separate things from the south-east; the bed is lost in the dark half a metre behind the lip.
- Pale coats: a step warmer and darker, and slightly different for silo, lift, cases and conveyor; in the sun about (200, 197, 180). The drum stays the whitest. The roof of G2's screen house was near white in the sun and is darker too.

**The same faults elsewhere, found by the new test and mended**

- Slurry inlet: the corner of pipe, pump line and flush was open; it is a three-way valve now.
- Slurry header on the west hood: thicker, with round blind flanges, so that its feed pipe and the three nozzles close.
- Pellet water's tank: its heating pipe began in the air and now branches off the steam pipe; the drain ends in a gully.
- Washer's gas duct, small-grain chute (G2) and cooler's return (G2): moved or carried on until the whole round end lies inside.
- Funnels under G1's heater duct and cold duct widened; the short ducts to the fluid bed run further into both walls.
- Ladders at the screen tower, lift 1's head and G1's bed: brackets reach a wall or post now.
- The heap no longer shows through the outside of the hopper.
