# Exhaust chimneys

The owner, 25 December 2026: the small one is the **Exhaust Chimney**, with one grade only. The large one is the **Large Exhaust
Chimney**, a line of three grades of which grade 1 is the only one in the game. Grades 2 and 3 are planned (`planned_grades` in
`data/catalog/ladders.json`); they have no building, so nobody can place them.

The small one is the **Exhaust Chimney**. Its
`exhaust_tower` type ID remains stable for saves; only the old default display
name is migrated. Player-assigned custom names are preserved.

**Large Exhaust Chimney** (`exhaust_chimneys`, once "Exhaust Chimneys": three thin silver stacks on 6 x 6 m) is a Production-menu building,
unlocked with Steelmaking. The owner, 24 and 25 December 2026: "Exhaust g1 should be a simple metal and brick chimney with a reinforced
wide base", "it should be 40m tall", "The brick support rings should only go up 3 rings".

- **Plot:** 10 x 10 m (5 x 5 tiles; the owner cut it from 12 x 12 m on 25 December), 40 m tall, so it clears the 19 m furnace and the 16 m chamber.
- **Look:** a leaning-walled brick block 8 m wide at the foot, with corner irons, two steel bands, a buttress on each side and a
  concrete ring beam; five brick steps; a round brick shaft with three steel rings up to 13.2 m; then eight lengths of bolted steel stack,
  sooty at the top. After `.asset-image/concepts/steelworks-g1/exhaust_brick_chimney-v1.png`.
- **How it works:** nothing moves. The height of the hot chimney draws the smoke. The pipes enter beside the middle of their walls, so the
  smoke swirls and drops its soot, which is raked out of the arched door. The 2.6 m mouth is as wide as the three 1.84 m pipes together.
- **Pipes:** the south one (tile 3, 3.2 m up) meets Ventilation. The north and east ones are blanked off. Fumes of modules that do not touch it
  reach it through their neighbours (docs/snap-pipes.md), or by a Gas Pipe to any free stretch of its wall (docs/gas-pipes.md).
- **Capacity:** 500 units an hour (owner). No workers, no power, no cleaning of the smoke.
- **Smoke:** each batch of the chamber or furnace behind the Ventilation sends a puff out of the mouth (`exhaust_network.gd`, `puff`).
- **Picking:** two colliders, the base and the chimney, so that what stands behind can still be clicked.

Build: `blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/exhaust_brick_chimney_builder.py --
--output assets/buildings/steelworks/salvage`, then import. Triangles: 34,029 / 10,980 / 3,445 (near / medium / far).
Tests: `large_exhaust_asset_test`, `exhaust_chimneys_test`, `exhaust_chimneys_render_test`.
The old silver model, its builder (`tools/blender/exhaust_chimneys_builder.py`) and its source are kept but no longer used.

## Exhaust Chimney

`exhaust_tower`, one slim chimney for one furnace. The owner, 25 December 2026: "Could we give one of the furnaces a small exhaust (5x5m)
which is just a 1 chimney. And reduce the need for exhaust to travel to the large exhaust chimney".

- **Plot:** 6 x 6 m (3 x 3 tiles; plots go by 2 m), 22 m tall. The 30 m furnace beside it is taller.
- **Look:** a plain cylinder, installed 25 December 2026. The owner: "thinner brick base, Basically no wedge shape, just a cylinder with the
  first 3m height made of brick", and "the brick can be a bit thcker than the recovered metal tube". So 3 m of round brickwork 2.4 m wide,
  then a 1.8 m steel tube of four recovered lengths. No steps, no wires. The soot door is on the north side, away from the pipe.
- **Pipes run on to the brickwork:** it is much narrower than its plot, so `PortSlide.core` and `GasPipes.wall` take a pipe to the middle.
- **Capacity:** 100 units an hour, which is one Basic Furnace (75) and its Heat Source (25). Set it against both at once.
- **In the 80 x 80 m plan** it stands, turned twice, between the south furnace and its Heat Source. The Large Exhaust Chimney then
  carries 126 an hour instead of 226, and nothing from that side has to cross the yard.
- **Pipes:** one south inlet 3.2 m up, for a Ventilation. Fumes of a machine that touches it enter wherever they share an edge. A Gas Pipe may
  come to its south, east or west wall.
- No workers, no power, no cleaning of the smoke. Cost and time are the modular defaults (10 bricks, 10 iron, 10 concrete; 48 hours).

Build: `blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/exhaust_small_chimney_builder.py --
--output assets/buildings/steelworks/salvage`, then import. Triangles: 6,091 / 2,191 / 953. Test: `small_exhaust_test`.
The old three-stack model, its builder (`tools/blender/exhaust_builder.py`) and its source are kept but no longer used.
