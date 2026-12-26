# Loose Stores

Open storage for goods that are tipped rather than stacked: coal, slag, ore, sand, grain. All four grades stand on 10 × 6 m
(5 × 3 tiles) with the same ports: goods come in at the back of the west edge and leave by a trough in the middle of the south
edge, 0.8 m up. The player picks one loose good for each store.

| Grade | Building | Height | Heap drawn full at | Loads vehicles |
|---|---|---|---|---|
| 1 | Timber crib with a barrow ramp | 5.6 m | 500 kg | no |
| 2 | Brick bunker with a hand incline | 7.6 m | 1,000 kg | no |
| 3 | Concrete bunker on legs, bucket elevator | 13.2 m | 1,600 kg | yes |
| 4 | Two enclosed bins on steel legs | 14.0 m | 2,400 kg | yes |

Capacities, costs, research and unlocks are provisional. Goods stay in the settlement's one stock, as with Storage, so the
capacity is where the heap is drawn full, not a limit. Settlers carrying the store's good by hand bring it here when it is
nearer than Storage.

## Loading a pickup or a lorry

Grades 3 and 4 stand over a lane: the plot's middle row of tiles, open to traffic once the store is built. Select a pickup or
a lorry with a driver and secondary-click the store.

- The vehicle lines up with the clearer end of the lane, drives in, fills up under the sleeves and leaves by the other end.
- An empty pickup takes 30 game minutes, an empty lorry 1 hour. A part load takes its share. Goods leave the stock as they fall.
- One vehicle at a time, one good per load. If the stock runs out, the vehicle leaves with what it has.
- The load stays aboard (`cart.keep`) until the player unloads it; other full vehicles still return to Storage by themselves.
- A lorry is about 16 m long and stands out past both ends of the 10 m plot. Keep both ends of the lane clear, about 10 m for a lorry.

Sizes: pickup 2.2 m wide and 1.9 m high; lorry 3.4 m wide with its mirrors and 4.1 m high. The lane is at least 3.6 m wide
and 4.3 m high under the raised sleeves. `tests/loose_store_test.gd` measures the models, so a moved leg or ladder fails there.

## Files

- `tools/blender/loose_store_builder.py` builds the models: `-- --output assets/buildings/storage/loose [--grade n]`.
  `LANE`, `CLEAR` and `GATE` hold the lane's size. Nodes: Steel, Goods, Spill, and `Sleeve<i>`/`Stream<i>` for each mouth.
- `scripts/loose_store.gd` holds the goods, the heap, the lane (`dispatch`, `tick`) and the sleeves (`reaches`, `pour`).
  `MOUTHS` and `GATE` must match the builder.
- `shaders/loose_stream.gdshader` draws the falling goods. It runs on play time, so it stops on pause.
