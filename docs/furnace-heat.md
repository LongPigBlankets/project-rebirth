# Furnace heat, toxic exhaust and ash

Owner, 2026-12-25: "make the furnace require medium heat or high heat as appropriate for that kind of steel and iron but also give off toxic exhaust and ash". The levels follow `docs/design/goods-recipes-catalogue.md`. All quantities are provisional.

## How heat travels

Owner, 2026-12-26: "make heat transferable without steam only module to adjacent module and with a pipe along with steam transferable via pipe too".

- **By touch.** A machine that makes heat keeps it. A machine whose wall touches it takes what a batch needs. Corner to corner does not count, and there is no longer a pool of heat for the whole settlement.
- **The brick channel.** Owner, 2026-12-26: heat passing to a neighbouring module makes "a brick channel, covered, which directs heat to the adjacent module's heat inport". It forms by itself where two such modules touch, one for each pair, and shows while you are still placing either of them. It runs straight across the shared edge to the heat inlet if that lies on it, and otherwise to the nearest wall. If the machine stands more than 3 m back, or its inlet is on another side, the channel ends in a brick shaft with an iron lid and goes underground from there. The slots in its iron cleaning doors glow while there is heat to give. It costs nothing and takes no ground (`scripts/heat_channel.gd`, pictures in `docs/plans/heat-channels.jpg`).
- **By pipe.** A Steam Pipe laid up to any machine that needs heat brings it with the steam. Steam starts 1,000 m of range for each heat grade and cools on the way, so Medium work needs steam with more than 1,000 m left on arrival. The steam is used up.
- **In a line** of process machines, a heat maker against any one of them serves the line.
- A heat maker nobody draws on stops burning after four batches.
- **Basic Oven**, 4 x 4 m: 2 wood, 1 charcoal, 1 coal or 1 Solid Biofuel an hour to 1 Low heat. It does the job the kiln's own firebox did, and costs clay and wood so that the first bricks are not locked behind bricks. Put it against a kiln for bricks, or against a kitchen.
- Medium and High heat come from a Heat Source or a Burner, now against any machine, not only a furnace.

Tests: `tests/heat_rule_test.gd`, `tests/heat_channel_test.gd`.

## Furnace work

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

Diesel, with water (owner's amounts, 2026-12-27):

| In an hour | Gives |
|---|---|
| 10 L Diesel (G2) + 10 L Water | 1 Medium heat, 10 Steam, 4 Polluted Exhaust |
| 10 L Stale Diesel (G1) + 10 L Water | 1 Medium heat, 8 Steam, 2 Hot Water, 8 Polluted Exhaust, 2 Oil Waste |

- The steam is as hot as the fire: it leaves with Medium heat, 2,000 m of range. A Steam Pipe (3.08 m up) and a Hot Water Pipe (1.05 m up) join the east side.
- Two batches of steam wait inside. What no pipe takes after that blows off, so the heat never waits for the steam. With a pipe that still takes steam, it burns on although nobody takes the heat.
- The number of heat units (1 an hour, as from other fuels) and these waiting rules are provisional.

- High heat also does Medium work. One Heat Source keeps one furnace going.
- The furnace takes the heat of one batch when it starts. Without it the status says what is missing: a Heat Source against the furnace, a hotter fuel, or only time.
- The port slides to the shared wall (`goods-lines.md`).
- The Heat Source is unlocked with the Basic Furnace and costs 20 Brick and 5 Iron, so that the first furnace is not stuck behind Steelmaking.
- Wood Ash is now called Ash; its ID is still `wood_ash`.

The Water stands in a barrel behind the back wall (owner, 2026-12-27: "4m tall barrell, 2.5m diameter at max on 2m supports so 6m tall"). It holds 60 L, six batches (the amount is provisional). Its inlet (`water_in`, east side) takes a Water Pipe from a Pump or a Liquid Storage. The furnace boils what is in the barrel first, and the crew carry only what is missing from Storage.

## Toxic and polluted exhaust

Owner, 2026-12-27: Polluted Exhaust is "diff. from toxic exhaust which is worse and needs a skull and bones over the polluted icon". Toxic Exhaust now has that icon, over a darker cloud. It is shown among the outputs of every furnace and Heat Source job on solid fuel. Diesel gives Polluted Exhaust instead of the 25 Toxic Exhaust. A chimney takes either. Polluted Exhaust that no chimney takes waits for a scrubber, as with other recipes.

A Basic Furnace gives off 75 an hour while it burns, a Heat Source 25. An Exhaust that touches either takes it. Several modules may share one stack. A Heat Source without a stack sends its fumes through the furnace or chamber it heats, and those send theirs through a Ventilation that has a stack. A Exhaust Chimney takes 100 an hour, a Large Exhaust Chimney 500.

Fumes with nowhere to go show as smoke over the machine and are named in its details. They do not harm anyone yet.

## Code

`scripts/furnace_heat.gd` (levels, stoking), `scripts/exhaust_network.gd` (`stack`, `report`), `scripts/world_state.gd` (`_production_tick`, `_finish_batch`), `scripts/operation_view.gd` (smoke). Tests: `tests/furnace_heat_test.gd`, `tests/diesel_heat_test.gd`.
