# Component briefs: thermal_chemical

Rendered from `thermal_chemical.json` by `tools/component_briefs.py render`. Edit the JSON, not this file.

## Process Heat Recovery G1 · Buried-header heat connector (`process_heat_recovery`)

process_heat_recovery · G1 · TL2 · metallurgy · module · footprint 3×3, up to 7.4 m

**Role.** Gathers the heat that nearby Burners, Gas Turbines, Hydrogen Turbines and Heat Batteries made and that their own docked consumer did not take - up to six sources within 12 m, each through one buried pipe - and hands 90 % of it to up to three modules that touch its east, south and west faces. No fuel, no recipe, no workers: it is a connector, and it is what turns a compound's vented surplus into a second kiln, dryer or boiler feed.

**Real machine.** The hot-blast main and downcomer arrangement of an ironworks stove house, about 1860-1900: a refractory-lined header carried on roller saddles, flanged branch offtakes with goggle plates, a mitred expansion bend and a bleeder stack with a counterweighted cap. References: E. A. Cowper's regenerative stove (1857) and the hot-blast mains at Blaenavon and Ironbridge; Babcock & Wilcox, 'Steam: Its Generation and Use', breeching and flue chapters; Hutte, 'Des Ingenieurs Taschenbuch', hot-gas main practice.

**Why it is better than the rung below.** First rung, so the comparison is with having no module at all: a Burner has one heat port, the single consumer docked on it takes what it needs, and the rest is vented and lost. This is the only path that surplus has. What the model must make believable is the 10 % loss: a refractory lining rather than bare steel, 150 mm of lagging under thin cladding on every hot surface, one mixing plenum instead of six separate ducts so the losing surface area is small for the number of sources served, and a header whose bore is sized to pass a full throat so nothing is throttled and re-expanded. The buried run does not save anything by being buried - soil is a sink at 1-2 W/m.K and takes more from a bare pipe than air takes from a lagged one - so each run is itself lagged and drawn through a dry sleeve casing, and that casing is shown at the branch, the one part of the buried run the player ever sees.

**Hero.** The mixing plenum: a refractory-lined brick drum 3.4 m across and 2.6 m tall standing in the middle of the pad, crown at 4.0 m, hooped with iron bands and set so the south-west camera looks straight at the south and west throats in its flank.

**Tall element.** The bleeder stack on the north-east of the plenum crown: a brick-lined chimney 0.9 m square rising to 7.4 m with a counterweighted cap - the vent for heat that no outlet is asking for, and the far-zoom cue.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `heat_w` | [0, 1] | west | out | heat | 1.05 m | ['heat'] |
| `heat_s` | [1, 2] | south | out | heat | 1.05 m | ['heat'] |
| `heat_e` | [2, 1] | east | out | heat | 1.05 m | ['heat'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Foundation raft and ground-port apron | carries the plenum and the header, and shows where the buried runs come up so the connection count reads from the strategy camera | concrete slab 5.8 x 5.8 x 0.3 m with a 0.6 m recessed trench running east to west directly under the header, 0.7 m inside the north edge, and a cast kerb 0.7 m wide over the trench carrying six numbered cover plates 0.6 x 0.6 m on the same 0.9 m centres as the header's flange pads; a plate lifts exactly where a branch turns down and the rest stay bolted down, so the lifted plates and the branches above them read as one count from the strategy camera | concrete, iron | whole footprint less a 0.1 m margin, top at 0.3 m; trench, kerb and plates on the header line 0.7 m inside the north edge, to 0.45 m |
| Inlet header and expansion supports | the ground-port side: one long pipe that collects every buried run and carries it to the plenum, free to grow as it heats | refractory-lined pipe 1.20 m bore and 5.4 m long on axis at 1.5 m - sized to pass a full 1.10 m square throat, so six sources can feed three outlets without the header choking them - 1.70 m over its 150 mm lagging and banded thin iron cladding, finished in heat-class orange (ed9753) above the cladding straps, with six raised flange pads on its underside at 0.9 m centres, a mitred expansion bend at the east end, a bolted inspection door at the west end, three cast roller saddles on a brick dwarf wall 0.5 m tall and one fixed anchor bracket at the plenum end so it expands eastwards | iron, port_band, Lagging, brick | north side, 0.7 m inside the north edge, saddles from 0.3 m, pipe 0.65-2.35 m |
| Inlet branches | one branch per connected source, so the player counts the sources off the model; built by a kit function, not as six fixed models | 0.45 m flanged elbow off a header pad turning down through the raft into the ground - six of them pass 0.95 m2, about one throat's worth, which is what the header carries - with 0.6 m of visible orange pipe, a flange pair and a gasket ring, entering a 0.70 m dry sleeve casing whose collar stands 0.15 m proud of the lifted cover plate; the casing is the visible end of a lagged, sleeved buried run. Every unused pad keeps a bolted blanking plate so nothing dangles. Shown 0 to 6 times | iron, port_band, Lagging | under the header on the north side, 0.3-0.75 m; branch n at 0.9 m centres from the west end |
| Mixing plenum | the hero: brings six unequal hot streams to one temperature before they are split three ways, and is the mass that makes the module hold its heat | brick drum 3.4 m outside diameter and 2.6 m tall under a domed brick crown, 350 mm refractory lining, four iron banding hoops, a header nozzle on the north flank and three throat nozzles east, south and west, two bolted cast clean-out doors 0.5 x 0.5 m at 0.6 m in the north flank, 150 mm lagging under thin banded iron sheeting over the drum flank below the painted band, and a painted sheet cap over the dome with a 0.4 m band under it | brick, refractory, iron, Lagging, blue | centre, drum 0.3-2.9 m, painted cap and band 3.0-4.0 m |
| Outlet throats and dampers | the three heat ports and their shut-offs: a consumer docks tile to tile, and an outlet that is not asking is closed so heat is not pushed at it | three refractory ducts 1.4 m long from the plenum flank to the edge tile, aperture 1.10 m square with a sill at 1.05 m, an orange port pad and a dark inner lip at each mouth; a cast blade damper 1.0 m square on a horizontal shaft in each throat, worked by a chain on cast guide pulleys to a 0.4 m chain wheel and a brass index plate reading open and shut, all routed clear of the mouths; each duct is wrapped in 150 mm lagging under banded thin iron sheeting from the plenum flank to the port pad | refractory, port_band, iron, Lagging, brass | east, south and west centre tiles, throats 0.5-1.6 m; chain wheels on the plenum flank at 1.2 m, reachable from the ground |
| Pyrometer board | the one thing an operator reads: header temperature against plenum temperature, which is the whole health of the module | cast-iron board 0.7 x 0.5 m carrying two brass-cased dials and two brass thermocouple pockets, one tapped into the header and one into the plenum crown, with the impulse leads clipped down the drum | iron, brass | south-west of the plenum at 1.35 m, facing the south-west camera |
| Bleeder stack | vents what no outlet takes; the visible sink that keeps the module honest | brick-lined chimney 0.9 m square from the plenum crown to 7.4 m, iron banding every 1.2 m, a counterweighted hinged cap at the head and a drip skirt | brick, iron, ember | north-east of the plenum crown, 4.0-7.4 m |

**Paths.**
- Ground inlet (owner, DECISIONS.md section 1): this is not an edge port, not a connector area and not in port_classes. A buried run is drawn in this module's own map-mode interface, the red and green tile map, exactly as a slotted section's recipe is chosen on the Column. On the model it shows only as the header and its branches: up to six buried pipes rise into the Inlet branches -> Inlet header and expansion supports -> mitred expansion bend -> north nozzle -> Mixing plenum. The header's 1.20 m bore passes a full throat and the six 0.45 m branches together pass about the same, so a full set of sources is not throttled at the door. The model shows exactly as many branches as there are connected sources, 0 to 6; unused flange pads and apron cover plates stay bolted down.
- Mixing plenum -> west throat and damper -> heat_w (west centre tile, 1.05 m, 1.10 m square refractory throat). This is the legacy Heat Source's west outlet position, so a compound laid out around a Heat Source docks unchanged.
- Mixing plenum -> south throat and damper -> heat_s (south centre tile, 1.05 m).
- Mixing plenum -> east throat and damper -> heat_e (east centre tile, 1.05 m).
- What no outlet asks for: Mixing plenum -> Bleeder stack -> vented to air. Nothing is stored and nothing is hauled.

**Paint.** painted: the Mixing plenum's crown cap and the 0.4 m band beneath it - about 8 % of what the cameras see, all of it above 3.0 m, in the metallurgy muted blue; plain: header, branches, apron, throats, dampers, lagging cladding, clean-out doors, bleeder stack and raft stay brick, refractory, concrete and dark iron

**Accents.** brass: the two dial cases and the two thermocouple pockets on the Pyrometer board at 1.35 m - the only instrument on the module and the TL2 cue; brass: the cast index plates beside the three damper chain wheels, reading open and shut

**Moves.** OutletDampers (each blade swings 90 degrees from shut to open as its outlet asks for heat, and its chain wheel and index pointer turn with it); BleederCap (the counterweighted cap lifts a few degrees while surplus is being vented and drops shut when the outlets are taking everything)

**States.** idle: every damper shut, the throat mouths dark behind their blades, the bleeder cap down, no shimmer anywhere; running: open throats glow at the aperture, heat shimmers over the plenum crown, and the count of orange branches on the north side tells the player how many sources are feeding it; blocked: all three dampers shut, the bleeder cap wide open with a shimmer over the stack head, and the plenum flank glowing through its clean-out door seams - the heat it gathered has nowhere to go

**Differs from the rung below.** first rung

**Capital components.** brick, frame, sheet, insulation, piping

**Open questions.**
- Settled by DECISIONS.md section 1 and left here only as a consequence: the ground inlet stays a module-local feature drawn in the module's own map mode, with no entry in port_classes and no connector area. That means the validator sees a module with three outputs and no input, and cannot check that the six sources exist or are in range. If the batch ever wants that check, it needs a non-port record of the buried run, not a port class.
- TL2 for this module means brass instruments, no cable anywhere and hand chain wheels on the three dampers. If Recovery is meant to unlock late rather than early, TL3 with small damper motors and cast junction boxes would read better and would let the outlets modulate themselves. Which is intended?
- The proposed flue riser on the source tile is not yet ruled on. If it is confirmed, it should reuse this module's branch geometry so both ends of a buried pipe read as the same fitting; if it is not, a Burner's throat still glows at open grass.

## Furnace G2 · Electric arc furnace (`furnace_g2`)

furnace · G2 · TL4 · metallurgy · module · footprint 5×5, up to 12.0 m

**Role.** Melts scrap, sponge iron and ore with its own arc instead of a burner: three graphite electrodes strike on the charge, lime and Pure Carbon go in through the lid, and molten steel is tapped south at 0.8 m into a Casting Mould while slag is raked west into a pot. It keeps the blast furnace's ore-smelting recipes and adds every scrap and alloy melt, so it is the module that makes a steelworks out of a scrapyard - and the one that makes the settlement's power demand real.

**Real machine.** A 1960s-1980s ultra-high-power three-phase electric arc furnace with a top-charged swing lid, water-cooled sidewall panels and a tilting tap spout: the shape built by Demag, Lectromelt and Whiting from the 1960s and by Danieli and Fuchs after 1980. References: Fuchs Systemtechnik shaft furnaces (1980s); the AISE 'Making, Shaping and Treating of Steel', electric furnace steelmaking; Demag hydraulic tilting and electrode regulation practice.

**Why it is better than the rung below.** The blast furnace below it burns coke to make both the heat and the reduction, and it can never be turned down: it runs or it freezes. The arc puts the energy straight into the bath at the point it is needed, so the same tonne of steel takes far less carbon, the furnace can be stopped between heats, and the charge can be cold scrap instead of ore. Visibly: no stove house, no hot-blast main, no tuyeres and no slag runner the length of a cast house - a shell one third the height of the G1 stack with a transformer vault beside it and a water-cooled off-gas elbow where the downcomer was.

**Hero.** The tilting furnace shell: a barrel 4.6 m across and 3.2 m deep on a rocker cradle in the middle of the pad, refractory hearth below the slag line and water-cooled panels above it, lid ring at 6.4 m, turned so the tap spout faces south and the slag door faces west - both in the south-west camera at once.

**Tall element.** The electrode mast and swing gantry: three 0.45 m graphite electrodes in water-cooled arms on a mast rising to 11.4 m, with the counterweight box and the hoist sheaves at the head. It is the far-zoom cue and the only silhouette in the compound that turns.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `charge_in` | [1, 0] | north | in | palletized | 0.8 m | ['scrap', 'alloy_scrap', 'sponge_iron', 'waste_metal'] |
| `carbon_in` | [2, 0] | north | in | carbon | 1.2 m | ['carbon'] |
| `flux_in` | [3, 0] | north | in | bulk | 0.8 m | ['lime', 'flux', 'hematite', 'limestone'] |
| `exhaust_out` | [4, 0] | north | out | exhaust | 3.2 m | ['carbon_monoxide', 'carbon_dioxide'] |
| `air` | [4, 2] | east | in | air | 1.05 m | ['air_gas', 'oxygen'] |
| `coolant_in` | [1, 4] | south | in | liquid | 0.65 m | ['water'] |
| `slag_out` | [0, 2] | west | out | bulk | 1.3 m | ['slag'] |
| `molten_out` | [2, 4] | south | out | molten_steel | 0.8 m | ['molten_steel', 'molten_hematite'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Foundation and slag bay | carries the cradle, gives the slag pot a level stand and catches what the tap spills | concrete raft 9.6 x 9.6 x 0.6 m with a kerbed slag bay 2.2 x 2.0 m on the west and a shallow spill pan 2.4 x 1.2 x 0.25 m under the tap launder on the south, both lined with spill refractory; there is no tap pit - the shell tilts and pours into the launder, and no ladle is shown | concrete, refractory | whole footprint, top at 0.6 m; spill pan floor at 0.35 m |
| Tilting cradle and rams | rocks the whole shell south to tap and west to slag off; the mechanism the module is built around | two cast rocker segments of 4.8 m radius running on toothed rails and tied by a 0.5 m box beam, driven by two hydraulic rams of 0.28 m bore and 1.6 m stroke on trunnion feet, with hose loops, a power pack cabinet 1.2 x 0.8 x 1.1 m and hazard-striped guards across the travel; 15 degrees south, 12 degrees west | iron, MachinePaint, safety_yellow | centre under the shell, 0.6-2.2 m; power pack against the east edge |
| Furnace shell | holds the bath: refractory where the steel and slag sit, water-cooled panels where the arc radiates | steel barrel 4.6 m outside diameter and 3.2 m deep, lower 1.3 m refractory-lined on a rammed hearth, upper 1.9 m of vertical water-cooled panels whose visible header pipes and hose tails run to the cooling water ring header, top flange at 5.4 m, and a tapping spout on the south quadrant at 2.4 m | refractory, iron, Lagging | centre, 1.4-5.4 m on the cradle |
| Furnace lid | the vessel's own water-cooled lid - not a shed or a building roof - carrying the three electrode holes, the fourth hole for off-gas and the fifth for flux | domed lid 4.8 m across with a 0.9 m rise, a refractory delta section around the three 0.6 m electrode holes, water-cooled panels outboard fed from the cooling water ring header, and a fifth hole for flux; charging is over the shell lip through a part-opened lid, not a full swing - the mast lifts it 0.7 m and slews about 28 degrees, which slides the lid roughly 2.0 m off centre to the south-east and opens a crescent along the north-west lip for the fixed charge chute. The lid's far edge then stands about 4.4 m from the shell centre, inside the module's own 5 m half-width, so nothing overhangs a neighbour's tiles; the off-gas elbow parts at its air gap as it goes. Upper surface and ring painted | blue, refractory, iron | over the shell, 5.4-6.4 m closed; slides about 2.0 m to the south-east when open, staying within the footprint |
| Electrode mast, arms and clamps | holds and regulates the three electrodes and swings the lid aside for a charge | welded box mast 0.9 m square on a slew bearing rising to 11.4 m, three water-cooled arms 3.2 m long at 5.8-7.2 m with spring-hydraulic clamps and hose loops off the cooling water ring header, a hoist with a counterweight box at the head, and three 0.45 m graphite electrodes showing 4.5 m of column; a black control cable loop runs up the mast on cleats to the clamp heads. A stub rack of two spare electrode sections stands against the mast foot on the north-east at 0.6-2.6 m, and the arms are the change access: electrode carbon is a recipe input, not a port | iron, MachinePaint, cable_black, ArcGlow | north-east quarter, base at 0.6 m, top at 11.4 m; electrodes over the lid |
| Off-gas elbow and duct | takes the fourth-hole gas away through a deliberate air gap that burns the carbon monoxide before it leaves | water-cooled elbow 1.0 m bore off the lid, fed from the cooling water ring header, with a 0.25 m adjustable gap-air slip joint that is also the parting line when the lid slides for a charge, then a lagged duct on its own trestle rising north-east to the exhaust flange at 3.2 m on the north-east corner tile, with a port pad at the mouth; the flange and its trestle own that corner outright - no cabinet or vault stands in front of it. Hood painted on its upper shell | blue, iron, Lagging, port_band | from the lid at 6.4 m over the north-east quarter, down to the north-east corner tile at 3.2 m |
| North charging gear | everything that comes in over the north edge: scrap by conveyor into the part-opened shell, lime and ore by chute through the closed lid | roller conveyor 1.2 m wide ending at the north edge at 0.8 m in the palletized class's own roller-end fitting - its stop bar is the in-direction cue built from the port fitting and carries the port band, not the module's safety yellow - then a tipping cradle that upends the bucket and a fixed chute 1.4 m wide falling to the shell lip under the opened crescent; beside it a bulk chute mouth at 0.8 m into a 1.2 m surge box with a slide gate, a 0.4 m pipe over the lid and a swivel spout into the fifth hole | iron, MachinePaint, port_band, safety_yellow | north-west and north-centre, from the north edge at 0.8 m up to the shell lip at 5.4 m and the lid spout at 6.6 m |
| Lance manipulators | the two things driven through the slag door: the carbon lance that foams the slag, and the oxygen lance that decarburises the bath | a 0.9 m cubic carbon hopper fed from the north carbon chute at 1.2 m with a rotary feeder and a 0.12 m water-cooled lance on a swinging arm; beside it a 0.2 m lagged header from the east flange at 1.05 m through a two-valve manifold and a flow plate to a 0.1 m oxygen lance on a carriage running a 2.4 m rail. The rail sits at 3.4 m, above the 3.0 m slag-door sill, so both lances enter angling down into the bath rather than pointing up at the roof, and it runs north to south along the shell's west flank inside the 2.7 m west bay rather than east to west across it; the 2.6 m deck below is the standing level and the carriage is reached from it. Both lance tips glow when in | iron, MachinePaint, ember | north-west hopper 1.0-2.4 m; east header at 1.05 m; rail at 3.4 m on the shell's west flank, 2.4 m long north to south, swinging arm pivoting from the hopper head |
| Tap launder and spout | carries molten steel from the shell's tapping spout out to the south port; one tapping practice, not two | the shell's own refractory tapping spout on the south quadrant at 2.4 m pours into a refractory-lined launder 0.5 m wide with a flared catch mouth 1.6 m across, head at 1.2 m under the spout's swept position and falling to a lip at 0.8 m on the south centre tile, with a splash shield either side and a drip lip over the spill pan. There is no eccentric bottom tap, no slide gate and no ladle: the shell tilts, the spout pours, the launder carries | refractory, iron, ember | south of the shell, launder 0.8-1.2 m, catch mouth under the spout at 1.2 m |
| Slag door and launder | the working door: slag is raked off west, and both lances go in through it | refractory-framed door 1.1 x 0.8 m in the shell's west side on a hydraulic lift, a rabble rack beside it, and a short refractory launder falling from the sill to a chute lip at 1.3 m on the west centre tile | refractory, iron, ember | west of the shell, sill at 3.0 m, launder 1.3-2.8 m |
| Transformer vault and bus tubes | the defining electric-furnace element: the power arrives inside the module's own footprint, never at an edge | windowless steel vault 3.4 x 2.4 x 3.2 m with louvred panels, a lagged oil cooler on its flank fed from the cooling water ring header, and a painted upper casing; water-cooled copper bus tubes 0.2 m across run in a flexible loop north along the east bay and then west over the shell to the electrode arms | blue, iron, copper | east edge, south of the air port: 2.4 m deep in the 2.7 m east bay, its 3.4 m length running north to south from 1.1 m to 4.5 m south of centre, 0.6-3.8 m. The north-east corner is left entirely to the off-gas duct and its flange |
| Operating deck, stair and stack light | reach to the slag door, the lance carriage and the clamp heads, and the one lamp that reads at distance | open-grid deck 6.0 x 1.4 m at 2.6 m with a safety-yellow handrail and toe plate, a straight stair rising north from the south-west corner - the south-east corner now carries the transformer vault - and a three-lamp stack light on a 1.2 m post at the stair head | iron, safety_yellow, beacon_green, beacon_amber, beacon_red | along the west and south flanks, deck at 2.6 m; stair in the south-west corner, and all rails, stringers and toe plates kept at least 1.6 m clear of the slag, molten and coolant port mouths |
| Cooling water ring header | makes the water-cooling real: every water-cooled item on this module is fed and returned from one visible circuit that starts at a port | a 0.15 m flow header and a 0.15 m return header rising from the south coolant flange, round the shell at 2.0 m and 2.3 m on cast brackets, with a valved hose loop to each sidewall panel row, a flexible loop up to the lid ring, branches to the off-gas elbow, the three electrode arms and the bus tubes, and a return leg to the vault's oil cooler; a flow-indicator board of six sight glasses and a temperature dial stands on the deck at 1.4 m where the south-west camera reads it | iron, MachinePaint, port_band, Water | from the south coolant flange at 0.65 m, round the shell at 2.0-2.3 m, risers to the lid ring and arms up to 5.8 m |

**Paths.**
- charge_in (north, 0.8 m palletized) -> North charging gear conveyor -> tipping cradle -> drop chute -> Furnace shell, through the crescent the part-opened lid leaves along the north-west lip. The honest partner that exists today is the installed Cooling module, whose steel out is palletized at 0.8 m: the scrap loop back into the arc furnace. A future Dry Storage or Crusher would dock the same way.
- carbon_in (north, 1.2 m carbon chute) -> Lance manipulators carbon hopper -> rotary feeder -> lance through the Slag door and launder -> Furnace shell. Docks a Carbon Source G1 or G2 carbon out at 1.2 m directly on the north edge, on tile [2,0], the Process Chamber's carbon tile. It stays a single port and not a connector area: carbon appears once on this module, and the only other chute-class connection is slag_out, which is an output on the opposite edge (DECISIONS.md section 11).
- flux_in (north, 0.8 m bulk chute) -> North charging gear surge box -> slide gate -> fifth-hole spout -> Furnace lid -> Furnace shell. Also a single port: bulk appears here as an input and at slag_out as an output, and an input and an output of a class are two ports on opposite edges, never one area.
- air (east, 1.05 m) -> lagged header -> manifold and flow plate -> Lance manipulators oxygen lance -> Slag door and launder -> Furnace shell. This is the one port kept from the installed Basic Furnace, in the same place on the middle of the east edge at the same class and height: a Ventilation or Compressor meets it, rotated as the player likes (DECISIONS.md section 2). What it does not survive is the footprint change - see contract_delta.
- coolant_in (south, 0.65 m liquid) -> Cooling water ring header -> sidewall panels, lid ring, off-gas elbow, electrode arms, bus tubes and the vault's oil cooler -> return header -> back out through the same flange pair. Every water-cooled item named on this module hangs off this one circuit; the tile follows Process Chamber G3, which carries coolant_in on a south tile at 0.65 m.
- Furnace shell tilted 15 degrees south -> tapping spout on the south quadrant -> Tap launder and spout -> molten_out (south, 0.8 m launder). The tile matches the Process Chamber's molten out, so a Casting Mould docks south without re-laying the compound.
- Furnace shell -> Slag door and launder -> slag_out (west, 1.3 m bulk chute). The upper bulk tier is used because the door sits on a tilting shell above deck level; a 0.8 m chute would need a lift the module has no room for.
- Furnace shell -> fourth hole -> Off-gas elbow and duct with its gap-air slip joint -> exhaust_out (north-east corner, 3.2 m). Docks the Exhaust Tower or Exhaust Chimneys at the standard exhaust tier, and the corner is clear for it now the transformer vault has moved to the east edge.

**Paint.** painted: the Furnace lid's upper surface and ring at 5.4-6.4 m, the Off-gas elbow hood, and the upper casing of the Transformer vault - roughly 18 % of what the cameras see, all above 2.6 m, in the metallurgy muted blue; plain: shell, cradle, rams, launders, doors, charging gear, deck and raft stay refractory, dark iron, machine grey and concrete

**Accents.** safety_yellow: the operating deck handrail, toe plate and south-west stair stringer, the hazard-striped guards across the tilt rams' travel and the guard rail under the lance carriage rail, all kept at least 1.6 m clear of every port mouth. The stop bar at the charge conveyor mouth is not an accent: it is the palletized class's own in-direction cue, built from the port fitting and banded with the port band, because no yellow may come within 1 m of a port; cable_black: the control cable loop from the transformer vault up the mast to the electrode clamp heads; copper: the water-cooled bus tubes from the vault to the three arms; beacon_green / beacon_amber / beacon_red: the three-lamp stack light on the deck post at the stair head

**Moves.** ElectrodeColumns (each electrode rides up and down through about 0.6 m as the arc is regulated, and they sink slowly as they burn away over a heat); LidSwing (the mast lifts the lid 0.7 m and slews about 28 degrees, sliding it roughly 2.0 m to the south-east and opening a crescent along the shell's north-west lip that the fixed charge chute drops through; the lid's far edge stays about 4.4 m from the shell centre, inside the footprint, and the off-gas elbow parts at its air gap. It returns and seats on the lip to melt); FurnaceTilt (rocks 15 degrees south to tap and 12 degrees west to pour slag off the door sill. The tapping spout is set on the same 4.8 m rocker radius as the cradle, so through the whole 15 degrees it swings along a short arc that stays over the launder's 1.6 m flared catch mouth; the stream lengthens as the tilt deepens but never leaves the mouth); LanceCarriage (runs south and the arm drops the oxygen lance down through the slag door - entering above the 3.0 m sill and angling into the bath - then withdraws when the blow ends)

**States.** idle: lid closed and level, electrodes parked high, rams retracted, no glow, the green lamp lit; running: an arc glow strikes up through the electrode holes and the gap-air joint, the shell seams and the slag door edge glow, the electrodes creep, the lance carriage runs in and out, and heat shimmers over the off-gas elbow; the amber lamp is lit while tapping; blocked: the shell stays tilted south with the tap spout full and still, electrodes parked, the lid shut on a dark furnace and the red lamp lit - nothing can be poured because the molten port has nowhere to go

**Differs from the rung below.** the hero changes from a 20 m brick blast stack with an inclined skip lift and a capped charging shaft to a 6.4 m tilting steel barrel under an electrode mast - the vessel loses two thirds of its height and gains a tilt, while the tall element moves from the stack itself to the mast at 11.4 m; material era moves from brick, refractory and dark iron with a lagged downcomer to TL4 painted and water-cooled steel with machine-grey drives, a transformer vault, safety-yellow rails and hazard bands; accent count rises from none to four: safety-yellow rails, stair stringer and hazard bands, the black clamp cable, the copper bus tubes and a three-lamp stack light, with an arc glow where G1 had only a cast-house ember

**Capital components.** vessel, frame, transformer, hydraulic_equipment, piping, high_temperature_alloy, moving_parts, carbon

**Open questions.**
- Changing the footprint means a built Basic Furnace cannot be upgraded where it stands. Should the upgrade demolish and rebuild on a cleared 5x5, or should the arc furnace be a separate building the player places beside the old one while it still runs?
- The rule that a grade never removes a recipe keeps the ore-smelting recipes on an arc furnace, and the air port is what makes that credible. Is it acceptable that the module shows a lance manipulator rather than tuyeres for those recipes, or should the retained ore route also keep a visible blast connection?
- slag_out uses the 1.3 m bulk tier while every other slag and ash flow in the batch is at 0.8 m. Confirm the upper tier, or accept a slag pot pit and a 0.8 m launder instead.
- Consumable carbon electrodes, one ruling for two modules. Graphite electrodes here and the twenty baked anodes on electrolyser_g3 have the same gap: both are consumed steadily, neither has a feed, and both are shown with a stub rack and hand change access. Should consumable carbon ride on the existing carbon connection, be a recipe input with no port at all (what both briefs now say), or get its own palletized consumable feed so the player sees the loop to the graphitisation line? Please answer once for both.
- Tile occupancy on the north edge, raised by DECISIONS.md section 2. Four connections sit on five north tiles: charge_in [1,0], carbon_in [2,0], flux_in [3,0] and exhaust_out [4,0]. A docked 3x3 neighbour covers three tiles of the strip along that edge, so a Carbon Source on [2,0] covers 1 to 3 and leaves no room for a neighbour on either charge_in or flux_in, and an Exhaust Tower on [4,0] covers 3 to 5. Two 3x3 neighbours are the most a five-tile edge can hold, and this edge asks for four. The connector-area rule does not relieve it, because no class repeats on the input side. Should charge_in move to the west or south edge, should the exhaust flange move to the east edge at [4,1], or is some of this expected to arrive by a belt or chute run from further off rather than from a module docked tile to tile?

## Boiler G2 · Horizontal electric boiler (`boiler_g2`)

Owner revision approved for modelling, 2026-11-03. Horizontal main tank aligned east–west like G1; electric immersion heaters replace the original vertical electrode mechanism. Footprint 3×2, height cap 4.2 m, TL4, power industry. Preserve water south [2,1] at 1.05 m, steam west [0,0] at 3.08 m with buffer 8, hot water north [1,0] at 1.05 m. No fuel inlet.

Current geometry/material instructions: [horizontal revision](../../../reviews/boiler-g2/REVISION-v2.md); [engineering rationale](../../../reviews/boiler-g2/ENGINEERING-v2.md). Original vertical text retained in the review folder. Editable FeedPump and SafetyValve groups are articulated; gameplay animation is not claimed. Final model/integration approval pending.

## Heat Battery G1 · Crushed-rock bin (`heat_battery_g1`)

heat_battery · G1 · TL3 · power · module · footprint 4×4, up to 7.2 m

**Role.** Electrically charged enclosed crushed-rock thermal store; ambient air crosses the bed and leaves via heat_out. No fuel or electrical edge port.

**Real machine.** Industrial electrically heated packed-bed storage. Polar Night Energy is a material/system reference, not an assertion of identical air topology: its documented system is closed-loop. This asset deliberately shows a once-through process-air bed.

**Why it is better than the rung below.** First rung uses enclosed inexpensive sensible-heat storage. No certified temperature, capacity, pressure or performance is inferred from the concept.

**Hero.** Final insulated cylindrical casing OD3.6 m centred (-0.6,0), Y1.0–4.4: measured casing height3.4 m, including all external insulation; dark-red cap above.

**Tall element.** NE connected normally closed relief cowl at(2.25,-2.8), maximum top7.2 m, braced to the structure.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `heat_out` | [3, 1] | east | out | heat | 1.05 m | [] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Foundation and cold plenum | Support bed and distribute blower air | Concrete footing and brick plenum with explicit west entry and enclosed bed grate; casing starts atY1.0. No open glowing contents. | concrete, brick, iron | centre(-0.6,0), floor toY1.0 |
| Insulated rock bin | Enclose the storage mass | Final OD3.6 m, height3.4 m; banded grey jacket, closed south inspection cover, red domed cap and six sealed top heater nozzles. | HeatBatteryPaleCladding, Lagging, blue, iron, refractory | centre(-0.6,0), Y1.0–4.4 |
| Heater harness and extraction davit | Charge the enclosed rock and permit maintenance | Six2.2 m removable thimbles, protected terminals, clipped black cable drops to NW junction cabinet; grounded davit has supported pivot and extraction envelope below7.2 m. | iron, cable_black, cabinet_grey, refractory | top head and NW flank |
| Blower and cold bypass | Provide bed and blending airflow | Screened centrifugal inlet, guarded drive, outlet entering west plenum normally. Cold branch leaves actual blower outlet and follows north side to east mixing tee. | iron, MachinePaint, cable_black | west blower(-3.15,-0.5), cold routes north |
| Hot downcomer and heat throat | Discharge blended air | Top plenum outlet to east mixing tee and curved supported downcomer; actual source and destination on every run. Square refractory aperture1.10 m wide, centreY1.05, bottom.50/top1.60. | Lagging, iron, refractory, port_band | downcomerX1.9, outlet(4,1.05,-1) |
| Relief and gauge board | Indicate stored heat and protect enclosed bed | Connected normally closed relief cowl; low SW board with three brass dials and clipped capillary leads to shell pockets. No visible continuous plume. | iron, Lagging, brass | cowl(2.25,-2.8) top7.2; dial boardY1.4 |
| Access tower | Reach inspection and heater service positions | Black east-facing through ladders: rung planes lie in YZ, with a clear climb approach from the west and a straight forward exit east between flared stiles onto a supported threshold. No sideways dismount, rungs above the receiving floor, or floor over the climb column. Ladder handholds extend1.05 m above the landing. Minimum0.9 m clear walking routes with charcoal grating; yellow walkway top rails at0.525 m and middle rails at0.265 m above the floor, half the previous heights; toe markings remain near deck level. Floors2.35 and4.6 m; offset upper flight with a supported transfer route around its north side. Upper bridge reaches the flat thimble maintenance area. Lower rest deck extends north toZ2.0, with its north guard moved accordingly, leaving a clear bypass around the next ladder centredZ2.50. Mixer service spur extends south toZ2.85 with a clear supported join to the middle hatch approach, and the outer landing guard starts beyond that opening. G1 toeplates are black with yellow top rails. | HeatBatteryAccess, safety_yellow, HeatBatteryCharcoalDeck | south dry access bay |

**Paths.**
- Charging: inboard cabinet → black harness → sealed heater thimbles, no electrical edge connection.
- Ambient air → blower → brick cold plenum → enclosed packed bed → hot top plenum → blending tee → downcomer → heat_out. Cold bypass branches from blower discharge into same tee.
- Hot plenum → connected relief cowl, closed normal pose.
- Three shell pockets → clipped sensing leads → reachable brass dial board.

**Paint.** painted: Coherent modest power-red crown/upper panels using blue industry material; measure strict coverage on geometry.; plain: Grey cladding, ceramic on G4, iron structure, black access and charcoal grating; small yellow safety details.

**Accents.** Safety/access assembly; Brass dial assembly; black charging cables also visible

**Moves.** Blower (Articulated normal rest pose only; animation and gameplay not implemented.); ThroatDamper (Articulated normal rest pose only; animation and gameplay not implemented.); ReliefCowl (Articulated normal rest pose only; animation and gameplay not implemented.)

**States.** idle: Closed normal rest pose.; running: Mechanisms articulated only; no working gameplay/state animation claimed.; blocked: Closed normal rest pose; no decorative glow seams or continuous plume.

**Differs from the rung below.** first rung

**Capital components.** vessel, frame, insulation, sand, piping, electrical_components

**Open questions.**
- Storage/dispatch gameplay remains separate from asset appearance approval.

## Heat Battery G2 · Firebrick checker stack (`heat_battery_g2`)

heat_battery · G2 · TL4 · power · module · footprint 4×4, up to 8.4 m

**Role.** Electrically charged refractory checker store feeding the common heat_out; electricity remains implicit.

**Real machine.** Enclosed electrically heated brick storage, informed by Rondo and industrial checkerwork. Dimensions and routing here are asset design, not certified equipment.

**Why it is better than the rung below.** More orderly refractory storage and controlled blending; no invented operating temperature or fan-redundancy behavior.

**Hero.** Final outside3.8×3.8 m insulated checker casing centred(-0.5,-0.25), Y1.1–5.5, measured hero4.4 m. Separate hot plenumY5.5–6.1.

**Tall element.** Braced NW square relief stack, capped at8.4 m, normally closed.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `heat_out` | [3, 1] | east | out | heat | 1.05 m | [] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Raft and cold plenum | Support checkerwork and distribute fan air | Insulated footing, sliding seats and plenum with two separate fan branch entries; final checker outside size includes lagging. | concrete, brick, iron | centred(-0.5,-0.25), belowY1.1 |
| Checker casing | Enclose refractory storage | 3.8×3.8×4.4 m final cased block, buckstays and tie rods, grey panels, coherent dark-red upper panels, south rebuild door accessible from mid deck. | refractory, HeatBatteryCladding, blue, iron | Y1.1–5.5 |
| Charge cabinet and ribbons | Electrically charge refractory | NW enclosed cabinet, inboard black bus duct to protected heating ribbon terminations. | iron, cabinet_grey, cable_black | NW service zone and west casing |
| Two-fan assembly | Drive bed air | Two compact centrifugal fans with guarded drives and screened intake hoods; each has its own cold-plenum branch, no fictional redundancy guarantee. | iron, MachinePaint, safety_yellow | west service zone |
| Hot plenum and blending circuit | Mix discharge with cold bypass | Distinct upper hot plenumY5.5–6.1. Separate cold bypass off fan outlet reaches real east mixing junction; supported hot downcomer to heat_out, aperture centreY1.05. | HeatBatteryCladding, blue, Lagging, iron, refractory, port_band | top plenum to east downcomer and outlet(4,1.05,-1) |
| Valve service cooling | Cool valve services in a closed circuit | Small cooler and pump with distinct connected supply and return to valve jacket. Actuator extended to upper service landing hand height. | iron, cable_black, stainless | east inboard service skid and upper landing |
| Relief and status | Relieve and show local state | Square capped relief stack braced to NW buckstays; closed in normal pose. Reachable local controls and three-lamp status stack. | iron, Lagging, beacon_red, beacon_amber, beacon_green | NW stack top8.4; accessible south controls |
| Access tower | Reach rebuild door and valve actuator | Black east-facing through ladders: rung planes lie in YZ, with a clear climb approach from the west and a straight forward exit east between flared stiles onto a supported threshold. No sideways dismount, rungs above the receiving floor, or floor over the climb column. Ladder handholds extend1.05 m above the landing. Minimum0.9 m clear walking routes with charcoal grating; yellow walkway top rails at0.525 m and middle rails at0.265 m above the floor, half the previous heights; toe markings remain near deck level. Floors3.1 and6.2 m; offset upper flight with a supported transfer route around its north side. Middle floor reaches the south rebuild door and upper floor reaches the extended valve actuator. Lower rest deck extends north toZ2.0, with its north guard moved accordingly, leaving a clear bypass around the next ladder centredZ2.50. | HeatBatteryAccess, safety_yellow | south access bay |

**Paths.**
- Charge cabinet → inboard bus → heating ribbons.
- Ambient air → separate FanA/FanB branches → cold plenum → checker channels → distinct hot plenum → mixing valve → downcomer → heat_out; separate cold bypass from fan discharge meets mixing valve.
- Cooler → pump → valve jacket → cooler, closed cooling supply and return.
- Hot plenum → normally closed relief stack.

**Paint.** painted: Coherent modest power-red crown/upper panels using blue industry material; measure strict coverage on geometry.; plain: Grey cladding, ceramic on G4, iron structure, black access and charcoal grating; small yellow safety details.

**Accents.** Access safety assembly; Contained cable system; Three-lamp local status assembly

**Moves.** FanSet (Articulated normal rest pose only; animation and gameplay not implemented.); BlendingValve (Articulated normal rest pose only; animation and gameplay not implemented.); ReliefCap (Articulated normal rest pose only; animation and gameplay not implemented.)

**States.** idle: Closed normal rest pose.; running: Mechanisms articulated only; no working gameplay/state animation claimed.; blocked: Closed normal rest pose; no decorative glow seams or continuous plume.

**Differs from the rung below.** Hero casing grows3.4→4.4 m.; TL3→TL4 steel and safety details, accent assemblies2→3.

**Capital components.** brick, frame, insulation, piping, electrical_components, sheet, motor

**Open questions.**
- Storage/dispatch gameplay remains separate from asset appearance approval.

## Heat Battery G3 · Two-tank molten salt (`heat_battery_g3`)

heat_battery · G3 · TL4 · power · module · footprint 4×4, up to 10.2 m

**Role.** Closed two-tank molten-salt store with separate salt charging and discharge loops and a gas-tight salt-to-air exchanger exporting heat_out.

**Real machine.** Nitrate molten-salt tank practice with roof-suspended pumps and insulated/trace-heated circuits. Reference NREL/TP-5500-71912. No invented higher temperature than refractory G2.

**Why it is better than the rung below.** Improved dispatch and controllability from pumped liquid storage; no temperature or capacity certification.

**Hero.** Hot tank centre(-1.7,-1.5) OD2.2 m; cold(1.0,-1.5) OD2.0 m. Both final insulated casingY1.0–6.6, height5.6 m.

**Tall element.** Separate NW braced freely breathing ullage mast at10.2 m with weather hood; no continuous plume.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `heat_out` | [3, 1] | east | out | heat | 1.05 m | [] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Bund and insulated foundations | Contain wet equipment and support tank loads | Northern wet zone with.8 m kerb, sloped sump and closed dump cover; insulated ventilated bases. Dry SW access isolated from bund. No unsupported capacity claim. | concrete, iron, refractory | north tank zone; bases toY1.0 |
| Twin insulated tanks | Store hot and cold salt | OD2.2/2.0 m and height5.6 m final casings including insulation, bands, level bridles, modest upper red hot-tank cladding. Roof pump stools and heater nozzles supported from tank structure. | HeatBatteryPaleCladding, blue, iron, Lagging | north row(-1.7,-1.5)/(1,-1.5), Y1–6.6 |
| Cold pump and charge heater | Transfer cold salt through heater to hot tank | Cold roof pump at(1,-1.5) connects to south-centre insulated charge heater then hot tank; guarded shafts and sealed normal pipe entries. | iron, stainless, Lagging, cable_black | cold roof station and south-centre |
| Hot pump and exchanger | Discharge stored heat without mixing fluids | Hot roof pump at(-1.7,-1.5) feeds salt side of SE exchanger then returns to cold tank; separate fan-driven air side. | iron, stainless, Lagging | hot roof and SE exchanger |
| Closed piping and trace heating | Maintain separate continuous circuits | Two independently traceable salt loops with curved elbows, expansion offsets, guides, valves and contained black trace wiring. No direct pump-to-pump shortcut or salt boundary port. | Lagging, iron, cable_black | inboard dry-service perimeter and north tanks |
| Air fan and heat throat | Deliver heated process air | Ambient fan feeds exchanger air side, separate from salt. Heated air follows supported duct to square heat_out at(4,1.05,-1). | iron, MachinePaint, refractory, port_band | SE exchanger to east throat |
| Ullage mast and instruments | Allow tank breathing and local control | Separate weather-hooded unobstructed ullage paths, normally no plume; accessible south cabinet, level indications, status stack and independent amber freeze-protection lamp row. | iron, cabinet_grey, beacon_red, beacon_amber, beacon_green | NW mast top10.2 and south controls |
| Dry access and roof bridge | Reach both roof service stations | Black east-facing through ladders: rung planes lie in YZ, with a clear climb approach from the west and a straight forward exit east between flared stiles onto a supported threshold. No sideways dismount, rungs above the receiving floor, or floor over the climb column. Ladder handholds extend1.05 m above the landing. Minimum0.9 m clear walking routes with charcoal grating; yellow walkway top rails at0.525 m and middle rails at0.265 m above the floor, half the previous heights; toe markings remain near deck level. Floors3.4 and6.8 m; offset upper flight with a supported transfer route around its north side. Continuous supported0.9 m clear roof walk and flat spurs reach both pump/heater service positions without walking on domed tank heads. Lower rest deck extends north toZ2.0, with its north guard moved accordingly, leaving a clear bypass around the next ladder centredZ2.50. | HeatBatteryAccess, safety_yellow | SW dry bay and roof bridge |

**Paths.**
- Charge: cold tank → ColdSaltPump → separate insulated electrical heater → hot tank.
- Discharge salt: hot tank → HotSaltPump → salt side of exchanger → cold tank.
- Discharge air: ambient → ExchangerFan → gas-tight separate air side → duct → heat_out. No salt/air mixing.
- Each tank ullage → separate weather-hooded breathing path on NW mast; trace cables from inboard cabinet to actual salt runs.

**Paint.** painted: Coherent modest power-red crown/upper panels using blue industry material; measure strict coverage on geometry.; plain: Grey cladding, ceramic on G4, iron structure, black access and charcoal grating; small yellow safety details.

**Accents.** Access safety; Contained and trace cable system; General status stack; Dedicated freeze-protection amber lamps

**Moves.** ColdSaltPump (Articulated normal rest pose only; animation and gameplay not implemented.); HotSaltPump (Articulated normal rest pose only; animation and gameplay not implemented.); ExchangerFan (Articulated normal rest pose only; animation and gameplay not implemented.); LevelIndicators (Articulated normal rest pose only; animation and gameplay not implemented.)

**States.** idle: Closed normal rest pose.; running: Mechanisms articulated only; no working gameplay/state animation claimed.; blocked: Closed normal rest pose; no decorative glow seams or continuous plume.

**Differs from the rung below.** Final hero casing4.4→5.6 m; twin tank silhouette replaces square block.; Functional accent assemblies3→4; pumped-liquid paths distinct from checkerwork.

**Capital components.** vessel, piping, motor, insulation, mineral_salts, frame, electrical_components

**Open questions.**
- Storage/dispatch gameplay remains separate from asset appearance approval.

## Heat Battery G4 · Sealed graphite block (`heat_battery_g4`)

heat_battery · G4 · TL5 · power · module · footprint 4×4, up to 11.4 m

**Role.** Sealed graphite radiant store with regulated argon core, separately evacuated insulation annulus and a closed gas-tight air receiver feeding heat_out.

**Real machine.** Carbon thermal storage and radiative receiver concepts, informed by Antora and published enclosed shutter/receiver arrangements. Argon core and isolated air tubes; geometry does not certify high-temperature materials.

**Why it is better than the rung below.** Compact TL5 store advances material era and five distinct functional accents. No invented thermal rating or vacuum-only claim for the core.

**Hero.** Final rounded3.2×3.2×3.4 m cube centred(-0.5,0), Y1.8–5.2. Off-white ceramic spacecraft-style insulation tiles and charcoal joints around exterior; coherent dark-red crown retained.

**Tall element.** Supported narrow NW purge/relief mast top11.4 m with separate terminations and small teal status.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `heat_out` | [3, 1] | east | out | heat | 1.05 m | [] |
| `inert_gas_in` | [1, 0] | north | in | air | 1.05 m | ['new:argon'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Foundation and frame | Carry enclosed store | Concrete foundation and braced black frame with realistic load-bearing feet; keep lower services and access clear. | concrete, iron | under cube, baseY1.8 |
| Tiled sealed store | Enclose core and separate insulation space | Final3.2×3.2×3.4 m rounded exterior. Off-white20–30 cm ceramic tile grid with dark joints, fitted corner pieces and tiles around closed inspection hatch. Dark-red crown retained; argon core physically separate from evacuated insulation annulus. | HeatBatteryCeramic, blue, iron, refractory | centre(-0.5,0), Y1.8–5.2 |
| Argon receiver and regulating train | Supply only inert argon to core | North receiver, regulator, orange isolating handle and connected core feed. Sole additional edge inlet inert_gas_in at(-1,1.05,-4), carries new:argon only. No generic air or nitrogen into core. | stainless, iron, robot_orange | north inboard service zone |
| Vacuum and closed service cooling | Evacuate insulation annulus and cool external services | Separate NW vacuum pump/cold trap. Local radiator/pump, protected flow glass and expansion vessel with actual supply and return to cooled services, actuator feedthrough and electrical terminations. Cooling remains needed while hot even idle. | iron, stainless, glass, cable_black | NW skid and exterior-service loops |
| Radiant receiver and discharge blower | Transfer heat while preserving sealed atmospheres | Internal refractory shutter modulates radiation onto gas-tight receiver tube cassette. NE ground blower sends ambient air inside receiver tubes only. Separate east receiver housing and supported downcomer to heat_out; no air enters core. | refractory, stainless, HeatBatteryCladding, iron, port_band | NE ground blower, east receiver to outlet(4,1.05,-1) |
| Shutter actuator and inspection cover | Permit sealed control and service | Sealed actuator feedthrough reached from east platform spur. Closed protected inspection cover with reachable handle; no roof ladder or exposed hot-core window. | iron, stainless | south cover and east actuator near service floor |
| Mast and cabinet | Purge safely and charge store | Separate supported purge/relief terminations, no continuous plume. Pale SE cabinet faces clear stance; yellow-guarded inboard bus trunk and modest teal local indicators plus three-lamp status. | iron, cabinet_grey, cable_black, safety_yellow, led_teal, beacon_red, beacon_amber, beacon_green | NW mast11.4; SE cabinet and inboard bus |
| Low service access | Reach inspection and actuator | Black east-facing through ladders: rung planes lie in YZ, with a clear climb approach from the west and a straight forward exit east between flared stiles onto a supported threshold. No sideways dismount, rungs above the receiving floor, or floor over the climb column. Ladder handholds extend1.05 m above the landing. Minimum0.9 m clear walking routes with charcoal grating; yellow walkway top rails at0.525 m and middle rails at0.265 m above the floor, half the previous heights; toe markings remain near deck level. Single south service platform at2.2 m with an east actuator spur; no roof ladder. | HeatBatteryAccess, safety_yellow | south service bay |

**Paths.**
- inert_gas_in → argon regulator/receiver → sealed graphite core → dedicated controlled purge/relief path. Core gas not connected to ambient discharge air.
- Evacuated insulation annulus → vacuum pump/cold trap, separate from argon core.
- Ambient air → NE ground DischargeBlower → gas-tight receiver tube cassette inside sealed receiver → downcomer → heat_out. Internal RadiantShutter controls radiation; actuator has sealed feedthrough.
- Radiator → service pump → cooled external services/electrical terminations/actuator feedthrough → radiator; protected flow indicator is on the connected loop.
- SE cabinet → guarded inboard bus → protected heating terminations; no external electricity port.

**Paint.** painted: Coherent modest power-red crown/upper panels using blue industry material; measure strict coverage on geometry.; plain: Grey cladding, ceramic on G4, iron structure, black access and charcoal grating; small yellow safety details.

**Accents.** Teal local status; Orange argon isolator; Yellow guarded bus trunk; Three-lamp status stack; Glass-protected coolant flow indicator

**Moves.** RadiantShutter (Articulated normal rest pose only; animation and gameplay not implemented.); SightPortCover (Articulated normal rest pose only; animation and gameplay not implemented.); DischargeBlower (Articulated normal rest pose only; animation and gameplay not implemented.); VacuumSet (Articulated normal rest pose only; animation and gameplay not implemented.)

**States.** idle: Closed normal rest pose.; running: Mechanisms articulated only; no working gameplay/state animation claimed.; blocked: Closed normal rest pose; no decorative glow seams or continuous plume.

**Differs from the rung below.** Material era TL4→TL5 with ceramic tiled exterior and sealed services.; Functional accents4→5. Hero deliberately compacts from twin tanks; no hero-growth claim.

**Capital components.** vessel, carbon, insulation, durable_alloy, frame, piping, electrical_components

**Open questions.**
- Storage/dispatch gameplay and argon supply-chain integration remain separate from asset appearance approval.
## Electrolyser G1 · Early cell bank (`electrolyser_g1`)

electrolyser · G1 · TL2 · chemistry · module · footprint 4×3, up to 7 m

**Role.** General electrochemical-processing host. Recipe-specific electrodes, liners, separators and operating medium are abstracted inside removable process cells. Alternatives are not simultaneous outputs. No universal electrolyte, temperature, efficiency or power rating is claimed. Geometry is an articulated normal rest pose; recipes, automation and process simulation remain separate.

**Real machine.** Exterior informed by early tankhouse cells, industrial divided/diaphragm cells, and modern enclosed electrolysis or smelting equipment as appropriate to the grade. A game abstraction, not a claim that one unchanged cell can operate every chemistry.

**Why it is better than the rung below.** Progression is visible handling, containment, service access and automation; chemistry-specific performance belongs to the recipe and is not inferred from the shell.

**Hero.** Six separate timber-framed slate cells in two rows of three, each1.35×0.90m; rim1.45m above ground on brick plinths. Divided covered inserts, exposed electrode lift bars and iron straps. Owner requested close fidelity to detailed G1 mockup2026-11-14.

**Tall element.** Braced north-west5.4m twin closed gas-conditioning riser mast, within7m height cap; no chimney. Height and1.45m cell rims chosen to follow the owner-requested mockup proportions.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `brine_in` | [0, 1] | west | in | liquid | 1.05 m | ['new:brine', 'water', 'acid'] |
| `liquor_out` | [3, 1] | east | out | liquid | 0.65 m | ['alkali', 'water'] |

**Connector areas.** Each stub is routed independently; slots are row-major and remain stable.

| Area / connection | Tile | Edge | Kind | Class | Slot | Height | Carries |
|---|---|---|---|---|---|---|---|
| `gas_area.hydrogen_out` | [1, 0] | north | out | gas | row 0, column 0 | 0.65 m | ['hydrogen'] |
| `gas_area.anode_gas_out` | [1, 0] | north | out | gas | row 0, column 1 | 0.65 m | ['chlorine', 'oxygen'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Brick footing and catch floor | Support and contain | 7.8×5.8m tiled masonry catch floor, low brick piers and separate catch channels; no raised worker platform. | brick, concrete, iron | whole8×6m plot |
| Removable cell bank | Hold recipe-specific inserts | Six slate/ceramic-lined rectangular tank frames with timber outer support, cast corner straps and lift-out electrode frames. Divided porous inserts and fitted split collection covers for gas-producing recipes; one dry inactive tray may show plate spacing without liquid or bubbles. Metal-refining inserts use matching electrode materials. | wood, iron, dark, refractory | CentresX−1.6,0,1.6; Z−.65,.75; rimsY1.45. Ground access, no platform. |
| Bus conductors and isolator | Deliver current locally | Supported copper conductors on ceramic insulators, guarded iron troughs, cast knife-switch enclosure and short protected flexible links; no modern rectifier cabinet or plastic cable loom. | iron, copper, refractory | south-west, handlesY1.25 |
| Gravity feed and liquid draw | Trace liquid route | West inletY1.05 into low constant-head receiver; feed weirY1.0, cell inletsY0.88, liquid drawsY0.75 and east outletY0.65. Separate contained drain receiver; no solid product in this path. | iron, refractory | west to cell bank to east |
| Split gas covers and conditioning | Keep cathode and anode gas separate | Two isolated hood halves per divided cell, each to its own header, closed separator and sloped condensate return to its own cell compartment. Separate north fittings; no joined vent or shared water seal. Blank off unused gas interfaces for refining duty. | iron, dark, port_band | north service strip |
| Closed service risers | Make gas conditioning visible | Two slim separate closed risers carried on grounded braced mast, with connected descending returns and closed top covers; no normal discharge to atmosphere. | iron, Lagging | North-west X−3.65..−2.15,Z−2.45..−1.25; top≤5.4m, within7m cap. |
| Manual electrode handling and instruments | Service and observe | Grounded hand-chain lift beam over cells, non-powered geared trolley with inboard travel, small spare frame rack and brass-cased volt/ammeter on a low board. Human routes remain clear. | iron, wood, brass | south work aisle and central bank |

**Paths.**
- brine_in -> isolated feed head/skid -> recipe-compatible removable cell inserts. Water, brine and acid are alternative recipe media, not mixed together.
- Cells -> dedicated cathode collection space -> cathode separator/header -> gas_area hydrogen_out. Cells -> physically separate anode collection space -> anode separator/header -> gas_area anode_gas_out. H2 and anode gas never share a collector, separator, return or relief.
- Cells -> closed liquid drain/catch receiver -> liquor_out. This pipe carries liquid only. Metal electrode products are lifted out at the service side; there is no solid copper in a liquid pipe.
- Current from inboard local switchgear through supported insulated bus conductors to electrodes and back; no electricity edge port.
- Normal rest state: all discharge/services contained, unused recipe services isolated and capped. Reactive-gas duties require fitted divided cells and collection covers; an open dry maintenance insert is not the running process.

**Paint.** painted: At most a few muted chemistry-green cast cover panels, under10% visible share; unpainted early-industrial materials dominate.; plain: Dark timber, iron, slate, brick and ceramic; small brass instruments and guarded copper conductors.

**Accents.** Brass instrument assembly

**Moves.** ManualElectrodeLift (Articulated rest pose only; no working runtime animation promised.)

**States.** idle: Closed neutral rest state; no continuous plume, bubbles or permanent molten glow.; running: Recipe-dependent cues to be designed separately; not implemented by this asset pass.; blocked: Articulated normal rest pose; gameplay/state animation deferred.

**Differs from the rung below.** first rung

**Capital components.** vessel, frame, brick, piping, copper_plates

**Open questions.**
- Recipe availability by grade, chemistry-specific inserts, consumables, treatment requirements and simulation remain separate from appearance approval.
- Generic IDs brine_in/liquor_out and molten_steel transport class are retained for compatibility; labels and underlying commodity rules need later gameplay work.

## Electrolyser G2 · Industrial cell bank (`electrolyser_g2`)

electrolyser · G2 · TL3 · chemistry · module · footprint 4×3, up to 8 m

**Role.** General electrochemical-processing host. Recipe-specific electrodes, liners, separators and operating medium are abstracted inside removable process cells. Alternatives are not simultaneous outputs. No universal electrolyte, temperature, efficiency or power rating is claimed. Geometry is an articulated normal rest pose; recipes, automation and process simulation remain separate.

**Real machine.** Exterior informed by early tankhouse cells, industrial divided/diaphragm cells, and modern enclosed electrolysis or smelting equipment as appropriate to the grade. A game abstraction, not a claim that one unchanged cell can operate every chemistry.

**Why it is better than the rung below.** Progression is visible handling, containment, service access and automation; chemistry-specific performance belongs to the recipe and is not inferred from the shell.

**Hero.** Paired heroes:6segment hooded rectangle4.2×1.8×2.4m atX−1.65,Z−.3,baseY.5; horizontal cylindrical plate stack length3.2m,shellD1.4m,assembledD≤1.7m atX2.18,Y1.85,Z−.3. Circular endplates,tie rods and ceramic-supported insulated conductor harness. Grounded cradles; east liquid fitting clears below cylinder.

**Tall element.** 6.5m actual NW braced closed gas risers within8m maximum, alongside separate gas-conditioning vessels; no open chimney.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `brine_in` | [0, 1] | west | in | liquid | 1.05 m | ['new:brine', 'water', 'acid'] |
| `liquor_out` | [3, 1] | east | out | liquid | 0.65 m | ['alkali', 'water'] |

**Connector areas.** Each stub is routed independently; slots are row-major and remain stable.

| Area / connection | Tile | Edge | Kind | Class | Slot | Height | Carries |
|---|---|---|---|---|---|---|---|
| `gas_area.hydrogen_out` | [1, 0] | north | out | gas | row 0, column 0 | 0.65 m | ['hydrogen'] |
| `gas_area.anode_gas_out` | [1, 0] | north | out | gas | row 0, column 1 | 0.65 m | ['chlorine', 'oxygen'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Bunded foundation | Support industrial bank | 7.8×5.8m concrete foundation with tiled wet bay and independent dry service aisle. | concrete, brick, iron | 8×6m plot, floorY.18, equipment inboard. |
| Hooded divided-cell bank | Contain interchangeable aqueous inserts | 4.2×1.8×2.4m cast-frame bank with ceramic dividers, gasketed removable hood panels, bolted ribs and dark chemistry-green upper covers. Actual diaphragm/divided-cell abstraction; no modern polymer membrane, titanium press or robotic fittings. | iron, refractory, blue, MachinePaint | X−3.75...45,Z−1.2...6,Y.5..2.9. |
| Period electrical equipment and bus | Supply current | Enclosed iron electrical cabinet, accessible mechanical isolator, analog brass meters and organised black cable runs to insulated bus conductors. No digital display or modern semiconductor cooling rack. | iron, copper, brass, cable_black | CabinetX1.15..2.05,Z−2.7..−2.3,ground stance south; retain north approach throughX0..1.0. |
| Feed and return skid | Distribute chosen medium | West inlet to closed feed receiver and a mechanically driven circulation pump on its grounded base; manifold divides into fitted compatible cells. This is not a membrane requiring invented clean-water feed through brine. | iron, MachinePaint, cable_black | NE wet skidX2.5..3.55,Z−2.6..−1.6; inlet viawestboundary and north pipe strip. |
| Separate gas separation trains | Keep product streams separate | Two individually supported closed separators beside bank with separate inlet, dry gas outlet and liquid return to their own cell compartments. No common pot, vent or condensate receiver. Distinct pipes route to north gas_area. | iron, Lagging, port_band | Two independent separatorsX−1.7,−.7,Z−2.05; separate gas/condensate loops and north exports. |
| Liquid cooler and draw | Export liquid product or return | Closed liquid receiver and compact exposed coil cooler returning to process where needed, separate controlled low outlet to liquor_out. Electrode metal is lifted via service hatches. | iron, copper | SE coil coolerX2.0..3.2,Z1.3..1.8; east outletY.65 passes below cylinder endplate into reserved normal-fitting corridor. |
| Service deck and lift beam | Reach lids and valves | Charcoal open grating floorY1.2 on south flank; short straight stair in west end bay, half-height restrained yellow rails. Fixed grounded hand-chain beam lifts covers into a clear service position; deck does not pass over an occupied cabinet. Keep0.9 m clear working routes and reachable controls. Black ladder faces align with the climb toward a supported forward landing; no sideways dismount. Half-height walkway guardrails where present, as requested on the preceding family: top0.525 m, middle0.265 m; ladder handholds remain1.05 m above the landing. All pipes enter receiving faces normally through flanges, with supported elbows and separate fluids. | iron, safety_yellow | DeckY1.15,X−3.65...35,Z.73..1.83; stairs run east X−3.08..−1.70 centredZ2.35,width.9,fromfloorY.18. LandingX−1.70..−.75,Z1.75..2.82 joins deck through an open rail segment. Handling beamY4.1 over rectangular bank only, parked rest pose. |
| Service mast and analog controls | Condition separate gas routes | Two closed service risers at8.0m maximum on one braced mast with isolated pipe runs, analog local instruments and contained black leads. No coloured electronic beacon stack. | iron, Lagging, brass, cable_black | MastX−3.6..−2.4,Z−2.6..−1.6,top≤6.5. Reachable deck-mounted local gauges; no digital screens. |
| Wire-wrapped cylindrical electrolyser | Second major electrochemical cell housing with recipe-compatible isolated inserts and visible insulated electrical services | Four or five substantial spaced turns of insulated service conductors on ceramic stand-offs around the cylinder, feeding separate guarded electrode terminal groups. Cast end closures, iron casing, analog local instruments, proper support legs. No direct positive-to-negative supply bridge or induction-heater claim. Owner correction2026-11-14: lay the cell stack on its side with circular end plates, longitudinal structural tie rods and grounded cradle supports, following the supplied photo. Retain the separate connected insulated conductor harness around the barrel. | iron, blue, cable_black, refractory, brass | HorizontalXaxis,centre(2.18,1.85,−.3),shellD1.4,length3.2,assembledD≤1.7. Grounded curved saddles; all endhardware insideX3.95.4.5turn bundled insulated harness, distinct from structural tie rods. |

**Paths.**
- brine_in -> isolated feed head/skid -> recipe-compatible removable cell inserts. Water, brine and acid are alternative recipe media, not mixed together.
- Cells -> dedicated cathode collection space -> cathode separator/header -> gas_area hydrogen_out. Cells -> physically separate anode collection space -> anode separator/header -> gas_area anode_gas_out. H2 and anode gas never share a collector, separator, return or relief.
- Cells -> closed liquid drain/catch receiver -> liquor_out. This pipe carries liquid only. Metal electrode products are lifted out at the service side; there is no solid copper in a liquid pipe.
- Current from inboard local switchgear through supported insulated bus conductors to electrodes and back; no electricity edge port.
- Normal rest state: all discharge/services contained, unused recipe services isolated and capped. Reactive-gas duties require fitted divided cells and collection covers; an open dry maintenance insert is not the running process.
- Paired cylindrical cell housing uses its own compatible insert and isolated service connections; its insulated external conductor harness feeds guarded electrode terminals. Pairing with the salt-processing rectangle never merges incompatible electrolytes or cathode/anode gases. Recipe-specific operation remains abstracted.

**Paint.** painted: Coherent chemistry-green upper hood panels, restrained withinTL3 paint range.; plain: Rough iron, ceramic, grey lagging, concrete, black cables and charcoal grating.

**Accents.** Organised black electrical leads; Small yellow access rails and brass analog controls

**Moves.** CellCoverLift (Articulated rest pose only.); CirculationPump (Articulated rest pose only.)

**States.** idle: Closed neutral rest state; no continuous plume, bubbles or permanent molten glow.; running: Recipe-dependent cues to be designed separately; not implemented by this asset pass.; blocked: Articulated normal rest pose; gameplay/state animation deferred.

**Differs from the rung below.** Both rectangular bank and cylindrical cell are larger than preceding grade where present; compare process bodies independently, excluding masts and handling gear.; Material era and electrical/handling detail progress with statedTL; exact measured authoring cues will be checked in Blender.

**Capital components.** vessel, frame, piping, electrical_components, motor

**Open questions.**
- Recipe availability by grade, chemistry-specific inserts, consumables, treatment requirements and simulation remain separate from appearance approval.
- Generic IDs brine_in/liquor_out and molten_steel transport class are retained for compatibility; labels and underlying commodity rules need later gameplay work.

## Electrolyser G3 · Automated process-cell line (`electrolyser_g3`)

electrolyser · G3 · TL5 · chemistry · module · footprint 6×3, up to 9.5 m

**Role.** General electrochemical-processing host. Recipe-specific electrodes, liners, separators and operating medium are abstracted inside removable process cells. Alternatives are not simultaneous outputs. No universal electrolyte, temperature, efficiency or power rating is claimed. Geometry is an articulated normal rest pose; recipes, automation and process simulation remain separate.

**Real machine.** Exterior informed by early tankhouse cells, industrial divided/diaphragm cells, and modern enclosed electrolysis or smelting equipment as appropriate to the grade. A game abstraction, not a claim that one unchanged cell can operate every chemistry.

**Why it is better than the rung below.** Progression is visible handling, containment, service access and automation; chemistry-specific performance belongs to the recipe and is not inferred from the shell.

**Hero.** Six-metre silver/green enclosed rectangular bank, depth2.3 and height3.4m, centreX−2.7,Z−.45,baseY.7. Horizontal cylinder length4.8m,shellD2m,assembledD≤2.2m,centre(3.25,2.7,−.65), cradles support it above the independent covered molten channel. Both heroes larger than G2, with denser panel, fastener, manifold and electrical detail.

**Tall element.** 9.5m closed service mast supporting separate process-gas lines and a fume collection riser terminating at offgas_out; no plume or open chimney.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `brine_in` | [0, 1] | west | in | liquid | 1.05 m | ['new:brine', 'water', 'acid'] |
| `liquor_out` | [5, 0] | east | out | liquid | 0.65 m | ['alkali', 'water'] |
| `feed_in` | [0, 0] | west | in | bulk | 1.3 m | ['new:alumina', 'industrial_salt', 'lithium_salt', 'mineral_salts'] |
| `offgas_out` | [4, 0] | north | out | exhaust | 3.2 m | ['carbon_dioxide', 'new:hydrogen_fluoride', 'chlorine'] |
| `inert_gas_in` | [4, 2] | south | in | air | 1.05 m | ['new:argon'] |
| `molten_out` | [5, 1] | east | out | molten_steel | 0.8 m | ['aluminium', 'magnesium', 'lithium', 'sodium_metal'] |

**Connector areas.** Each stub is routed independently; slots are row-major and remain stable.

| Area / connection | Tile | Edge | Kind | Class | Slot | Height | Carries |
|---|---|---|---|---|---|---|---|
| `gas_area.hydrogen_out` | [2, 0] | north | out | gas | row 0, column 0 | 0.65 m | ['hydrogen'] |
| `gas_area.anode_gas_out` | [2, 0] | north | out | gas | row 0, column 1 | 0.65 m | ['chlorine', 'oxygen'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Foundation and sliding supports | Carry larger cell line | 11.8×5.8m foundation, braced steel frame and deliberate equipment feet; central cell shell on sliding structural seats. Dry service routes separated from contained process zones. | concrete, DurableAlloy_Base, iron | 12×6m plot |
| Enclosed replaceable process cells | Represent different electrochemical recipes | 6.0×2.3×3.4m housing with two removable cassette bays, heavy end frames and closed modular ceramic/metal panels. Fluid-compatible liners, electrodes, separators and hot-zone insulation belong to the selected hidden insert. No transparent universal bath, open glowing contents or chemistry claim from colour. | DurableAlloy_Hot, refractory, CasingGrey, blue | X−5.7...3,Z−1.60...70,Y.7..4.1; silver panels, six green lids, seals, latches, stiffeners and separate process hookups. |
| Isolated liquid and gas services | Serve aqueous inserts | Closed liquid feed/return skid and two completely separate gas separators, each with its own return and north gas_area connection. Organised orthogonal manifolds with curved elbows and real supports. Inactive services have visible isolation hardware. | stainless, Lagging, cable_black | North stripZ−2.45; two separate separators and gas headersY4.8/5.1, independent returns into matching divided halves. Underfloor liquid crossings preserve access. |
| Contained dry-feed handling | Serve dry-process inserts | West bulk receiver below1.3m connection feeds a sealed vertical screw lift to a horizontal enclosed dosing trough; real source-to-destination chain, no low hopper magically feeding high cells. Small orange actuator covers. | stainless, CasingGrey, robot_orange | NW hoppercentre(−5.2,1.3,−2.3),.8m square, full.6m bulk aperture/dock atZ−2 clears bankrear−1.6. Sealed liftX−4.7/Z−2.3 toY5.4 with supported enclosed transfer to dosing manifold. |
| Covered tapping receiver | Serve hot-process inserts | East insulated process outlet into covered refractory receiving channel descending to molten_out at0.8m. Separate from liquid_out plumbing. Closed neutral rest state without molten metal glow. | refractory, DurableAlloy_Hot, stainless | Covered refractory channelX.3..eastport,Y.8,Z0, below raised cylinder. Cradlelegs atZ−1.6/.65 clear channel; no liquid/electrical mixing. |
| Inert and fume services | Contain process atmosphere | South argon receiver/regulator with small orange isolator and supported pipe to sealed process interfaces. Separate fume collection manifold to north exhaust connection, with closed riser head. No process-gas mixing. | stainless, Lagging, robot_orange, port_band | Argon receiverX5.35,Z2.2; southinletX3 routes east clear of cabinet stance. Separate north fumeheader above bank routes to northportX3,Y3.2. |
| Electrical and coolant skid | Power and cool assembly | Compact pale modern local power cabinet and guarded bus trunk; physically separate closed coolant supply/return to cell interfaces with compact radiator and pump. Small teal indicators, no large screen. Cabinet is beside the access route, never through the deck. | CasingGrey, stainless, cable_black, led_teal, safety_yellow | CabinetX1.2..2.2,Z1.1..1.7 faces south,clearstanceX1.1..2.3/Z1.8..2.8. Radiator/pump atX4.3,Z1.55; no cabinet below deck. |
| Access deck and cassette lift | Service enlarged line | Charcoal service deck atY1.8 along south cell flank, ≥1.0m clear width, end-bay switchback stair with intermediate landing, independent steel supports, half-height yellow rails and black stairs. Lift beam spans cell cassette bays; parked carriage and load path are grounded and inboard. Keep0.9 m clear working routes and reachable controls. Black ladder faces align with the climb toward a supported forward landing; no sideways dismount. Half-height walkway guardrails where present, as requested on the preceding family: top0.525 m, middle0.265 m; ladder handholds remain1.05 m above the landing. All pipes enter receiving faces normally through flanges, with supported elbows and separate fluids. | iron, stainless, safety_yellow | DeckY1.8,X−3.25...35,Z.9..2.0 (1.1m gross). SWswitchback two flightsX−4.9..−3.25 atZ.9..1.85 and1.95..2.9; westlandingX−5.9..−4.9/Z.9..2.9 atY.99. Open forward joins, grounded black/yellow access. Supported parked cassette hoist over bank. |
| Local control and instrumentation | Indicate service state | Reachable compact local control housing, restrained teal status strip, one three-lamp stack and contained cable tray. Small orange drive/isolator cues. No decorative glowing seams. | CasingGrey, led_teal, robot_orange, beacon_green, beacon_amber, beacon_red | Reachable deck and cabinet controls; compact teal status strips, orange actuation and one small three-lamp status stack. No screens. |
| Wire-wrapped cylindrical electrolyser | Second major electrochemical cell housing with recipe-compatible isolated inserts and visible insulated electrical services | Six or seven organised paired insulated conductor loops on ceramic stand-offs, segmented guards, substantial terminal boxes, grounded cable trays, silver/ceramic casing panels, bolted end closures and restrained teal status. Feed separate guarded electrode terminal groups; no direct supply-pole bridge. Increased manifold and casing detail; no random unconnected services. Owner correction2026-11-14: lay the cell stack on its side with circular end plates, longitudinal structural tie rods and grounded cradle supports, following the supplied photo. Retain the separate connected insulated conductor harness around the barrel. | stainless, CasingGrey, cable_black, refractory, led_teal, blue | Xaxiscentre(3.25,2.7,−.65),length4.8,shellD2,assembledD≤2.2. EndplatesX.85/5.65; saddlecentres1.1/5.4. Six-and-a-half paired insulated turns, separate tie rods, silver plates, terminal enclosures and grounded cable frames. |

**Paths.**
- brine_in -> isolated feed head/skid -> recipe-compatible removable cell inserts. Water, brine and acid are alternative recipe media, not mixed together.
- Cells -> dedicated cathode collection space -> cathode separator/header -> gas_area hydrogen_out. Cells -> physically separate anode collection space -> anode separator/header -> gas_area anode_gas_out. H2 and anode gas never share a collector, separator, return or relief.
- Cells -> closed liquid drain/catch receiver -> liquor_out. This pipe carries liquid only. Metal electrode products are lifted out at the service side; there is no solid copper in a liquid pipe.
- Current from inboard local switchgear through supported insulated bus conductors to electrodes and back; no electricity edge port.
- Normal rest state: all discharge/services contained, unused recipe services isolated and capped. Reactive-gas duties require fitted divided cells and collection covers; an open dry maintenance insert is not the running process.
- feed_in -> enclosed receiving hopper -> supported sealed mechanical lift/conveyor -> process-cell feed manifold; active for compatible dry-feed inserts, isolated otherwise.
- Process-cell fume hood -> separate sealed collection duct -> offgas_out to external treatment, never connected to hydrogen collection or vented from an open crown.
- Process-cell tapping interface -> covered refractory channel/receiver -> molten_out; active only for suitable hot-process insert, closed/capped for aqueous recipes. No permanently glowing bath.
- inert_gas_in -> dedicated regulator/receiver -> sealed recipe-compatible process/tapping spaces, with controlled bleed to compatible treatment. Argon only; no air or universal nitrogen claim.
- new:hydrogen_fluoride represents compatible fluoride-bearing process offgas requiring treatment, not elemental fluorine production. Species are alternatives by insert/recipe; no new commodity is implemented by concept preparation.
- Paired cylindrical cell housing uses its own compatible insert and isolated service connections; its insulated external conductor harness feeds guarded electrode terminals. Pairing with the salt-processing rectangle never merges incompatible electrolytes or cathode/anode gases. Recipe-specific operation remains abstracted.

**Paint.** painted: Chemistry-green upper cassette housings and mast band, pale modern service cabinets.; plain: Silver alloy/ceramic process housings, black supports/stairs, grey lagging, charcoal decking; yellow rails, small teal and orange functional accents.

**Accents.** Teal local status assembly; Orange controlled feed and isolator assembly; Yellow access/bus guard assembly; Three-lamp local status stack

**Moves.** CassetteLift (Articulated rest pose only; no full lift cycle promised.); FeedDrive (Articulated rest pose only.); TappingCover (Closed normal rest pose.)

**States.** idle: Closed neutral rest state; no continuous plume, bubbles or permanent molten glow.; running: Recipe-dependent cues to be designed separately; not implemented by this asset pass.; blocked: Articulated normal rest pose; gameplay/state animation deferred.

**Differs from the rung below.** Both rectangular bank and cylindrical cell are larger than preceding grade where present; compare process bodies independently, excluding masts and handling gear.; Material era and electrical/handling detail progress with statedTL; exact measured authoring cues will be checked in Blender.

**Capital components.** vessel, frame, carbon, transformer, piping, electrical_components, hydraulic_equipment

**Open questions.**
- Recipe availability by grade, chemistry-specific inserts, consumables, treatment requirements and simulation remain separate from appearance approval.
- Generic IDs brine_in/liquor_out and molten_steel transport class are retained for compatibility; labels and underlying commodity rules need later gameplay work.
## Carbon Source G2 · Pure carbon source (`carbon_feeder_g2`)

carbon_feeder · G2 · TL4 · metallurgy · module · footprint 3×3, up to 8.2 m

**Role.** Takes coke, charcoal or graphite in over the north chute and delivers dry, closely sized Pure Carbon out of the south carbon chute at 1.2 m, under nitrogen and without a worker. It is the drop-in replacement for the hand-fed Carbon Source: same footprint, same two ports, several times the rate, and a product clean and dry enough for arc-furnace injection, carbon black and battery anode stock rather than only for carburising a hearth.

**Real machine.** A pulverised-fuel preparation and dense-phase injection plant of the 1960s onwards: a roller mill with a dynamic classifier under an inerted bin, a candle filter vent, a transmitter vessel with a dome valve, and a single injection line. References: Raymond Bros. roller-mill practice and the Raymond Bartlett Snow classifier; Mills, 'Pneumatic Conveying Design Guide', dense-phase systems; carbon injection plant on electric arc furnaces (Danieli and Primetals).

**Why it is better than the rung below.** G1 is a man with a rake, a crusher and a barrow: the product is whatever size the crusher happened to give, it carries whatever moisture the yard had, and half of it is dust that blows away before it reaches the furnace. A roller mill with a classifier returns anything oversize to the table, so the size band is narrow and nothing is wasted as grit; a heated sweep dries the charge on the way through; and dense-phase conveying pushes plugs of dry powder down one line at low velocity, so the powder does not abrade the pipe and does not need an air stream ten times its own volume. The visible payoff is that the whole plant is closed: no open heap, no dust cloud and no worker.

**Hero.** The roller mill: a 1.8 m diameter machine body with a domed classifier cone above it standing in the middle of the pad on a stiffened base, its three spring-loaded rollers under an inspection door, body 1.2-3.4 m and the classifier crown at 4.6 m.

**Tall element.** The vent filter housing: a 1.2 m square candle-filter box with a reverse-jet air receiver on top, on legs over the product silo, crown at 8.2 m - the far-zoom cue and the reason there is no dust cloud.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `supply` | [1, 0] | north | in | bulk | 0.8 m | ['coke', 'charcoal', 'coal', 'carbon'] |
| `carbon` | [1, 2] | south | out | carbon | 1.2 m | ['carbon'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Plinth and mill base | carries the mill and holds it still; a roller mill that moves grinds unevenly | concrete slab 5.6 x 5.6 x 0.4 m with a stiffened steel mill base 2.2 m square on anti-vibration pads and a grouted pocket for the drive | concrete, iron | whole footprint less a 0.2 m margin, slab to 0.4 m, base 0.4-1.2 m |
| Raw bin and rotary feeder | takes the north chute and meters the charge onto the mill table at a steady rate | a bin 1.6 m square and 2.2 m tall with a sloped outlet, a level probe and a poke door, fed from the north chute mouth at 0.8 m, with a 0.3 m rotary star feeder and a small geared drive under it | iron, MachinePaint, safety_yellow | north-west, 0.4-2.6 m |
| Roller mill and classifier | the hero: grinds and sizes in one machine, returning oversize to the table so the band is narrow | 1.8 m machine body with three spring-loaded rollers on a rotating table, a bolted inspection door with a viewing bezel, a domed dynamic classifier cone 1.4 m across above it with a variable-speed rotor, and a 75 kW flanged motor and bevel gearbox under the base with a yellow-guarded coupling. The mill grinds but does not deliver: everything that leaves the classifier leaves in the sweep gas, which is the only carrier in the plant | blue, iron, MachinePaint, safety_yellow | centre, body 1.2-3.4 m, classifier 3.4-4.6 m |
| Sweep heater and duct | the carrier: an air-swept mill has no other way to move its product, and the same stream dries the charge on the way through | a 0.5 m lagged sweep duct entering the mill body under the table, rising through the classifier and carrying the fines on to the vent filter housing, with a finned electric heater block 0.6 m long in the inlet leg, a recycle damper with a position indicator that returns part of the clean gas from the filter fan's discharge to the mill inlet - so the circuit is closed, stays under the nitrogen blanket and stays dry - and a temperature pocket at the classifier outlet | iron, Lagging, MachinePaint | east flank of the mill, inlet leg 0.6-1.4 m, riser and outlet 1.4-5.2 m to the filter housing |
| Product silo | holds the finished powder and weighs it, so the module can report what it has | a welded silo 2.0 m across and 2.8 m tall with a 60 degree cone, three load-cell feet, four fluidising pads on the cone, a painted top band and an inerting nozzle. Because it has to weigh what is in it, nothing rigid is bolted to it: the cone outlet meets the transmitter through a 0.25 m flexible sleeve with a clamp band at each end, and the fluidising, inerting and vent lines all cross to it through short braided flexible hoses on brackets, so the load cells see the silo and its powder and nothing else | blue, iron, MachinePaint | south-east, 1.0-4.4 m |
| Vent filter housing | the product collector and the tall element: the mill's sweep gas gives up its powder here, which is both how the silo is filled and why nothing is lost as dust | 1.2 m square candle-filter box with sixteen elements and a hinged access lid, taking the sweep duct from the classifier and every vent in the plant; on top a reverse-jet air receiver 0.5 m across with its jet valves, and on the clean outlet the plant's system fan - a 0.9 m centrifugal with a flanged motor and a yellow-guarded coupling, the largest drive on the module after the mill, which is what draws the whole sweep circuit. It stands on four legs over the silo with a dust return leg through a rotary airlock into the cone, and a recycle branch off the fan discharge back to the mill inlet; crown at 8.2 m | iron, MachinePaint, Lagging, safety_yellow | over the product silo, 4.4-8.2 m; fan on the clean outlet at 6.6 m |
| Dense-phase transmitter | pushes plugs of dry powder down one line at low velocity instead of blowing it in an air stream | a pressure vessel 0.7 m across and 1.1 m tall on its own legs under the silo cone, hung off the cone's flexible sleeve rather than bolted to it, with a 0.25 m dome valve, a vent valve, a pressure gauge at 1.3 m and a two-valve air train from the nitrogen panel on braided hoses | iron, MachinePaint, AirBand | under the silo cone, 0.4-1.6 m |
| Injection line and chute | carries the powder to the south port at the carbon tier, in the same place as G1's chute | a 0.08 m line with two long-radius bends and a wear-back at each, rising to a 0.5 m surge pot, then a short covered chute falling to the carbon chute mouth at 1.2 m on the south centre tile with a lip and a port pad | iron, MachinePaint, port_band | from the transmitter south, line 0.9-2.0 m, chute mouth at 1.2 m |
| Nitrogen panel and instrument post | keeps an inert blanket on a plant full of dry carbon dust, and shows the two things an operator would check | a rack of two 0.25 m bottles with a two-stage regulator panel, a relief valve and lines to the silo and transmitter that cross to them on braided flexible hoses, so nothing rigid tethers the weighed silo, and beside it a 2.2 m post with a weigh readout plate, a mill-load indicator and a three-lamp stack light at the head | iron, cabinet_grey, safety_yellow, beacon_green, beacon_amber, beacon_red | west edge, panel 0.4-2.0 m, post 0.4-2.2 m, facing the south-west camera |

**Paths.**
- supply (north, 0.8 m bulk chute) -> Raw bin and rotary feeder -> mill table. Same tile, class and height as the installed Carbon Source, so whatever fed one feeds this. The partner it waits on is a future Dry Storage or Crusher module: the installed storage and crusher buildings carry no ports at all.
- Product, the way an air-swept mill actually runs: mill table and rollers grind -> classifier returns oversize to the table and passes fines into the sweep gas -> Sweep heater and duct -> Vent filter housing, which is the product collector, not just a vent -> candles -> reverse jets knock the powder off -> dust return leg and rotary airlock -> Product silo cone. The system fan on the filter's clean outlet is what pulls the whole circuit, and part of its discharge is recycled to the mill inlet through the sweep damper. Without that fan the mill has no carrier and the silo is fed by nothing.
- Product silo -> fluidising pads -> Dense-phase transmitter -> dome valve -> Injection line and chute -> carbon (south centre tile, 1.2 m chute mouth). Same tile, class and height as the installed Carbon Source, so a Process Chamber, Injection Lance or Furnace G2 docked on the south is unaffected.
- Dust: the raw bin, silo and transmitter vents all join the same filter housing, and everything it catches goes down the return leg into the silo cone - nothing leaves the module as dust, and nothing is lost, because the collector and the vent are the same vessel.
- Inerting: the Nitrogen panel and instrument post feeds the silo nozzle and the transmitter air train, so the whole powder side runs under blanket.

**Paint.** painted: the classifier cone and dome on the Roller mill and classifier, and the top band and roof plate of the Product silo - about 16 % of what the cameras see, all above 2.8 m, in the metallurgy muted blue; plain: plinth, mill body, raw bin, sweep duct, transmitter, injection line, filter housing legs, nitrogen panel and instrument post stay machine grey and dark iron

**Accents.** safety_yellow: the guard over the mill motor coupling, the guard over the system fan's coupling on the filter housing, the rotary feeder drive guard, and a hazard band on the transmitter's dome valve - all 1.5 m clear of the north and south chute mouths; AirBand: pipe colour bands on the transmitter's two-valve air train, the only compressed-gas lines on the module; beacon_green / beacon_amber / beacon_red: the three-lamp stack light on the instrument post

**Moves.** MillTable (the table turns steadily and the three rollers ride on their springs; the coupling under the base spins with it); ClassifierRotor (spins fast and changes speed when the product size is trimmed); DomeValve (swings shut, the vessel pressurises, then the valve opens and the line surges - a slow, repeating cycle rather than a steady flow); SystemFan (the wheel and its guarded coupling turn whenever the mill is running, because they are what carries the product; they stop with it. The reverse jets are a pulse, not a group with a pivot, so the housing's shudder is a state cue rather than a moving part)

**States.** idle: table, rotor and system fan all still, dome valve open, no shudder at the filter housing, green lamp lit; running: mill coupling, classifier rotor and the system fan's wheel all turning, a faint haze inside the inspection bezel, the dome valve cycling every few seconds, the filter housing shuddering as the jets fire and the weigh readout climbing; blocked: mill and system fan stopped and the raw bin brimming at its poke door, the dome valve held shut with the transmitter pressure gauge hard over and the red lamp lit - the south chute has nowhere to send the powder

**Differs from the rung below.** hero scale and silhouette change: an open crushing floor with a barrow and a hand-raked heap becomes a closed 1.8 m roller mill under a classifier cone with a silo beside it, and the tall element goes from nothing to an 8.2 m filter housing; material era moves from a brick and dark-iron shed with a hand crusher to TL4 painted steel, machine-grey drives, lagged ducting, a bottle rack and safety-yellow guards; the module loses its worker: G1 needs one (and runs 25 % faster with two) where G2 shows a rotary feeder, a dome valve and a reverse-jet filter doing the same work, with a stack light instead of a person as the state cue

**Capital components.** motor, frame, vessel, piping, moving_parts, filter_media, electrical_components

**Open questions.**
- The catalogue grades Pure Carbon G1 to G4 while the goods list has one ungraded carbon. Should this module's output declare a grade (so needle coke in gives graphite-grade powder out and charcoal gives G1), or does the recipe alone decide and the module stay grade-blind?
- Dry carbon dust under nitrogen is a real explosion case, and the module shows the blanket and the relief valve. If the game has no such hazard, the bottle rack is decoration and could be cut - is the inerting worth its parts?
- G1 needs a worker and G2 needs none, which is the labour curve going straight to zero one grade early. Should G2 still want one operator, with the drop to zero saved for a later rung?
