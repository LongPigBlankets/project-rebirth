# Rolling Mill, grades 1 to 3: brief for the builder

![Free drafts, front and rear](draft.jpg)

The owner approved the draft and building from its mockups on 28 December ("Ok create the mockups and them build it"). **Build to the mockups** `docs/plans/rolling-g1..3-mockup.jpg` for finish and detail, to the draft `docs/plans/rolling_draft.py` for places and sizes (its helpers `route()`, `at()`, `stand()`, `rack()`, `joint()` hold every coordinate; x east, y north, z up, metres from the south-west corner). Where they differ, the draft wins unless this page says otherwise.

**The owner's words, all of 28 December:**
- "Rolling mill should handle hot cast ingots directly without the need for a cooling mill"; "Would need to use ingots instead of continuous flow". So: single pieces with gaps, never one endless bar.
- "keep the serpentine shape and place equipment between the turns and above them".
- "G1 should be more like the dark metal and brick of the old version [...] And the equipment should be rustier or salvaged".
- "And no chimney because if it does output exhaust [it] should be just emanated into the air or fed to the outlet. That should give other equipment more room to expand". No chimney and no stovepipe at any grade, however small.
- "Ok frame g1 and g2 from iron and steel respectively. If the recipe used makes frames should have beams and beam joins on display instead of the other sheets and goods."
- Older and still true: cranes yellow, motors teal or blue; no brick from Tech Level 3 up; no terracotta; pipes on the grid and square into vessels; roof equipment inside its roof.

**Files.** `tools/blender/rolling_mill_builder.py` with `_g2`, `_g3` wrappers, on `plant_kit.py` like `drawing_plant_builder.py` (read that one first, it is the nearest relative: glowing metal, bright steel, wire strands, wrappers, pictures); models `assets/buildings/rolling_plant/rolling_g1..3.glb`; motion `scripts/rolling_plant_model.gd`; notes in `build.md` here. Do not touch the shared kits, the old `reviewed/rolling_mill*.glb`, catalogues or other modules. Nothing is installed.

**Plot:** 20 x 24 m at every grade.

| | G1, Tech Level 1 | G2, Tech Level 3 | G3, Tech Level 4 |
|---|---|---|---|
| Height | about 9.1 m | about 9 m | about 11 m |
| Stands | five dark, rusty cast frames on brick plinths, three rolls each, hand wheels | five off-white frames, two rolls, each with its own upright teal motor | five under pale cut-cornered hoods with two hydraulic cylinders, and a finishing stand in the last lane |
| Drive | 8.2 m flywheel, gears, leather belt from the edge | the motors, switch house | drive house with three fans |
| Over the rear turns | smoke hood, open at the top under a small raised cap; riveted water tank on a deck | one deck with two tanks and a cooler | oil and fan unit; filter house |
| Between the front turns | cabin of patched sheet; pump; brick tong hearth | control cabin; two pump sets | control cabin; glass guards round both turns |
| Heat | brick tunnel with a vault along the back keeps the ingots hot | tunnel furnace at the back right for cold metal, blue gas pipe | furnace behind the filter house |
| Overhead | four bare riveted lattice arches, yellow lattice crane girder | yellow travelling crane on two dark portals | the same, pale portals |
| Smoke | into the air | square duct to an open flange on the west edge | hoods, duct, filter, then the same outlet |
| Default goods on show | wrought-iron beams and beam joints | steel beams and beam joints | thin aluminium sheet |

## Goods follow the recipe

The finished goods are not part of the fixed model. Everything that shows WHAT is rolled (the pieces on the cooling rack, the finished length in the last lane, the piles at the front left) belongs to one goods group, so that the game can swap it:

| Group | On the rack and in the last lane | In the yard |
|---|---|---|
| `frames` (G1 iron, G2 and G3 steel) | I-beams | a pile of long beams; stacks of **beam joints**: cross, tee and corner of short beam ends with gusset plates and a drilled plate at each open end, riveted at G1, welded and bolted from G2 |
| `sheet` | wide flat plates (G1 thick and a little uneven, G2 even, G3 thin and wide) | five stacks of sheet on timbers or pallets |
| `rebar` (G1, G2, G3) | five or six thin round bars side by side in each place | bundles tied with wire |

- `sheet` takes its colour from the metal: iron, steel, copper, lead, aluminium. One mesh, the script swaps a material or a tint. Copper plates are simply `sheet` in copper.
- The grade's default group (last line of the table above) is in the main model, so that icons and pictures are right without a script. The other groups lie in one extra file per grade, `rolling_g1_goods.glb` and so on, which the script loads only when a recipe needs it. No group may show at the same time as another.
- The script has `show_goods(group: String, metal: String)`, and calling it twice changes nothing. Only finished goods change. The hot pieces on the table are the same for every recipe up to the last stand. Lead is rolled cold: with `metal == "lead"` the pieces do not glow.
- The zinc bath of G2 and the scrap skip are equipment and always stay.
- Cold beams of G1 are dark wrought iron, those of G2 clean grey steel. The joints must read at the game's normal distance: about 2 m across, plates a step lighter than the beams.

## What moves

The pose depends on the clock alone; at 0 everything stands as drawn; it slows to a stop when work stops.
- **The pieces travel.** This is what tells the module. At least two pieces in each lane, evenly spaced, follow the table's middle line and turn with it; in each stand the shorter one goes in and a longer, thinner, redder one comes out (scaling along the way is enough). At G1 the table climbs and falls in the turns, because with three rolls the pieces run north on the upper level and south on the lower.
- After the last stand the finished length runs through the shear (G3: finishing stand) to the front end of the table and slides sideways to the first place on the rack; that place is empty in the fixed drawing.
- Rolls, couplings and shafts turn at a speed that fits the pieces; at G1 flywheel, gears, belt pulley too, with teeth that fit. The shear's blade drops as the piece passes; G2 and G3 fans turn. The crane may stand still.

## Openings (tile middles; the game's heights)

- `Port_casting_in`: north edge, x 9, 0.8 m: the casting wheel's outlet. The table starts there at 0.8 m and climbs gently to its own level.
- `Port_goods_out`: south edge, x 17, 0.8 m: the last lane. It ends there at 0.8 m; shift the last lane or bend the last metres so that it does.
- G1 `Port_mechanical_in`: west edge, y 21, 1.05 m: the belt pulley's shaft (a pulley of about 0.75 m radius then clears the slab).
- G2, G3 `Port_smoke_out`: west edge, y 19. Take class and height from the openings for fumes that exist in `buildings.json`.
- G2, G3 `Port_gas_in` (0.45 m) for the furnace, and a mast or a cabinet for electricity.
- All grades `Port_water_in` (liquid, 0.65 m, east or west edge) to the tank or cooler, and a drain with a grate: water that cools the rolls needs a way in and a way out.
- South, east: edge of the works. West: free yard, so carts can come to the piles.

## True to life

- Three-high stands: the middle roll drives both ways, the piece goes back on the other level. Two-high stands: one pass each. Rolls for beams have grooves; G3's are plain.
- Screws on top of a stand press the upper roll down. Water runs over the rolls all the time: one thin pipe with a tap per stand.
- Hot metal keeps bright on its sides and gets a dark scale skin; give the glowing pieces a slightly darker top with a few darker flecks, not one flat orange. The steps from yellow-orange to dull red must stay visible in the game's daylight.
- Scale falls off: dark flakes below the stands and turns.
- Zinc bath: smooth silver skin with soft crystal patches, no white ice as in the mockup; heated from below by a gas line.

## Where the mockups are wrong

- Workers stand in every one, and orange posts where the draft had its pins: no people, no posts.
- G1: an ingot comes out of a hole in the tunnel's south side at x 11. There is none; the mouths are at the back edge (x 9) and at the tunnel's west end into lane 1 (x 4.2). The tunnel ends west of the tank.
- G1: the piece under the shear is a block; it is a beam, as everything after the last stand.
- G2: the beams on the rack and in the last lane must have the same section.
- G3: yellow bollards at the edges are not wanted; pale ones or none. One small yellow railing at the oil unit may stay.

## Watch out for

- Arches, crane portals and duct posts stand between the lanes, never in one, and clear of the turning flywheel.
- The arches' feet at the front, the cabin's legs and the rack are close together: check them first.
- The far version must keep the snake of glowing pieces, the flywheel, the arches, the teal motors, the hoods and the crane.
- Steel rollers are many: three levels of detail with fewer sides and, far away, one ribbed strip. Limits: 130,000, 60,000 and 22,000 triangles with the default goods.
- Large flat faces of brushed steel (ducts) need `steel_face` of `contactor_rain_builder.py`, or they look like concrete. `.import` settings as at the Drawing set (`generate_lods=false`, mipmaps on).
- Brick at G1 needs courses that follow the vault.

## Checks before you hand over

`--audit` without an open pipe end; `collisions.py` for every grade with each line judged; the clearance test over a whole cycle; triangle counts; three detail levels; pictures front and rear with `pictures.py`, close ones of a stand, a turn, the flywheel, the yard with every goods group, and the outlet. Then model and mockup side by side, compared shape by shape, and mend what differs.

**When installed:** see `docs/module-footprints.md`; recipes and catalogue come then.
