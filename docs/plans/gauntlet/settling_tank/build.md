# Settling Tank: the build

**In the game since 2 January 2027:** see [`../installed.md`](../installed.md).

Models `assets/buildings/settling_tank_plant/settling_tank_g1.glb` and `settling_tank_g2.glb`, builder `tools/blender/settling_tank_plant_builder.py` (with `settling_tank_plant_g2_builder.py`), motion `scripts/settling_tank_model.gd`. Nine pictures for water, slab and timber lie beside the models. `plant_kit.py` is unchanged. Nothing is installed.

| Grade | Height (limit) | Near | Middle | Far | Parts that hang | Places cut | Open pipe ends |
|---|---|---|---|---|---|---|---|
| G1 | 6.91 m (7) | 126,734 | 49,454 | 17,681 | 0 of 3,354 | 635 | none but the plant's openings |
| G2 | 10.77 m (11) | 102,040 | 46,831 | 16,099 | 0 of 2,125 | 486 | none but the plant's openings |

Limits: 130,000, 60,000 and 22,000 triangles. Pictures: `front_g1.jpg`, `rear_g1.jpg`, `front_g2.jpg`, `rear_g2.jpg`, `review.jpg` (beside the mockups), `lod.jpg` (near, middle, far). Views `1:30/2.6 2:32/4.6`.

**Keep the two `.glb.import` files.** They switch off Godot's automatic mesh LODs (`meshes/generate_lods=false`), which no other building does. With them on, Godot collapsed the basin's long inner ring into flat triangles across the basin, and these threw a hard, hatched shadow on the water. If the files are deleted and made anew, the shadow comes back.

## Moving parts

Places in game axes from the middle of the plot (x east, y up, z south).

| Node | Pivot G1 | Pivot G2 | Motion |
|---|---|---|---|
| `SettlingBridge`: walkway, gateway, rods, carriages, drive, combs, rakes, scum boards, light streaks | (1, 0, 4) | (1, 0, 4) | upright axis, one turn in 80 s, counter-clockwise from above; drawn at -13 degrees |
| `SettlingWheel1` | (8.371, 3.764, 4.747) | (8.371, 4.164, 4.747) | rolls on the rim's rail, 37.05 turns to one of the bridge, and is carried round by it |
| `SettlingWheel2` | (-5.952, 3.764, 1.440) | (-5.952, 4.164, 1.440) | the same |
| `SettlingWheel3` | (-6.371, 3.764, 3.253) | (-6.371, 4.164, 3.253) | the same |
| `SettlingWheel4` | (7.952, 3.764, 6.560) | (7.952, 4.164, 6.560) | the same |
| `SettlingPulley`, G1 only | (7.218, 4.720, 6.852) | - | 90 turns to one of the bridge, carried round by it |
| `SettlingSpiral`, in the sand trough | (-7.280, 2.187, -10.100) | the same | about its axis, 15 degrees up to the east, one turn in 6 s |

All nodes stand at the top level; the script puts the bridge's turn and the parts' own spin together. The turning time, the wheel's radius and its distance from the pivot are repeated in the script: change them in both. Belt, bucket lift, stirrers, screen and lime screws stand still.

## Openings

The places and heights of the brief, the same at both grades, in game axes: `Port_feed_in` (-10, 0.65, 10), `Port_clear_out` (10, 0.65, 10), `Port_sludge_out` (1, 0.65, 13), `Port_solids_in` (-10, 0.80, -12), `Port_solids_out` (10, 0.80, -8). The last two are the brief's new ones, still a proposal to the owner.

## Checks on the final files

- **Audit** (41 and 44 pipes): no open end. The 67 supports beside a pipe and the 22 crossings are posts, saddles, valves and tees. 29 ends do not meet their wall squarely: branches on another pipe, and pipes that enter a faceted or domed wall. The largest are 31 degrees at G1's dosing pump (1.77, 11.51, 4.4) and 32 degrees on two tees of G2.
- **Collisions:** nothing hangs. I read all pairs of both grades before the review (621 and 490 cuts then), and since then only what the changes below added; what is left is meant (posts in feet, pipes in flanges, rods in water, spiral in sand, clods on belts, axles in wheels).
- **Ends, a test of my own:** 16 points round every pipe end, and both ends of every bar. Six pipe ends are marked, all of them tees or joints with the next pipe. 108 bar ends are marked: ladder stiles above their platforms and ends inside a pipe, vessel or leg.
- **Clearance** (`--cycle 80 --moments 37`): the bridge touches its own pulley's shaft (G1) and, among the fixed parts, only the water, with combs, rakes and boards. The spiral touches sand, water and its bearings. Nothing else touches.
- **Air round the bridge, a test of my own:** 33,155 and 30,813 points of the bridge at 120 places of the turn. Nothing standing still comes nearer than 5 cm except the rail under the wheels (4 mm) and G1's middle bearing, at exactly 5 cm.
- **Ladders:** 6 and 7; 0.5 x 0.7 m free all the way up each.
- **Valves:** every valve of the brief's table stands before its joint; both non-return valves are there.
- **Motion in Godot** (headless): axes, sense and rolling right, starts and stops, everything back in place after `fit()` while it runs.
- **Surfaces in one plane:** 0.98 m2 in 17 places at G1, 0.25 m2 in 9 at G2, nearly all between two pieces of one colour. One visible case, dark pads in the top of G1's bridge beams, was put right.
- **Near, middle, far:** outline and colours stay. The far versions show fewer, wider press plates, and G2's no plates in the small window at the front.

The ladder test was not run again after the review; nothing changed there. The air test and the ends ran before the small plates on G1's flat lids went on.

## Changed after the review

1. **Water against the sun:** roughness 0.5 alone ended the white disc, but left a plain beige one. The water now has a roughness picture (`settling_gleam_g1.png`, `_g2.png`): 0.74 as a whole, down to 0.38 on the crests. Mud cloud, ripples and plates are seen from 142/48 and from 30/36. G1's wet slab went from 0.34 to 0.60.
2. **Sand filters:** a bolted blind cap of 0.15 m radius on both. My test of the ends had missed the holes, because it follows pipes only. A new test looks down on the round vessels; it also found a hole of 4 cm in the lid of G1's return tank, closed with a small plate like all flat lids of G1.
3. **Hopper:** the inner wall stands 2.5 cm inside the outer one, on all four sides.
4. **Water over the weir:** thin, bent, uneven strands, duller; every seventh or so is missing.
5. **Scum in the trough:** flat round clots, brown and dull.

The rest of the review's LATER list is untouched.

## Other than the mockup, as the task or the brief asks

- **G1:** the closed drum's pipe along the front goes in one piece to the two small filters.
- **G2:** only the outer weir has teeth; the inner ring is plain and stands above the water, the inclined plates lie between.
- **Water:** blue-green at the weir and a smaller cloud of mud than G1's mockup paints.
- No people.

## Other than the brief, my choice

- **Slab** 0.15 m instead of 0.25, as in the other sets.
- **Low pipes:** the closed way along the front lies at z 0.34 instead of 0.47, or it would cut the sludge outlet. The feed's north line lies at 0.52, drains and clear line at 0.58, the return line at 0.61, so that they meet the outlets squarely. All can still be stepped over.
- **Mud pump:** its outlet leaves at z 0.65, level with the opening; the kink of 18 cm in the draft cannot be bent.
- **Charcoal drum** at (6.35, 1.6); the vapour enters low and leaves on top.
- **Mixing tank** 1.0 m in radius at x 1.77, platform posts at x 0.62 and 2.92: otherwise the tank cuts the long beams.
- **Wheels** 0.93 m to each side of the bridge's middle line.
- **Three-way valve** as one cast chest.
- **Raised tank, G1:** 1.55 m in radius, top at 6.15.
- **Wash pipe, G1:** at z 4.2 and down at x 16.69; lower it ran through the screen's side. Two more posts carry it, at (18.02, 22.15) and (14.95, 24.45).
- **Scum:** the boards end 5 cm or more before the ring, without the rubber strip that brushes it, to keep the clearance. The scum pipe falls 6 cm and has a post of its own.
- **G2 flocculant station:** two cases instead of one, so that no platform post stands in it.
- **Belt's motor** on the south side; posts of screen and trough moved by a few centimetres.

## Not proven

- The models have never stood in the game. The pictures come from the photo studio with the game's finish on the materials.
- All speeds (80 s, 6 s) are mine.
- What the missing automatic LODs cost in the game is not measured; the three versions of the model itself remain.
- G1's near version has 32 surfaces, G2's 26.

## For other sets

- **Automatic LODs** may draw the same false shadow on any model with a large open ring. I have not looked at others.
- **Two grades, one picture:** `scripts/power_factory.gd` keeps one material per name, industry, metal, roughness and colour, but not per picture. Two grades whose material has one name and two pictures both show the first. Here the names carry the grade (`Settling_Water1`, `Settling_Water2`).
