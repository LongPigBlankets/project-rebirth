# Component briefs: thermal_chemical

Rendered from `thermal_chemical.json` by `tools/component_briefs.py render`. Edit the JSON, not this file.

## Process Heat Recovery G1 · Buried-header heat connector (`process_heat_recovery`)

process_heat_recovery · G1 · TL2 · metallurgy · module · footprint 3×3, up to 7.4 m

**Role.** Gathers the heat that nearby Burners, Gas Turbines, Hydrogen Turbines and Heat Batteries made and that their own docked consumer did not take - up to six sources within 12 m, each through one buried pipe - and hands 90 % of it to up to three modules that touch its east, south and west faces. No fuel, no recipe, no workers: it is a connector, and it is what turns a compound's vented surplus into a second kiln, dryer or boiler feed.

**Real machine.** The hot-blast main and downcomer arrangement of an ironworks stove house, about 1860-1900: a refractory-lined header carried on roller saddles, flanged branch offtakes with goggle plates, a mitred expansion bend and a bleeder stack with a counterweighted cap. References: E. A. Cowper's regenerative stove (1857) and the hot-blast mains at Blaenavon and Ironbridge; Babcock & Wilcox, 'Steam: Its Generation and Use', breeching and flue chapters; Hutte, 'Des Ingenieurs Taschenbuch', hot-gas main practice.

**Why it is better than the rung below.** First rung, so the comparison is with having no module at all: a Burner has one heat port, the single consumer docked on it takes what it needs, and the rest is vented and lost. This is the only path that surplus has. What the model must make believable is the 10 % loss: a refractory lining rather than bare steel, 150 mm of lagging under thin cladding on every hot surface, one mixing plenum instead of six separate ducts so the losing surface area is small for the number of sources served, and buried runs that lose to earth at a fraction of the rate of an exposed main.

**Hero.** The mixing plenum: a refractory-lined brick drum 3.4 m across and 2.6 m tall standing in the middle of the pad, crown at 4.0 m, hooped with iron bands and set so the south-west camera looks straight at the south and west throats in its flank.

**Tall element.** The bleeder stack on the north-east of the plenum crown: a brick-lined chimney 0.9 m square rising to 7.4 m with a counterweighted cap - the vent for heat that no outlet is asking for, and the far-zoom cue.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `heat_w` | [0, 1] | west | out | heat | 1.05 m | ['heat'] |
| `heat_s` | [1, 2] | south | out | heat | 1.05 m | ['heat'] |
| `heat_e` | [2, 1] | east | out | heat | 1.05 m | ['heat'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Foundation raft and ground-port apron | carries the plenum and the header, and shows where the buried runs come up so the connection count reads from the strategy camera | concrete slab 5.8 x 5.8 x 0.3 m with a 0.6 m recessed trench along the north edge, and a cast kerb 0.4 m wide over the trench carrying six numbered cover plates 0.6 x 0.6 m; a plate lifts where a branch passes through and the rest stay bolted down | concrete, iron | whole footprint less a 0.1 m margin, top at 0.3 m; kerb and plates along the north edge to 0.45 m |
| Inlet header and expansion supports | the ground-port side: one long pipe that collects every buried run and carries it to the plenum, free to grow as it heats | refractory-lined pipe 0.6 m bore and 5.4 m long on axis at 1.4 m, finished in heat-class orange (ed9753), with six raised flange pads on its underside at 0.9 m centres, a mitred expansion bend at the east end, a bolted inspection door at the west end, three cast roller saddles on a brick dwarf wall 0.5 m tall and one fixed anchor bracket at the plenum end so it expands eastwards | iron, port_band, Lagging, brick | north side, 0.7 m inside the north edge, saddles from 0.3 m, pipe 1.1-1.7 m |
| Inlet branches | one branch per connected source, so the player counts the sources off the model; built by a kit function, not as six fixed models | 0.35 m flanged elbow off a header pad turning down through the raft into the ground, 0.8 m of visible orange pipe with a flange pair and a gasket ring; every unused pad keeps a bolted blanking plate so nothing dangles. Shown 0 to 6 times | iron, port_band | under the header on the north side, 0.3-1.1 m; branch n at 0.9 m centres from the west end |
| Mixing plenum | the hero: brings six unequal hot streams to one temperature before they are split three ways, and is the mass that makes the module hold its heat | brick drum 3.4 m outside diameter and 2.6 m tall under a domed brick crown, 350 mm refractory lining, four iron banding hoops, a header nozzle on the north flank and three throat nozzles east, south and west, two bolted cast clean-out doors 0.5 x 0.5 m at 0.6 m in the north flank, and a painted sheet cap over the dome with a 0.4 m band under it | brick, refractory, iron, blue | centre, drum 0.3-2.9 m, painted cap and band 3.0-4.0 m |
| Outlet throats and dampers | the three heat ports and their shut-offs: a consumer docks tile to tile, and an outlet that is not asking is closed so heat is not pushed at it | three refractory ducts 1.4 m long from the plenum flank to the edge tile, aperture 1.10 m square with a sill at 1.05 m, an orange port pad and a dark inner lip at each mouth; a cast blade damper 1.0 m square on a horizontal shaft in each throat, worked by a chain on cast guide pulleys to a 0.4 m chain wheel and a brass index plate reading open and shut, all routed clear of the mouths | refractory, port_band, iron, brass | east, south and west centre tiles, throats 0.5-1.6 m; chain wheels on the plenum flank at 1.2 m, reachable from the ground |
| Pyrometer board | the one thing an operator reads: header temperature against plenum temperature, which is the whole health of the module | cast-iron board 0.7 x 0.5 m carrying two brass-cased dials and two brass thermocouple pockets, one tapped into the header and one into the plenum crown, with the impulse leads clipped down the drum | iron, brass | south-west of the plenum at 1.35 m, facing the south-west camera |
| Bleeder stack | vents what no outlet takes; the visible sink that keeps the module honest | brick-lined chimney 0.9 m square from the plenum crown to 7.4 m, iron banding every 1.2 m, a counterweighted hinged cap at the head and a drip skirt | brick, iron, ember | north-east of the plenum crown, 4.0-7.4 m |
| Lagging and cladding | the 10 %: everything hot is wrapped | 150 mm lagging under thin iron sheeting with banding straps at 0.6 m centres, over the header, the three throats and the plenum drum below the painted band | Lagging, iron | header, throats and plenum flanks, 0.3-3.0 m |

**Paths.**
- Ground port (the north header, not an edge port and not in port_classes): up to six buried pipes rise into the Inlet branches -> Inlet header and expansion supports -> mitred expansion bend -> north nozzle -> Mixing plenum. The model shows exactly as many branches as there are connected sources, 0 to 6; unused flange pads and apron cover plates stay bolted down.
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
- The ground port has no entry in port_classes, so neither the validator nor the connection tool can reason about it. Should it become a class (say heat_ground, fitting buried_header, no height, ground-only) or stay a module-local feature with no port record?
- TL2 for this module means brass instruments, no cable anywhere and hand chain wheels on the three dampers. If Recovery is meant to unlock late rather than early, TL3 with small damper motors and cast junction boxes would read better and would let the outlets modulate themselves. Which is intended?
- The proposed flue riser on the source tile is not yet ruled on. If it is confirmed, it should reuse this module's branch geometry so both ends of a buried pipe read as the same fitting; if it is not, a Burner's throat still glows at open grass.

## Furnace G2 · Electric arc furnace (`furnace_g2`)

furnace · G2 · TL4 · metallurgy · module · footprint 5×5, up to 12.0 m

**Role.** Melts scrap, sponge iron and ore with its own arc instead of a burner: three graphite electrodes strike on the charge, lime and Pure Carbon go in through the lid, and molten steel is tapped south at 0.8 m into a Casting Mould while slag is raked west into a pot. It keeps the blast furnace's ore-smelting recipes and adds every scrap and alloy melt, so it is the module that makes a steelworks out of a scrapyard - and the one that makes the settlement's power demand real.

**Real machine.** A 1960s-1980s ultra-high-power three-phase electric arc furnace with a top-charged swing lid, water-cooled sidewall panels and an eccentric bottom tap: the shape built by Demag, Lectromelt and Whiting from the 1960s and by Danieli and Fuchs after 1980. References: Fuchs Systemtechnik shaft and EBT furnaces (1980s); the AISE 'Making, Shaping and Treating of Steel', electric furnace steelmaking; Demag hydraulic tilting and electrode regulation practice.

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
| `slag_out` | [0, 2] | west | out | bulk | 1.3 m | ['slag'] |
| `molten_out` | [2, 4] | south | out | molten_steel | 0.8 m | ['molten_steel', 'molten_hematite'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Foundation, tap pit and slag bay | carries the cradle, holds the ladle under the tap spout and gives the slag pot a level stand | concrete raft 9.6 x 9.6 x 0.6 m with a sunken tap pit 2.4 x 2.0 x 0.8 m on the south and a kerbed slag bay 2.2 x 2.0 m on the west, both lined with spill refractory | concrete, refractory | whole footprint, top at 0.6 m; pit floor at -0.2 m |
| Tilting cradle and rams | rocks the whole shell south to tap and west to slag off; the mechanism the module is built around | two cast rocker segments of 4.8 m radius running on toothed rails and tied by a 0.5 m box beam, driven by two hydraulic rams of 0.28 m bore and 1.6 m stroke on trunnion feet, with hose loops, a power pack cabinet 1.2 x 0.8 x 1.1 m and hazard-striped guards across the travel; 15 degrees south, 12 degrees west | iron, MachinePaint, safety_yellow | centre under the shell, 0.6-2.2 m; power pack against the east edge |
| Furnace shell | holds the bath: refractory where the steel and slag sit, water-cooled panels where the arc radiates | steel barrel 4.6 m outside diameter and 3.2 m deep, lower 1.3 m refractory-lined on a rammed hearth, upper 1.9 m of vertical water-cooled panels with visible header pipes and hose tails, top flange at 5.4 m | refractory, iron, Lagging | centre, 1.4-5.4 m on the cradle |
| Furnace lid | the vessel's own water-cooled lid - not a shed or a building roof - carrying the three electrode holes, the fourth hole for off-gas and the fifth for flux | domed lid 4.8 m across with a 0.9 m rise, a refractory delta section around the three 0.6 m electrode holes and water-cooled panels outboard, lifted 0.7 m and swung 70 degrees clear on the mast for charging; upper surface and ring painted | blue, refractory, iron | over the shell, 5.4-6.4 m closed; swings north-east when open |
| Electrode mast, arms and clamps | holds and regulates the three electrodes and swings the lid aside for a charge | welded box mast 0.9 m square on a slew bearing rising to 11.4 m, three water-cooled arms 3.2 m long at 5.8-7.2 m with spring-hydraulic clamps, a hoist with a counterweight box at the head, and three 0.45 m graphite electrodes showing 4.5 m of column; a black control cable loop runs up the mast on cleats to the clamp heads | iron, MachinePaint, cable_black, ArcGlow | north-east quarter, base at 0.6 m, top at 11.4 m; electrodes over the lid |
| Off-gas elbow and duct | takes the fourth-hole gas away through a deliberate air gap that burns the carbon monoxide before it leaves | water-cooled elbow 1.0 m bore off the lid with a 0.25 m adjustable gap-air slip joint, then a lagged duct rising north-east to the exhaust flange at 3.2 m on the north-east corner tile, with a port pad at the mouth; hood painted on its upper shell | blue, iron, Lagging, port_band | from the lid at 6.4 m over the north-east quarter, down to the north edge at 3.2 m |
| North charging gear | everything that comes in over the north edge: scrap by conveyor into the open shell, lime and ore by chute through the closed lid | roller conveyor 1.2 m wide ending at the north edge at 0.8 m with a yellow stop bar, a tipping cradle that upends the bucket and a fixed chute 1.4 m wide falling to the shell lip; beside it a bulk chute mouth at 0.8 m into a 1.2 m surge box with a slide gate, a 0.4 m pipe over the lid and a swivel spout into the fifth hole | iron, MachinePaint, safety_yellow | north-west and north-centre, from the north edge at 0.8 m up to the shell lip at 5.4 m and the lid spout at 6.6 m |
| Lance manipulators | the two things driven through the slag door: the carbon lance that foams the slag, and the oxygen lance that decarburises the bath | a 0.9 m cubic carbon hopper fed from the north chute at 1.2 m with a rotary feeder and a 0.12 m water-cooled lance on a swinging arm; beside it a 0.2 m lagged header from the east flange at 1.05 m through a two-valve manifold and a flow plate to a 0.1 m lance on a carriage running a 4.0 m rail; both lance tips glow when in | iron, MachinePaint, ember | north-west hopper 1.0-2.4 m; east header at 1.05 m; rail and arms at 2.6 m running east to west past the shell |
| Tap launder and spout | carries molten steel from the eccentric bottom tap out to the south port | eccentric tap housing with a slide gate under the shell's south quadrant, a refractory-lined launder 0.5 m wide falling from 1.4 m to a spout lip at 0.8 m on the south centre tile, with a splash shield either side | refractory, iron, ember | south of the shell, 0.8-1.6 m |
| Slag door and launder | the working door: slag is raked off west, and both lances go in through it | refractory-framed door 1.1 x 0.8 m in the shell's west side on a hydraulic lift, a rabble rack beside it, and a short refractory launder falling from the sill to a chute lip at 1.3 m on the west centre tile | refractory, iron, ember | west of the shell, sill at 3.0 m, launder 1.3-2.8 m |
| Transformer vault and bus tubes | the defining electric-furnace element: the power arrives inside the module's own footprint, never at an edge | windowless steel vault 3.4 x 2.4 x 3.2 m with louvred panels, a lagged oil cooler on its flank and a painted upper casing, and water-cooled copper bus tubes 0.2 m across in a flexible loop up to the electrode arms | blue, iron, copper | north-east corner, 0.6-3.8 m; bus tubes rising to the arms at 5.8-7.2 m |
| Operating deck, stair and stack light | reach to the slag door, the lance carriage and the clamp heads, and the one lamp that reads at distance | open-grid deck 6.0 x 1.4 m at 2.6 m with a safety-yellow handrail and toe plate, a straight stair from the south-east corner, and a three-lamp stack light on a 1.2 m post at the stair head | iron, safety_yellow, beacon_green, beacon_amber, beacon_red | along the west and south flanks, deck at 2.6 m; all rails kept 1.6 m clear of the west and south port mouths |

**Paths.**
- charge_in (north, 0.8 m palletized) -> North charging gear conveyor -> tipping cradle -> drop chute -> Furnace shell, with the Furnace lid swung clear on the mast. Docks a Dry Storage or Crusher palletized out on the north.
- carbon_in (north, 1.2 m carbon chute) -> Lance manipulators carbon hopper -> rotary feeder -> lance through the Slag door and launder -> Furnace shell. Docks a Carbon Source G1 or G2 carbon out at 1.2 m directly on the north edge.
- flux_in (north, 0.8 m bulk chute) -> North charging gear surge box -> slide gate -> fifth-hole spout -> Furnace lid -> Furnace shell.
- air (east, 1.05 m) -> lagged header -> manifold and flow plate -> Lance manipulators oxygen lance -> Slag door and launder -> Furnace shell. This is the one port kept from the installed Basic Furnace, in the same place on the east centre tile, so a Ventilation or Compressor already docked there still meets it.
- Furnace shell -> eccentric bottom tap -> Tap launder and spout -> molten_out (south, 0.8 m launder). The tile matches the Process Chamber's molten out, so a Casting Mould docks south without re-laying the compound.
- Furnace shell -> Slag door and launder -> slag_out (west, 1.3 m bulk chute). The upper bulk tier is used because the door sits on a tilting shell above deck level; a 0.8 m chute would need a lift the module has no room for.
- Furnace shell -> fourth hole -> Off-gas elbow and duct with its gap-air slip joint -> exhaust_out (north-east corner, 3.2 m). Docks the Exhaust Tower or Exhaust Chimneys at the standard exhaust tier.

**Paint.** painted: the Furnace lid's upper surface and ring at 5.4-6.4 m, the Off-gas elbow hood, and the upper casing of the Transformer vault - roughly 18 % of what the cameras see, all above 2.6 m, in the metallurgy muted blue; plain: shell, cradle, rams, launders, doors, charging gear, deck and raft stay refractory, dark iron, machine grey and concrete

**Accents.** safety_yellow: the operating deck handrail, toe plate and stair stringer, the hazard-striped guards across the tilt rams' travel and the stop bar at the charge conveyor mouth, all kept 1.6 m clear of the port mouths; cable_black: the control cable loop from the transformer vault up the mast to the electrode clamp heads; copper: the water-cooled bus tubes from the vault to the three arms; beacon_green / beacon_amber / beacon_red: the three-lamp stack light on the deck post at the stair head

**Moves.** ElectrodeColumns (each electrode rides up and down through about 0.6 m as the arc is regulated, and they sink slowly as they burn away over a heat); LidSwing (the mast lifts the lid 0.7 m and swings it 70 degrees to the north-east to open the shell for a charge, then returns); FurnaceTilt (rocks 15 degrees south to tap into the launder and 12 degrees west to pour slag off the door sill); LanceCarriage (runs west to drive the oxygen lance through the slag door and back out when the blow ends)

**States.** idle: lid closed and level, electrodes parked high, rams retracted, no glow, the green lamp lit; running: an arc glow strikes up through the electrode holes and the gap-air joint, the shell seams and the slag door edge glow, the electrodes creep, the lance carriage runs in and out, and heat shimmers over the off-gas elbow; the amber lamp is lit while tapping; blocked: the shell stays tilted south with the tap spout full and still, electrodes parked, the lid shut on a dark furnace and the red lamp lit - nothing can be poured because the molten port has nowhere to go

**Differs from the rung below.** the hero changes from a 20 m brick blast stack with an inclined skip lift and a capped charging shaft to a 6.4 m tilting steel barrel under an electrode mast - the vessel loses two thirds of its height and gains a tilt, while the tall element moves from the stack itself to the mast at 11.4 m; material era moves from brick, refractory and dark iron with a lagged downcomer to TL4 painted and water-cooled steel with machine-grey drives, a transformer vault, safety-yellow rails and hazard bands; accent count rises from none to four: safety-yellow rails and stop bar, the black clamp cable, the copper bus tubes and a three-lamp stack light, with an arc glow where G1 had only a cast-house ember

**Capital components.** vessel, frame, transformer, hydraulic_equipment, piping, high_temperature_alloy, moving_parts, carbon

**Open questions.**
- Changing the footprint means a built Basic Furnace cannot be upgraded where it stands. Should the upgrade demolish and rebuild on a cleared 5x5, or should the arc furnace be a separate building the player places beside the old one while it still runs?
- The rule that a grade never removes a recipe keeps the ore-smelting recipes on an arc furnace, and the air port is what makes that credible. Is it acceptable that the module shows a lance manipulator rather than tuyeres for those recipes, or should the retained ore route also keep a visible blast connection?
- slag_out uses the 1.3 m bulk tier while every other slag and ash flow in the batch is at 0.8 m. Confirm the upper tier, or accept a slag pot pit and a 0.8 m launder instead.
- Graphite electrodes are Pure Carbon G4 and are consumed steadily rather than injected. Should electrode consumption ride on the existing carbon_in port, or does it want its own palletized consumable feed so the player can see the loop between the arc furnace and the graphitisation line?

## Boiler G2 · Electric boiler (`boiler_g2`)

boiler · G2 · TL4 · power · module · footprint 3×2, up to 6.6 m

**Role.** Makes steam and hot water from surplus electricity instead of fuel. It keeps the installed Boiler's water feed, its raised steam main and its hot-water take-off in exactly the same places and drops the fuel chute, so a settlement with a dam or a wind of spare power can run process steam and district heating without burning anything, and can dump surplus load the instant the grid has it. A sidegrade, not a power upgrade: it consumes electricity rather than making it.

**Real machine.** A high-voltage electrode boiler of the Zander & Ingestrom / Parat type built from the 1930s and standard in Nordic district heating by the 1970s: a vertical pressure shell, a bushed electrode head on the upper dish, a circulating pump spraying the electrodes, and load set by a sleeve that masks them. References: Zander & Ingestrom electrode boilers (Sweden, from 1928); Parat IEH high-voltage electrode boiler; Babcock & Wilcox, 'Steam: Its Generation and Use', electric boiler section; ASME Section I for the pressure part and the escape-pipe arrangement.

**Why it is better than the rung below.** The G1 internally fired shell puts a grate inside the water, so the heat has to cross a firebox wall and everything the flue carries away is lost: a good fire-tube boiler turns about two thirds of its fuel into steam and needs a chimney tall enough to draw. An electrode boiler dissipates the current in the water itself - no wall between the heat and the working fluid, no flue, no excess air - and better than 99 % of what it draws ends up in the steam. What the player pays is that electricity is a worked good and coal is dug up. The model shows this by what is missing: no firebox, no ash door, no grate and no chimney, and a shell standing upright with an electrode dome where the smokebox used to be.

**Hero.** The pressure shell: a vertical steel cylinder 2.4 m across and 4.0 m on the tangent with hemispherical heads, standing on a three-legged skirt in the middle of the pad, lagged and plain to a waist band at 2.6 m and painted above it, top of the upper head at 5.0 m.

**Tall element.** The safety-valve escape pipe: a 0.3 m pipe rising from the separator drum past the shell's north-west shoulder to an open head with a drip pan and a weather hood at 6.6 m. It stands where a fire-tube boiler's chimney would, and that swap is the whole point of the rung.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `water_in` | [2, 1] | south | in | liquid | 1.05 m | ['water', 'ultrapure_water'] |
| `steam_out` | [0, 0] | west | out | steam | 3.08 m | ['steam'] |
| `hot_water_out` | [1, 0] | north | out | hot_water | 1.05 m | ['hot_water'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Plinth, drain kerb and blowdown vessel | carries the skirt and takes the concentrated salts away, which an electrode boiler makes more of than a fired one | concrete slab 5.6 x 3.6 x 0.35 m with a 0.15 m kerbed channel along the south edge falling to a gully, and a vertical blowdown vessel 0.5 m across and 1.2 m tall at the south-east corner with a lever-operated valve at 1.0 m, a vent and a drain into the channel | concrete, iron | whole footprint less a 0.2 m margin, slab top at 0.35 m; blowdown vessel 0.35-1.55 m |
| Pressure shell | the hero: the vessel where the current is dissipated straight into the water | vertical steel cylinder 2.4 m outside diameter and 4.0 m tangent to tangent with hemispherical heads, a 0.4 m support skirt with three inspection openings and a bolted manway 0.5 m across on the south flank at 1.6 m, clad in 120 mm mineral-wool lagging under thin sheet with banding straps at 0.5 m centres, plain below the 2.6 m waist band and painted above it | blue, iron, Lagging | centre, skirt 0.35-1.0 m, shell 1.0-5.0 m |
| Electrode head, dome and sleeve jack | the only high-voltage item, entirely inboard, and the control that turns the boiler down: a sleeve masks more or less of the three electrodes | cast dome 1.0 m across and 0.6 m tall on the upper head carrying three grey bushings 0.25 m across with bolted terminal shrouds and an earth strap to the skirt, and beside it a 0.25 m screw jack of 0.6 m travel with a painted scale, a pointer and a small geared motor with a hand wheel for the dead-grid case | iron, stainless, cabinet_grey, MachinePaint | on the shell crown, dome 5.0-5.6 m, jack 5.2-5.9 m, reached from the deck |
| Circulating pump and jet spool | throws water at the electrodes; it is what the player sees turning instead of a fire | 0.3 m close-coupled pump and motor on a bracket, a 0.15 m suction from the shell bottom with an isolating valve, and a 0.15 m riser up the east flank into the dome ending in a flanged spool with a sight-flow indicator | iron, MachinePaint | east flank, pump at 1.1 m, riser 1.1-5.0 m |
| Feed line and regulator | brings treated water in from the south port and holds the level | 0.1 m line from the south flange at 1.05 m through a strainer, a check valve and a float-operated feed regulator with a 0.5 m cast body, then into the shell below the waist; the calorifier's condensate trap joins it here | iron, MachinePaint | south-east, 0.9-1.3 m |
| Steam separator drum and main | dries the steam and carries it to the west port at the raised steam tier | horizontal drum 0.9 m across and 2.0 m long on two saddles with internal baffles and a riser from the shell crown, then a 0.25 m lagged main with an expansion loop, a rising-spindle stop valve worked by a reach rod and hand wheel at 1.4 m, and a lagged flange with a port pad at 3.08 m on the north-west tile | blue, iron, Lagging, port_band | over the shell's west shoulder, drum 3.6-4.6 m, main falling west to 3.08 m |
| Safety valves and escape pipe | the relief device: two spring valves and a pipe that takes their discharge clear of anybody on the deck | two 0.08 m spring-loaded valves with red bodies and easing levers on the drum, into a 0.3 m escape pipe with a loose drip-pan joint rising past the north-west shoulder to an open head with a weather hood at 6.6 m | iron, signal_red | valves on the drum at 4.4 m, pipe to 6.6 m |
| Calorifier | makes the hot-water supply without letting boiler water into the district main | horizontal shell-and-tube exchanger 0.4 m across and 1.6 m long on brackets, steam to the shell side and district water through the tubes, with the tube-bundle withdrawal clearance marked on the plinth and a condensate trap returning to the feed line | iron, Lagging | north flank, 1.05-1.45 m |
| Transformer and switch cabinet | the supply arrives inside the module's own footprint; nothing runs to an edge | grey steel cabinet 1.6 x 0.8 x 2.0 m with a bolted door, louvred panels and an interlock handle, and a black cable trunk on cleats rising from its top plate to the electrode dome with a short drop to the sleeve jack motor | cabinet_grey, iron, cable_black | against the east edge, 0.35-2.35 m |
| Access deck, stair and gauges | reach to the dome, the sleeve jack and the safety valves, and the two readings an operator takes | open-grid deck 3.0 x 1.2 m at 3.2 m with a safety-yellow handrail and toe plate, a straight stair from the south-east corner, a water gauge column with try-cocks and a 0.25 m pressure gauge at 1.4 m on the south face, and a three-lamp stack light on a 1.0 m post at the stair head | iron, safety_yellow, stainless, beacon_green, beacon_amber, beacon_red | along the south and east flanks only, at least 1.6 m clear of the west steam flange and the north hot-water flange |

**Paths.**
- water_in (south, 1.05 m liquid) -> strainer -> check valve -> Feed line and regulator -> Pressure shell. Same tile, class and height as the installed Boiler, so a Water Pump or Liquid Storage already docked on the south meets it unchanged.
- Pressure shell -> electrode jets in the water space -> steam space -> riser -> Steam separator drum and main -> stop valve -> steam_out (west, 3.08 m lagged flange). Same tile and height as the installed Boiler: a steam main already run to a Boiler meets this one without being moved.
- Steam separator drum and main -> Calorifier shell side; district water through the tubes -> hot_water_out (north, 1.05 m). The calorifier's condensate trap returns to the Feed line and regulator, so the loop closes inside the module.
- Circulating pump and jet spool: shell bottom -> pump -> riser up the east flank -> jet spool in the dome -> back into the shell. An internal loop, not a port, and it is what turns instead of a fire.
- Relief path: Steam separator drum and main -> Safety valves and escape pipe -> open head at 6.6 m, with the drip-pan joint taking the reaction off the drum.
- No fuel path. The installed Boiler's fuel_in chute at the south-west of the west edge is gone and that tile is left clear down to the plinth, so the west face shows a pressure vessel and a steam main and nothing else.

**Paint.** painted: the Pressure shell above the 2.6 m waist band and the Steam separator drum - about 20 % of what the cameras see, all of it above 2.6 m, in the power dark red; plain: the lagged lower shell and skirt, plinth, pump, feed line, calorifier, blowdown vessel, cabinet, stair and deck stay plain steel, grey and concrete

**Accents.** safety_yellow: the access deck handrail, toe plate and stair stringer, kept along the south and east flanks and at least 1.6 m clear of the steam and hot-water flanges; cable_black: the trunk on cleats from the switch cabinet up to the electrode dome, and the short drop to the sleeve jack motor; signal_red: the two safety-valve bodies and their easing levers on the drum - a genuine red relief device, not decoration; beacon_green / beacon_amber / beacon_red: the three-lamp stack light on the post at the stair head

**Moves.** ControlSleeve (the sleeve and its pointer ride up and down a 0.6 m scale as load changes: full up at full load, down to the stop when the grid has nothing spare); CirculatingPump (the coupling spins and the sight-flow indicator shows movement whenever the boiler is making steam); SafetyValve (a valve lifts and a plume leaves the escape pipe head when pressure runs away)

**States.** idle: sleeve at its bottom stop, pump still, sight-flow indicator dark, no plume, no lamp lit; running: pump coupling spinning, sleeve part way up its scale, a wisp at the escape pipe drip pan, condensate dripping from the calorifier trap and the green lamp lit; blocked: sleeve driven to the bottom stop, pump stopped, the safety valve lifting with a plume at the escape head and the red lamp lit - steam is being made that the main will not take

**Differs from the rung below.** the hero changes from a lagged horizontal fire-tube shell sitting over a brick firebox to a vertical electrode pressure cylinder on a skirt: the firebox, grate, ash door, fuel chute and chimney all go, and the tall element becomes a safety-valve escape pipe; material era moves from TL2 brick and riveted iron with brass fittings to TL4 painted steel with mineral-wool lagging under sheet, a grey switch cabinet and safety-yellow rails; accent count rises from one (brass) to four: safety-yellow rails, a black cable trunk, signal-red safety valves and a three-lamp stack light

**Capital components.** vessel, piping, motor, transformer, insulation, frame

**Open questions.**
- Dropping fuel_in leaves any conveyor or chute that fed an installed Boiler pointing at nothing. Should upgrading auto-remove that connection, or refuse until the player clears it?
- The installed Boiler's steam_out carries storage_capacity 8. An electrode boiler holds less water per unit of output and responds in seconds; keeping 8 is the safe drop-in, but a smaller buffer would be truer and would make the sidegrade feel twitchier. Which does the owner want?
- Electrode boilers want treated water - hard water scales the electrodes and the conductivity drifts. Should G2's feed demand ultrapure_water (and so a Liquid Filter G4 upstream) where G1 takes raw water? It would be a real cost on the sidegrade and a reason to build the filter.

## Heat Battery G1 · Crushed-rock bin (`heat_battery_g1`)

heat_battery · G1 · TL3 · power · module · footprint 3×3, up to 7.2 m

**Role.** Buys heat when electricity is cheap and sells it back as heat when it is not. Resistance elements buried in a bin of crushed rock take surplus power - no port, the machine simply has it - and a blower drives air through the hot bed and out of the square heat throat on the east face at 600-800 C. It holds a kiln, a dryer or a district boiler running through the night on a hydro valley's spare power, and it is the cheapest way the settlement ever gets to store energy.

**Real machine.** The checker-filled regenerator chamber of a Siemens furnace crossed with a 1930s off-peak block storage heater: a lagged bin of loose refractory rubble, a bottom plenum, a top plenum and a fan that reverses the air through it. References: E. A. Cowper's regenerative stove (1857) and Siemens-Martin regenerator chambers; British night-storage heater practice under Economy 7 tariffs; Polar Night Energy's sand battery at Kankaanpaa (2022), which is the same machine built again.

**Why it is better than the rung below.** First rung, so the comparison is with having no store at all: without it, surplus power is curtailed and the kiln waits for daylight or for the river. Crushed rock is the cheapest heat capacity there is - it is quarry waste - and the physics that makes it work is surface area: a bed of 30-60 mm rubble has enough surface to hand its heat to a moving air stream in one pass, which a solid block would not. What it cannot do is reach high temperature; the bin is steel and the elements are sheathed, so 800 C is the ceiling and everything above that is a later rung.

**Hero.** The storage bin: a riveted steel cylinder 3.6 m across and 3.4 m tall, full of crushed rock, standing on a brick plenum wall in the middle of the pad with its lagged jacket banded every 0.6 m and a painted cap at 4.4 m.

**Tall element.** The hot-air riser and relief cowl: a 0.5 m lagged duct climbing the north-west of the bin to a hinged cowl at 7.2 m, which lifts when the bed is hotter than the throat can take.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `heat_out` | [2, 1] | east | out | heat | 1.05 m | ['heat'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Plinth, plenum wall and bed floor | raises the bin so air can enter underneath, and carries the whole mass | concrete slab 5.6 x 5.6 x 0.3 m, a brick plenum wall 3.6 m across and 0.9 m tall with two arched duct openings, and a cast grate floor of 0.1 m bars on brick piers carrying the rock | concrete, brick, iron | centre, slab to 0.3 m, plenum 0.3-1.2 m |
| Storage bin and rock charge | the hero: the mass that holds the heat, and the painted element | riveted steel cylinder 3.6 m outside diameter and 3.4 m tall with a bolted inspection hatch 0.6 m across on the south flank at 2.0 m showing the crushed rock inside, a domed painted cap and a bolted fill manhole on top | iron, blue, ember | centre, 1.2-4.4 m including the cap |
| Resistance heater harness | the charge side: where surplus electricity becomes heat, entirely inboard because electricity is never a visible connection | six sheathed element frames 2.8 m tall hung from the bin's top ring into the rock, their tails gathered at a cast terminal box on the bin's north flank, with black cables on cleats dropping to a cast junction box at 1.3 m | iron, cable_black, ember | inside the bin, 1.4-4.0 m; terminal box and cables on the north flank, 1.3-4.0 m |
| Lagging and cladding jacket | what decides how long the battery holds its charge, so the model should make it look thick | 200 mm lagging under thin sheet with banding straps at 0.6 m centres and a weather skirt at the plenum wall, cut round the inspection hatch and the terminal box | Lagging, iron | over the bin, 1.2-4.2 m |
| Circulating blower and duct loop | drives air down the outside and up through the bed, which is how a heat store discharges | 0.6 m centrifugal blower with a ribbed motor and a belt guard on a brick base, a 0.5 m return duct falling from the bin's top plenum down the west flank into the plenum wall's arched opening, and a butterfly damper with a quadrant lever at 1.2 m | iron, MachinePaint, cable_black | west side, blower 0.3-1.6 m, duct 1.2-4.2 m |
| Hot-air riser and throat | takes hot air off the top of the bed and turns it into the square heat port | 0.5 m lagged duct from the bin's top plenum climbing north-west, a blending tee where a cold-air leg joins it, then a refractory throat 1.10 m square falling to a sill at 1.05 m on the east centre tile with an orange port pad and a dark inner lip | iron, refractory, Lagging, port_band | north-west of the bin rising to 4.2 m, throat on the east centre tile at 0.5-1.6 m |
| Relief cowl | the tall element: lets the bed blow off when it is hotter than the throat will take | 0.5 m stub off the riser to a hinged counterweighted cowl at 7.2 m on a braced stalk, with a drip skirt | iron, Lagging, ember | north-west of the bin, 4.2-7.2 m |
| Charge gauge board | shows how much heat is left: three dial thermometers up the bin read the bed top, middle and bottom, which is the whole state of charge | cast-iron board 0.8 x 0.5 m at 1.4 m with three brass-cased dials and capillary leads clipped up the bin to pockets at 1.8 m, 2.8 m and 3.8 m | iron, brass | south-west of the bin at 1.4 m, facing the south-west camera |

**Paths.**
- Charge (no port, by owner rule electricity is never a visible connection): the grid feeds the Resistance heater harness through its own cast junction box on the north flank; nothing crosses an edge and no cable leaves the footprint.
- Discharge: Circulating blower and duct loop -> plenum wall arch -> grate floor -> up through the rock in the Storage bin -> top plenum -> Hot-air riser and throat -> blending tee -> heat_out (east centre tile, 1.05 m, 1.10 m square refractory throat). The east centre tile is the Burner's and Heat Source's outlet position, so anything that docked on a Burner docks on this.
- Over-temperature: Storage bin top plenum -> Hot-air riser -> Relief cowl at 7.2 m, which is also the module's only vent.

**Paint.** painted: the domed cap of the Storage bin and the top 0.5 m of its jacket - about 12 % of what the cameras see, all above 3.9 m, in the power dark red; plain: plinth, plenum wall, jacket below the cap, blower, ducts, riser, throat and gauge board stay brick, concrete and dark iron

**Accents.** cable_black: the element tails from the terminal box down the bin's north flank to a cast junction box at 1.3 m, and the blower motor drop - the TL3 cue, and the only sign that this is an electric machine; brass: the three dial cases on the charge gauge board

**Moves.** Blower (the belt and wheel spin while the battery is discharging, and stop dead when it is not); ThroatDamper (the quadrant lever swings as the blending tee is trimmed to hold the throat temperature); ReliefCowl (lifts and drops as the bed blows off)

**States.** idle: blower stopped, throat dark, cowl down; a charged battery differs from an empty one only in a faint shimmer over the cap; running: blower belt spinning, the throat mouth glowing, a shimmer off the riser, and the three dials on the board reading high; blocked: blower stopped with the throat shut and the relief cowl standing open, shimmer at the cowl head - it is full of heat with nowhere to put it

**Differs from the rung below.** first rung

**Capital components.** vessel, frame, insulation, sand, piping, electrical_components

**Open questions.**
- A heat battery has a state of charge, and nothing else in the module grammar does. Is the three-dial gauge board enough, or should the shell carry a readable external cue - a rising glow band, or a painted level stripe - so the player can read charge from the strategy camera?
- Charging draws heavily and briefly. Should the module show anything at all while charging (element glow through the inspection hatch, a lit junction box), or does the owner's rule that electricity is invisible mean a charging battery must look identical to an idle one?
- The blower is the only thing between a full battery and a dead one. Should losing power stop discharge outright, or should the module fall back on natural draught through the throat at reduced rate?

## Heat Battery G2 · Firebrick checker stack (`heat_battery_g2`)

heat_battery · G2 · TL4 · power · module · footprint 3×3, up to 8.4 m

**Role.** The same trade as G1 - surplus electricity in, heat out of the east throat - with refractory instead of rubble, so it runs far hotter and holds the charge for longer. Heating ribbons lie in channels between courses of firebrick checkerwork, and a fan set blows air up through the flues into a blending plenum that holds the throat at whatever the consumer asked for. This is the rung that can feed a kiln or a Process Chamber rather than only a dryer.

**Real machine.** A blast-furnace stove's checkerwork carried over into an electrically charged store: a steel-cased refractory block on buckstays and tie rods, chequer bricks laid to form vertical flues, a cold-blast and hot-blast plenum and a mixer valve. References: Cowper stove checkerwork and the stove chapter of the AISE 'Making, Shaping and Treating of Steel'; glass-tank regenerator practice; Rondo Energy's brick heat battery (2023), which is this machine with modern ribbons.

**Why it is better than the rung below.** Crushed rock in a steel bin tops out around 800 C because the bin is steel and the rubble packs and dusts. Firebrick laid as checkerwork does two things better: the refractory itself can sit at 1500 C, and the vertical flues give a clean, low-resistance path so the fan set moves far more air for the same power. Charge density roughly doubles and the ceiling roughly doubles, and because the block is laid rather than poured in, the losses are set by the casing and its lagging alone - which is why the casing is thick and the tie rods are visible.

**Hero.** The checker stack: a steel-cased refractory block 4.6 x 4.6 m in plan and 5.0 m tall standing square on the pad, ringed by buckstays and tie rods, its upper casing painted above a waist band at 3.2 m, top at 5.6 m.

**Tall element.** The relief stack: a 0.6 m lagged duct off the hot plenum rising up the north-west corner to a counterweighted cap at 8.4 m, a metre taller than G1's cowl and square in section where G1's was round.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `heat_out` | [2, 1] | east | out | heat | 1.05 m | ['heat'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Raft and cold plenum | carries the block and feeds air into the bottom of every flue | concrete raft 5.8 x 5.8 x 0.5 m with a sliding expansion bed of graphite plates under the casing, and a brick cold plenum 4.6 x 4.6 x 0.8 m with two duct openings and a rodding door | concrete, brick, iron | whole footprint, raft to 0.5 m, plenum 0.5-1.3 m |
| Checker stack | the hero: the refractory mass that holds the charge, laid to leave vertical flues through it | firebrick checkerwork 4.4 x 4.4 m in plan and 4.4 m tall inside a 0.1 m steel casing on eight buckstays with three rows of tie rods and visible nuts, a bolted rebuild door 1.0 x 1.4 m on the north face, and a painted upper casing above a waist band at 3.2 m | refractory, blue, iron, ember | centre, 1.3-5.6 m |
| Heating ribbon grids | the charge side: flat resistance ribbons lie in channels between courses, entirely inboard | nine ribbon grids on refractory hangers in channels at 0.5 m vertical pitch, tails gathered to a bus box on the west casing, and a lagged bus duct dropping to a grey cabinet 1.4 x 0.7 x 1.9 m with louvres and an interlock handle | iron, cabinet_grey, cable_black, ember | inside the block; bus box on the west casing at 3.0 m, cabinet against the west edge 0.5-2.4 m |
| Casing lagging | sets how long the charge lasts; thick, banded and cut round the doors | 300 mm lagging under profiled sheet with banding at 0.8 m centres, a weather skirt at the plenum and lagging boxes over the rebuild door and bus box | Lagging, iron | over the casing, 1.3-5.4 m |
| Fan set and cold duct | drives air up through the flues; two fans so the module keeps running on one | two 0.7 m centrifugal fans with flanged motors, inlet cones and safety-yellow guards on a shared steel base, feeding a 0.7 m duct with an isolating damper into each cold plenum opening | iron, MachinePaint, safety_yellow | south-west, fans 0.5-2.0 m, ducts into the plenum at 0.9 m |
| Hot plenum and blending valve | collects hot air off the flues and mixes cold with it so the throat leaves at a steady temperature whatever the state of charge | steel hot plenum 4.6 x 1.2 m over the block, a cold leg from the fan duct up the east flank, and a water-cooled butterfly blending valve 0.5 m across with a lever actuator and a position indicator | iron, refractory, Lagging, MachinePaint | over the block, 5.0-5.6 m; cold leg on the east flank 1.6-5.0 m |
| Discharge throat | the heat port: a short refractory duct down the east face to the standard throat | 0.7 m lagged downcomer from the hot plenum to a refractory throat 1.10 m square with a sill at 1.05 m on the east centre tile, an orange port pad, a dark inner lip and a slide plate that can shut it | refractory, iron, port_band, Lagging | east face, downcomer 1.6-5.0 m, throat 0.5-1.6 m |
| Relief stack | the tall element and the over-temperature vent | 0.6 m square lagged duct off the hot plenum rising the north-west corner to a counterweighted cap at 8.4 m, braced back to the buckstays at 6.4 m | iron, Lagging, ember | north-west corner, 5.6-8.4 m |
| Instrument post and stack light | state of charge and state of health at a glance | a 2.2 m post carrying a four-point temperature indicator with a scale plate, the blending valve position repeat, and a three-lamp stack light at the head | iron, MachinePaint, beacon_green, beacon_amber, beacon_red | south-east corner, 0.5-2.2 m, facing the south-west camera |

**Paths.**
- Charge (no port): the grid feeds the Heating ribbon grids through the grey cabinet and the bus duct on the west side. Nothing crosses an edge.
- Discharge: Fan set and cold duct -> Raft and cold plenum -> vertical flues of the Checker stack -> Hot plenum and blending valve (cold leg trims the temperature) -> Discharge throat -> heat_out (east centre tile, 1.05 m). Same tile, class and height as G1, so the rung is a drop-in.
- Over-temperature: Hot plenum and blending valve -> Relief stack -> counterweighted cap at 8.4 m.

**Paint.** painted: the upper casing of the Checker stack above the 3.2 m waist band - about 19 % of what the cameras see, all above 3.2 m, in the power dark red; plain: raft, cold plenum, lower casing, fans, ducts, throat, relief stack, cabinet and instrument post stay concrete, brick, dark iron and machine grey

**Accents.** safety_yellow: the guards over both fan inlets and drives on the south-west base, the one place a person could be hurt and 3 m clear of the east port; cable_black: the bus duct and the control drop from the grey cabinet up to the bus box on the west casing; beacon_green / beacon_amber / beacon_red: the three-lamp stack light on the instrument post

**Moves.** FanSet (both wheels spin while discharging; one alone when the module is running at part load); BlendingValve (swings through 90 degrees as the cold leg is trimmed, its position repeat moving on the instrument post); ReliefCap (lifts when the block is blowing off)

**States.** idle: fans still, throat slide plate shut and dark, cap down, green lamp lit; running: both fan wheels spinning, the throat mouth glowing, a shimmer over the hot plenum, the blending valve creeping, amber lamp while blending hard; blocked: fans stopped, throat plate shut, relief cap open with a shimmer at 8.4 m, casing seams glowing faintly through the lagging joints and the red lamp lit

**Differs from the rung below.** hero scale and silhouette change together: a round 3.6 m riveted bin 3.4 m tall becomes a square 4.6 m cased block 5.0 m tall on buckstays and tie rods - about 70 % more hero volume, and a rectangle where G1 was a cylinder; material era moves from TL3 riveted iron, brick and a belt-driven blower to TL4 painted steel casing, profiled cladding, flanged fan motors, a grey bus cabinet and safety-yellow guards; accent count rises from two (black cable, brass dials) to three heavier ones (safety-yellow fan guards, a black bus duct and a three-lamp stack light); the brass gauge board is gone and the reading moves to an instrument post

**Capital components.** brick, frame, insulation, piping, electrical_components, sheet, motor

**Open questions.**
- The blending valve means G2 can hold a set throat temperature where G1 simply gives what the bed has. Is that a simulation difference the owner wants (a quality or rate bonus for the consumer), or only a visual one?
- Two fans are drawn so the module survives one failing. If the game has no equipment failure, the second fan is decoration and should be cut to one larger fan - which is it?

## Heat Battery G3 · Two-tank molten salt (`heat_battery_g3`)

heat_battery · G3 · TL4 · power · module · footprint 3×3, up to 10.2 m

**Role.** Stores the charge as a liquid instead of a solid: nitrate salt is pumped from the cold tank through electric heaters into the hot tank while power is spare, and back through a salt-to-air exchanger into the east heat throat when it is wanted. Because the store is pumped, the discharge rate is set by a pump rather than by how hot the mass happens to be, so it holds a steady output for hours and is the first rung that can carry a process rather than only take the edge off one.

**Real machine.** The two-tank nitrate storage of a solar thermal plant, 1996 onwards: a hot tank and a cold tank on insulated foundations, vertical long-shaft turbine pumps hung through the tank roofs, trace-heated and lagged salt lines on expansion loops, and a salt-to-working-fluid exchanger. References: Solar Two, Barstow (Sandia, 1996); Gemasolar, Fuentes de Andalucia (Torresol, 2011); SolarPACES two-tank nitrate design practice and Andasol's tank foundation detailing.

**Why it is better than the rung below.** A solid store gives a falling temperature as it empties: the first hour is hot and the last is lukewarm, and a consumer that needs a fixed temperature can only use the top of the charge. A liquid store separates temperature from state of charge - the hot tank is always at 565 C, however much is left in it - so the whole inventory is usable and the output is flat until the tank is empty. The cost is that the salt must never freeze: everything it touches is trace-heated and lagged, and the module must show that, because a frozen line is the failure the design is fighting.

**Hero.** The hot salt tank: a stainless cylinder 2.8 m across and 4.4 m tall on an insulated pad in the north-west of the footprint, heavily lagged, with a painted top head and a pump column standing out of its roof; top of the head at 5.5 m.

**Tall element.** The pump and vent tower: a braced frame between the tanks carrying both pump motors at 6.0 m, the ullage vent header above them and a relief stack to 10.2 m - the tallest thing in the ladder and read as a tower rather than a stack.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `heat_out` | [2, 1] | east | out | heat | 1.05 m | ['heat'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Insulated tank foundations | keeps 565 C salt off the ground and catches a spill; the detail that says this is a liquid store | concrete raft 5.8 x 5.8 x 0.5 m carrying two rings of insulating firebrick 0.5 m deep with visible ventilation ducts under each tank, and a kerbed catch bund 0.35 m tall around both with a sloped floor to a sump | concrete, brick, iron | whole footprint, raft to 0.5 m, pads and bund 0.5-1.4 m |
| Hot salt tank | the hero: holds the charge at a fixed 565 C, which is what makes the output flat | stainless cylinder 2.8 m outside diameter and 4.4 m tall with a domed roof, 350 mm lagging under banded sheet, a painted roof and top band, a roof nozzle for the pump column, an overflow to the cold tank and a level bridle on the south flank | stainless, blue, Lagging, ember | north-west, 1.4-5.5 m |
| Cold salt tank | the other half of the pair: the same salt at 290 C, and the visible reason the module is two tanks and not one | stainless cylinder 2.4 m outside diameter and 4.0 m tall, domed roof, 200 mm lagging under banded sheet, plain, with its own roof pump nozzle, a fill manway and a level bridle | stainless, Lagging | south-east, 1.4-5.1 m |
| Salt pumps and tower | moves the charge between the tanks in both directions; the module's main moving part and its tall element | braced steel frame 1.6 x 1.6 m between the tanks rising to 10.2 m, carrying two vertical long-shaft turbine pumps hung through the tank roofs with 0.35 m flanged motors at 6.0 m, an ullage vent header at 7.0 m and a relief stack with a weather hood at the top | iron, MachinePaint, stainless, safety_yellow | centre, 1.4-10.2 m |
| Salt piping run | carries salt between tanks, heaters and exchanger, and must never be allowed to freeze | 0.15 m stainless lines on sliding guides and spring hangers with two expansion loops, everything trace-heated under 150 mm lagging with visible heating-cable terminations at each valve, and a valve station of four lagged globe valves with extended spindles and hand wheels at 1.4 m | stainless, Lagging, cable_black, MachinePaint | around the tanks at 1.6-3.0 m, valve station on the south face at 1.4 m |
| Immersion heater bundles | the charge side: where surplus power becomes hot salt, entirely inboard | two flanged bundles 0.5 m across and 1.8 m long in a lagged heater vessel on the cold-to-hot line, their terminal boxes shrouded, fed from a grey cabinet 1.5 x 0.8 x 2.0 m with louvres and an interlock handle | stainless, cabinet_grey, cable_black, Lagging | west edge, heater vessel at 1.8-2.6 m, cabinet 1.4-3.4 m |
| Salt-to-air exchanger | the discharge: hot salt on one side, the air that leaves through the throat on the other | a lagged shell-and-coil exchanger 1.4 m across and 2.4 m tall with a removable coil bundle, a 0.6 m air fan with a yellow-guarded drive beneath it and a 0.6 m hot-air duct to the throat | stainless, iron, Lagging, MachinePaint | east side, 1.4-4.0 m |
| Discharge throat | the heat port, in the same place it has been since G1 | 0.6 m lagged downcomer from the exchanger to a refractory throat 1.10 m square with a sill at 1.05 m on the east centre tile, orange port pad, dark inner lip and a slide plate | refractory, iron, port_band, Lagging | east centre tile, downcomer 1.6-4.0 m, throat 0.5-1.6 m |
| Gauge board and stack light | the two numbers that matter: how much salt is in the hot tank and whether anything is near freezing | a panel 1.0 x 0.7 m at 1.4 m with two level indicators driven off the bridles, a row of trace-heating circuit lamps and a scale plate, and a three-lamp stack light on a 2.2 m post beside it | iron, MachinePaint, beacon_green, beacon_amber, beacon_red | south-west corner at 1.4-2.2 m, facing the south-west camera |

**Paths.**
- Charge (no port): the grid feeds the Immersion heater bundles through the grey cabinet on the west edge. Salt path: Cold salt tank -> Salt pumps and tower -> Salt piping run -> Immersion heater bundles -> Hot salt tank. Nothing crosses an edge.
- Discharge: Hot salt tank -> Salt pumps and tower -> Salt piping run -> Salt-to-air exchanger coil; air across the shell -> Discharge throat -> heat_out (east centre tile, 1.05 m). Cooled salt returns down the Salt piping run to the Cold salt tank, so the loop closes inside the module.
- Protection: the Salt piping run's trace heating and the ullage vent header on the Salt pumps and tower keep the lines liquid and the tank roofs breathing; the relief stack at 10.2 m is the only vent.

**Paint.** painted: the Hot salt tank's domed roof and its top 0.6 m band - about 14 % of what the cameras see, all above 4.9 m, in the power dark red; the cold tank is deliberately left plain so the pair reads as hot and cold; plain: cold tank, foundations, bund, tower, pipe run, heater vessel, exchanger, throat, cabinet and gauge board stay stainless, concrete and machine grey

**Accents.** safety_yellow: the ladder cage and platform rail on the pump tower at 6.0 m, and the guard over the exchanger fan drive - both well clear of the east port; cable_black: the trace-heating cable terminations along the salt piping run and at every valve, plus the heater bundle drops - the detail that says the salt must not freeze; beacon_green / beacon_amber / beacon_red: the three-lamp stack light beside the gauge board

**Moves.** SaltPumps (the hot-tank pump turns while discharging, the cold-tank pump while charging, and neither turns when the battery is idle); ExchangerFan (spins whenever air is being driven across the coil to the throat); LevelIndicators (the two pointers move in opposite directions as salt moves from one tank to the other - the clearest state-of-charge cue in the ladder)

**States.** idle: both pumps still, fan still, throat plate shut, level pointers parked wherever the charge left them, trace-heating lamps lit and the green lamp on; running: the hot pump and the exchanger fan turning, the throat glowing, a shimmer over the exchanger, and the two level pointers visibly crossing as the hot tank empties; blocked: pumps and fan stopped, throat shut, the hot tank pointer hard over at full, a shimmer at the relief stack head and the red lamp lit

**Differs from the rung below.** hero and silhouette change completely: one square cased block becomes two lagged cylinders of different sizes with a braced tower between them, and the tall element grows from an 8.4 m stack to a 10.2 m tower carrying two pump motors; the working substance changes from solid to pumped liquid, so the module gains its first real pipe run with expansion loops, a valve station, spring hangers and trace heating - none of which G2 has; accent count rises from three to four and the black cable's job changes: on G2 it was a bus duct, here it is trace heating running the length of every salt line, with circuit lamps on the gauge board

**Capital components.** vessel, piping, motor, insulation, mineral_salts, frame, electrical_components

**Open questions.**
- Nitrate salt freezes at about 240 C, so an unpowered G3 destroys itself. Should a power cut spoil the charge and require a re-melt (a real risk the player plans around), or is that too punishing for a battery whose point is riding out outages?
- The salt inventory is a good the player must buy: mineral_salts is the closest catalogue entry but reads as food-grade. Should a nitrate_salt good be added, or is mineral_salts the intended stand-in?
- G3 is TL4 like G2 and is a genuine jump in capability. If the ladder wants a clearer technology step, G3 could move to TL5 with stainless, glass-guarded instruments and LED strips - but that puts two TL5 rungs at the top. Which does the owner prefer?

## Heat Battery G4 · Sealed graphite block (`heat_battery_g4`)

heat_battery · G4 · TL5 · power · module · footprint 3×3, up to 11.4 m

**Role.** The top of the ladder: a graphite block held above 1800 C inside a vacuum-jacketed vessel under an inert blanket, so it stores several times the energy of the same volume of brick and can hand heat to anything in the game, including the furnaces the lower rungs cannot serve. It keeps the east heat throat and adds one port: graphite burns in air, so the vessel needs a nitrogen feed. Charged by resistance bars straight in the block, discharged by opening a shutter onto a radiant duct.

**Real machine.** A sealed graphite hot zone of the kind an Acheson graphitisation furnace runs at, rebuilt as a store and charged electrically: stacked machined graphite blocks, a multi-layer radiation shield pack, a water-cooled stainless jacket, an inert purge train and a shuttered radiant window. References: Antora Energy's carbon block thermal battery (2023-2024); Henry, Prasher and Majumdar on thermal energy grid storage (MIT, 2018); Acheson furnace and vacuum graphitisation practice for the hot zone and the shield pack.

**Why it is better than the rung below.** Energy stored per cubic metre goes roughly as temperature, so tripling the working temperature over G2 puts far more charge in a smaller box: the hero here is smaller than the rung below it, not larger, and that inversion is the point the model has to sell. Above about 1200 C radiation, not conduction, does the moving, which is why discharge is a shutter onto a radiant duct rather than a fan through a bed, and why the response is instant. The price is the atmosphere: graphite oxidises in air, so the vessel is sealed, purged and jacketed, and the nitrogen line is a running cost the lower rungs do not have.

**Hero.** The sealed vessel: a vacuum-jacketed stainless box 3.2 x 3.2 x 3.4 m carried on a light frame in the middle of the pad, base at 1.8 m and crown at 5.2 m, with a glass-guarded sight port on the south-west corner that shows white-hot graphite inside.

**Tall element.** The vent and purge mast: a 0.35 m stainless mast on the north-west of the frame rising to 11.4 m, carrying the burst-disc head, the purge vent and a teal LED strip up its full height - the ladder's tallest and thinnest silhouette after three stacks and a tower.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `heat_out` | [2, 1] | east | out | heat | 1.05 m | ['heat'] |
| `inert_gas_in` | [1, 0] | north | in | air | 1.05 m | ['nitrogen', 'air_gas'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Raft and support frame | holds the vessel clear of the ground so the jacket can be inspected all round, and carries every service | concrete raft 5.8 x 5.8 x 0.4 m and a light stainless frame of 0.2 m box sections, 4.0 x 4.0 m in plan and 1.8 m to the vessel saddles, with cable and pipe trays clipped along its members | concrete, stainless | whole footprint, raft to 0.4 m, frame 0.4-1.8 m |
| Vacuum-jacketed vessel | the hero: the sealed, evacuated, shielded box that lets graphite sit at 1800 C without burning | stainless outer shell 3.2 x 3.2 x 3.4 m with a water-cooled jacket, rounded corners and a bolted lid, a multi-layer radiation shield pack visible through a cutaway service hatch on the north face, and a light painted crown band | stainless, blue, DurableAlloy_Insulation | centre, 1.8-5.2 m |
| Graphite core and sight port | the charge itself, made visible: stacked machined blocks with resistance bars between them, seen through a guarded window | a stack of graphite blocks 2.2 x 2.2 x 2.4 m on alloy feet, with flat resistance bars in machined slots and shrouded bus terminations; a 0.3 m sight port with a glass guard, a hinged cover and a teal-lit bezel on the south-west corner of the vessel at 3.2 m | DurableAlloy_Hot, glass, led_teal, ember | inside the vessel, 2.0-4.4 m; sight port on the south-west corner at 3.2 m |
| Inert gas train | the added port: keeps a nitrogen blanket on the graphite, because in air the charge would burn | a rack of four 0.25 m gas bottles on the north edge, a two-stage regulator panel with an orange-handled isolating valve, a 0.05 m stainless line to the vessel through a non-return valve, and a lagged purge vent to the mast | stainless, robot_orange, DurableAlloy_Fittings | north edge, bottles and panel 0.4-2.2 m, line rising to the vessel at 3.0 m |
| Vacuum set | pulls and holds the jacket vacuum, which is most of why the charge lasts days rather than hours | a two-stage pump set 0.9 x 0.6 x 0.8 m with a cold trap and a gauge head on anti-vibration mounts, a 0.08 m flexible line to the jacket and a small light cabinet with a hinged door and an LED status strip | CasingGrey, stainless, led_teal | west edge under the frame, 0.4-1.6 m |
| Radiant shutter and throat | the discharge: a shutter opens the block onto a radiant duct, and the response is immediate | a water-cooled iris shutter 0.8 m across in the vessel's east face on a motor drive, behind it a radiant duct with an alloy liner falling to a refractory throat 1.10 m square with a sill at 1.05 m on the east centre tile, an orange port pad and a dark inner lip | DurableAlloy_Hot, refractory, port_band, stainless | east face, shutter at 3.0 m, duct 1.6-3.4 m, throat 0.5-1.6 m |
| Vent and purge mast | the tall element: takes the burst disc, the purge vent and the module's far-zoom cue | 0.35 m stainless mast to 11.4 m on three guys off the frame, with a burst-disc head and a weather hood at the top, a purge vent stub at 4.0 m and a continuous teal LED strip up the north face | stainless, led_teal | north-west of the frame, 1.8-11.4 m |
| Power cabinet and bus | the charge side: heavy bars straight into the block, all inside the footprint | a light cabinet 1.8 x 0.9 x 2.2 m with a louvred back, an interlock handle and an LED status strip, and a pair of water-cooled bus bars in a guarded alloy trunk rising to the vessel's shrouded terminations | CasingGrey, DurableAlloy_Fittings, led_teal, safety_yellow | south-east corner, 0.4-2.6 m; bus trunk rising to 3.6 m |
| Instrument strip and stack light | state of charge, jacket vacuum and blanket pressure, read at a glance and at distance | a 2.4 m post carrying a slim indicator strip with three scale plates and a teal backlight, a hand isolator for the gas panel, and a three-lamp stack light at the head | CasingGrey, led_teal, beacon_green, beacon_amber, beacon_red | south-west corner, 0.4-2.4 m, facing the south-west camera |

**Paths.**
- Charge (no port): the grid feeds the Power cabinet and bus, and the water-cooled bars carry it into the Graphite core and sight port. Nothing crosses an edge.
- inert_gas_in (north, 1.05 m air class) -> Inert gas train bottle rack and regulator panel -> non-return valve -> Vacuum-jacketed vessel blanket space, with the purge going out through the Vent and purge mast. Docks a Ventilation, Compressor or Gas Storage air out on the north edge.
- Discharge: Graphite core and sight port -> Radiant shutter and throat (iris opens) -> radiant duct -> heat_out (east centre tile, 1.05 m). The tile, class and height are unchanged since G1, so the whole ladder stays drop-in on its heat port.
- Protection: Vacuum set holds the jacket vacuum and vents through its cold trap; the burst-disc head on the Vent and purge mast at 11.4 m is the only relief path.

**Paint.** painted: the crown band of the Vacuum-jacketed vessel - about 9 % of what the cameras see, all above 4.6 m, in the power dark red. The rung is deliberately near the bottom of the band: a TL5 module is mostly bright stainless and light cabinets, and a heavy paint area would fight that; plain: frame, jacket, gas train, vacuum set, shutter, throat, mast, cabinets and instrument post stay stainless, light casing grey and alloy

**Accents.** led_teal: the continuous strip up the north face of the vent mast, the sight-port bezel, and the status strips on the power and vacuum cabinets - the TL5 cue, and the only thing that reads on this module at night; robot_orange: the isolating valve handle on the inert gas regulator panel, the one control a person touches; safety_yellow: the guarded trunk over the water-cooled bus bars between the cabinet and the vessel; beacon_green / beacon_amber / beacon_red: the three-lamp stack light on the instrument post

**Moves.** RadiantShutter (the leaves open and close through their full travel in a second, and the throat brightens and darkens with them); SightPortCover (swings aside when the block is being looked at, showing white-hot graphite behind the glass guard); VacuumSet (runs in short bursts to pull the jacket back down, then stops)

**States.** idle: shutter closed, throat dark, the sight port a dull red behind its cover, LED strips on and the green lamp lit; running: the iris open and the throat white-hot with a hard shimmer over the radiant duct, the sight port glaring, the vacuum set cutting in and out and the LED strips at full; blocked: shutter shut and throat dark while the sight port stays glaring, the burst-disc head shimmering, the gas panel lamp and the red stack lamp lit - the block is full and sealed with nowhere to send it

**Differs from the rung below.** the hero shrinks rather than grows, from two 4 m tanks to one 3.2 m sealed box, and the tall element narrows from a braced pump tower to a 0.35 m mast at 11.4 m: a smaller, brighter, thinner silhouette that reads as a later machine at a glance; material era moves from TL4 lagged stainless tanks and painted steel to TL5 bright shell, light cabinets, glass guards and alloy fittings, with teal LED strips replacing the stack light as the main night cue; accent count rises from three to four and gains two kinds the ladder has never had: teal LED and robot orange; it also adds a port, inert_gas_in, which no rung below it needs

**Capital components.** vessel, carbon, insulation, durable_alloy, frame, piping, electrical_components, nitrogen

**Open questions.**
- The added port ties G4 to a nitrogen supply, which is an air-separation plant. Is that the gate the owner wants on the top rung, or should G4 be allowed to run on vacuum alone and drop the port to stay a pure drop-in?
- A sight port showing the glowing core is the best state-of-charge cue in the ladder, and the lower rungs have nothing like it. Should the cue be retrofitted down the ladder (a glow band, a level pointer) so charge reads the same way on every rung?
- 1800 C is above anything the heat good currently distinguishes, since heat is ungraded and recipes differ only in quantity. G4 therefore has no recipe the lower rungs cannot serve, only more of the same. Is that intended, or should the top rung unlock something by temperature?

## Electrolyser G1 · Open cell bank (`electrolyser_g1`)

electrolyser · G1 · TL3 · chemistry · module · footprint 4×3, up to 7.0 m

**Role.** The settlement's first machine that splits a liquid with electricity. Brine or water enters west at 1.05 m and runs by gravity through six open cells; hydrogen comes off the cathode hoods and chlorine or oxygen off the anode hoods to two separate gas ports on the north edge, and caustic liquor overflows east at 0.65 m. It is what first makes Alkali G3, Chlorine and Hydrogen without a chemical works, and it is also the copper electrorefining tankhouse, which is the recipe most settlements build it for.

**Real machine.** A diaphragm cell house of about 1900-1930 crossed with a copper refinery tankhouse: a bench of open lead-lined cells with hanging carbon anodes and iron cathodes on copper busbars, timber-framed collecting hoods, a constant-head feed launder and a seal-pot gas main. References: the Castner-Kellner Alkali works at Runcorn (1897) and Hooker S-type diaphragm cells (1928); Ullmann's chlor-alkali chapter on early diaphragm practice; standard copper-refinery tankhouse layouts in Hofman, 'Metallurgy of Copper'.

**Why it is better than the rung below.** First rung, so the comparison is with the chemistry it replaces: soda ash by the Leblanc or Solvay route needs a works of kilns, absorbers and black-ash furnaces to reach an alkali, and there is no route at all to chlorine or to electrolytic copper. A cell bank reaches all three with nothing but a direct current and a tank of brine. It is wasteful in the way an open bank has to be - the two gases must be kept apart by hoods and distance rather than by a membrane, current leaks between cells through the shared electrolyte, and a third of the energy leaves as heat in the liquor - and every one of those losses is a visible feature the later rungs remove.

**Hero.** The cell bank: six open cells 1.3 x 0.9 m and 1.0 m deep in two rows of three on a brick bench, lead-lined with slate tops, each with seven hanging carbon anodes and six iron cathode plates, liquor showing and bubbling between them; bench top at 1.0 m, cell rims at 2.0 m.

**Tall element.** The hydrogen vent riser: a 0.3 m pipe off the cathode header climbing the north-west of the bank to a gauze-screened cowl at 7.0 m, kept as far from the anode header as the footprint allows.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `brine_in` | [0, 1] | west | in | liquid | 1.05 m | ['new:brine', 'water', 'acid'] |
| `hydrogen_out` | [1, 0] | north | out | gas | 1.05 m | ['hydrogen'] |
| `anode_gas_out` | [2, 0] | north | out | gas | 1.05 m | ['chlorine', 'oxygen'] |
| `liquor_out` | [3, 1] | east | out | liquid | 0.65 m | ['alkali', 'copper'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Bench, catch floor and sump | carries the cells at working height and takes every spill, because a cell house floor is always wet | concrete slab 7.8 x 5.8 x 0.3 m with a tiled acid-proof surface falling to a kerbed sump 0.8 x 0.8 m at the south-east, and two brick benches 5.4 x 1.2 x 0.7 m with slate cap stones | concrete, brick, Water | whole footprint less a 0.1 m margin; benches north and south of the centre line, tops at 1.0 m |
| Cell bank | the hero: where the current does the work, and the only place in the module a player can see the process happening | six open cells 1.3 x 0.9 x 1.0 m, lead-lined timber boxes on slate rails with bolted corner straps, each carrying seven 0.1 m square carbon anodes on a top bar and six iron cathode plates between them, liquor at 0.15 m below the rim | wood, dark, iron, Water | on the benches, 1.0-2.0 m, long axis east-west |
| Busbar run and switch cabinet | the current path: cells in series, which is why the busbars step down the row, and the TL3 electrical cue | two copper busbars 0.12 x 0.04 m on porcelain-look insulators stepping cell to cell above the anode bars, flexible copper straps at each cell, and a cast switch cabinet 1.0 x 0.5 x 1.6 m with a knife isolator, fed by black cables on cleats from a cast junction box at 1.3 m | copper, cable_black, iron | over the benches at 2.1-2.4 m; cabinet against the south edge, 0.3-1.9 m |
| Gas hoods and headers | keeps hydrogen and the anode gas apart from the moment they leave the liquor - the whole safety case of an open cell bank | twelve sheet hoods, one cathode and one anode hood per cell, 1.3 x 0.45 m with sloped tops and drip lips, into two 0.25 m headers on opposite sides of the bank, each through a glass-free water seal pot 0.4 m across before it turns north to its port flange at 1.05 m; hood tops painted | blue, iron, port_band, Water | over the cells, hoods 2.0-2.6 m, headers 2.6-3.0 m falling north to the two flanges at 1.05 m |
| Brine feed launder | brings feed in from the west port and drops it into every cell at the same head, which is what keeps the current even | 0.1 m line from the west flange at 1.05 m to a constant-head box 0.6 x 0.5 x 0.6 m on a stand, then an open lead-lined launder 0.2 m wide running the length of both benches with a plug-cock dropper over each cell | iron, dark, Water | west end, head box 1.4-2.0 m; launder along the bench backs at 2.2 m |
| Liquor overflow and settling box | takes the product liquor out low, so the whole bank runs downhill from the feed and nothing needs a pump | a lead-lined overflow trough 0.25 m wide along the east ends of both benches into a settling box 1.0 x 0.8 x 0.9 m with a sludge cock and a baffle, then a 0.1 m outlet falling to the east flange at 0.65 m | dark, iron, Water | east end, trough at 1.7 m falling to the box 0.3-1.2 m |
| Hydrogen vent riser | the tall element: gives hydrogen somewhere to go that is not the cell house | 0.3 m pipe off the cathode header with a water seal at its foot, rising on two brackets to a gauze-screened cowl at 7.0 m with a drip skirt | iron, Lagging | north-west corner, 3.0-7.0 m |
| Instrument board | the two readings a cell house lives by: total current and cell voltage, the second of which tells you which cell is failing | cast-iron board 1.0 x 0.6 m at 1.4 m carrying a brass-cased ammeter, a brass-cased voltmeter on a rotary selector with six numbered positions, and a rack of brass test prods on leads | iron, brass | south-west, facing the south-west camera, 1.1-1.7 m |

**Paths.**
- brine_in (west, 1.05 m liquid) -> Brine feed launder head box -> open launder -> plug-cock droppers -> Cell bank, all by gravity.
- Cell bank cathodes -> cathode hoods -> north-side header -> water seal pot -> hydrogen_out (north, 1.05 m gas). The upper gas tier is used, not 0.45 m, because a wet gas main must fall back to its seal pot; 0.45 m is the retort and condenser flue line and would run uphill from these hoods.
- Cell bank anodes -> anode hoods -> south-side header -> water seal pot -> round the east end -> anode_gas_out (north, 1.05 m gas). The two headers run on opposite sides of the bank and meet nowhere, which is the point.
- Cell bank -> Liquor overflow and settling box -> sludge baffle -> liquor_out (east, 0.65 m liquid). Product leaves lower than the feed arrives, so the bank runs downhill end to end.
- Relief: cathode header -> Hydrogen vent riser -> gauze cowl at 7.0 m.
- Current (no port, electricity is never a visible connection): the switch cabinet on the south edge feeds the Busbar run, which steps cell to cell down the bank. Nothing crosses an edge.

**Paint.** painted: the sloped tops of the twelve gas hoods and the two header runs above them - about 16 % of what the cameras see, all above 2.0 m and the highest solid surface on the module, in the chemistry forest green; plain: benches, catch floor, cells, busbars, launder, settling box, vent riser, cabinet and instrument board stay brick, concrete, timber, lead-dark and iron

**Accents.** cable_black: the feed on cleats from the junction box at 1.3 m into the cast switch cabinet on the south edge - the TL3 cue, and the only sign of the current from outside; copper: the two stepped busbars and the flexible straps at each cell, which are functional conductors, not trim; brass: the ammeter and voltmeter cases and the test prod rack on the instrument board

**Moves.** SelectorSwitch (the pointer steps round its six numbered positions as each cell is read in turn); FeedCocks (a cock handle swings as a cell is trimmed; a shut cock means a cell taken out of service); SealPots (the level rocks with the gas flow, and breaks with a visible surge if a header is over-pressured)

**States.** idle: flat still liquor in every cell, cocks shut, no bubbles, no flow in the overflow trough; running: liquor boiling with fine bubbles in all six cells, a steady stream in the overflow trough, the seal pots rocking and a haze under the hoods; blocked: bubbles still rising but the overflow trough dry and the cells brimming to the rim, one seal pot surging over its lip - the liquor port has nowhere to go and the bank is backing up

**Differs from the rung below.** first rung

**Capital components.** vessel, piping, wire, copper, frame, electrical_components

**Open questions.**
- Brine is not a catalogue good, so brine_in carries new:brine. Should brine be added as a good (with a Separator or Contactor brine-prep step upstream, as the catalogue's chlorine entry implies), or should the cell simply take water plus industrial_salt and prepare its own?
- The same module is the chlor-alkali cell and the copper electrorefining tankhouse, and liquor_out therefore carries alkali or copper depending on recipe. Copper cathodes are plate, not liquid - should copper electrorefining instead have a palletized product port, which would cost a contract_delta, or is a liquid draw an acceptable abstraction?
- Two gas ports on the same north edge, one carrying hydrogen and one chlorine, is the safest reading of the chemistry but spends two of the module's four ports. Would the owner rather have one gas port and a recipe-selected product, at the cost of the visible keep-them-apart story?

## Electrolyser G2 · Membrane cell stack (`electrolyser_g2`)

electrolyser · G2 · TL4 · chemistry · module · footprint 4×3, up to 8.0 m

**Role.** The same four connections as G1 - brine west, hydrogen and anode gas north, liquor east - done in a sealed bipolar filter-press stack instead of an open bank. The membrane keeps the two gases and the two liquors apart inside every element, so the module makes a stronger, cleaner caustic liquor and a chlorine fit to pipe, at a far lower current per unit. It is the rung that turns electrolysis from a tankhouse into a plant.

**Real machine.** A bipolar ion-exchange-membrane chlor-alkali electrolyser of the 1980s onwards: a horizontal press of forty elements on tie rods with a hydraulic closing jack, titanium anode plates and nickel cathodes, disengagement drums over the stack and a brine preheat skid. References: the Asahi Chemical membrane process (from 1975); Ineos Chlor's BiChlor bipolar electrolyser; Ullmann's chlor-alkali chapter, membrane cells; thyssenkrupp Uhde single-element design practice.

**Why it is better than the rung below.** In the open bank the two products are kept apart by geometry, so some chlorine always dissolves back into the catholyte, the caustic comes out weak and has to be boiled up, and current leaks through the shared liquor. A cation membrane passes sodium and blocks everything else: the caustic leaves at strength with no evaporation stage, the chlorine leaves dry enough to pipe, and the cell voltage falls by about a fifth because the gap between the electrodes closes from a hand's width to a membrane's thickness. Visibly the whole process disappears inside a closed press, and what the player sees instead is the pressure that holds it shut.

**Hero.** The membrane stack: a horizontal filter press 3.8 m long, 1.8 m across and 2.0 m tall on a raised frame in the middle of the pad, forty elements showing as a banded ribcage of gaskets between two heavy end platens on four tie rods, with the closing jack at the west end; axis at 2.4 m, top of the platens at 3.4 m.

**Tall element.** The twin disengagement drums and vent stack: two lagged drums 0.9 m across lying above the stack at 4.6 m, and a 0.4 m vent stack with a water-seal pot climbing the north-west corner to 8.0 m.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `brine_in` | [0, 1] | west | in | liquid | 1.05 m | ['new:brine', 'water', 'industrial_salt'] |
| `hydrogen_out` | [1, 0] | north | out | gas | 1.05 m | ['hydrogen'] |
| `anode_gas_out` | [2, 0] | north | out | gas | 1.05 m | ['chlorine', 'oxygen'] |
| `liquor_out` | [3, 1] | east | out | liquid | 0.65 m | ['alkali'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Plinth, bund and drain | carries the press and contains a caustic or brine spill, which is what a bund is for | concrete slab 7.8 x 5.8 x 0.35 m with an epoxy-look surface and a kerbed bund 0.3 m tall around the stack and skids, falling to a sealed sump with a lift-out grating | concrete, iron | whole footprint less a 0.1 m margin, top at 0.35 m |
| Membrane cell stack | the hero: forty sealed elements, each with an anode side, a cathode side and a membrane between them | two cast end platens 1.8 x 2.0 x 0.35 m on four 0.09 m tie rods with visible nuts, forty elements 1.6 x 1.8 x 0.05 m between them showing as a banded stack of frames and gasket lines, a hydraulic closing jack 0.3 m bore with a pressure gauge at the west platen, and four manifold spigots per side; upper platen caps and the top band of the frames painted | blue, iron, MachinePaint, stainless | centre, frame 0.35-1.4 m, stack 1.4-3.4 m, long axis east-west |
| Rectifier cabinet and bus | the current, entirely inboard: a bipolar stack takes one heavy connection at each end and nothing in between | a grey cabinet 2.0 x 1.0 x 2.4 m with louvred panels, an interlock handle and a lagged cooling coil on its back, and two water-cooled bus bars 0.15 m wide in a guarded trunk to the two end platens | cabinet_grey, copper, iron, safety_yellow | south edge, cabinet 0.35-2.75 m; bus trunk to the platens at 2.4 m |
| Disengagement drums | separates each gas from the liquor it came out with, which an open hood did by luck and a drum does by design | two lagged horizontal drums 0.9 m across and 2.6 m long on saddles above the stack, hydrogen side north and chlorine side south, each with a demister pack, a sight-glass bridle, a liquor leg back to the stack and a 0.2 m gas main falling to its port flange at 1.05 m | stainless, Lagging, port_band, blue | over the stack at 4.0-5.0 m, gas mains falling north to the two flanges at 1.05 m |
| Brine feed and preheat skid | brings feed in from the west and puts it into the stack warm and filtered, because a membrane is ruined by hardness and cold | a skid 2.0 x 1.2 m carrying a candle filter 0.4 m across, a small plate exchanger, a flow control valve train of three lagged valves with hand wheels at 1.3 m, and a 0.08 m line from the west flange at 1.05 m up to the anode manifold | stainless, MachinePaint, Lagging | west end, 0.35-2.4 m |
| Caustic draw and cooler | takes the product liquor out low and cool, at a strength G1 could not reach | a 0.08 m line off the cathode manifold through a lagged shell-and-tube cooler 0.35 m across and 1.6 m long, a sample cock with a drip funnel at 1.2 m, and a fall to the east flange at 0.65 m | stainless, Lagging, MachinePaint | east end, 0.65-2.2 m |
| Vent stack and seal pot | the tall element and the relief: both drums vent through one stack with a water seal at its foot | 0.4 m stack with a 0.6 m water-seal pot at its base, rising on brackets up the north-west corner to a weather hood at 8.0 m, with a drain to the bund | stainless, iron, Water | north-west corner, seal pot 0.35-1.1 m, stack to 8.0 m |
| Access deck, stair and stack light | reach to the drums, the sight glasses and the closing jack gauge, and the one lamp that reads at distance | open-grid deck 4.2 x 1.0 m at 3.6 m with a safety-yellow handrail and toe plate, a straight stair from the south-west corner, an eye-wash stand at the stair foot, and a three-lamp stack light on a 1.2 m post at the deck end | iron, safety_yellow, beacon_green, beacon_amber, beacon_red | along the south flank, deck at 3.6 m, stair at the south-west; rails kept 1.6 m clear of the north gas flanges and the east liquor flange |

**Paths.**
- brine_in (west, 1.05 m liquid) -> Brine feed and preheat skid candle filter -> plate exchanger -> valve train -> anode manifold -> Membrane cell stack. Same tile, class and height as G1, so the rung is a drop-in.
- Membrane cell stack cathode side -> north Disengagement drum -> demister -> gas main -> hydrogen_out (north, 1.05 m); the drum's liquor leg returns to the stack.
- Membrane cell stack anode side -> south Disengagement drum -> demister -> gas main over the stack -> anode_gas_out (north, 1.05 m). The two drums never share a line, which is the membrane's promise made visible.
- Membrane cell stack cathode manifold -> Caustic draw and cooler -> sample cock -> liquor_out (east, 0.65 m liquid).
- Relief: both Disengagement drums -> Vent stack and seal pot -> weather hood at 8.0 m.
- Current (no port): the Rectifier cabinet and bus on the south edge feeds the two end platens; a bipolar stack needs no connection between them. Nothing crosses an edge.

**Paint.** painted: the upper platen caps and the top band of the element frames, and the upper shells of both disengagement drums - about 17 % of what the cameras see, all above 3.0 m, in the chemistry forest green; plain: plinth, bund, frame, tie rods, skids, cooler, cabinet, vent stack, deck and stair stay concrete, stainless and machine grey

**Accents.** safety_yellow: the deck handrail, toe plate and stair stringer, and the guarded trunk over the water-cooled bus bars - all 1.6 m clear of the port mouths; copper: the two water-cooled bus bars from the cabinet to the end platens, the only conductors on show; beacon_green / beacon_amber / beacon_red: the three-lamp stack light on the deck post

**Moves.** ClosingJack (the ram and its gauge needle creep out as the press is tightened, and the gasket lines close up along the whole stack); DrumLevels (the two levels ride and settle with the gas and liquor flow, and are the module's clearest running cue); SealPot (rocks with drum pressure and surges over its lip when a gas port backs up)

**States.** idle: jack at rest, drum levels flat, nothing at the sample cock, no wisp at the vent hood, green lamp lit; running: both drum levels riding, a steady drip at the sample cock's drip funnel, a faint shimmer off the cooler, the closing jack gauge steady and the green lamp lit; blocked: drum levels hard over and the seal pot surging over its lip, the sample cock dry, the vent hood wisping at 8.0 m and the red lamp lit

**Differs from the rung below.** hero scale and silhouette invert: six open cells 2.0 m tall spread over two benches become one closed horizontal press 3.8 m long and 3.4 m tall in the middle of the pad, and the process is no longer visible anywhere except in two sight glasses; material era moves from TL3 timber, lead lining, slate and open liquor to TL4 stainless, lagged drums, a machine-grey skid, a grey rectifier cabinet and safety-yellow rails, with the whole plant bunded; accent count falls from three to three but changes character: the brass instrument board and the stepped busbar run are gone, replaced by two heavy water-cooled bus bars, yellow rails and a stack light, and the tall element grows from a 7.0 m gauze cowl to an 8.0 m sealed vent stack

**Capital components.** vessel, piping, frame, electrical_components, transformer, titanium

**Open questions.**
- Membranes are consumables with a life of a few years and are the reason a membrane plant costs more to run than a diaphragm one. Should the rung consume a good on a cycle - filter_media is the closest catalogue entry, or a new membrane good - or is a one-time capital cost enough?
- G2 makes caustic at strength where G1 needs an evaporation stage. If the recipe system cannot express that, the rung's main advantage is invisible: should G1's alkali output be downgraded a grade instead, so the difference shows in the goods?
- The stack is drawn as bipolar, which is why only the two end platens are connected. If the owner would rather the player see a row of separate cells with a busbar per cell (a monopolar plant, and a clearer picture of what electrolysis is), the hero would have to be re-shaped.

## Electrolyser G3 · Molten-salt smelting cell (`electrolyser_g3`)

electrolyser · G3 · TL5 · chemistry · module · footprint 4×3, up to 9.5 m

**Role.** A pot-line cell: no water anywhere. Alumina or a dry chloride salt is fed by chute through a crust into a bath of molten salt held at 960 C by the current itself, carbon anodes are consumed into the off-gas, and molten metal is tapped east at 0.8 m. It is the only route in the game to primary aluminium, magnesium, lithium and sodium metal, and it is the single largest electrical load a settlement will ever build.

**Real machine.** A modern prebake Hall-Heroult reduction pot: a steel shell in a cradle with a carbon cathode lining, a stepped anode superstructure on hydraulic jacks, point feeders with crust breakers, a sealed fume hood to a treatment duct and a tapping siphon. References: prebake pot-line practice at Alcoa, Pechiney and Hydro (1990s-2010s); Grjotheim & Kvande, 'Introduction to Aluminium Electrolysis'; the Downs cell for sodium and magnesium chloride, which is the same machine for a different salt.

**Why it is better than the rung below.** An aqueous cell can only reach metals that will plate out of water, which is why G1 and G2 stop at copper. Running the salt molten removes water from the problem entirely and lets the current reduce the metals that would otherwise just make hydrogen - but it costs a bath at 960 C that the current itself must keep hot, which is why a pot line is measured in megawatt-hours per tonne rather than kilowatt-hours. Against G2 it is not more efficient and does not pretend to be: it opens a family of metals nothing else reaches, and the model should read as a machine built to take punishment rather than a clean plant.

**Hero.** The pot shell: a steel box 5.2 x 2.2 m and 1.3 m deep in a cast cradle across the middle of the pad, carbon-lined, with a crusted bath glowing through the feed holes and a red-hot side ledge showing at the tap end; rim at 2.4 m.

**Tall element.** The anode beam gantry and fume riser: a stepped gantry on two columns carrying the anode beam and its jacks at 5.6 m, and a 0.9 m lagged fume riser climbing beside it to the duct crown at 9.5 m.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `feed_in` | [0, 1] | west | in | bulk | 1.3 m | ['new:alumina', 'industrial_salt', 'lithium_salt', 'mineral_salts'] |
| `offgas_out` | [2, 0] | north | out | exhaust | 3.2 m | ['carbon_dioxide', 'fluorine'] |
| `molten_out` | [3, 1] | east | out | molten_steel | 0.8 m | ['aluminium', 'magnesium', 'lithium', 'sodium_metal'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Raft and pot cradle | carries a very heavy, very hot box and lets it grow in every direction as it heats | concrete raft 7.8 x 5.8 x 0.7 m with a kerbed spill channel at the east end, and a cast steel cradle of six curved bearers on graphite sliding plates with visible jacking pads | concrete, DurableAlloy_Base, refractory | whole footprint, raft to 0.7 m, cradle 0.7-1.1 m |
| Pot shell and carbon lining | the hero: the bath, its lining and the frozen ledge that protects it - the whole trick of a reduction cell | welded steel box 5.2 x 2.2 x 1.3 m on external stiffener ribs, lined with rammed carbon blocks and a refractory backing, collector bars leaving the long sides, a crust of solidified salt across the top with four feed holes and a tap hole with a spout block at the east end | DurableAlloy_Hot, refractory, ember, blue | centre, 1.1-2.4 m, long axis east-west |
| Anode superstructure | holds twenty carbon anodes a fixed gap above the metal and lowers them as they burn away | two columns at 0.25 m square carrying a stepped gantry and an anode beam 5.0 m long at 4.4 m, twenty anode rods 0.12 m square on clamps hanging to 2.6 m, four hydraulic jacks of 0.5 m travel on the beam, and a guarded alloy bus ring feeding the clamps | DurableAlloy_Fittings, stainless, safety_yellow, ember | over the pot, columns 1.1-5.6 m, beam at 4.4 m, rods 2.6-4.4 m |
| Point feeders and crust breakers | the feed side: four feeders punch the crust and drop a measured dose, which is how a modern pot is fed | a receiving hopper 1.2 m cube at the west end taking the 1.3 m chute, a fluidised conveying trough along the gantry, and four feeder units each with a 0.35 m dosing cylinder, a 0.09 m breaker chisel on a short ram and a dust shroud through the hood | stainless, CasingGrey, robot_orange | west end hopper 0.7-2.6 m; trough at 3.2 m; feeders through the hood at 2.4-3.4 m |
| Fume hood, duct and riser | seals the pot and takes the anode gas away; the tall element and the reason the module does not fill the compound with fume | a hood of thirty removable alloy panels over the whole pot with two hinged tending doors, a 0.9 m lagged collection duct along the north side, and a riser to the exhaust flange at 3.2 m on the north edge with a crown and weather hood at 9.5 m; hood upper panels painted | blue, stainless, Lagging, port_band | over the pot 2.4-3.4 m; duct along the north side; riser to 9.5 m |
| Tap siphon and launder | draws molten metal from under the bath and pours it east at the standard launder height | a refractory siphon tube 0.2 m across on a swinging arm through the tap hole, into a lined launder 0.4 m wide falling from 1.4 m to a spout lip at 0.8 m on the east centre tile, with a splash shield and a skim gate | refractory, DurableAlloy_Hot, ember | east end, 0.8-2.4 m |
| Rectifier cabinet and bus ring | the current, inboard: the heaviest single connection in the game, and a pot line's whole character | a light cabinet 2.2 x 1.0 x 2.4 m with louvred panels, an interlock handle and an LED status strip, and an alloy bus ring of two 0.3 m bars running round the pot from the collector bars up to the anode beam, on insulating pedestals, in a guarded trunk | CasingGrey, DurableAlloy_Fittings, led_teal, safety_yellow | south edge cabinet 0.7-3.1 m; bus ring round the pot at 1.6-4.4 m |
| Tending deck, stair and rails | reach to the tending doors, the anode clamps and the tap end | open-grid deck 6.0 x 1.2 m at 2.2 m along the south flank with a safety-yellow handrail and toe plate, a straight stair at the south-west, and a heat shield panel between the deck and the pot rim | stainless, safety_yellow, Lagging | south flank, deck at 2.2 m; rails kept 1.6 m clear of the east tap spout |
| Instrument strip and stack light | bath temperature, anode-cathode voltage and feed dose, read at a glance and at distance | a 2.4 m post carrying a slim indicator strip with three scale plates and a teal backlight, an orange-handled feeder isolator, and a three-lamp stack light at the head | CasingGrey, led_teal, robot_orange, beacon_green, beacon_amber, beacon_red | south-west corner, 0.7-3.1 m, facing the south-west camera |

**Paths.**
- feed_in (west, 1.3 m bulk chute) -> receiving hopper -> fluidised trough along the gantry -> four Point feeders and crust breakers -> chisel punches the crust -> Pot shell and carbon lining. The upper bulk tier is used because the dose is delivered over the pot, not at ground level.
- Pot shell and carbon lining -> anode gas under the crust -> Fume hood, duct and riser -> offgas_out (north, 3.2 m exhaust). Docks the Exhaust Tower or Exhaust Chimneys at the standard exhaust tier.
- Pot shell and carbon lining -> Tap siphon and launder -> skim gate -> molten_out (east, 0.8 m launder). Docks a Casting Mould or Cooling module on the east.
- Current (no port): the Rectifier cabinet and bus ring on the south edge feeds the collector bars at the pot's long sides and returns up to the anode beam. Nothing crosses an edge.

**Paint.** painted: the upper panels of the fume hood and the crown band of the riser, plus a band along the pot shell's upper stiffeners - about 15 % of what the cameras see, most of it above 3.0 m, in the chemistry forest green; plain: raft, cradle, shell below the band, anode superstructure, feeders, launder, bus ring, cabinet, deck and instrument post stay concrete, alloy, stainless and light casing grey

**Accents.** led_teal: the backlit indicator strip on the instrument post and the status strips on the rectifier cabinet - the TL5 cue, and what the module reads as at night; robot_orange: the four crust-breaker rams and dosing cylinders, and the feeder isolator handle - the parts that move on their own, marked as such; safety_yellow: the tending deck handrail, toe plate and stair stringer, and the guarded trunk over the bus ring, all 1.6 m clear of the tap spout; beacon_green / beacon_amber / beacon_red: the three-lamp stack light on the instrument post

**Moves.** CrustBreakers (a chisel punches down through the crust and withdraws, one feeder at a time on a rolling cycle, each punch followed by a dose and a puff of dust); AnodeBeam (the whole beam creeps down a few millimetres at a time through its 0.5 m travel as the anodes burn away, and is reset when they are changed); TapSiphon (swings the siphon tube into the tap hole and back out, and the launder runs bright while it is in)

**States.** idle: crust unbroken and dull, breakers parked up, siphon swung out, launder dark, green lamp lit and the LED strips low; running: breakers punching in rotation with dust puffs, a hard glow through every feed hole and along the pot's side ledge, shimmer over the hood and riser, the anode beam creeping and the launder bright while tapping; blocked: crust unbroken and cooling to dull grey, breakers parked, the siphon swung out over a cold launder and the red lamp lit - with nowhere to tap, the pot is being held and will freeze

**Differs from the rung below.** the working fluid changes from water to molten salt, so everything visible changes with it: a closed stainless press on a bunded floor becomes an open glowing box in a cradle under a hooded gantry, with ember glow and heat shimmer where G2 had sight glasses; material era moves from TL4 stainless, lagged drums and a grey cabinet to TL5 alloy and light casings with teal LED strips and orange robot-handled feeders and breakers; hero scale grows by about half again - a 3.8 m press 3.4 m tall becomes a 5.2 m pot under a gantry topping 5.6 m - and the tall element rises from an 8.0 m vent stack to a 9.5 m fume riser

**Capital components.** vessel, frame, carbon, transformer, piping, electrical_components, hydraulic_equipment

**Open questions.**
- G3 shares no port class with the two rungs below it, which is as far from a drop-in as a ladder can go. Should the molten-salt cell be its own ladder (a Smelting Cell, G1 Downs chloride cell / G2 prebake pot) with Electrolyser topping out at the membrane rung? The ladder rule says keep it here, so this brief does, but it is the owner's call.
- Alumina is not a catalogue good, so feed_in carries new:alumina. Should alumina be added (with a Bayer-style digestion route upstream), or should the pot take hematite or industrial_salt and the alumina step be folded into the recipe?
- molten_out uses the molten_steel class because it is the only launder class in the kit, but nothing tapped here is steel. Renaming the class molten_metal would cost nothing in geometry and would stop every non-ferrous brief in the batch having to explain itself.
- The off-gas carries fluorine, which in a real pot line is scrubbed and returned rather than vented. Should the module demand a Contactor or Particulate Filter downstream before it may run, or is venting through the standard exhaust tier acceptable at this stage?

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
| Roller mill and classifier | the hero: grinds and sizes in one machine, returning oversize to the table so the band is narrow | 1.8 m machine body with three spring-loaded rollers on a rotating table, a bolted inspection door with a viewing bezel, a domed dynamic classifier cone 1.4 m across above it with a variable-speed rotor, and a 75 kW flanged motor and bevel gearbox under the base with a yellow-guarded coupling | blue, iron, MachinePaint, safety_yellow | centre, body 1.2-3.4 m, classifier 3.4-4.6 m |
| Sweep heater and duct | dries the charge on the way through, which is what makes the product storable and injectable | a 0.5 m lagged duct loop from the mill body up to the classifier and back, with a finned electric heater block 0.6 m long, a damper with a position indicator and a temperature pocket | iron, Lagging, MachinePaint | east flank of the mill, 1.4-4.2 m |
| Product silo | holds the finished powder and weighs it, so the module can report what it has | a welded silo 2.0 m across and 2.8 m tall with a 60 degree cone, three load-cell feet, four fluidising pads on the cone with their air lines, a painted top band and an inerting nozzle | blue, iron, MachinePaint | south-east, 1.0-4.4 m |
| Vent filter housing | the tall element: every vent in the plant ends here, which is why nothing is lost as dust | 1.2 m square candle-filter box with sixteen elements, a hinged access lid, a reverse-jet air receiver 0.5 m across on top and a small extract fan, on four legs over the silo with a dust return leg back into the cone; crown at 8.2 m | iron, MachinePaint, Lagging | over the product silo, 4.4-8.2 m |
| Dense-phase transmitter | pushes plugs of dry powder down one line at low velocity instead of blowing it in an air stream | a pressure vessel 0.7 m across and 1.1 m tall under the silo cone with a 0.25 m dome valve, a vent valve, a pressure gauge at 1.3 m and a two-valve air train from the nitrogen panel | iron, MachinePaint, AirBand | under the silo cone, 0.4-1.6 m |
| Injection line and chute | carries the powder to the south port at the carbon tier, in the same place as G1's chute | a 0.08 m line with two long-radius bends and a wear-back at each, rising to a 0.5 m surge pot, then a short covered chute falling to the carbon chute mouth at 1.2 m on the south centre tile with a lip and a port pad | iron, MachinePaint, port_band | from the transmitter south, line 0.9-2.0 m, chute mouth at 1.2 m |
| Nitrogen panel and instrument post | keeps an inert blanket on a plant full of dry carbon dust, and shows the two things an operator would check | a rack of two 0.25 m bottles with a two-stage regulator panel, a relief valve and lines to the silo and transmitter, and beside it a 2.2 m post with a weigh readout plate, a mill-load indicator and a three-lamp stack light at the head | iron, cabinet_grey, safety_yellow, beacon_green, beacon_amber, beacon_red | west edge, panel 0.4-2.0 m, post 0.4-2.2 m, facing the south-west camera |

**Paths.**
- supply (north, 0.8 m bulk chute) -> Raw bin and rotary feeder -> mill table. Same tile, class and height as the installed Carbon Source, so a Dry Storage or Crusher already docked on the north meets it unchanged.
- Roller mill and classifier: table and rollers grind, the Sweep heater and duct carries and dries, the classifier returns oversize to the table and passes fines on -> Product silo.
- Product silo -> fluidising pads -> Dense-phase transmitter -> dome valve -> Injection line and chute -> carbon (south centre tile, 1.2 m chute mouth). Same tile, class and height as the installed Carbon Source, so a Process Chamber, Injection Lance or Furnace G2 docked on the south is unaffected.
- Dust: every vent from the raw bin, mill, silo and transmitter joins at the Vent filter housing, and the recovered dust returns down the leg into the silo cone - nothing leaves the module as dust.
- Inerting: the Nitrogen panel and instrument post feeds the silo nozzle and the transmitter air train, so the whole powder side runs under blanket.

**Paint.** painted: the classifier cone and dome on the Roller mill and classifier, and the top band and roof plate of the Product silo - about 16 % of what the cameras see, all above 2.8 m, in the metallurgy muted blue; plain: plinth, mill body, raw bin, sweep duct, transmitter, injection line, filter housing legs, nitrogen panel and instrument post stay machine grey and dark iron

**Accents.** safety_yellow: the guard over the mill motor coupling and the rotary feeder drive guard, and a hazard band on the transmitter's dome valve - all 1.5 m clear of the north and south chute mouths; AirBand: pipe colour bands on the transmitter's two-valve air train, the only compressed-gas lines on the module; beacon_green / beacon_amber / beacon_red: the three-lamp stack light on the instrument post

**Moves.** MillTable (the table turns steadily and the three rollers ride on their springs; the coupling under the base spins with it); ClassifierRotor (spins fast and changes speed when the product size is trimmed); DomeValve (swings shut, the vessel pressurises, then the valve opens and the line surges - a slow, repeating cycle rather than a steady flow); ReverseJet (fires in sequence with a visible shudder of the housing and a puff down the dust return leg)

**States.** idle: table and rotor still, dome valve open, no shudder at the filter housing, green lamp lit; running: mill coupling and classifier rotor turning, a faint haze inside the inspection bezel, the dome valve cycling every few seconds, the filter housing shuddering as the jets fire and the weigh readout climbing; blocked: mill stopped and the raw bin brimming at its poke door, the dome valve held shut with the transmitter pressure gauge hard over and the red lamp lit - the south chute has nowhere to send the powder

**Differs from the rung below.** hero scale and silhouette change: an open crushing floor with a barrow and a hand-raked heap becomes a closed 1.8 m roller mill under a classifier cone with a silo beside it, and the tall element goes from nothing to an 8.2 m filter housing; material era moves from a brick and dark-iron shed with a hand crusher to TL4 painted steel, machine-grey drives, lagged ducting, a bottle rack and safety-yellow guards; the module loses its worker: G1 needs one (and runs 25 % faster with two) where G2 shows a rotary feeder, a dome valve and a reverse-jet filter doing the same work, with a stack light instead of a person as the state cue

**Capital components.** motor, frame, vessel, piping, moving_parts, filter_media, electrical_components

**Open questions.**
- The catalogue grades Pure Carbon G1 to G4 while the goods list has one ungraded carbon. Should this module's output declare a grade (so needle coke in gives graphite-grade powder out and charcoal gives G1), or does the recipe alone decide and the module stay grade-blind?
- Dry carbon dust under nitrogen is a real explosion case, and the module shows the blanket and the relief valve. If the game has no such hazard, the bottle rack is decoration and could be cut - is the inerting worth its parts?
- G1 needs a worker and G2 needs none, which is the labour curve going straight to zero one grade early. Should G2 still want one operator, with the drop to zero saved for a later rung?
