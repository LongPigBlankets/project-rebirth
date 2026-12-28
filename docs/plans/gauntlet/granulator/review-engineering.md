SEND BACK

Engineering review of the Granulator, G1 and G2 (stage 5). Places are plot metres: x east, y north, z up. "Line" is the line in `tools/blender/granulator_plant_builder.py`. Eight musts; each is a local change to one pipe, strut or post, and none moves a machine.

## Must

1. **G1, G2: both gas inlets of the cyclones end beside the cyclone, not on it.** G1 at (5.52, 6.06, 11.2), radius 0.42, and (3.62, 6.06, 11.2), radius 0.36; G2 at (5.52, 5.99, 12.8), radius 0.48, and (3.62, 5.99, 12.8), radius 0.42. The west part of each round end stands open next to the curved wall, with a gap of up to 0.3 to 0.5 m, and the flange hangs there as half a ring. Seen from the west and from the front left. Right: a flat-sided inlet box on each cyclone that runs into the wall along its tangent and closes against it, with the round duct flanged to the box; or the duct moved towards the cyclone's middle (offset at most cyclone radius minus duct radius) and carried on until its whole end is inside the wall. (`dust()`, lines 603 to 610)
2. **G1: the chute from lift 1 ends half outside the screen.** Mouth at (12.95, 7.4, 13.9). The end is cut square to the slope, so its lower half and the flange stand outside the screen's east wall (x 13.0), as far as (13.33, 7.4, 13.7), and the wall (top at z 14.05) runs up through the mouth. Grains sliding on the chute's floor would fall down outside the screen, and the stiff chute is cut by a trough that shakes. Seen from the front. Right: the whole mouth inside the wall and clear of it, for example ending in a short vertical piece at x 12.6 or less with the slope's underside above z 14.1 at x 13.0; or a fixed inlet box as on G2. (`lift1()`, line 514)
3. **G2: the hot-air duct leaves the heater over the cut corner of its case.** (9.88, 8.2, 3.9), radius 0.40. The flat east wall begins only at y 8.10, so the duct's southern part (y 7.8 to 8.1) and its flange (to y 7.7) stand up to 0.27 m off the wall, open. Right: duct axis at y 8.6 or more, or no cut on that corner, or a square steel neck as on the glass hood. (`heater()`, lines 663 to 677)
4. **G1, G2: the washer's overflow ends open in the air.** (0.7, 9.64, 0.65), 0.12 to 0.2 m short of the slurry pipe, whose corner is rounded away at that place. Plainly seen from the west edge. `build.md` reports no loose ends; the audit lists this one only as "LEAN 47". Right: end it on a straight part of the slurry pipe with a real tee, or on the tank with a flange. (`exhaust()`, line 640; `slurry()`, line 433)
5. **G1, G2: the washer's pump draws from above the water.** Suction at (1.35, 16.95, 2.4), but the open overflow at (1.35, 15.05, 1.6) keeps the water at z 1.6, so the pump would draw gas. Both pipes are visible on the tower. Right: suction at z 0.8 to 1.2. (`exhaust()`, lines 639 and 640)
6. **G1, G2: the glass hood's legs run up through the hopper and stick out of the grains.** Tops at z 2.32, grains at z 2.12: about 0.2 m of square post shows inside the glass at (13.6, 1.9) and (13.6, 5.1), G2 (13.6, 1.7) and (13.6, 5.3). The leg at (15.35, 1.9), G2 (15.35, 1.7), also breaks out through the sloping skirt. This is the place everybody looks into. Right: legs that end under the skirt (z 2.15 or less) and outside the hopper, or that carry a ring beam or brackets. (`east_hood()`, line 397)
7. **G1, G2: a loose brace under the bag filter.** G1 from (4.73, 10.83, 0.5) up to (4.73, 9.37, 3.6), G2 from (4.63, 10.73, 0.5) up to (4.63, 9.47, 3.6). The upper end is free, more than 0.4 m from anything, beside the ladder. The list is cut with `[:2]` only after all three braces have been drawn. Right: leave the third brace out, or take it to the post at y 8.17. (`bagfilter()`, line 625)
8. **G1: the crusher floor's north rail runs through the product chute.** Top rail at (10.65 to 11.03, 10.05, 9.6), up to 7 cm into the steel tube. Right: a gap in the rail there, ended on two posts at about x 10.4 and 11.3. G2 is clear. (`tower()`, line 534)

## Should

1. **G1: the strut under the gas duct's elbow ends in the air.** (3.1, 5.85, 10.0) to (3.05, 4.95, 10.75), 7 cm short of the rounded elbow. Seen from the front left. Right: end it in a clamp on the straight duct (y about 4.0), or follow the real bend. (`dust()`, lines 607 to 610)
2. **G1, G2: an open edge on the platform beside lift 1's head.** z 11.6 at G1, 14.9 at G2: no rail on the south edge from x 13.24 to the lift at x 14.3 (y 7.68), 1.06 m wide; at G2 it is right outside the screen house's door. At G1 the north edge is open too, from x 13.24 to 14.12 (y 9.05). Right: rail and knee rail on both. (`tower()`, line 536)
3. **G2: the chute from lift 1 into the screen house falls at only 42 degrees.** (14.25, 7.18, 19.4) to (12.95, 7.4, 18.2): 1.20 m down over 1.32 m, below the 45 degree rule. Right: lower end 0.15 m lower, or upper end higher. (`lift1()`, line 514)
4. **G2: the foot of the bag filter's ladder cannot be reached.** (5.55, 8.7, 0): the condensate pipe at z 0.55 closes the way on the north (5.35, 10.2 to 11.4), and on the south the cased cradle leaves 0.45 m at (9.4, 5.6 to 6.05). Right: the pipe raised to 2.2 m or laid along the wall, or a step over it.
5. **G2: the spin dryer's water outlet starts beside the cone.** (16.6, 4.6, 1.5): a gap of up to 0.17 m under the pipe. Right: start it at y 4.4, inside the cone, or take it from the cylinder as on G1. (`water()`, line 492)

## Could

1. G2: the sulfur and wax flanges at (11.50, 14.25, 2.40 and 2.95) reach 4 cm over the case's cut corner. Move them to x 11.4.
2. G2: the flange of the dusty-air duct at (1.9, 7.45, 10.3) is 4 cm wider than its shaft on each side.
3. G2: the conveyor's motor runs 2 cm into the dusty-air shaft at (2.4, 7.45, 8.25).
4. G1: the pellets' water returns through the cutter's sight glass, both at (13.72, 0.3, 0.95). Put the glass elsewhere.
5. G1: the cooler's ladder overlaps the frame of the east sight glass by 5 cm at (10.96, 14.12, 5.1).
6. G1, G2: the shaking trough runs stiffly into the foot of lift 1 at (14.35 to 14.95, 6.70, 0.8 to 1.2). A dark flexible sleeve would show how it can move.
7. G1, G2: the ladder at lift 1's head still ends beside it without a step-off (15.62, 7.8). Known since the draft.
8. G1, G2: the ladder's bracket bar at (4.73, 9.1, 2.4) sticks out 0.16 m past the ladder.
9. G1, G2: the spin dryer's chute shows a gap of 8 cm (G1) and 11 cm (G2) at its upper rim, (16.08, 4.2, 2.86).
10. `scripts/granulator_model.gd`: `fit()` stores the parts' present places; called a second time while running it would shift them. Put them back to rest first.
11. The builder's clearance test (12 moments over 21 s) meets only four different positions of the drum. Use, for example, `--cycle 7 --moments 24`.

## Checked and in order

- **Collision list**, run again by me: G1 2,825 parts, 0 hanging, 687 cuts; G2 3,464 parts, 0 hanging, 736 cuts. The list prints one place per pair of source lines and counts a strut fastened at one end as held, so it hides musts 7 and 8. I therefore also tested every pair of parts, every pipe end and every free bar on its own.
- **Moving parts**, my own sweep over a full turn: tyres on their rollers, thrust rollers 4.2 cm, seal lips 4.5 cm, hood edges 5.4 cm or more, G2's cased cradle 5.7 cm; pinion and gear mesh, 80 to 88 teeth; buckets touch nothing; the script finds all its nodes in all three levels of detail.
- **Everything else in the streams**: the other pipe ends are closed, long pipes are held within about 4 m, the other chutes fall at 45 degrees or more, and every machine has a motor.
- **Ladders**: the climber's space is free at every ladder; every foot but the one in should 4 can be reached.
- **Limits**: heights 16.6 m and 20.5 m; nothing beyond the plot; the four openings as in the brief; triangles G1 119,215 / 51,769 / 20,298 and G2 127,692 / 59,002 / 21,067.
