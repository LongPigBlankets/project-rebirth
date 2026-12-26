# Furnace heat, toxic exhaust and ash

Owner, 2026-12-25: "make the furnace require medium heat or high heat as appropriate for that kind of steel and iron but also give off toxic exhaust and ash". The levels follow `docs/design/goods-recipes-catalogue.md`. All quantities are provisional.

| Job | Heat | Ash a batch |
|---|---|---|
| Iron from ore: Melt, Preheat and Cast Hematite | 1 Medium | 0.2 / 0.5 / 0.1 kg |
| Melt Metal Scrap | 1 High | 0.2 kg |
| Refine iron | 1 High | 0.2 kg |
| Steel G1 in the Process Chamber | none: liquid iron and carbon bring their own | none |
| Steel G2 in the Process Chamber | 1 High | none |

| Fuel in the Heat Source, an hour | Gives | Ash |
|---|---|---|
| 2 kg Wood or 1 kg Solid Biofuel | 1 Medium heat | 0.1 kg |
| 1 kg Metallurgical Coal | 1 High heat | 0.2 kg |
| 1 kg Charcoal | 1 High heat | 0.05 kg |

- High heat also does Medium work. One Heat Source keeps one furnace going.
- The furnace takes the heat of one batch when it starts. Without it the status says what is missing: a Heat Source against the furnace, a hotter fuel, or only time.
- Heat passes only between modules that touch. The port slides to the shared wall (`goods-lines.md`).
- The Heat Source is unlocked with the Basic Furnace and costs 20 Brick and 5 Iron, so that the first furnace is not stuck behind Steelmaking.
- Wood Ash is now called Ash; its ID is still `wood_ash`.

## Toxic exhaust

A Basic Furnace gives off 75 an hour while it burns, a Heat Source 25. An Exhaust that touches either takes it. Several modules may share one stack. A Heat Source without a stack sends its fumes through the furnace or chamber it heats, and those send theirs through a Ventilation that has a stack. A Exhaust Chimney takes 100 an hour, a Large Exhaust Chimney 500.

Fumes with nowhere to go show as smoke over the machine and are named in its details. They do not harm anyone yet.

## Code

`scripts/furnace_heat.gd` (levels, stoking), `scripts/exhaust_network.gd` (`stack`, `report`), `scripts/world_state.gd` (`_production_tick`, `_finish_batch`), `scripts/operation_view.gd` (smoke), `scripts/steel_factory.gd` (`STUBS`: the pipe ends). Test: `tests/furnace_heat_test.gd`.
