# Footprints that fill the sites

*Plan of 27 December 2026, waiting for the owner. Only the Process Tower is in the game, in all four grades. The sizes of the Process Tower's four grades are the owner's; every other size, and what goes in each slot, is a proposal.*

**In short:** use three sizes. Modules on a belt or a lane are 10 m deep, hot modules are 20 m wide, and the big centrepieces are 40 x 40 m. In these plans only one joint carries something that is not a good: hot gas from the Reformer's furnace to its cooler. Both now stand in one module, so it is gone.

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
| Press | 12 x 6 | 26 x 16 | **16 x 10** | Same belt along the back edge; the owner accepted the G1 draft at this size. Four grades [drafted](plans/gauntlet/press/brief.md) on 28 December |
| Drawing | 12 x 6 | 14 x 26 | **16 x 10** | as above |
| Joining | 8 x 6 | 24 x 16 | **16 x 10** | as above |
| Rolling Mill | 12 x 6 | 38 x 20 | **20 x 24** | Owner, 28 December: it takes the place of Cooling and its two tanks in the 80 x 80 m steelworks. The two site plans still show 32 x 10 |
| Stores | 10 x 6 | 10 x 6 | **keep, turned** | The 6 m side faces the lane, so 5 fit in 30 m instead of 3 |
| Gas holder | 10 x 10 at G1, 12 x 12 above | 12 x 12 | **10 x 10** | Fits the row of stores |
| Flare | none | 12 x 12 | **10 x 10** | Like the Large Exhaust Chimney |
| Heat Source | 20 x 14 | 20 x 14 | **keep** | 14 + 26 = 40, the depth of the tower |
| Gas Reactor, instead of a Cracker | 6 x 6 | 24 x 20 | **18 x 18** | Owner, 27 December. The two site plans still show a Cracker of 20 x 26 |
| Reformer | 16 x 16 at G1, 26 x 20 at G2, and a Heat Exchanger as large again | 20 x 16 | **20 x 26** | Its heat exchanger stands inside. The two G1 modules take 512 m² today, this takes 520 |
| Heat Exchanger | 16 x 16 at G1, 26 x 20 at G2 | – | **2 x 6** | An attachment. 6 m is the side of the Gas Reactor and the Contactor |
| Settling Tank | 16 x 16 at G1, 26 x 20 at G2 | Diesel Works, 24 x 20 | **20 x 26** | G2 has this size already. It freshens diesel today, so no separate Diesel Works |
| Process Tower | **40 x 40**, was 12 x 12 | four modules, 20 x 20 to 14 x 14 | **40 x 40** | Owner, 27 December |
| Oil well | 30 x 30 | not planned | **keep** | It stands alone on its field; two turned stores make it 36 x 30 |

Every size holds for all grades of a module.

## The two sites

![The manufacturing row](plans/footprints-manufacturing.png)

**Manufacturing, 80 x 30 m.** Two rows back to back, so nothing but the other row's conveyor stands behind a conveyor. The upper row runs west, the lower one east. Wire and moving parts cross from one row to the other. The older block took 80 x 80 m and also held a Block Yard. The share built on hardly changes (63% against 60%); what falls is the size of the shops. When the mill rolls rebar instead of sheet, 30 an hour fills the lower row's conveyor and motor parts must share it.

![The petrochemical plant](plans/footprints-petrochemical.png)

**Petrochemical, 112 x 62 m.** 75% built on instead of 64%, on 10% less land, with 202 m of pipe instead of 366 m. The older plan also had a Coal Gas Bench; this one leaves it to the steelworks, where the coal is.

## Links that carry no in-game good

29 orders in the game already run through several machines, with 42 such links ([list](design/process-lines.md)).

| Where the link runs | Links | What becomes of it |
|---|---|---|
| Reformer's furnace to Heat Exchanger | 4 | gone, inside the Reformer |
| Between two machines that fit in the tower | 3 | gone, inside the tower |
| Gas Reactor to Heat Exchanger | 2 | the exchanger is attached |
| From another module into one that fits in the tower | 14 | a pipe into the tower, or touch |
| From one that fits in the tower to another module | 4 | a pipe out of the tower, or touch |
| None of these | 15 | stays |

This counts the Condenser, Contactor, Settling Tank, Separator and Liquid Filter as fitting in the tower. The Settling Tank is my addition to the [stacking list](design/buildings-and-modules.md).

**In these four chains:**

- **Manufacturing: none.** Every step makes a good that can be stored.
- **Oil well to tower: none.** All three cuts are goods.
- **Reformer: none any more.** The hot gas from its furnace to its heat exchanger stays inside the module.
- Olefins from ethane then go through a condenser and a column, which both fit in the tower.

**The 15 that stay** are in plastics, fertiliser and waste: Mixer to Liquid Reactor (5), Mixer to Granulator (4), Liquid Reactor to Granulator (2), and Gas Reactor to Drawing, Drawing to Granulator, Waste to Granulator and Waste to Drawing (1 each). They should keep the rule they have: the machines touch, a short duct forms by itself, and nothing can be stored on the way.

Heat, steam, fumes and coolant also pass between modules without being goods. They are services, not half-made products.

## Process Tower

![Free drafts of the four grades](plans/process-tower-grades-draft.jpg)

| Grade | Tech Level | Heights (owner) | Around the towers | Slots in each tower (my proposal, not built) |
|---|---|---|---|---|
| G1 | 2 | 50 m and 40 m | open pipe rack and pumps, a stair round each shell | 2 |
| G2 | 4 | 60 m and 45 m | welded shells, ten fans over the rack | 3 |
| G3 | 5 | 80 m and 60 m, and a third tank 10 m tall and 2 m across | sheet cladding, two decks of ten fans, a lift with bridges to both towers | 4 |
| G4 | 5 | as G3 | ceramic panels, eight larger fans, sight glasses on the trays, inspection robots, a glazed lift | 4 |

- **Every grade stands on 40 x 40 m**, with towers 20 m and 15 m across. The heights include the pipe on top.
- **The towers stand 10 m apart** instead of 6 m, in opposite corners. That is as far as the plot allows with a gallery round each.
- **Slots at G1:** crude into three cuts, kerosene, naphtha, solvent. G2 adds vacuum distillation and washing.
- **All slots work together.** Today a column runs one order at a time.
- **What cannot go in:** the Cracker makes coke, a solid, and the Reformer is a furnace.

### In the game

![The four grades in the running game](plans/process-towers-in-game.jpg)

Installed 27 December in place of the Process Column, one tower 8 m across and at most 24 m tall on 12 x 12 m. It is called Process Tower; its id is still `process_column`.

- **Every grade makes twice as much as the one below it** (owner, 27 December, a rule for all modules). G1 to G4 run at 1, 2, 4 and 8 times the speed. An order that starts at a higher grade counts from there. Recipes are those of the Process Column, and G4 makes what G3 makes.
- **Paint** (owner, 27 December): purple is the colour of petrochemicals.
  - G1: washed-out, rusty purple with a few grey and cream replacement plates.
  - G2: clean dark purple with white bands 2 m tall at the walkways.
  - G3: clean dark purple, with the slight differences in tone that G2 has.
  - G4: white with dark purple bands 3 m tall.
- **The Petrochemical Plant and the Petroleum Refinery** keep the colours of their chimneys and furnace boxes, with a purple stripe round the top and bottom of each box (owner). `tools/import_petrochemicals.gd` adds the stripes on import and leaves the model files alone.
- **Tech Levels** of G1 to G3 are unchanged. G4 has 5, with 200 chemistry instead of 150, like the other fourth grades (*mine*). It costs what G3 costs.
- **Ports:** crude in on the west edge, gas in north-west, liquid out east from the collecting drum. The other pipes at the edge are for show, because the rest of the products still go straight to stock.
- **What moves:** fans from G2, the lift from G3, the two robots at G4 (`scripts/process_tower_model.gd`). They stop when work stops.
- **Checked** by `tests/process_tower_test.gd`, and all 29 orders that run through several machines still join it (`tests/process_lines_test.gd`).

### Mockups

![Second mockup of the G1 Process Tower](plans/process-tower-g1-mockup-2.jpg)

Second paid picture, 27 December, approved by the owner without its water box and brick hut ([brief](plans/briefs/process_tower_g1_v2.md)). The owner found the plot of the [first](plans/process-tower-g1-mockup.jpg) too empty ([brief](plans/briefs/process_tower_g1.md)). Added: crude strainer and charge pump, a bank of heat exchangers, an oil and water separator pit, two receivers on the rack, a reboiler, a water box with cooling pipes, a valve station, a transformer and switchgear.

The build follows its shapes and finish, but takes places and sizes from the [draft at true scale](plans/process-tower-g1-filled-draft.jpg):

- The picture draws the slab about a tenth too wide for the towers, so the real plot is tighter. All pieces fit it in the draft.
- People are still too large.
- The desalter, a drum between the towers that washes salt out of the crude, is missing from the picture.
- The crude pipe and the six product pipes end at the slab edge, and the big tower's three draws leave at three heights.

Pictures of G2, G3 and G4, one paid order each: [G2](plans/process-tower-g2-mockup.jpg) ([brief](plans/briefs/process_tower_g2.md)), [G3](plans/process-tower-g3-mockup.jpg) ([brief](plans/briefs/process_tower_g3.md)), [G4](plans/process-tower-g4-mockup.jpg) ([brief](plans/briefs/process_tower_g4.md)).

### The models

[G1](plans/process-tower-g1-model.jpg) · [G2](plans/process-tower-g2-model.jpg) · [G3](plans/process-tower-g3-model.jpg) · [G4](plans/process-tower-g4-model.jpg)

One builder, `tools/blender/process_tower_builder.py`, draws all four on the same yard; the other three files only name their grade.

- **Left out, as the owner asked:** the water box behind the small tower and the brick hut in front, at every grade.
- **Where a picture and the plot disagree, the plot wins.** The pictures draw steps in the slab, people too large and the transformer in different corners.
- **Behind the small tower at G4** a block with three fans replaces the cooling shell.
- **Checked part against part:** what touches is joined on purpose. No pipe or bracket blocks a stair, a walkway or a bridge.

| Triangles | Near | Medium | Far |
|---|---|---|---|
| G1 | 188,688 | 60,576 | 17,640 |
| G2 | 215,664 | 73,824 | 23,096 |
| G3 | 256,140 | 81,404 | 26,236 |
| G4 | 239,768 | 77,496 | 27,456 |

The usual limits of 90,000, 36,000 and 12,000 were set for modules of 16 x 10 m; this plot is ten times that. The ruined refinery has 205,760, 72,225 and 26,973.

Build them again with `python3 .claude/skills/project-rebirth-module-blender/scripts/module.py build process_tower process_tower_g2 process_tower_g3 process_tower_g4 --out assets/buildings/process_tower`.

## Reformer and Heat Exchanger

![Free drafts of the three Reformer grades](plans/reformer-grades-draft.jpg)

| Grade | Tech Level | Furnace (owner, 27 December) | Around it (my draft) |
|---|---|---|---|
| G1 | 3 (*mine*) | one small improvised box | Box 8 x 8 m of scrap plate, a boiler as heat exchanger, a tank wagon's barrel as steam drum, chimney 20 m |
| G2 | 4 (*mine*) | two boxes of the same size as G1's, better materials, more equipment nearby | Welded plate, two heat exchangers, fans, pumps, switchgear, one shared chimney of 24 m |
| G3 | 5 (owner) | one large box in stainless steel and new materials, a sleeker shape with chamfers, same colours; a process column 15 m tall in the corner, upright tanks on the front side | Box 10 x 16 m (18 m before the tanks) of enamel panels between stainless edges, tubes behind one long window, steam drum and four air coolers on a stainless housing, heat recovery behind the box, chimney 30 m. Three tanks, 3 m across, clean the gas before the furnace |

![The three Reformers in the running game](plans/reformers-in-game.jpg)

**In the game since 27 December** (owner: "Put them in"), in place of the two Continuous Flow Heating Containers, whose building ids they keep (`flow_heater_g1` to `flow_heater_g3`). Each beside its mockup: [G1](plans/reformer-g1-model.jpg), [G2](plans/reformer-g2-model.jpg), [G3](plans/reformer-g3-model.jpg). All three stand on the same plot and take gas in at the west edge and send it out at the east edge in the same places. The mockups' slips were put right: no orange posts, a timber trestle and wires anchored on the slab at G1, an open chimney at G2, glass over the roof tubes and gas in from the left edge at G3. After the owner's review the same day: chipped paint and rust runs on G1's three lying tanks, a caged ladder to each of G2's roofs, and darker stainless steel with harder reflections at G3. Then: bolted branches where the gas pipes meet the roof pipes (G1 and G2), and a brick base round the foot of G1's chimney. Made by [`reformer_builder.py`](../tools/blender/reformer_builder.py)

- **All three stand on 20 x 26 m**, and each makes twice as much as the one below.
- **Colours** follow the big plants: a red box with a purple stripe at the top and bottom.
- **An hour:** 1, 2 and 4 batches at G1, G2 and G3. Two workers at every grade.
- **On their own** they make both kinds of synthesis gas and mixed olefins. Olefins G2 still need a Condenser G3 and a Process Tower beside them, and Acid G2 a Contactor. The Petrochemical Plant still makes all of the first four.
- **Gas** enters at the west edge and leaves at the east edge, at 0.45 m like every other gas opening, so a neighbour that touches joins by itself. The drawn pipes narrow and drop to that height over the last 70 cm.
- Costs and building times are *mine*: G1 brick, steel and piping; G2 more steel and two motors; G3 durable alloy and electronics.
- **Checked against Blender:** colours, rust, shine and relief of all three are the same in the game as in the exported files (`finish_carried_over_test`). [`reformer_test`](../tests/reformer_test.gd) covers the rest.

| Triangles | Near | Medium | Far |
|---|---|---|---|
| G1 | 95,262 | 25,780 | 7,198 |
| G2 | 93,352 | 34,542 | 10,404 |
| G3 | 89,358 | 33,712 | 13,478 |

![Free draft of the small Heat Exchanger](plans/exchanger-draft.jpg)

The owner's rule: if 75% or more of the Reformer's recipes need a heat exchanger, build it in. **4 of 5 do (80%)**, so it is built in.

| Recipe | Runs on | Heat exchanger |
|---|---|---|
| Fuel Gas G2, gas plant | Reformer | built in |
| Fuel Gas G2, from light fuel gas | Reformer | built in |
| Olefins G1, steam cracking | Reformer | built in |
| Olefins G2, from ethane | Reformer, then condenser and column | built in |
| Acid G2, from mineral chlorides | Reformer | not needed |
| Formaldehyde | Gas Reactor, then Contactor | **attached** |
| Acid G1, contact process | Gas Reactor G1, then Contactor | **attached** |

- **The attached Heat Exchanger is 2 x 6 m.** It fits between a Gas Reactor and a Contactor, 6 x 6 m each, so the three make a block of 14 x 6 m. The gas ports of all three already line up in the middle of that side.
- **It makes nothing by itself**, and no recipe changes. The game already refuses both orders without one. Today a Gas Pipe may also lead to it; Since the Gas Reactors came in, it must touch the Gas Reactor.
- Only 1 or 2 of a Gas Reactor's 21 to 32 recipes need it, so it stays a separate module there.

## The Gas Reactor

![Free drafts of the Gas Reactor in three grades](plans/gas-reactor-grades-draft.jpg)

The owner's decisions, 27 December: no separate Cracker. One Gas Reactor of 18 x 18 m, at most 25 m tall, handles cracking and other gas reactions. Every grade keeps what the grade below can make, adds equipment that opens more recipes, and makes twice as much. Coke, hydrogen and olefins leave the Gas Reactor.

Colours, the owner's rule of the same day: no terracotta red. Stainless steel, cream, off-white, white and dark metal. Purple, yellow and teal only by exception: here one purple band and the exhaust tip, yellow rails, and one teal drum. The reactor has small round portholes with a dim amber glow, no large windows.

The split below is in the game since 27 December (owner: "ok install them").

| Has | Opens | Recipes |
|---|---|---|
| G1, the basic machine | acetylene, ammonia from retort liquor, Lubricant G1, phosgene, Acid G2, seven catalysts | 12 |
| any grade with a Compressor beside it | ammonia, two ways to methanol | 3 |
| any grade with a Heat Exchanger beside it | formaldehyde, Acid G1 | 2 |
| G2 adds a regenerator | catalytic cracking, polyolefin plastic | 2 |
| G2 adds a solids feeder | Fuel Gas G2 from coal and coke, and from three kinds of plant waste | 4 |
| G2, higher grades of goods | Lubricant G2, Fuel Gas G2 from blended gas, two Iron Catalysts G2 | 4 |
| G3 adds a high-pressure stage | diesel from gas, high-throughput ammonia; no Compressor needed any more | 2 |

- **To the Reformer:** both hydrogen recipes and olefins from ethanol.
- **To the Process Tower:** separating Olefins G2 and G3.
- **Coke** was never made here. It gets a module of its own, the Coker below.
- **What gets later:** catalytic cracking moves from G1 to G2, one Tech Level. Olefins still come out of it as a by-product.

![The Gas Reactor with a Compressor and a Heat Exchanger beside it](plans/gas-reactor-attachments-draft.jpg)

Mockups: [G1](plans/gas-reactor-g1-mockup.jpg), [G2](plans/gas-reactor-g2-mockup.jpg), [G3](plans/gas-reactor-g3-mockup.jpg), approved 27 December, with portholes twice as wide in the model as drawn. Their briefs are in [`plans/briefs`](plans/briefs).

![The three Gas Reactors built in Blender, front and back, above their mockups](plans/gas-reactor-built.jpg)

Built the same day: `tools/blender/gas_reactor_builder.py` for all three grades. Grade 3 has two portholes, without the middle one of its mockup (owner). The glass is 1.2 m across in a rim of 1.9 m. Where the model differs from the mockups: the gas inlet ends in a flange on the west edge, at G1 and G2 the walkways stand on six round pillars set against their edge, with curved beams and braces, in place of the square frame (owner), two thick pipes join vessel and regenerator, the six bottles stand on one closed case, and the solids screw enters the vessel to the right of the ladder at G2 and to its left at G3, so that nothing passes through it.

![The three Gas Reactors in the running game, above the same models in Blender](plans/gas-reactors-in-game.jpg)

- **An hour:** 1, 2 and 4 batches at G1, G2 and G3, for what G1 can make. The slowest machine of a line sets the pace, so a G1 Compressor holds a G2 reactor at G1's pace.
- **Equipment is needed.** Recipes for the regenerator, the solids feeder and the high-pressure stage do not run one grade lower at half speed, as other goods of G2 and above do.
- **Gas** enters at the west edge near the front, leaves at the east edge, liquid at the front, all at the usual heights. The slim port for heat is gone, as at the Reformer: heat comes from what touches the reactor.
- **Tech Levels** 3, 4 and 5. G3 was 4 before, so its two recipes come one level later. That, the costs and building times (72, 96 and 120 hours) are *mine*.
- **Not done:** the Compressor needs no power for this work yet, and the Separator still makes the olefins it made before.
- [`gas_reactor_test`](../tests/gas_reactor_test.gd) covers all this; [`process_lines_test`](../tests/process_lines_test.gd) lays out every line.

The Compressor only has to touch the reactor, so no invented good passes between them. Its G1 is 12 x 18 m and fits one side exactly. G2 to G4 are still the older 8 x 6 m models.

## What does not work yet

- **Crude.** An oil well gives 1 an hour and the tower takes 10 a batch, so one batch an hour needs ten wells. The petrochemical plan already proposes 10 an hour a well.
- **The big refinery.** The G1 tower is nearly as tall as Petroleum Refinery G1 (59 m, 40 x 120 m) and comes two Tech Levels earlier. The G3 tower, at 80 m, is taller than Refinery G2 (72 m).
- **Heat Source 1 and the chimney** assume that fumes pass through the tower. Today they pass only through furnaces, Heat Sources, Ventilation and the Process Chamber.
- **Turned stores.** Between modules that touch, their ports slide. A belt still docks only at a store's set place.

## Checked and not checked

[`plans/module_footprints.py`](plans/module_footprints.py) checks overlaps, joints, a way in on foot, every pipe, and no joint over 30 an hour. Fuel stores are at least 16 m from fire and 40 m from the flare. The drafts come from [`process_tower_draft.py`](plans/process_tower_draft.py) and [`reformer_draft.py`](plans/reformer_draft.py), and [`process_tower_sheet.py`](plans/process_tower_sheet.py) labels them. Not checked: anything in the game, lorry turning circles, the fumes of the Cracker and Reformer, and power.

## The Coker

![Free drafts of the Coker in three grades](plans/coker-grades-draft.jpg)

The owner's decisions, 27 December: a new Coker makes all three grades of coke, "even though G2 is a little unrealistic", on 20 x 24 m. All three are in the game since the same day.

From grade 2, two drums take turns. One fills with hot residue; the other is drilled empty with water jets and drops its coke into the pit. The derricks and their drills are the mechanism that names the module.

After two photos of real cokers from the owner: the derricks are straight square towers with platforms and a bridge between them. Behind the drums a braced steel frame of four or five floors carries the drilling deck, pipes, stairs and a lift with its hoist house on top. The drums keep round walkways on round pillars in front. The steel is dark or grey, not the orange of one photo.

| Grade | Height | Adds | Opens | An hour |
|---|---|---|---|---|
| G1 | 33 m | one drum, one derrick, recovered equipment, coke pit with a grab, oil column, rear frame with a lift | Coke G1: 10 vacuum residue, 2 steam and Low heat make 3 coke, 4 heavy oil, 2 naphtha, 1 fuel gas, 2 sour water | 1 batch |
| G1, on heavy oil | | | Coke G1: 10 heavy oil, 2 steam and Low heat make 2 coke, 5 naphtha, 3 fuel gas, 2 sour water | 1 batch |
| G2 | 37 m | a second drum and derrick, a rotary kiln fed from the pit, driller's cabins | Coke G2: 5 Coke G1 and Medium heat make 4 | 2 batches of G1 |
| G3 | 40 m | a clean feed line: four filters and a slim tower | Coke G3: 1 aromatics and Low heat make 1 | 4 batches of G1 |

- **The recipes** for residue, Coke G2 and Coke G3 kept their amounts. They left the Rudimentary Kiln and the Coking Furnace, which keeps coal and charcoal.
- **Heat** comes from what touches the Coker, as at the Reformer and the Gas Reactor.
- **Heavy oil:** vacuum residue first comes from the Process Tower G2, at Tech Level 4, so the owner agreed on 27 December that G1 also takes heavy oil, which the first Process Tower makes. The amounts are provisional: less coke and more light products than from residue.
- **Equipment:** the kiln and the clean feed line cannot be done without, so no grade makes the next grade of coke at half speed.
- **Provisional:** costs, building times (96, 120 and 144 hours), unlocks and Tech Levels 3, 4 and 5.
- Drawn by [`coker_draft.py`](plans/coker_draft.py).

![The three Cokers built in Blender](plans/coker-built.jpg)

![The three Cokers at work in the running game](plans/cokers-in-game.jpg)

**Built in Blender and installed on 27 December.** The owner approved the G1 and G2 mockups, then changed G1: a single drum and derrick, with the rest of the plot filled by recovered equipment and improvised petrochemical structures. G2 keeps two, so it is twice G1. This overrides the two drums of G1 in the draft, the table and the G1 mockup.

- G1's [recovered equipment](plans/coker-g1-yard.jpg): a riveted boiler as the blowdown drum, a tank-wagon barrel for heavy oil, lorry radiators on scaffolding as the condenser, a lorry engine under a lean-to, three propane tanks and a water tank.
- G3's drums have smooth steel sides. The many bars in its mockup were a fault of the picture.
- The kiln's tube is [3.7 m wide in the middle and 2.7 m at both ends](plans/coker-kiln.jpg), at the owner's request on 27 December. The toothed ring sits on the wide part; its 48 teeth and the small wheel's 12 mesh.
- In every grade the crane drops coke on a slide that leads to the hopper beside the pit.
- **At work** ([`coker_model.gd`](../scripts/coker_model.gd)): the winch lowers and raises the drill in 46 seconds, and two drums take turns. The crane bites into the heap, carries the coke to the slide and lets go, once every 34 seconds. The small wheel turns the kiln. [`coker_test.gd`](../tests/coker_test.gd) checks all of it.
- Builders: `tools/blender/coker_builder.py`, `coker_g2_builder.py` and `coker_g3_builder.py`. Up to 164,000 triangles close up, 66,000 at middle distance, 24,000 far away.

Mockups, three paid pictures ordered by the owner on 27 December: [G1](plans/coker-g1-mockup.jpg), [G2](plans/coker-g2-mockup.jpg), [G3](plans/coker-g3-mockup.jpg). Briefs in [`plans/briefs`](plans/briefs). They keep the draft's layout. Corrected in the build: people are drawn about half as tall again as they should be; G3 lacks the purple band on its oil column and most of the rings on its filters, and shows a stray orange bottle.

## The Liquid Reactor

![Free drafts of the Liquid Reactor in four grades](plans/liquid-reactor-grades-draft.jpg)

The owner's decisions, 27 December: 18 x 18 m and four grades, at Tech Levels 1, 2, 4 and 5+. G1 is wood, brick and salvage, with recovered metal in many colours as on Assembly G1; G2 is cleaner, with proper machinery and piping; G3 matches the other plants of Tech Level 4; G4 is top of the line. The plot fills up more at every grade. The mockups were approved the same day.

**In the game since 27 December** (owner: "Put them in"), in place of the old single grade of 14 x 20 m at Tech Level 5. Builder: `tools/blender/liquid_reactor_builder.py`, models in `assets/buildings/liquid_reactor_plant/`.

![The four Liquid Reactors at work in the running game](plans/liquid-reactors-in-game.jpg)


![Each mockup beside its model](plans/liquid-reactor-models.jpg)

The stirred kettle stands in the same place at every grade, and its stirrer is the part that moves.

| Grade | What stands there | What it adds |
|---|---|---|
| G1 | An open iron kettle over a wood and coal fire in a brick ring, stirred by a lorry's engine through its own rear axle | Two feed tanks on a stand, a tank wagon's barrel for the product, a hand pump |
| G2 | A closed kettle with a steam jacket | Pumps, a closed screw for solids, a condenser over its drum, two filters, two tanks, a slim column |
| G3 | A larger kettle with two walkways | A second kettle, a high-pressure vessel with its own hydrogen compressor, two exchangers |
| G4 | The kettle in an eight-sided casing with a window on the real blades | Twin high-pressure vessels, a sealed section for acids with two washing towers, pump houses with fans |

What each grade can make. Every grade also makes all that the one below makes, twice as fast. The split is *mine* and follows the equipment.

| Grade | Tech Level | Opens | Recipes in all |
|---|---|---|---|
| G1 | 1 | soap (Toiletries G2), Lithium Salt G1, Iron Catalyst G1 | 3 |
| G2 | 2 | cleaned Diesel G2, Lubricant G1, Lithium Salts G2 and G3, Toiletries G3, one solvent, iodine, nine catalysts | 20 |
| G3 | 4 | Diesel G2 treated with hydrogen (two ways), Lubricant G2, amine, two plastics, one solvent, Toiletries G4, plastics catalyst | 29 |
| G4 | 5 | Acid G3, fluorine, two plastics made with phosgene or fluorine, aramid, Cleaning Products G4 | 35 |

- **Metals leave the Liquid Reactor.** Its old grade also had thirteen recipes for metals and alumina. The wet bay of the Metal Refinery makes all of them, and furnaces or electrolysers eight, so nothing is lost.
- **Equipment.** Orders that need the steam jacket, the filters, the high-pressure vessel, the second kettle or the sealed section do not run one grade lower at half speed. Other buildings that make the same goods keep their old rules (`equipment_of` in the recipe).
- **Two workers** at every grade. Building times 48, 72, 96 and 120 hours; those, costs, unlocks and Tech Levels are provisional.
- **Openings:** liquid in at the west (y 1 m), hydrogen in at the west from G3 (y 3 m), steam in at the west from G2 (y 9 m), product out at the east (y 3 m), vapour out at the north from G3 (x 3 m) for the Condenser. G1 burns its own fuel and has no steam opening. Heights are 9.6, 12.2, 18.2 and 21.8 m.
- **Moves:** the stirrers, and at G1 the lorry's shaft (`scripts/liquid_reactor_model.gd`). [`liquid_reactor_test`](../tests/liquid_reactor_test.gd) checks all of this.

How the liquid flows, after the owner's pass for engineering realism (27 December):

- **G1.** Both feed tanks stand lower than the kettle's rim, so a hand pump on the floor lifts from them. The small water tank stands above the rim and runs down by itself. The mix runs downhill from the kettle into the low product barrel, which has a vent. The engine stands on a bench so that its shaft lies flat enough for its joints.
- **From G2.** Steam enters the jacket near its top; the water it turns into leaves at the foot through a steam trap. The kettle is emptied from its lowest point. Every closed lid has a safety valve. Vapour enters the column near its foot, and a small cooler at the head sends part of it back.
- **G3.** The high-pressure vessel has a pumped ring, fed from the main kettle. Its product is cooled and let down through a valve into the drum. The kettle's vapour has the other cooler to itself.
- **G4.** Pumps sit in the lines of the twin vessels, and the second kettle drains to the product pumps. Every casing has bevelled corners and roof edges (`soft` in the builder).

Two rules from the owner's next review, the same day. **Pipes run straight along the plot and meet a vessel square on**: through its middle line, into the middle of a flat face, or upright into a lid. For this G4's eight-sided casings were turned so that their faces look along the pipes. **What stands on a roof fits on its flat part**, flange included: the fan house is wider now, and the washing towers are slimmer on a broader roof.

Checked: `--audit` on the builder follows every pipe from end to end. `AUDIT LEAN` names the ends that meet a wall at a slant and `AUDIT SLANT` the runs that leave the grid; the powder chutes and some of G1's hand-bent pipes remain. What it still lists is there on purpose: branches, brackets, spouts, the vent and the exhaust. The turning parts touch only their bearings, and at G1 the mix; the versions for a distance were looked at, and all four were seen at work in the running game.

## The Contactor

The owner's decisions, 28 December: a square tower with tall glass walls and water raining down inside, because the first version looked too much like the Gas Reactor. G4 has four cut-off corners. The rain keeps its own colour in any light, the square ducts are shiny stainless steel, and all four go into the game.

![The four Contactors at work in the running game, by day and by night](plans/contactors-in-game.jpg)

**In the game since 28 December**, on 12 x 18 m at every grade. Builder: `tools/blender/contactor_rain_builder.py`, models in `assets/buildings/contactor_rain_plant/`. How it was built: [`gauntlet/contactor_rain/build.md`](plans/gauntlet/contactor_rain/build.md).

| Grade | Tech Level | Height | Adds | Opens |
|---|---|---|---|---|
| G1 | 2 | 13.6 m | a timber tower with salvaged panes, a retort with a coal fire of its own | Coal Gas G1; washing Acid G1 and G2 and formaldehyde beside a Gas Reactor |
| G2 | 3 | 15.1 m | stripping column, filters, closed retort | carbon dioxide, sour gas and sour water, Coal Gas G2, Fuel Gas G3, carbon monoxide, washing phosgene |
| G3 | 4 | 19.6 m | guard bed | Coal Gas G3, washing one more plastic |
| G4 | 5 | 22.4 m | polishing columns | semiconductor gases, washing the specialist plastic |

- **The split of the recipes is *mine*** and follows the equipment (`contactors()` in `tools/recipe_revisions.py`). So are the costs and the building times of 48, 72, 96 and 120 hours. Every grade makes twice as much as the one below and keeps its recipes.
- **G1 burns its own coal:** 2 coal, half of it for the fire. It has no opening for heat.
- **The rain** carries its colour as its own light, so that sun and shade change it little. At night it gets a little more of it (`WATER_AT_NIGHT` in `scripts/world_view.gd`), but it does not shine like a lamp.
- **The ducts** of G2 to G4 are polished steel with painted bright and dark bands. G1 keeps its duct of old riveted tin, because it is salvage.
- **Moves:** the rain, the ripples and the pumps, all hidden or still when work stops (`scripts/contactor_rain_model.gd`). [`contactor_test`](../tests/contactor_test.gd) checks models, openings, recipes and rain.

## The Rolling Mill

![The three Rolling Mills at work in the running game](plans/rolling-mills-in-game.jpg)

**In the game since 28 December.** [The three grades beside their mockups](plans/gauntlet/rolling_mill/review.jpg).

The owner approved the draft on 28 December ("Ok create the mockups and them build it"). Built, reviewed and mended the same day: [`rolling_mill_builder.py`](../tools/blender/rolling_mill_builder.py), [build](plans/gauntlet/rolling_mill/build.md), [review](plans/gauntlet/rolling_mill/review.md), [goods on show](plans/gauntlet/rolling_mill/goods.jpg). Mockups: [G1](plans/rolling-g1-mockup.jpg), [G2](plans/rolling-g2-mockup.jpg), [G3](plans/rolling-g3-mockup.jpg).

The owner's decisions, 28 December:
- It rolls hot cast ingots straight from the casting wheel, without Cooling in between: single ingots, not one endless band. It wastes more metal than the Press. Three grades; after them the Press takes over.
- It keeps the serpentine chosen on 24 December, with equipment between the turns and above them.
- G1 looks like the old picture of 23 December, dark metal and brick, its machines rusty or salvaged, "so maybe" at Tech Level 1. The furnace, the casting wheel and the process chamber have no Tech Level, so nothing is missing for that.
- No chimney in any grade. Smoke goes into the air or to an outlet; the space goes to other equipment.
- It makes beams, copper plates and sheet from lead, copper, steel, iron and alloys.
- Beams of iron are Frame G1, beams of steel are Frame G2.
- The goods on show follow the recipe: when it makes frames, the yard and the rack show beams and beam joints, and no sheets or other goods.

![The steelworks today and with the mill](plans/gauntlet/rolling_mill/plan.jpg)

In the steelworks it stands in the place of Cooling and its tanks: 20 x 24 m, and nothing else has to move ([`rolling_plan.py`](plans/rolling_plan.py) checks it).

**How it runs:** ingots come in at the middle of the back edge, turn west, then ride five lanes through five stands in one row, longer and thinner after each. The last lane has the shear and the bin for the ends; the cooling rack lies beside it.

| Grade | Tech Level | Adds | Rolls |
|---|---|---|---|
| G1 | 1 | five stands with three rolls each on one shaft, a flywheel, a brick tunnel that keeps the ingots hot, an open smoke hood | hot steel, iron and copper; lead cold, because it is soft |
| G2 | 3 | a motor for every stand, a tunnel furnace for cold metal, a zinc bath, an outlet for the smoke on the west edge | also cold metal and old sheet |
| G3 | 4 | a finishing stand for very thin sheet, a smoke filter before the outlet | also aluminium and other alloys |

G1's table climbs and falls in the turns, because three rolls one above the other roll north on the upper level and south on the lower one. G2 and G3 lie level.

**What six ingots give** (the owner's amounts, 28 December; `rolling_mills()` in `tools/recipe_revisions.py`). A batch takes an hour at the first grade that can make it and half as long at the next. The soft metals lose most at the edges.

| From 6 ingots | Product | Waste Metal | From grade |
|---|---|---|---|
| lead | 15 Sheet G1 | 10 | 1, cold |
| iron | 10 Sheet G1, 15 Rebar G1 or 6 Frame G1 | 8 | 1 |
| copper G2 or better | 10 Copper Plates | 6 | 1 |
| steel | 30 Rebar G1 | 4 | 1 |
| steel | 10 Sheet G2, 4 Frame G2, or 30 Rebar G2 with 1 zinc | 4 | 2 |
| aluminium | 15 Sheet G3 | 4 | 3 |
| Lightweight Alloy | 20 Sheet G3 | 2 (*mine*) | 3 |
| Durable Alloy G1 or G2 | 20 Sheet G3 or 45 Rebar G3 | 2 or 1 | 3 |
| High-Temperature Alloy G1, the game's stainless steel | 20 Sheet G3 or 45 Rebar G3 (*mine*, as for Durable Alloy) | 2 | 3 |
| High-Temperature Alloy G2 or better | 15 Sheet G4 | 1 | 3 |

- **The ingots glow** (`scripts/rolling_feed.gd`). The mill takes them first from the Casting Mould that touches its north side, then from any mould that casts to order. G2 and G3 also heat cold metal from Storage. G1 has no furnace: only lead goes in cold, and zinc for a coat.
- **Its place** is behind the casting wheel instead of Cooling. The `steel mill` command builds it there and sets it to Rebar; `tests/dense_steelworks_test.gd` runs the whole works. The ruined works in the valley has a G3 mill, turned so that its inlet faces the casting line.
- **Smoke:** G2 and G3 send theirs, 10 an hour (*mine*), to an Exhaust at their west outlet, or into the air. G1 lets it out through its open hood.
- **What moved.** Sheet rolled a second time stays at the mill. Copper Foil needs the thin stand of G3, so new circuit boards wait for Tech Level 4. Wooden roof tiles and insulators are made at the Press and other modules only.
- **Not built into the rules yet:** the gas for the furnaces of G2 and G3, the water and G1's belt drive. The openings are there.
- Costs and the building times of 48, 96 and 120 hours are provisional.
- **Goods on show** follow the recipe and take the colour of its metal (`LOOKS` in `scripts/rolling_plant_model.gd`). [`rolling_mill_test`](../tests/rolling_mill_test.gd) checks models, amounts, the feed, the smoke and the goods.
