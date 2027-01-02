# Granulator, the new first grade: the build

**In the game since 2 January 2027:** see [`../installed.md`](../installed.md).

Model `assets/buildings/granulator_plant/granulator_salvage.glb`, builder `tools/blender/granulator_salvage_builder.py`, motion `scripts/granulator_salvage_model.gd`. Eighteen pictures `saltworks_*.png` lie beside the model; the builder paints a picture only when it is missing. `plant_kit.py` and the two finished Granulators are unchanged. Nothing is installed.

| Height (limit) | Near | Middle | Far | Surfaces | Parts that hang | Places cut | Open pipe ends |
|---|---|---|---|---|---|---|---|
| 11.0 m (11) | 104,191 | 33,933 | 12,833 | 38 / 37 / 32 | 0 | 401 | 2, both meant |

Limits: 130,000, 60,000 and 22,000 triangles. Pictures: `front_g1.jpg`, `rear_g1.jpg`, `review.jpg` (beside the mockup), `lod.jpg` (near, middle, far). They show the drum two seconds into its turn, with grains falling.

**Keep `granulator_salvage.glb.import`.** It switches off Godot's automatic mesh LODs (`meshes/generate_lods=false`), as at the Settling Tank. With them on, the small silo cast only the shadow of its hoops, and the shed's roof in the middle and far versions only that of its edges.

## Moving parts

Places in game axes from the middle of the plot (x east, y up, z south).

| Node | Pivot | Motion |
|---|---|---|
| `GranulatorDrum`: shell, tyres, gear ring | (-4.6, 4.05, 5) | about its own axis, falling 3.6 degrees to the east, one turn in 9 s, counter-clockwise from the east |
| `GranulatorPinion`: small toothed wheel, shaft, large belt wheel | (-2.97, 3.144, 6.51) | against the drum, 44 / 9 of its speed |
| `GranulatorFall`: falling grains | (3.4, 3.55, 5) | slide 0.30 m down at 1.5 m/s and begin again; hidden when the drum stands |
| `GranulatorFlywheel` | (8.24, 2.1, 6.68) | about x, one turn in 1.4 s |
| `GranulatorPaddle1`, `GranulatorPaddle2` | (7.1, 1.46, 3.4) and (7.1, 1.46, 2.0) | about x, one turn in 7 s, pushing north |

Teeth, spacing and direction of the falling grains stand in builder and script: change them in both. The belts, the small belt wheels on the motors, the lift's buckets, the grain screw and the shaking screen stand still.

## Openings

In game axes: `Port_slurry_in` (-9, 0.65, 6), `Port_powder_out` (9, 0.80, -4), `Port_heat_in` (9, 1.05, -2), `Port_solids_in` (4, 0.80, 9). The last is only a place at the edge: the plastic is carried to the heap by hand.

## Checks

- **Audit:** two loose ends, the grain screw's spout inside the feed box and the brine spout over the pan. Leaning joints: the screw at 52 degrees, the lift's grain pipe at 45 and 33.
- **Collisions:** nothing hangs. I read every pair of two different drawings, apart from feet on the yard: pipes entering their vessels, belts on wheels, shafts in bearings, paddles in water. One is not strictly right: the iron shoe of the feed box's south-east post sits 2 cm in the foot of the brick pier beside it.
- **Air round the drum, a test of my own:** tray 6.4 cm, fire chamber 6.6, grain house 6.7, feed box 6.8, motor and bearings 11.6. The four railway wheels touch the tyres, 0.4 cm on paper.
- **Clearance** (`--cycle 63 --moments 15`): the drum touches nothing. Flywheel, paddles and small wheel touch their own bearings, belts and water.
- **Teeth:** ring 0.99 m/s, slip against the small wheel under 0.2 cm/s. Their outlines overlap by 8.6 cm, as teeth in mesh do; I did not follow tooth against tooth.
- **Motion in Godot** (headless): axes and sense right, starts and stops, everything exactly back in place after `fit()` while it runs, no grain in the air at rest.
- **Ends of pipes and bars, a test of my own:** two pipe ends marked, both inside their box; five bar ends marked, all corners of window frames or the screen's rod, 3 to 5 cm from the next part.
- **Surfaces in one plane:** 0.08 m2 in 4 places, between pieces of one colour or on the ground.
- **Near, middle, far:** outline and colours stay. The far version has blocks for sacks, a smooth gear ring and flat sheets.

The audit ran before the last small moves (a pier, two log stakes, a motor's plank); no pipe has changed since. Clearance and planes ran before the last change of all, the colour of the sacks.

## Other than the mockup, as the brief asks

- Grain screw, brine pump and flue under the pan are there; the damp-air pipe runs straight with two elbows; the rain pipe keeps clear of the heat channel's mouth; the brick is grey-brown.
- No people.

## Other than the draft or brief, my choice

- **Slab** 0.15 m instead of 0.25, as in the other sets.
- **Bucket lift** half a metre taller (case to 8.85, cap to 9.25), so that its pipe falls at 45 degrees on the grid, east and then north, into the silo. Its motor sits on the west side.
- **Tray and flake chute** are bolted to the shaking screen: at 10 and 3 degrees nothing would slide on them by itself.
- **Shredder's outlet** at 40 to 45 degrees; the bath therefore begins at y 4.08 instead of 4.5.
- **Paddles** have a small motor and belts, which the draft leaves out.
- **Posts:** one under the long damp-air pipe, one under the brine pipe.
- **Sack shed:** only the eastern half of its back is closed, so that the sacks are seen from the rear.
- **Rail wheels** stand square under the drum, 55 degrees to each side of straight down.

## Weak or not proven

- The model has never stood in the game. The pictures come from the photo studio, each version on its own and without the game's finish; one earlier trial with the finish of the first Liquid Reactor looked the same.
- All speeds but the drum's are mine.
- The studio's light is stronger than the mockup's: salt, sacks and cream paint come out paler, and the timber cleaner and more striped, than in the painting.
- The trough from the silo falls only 4 degrees; real salt would have to be raked along it.
- The rain barrel has no visible inlet.
- **Heavy pictures:** 37 MB on disk, against 7 MB for the Settling Tank; seven of the eighteen are 2048 pixels wide. What they cost in the game is not measured. Halving the paving's and the peeling paint's relief would be the first saving.
- 38 surfaces near is more than the other sets have (up to 32 at the Settling Tank).

## After the review

- All 18 pictures now have smaller steps for a distance; at 90 m brick, paving and timber are calm. The Settling Tank's nine and the Electrolyser's three got the same, so did the two that the taller Granulators share.
- Five pictures halved to 1024 points (brick, peeling paint and its relief, relief and gleam of the paving): 22 MB on disk instead of 37. The yard's colours stay at 2048.
- Posts of the feed box end under its roof, the sack shed's braces reach their beam, cone roofs and sacks are darker.
- Checked again: triangles unchanged, nothing hangs in the air, 397 cuts, near, middle and far alike. Not repeated: the test of the drum's clearance (the drum was not touched).
- Still open from the review: the grain bed's thin end at the east edge, no drain and no inlet for the water, no cables or switchboard, a hidden chute.
