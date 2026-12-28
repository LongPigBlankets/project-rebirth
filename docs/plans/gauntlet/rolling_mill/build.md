# Rolling Mill, grades 1 to 3: the build

Models `assets/buildings/rolling_plant/rolling_g1.glb` to `_g3.glb`, the other goods in `rolling_g1_goods.glb` to `_g3_goods.glb`, builder `tools/blender/rolling_mill_builder.py` with the wrappers `rolling_mill_g2_builder.py` and `_g3_builder.py`, motion and goods `scripts/rolling_plant_model.gd` (called by nothing). Nine pictures `rolling_*.png` lie beside the models. The shared kits and the other builders are unchanged. Nothing is installed.

| | Height (brief) | Near | Middle | Far | Surfaces | Parts that hang | Places cut |
|---|---|---|---|---|---|---|---|
| G1 | 9.23 m (9.1) | 88,336 | 37,188 | 16,534 | 70 / 70 / 66 | 0 | 327 |
| G2 | 9.24 m (9) | 79,409 | 31,466 | 15,452 | 66 / 66 / 65 | 0 | 205 |
| G3 | 10.75 m (11) | 80,719 | 37,510 | 15,270 | 70 / 70 / 69 | 0 | 168 |

Limits: 130,000, 60,000 and 22,000 triangles, with the default goods. A goods file holds the two other groups: 9,092, 6,848 and 11,392 triangles near; one group replaces another, so this does not add up.

Pictures: `front_g1..3.jpg`, `rear_g1..3.jpg`, `review.jpg` (beside the mockups), `close.jpg`, `goods.jpg` (yard and rack), `lod.jpg` (near, middle, far). `close.jpg`, `goods.jpg` and `lod.jpg` were taken with the script running.

**Keep the six `.glb.import` files.** They switch off Godot's automatic mesh LODs (`meshes/generate_lods=false`), as at the Drawing set.

## Goods

`show_goods(group, metal)` takes `frames`, `sheet` or `rebar` in `iron`, `steel`, `copper`, `lead` or `aluminium`. It returns false for an unknown name and changes nothing; called twice it changes nothing. Without a metal it takes the grade's own: frames and rebar iron at G1 and steel above, sheet aluminium. The second file is loaded only when a group is first asked for.

- Each group has six parts: `RollingFramesRack`, `Last`, `RunA`, `RunB`, `Yard`, `Pocket`; the same with `Sheet` and `Rebar`.
- The rack holds 10 beams or sets of rebar, or 7 sheets, from hot to cold, and one more cold length on the lowering table beside it (`Pocket`).
- Copper is `sheet` with another tint. Lead makes the pieces and the goods cold and grey; the glow in the furnace mouth stays.

## Moving parts

Pivots in game axes from the middle of the plot (x east, y up, z south). The pose depends on the clock alone; at 0 everything stands as drawn. One finished length every 4 s, everything repeats after 8 s except the turning parts. The constants in the script repeat sizes from the builder: change both.

| Node | Pivot | Motion |
|---|---|---|
| `RollingPiece0_0` to `RollingPiece4_5`, 36 in five sections | in the middle of the piece | along the table at up to 0.67 m/s; one more in each section than fits, because in a stand the short one still goes in while the longer, thinner, redder one comes out |
| `Rolling...RunA`, `RunB` | rear end of the length | by turns: out of the last stand at 1.4 m/s, through the shear, to the front end, sideways onto the rack |
| `Rolling...Rack`, `Last` | (5.8, 0, 11.05), sheet 5.68 | one place west in 0.7 s; `Last` slides down onto the lowering table |
| `RollingLift`, `Rolling...Pocket` | (-10, 0, 12) | between 0.3 and 1.1 s of the pose clock the lowering table takes the cold length 1.05 m down into the pit; from 1.25 to 2.2 s it comes up empty for the next one |
| `RollingCarrier` | (-10, 0, 12) | two walking beams that lift the goods 5 cm and carry them |
| `RollingPusher` | (7.6, 0, 12) | pushes the length off the table |
| `RollingBlade`; G1 also `RollingShearWheel` | (7, 1.37, 5.65), G2 y 1.44; (8.14, 3.52, 5.65) | two strokes a length: front end and rear end |
| G1 `RollingWheel`, `RollingPulley` | (-9.28, 4.65, -1.5), (-9.28, 1.05, -9) | flywheel with its big gear, and the belt pulley 4.1 / 0.75 times as fast |
| G1 `RollingShaftLow`, `Mid`, `Top` | y 0.66, 1.56, 2.46, z -1.5 | rolls and spindles, 44 / 16 times the flywheel's speed; the middle one against the others |
| G2, G3 `RollingShaftLowSouth`, `LowNorth`, `TopSouth`, `TopNorth` | y 0.70 and 1.82, G3 1.20 and 1.68, z -1.5 | the lanes that run south and those that run north turn opposite ways |
| G3 `RollingFinish` | (7, 1.44, 2.4) | upper roll of the finishing stand |
| `RollingFan1..2` at G2, `1..5` at G3 | cooler, drive house, oil unit | 9 radians a second |

The crane stands still.

## Openings

Game axes. All grades: `Port_casting_in` (-1, 0.8, -12), `Port_goods_out` (7, 0.8, 12). G1: `Port_mechanical_in` (-10, 1.05, -9), `Port_water_in` (10, 0.65, -5). G2: `Port_smoke_out` (-10, 3.2, -7), `Port_gas_in` (10, 0.45, -9), `Port_water_in` (10, 0.65, -7). G3: the same smoke, gas at z -11, water at z -9.

## Checks

On the final models unless said otherwise.

- **Collisions:** nothing hangs. I read the cuts between different drawings, grouped: rolls in bearings, frames round the furnace mouths, brackets, pipes entering what they feed, feet on drain grates. The first run had 47 hanging parts and several real cuts (G3's guards crossed the lanes, G2's vessel pipe ran through a crane leg, G1's arches touched the rear turn); all mended.
- **Audit of pipes:** ran without an error at every grade but **says nothing here**: it follows only pipes drawn with the kit's own function, and this builder draws its own. In its place stand the test for hanging parts and the eye; I made no test of pipe ends of my own.
- **Clearance**, 16 moments over 8 s: 37, 20 and 20 pairs touch: pieces between the rolls and on rollers, shafts in bearings and cases, blade in its guides, goods on beams, skids and timbers. **The flywheel touches only its shaft and bearings.**
- **G1's climbing turns:** the pieces are straight and the table curves upward, so they sink slightly into some rollers there. Not seen in the pictures.
- **Motion in Godot** (headless): the rest pose equals the file within 0.6 mm; the loop closes; blade up to 2.9 m/s, beams 2.1, pusher 2.0. Parts change names at 3.4 and 7.4 s: the hot pieces lie within 0.7 mm of the same places before and after, run and rack end exactly on the next place. All 15 pairs of group and metal at every grade show their own five parts and nothing of the other groups.
- **Eye:** model and mockup from the same side several times per grade; close pictures of stands, turns, flywheel, outlet, shear, yard with every group; moments of the cycle.

## Other than the mockups

- No people, no bollards or posts, no orange bottles.
- G1: no hole in the tunnel's side; more of the green and blue old paint is seen on the stands; the ground is paler.
- G2: the zinc bath is smooth silver. The beams on the rack have the same section as those in the last lane.
- G3: the furnace roof has two flat lids and no pipes; pale guards.

## Other than the brief or draft, my choice

- The lanes stand 3.2 m apart instead of 3.3, so that the last one meets the opening at x 17 without a bend.
- Walking beams and a pusher carry the goods; the draft shows neither.
- The hearth has no pipe. G2 and G3 have two shaft nodes for each roll, because neighbouring lanes run opposite ways.
- The builder borrows functions and `Drawing_*` materials from the Drawing, Contactor and Granulator builders. For the ducts it has its own table of brightness for `steel_face`.

## When installed

Plot 20 x 24 m, in the place of Cooling; catalogue, recipes and the call of `show_goods` come then. See `docs/module-footprints.md`.

## Weak or not proven

- The models have never stood in the game; all pictures are from the photo studio. Nothing calls the script, and all speeds are mine.
- **Drawing cost** (measured by the reviewer before the changes): the 65 to 69 surfaces near are 39 to 43 draws, because the 36 travelling pieces share their meshes; the lowering table and its goods add two. Not measured in the game.
- Nobody is seen taking the cold lengths out of the pit. It is a dark sheet on the slab with a rim, not a hole.
- G3's hoods hide much of the rolls from the game's height. That is as in the mockup.
- The studio's light is stronger than the mockups', so cream, steel and aluminium come out paler; the sheet stacks of G3 stand out less than drawn.
- G1's arches, crane and pipes lie over each other: from the front the stands behind them are hard to make out.
- The hot pieces, the furnace mouth and the scrap glow steadily; they do not dim when the works stands still.
- Only these goods were photographed: every group in its grade's own metal, and sheet in iron, copper and lead. The other pairs were only tested for which parts show.

## After the review (28 December)

`review.md` found five faults that had to go. All are mended, and the pictures are new.

- **Cold end of the rack:** every length used to slide into the one before it. Now a lowering table takes each one down into a pit before the next arrives.
- **G3:** no more doubled faces at the ends of the duct over the stands; the water pipe no longer crosses the ladder; the small capped pipe on the filter house is gone.
- **G2:** the zinc bath is dull metal, not white. The smoke duct is smooth sheet; its close ribs looked crumpled.
- **Also mended:** G1's pieces sink at most 5 cm below the roller line in the climbing turns, not 13.5 (same measurement, 161 moments). The lower finishing roll of G3 touches the sheet. The walking beams no longer reach over the pit at G1 and G2. G1's tank pipe reaches the tank, G3's oil lines start at their hoses.
- **Colours:** G1's iron is darker and rustier, only two stand frames keep their green paint, and the slab is dirtier. Copper is brown. Steel on the rack cools to a duller red.
- **Left as they are,** from the review's list for later: G3's sheet stacks are paler than drawn; beam joints look like stars from far away; G2's and G3's furnace table stands a little above the main one; no flange where G2's water pipe enters the cooler; a water pipe at knee height behind G3's oil unit.
- **Checked again:** nothing hangs, the loop closes, the rest pose equals the file, and the arriving length no longer touches the one before it.
