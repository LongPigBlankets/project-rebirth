# Heat Source: the brick fire tunnel (24 December 2026)

Grade 1, on 20 x 14 m (10 x 7 tiles), 10.5 m tall. Built from `.asset-image/concepts/steelworks-g1/heat_source_tunnel-v1.png`.
The first model was too far from it; the owner, 24 December: "the mockup uses straight sides and an arch above", "the
brickwork and texture is different and more varied", "the rear crane is more detailed", "the lift has a diff layout". This
second one follows the mockup: straight walls to 3.35 m under a flatter crown, a brick picture of its own
(`salvage_brick`, eight kinds of brick in pale mortar, soot above the fire doors), a yellow lattice gantry astride the back end,
the coal bays at its foot, the ladder up the strap to the hopper's deck, and mine fans behind. The gantry hauls the coal bucket up
a sloping lattice way, because the owner also asked for "a hand operated lever lift from ground to the top at an angle and
then the coal or solid fuel is fed in from the top". Recipes, rates, cost and staffing did not change.

| Port | Tile from the north-west corner | Side | Height |
| --- | --- | --- | --- |
| fuel | 7, 0 | north | 0.8 m |
| fuel_s | 7, 6 | south | 0.8 m |
| water_in | 9, 5 | east | 0.65 m, and 0.35 m for the Water Pipe |
| steam_out | 9, 2 | east | 3.08 m |
| hot_water_out | 9, 3 | east | 1.05 m |
| heat_w | 0, 3 | west | 1.05 m |

It used to give heat on three sides. Now it has one brick main, in the middle of the west side. Beside a 40 m Process Chamber
at (0, 0) it stands at (3, -10), turned three quarters. The chamber's door for solid iron moved one tile west, to tile 2, so
that the wider tunnel leaves it free.

Behind the back wall stands the water barrel for burning diesel (owner, 27 December 2026): 4 m tall and 2.5 m across, on 2 m
supports. The water pipe, the steam pipe and the hot water pipe each go through the brick in a joint of their own
(`wall_joint`): a ring of bricks on end, a bolted iron plate and a packed gland. The steam pipe has bellows, lagging, a safety valve,
a stop valve and a gauge; the hot water pipe has lagging, a stop valve, a gauge and a drain cock. Smoke leaves by an iron
smokebox and a riveted duct. The ends are the size of the game's own pipes.

## How it works

Coal lies in plank bays, open where fuel arrives: two side by side in front, one at the back.

**The lift is worked by hand.** A cycle takes 64 seconds at normal speed:

1. One of the crew shovels coal from the open bay into the bucket at the foot of the way, then goes back to the lever.
2. Two people pump the see-saw lever, one at each end. It rocks 18 degrees either way on the shaft of the cable drum, and its two
   pawls turn the drum's toothed wheel on both strokes. A third pawl on the frame holds the wheel between strokes.
3. The cable runs from the drum (radius 0.26 m) up to a sheave at the end of the gantry, along the girder and down from the pulley
   above the hopper. 24 double strokes wind 7.83 m, exactly the way from the ground to the hopper, where the bucket tips.
4. The empty bucket runs down on the drum's brake.

One person alone takes twice as long over the pumping. The gantry has no motor. The game still books the crew on two stands at the
front edge, tiles 5 and 3 (`BuildingData.stands`); `world_view.gd` only draws them on the plot (`_at_the_lever`, with places from
`heat_model.gd` `post`). If a neighbour closes the front, the crew take other stands and the lever moves with nobody at it.

Two mine fans, turned by one crank, blow under the grates. Heat and smoke leave by the brick main, under an iron gate that a
counterweight raises while fuel burns and that drops when it stops. Two of the three fire doors stand open.

Burning coal, hot brick and a small light at the main's mouth show only while the module is producing (`shaders/coal_fire.gdshader`).

## Files

- `tools/blender/heat_source_tunnel_builder.py`, with the parts in `salvage_kit.py`, makes
  `assets/buildings/steelworks/salvage/heat_source_tunnel.glb` (114,239 / 43,463 / 12,867 triangles near / medium / far). The
  command is at the top of the file. It stops if anything crosses the plot edge.
- `scripts/heat_model.gd` moves it. `tests/carbon_asset_test.gd` checks it with the Carbon Source and the lance.
