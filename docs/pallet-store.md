# Palletised Storage

Racks for goods that are stacked rather than tipped: boxes, crates, plates, bars, bricks and parts. Grade 1 only so far, on
10 × 6 m (5 × 3 tiles), 8.4 m tall. Goods come in on rollers in the middle of the west edge and leave on the east, 0.8 m up.
Built 25 December 2026 after the mockup `.asset-image/concepts/steelworks-g1/pallet_store_g1-v1.png`.

- Takes any mix of goods with the transport class `palletized` or `fragile`, plus iron, brick, hides, bottles and broken tools.
- Refuses loose solids, powders, liquids, gases, anything molten, hot cast or frozen, and goods too big for a pallet.
- No good belongs in both this and a Loose Store; `tests/pallet_store_test.gd` checks every good.

Capacity (500 kg), cost, research and unlock are provisional. Goods stay in the settlement's one stock, as with Storage, so the
capacity is where the racks are drawn full, not a limit. Settlers carrying such goods by hand bring them here when it is nearer
than Storage. Vehicles still unload at Storage only.

## What the racks show

There are 74 places: 72 on the racks, one on the lift and one in front. They fill in a fixed, scattered order by the weight of
goods held, and each kind of goods gets its share: cartons, crates, plates, pipes, ingots, parts, bricks or boards. `SHAPES` in
`scripts/pallet_store.gd` says which good looks like what; anything not named comes in cartons.

The builder makes one sample pallet of each look (`Load_<look>`), and the game draws the copies in batches, one per look and
distance. A full store is 60,500 / 19,700 / 5,000 triangles near, at medium distance and far; empty it is 25,800 / 8,700 / 2,800.
Goods on the racks are painted lighter (`INDOORS`), because they stand in the building's shade.

## Files

- `tools/blender/pallet_store_builder.py`: `blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python
  tools/blender/pallet_store_builder.py -- --output assets/buildings/storage`, then import. The racks' measures are repeated in
  `scripts/pallet_store.gd`.
- The lift is hand-wound and not animated. People reach the upper floors by the ladder beside it.
