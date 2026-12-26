# Casting Mould, grade 1: the casting wheel

Built 25 December 2026 on 20 x 36 m (10 x 18 tiles), 10.4 m tall, after the mockup
`.asset-image/concepts/steelworks-g1/casting_ingot_wheel-v1.png`. The owner asked for a casting wheel that makes ingots, poured into moulds
"with a thin strip connecting the slots for each ingot on its spoke", and that "doesnt handle cooling": there is no water here, and the
ingots leave glowing for the Cooling module.

## How it works

1. Molten Steel comes in by the channel on the west side, 0.8 m up, and fills a pan standing in a shallow pit.
2. The channel's end folds away. A rope hoist with a counterweight lifts the pan up a steel frame, where it tips.
3. The metal runs down a trough to a pot on the hub and through a spout into one mould plate: a runner along the spoke fills 24 ingots.
4. The wheel is 17 m across and has twelve plates. It turns one plate for each batch, by a hand-started engine and a pinion on its rim.
5. After nine plates the ingots are firm. A travelling hoist lifts the whole comb of ingots off the wheel, carries it to a table and
   breaks the strip off.
6. The loose ingots roll out of the south side, 0.8 m up, into Cooling, which must touch them.

An ingot is 0.73 x 0.28 x 0.15 m, the size of those on the pickup and the lorry. One batch is one casting: 6 Molten Steel into 6 Hot Cast
Steel every half hour, so up to 12 an hour (owner, 24 December). The 24 ingots are what a batch looks like, not a count of goods.

**The wheel holds nine castings**, so the first ingots reach the rollers after nine batches, about four and a half hours of work. The steel
itself is ready after every batch from the first. This is only a matter of what is drawn.

## In the game

- `scripts/casting_wheel_model.gd` works everything out from the recipe's progress and the number of batches done: no clock of its own,
  nothing extra in a saved game. Stopped work keeps its pose and closes the streams; an unusable building shows no hot metal.
- `shaders/hot_casting.gdshader` gives the ingots their colour by age, white to dull red, and fills them from the hub outward.
- Ports: molten (tile 0, 3, west) and casting (tile 4, 17, south). Costs, crew, recipes and research are unchanged.
- Picking: three colliders, the yard, the pan's frame and the hoist's beam.
- Cooling (docs/cooling-asset.md) stands against its south end, and takes the ingots at the colour they leave with.
- Grades 2 and 3 keep their old models.

## Build and tests

`blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/casting_ingot_wheel_builder.py --
--output assets/buildings/steelworks/salvage`, then import.

| Distance | Triangles, castings and all | Surfaces in the file |
| --- | ---: | ---: |
| Near, below 40 m | 100,490 | 50 |
| Medium, 40-100 m | 44,122 | 49 |
| Far, beyond 100 m | 18,710 | 47 |

The frame rate has not been measured.

Tests: `casting_asset_test` (size, ports, and a whole batch in 200 steps: ropes, pan, stream, hoist and rollers), and
`steel_render_test -- casting_mould` in the game itself. The old press can no longer be chosen in the game.
