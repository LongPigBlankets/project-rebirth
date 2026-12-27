# Footprints that fill the sites

*Plan of 27 December 2026, waiting for the owner. Nothing here is in the game. The Process Tower's size is the owner's; every other size, and what goes in each slot, is a proposal.*

**In short:** use three sizes. Modules on a belt or a lane are 10 m deep, hot modules are 20 m wide, and the big centrepieces are 40 x 40 m. In these plans only one joint carries something that is not a good: hot gas from the Reformer's furnace to its cooler. Put both in one module and it is gone.

## The chains

| Site | Chain |
|---|---|
| Manufacturing | logs → Machine Tool → lumber; steel → Press → fasteners; both → **Joining** → frames |
| Manufacturing | steel → Rolling Mill → sheet → Press → cores; copper → Drawing → wire; Machine Tool → moving parts; all → **Assembly** → motors |
| Petrochemical | **oil well** → crude → Process Tower → light, medium and heavy oil → kerosene, naphtha, solvent, diesel |
| Petrochemical | heavy oil → **Cracker** → fuel gas, methane, tar or coke → **Reformer** → Fuel Gas G2 |

## Footprints

| Module | In the game | Earlier plan | Proposed | Why |
|---|---|---|---|---|
| Machine Tool, Assembly | 16 x 10 | 14 x 26, 32 x 22 | **keep** | Built; they set the 10 m depth |
| Press | 12 x 6 | 26 x 16 | **16 x 10** | Same belt along the back edge; the owner accepted the G1 draft at this size |
| Drawing | 12 x 6 | 14 x 26 | **16 x 10** | as above |
| Joining | 8 x 6 | 24 x 16 | **16 x 10** | as above |
| Rolling Mill | 12 x 6 | 38 x 20 | **32 x 10** | Exactly two shops long |
| Stores | 10 x 6 | 10 x 6 | **keep, turned** | The 6 m side faces the lane, so 5 fit in 30 m instead of 3 |
| Gas holder | 10 x 10 at G1, 12 x 12 above | 12 x 12 | **10 x 10** | Fits the row of stores |
| Flare | none | 12 x 12 | **10 x 10** | Like the Large Exhaust Chimney |
| Heat Source | 20 x 14 | 20 x 14 | **keep** | 14 + 26 = 40, the depth of the tower |
| Cracker | 6 x 6 and 8 x 6, two modules | 24 x 20 | **20 x 26** | Fills the 40 m under a Heat Source |
| Reformer | 16 x 16 at G1, 26 x 20 at G2, and a Heat Exchanger as large again | 20 x 16 | **20 x 26** | Furnace and cooler in one. The two G1 modules take 512 m² today, this takes 520 |
| Settling Tank | 16 x 16 at G1, 26 x 20 at G2 | Diesel Works, 24 x 20 | **20 x 26** | G2 has this size already. It freshens diesel today, so no separate Diesel Works |
| Process Tower | 12 x 12 | four modules, 20 x 20 to 14 x 14 | **40 x 40** | Owner, 27 December |
| Oil well | 30 x 30 | not planned | **keep** | It stands alone on its field; two turned stores make it 36 x 30 |

Every size holds for all grades of a module.

## The two sites

![The manufacturing row](plans/footprints-manufacturing.png)

**Manufacturing, 80 x 30 m.** Two rows back to back, so nothing but the other row's conveyor stands behind a conveyor. The upper row runs west, the lower one east. Wire and moving parts cross from one row to the other. The older block took 80 x 80 m and also held a Block Yard. The share built on hardly changes (63% against 60%); what falls is the size of the shops. When the mill rolls rebar instead of sheet, 30 an hour fills the lower row's conveyor and motor parts must share it.

![The petrochemical plant](plans/footprints-petrochemical.png)

**Petrochemical, 112 x 62 m.** 75% built on instead of 64%, on 10% less land, with 202 m of pipe instead of 366 m. The older plan also had a Coal Gas Bench; this one leaves it to the steelworks, where the coal is.

## Links that carry no in-game good

29 orders in the game already run through several machines, with 42 such links ([list](design/process-lines.md)).

| Where the link runs | Links | With the Process Tower |
|---|---|---|
| Between two machines that fit in the tower | 6 | gone |
| From another module into one that fits in the tower | 17 | a pipe into the tower |
| From one that fits in the tower to another module | 4 | a pipe out of the tower |
| Neither end fits | 15 | stays |

This counts the Heat Exchanger, Condenser, Contactor, Settling Tank, Separator and Liquid Filter as fitting. The Heat Exchanger and Settling Tank are my additions to the [stacking list](design/buildings-and-modules.md).

**In these four chains:**

- **Manufacturing: none.** Every step makes a good that can be stored.
- **Oil well to tower: none.** All three cuts are goods.
- **Reformer: one.** Hot raw gas goes from the furnace (`flow_heater`) to the Heat Exchanger. It counts for Fuel Gas G2 and for olefins from naphtha.
- Olefins from ethane need two more, both inside the tower.

**Proposal for the Reformer:** make the cooler part of it. The Heat Exchanger makes nothing by itself; it is only the second half of six orders. The other two, formaldehyde and Acid G1, would use a cooling slot in the tower.

**The 15 that stay** are in plastics, fertiliser and waste: Mixer to Liquid Reactor (5), Mixer to Granulator (4), Liquid Reactor to Granulator (2), and Gas Reactor to Drawing, Drawing to Granulator, Waste to Granulator and Waste to Drawing (1 each). They should keep the rule they have: the machines touch, a short duct forms by itself, and nothing can be stored on the way.

Heat, steam, fumes and coolant also pass between modules without being goods. They are services, not half-made products.

## Process Tower G1

![Free draft at true scale](plans/process-tower-g1-draft.jpg)

- **40 x 40 m.** One tower 20 m across and 50 m tall, one 15 m across and 40 m tall, pipes included. They stand on the diagonal, which leaves room for coolers and receivers in one corner and pumps in the other.
- **Slots (proposal):** two in each tower, four in all. G1: crude into three cuts, kerosene, naphtha, solvent. G2 would have three in each and add vacuum distillation and washing; G3 four in each. The towers and the plot stay the same.
- **All slots work together.** Today a column runs one order at a time.
- **What cannot go in:** the Cracker makes coke, a solid, and the Reformer is a furnace.

The game's Process Column is one tower, 8 m across and under 14 m tall, on 12 x 12 m.

## What does not work yet

- **Crude.** An oil well gives 1 an hour and the tower takes 10 a batch, so one batch an hour needs ten wells. The petrochemical plan already proposes 10 an hour a well.
- **The big refinery.** The tower is nearly as tall as Petroleum Refinery G1 (59 m, 40 x 120 m) and comes two Tech Levels earlier.
- **Heat Source 1 and the chimney** assume that fumes pass through the tower. Today they pass only through furnaces, Heat Sources, Ventilation and the Process Chamber.
- **Turned stores.** Between modules that touch, their ports slide. A belt still docks only at a store's set place.

## Checked and not checked

[`plans/module_footprints.py`](plans/module_footprints.py) checks overlaps, joints, a way in on foot, every pipe, and no joint over 30 an hour. Fuel stores are at least 16 m from fire and 40 m from the flare. [`plans/process_tower_draft.py`](plans/process_tower_draft.py) makes the draft. Not checked: anything in the game, lorry turning circles, the fumes of the Cracker and Reformer, and power.
