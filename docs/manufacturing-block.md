# The manufacturing block

*Plan of 25 December 2026, waiting for the owner. Nothing here is in the game. All rates, crews, heights and power figures marked as proposals are provisional.*

**27 December: smaller, denser versions of this plan are proposed in [module-footprints.md](module-footprints.md).**

![The recommended block](plans/manufacturing-block.png)

**Recommendation: one 80 x 80 m block on the south edge of the steelworks** (the picture above). Steel leaves Cooling through its south side into a store that touches it, and a belt takes it down the middle. Six shops turn it into parts, one Block Yard makes concrete. Most shops touch, so ports join by themselves; three belts do the rest.

Rates below use the batches I first proposed; the owner's final ones (below) differ for pipe, wire, moving parts and vessels. At the old one-piece batches the same shops make 0.5 to 1 an hour and use only about 1.5 of the 6 steel the mill leaves.

## Modules

Every module needs 1 worker and has room for 2. Heights and machines are proposals.

| Module | Plot, height | Main machine | In, an hour | Out, an hour |
|---|---|---|---|---|
| Rolling Mill | 38 x 20, 12 m | looping mill | 6 steel | 24 sheet or 30 rebar |
| Press Shop | 26 x 16, 11 m | crank press, 5 m flywheel | 1 steel | 12 fasteners, or cores, insulators, copper plates |
| Machine Shop | 14 x 26, 9 m | vertical turning mill on a line shaft | 1 steel, 2 fasteners | 6 moving parts, or drills |
| Wire and Tube Works | 14 x 26, 8 m | 22 m chain draw bench | 2 steel or 2 copper | 8 pipes or 12 wire |
| Frame and Vessel Shop | 24 x 16, 12 m | riveting tower, plate rolls | 2 steel, 4 fasteners | 2 frames or 2 vessels |
| Assembly Shop | 32 x 22, 14 m | travelling crane over a turntable | parts | 1 motor or 4 electrical components |
| Block Yard | 20 x 14, 10 m | block press beside a [Mixer](mixer.md) | 4 cement, 8 sand, 2 water, heat | 12 concrete, or 8 blocks from 8 of it |

**Steel:** 6 + 2 + 2 + 1 + 1 = 12, all the steelworks makes. If it runs short, stop the mill first.

## Stores

All 10 x 6 m. A lorry reaches every one except S and P, which Cooling and the Wire and Tube Works fill.

| Store | Kind | Holds |
|---|---|---|
| S | Palletised | steel |
| C | Palletised | copper, iron, rubber |
| P | Palletised | wire, pipe |
| D | Palletised | rebar, sheet, finished blocks |
| F, G | Palletised | finished parts, frames, tools (motors only after fix 16) |
| M | Mixed | wood, clay, leather |
| B | Mixed | sand, cement, slag |

Mixed G1 has no ports, so its goods are carried in by hand until it is G2. Clay always goes by barrow to the Press Shop.

## Good, module, what it feeds

| Good | Made in | Feeds |
|---|---|---|
| Fasteners | Press Shop | frames, moving parts, motors, insulators |
| Pipe | Wire and Tube Works | tanks, columns, most TL2-3 modules |
| Wire | Wire and Tube Works | motors, electrical components |
| Moving parts | Machine Shop | motors, almost every module's cost |
| Sheet, rebar | Rolling Mill | magnetic cores, stores; reinforced blocks |
| Frames, vessels | Frame and Vessel Shop | equipment, tanks, engines |
| Motors, electrical components | Assembly Shop | G2 modules, the big halls |
| Concrete blocks | Block Yard | steelworks, plants |

## Power

These recipes need none today. I would start that way. A later rule could ask: mill 10 kW, Press Shop 5, Machine Shop 4, Wire and Tube Works 4, Frame and Vessel Shop 3, Assembly Shop 2. That is 28 kW, or four Water Wheels with generators.

## Build order

The order follows today's costs, so each stage pays for the next.

1. **Wire and Tube Works, Machine Shop, Store M.** They cost only moving parts, 10 pipes and wood. They give pipe, moving parts and the first fasteners.
2. **Rolling Mill, Assembly Shop, Stores S, C and P, main belt.** Assembly makes the first ten frames.
3. **Press Shop, Frame and Vessel Shop, Block Yard, the other stores, Site Office.** The press and riveting shops cost 5 frames each.

Stage 1 needs 25 moving parts, and Assembly needs 5 wire: salvage or the Workshop.

## New or reused

- **Reuse:** all recipes and building ids (`press_g1`, `machine_tool_g1`, `joining_g1`, `assembly_g1`, `drawing_extrusion`, `rolling_mill`), stores, belts.
- **New models and larger plots:** those six, and the Block Yard, which is also a new building.
- **New code:** finished goods leaving by belt, which today only Cooling, the pit and the Carbon Source do; ports set for the new plots.

## The big halls

`manufacturing_core_g1` (40 x 120 m, TL3) and `_g2` (TL6) run the same orders, 50% faster with two jobs. The block comes first and pays for the hall: its frames, wire, motors and moving parts take about 360 machine hours today and about 30 with the new batches. **Clash:** new batches speed up the hall as well, so check its rates. Keep the six ids, as hall bays choose orders by them. The block stays useful afterwards: the hall makes no pipe, sheet, rebar, frames or concrete.

## Other layouts ([picture](plans/manufacturing-options.png))

- **B, 80 x 44 m:** four shops, all touching, no belts. Cheaper, but no mill and no room to grow.
- **C, one main belt:** easy to read, but one full belt stops everything.

## Checked and not checked

[`plans/manufacturing_block.py`](plans/manufacturing_block.py) checks overlaps, joints, a way in on foot for every crew, a 4 m wide path for lorries and belt loads (main belt at most 15 of 30 an hour). Not checked: anything in the game, a 16 m lorry's turning circle, whether the ground south of the steelworks is free.

## Questions

1. Bigger batches: **yes** (owner, 26 December), and built the same day with the owner's quantities.
2. Is the south side right, or should it mirror to another edge?
3. Should the shops need power from the start?
4. Block Yard inside this block, or as its own early module?

---

## Recipe review: G1-G2 goods up to Tech Level 3

**What is still open is listed in [manufacturing-open-recipes.md](manufacturing-open-recipes.md) (26 December).**

From the game's catalogues on 25 December, 23:15,. Nothing was run in the game. Catalogue files were being edited that evening: "Steel G1 - Cast and cool" (`order_refinery_cast_steel_1`) went from 1 steel in 2 h to 6 in 1 h by 23:15, so I no longer list it.

**The short version.** The steelworks makes 12 steel an hour, but almost everything around it still makes one piece an hour or less. Iron is the worst: 1 every 8 hours. Fix problems 1 to 4 first. Without them the manufacturing block has too little to do and the player cannot pay for the steelworks itself.

All fixes are **proposals**. "Half speed" is today's rule for making G2 goods on a G1 module, so a 1 h recipe takes 2 h there.

### What a player needs

Sum of one of each building at TL1-3 and G1-G2, without the 40 x 120 m halls. "Work" is the cheapest chain in worker-hours a piece today, raw materials included. All of these have some route to raw materials, if the buildings on the way can be paid for (problems 1, 3 and 4).

| Good | Units, buildings | Cheapest recipe today | Host at G1 | Made an hour | Work |
|---|---|---|---|---|---|
| Iron G1 | 1026 in 108 | `melt_hematite`: 5 hematite, heat | Basic Furnace | 0.125 | 1.2 h * |
| Concrete block | 700 in 53 | `order_concrete_block_1_94ec3309ed03`: 1 cement, 1 sand, 1 water | Press | 1 | 5.4 h |
| Steel G1 | 688 in 51 | the steelworks | Cooling | 12 | 1.2 h |
| Moving parts G1 | 634 in 92 | `order_moving_parts_1_a667cf9006bf`: 1 wood | Machine Tool | 1 | 1.2 h |
| Piping G1, G2 | 462 in 66 | `order_piping_2_74152a7803b1`: 1 steel, 1 ceramics | Drawing & Extrusion | 0.5 | 6.5 h |
| Wire | 261 in 29 | `order_wire_2_e47445a95529`: 1 copper | Drawing & Extrusion | 0.5 | 5 h |
| Vessel | 101 in 26 | `order_vessel_2_4a8e923b9cc8`: 1 steel | Joining | 0.5 | 2.2 h |
| Frame | 91 in 19 | `order_frame_2_f3e775c7073d`: 1 steel, 1 fastener | Joining, Assembly | 0.5 | 4.3 h |
| Electrical components | 84 in 11 | `order_electrical_components_2_a1f10ea7492e`: 1 wire, 1 insulator | Assembly | 0.5 | 9.3 h |
| Copper plates | 60 in 10 | `order_copper_plates_1_bd2e36c05265`: 1 copper | Press | 1 | 4 h |
| Motor | 32 in 29 | `order_motor_2_77ddbd632552`: wire, magnetic core, moving part, fastener | Assembly | 0.5 | 20 h |
| Sheet | 22 in 4 | `order_sheet_1_rolled_steel`: 6 steel to 24 | Rolling Mill | 24 | 0.3 h |

\* The 1.2 h route is `order_iron_1_01f2481c7182` and needs 1 MWh a batch, which a player does not have (problem 5). The furnace route takes 8 furnace hours a piece.

Fasteners, insulators and magnetic cores are asked by no building, but go into the goods above. The repairable sites also ask 305 concrete, 210 wire, 120 steel, 50 moving parts G2, 70 electrical components, 46 piping and 20 motors. Construction Equipment G1 is a loan for 175 buildings.

### Problems, worst first

**1. Iron takes eight hours a piece.** *Partly built 26 December: `melt_hematite` now makes 6 an hour. The others are unchanged.* `melt_hematite`, `melt_scrap`, `smelt_scrap` and `cast_hematite` all give 1 iron in 8 h. The same furnace makes 12 molten iron an hour (`preheat_hematite`). The 80 x 80 m steelworks costs 120 iron, which is 960 furnace hours.
*Proposal:* `cast_hematite`: 12 molten iron to 12 Iron G1 in 1 h, in a sand bed at the furnace. `melt_hematite`: 12 hematite + 1 heat to 6 iron + 6 slag in 1 h, for camps without a steelworks.

**2. A Heat Source does not feed production orders.** It heats a touching furnace for the older recipes only. 148 orders take heat from the settlement's pool, 97 of them Medium or more, and only burners and the G2 furnace put Medium heat there. So `order_ceramics_1_93ec04caf95d`, `order_lime_1_167252b4ac01`, clay pipe (`order_piping_1_8099125b5a7a`) and copper smelting can stall beside a hot Heat Source. The first recipe for Medium heat takes 1 MWh of shaft power (`order_heat_2_87d02d7961c5`), at half speed on Burner G1.
*Proposal:* let orders take heat from a touching Heat Source, as `furnace_heat.gd` does for the older recipes. Until then drop the shaft power from `order_heat_2_87d02d7961c5` and `order_heat_2_74434fc8c8cf`.

**3. Concrete comes only from a press, which needs steel, which needs concrete.** *Solved 26 December: concrete and blocks are separate goods, and the Workshop makes both at half speed.* The steelworks costs 70 concrete blocks. The seeded stashes hold 60, and a comment in `starting_supplies.gd` still counts six modules. Cement also needs lime, which needs Medium heat.
*Proposal:* at the Workshop, 4 slag + 4 sand + 1 wood ash + 1 water to 6 Concrete Blocks G1 in 1 h. Slag and ash get a use. Seed 80 blocks. At the press: 2 cement + 4 sand + 2 water to 12 blocks.

**4. Pipe needs ceramics, ceramics need Medium heat, and the good heat sources need pipe.** *Solved 26 December: pipe can be made of brick, lead, iron, steel or copper.* With concrete but no pipe from salvage, a player can pay for 86 of the early kinds of building; with one pipe, 182.
*Proposal:* `order_piping_2_74152a7803b1`: 4 steel to 16 Piping G2 in 1 h, no ceramics.

**5. Electricity is priced for a power station.** 132 orders take 1 MWh or more; 91 of them make G1-G2 goods. One Water Wheel with its generator gives 0.008 MWh an hour, so 1 MWh takes 125 h.
*Proposal:* 0.01 MWh for G1 goods and 0.02 for G2.

**6. One steel in, one piece out.** 95 of the 107 G1-G2 orders on press, machine tool, joining, assembly, drawing and rolling modules make 1 piece an hour. Such a machine uses 0.5 to 1 steel an hour of the 12.
The owner set the amounts on 26 December 2026; they are listed under "Built" below.

Large machines (engines, compressors, transformers, hydraulics, vehicles' parts) can stay at one an hour.

**Built, 26 December 2026** (owner's quantities, an hour each):

| Good | Batches |
|---|---|
| Fastener G1 | 2 iron to 15, or 2 steel to 24 |
| Fastener G2 | 4 steel to 36; 2 Durable Alloy G1 to 36; or 24 Fasteners G1 + 2 steel to 30 |
| Frame G1 | 8 lumber + 12 fasteners to 2; 6 lumber + 2 iron + 12 fasteners to 4; 8 lumber + 2 steel + 12 fasteners to 6; 8 lumber + 4 Metal Scrap + 12 fasteners to 3; 12 lumber + 4 leather to 2 |
| Frame G2 | 6 steel + 12 Fasteners G2 to 4; 4 steel + 2 Durable Alloy G1 + 12 Fasteners G2 to 6; 6 Frames G1 + 2 steel + 12 Fasteners G2 to 4 |

Iron G1 is now enough for Fasteners and Frames.

The rest, built the same day. Amounts marked * are mine, because the owner gave none; the others are the owner's or were approved from my list.

| Good | Batches, an hour each |
|---|---|
| Iron G1, melted | 12 iron ore to 6 (+ 6 slag) |
| Concrete, Concrete Blocks | see [mixer.md](mixer.md) |
| Piping G1 | 4 bricks to 1; 4 lead to 2; 3 ceramics to 2; 6 iron to 3 |
| Piping G2 | 6 Copper G2 to 2; 4 steel to 2; 4 Steel G2 to 4; 2 Copper G2 + 2 Piping G1 to 2 |
| Wire G1 | 2 Iron to 12 (provisional), or salvage |
| Wire G2 | 2 Copper G2 to 24; 12 Wire G1 + 2 Copper G2 to 30; 36 Wire G1 + 4 Copper G2 to 60 |
| Copper Plates | 6 copper to 12 |
| Sheet G1 | 4 lead to 8; 4 iron to 8 |
| Sheet G2 | 8 Sheet G1 + 2 steel to 8; 4 steel to 12 (the Rolling Mill makes 24 from 6) |
| Moving Parts G1 | 4 wood + 4 leather to 2; 2 iron + 2 wood to 4; 4 iron to 8; 2 iron + 12 fasteners to 8* |
| Moving Parts G2 | 6 iron + 12 Fasteners G2 to 3; 4 steel + 12 Fasteners G2 to 6; 8 Moving Parts G1 + 12 Fasteners G2 to 4; 4* zinc or 2* Durable Alloy + 12 Fasteners G2 to 6 |
| Vessel G1 | 4 iron, 4 lead or 6 wood to 1*; 6 clay + 1 Low heat to 1*; 2 lead + 2 iron + 12 fasteners to 2* |
| Vessel G2 | 4 steel to 1; 2 steel + 12 Fasteners G2 to 1 |
| Insulator G1, G2 | 6 clay or 6 rubber + 6 fasteners to 6 |
| Magnetic Core G1 | 4 sheet to 2 |
| Electrical Components G2 | 4 Wire G2 + 4 insulators to 8 |
| Drill G1 | 1 wood + 1 steel + 2 fasteners to 2 |
| Tool G2 | 2 steel + 2 wood + 1 drill to 4 |
| Motor G2 | 4 Wire G2 + 2 cores + 2 moving parts + 4 fasteners to 2 |
| Roof Tiles G1 | 4 lumber to 16 |
| Tyre, steel belt | 4 rubber + 1 sulfur + 1 steel to 4 |

**The Workshop** does the work of the shops above at half speed (owner, 26 December). Each of its four grades makes goods up to that grade. Melting, firing, chemistry, cooking, medicine and weapons keep their own buildings. The list of machines is `BENCH_WORK` in `scripts/data/catalog.gd`.

**7. Iron G2 is asked where steel would do.** `refine_iron` gives 1 in 8 h. `order_magnetic_core_1_ae0c203be139`, `order_drill_1_fc29bceea425` and `order_agricultural_equipment_1_368b26421d18` all need it. This is most of a motor's 20 hours.
*Proposal:* accept Steel G1 instead. Core: 4 sheet to 2 cores. Drill: 1 wood + 1 steel + 2 fasteners to 2.

**8. Copper needs parts the player cannot make.** Copper ore goes through `concentrate_beneficiation_g1`, which costs a Hydraulic Equipment G3. The other way, `order_iron_1_01f2481c7182`, needs 1 MWh. Wire G1 is drawn from iron or salvaged.
*Proposal:* lower that bill to G1 hydraulics, and give the furnace 10 waste metal + 1 heat to 5 iron + 2 copper in 1 h, no electricity. That also gives waste metal a use.

**9. Moving Parts: no steel route at G1, and G2 needs Steel G3.** *Solved 26 December: iron at G1; iron, steel, zinc or Durable Alloy at G2.* G1 parts are made of wood or ceramics. G2 (`order_moving_parts_2_0ba34ace76fe`, `_dabea47ab6dc`) needs Steel G3, or solvent G3. That stops compressor G2, hydraulics G2 and engine G3.
*Proposal:* G1: 1 steel + 2 fasteners to 6. G2: 2 Steel G2 + 2 fasteners to 6.

**10. Welding Equipment G1 needs a TL4 furnace.** Its acetylene comes from calcium carbide, made only at `furnace_g3` (`order_calcium_carbide_1_acca94a64c6e`). It blocks `maintenance_g1`.
*Proposal:* allow the carbide at `furnace_g2` with 0.05 MWh.

**11. Steel G2 is a trickle.** `steel_g2` makes 2 in 16 h from 3 Iron G2. The orders give 1 an hour, for example `order_molten_steel_2_84304d518512`, and need oxygen at 1 MWh.
*Proposal:* on the G2 chamber, 12 molten iron + 2 carbon + 1 limestone + 1 oxygen to 6 molten Steel G2 in 1 h.

**12. Vehicles wait for diesel and tyres.** Diesel G2 from crude starts at TL4 (`petroleum_refinery_g1`, `gas_reactor_g2`); freshening stale diesel moved to TL2 on 26 December. Tyres (`order_tyre_1_c126b25d2003`) need sulfur, which comes only from cleaning gas or water.
*Proposal:* tyres of 2 rubber + 1 wire without sulfur.

**13. Orders that repeat a steelworks step.** `order_molten_hematite_1_96e7948b5706`, `order_molten_steel_1_2dccd52aa5da`, `order_hot_cast_steel_1_c81f80197cf7` and `order_steel_1_2bb4033f561c` do the job of the older recipes but take their input from the pool, which the older ones do not fill. A player who picks one gets a module that waits.
*Proposal:* hide them on modules that have the older recipe.

**14. The Rolling Mill's inlet asks for hot steel.** Its port takes `hot_cast_steel`; its recipes take cold steel. *Proposal:* change the port to steel.

**15. By-products and overflow.** Slag goes only into cement G2 and G4, wood ash only into `leach_wood_ash`, waste metal only into `order_iron_1_01f2481c7182`. Rebar (30 an hour) goes only into concrete G2-G3. *Proposal:* problems 3 and 8 use slag, ash and waste metal; add 4 rebar + 12 concrete G1 to 12 concrete G2.

**16. Motors, engines and compressors fit no shop store.** They are "oversize", so Palletised Storage refuses them. *Proposal:* make them palletised.

### Not checked

- How much salvage a real map holds. `docs/design/production-dependencies.md` says nothing is blocked once it is counted, so 3, 4, 8 and 10 are salvage gates, not dead ends.
- Research and skill gates.
- Whether the stalls in 2 and 13 look as I describe them in play. I read the code; I did not run it.
- The proposed quantities. They are my numbers, chosen to match 12 steel an hour.
