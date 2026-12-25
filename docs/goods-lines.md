# Goods on belts, in troughs, pipes and channels

`scripts/goods_lines.gd`, drawn by `scripts/goods_belt_view.gd` and `scripts/carbon_trough.gd`. Test: `tests/goods_lines_test.gd`.

| Grade | One belt, trough or pipe carries |
|---|---|
| 1 | 30 an hour (owner, 2026-12-25) |
| 2, 3, 4 | 60, 120, 240 an hour (provisional doubling) |

Gas is slower: 6 an hour in a grade 1 [Gas Pipe](gas-pipes.md) (owner, 2026-12-25).

A paired belt carries twice as much. The Molten Metal Channel and Water Pipe exist at grade 1 only. Where a line mixes grades, its
slowest piece sets the pace. When several lines share a piece, whoever has waited longest goes first.

**What a line moves today.** A belt or trough takes goods from an outlet and sets them down in the store or module at its end, where
they join the settlement's stock:

- finished steel from the Cooling Station, on pallets;
- Iron Ore from a dig site, loose;
- spare carbon from a Carbon Source, loose. Carbon going to a Process Chamber keeps its own pace of 2 or 4 an hour.

Most other modules put their products straight into the stock and draw their inputs from it, wherever they stand. A belt from a store to
a module therefore only shows the goods; it does not limit the module. One grade 1 belt carries 30 of the 48 ore an hour that a fully
worked dig site digs, and the rest waits at the pit.

**When the far end is blocked,** goods wait at the outlet, 60 at most, and the panel says so. Taking up a belt sets its load down at the outlet.

The Mixed Storage G2 has a place for each: packed goods at the ends of its back, loose goods and a Water Pipe along it (docs/mixed-store.md).

Belts join palletised ports at 0.8 m. Loose goods need a single belt, which gets side boards. The Boiler's fuel inlet is at 1.3 m, too high for a belt.
The Grade 1 furnace has an ore inlet on its south side, where the belt runs on under its bins. The dig site has an ore outlet.
