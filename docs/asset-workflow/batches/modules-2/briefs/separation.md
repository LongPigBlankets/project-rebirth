# Component briefs: separation

Rendered from `separation.json` by `tools/component_briefs.py render`. Edit the JSON, not this file.

## Condenser G2 · Electric condenser (`condenser_g2`)

condenser · G2 · TL4 · chemistry · module · footprint 3×3, up to 6.8 m

**Role.** Drops the dew point of a vapour stream below ambient with its own refrigeration skid, so fractions the G1 rack cannot catch fall out as liquid. Sits east of a Retort or under a Column overhead: raw gas comes in on the west and leaves on the east to a Contactor, chilled coolant circulates from the Coolant Valve on the south, and the condensate (tar, ammonia liquor, light oils) leaves on the north, opposite the coolant it came from and clear of the valve's body. Completes the gas works and refinery overhead at subambient water/brine temperatures. Cryogenic air separation requires a separate cold-box design.

**Real machine.** A 1960s single-stage ammonia refrigeration plant condensing a gas main: a horizontal shell-and-tube exchanger on saddles with a floating head and a chilled secondary circuit, fed by a reciprocating compressor skid with oil separator, liquid receiver and air-cooled refrigerant condenser. References: Alfa Laval shell-and-tube water-cooled condensers (the reference in the owner's own condenser note); Vilter and York single-stage ammonia compressors, 1950-1975; ASHRAE Refrigeration Handbook, chapters on condensers, expansion valves and liquid receivers.

**Why it is better than the rung below.** G1 is an open serpentine rack that can only reach the temperature of whatever coolant the valve sends it, so it catches what condenses above ambient: tar, and water-borne liquor when the coolant is cold water. G2 makes its own cold. A compressor lifts heat out of the coolant loop, the coolant leaves the chiller below ambient and the tube bundle holds the vapour there long enough for the light ends to drop as well, which is the difference between venting light oil with the fuel gas and selling it. The same refrigeration also lets the module condense at a steadier temperature on a hot day, so yield stops following the weather.

**Hero.** A horizontal shell-and-tube condenser 1.25 m in diameter and 4.4 m long lying east-west across the middle of the pad on two saddles, its top half painted and its lower half bare steel, bolted bonnet at the west end and a domed floating-head cover at the east, centreline at 2.4 m.

**Tall element.** The refrigerant receiver and its air-cooled condenser: a 0.9 m horizontal receiver on a steel stand with a fan deck above it, the fan guard ring at 6.5 m on the north-east corner, the relief discharge pipe running up beside it.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `gas_in` | [0, 1] | west | in | gas | 0.45 m | ['coal_gas', 'air_gas'] |
| `coolant_in` | [1, 2] | south | in | liquid | 0.65 m | ['water', 'new:brine'] |
| `gas_out` | [2, 1] | east | out | gas | 0.45 m | ['coal_gas', 'nitrogen', 'hydrogen'] |
| `condensate_out` | [0, 0] | north | out | liquid | 0.65 m | ['tar', 'ammonia_liquor', 'light_oil'] |
| `electricity_in` | [1, 0] | north | in | electricity | 1.05 m | [] |

**Slot form.** A 2.4 m section with a full-height cooling jacket in two half-shells, bellows-jointed jacket nozzles low on the west face and high on the east so the coolant runs counter to the vapour, a lagged band across the top third, a 0.25 m condensate seal-leg pipe running down the outside of the sections below it to the chassis base, a sight glass beside the manway and a frost-white patch on the jacket when the refrigeration is running.

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Plinth, bund and saddles | carries the shell and the skid, lets the shell expand, and keeps any oil or tar spill inside the module | concrete slab 5.6 x 5.6 x 0.3 m with a 0.15 m kerb around the south half, a fall to a grated sump at the south-west corner that is baled out by hand into the condensate pot, and two plate saddles 1.5 m tall and 1.4 m wide on the slab, the west one bolted through and the east one on a slotted bearing plate with a greased wear strip | concrete, iron | whole footprint less a 0.2 m margin; saddles under the shell at 1.0 m and 3.6 m from its west end, 0.3-1.8 m |
| Condenser shell | the hero: cools the vapour against chilled coolant in the tubes so the heavy ends run down the shell wall | welded steel shell 1.25 m diameter x 4.4 m with a 0.3 m vapour nozzle on top at the west third, a 0.2 m liquid nozzle at the bottom west end over the condensate pot, and a girth flange for the floating head; upper half above the horizontal seam painted, lower half plain | blue, iron | centre, long axis east-west, centreline 2.4 m, shell 1.8-3.0 m |
| Tube bundle and bonnets | carries the chilled coolant through the vapour in two passes; the floating head lets the bundle grow when the shell is warm | bolted bonnet 1.25 m diameter at the west end carrying both 0.15 m coolant nozzles, one above the other, with a cast pass partition across the bonnet between them and a drain plug below; a domed floating-head cover at the east end with no nozzle on it, free to travel on the girth flange; copper-nickel tube ends showing at the tube sheet when the west bonnet is drawn | stainless, copper | both ends of the shell, 1.8-3.0 m; both nozzles on the west bonnet at 2.1 m and 2.7 m |
| Vapour inlet riser | brings raw gas up from the west port to the shell nozzle and keeps the line lagged so nothing condenses in the pipe | 0.3 m flanged pipe rising from 0.45 m to 3.2 m with a lagged jacket, a thermometer pocket and a full-bore isolating valve with a handwheel at 1.3 m | iron, Lagging | west edge, 0.5 m inside the west face, then east over the shell top |
| Gas outlet and mist catcher | takes the gas that stays gas on east, with a knitted-mesh pad so no droplets travel with it | 0.3 m nozzle on the shell top at the east third into a 0.6 m vertical pot 1.2 m tall holding a mesh pad, then a downcomer on the east side to a flange at 0.45 m with a drain back to the condensate pot | iron | east side, pot at 3.2-4.4 m, downcomer to the east edge |
| Condensate pot | collects the liquid from the shell and holds a seal so gas cannot follow it out | 0.7 m diameter pot 1.4 m tall under the shell's west liquid nozzle, with a 0.2 m inlet, a level glass in a guard, and a 0.15 m outlet with a seal leg and a hand valve at 1.1 m running north to the port flange at 0.65 m | iron | north-west corner under the platform, inside the bund, 0.4-1.8 m |
| Refrigeration skid | makes the cold: a reciprocating compressor and its motor on one bedplate with an oil separator | bedplate 2.4 x 1.2 m carrying a four-cylinder compressor 1.1 m tall, a ribbed 0.6 m motor, a coupling under a yellow mesh guard, a 0.4 m oil separator, suction and discharge pipes with colour bands, and a black cable on cleats to a grey control box 0.4 x 0.6 m bolted to the north leg of the receiver stand at 1.3 m | iron, safety_yellow, cable_black, cabinet_grey, AirBand | north-east quarter, bedplate 0.3-1.6 m, cable up the receiver stand leg to the box |
| Receiver and air-cooled refrigerant condenser | rejects the heat the compressor lifted, and stores liquid refrigerant for the chiller | 0.9 m horizontal receiver 2.2 m long on a steel stand at 3.4 m with a level glass, two stop valves, a purge point with a small valve at the top of the shell and a spring relief valve whose discharge pipe is carried up clear of the deck and turned over at 5.6 m; a finned coil block 2.0 x 1.4 m above it, and a 1.2 m fan in a ring guard at 6.5 m with its painted cowl | iron, blue, safety_yellow | north-east corner, stand 0-3.4 m, coil and fan 4.6-6.5 m; the grey control box bolts to the north stand leg at 1.3 m |
| Coolant chiller and pump | boils refrigerant against the coolant loop and pushes the chilled coolant through the tube bundle and back to the south port; carries the expansion valve the refrigerant circuit throttles through | 0.6 m diameter chiller shell 2.4 m long lagged to 0.75 m on low stools, a hand-expansion valve with a float pilot and a handwheel at 1.2 m on the liquid line at the chiller inlet with its bulb line clipped to the suction, a close-coupled 0.4 m pump with a guarded coupling, a basket strainer with a swing-bolt cover, and flow and return pipes with colour bands to the south coolant port at 0.65 m | iron, Lagging, AirBand | south-east quarter, chiller 0.6-1.4 m, pump at 0.4 m, expansion valve handwheel at 1.2 m |
| Platform, stair and instrument stand | reach to the floating head bolts, the mesh pad lid, the receiver valves and the relief bonnet, and the numbers an operator walks up to: suction and discharge pressure, coolant temperature and the state lamp | open-grid platform 3.2 x 0.9 m at 3.2 m on four legs with a yellow handrail and kick plate and a fixed service ladder with 0.28 m rung pitch, landing handholds and a self-closing gate; the original seven-tread stair cannot safely rise 3.2 m within this footprint; at its foot a 1.8 m post with a grey instrument plate 0.7 x 0.6 m at 1.4 m carrying four gauges and two dial thermometers, and a two-tier stack light at 2.3 m | iron, safety_yellow, cabinet_grey, beacon_green, beacon_red | platform on the north side of the shell, stair rising west to east; instrument post at the south-west, facing the south-west camera, no rail within 1 m of any port |

**Paths.**
- gas_in (west, 0.45 m) -> Vapour inlet riser -> top nozzle -> Condenser shell -> Gas outlet and mist catcher -> east downcomer -> gas_out (east, 0.45 m). Docks a Retort G2 gas_out (east, 0.45 m) or a Particulate Filter gas_out on the west, and a Contactor gas_in on the east, in one straight line.
- Condenser shell (bottom west nozzle) -> Condensate pot -> seal leg -> condensate_out (north, 0.65 m). The mist catcher drain returns to the same pot. The north edge keeps the condensate clear of the Coolant Valve's 3x3 body, which covers the whole south-adjacent strip.
- coolant_in (south, 0.65 m, one dock standing for the feed and return pair to the Coolant Valve) -> basket strainer -> Coolant chiller and pump -> both nozzles on the west bonnet of Tube bundle and bonnets, two passes through the bundle and back to the west bonnet across its pass partition (the east floating head is blind) -> return leg -> coolant_in.
- Refrigeration skid (compressor and oil separator) -> Receiver and air-cooled refrigerant condenser -> liquid line -> hand-expansion valve on the Coolant chiller and pump -> chiller (evaporating side) -> suction back to the skid. A closed circuit inside the module with no port of its own; the receiver carries the relief and the purge point.

**Paint.** painted: the upper half of the condenser shell above its horizontal seam and the fan cowl on the receiver stack: the two things every camera sees first, about a sixth of the visible surface; plain: saddles, bund, skid bedplate, chiller, pots, pipework and platform stay bare steel and concrete

**Accents.** safety_yellow: the compressor coupling guard, the fan ring guard and the platform handrail, all more than a metre from any port; cable_black: the motor cable on cleats from the skid up the north leg of the receiver stand to the grey control box; AirBand: colour bands on the refrigerant suction and discharge pipes and on the coolant flow and return; beacon_green and beacon_red: the two-tier stack light on the instrument stand

**Moves.** Compressor (flywheel and coupling turn steadily; the unloader arms on the heads step in and out as the coolant reaches temperature); CondenserFan (1.2 m fan turns and stops with the compressor); CoolantPump (coupling spins whenever the module is fed; it runs on after the compressor stops)

**States.** idle: fan and flywheel still, no frost, level glass in the condensate pot low, green lamp dark; running: flywheel and fan turning, a white frost line along the suction pipe and the chiller lagging, condensate visibly dripping at the pot's level glass, green lamp lit; blocked: flywheel and fan stopped, the condensate pot level glass full to the top, a bead of liquid standing in the outlet seal leg and the red lamp lit

**Differs from the rung below.** hero changes from an open serpentine pipe rack about 3.5 m tall to a closed 1.25 m shell-and-tube vessel with a compressor skid beside it, height 3.5 m to 6.8 m; material era moves from bare satin steel and grey frame (no paint, no accents) to painted steel with stainless bonnets, yellow guards, pipe colour bands and a stack light; accent count goes from none to four, and the module gains three articulated groups; operation, thermal logic and state animation require separate validation

**Capital components.** vessel, compressor, motor, piping, frame

**Open questions.**
- Should the two added ports be back-fitted to Condenser G1 so the ladder keeps a clean drop-in contract, or does G1 stay a dead end that must be replaced before a gas works can run? Back-fitting is the cheaper story and costs G1 nothing visually.
- The design doc sets the condenser's grade by the coolant good, not the module (air, water, brine, refrigerant, liquid nitrogen). coolant_in now lists water plus new:brine, new:refrigerant and new:liquid_nitrogen, none of which the catalogue has; an air-cooled setting has no coolant connection at all. Add the three goods, or make the coolant good a setting on the Coolant Valve and let this port stay generic water?
- This brief builds the refrigerant rung. A liquid-nitrogen cold box is a different machine: a lagged cold box with vacuum-jacketed lines, not a shell on saddles. Is that G3, or a coolant setting on this same model?
- One logical liquid port stands for the coolant feed and return pair (the owner's ruling in docs/condenser-coolant-modules.md). If a later chilled-water network has to meter the return separately, feed and return become two inlets of one class and bank into a pipe area on the south edge, and the Coolant Valve needs the matching area.

## Condenser G3 · Cryogenic condenser (`condenser_g3`)

condenser · G3 · TL5 · chemistry · module · footprint 3×3, up to 6.8 m

**Role.** Pinnacle condenser: selectable warm-service condensation or cryogenic liquefaction on purified dry feed. Retains G2 external interfaces. Other modules provide feed compression, purification and fractionation; this is not an entire air-separation plant.

**Real machine.** Packaged oil-free reverse Turbo-Brayton refrigerator feeding an insulated recuperative cold box and separate vacuum-jacketed phase separator, with a service exchanger for warmer duties. Manufacturer references: Air Liquide Turbo-Brayton cryogenic systems; Chart brazed-aluminium heat exchangers and vacuum-insulated piping. Compact game arrangement, not a vendor capacity claim.

**Why it is better than the rung below.** Recovers cold from the returning gas, controls the cold end automatically, and suppresses heat leaks with vacuum jackets. The warm-service branch preserves lower-temperature process duties without sending dirty wet gas into a narrow cryogenic core. Recipe-defined feed preparation and heat-rejection water remain necessary; electricity does not create free cooling.

**Hero.** Twin tall vacuum-jacketed vessels: a 2.2 m diameter cold box with barrel Y 1.1–6.1 m and a 1.3 m diameter phase separator with barrel Y 1.3–6.2 m. Dished heads, upper vapour bridge and mid-level transfer bridge form a broad upper silhouette. Satin shells, green waist bands and polished connections; low front service exchanger.

**Tall element.** Primary cold box and lifting lugs reach 6.745 m; separator head about 6.493 m. Both main bodies, not the relief pipe, occupy the upper silhouette. Existing 6.8 m envelope retained.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `gas_in` | [0, 1] | west | in | gas | 0.45 m | ['coal_gas', 'air_gas'] |
| `coolant_in` | [1, 2] | south | in | liquid | 0.65 m | ['water', 'new:brine'] |
| `gas_out` | [2, 1] | east | out | gas | 0.45 m | ['coal_gas', 'nitrogen', 'hydrogen'] |
| `condensate_out` | [0, 0] | north | out | liquid | 0.65 m | ['tar', 'ammonia_liquor', 'light_oil'] |
| `electricity_in` | [1, 0] | north | in | electricity | 1.05 m | [] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Shared foundation and support skirts | Carries pressure/vacuum equipment and the service skid | 5.6×5.6×0.3 m common concrete slab, bolted base rings and open skirt supports; curved saddles under the horizontal exchanger | concrete, iron | within G2 footprint; datum unchanged |
| Vacuum cold box | Contains recuperator, cold-end exchanger and expander; keeps process and closed refrigerant circuits separate | Dished cylindrical jacket with segmented shell, removable warm-end service interfaces, vacuum tap, lifting lugs and pressure protection. Internal equipment is enclosed rather than falsely exposed to ambient air | iron, blue | X −0.65, Z −0.55; 2.2 m diameter, barrel Y 1.1–6.1 |
| Cryogenic phase separator | Separates condensed liquid from returning vapour | 1.3 m diameter vertical vacuum-jacketed vessel, separate cold feed and gas-return nozzles, bottom product valve, level transmitter | iron, blue | X 1.48, Z −0.55; barrel Y 1.3–6.2; top vapour takeoff radial at Y 5.65 |
| Warm-service exchanger | Retains noncryogenic process duties when the cold branch is isolated | Horizontal 0.9 m diameter, 3.4 m straight shell, bolted axial end nozzles on distinct routes; removable bonnet, two saddles, bottom drain | iron, blue | front, centreline Y 1.6 and Z 1.5 |
| Turbo-Brayton warm package | Supplies shaft work and rejects compression heat to the water circuit | Enclosed oil-free compressor and motor, guarded coaxial shaft, plate aftercooler, high/low-pressure connections to cold box; internal cold expander remains enclosed | iron, blue, safety_yellow | rear skid, Z −2.0; machinery about 0.4–2.5 m |
| Mode and product manifolds | Selects warm or cryogenic service while preserving all old dock locations | Positively identifiable isolation valves, straight nozzle necks before bends, distinct warm bypass, cold transfer and shared outlet collector. Mutual exclusion is a future recipe rule, not simulated by the static asset | iron | west inlet, east gas return, north condensate; all previous port heights |
| Water and controls | Supplies heat-rejection water and places controls at working height | Paired south dock; separated feed/return, basket strainer, panel with status display, cable route to the retained north electricity connection | iron, cabinet_grey, led_teal, cable_black | ground-level south controls and rear cooling package |
| Access and protection | Protects the service valve bank without obstructing docks | Ground-level controls, low yellow protective rail away from ports, removable insulated shell sections and lifting points; no unsupported access ladder | iron, safety_yellow | all inside the existing footprint; maintenance lifting is temporary external work |

**Paths.**
- gas_in -> selector -> warm exchanger -> gas_out OR gas_in -> cold box -> phase separator -> recuperator return -> gas_out. Branches are isolated, not simultaneously blended.
- Warm drain OR cryogenic liquid -> isolated product collector -> unchanged north condensate_out.
- South coolant_in feed -> compressor aftercooler -> south coolant return. Heat is rejected to external cooling-water infrastructure.
- Closed refrigerant: compressor -> water aftercooler -> recuperator -> enclosed expander -> cold-end exchanger -> recuperator -> compressor. No invented external refrigerant port.
- Closed secondary coolant: cold box warm-service circuit -> horizontal service exchanger -> cold box. This circuit does not mix with the external heat-rejection water.
- electricity_in (invisible utility, not a visible pipe connection) -> embedded cable conduit -> compressor motor and control cabinet.

**Paint.** painted: Chemistry-green waist bands and machinery casing; most vacuum jackets remain satin silver. TL5 uses clean maintained enamel.; plain: Dark structural metal, rough coated cabinet, brighter machined joints, common concrete; no uniform chrome or grunge.

**Accents.** safety_yellow: ground service protection away from docks; enclosed coupling has a dark alloy cover; led_teal: restrained diagnostic display; no decorative glowing pipework; cable_black: electrical cable and display backing

**Moves.** nothing

**States.** idle: Static enclosed equipment; external drive motion is not exposed.; running: Future control/display state and internal refrigeration operation; no visible frost is promised.; blocked: Future interlocked valves and fault display, not a static-geometry claim.

**Differs from the rung below.** Broad pair of near-full-height vacuum vessels replaces G2’s open refrigeration tower; 2.2 m primary and 1.3 m secondary diameter.; Clean precision jackets, remote valves and insulated connections replace open reciprocating machinery.; All five external interfaces, footprint and 6.8 m height envelope remain unchanged.

**Capital components.** vessel, compressor, motor, piping

**Open questions.**
- Gameplay recipes must gate cryogenic service on dry purified feed and pressure; no throughput or minimum temperature is assigned by this geometry.
- Hydrogen liquefaction is a specialised deeper-cryogenic process and is not implied by a liquid-nitrogen label.
- The legacy single coolant connection represents a physical pair; separate return metering remains future network work.

## Separator G1 · Hand jig (`separator_g1`)

separator · G1 · TL2 · metallurgy · module · footprint 4×3, up to 4.6 m

**Role.** The first wet dressing step: crushed ore or coal is lifted into the feed hopper, water is worked up through a sieve until the heavy grains sink and the light ones ride off, and the module sends both dressed streams east on one two-lane chute bank and dirty water south. The ladder's rule holds on every rung: concentrate_out carries the valuable stream and tailings_out the waste, which on a dense feed (ore) is the heavy fraction and on a light feed (coal) is the floats, so a hand diverter in the chute bank swaps the two lanes with the recipe. Completes the washery with a Crusher and a Liquid Filter, and is the module behind the early alluvial tin and hand-sorted scrap recipes.

**Real machine.** A Harz hand jig (Setzsieb) on a Cornish dressing floor, about 1820-1860: two iron tubs, a punched-plate sieve basket on corner slides, a ragging bed of coarse shot, and a man on a lever beam giving the pulse. References: Agricola, De Re Metallica, book VIII, on jigging sieves and dressing floors; Cornish tin dressing practice at Botallack and the Camborne floors; Taggart, Handbook of Mineral Dressing, on hand and fixed-sieve jigging.

**Why it is better than the rung below.** Against hand sorting and panning, which is what a settlement does before this exists, the jig separates by density on a bed rather than grain by grain. The pulse lifts the whole bed and lets it settle in order, so one man moves tonnes instead of kilogrammes, and the tailings leave as a stream rather than a pile someone must carry. It wastes water and loses fines over the lip: the pulse is uneven because it comes from an arm, and every stroke that is too hard throws good material out with the waste.

**Hero.** Two riveted iron jig tubs 1.5 m square and 1.5 m deep standing side by side across the middle of the floor, rims at 1.6 m, each with a punched-plate sieve basket showing inside and a lever beam reaching west over the walkway.

**Tall element.** The feed elevator head over the hopper on its timber trestle: squared posts carrying a boarded hopper with the elevator's cased head and hand gear above it at 4.4 m over the north edge, the one thing visible above the dressing floor from a distance.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `feed_in` | [1, 0] | north | in | bulk | 0.8 m | ['hematite', 'coal', 'sand'] |
| `water_in` | [0, 1] | west | in | liquid | 0.65 m | ['water'] |
| `black_water_out` | [0, 2] | south | out | liquid | 0.65 m | ['black_water'] |

**Connector areas.** Each stub is routed independently; slots are row-major and remain stable.

| Area / connection | Tile | Edge | Kind | Class | Slot | Height | Carries |
|---|---|---|---|---|---|---|---|
| `product_area.concentrate_out` | [3, 1] | east | out | bulk | row 0, column 0 | 0.8 m | ['hematite', 'coal', 'tin'] |
| `product_area.tailings_out` | [3, 1] | east | out | bulk | row 0, column 1 | 0.8 m | ['spoil'] |

**Slot form.** A 2.4 m section with a conical hutch bottom, a bolted draw valve and a short chute stub on the outside, one punched-plate sieve deck showing through a hinged inspection door on the east face, a swan-neck hutch-water pipe clipped down the outside to the chassis base and a plain lever beam parked against the section, which is the cue that this rung is worked by hand.

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Dressing floor and walkway | carries the tubs, drains every spill to the settling box instead of into the ground, and keeps the jigger out of the wash | concrete slab 7.6 x 5.6 x 0.25 m falling 1 in 80 to the south-west with a 0.12 m kerb on the south and west edges and an open gutter; a planked walkway 0.9 m wide at 0.55 m on timber sleepers along the north and west sides with a three-tread stair and a plain timber rail | concrete, wood | whole footprint less a 0.2 m margin; walkway north and west, 0.55 m |
| Feed hopper and trestle | holds a shift of crushed feed at the top of the elevator and lets the jigger draw it into either tub | timber trestle of 0.22 m squared posts 3.4 m tall, braced, carrying a boarded hopper 2.2 x 1.8 m tapering to two 0.35 m mouths with wooden slide gates on iron runners; open top with a boarded apron under the elevator spout, top rail at 4.2 m | wood, iron | north side over both tubs, hopper 2.9-4.2 m, mouths at 2.9 m |
| Jig tubs | the hero: hold the water column the pulse works in and separate the bed by density | two riveted iron tubs 1.5 m square and 1.5 m deep, open topped, with a 0.1 m overflow lip on the south side and a fixed launder mouth at the south-east corner of each | iron | centre, side by side east-west with a 0.5 m gap, 0.1-1.6 m |
| Sieve baskets and ragging bed | carry the working bed and give it the upward pulse; the coarse shot is what fine heavy grains work down through | two punched-plate baskets 1.35 m square in riveted angle frames on four corner slides, stroke 0.12 m, each carrying a 0.1 m bed of coarse iron shot and hard gravel behind a 0.12 m angle rim, dark and wet | iron, dark | inside the tubs, plate at 0.85 m rising to 0.97 m at the top of the stroke, bed 0.85-0.95 m |
| Hand levers | the drive: a man on the beam gives the stroke and can feel the bed through it | two cranked ash beams 2.4 m long on cast-iron fulcrum posts 2.0 m tall, the beam dropping past the tub rim on a shallow crank so the iron link rods fall clear of the 1.6 m rim to the basket yokes, shaped handles at 1.2 m | wood, iron | west of each tub, handles facing the south-west camera, handle sweep 1.0-1.5 m |
| Water header and cocks | brings hutch water to both tubs and lets the jigger set each one by hand | 0.1 m iron pipe from the west port at 0.65 m rising to 2.4 m on two posts, running east along the north side, with two brass plug cocks with lever handles at 1.3 m, a brass pressure gauge on a bracket, and a swan neck dipping into each tub | iron, brass | west edge then east along the north side, 0.65-2.4 m |
| Hutches and draw gates | collect the heavy fraction under each sieve and let it be drawn without stopping the jig | two hoppered compartments 1.5 x 1.5 m narrowing to a 0.3 m mouth, each with a hand slide gate on a rack and pinion with a wheel at 1.0 m | iron | under each tub, 0.1-0.85 m |
| Product and tailings chute bank | holds both dressed streams long enough to drain and sends them to the two lanes of the east chute bank, with the diverter board that decides which lane is the product | brick-walled draining bay 1.6 x 1.0 x 0.6 m with a hinged iron plate gate and a drain slot for the hutch draw; an open boarded launder 0.45 m wide with an iron lip from the tub lips, ending on a fixed drain deck 1.0 x 0.8 m of punched plate over a boarded catch box whose underflow pipe runs to the settling box; then a two-lane boarded chute bank, lanes 0.5 m wide and 0.9 m apart falling at 38 degrees to the east edge, the upper lane mouth at 1.4 m and the lower at 0.8 m, with a hinged diverter board on an iron quadrant at 1.1 m that swaps which stream feeds which lane | brick, wood, iron | east end between the tubs and the east edge, bay and launder 0-1.4 m, bank on the middle tile of the east edge |
| Settling box | drops the slimes out of the floor washings so the water leaving is dirty, not solid | brick and timber box 1.8 x 1.2 x 1.0 m with three staggered baffle boards, a weir plate at 0.75 m, and a sludge door at the bottom that is dug out by hand onto the draining bay, so the slimes leave with the tailings lane and not through the black-water port | brick, wood | south-west corner, 0-1.0 m, weir facing the south port |
| Feed elevator | lifts the chute feed from the port mouth to the top of the hopper, because a chute cannot carry it up the trestle by itself | boarded elevator casing 0.5 x 0.6 m on two timber posts with a chain of twelve riveted iron buckets 0.25 m wide, a boot with a clean-out door at the feed port mouth, a head sprocket at 4.2 m with a discharge spout over the hopper apron, and a hand crank with a cast gear wheel and a pawl ratchet at 1.1 m | wood, iron | north edge beside the trestle, boot 0.4-0.9 m under the feed port, casing rising to a cased head at 4.4 m |

**Paths.**
- feed_in (north, 0.8 m bulk chute) -> Feed elevator boot -> bucket chain -> head spout at 4.2 m -> Feed hopper and trestle -> two slide gates -> onto the Sieve baskets and ragging bed in each of the Jig tubs. Docks a Crusher crushed_out (south, bulk 0.8 m) standing directly north, the first half of the Washery pairing.
- water_in (west, 0.65 m) -> Water header and cocks -> two brass plug cocks -> swan necks -> Jig tubs, as hutch water rising through the Sieve baskets and ragging bed.
- Jig tubs: the heavy fraction works down through the Sieve baskets and ragging bed -> Hutches and draw gates -> draining bay of the Product and tailings chute bank -> diverter board -> product_area.concentrate_out on an ore feed, or product_area.tailings_out on a coal feed, where the floats are the clean product.
- Jig tubs: the light fraction rides over the south lip -> launder of the Product and tailings chute bank -> fixed drain deck (underflow piped to the Settling box) -> diverter board -> product_area.tailings_out on an ore feed, or product_area.concentrate_out on a coal feed. The two lanes are 0.9 m apart on the same east tile, so the diverter is the only thing that changes between the two recipes.
- Floor washings, the launder drip and the drain-deck underflow -> Dressing floor and walkway gutter -> Settling box -> weir -> black_water_out (south, 0.65 m). A Liquid Filter takes that water on its own feed area, the second half of the Washery pairing; the two modules are rotated to face each other, which DECISIONS.md section 2 allows.

**Paint.** painted: ; plain: everything: timber trestle and walkway, riveted iron tubs, brick bay and settling box, concrete floor; none_reason: TL2 allows at most a tenth paint and a hand dressing floor of this era carried none; the industry colour arrives with the powered jig at G2, which is part of how the two rungs read apart.

**Accents.** brass: the two plug cocks with lever handles and the pressure gauge on the water header, at hand height on the north side where the jigger sets the water

**Moves.** LeverBeams (each cranked beam rocks about 20 degrees at roughly one stroke a second while a jigger is working it, the handle sweeping 1.0-1.5 m); SieveBaskets (the basket rises and falls 0.12 m with its lever, and the bed visibly lifts and settles with it); DrawGates (a gate is wound open for a few seconds when the hutch is drawn, then wound shut); FeedElevator (the bucket chain climbs while the hand crank is turned, tipping feed into the hopper apron; the pawl holds it when the crank is let go); DiverterBoard (swung over by hand when the recipe changes, so the hutch draw and the lip overflow trade lanes)

**States.** idle: beams down and still, water flat in both tubs, the hopper gates shut, the elevator buckets hanging and both chute lanes dry; running: beams rocking, the bed lifting and settling, the elevator chain climbing in spells as the hopper is filled, a steady overflow down the launder and a wet drain trail from the draining bay; blocked: beams parked, the tubs brimmed over their lips onto the floor, and a heap standing at the upper chute lane where the port has nowhere to take it

**Differs from the rung below.** first rung

**Capital components.** frame, moving_parts, piping, sheet

**Open questions.**
- A hand jig as a column slot section is a stretch: nobody stands on a tower landing rocking a beam. Should the Separator ladder start its slot form at G2 (the powered jig), leaving G1 stand-alone only?
- Concentrate and tailings are now two lanes of one chute bank, 0.9 m apart on one tile, and the bands on both stubs are the same bulk colour. Is a lane marking wanted (a painted upper lip, a cast letter) so product reads apart from waste at the strategy camera, across every separation module?
- The diverter board is set with the recipe, not by the player drawing a run: an ore recipe sends the hutch draw to the concentrate lane and a coal recipe sends the floats there. Confirm that a recipe may set a moving part's position this way, as the Process Column sets a slotted section's recipe on the chassis.
- Feed is listed as ore or coal. If washed coal and dressed ore ever need different concentrate goods rather than the same id at a higher grade, this connection's carries list has to be split and the recipe table follows.

## Separator G2 · Pulsating jig (`separator_g2`)

separator · G2 · TL3 · metallurgy · module · footprint 4×3, up to 6.6 m

**Role.** The same density split as G1, driven by a machine instead of an arm: air pulses a water column under a fixed screen, the bed stratifies continuously, a refuse elevator lifts the heavy fraction clear and the washed light fraction runs off the end weir. Feed is elevated from the north chute and water comes in on the west; both dressed streams leave east on one two-lane chute bank and black water south. The ladder's rule holds: concentrate_out carries the valuable stream and tailings_out the waste, so on an ore feed the elevator's heavy discharge takes the concentrate lane and on a coal feed the weir's floats do, swapped by the diverter in the bank. The backbone of the washery once a settlement has a motor to spare.

**Real machine.** A Baum air-pulsated coal washer of the type Fritz Baum patented in 1892 and built across the Ruhr and South Wales to about 1940: twin cells with the air chamber down one side, a rotary air valve on a motor drive, a fixed screen deck, float-controlled refuse gates and a bucket elevator for the reject. References: Baum's washer as described in the Colliery Guardian coal-preparation series; Harz plunger jig practice; Taggart, Handbook of Mineral Dressing, chapters on jigging and hutch control.

**Why it is better than the rung below.** A man on a beam gives an uneven stroke and stops to draw the hutch. The rotary air valve gives the same pulse every time and never tires, so the bed keeps its layers and the cut holds where the operator set it; the float gate draws the refuse continuously instead of in batches, so the machine no longer loses a bedful every time someone opens a gate. Two cells in series let the first take the heaviest reject and the second polish what is left, which is what lifts recovery well past the hand jig on the same water.

**Hero.** One welded steel jig body 5.2 m long, 2.2 m wide and 2.6 m deep filling the middle of the pad, split into two cells with the air chamber running along its north side, the upper third painted and the riveted lower body plain, screen decks at 1.9 m under hinged hoods.

**Tall element.** The feed elevator and distributor box on their braced steel trestle: a boarded steel box 1.6 x 1.4 m whose lid stands at 6.4 m above the north-west corner with the elevator's cased head beside it at 6.6 m, and the air valve's vent pipe rising alongside.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `feed_in` | [1, 0] | north | in | bulk | 0.8 m | ['hematite', 'coal', 'sand'] |
| `water_in` | [0, 1] | west | in | liquid | 0.65 m | ['water'] |
| `black_water_out` | [0, 2] | south | out | liquid | 0.65 m | ['black_water'] |

**Connector areas.** Each stub is routed independently; slots are row-major and remain stable.

| Area / connection | Tile | Edge | Kind | Class | Slot | Height | Carries |
|---|---|---|---|---|---|---|---|
| `product_area.concentrate_out` | [3, 1] | east | out | bulk | row 0, column 0 | 0.8 m | ['hematite', 'coal', 'tin'] |
| `product_area.tailings_out` | [3, 1] | east | out | bulk | row 0, column 1 | 0.8 m | ['spoil'] |

**Slot form.** A 2.4 m section with a conical hutch bottom and a float gate showing on the south face, a bolted air-chamber blister running up the north side of the section to a small rotary valve and vent stub at the flange, one hinged deck inspection door facing east and a black cable on cleats down the outside to the chassis base.

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Plinth, sumps and slime cone | carries the jig body and both elevator boots, collects the wash-down, and drops the coarsest slime out of it before the water leaves | concrete raft 7.6 x 5.6 x 0.35 m with two recessed sumps 0.8 x 0.8 x 0.5 m, a 0.15 m kerb on the south and west edges and a fall to the south-west; a 0.9 m diameter steel cone 1.8 m deep on three legs set in a pit at the south-west corner with its rim below sump level, a tangential inlet, an overflow launder around the rim at 1.5 m and a sludge valve whose draw is barrowed to the refuse elevator boot, so both sumps drain to it by gravity and nothing has to be pumped out of a recess | concrete, iron | whole footprint less a 0.2 m margin; cone in the south-west pit, rim at 1.5 m, sump inverts falling to it |
| Jig body and screen decks | the hero: holds the water, the two cells and the air chamber that pulses them, and carries the beds the separation happens on | welded and riveted steel body 5.2 x 2.2 x 2.6 m on four plate legs, U-section in plan with the air chamber 0.9 m wide down the north side, two bolted access doors and a division plate between the cells; two punched-plate decks 2.2 x 1.9 m at 1.9 m in bolted frames, each under a hinged painted hood with a 0.5 m inspection door | iron, blue | centre, long axis east-west, body 0.35-2.95 m with the painted band above 2.1 m, hood crowns at 2.6 m |
| Air valve, blower and drive | the drive: a fan makes low-pressure air and a rotary valve chops it into the pulse by opening the air chamber alternately to the blower and to the vent | 0.6 m centrifugal fan with a 0.4 m motor on a bedplate and a mesh weather inlet facing north, a 0.3 m duct up to a 0.45 m cast rotary valve on a stub shaft, a 0.5 m ribbed motor with a belt under a mesh guard, a 0.25 m vent stack, and a black cable on cleats to a cast junction box at 1.2 m | iron, cable_black | north side, fan 0.35-1.4 m on the plinth, valve on a bracket at 3.0-3.8 m, vent stack to 5.2 m |
| Feed distributor box and trestle | takes the elevator discharge, spreads it across the full width of the first cell and keeps the bed level | braced steel trestle of 0.15 m channel, 5.6 m tall, carrying a boarded steel box 1.6 x 1.4 x 0.8 m with a sloping lip plate, two adjustable tongue gates and an open feed side under the elevator spout; lid at 6.4 m | iron, blue | north-west, box 5.6-6.4 m, discharge lip over the first cell at 5.4 m |
| Water header and valves | sets hutch water to each cell independently, which is how the cut is tuned | 0.125 m pipe from the west port at 0.65 m rising to 2.6 m, two gate valves with handwheels at 1.2 m, a brass pressure gauge on a bracket and two branch pipes into the hutches | iron, brass | west edge then east along the south side of the body, 0.65-2.6 m |
| Hutch cones and float gates | hold the heavy reject under each deck and draw it continuously at the rate the float sets | two conical hutches 1.9 m across narrowing to a 0.3 m mouth at 0.8 m, each with a copper float on a rod, a linkage to a counterweighted gate and a scale plate showing the set point | iron, copper | under each deck, 0.8-1.9 m, floats and scale plates facing south |
| Refuse elevator and chute bank | lifts the drawn heavy fraction out of the water, drains it on the way up, and carries the two-lane chute bank both dressed streams leave by, with the diverter that decides which lane is the product | perforated-bucket chain elevator in a 0.7 m casing, boot in the south sump, head sprocket at 4.6 m with a small geared motor and a mesh guard, a drain apron back to the sump; then a two-lane chute bank with bolted wear liners, lanes 0.6 m wide and 0.9 m apart falling at 42 degrees to the east edge, the upper lane mouth at 1.4 m fed from the elevator head and the lower at 0.8 m fed from the product weir, and a cast diverter flap on a quadrant lever at 1.2 m that swaps the two | iron, cable_black | south side, casing 0-4.6 m, chute bank running east to the middle tile of the east edge |
| Product weir and drain screen | the washed light fraction leaves over the end of the second cell and loses its water on a short screen before the chute bank | adjustable weir plate 2.2 m wide at 2.05 m, then a fixed drain screen 1.6 x 1.2 m at 30 degrees over a drip pan, into a 0.6 m launder to the lower lane of the chute bank at 1.4 m | iron | east end of the body, 1.2-2.05 m |
| Control board and platform | the switch and the two numbers an operator sets: air pressure and float position, reached from a proper platform | grey cabinet 0.6 x 0.9 m at 1.4 m with a lever switch and a brass air gauge, on a post beside an open-grid platform 3.6 x 0.9 m at 2.8 m with a plain handrail and a nine-tread stair | iron, cabinet_grey, brass, cable_black | south side of the body, platform 2.8 m, stair rising east to west |
| Feed elevator | lifts the chute feed from the port mouth to the distributor box, because the box stands five metres above the feed port | welded steel elevator casing 0.6 x 0.7 m with a bucket chain, a boot with a clean-out door and a hand-cleared grid at the feed port mouth, a head sprocket at 6.4 m with a 0.4 m geared motor, a mesh guard and a discharge spout into the open side of the distributor box, and a black cable on cleats down to the cast junction box | iron, cable_black | north-west, boot 0-0.9 m under the feed port, casing rising against the trestle to a cased head at 6.6 m |

**Paths.**
- feed_in (north, 0.8 m bulk chute) -> Feed elevator boot -> bucket chain -> head spout at 6.4 m -> Feed distributor box and trestle -> tongue gates -> lip plate -> first cell of the Jig body and screen decks. Docks a Crusher crushed_out (south, bulk 0.8 m) standing directly north, the first half of the Washery pairing.
- water_in (west, 0.65 m) -> Water header and valves -> two branches -> Hutch cones and float gates, rising through the screen decks as hutch water.
- Air valve, blower and drive -> air chamber on the north side of the Jig body and screen decks -> pulse through both decks; the valve's other port vents to its stack.
- Jig body and screen decks: the heavy fraction works through the decks -> Hutch cones and float gates -> Refuse elevator and chute bank -> upper lane -> product_area.concentrate_out on an ore feed, or product_area.tailings_out on a coal feed.
- Jig body and screen decks: the washed light fraction rides to the east end -> Product weir and drain screen -> lower lane of the chute bank -> product_area.tailings_out on an ore feed, or product_area.concentrate_out on a coal feed, where the floats are the clean coal. The diverter flap is the only part that moves between the two recipes.
- Overflow launder, drip pans and both sumps -> gravity fall to the slime cone in the Plinth, sumps and slime cone -> rim launder -> black_water_out (south, 0.65 m); the cone's sludge valve is drawn into the refuse elevator boot. A Liquid Filter takes that water on its own feed area, the second half of the Washery pairing.

**Paint.** painted: the top band of the jig body above 2.1 m, both hinged deck hoods and the feed distributor box: the upper surfaces the strategy camera looks down on, about a fifth of what is seen; plain: legs, air chamber, hutches, elevator casing, chutes, settling cone, platform and plinth stay dark steel and concrete

**Accents.** cable_black: the air-valve motor cable on cleats down to the cast junction box, and the branch to the blower and elevator motors; brass: the air pressure gauge on the control board and the water pressure gauge on the header; copper: the two hutch floats on their rods, the moving part an operator watches

**Moves.** AirValve (turns steadily at about one revolution a second, and the vent stack puffs in time with it); RefuseElevator (bucket chain climbs continuously, tipping into the tailings chute at the top); FloatGates (the copper floats rise and fall a few centimetres as the reject bed thickens, easing the counterweighted gates open and shut); FeedElevator (bucket chain climbs continuously while the module is fed, tipping into the open side of the box); DiverterFlap (swung over when the recipe changes, so the elevator discharge and the weir launder trade lanes)

**States.** idle: valve and both elevators still, water flat under the open hoods, floats sitting low; running: valve turning, vent puffing, the bed visibly pulsing under the hood doors, the feed elevator climbing on the trestle and the refuse elevator climbing with wet reject, a steady stream over the product weir; blocked: elevators stopped with full buckets at their heads, floats up hard against their stops, and the cone overflowing at the rim launder

**Differs from the rung below.** hero changes from two 1.5 m hand tubs to one 5.2 m welded twin-cell jig body with an air chamber: hero volume roughly triples and height goes 4.6 m to 6.6 m; material era moves from timber trestle, brick bay and riveted tubs (TL2) to welded and painted steel with four electric drives and cast junction boxes (TL3); accent count goes from one (brass cocks) to three (cable, brass gauges, copper floats), and the module gains industry paint, which G1 has none of; the drive changes from a man on a lever beam to a rotary air valve, so the silhouette gains a vent stack and a distributor trestle, and the hand-cranked feed elevator becomes a motor-driven one twice its height

**Capital components.** frame, motor, moving_parts, piping, sheet

**Open questions.**
- The jig needs low-pressure air and makes it with an on-board blower, since air is not one of this module's connections. If a settlement already has a Compressor, should a jig be allowed to take air from it, at a lower build cost? Air and water would then be two inlets of one pipe class and would bank into one area on the west edge.
- Magnetite, reagents and other media arrive at G3 and G4 with no connection to carry them. Confirm the rule that media and reagents are hand-charged on the pad rather than piped, or the whole ladder needs a media connection banked with the feed chute and the contract changes at G3.

## Separator G3 · Dense medium with magnetite (`separator_g3`)

separator · G3 · TL4 · metallurgy · module · footprint 4×3, up to 8.4 m

**Role.** Separates by density against a liquid of chosen density rather than against a pulse: feed is elevated, deslimed and mixed into a magnetite suspension, then put through a cyclone, so anything heavier than the medium reports to the underflow and anything lighter floats out of the overflow. Drain-and-rinse screens wash the medium off both products and a magnetic drum recovers it, which is why the module keeps the same water connection and gives back only genuinely dirty water. Both rinsed streams leave east on one two-lane chute bank: the ladder's rule is that concentrate_out carries the valuable stream, which on an ore feed is the sinks and on a coal feed is the floats, exactly as a dense-medium coal cyclone is run, and the diverter in the bank swaps them with the recipe. The precise cut the washery needs before a Furnace or a coking Retort is worth feeding.

**Real machine.** A Dutch State Mines (DSM) dense-medium cyclone plant of the 1950s and 1960s: a lined cyclone on a raised stand under a constant-head mixing box, twin drain-and-rinse screens, correct- and dilute-medium sumps, and a wet drum magnetic separator recovering the magnetite. References: the DSM cyclone as licensed by Stamicarbon and described in the SME Mineral Processing Handbook, dense-medium separation; Wemco drum and cone separators; Osborne, Coal Preparation Technology, on medium circuits and densifiers.

**Why it is better than the rung below.** A jig separates in water, so the split depends on how fast a grain settles, which mixes size with density and always smears the cut. Suspend magnetite and the bath itself has a density the operator chooses, and the cyclone multiplies gravity several hundred times so even fine particles obey it in a second or two. The result is a sharp cut at a set point, near-full recovery of the heavy product and much less good material lost to the refuse. The price is a medium circuit: the magnetite must be washed off, recovered magnetically and pumped back, and a plant that lets it escape is losing money down the tailings chute.

**Hero.** The dense-medium cyclone on its braced stand over the middle of the pad: a lined steel cyclone 0.85 m in diameter with an involute inlet box and a 20-degree cone 2.4 m long, mounted at 15 degrees from vertical with its painted barrel at 5.0-6.4 m, apex spigot pointing down-east over the sinks screen.

**Tall element.** The constant-head mixing box on the medium tower: a painted steel box 1.8 x 1.4 m with an overflow weir back to the sump, lid at 8.4 m on the north-west corner, the tallest thing in any washery.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `feed_in` | [1, 0] | north | in | bulk | 0.8 m | ['hematite', 'coal', 'sand'] |
| `water_in` | [0, 1] | west | in | liquid | 0.65 m | ['water'] |
| `black_water_out` | [0, 2] | south | out | liquid | 0.65 m | ['black_water'] |

**Connector areas.** Each stub is routed independently; slots are row-major and remain stable.

| Area / connection | Tile | Edge | Kind | Class | Slot | Height | Carries |
|---|---|---|---|---|---|---|---|
| `product_area.concentrate_out` | [3, 1] | east | out | bulk | row 0, column 0 | 0.8 m | ['hematite', 'coal', 'tin'] |
| `product_area.tailings_out` | [3, 1] | east | out | bulk | row 0, column 1 | 0.8 m | ['spoil'] |

**Slot form.** A 2.4 m section with a lined cyclone lying against its outside on a bracket, its involute inlet box facing the stair landing and its apex spigot feeding a drain pan below, a magnetite hopper blister with a bag grid beside the manway, two medium pipes with colour bands running down the outside to the chassis base and a small manometer density column mounted at the landing rail.

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Plinth and medium sumps | carries the tower and screens and holds the two medium sumps below floor so everything drains back to them | concrete raft 7.6 x 5.6 x 0.4 m with two recessed sumps, 1.6 x 1.2 x 1.0 m for correct medium and 1.2 x 1.0 x 0.9 m for dilute, both kerbed, and a fall to the south-west | concrete | whole footprint less a 0.2 m margin |
| Dense-medium cyclone | the hero: spins the suspension so heavy grains cross the medium to the wall and leave at the apex while light ones leave with the overflow | steel cyclone 0.85 m barrel with a bolted wear-lined involute inlet box 0.5 x 0.3 m, a 2.4 m cone to a 0.25 m adjustable apex spigot, a 0.35 m vortex finder and overflow elbow, painted barrel with a hazard band at the stand collar | blue, iron, safety_yellow | centre, inclined 15 degrees on a braced stand, barrel 5.0-6.4 m, apex over the sinks screen at 4.2 m |
| Medium tower, mixing box and feed sieve | the tall element: lifts the feed off the chute port, deslimes it because slime thickens the medium and ruins the cut, and holds feed and medium at constant head so the cyclone sees the same pressure whatever the pump does | braced steel tower of 0.2 m channel 7.6 m tall carrying a painted box 1.8 x 1.4 x 1.0 m with a pump inlet, an overflow weir and return pipe to the correct-medium sump and a hinged lid at 8.4 m; on its north face a bucket elevator in a 0.7 m casing with a boot and clean-out door at the feed port mouth, a head sprocket at 7.2 m under a mesh guard with a 0.4 m geared motor, discharging into a fixed sieve bend 1.2 x 1.0 m at 6.8 m with a six-nozzle spray bar and a slime drain to the dilute sump | iron, blue | north-west, tower 0.4-7.4 m, box 7.4-8.4 m, elevator casing on the north edge 0.4-7.4 m with its boot under the feed port, sieve bend at 6.8 m |
| Drain-and-rinse screens | washes the magnetite off both products: the first panel drains the medium back to the correct sump, the second rinses with clean water into the dilute sump | two double-deck vibrating screens 2.4 x 1.4 m at 12 degrees with painted hoods, out-of-balance motors on rubber mounts, spray bars over the rinse half, and separate drain pans under each half | iron, blue, cable_black | east half at 2.6-3.6 m for the sinks, south-east at 2.2-3.2 m for the floats |
| Medium pumps, densifier and magnetite hopper | the medium circuit: pumps the correct medium back up to the mixing box, thickens what the drum recovers, and lets an operator top the magnetite up from bags by hand | two rubber-lined slurry pumps with 0.4 m ribbed motors and guarded couplings under yellow mesh, 0.2 m pipework with colour bands and two hand valves at 1.2 m; a 0.9 m conical densifier 1.6 m deep with an underflow valve; a 1.2 x 1.0 x 1.0 m hopper on low legs with a hinged bag-slitting grid at 1.2 m and a hand-cranked screw feeder into the sump | iron, safety_yellow, AirBand, cable_black | north-east and west of the sumps, pumps 0.4-1.5 m, densifier 0.4-2.0 m, magnetite hopper 0.4-1.6 m with the grid at 1.2 m, reachable from the floor |
| Magnetic separator drum | pulls the magnetite out of the rinse water so the medium comes back instead of leaving with the tailings | 0.9 m diameter drum 1.4 m wide in a painted tank 1.8 x 1.2 m, geared motor at one end under a guard, a scraper and a magnetite launder to the densifier, a tailings overflow at the far end | iron, blue, cable_black | south-west quarter, tank 0.6-2.0 m, drum axis east-west at 1.5 m |
| Water header and spray bars | feeds the rinse sprays and the desliming screen from the west port | 0.15 m pipe from the west port at 0.65 m along the west and north edges with colour bands, two gate valves with handwheels at 1.2 m, and branches to three spray bars | iron, AirBand | west edge then north and east, 0.65-6.8 m |
| Product and refuse chute bank | takes the two rinsed streams off their screens to the two lanes of the east chute bank, with the diverter that decides which lane is the product | two covered steel chutes with bolted wear liners and inspection doors falling at 40 degrees into a two-lane bank on one east tile: lanes 0.7 m and 0.6 m wide, 0.9 m apart, the upper mouth at 1.4 m fed from the sinks screen and the lower at 0.8 m fed from the floats screen, with a lined diverter flap on a quadrant lever at 1.2 m that swaps them | iron | east end, sinks chute from 2.4 m and floats chute from 2.1 m, both running east to the middle tile of the east edge |
| Slime thickener cone | drops slime out of the spent rinse water before it leaves, and pumps the clear top water back to the sprays | 1.1 m diameter steel cone 2.2 m deep on three legs with a tangential inlet, a rim overflow launder at 1.8 m, a small close-coupled return pump with a guarded coupling on a stool beside it taking clear water from the launder up to the spray header, a sight glass, and a sludge valve whose draw is run to the floats chute and leaves with the refuse | iron | south-west corner, cone 0.2-2.2 m, return pump at 0.4 m |
| Platform, stair and control stand | access to the cyclone stand, the mixing box lid and the screen hoods, and the one place the plant is switched and read: medium density, medium pressure and the state lamp | open-grid platforms 3.6 x 0.9 m at 3.2 m and 1.8 x 0.9 m at 7.0 m with yellow handrails and kick plates, a caged ladder between them and a 45-degree stair from the floor; a grey cabinet 0.8 x 1.2 m at 1.4 m with a glass-fronted U-tube density column, two pressure gauges and a two-tier stack light at 2.6 m | iron, safety_yellow, cabinet_grey, beacon_amber, beacon_green, cable_black | north and east faces of the tower; cabinet on the south-east leg facing the south-west camera, no rail within 1 m of a port |

**Paths.**
- feed_in (north, 0.8 m bulk chute) -> boot and bucket elevator on the Medium tower, mixing box and feed sieve -> head at 7.2 m -> sieve bend at 6.8 m (slime to the dilute sump) -> mixing box, where the feed meets the correct medium. Docks a Crusher crushed_out (south, bulk 0.8 m) standing directly north, the first half of the Washery pairing.
- Medium tower, mixing box and feed sieve -> gravity leg -> Dense-medium cyclone. Underflow (sinks) leaves at the apex onto the sinks half of the Drain-and-rinse screens; overflow (floats) leaves through the vortex finder to the floats screen.
- Drain-and-rinse screens (drain half) -> correct-medium sump -> Medium pumps, densifier and magnetite hopper -> Medium tower, mixing box and feed sieve: the closed medium circuit, topped up by hand at the bag grid.
- Drain-and-rinse screens (rinse half) -> dilute sump -> Magnetic separator drum -> densifier -> correct-medium sump.
- water_in (west, 0.65 m) -> Water header and spray bars -> desliming sprays on the sieve bend and rinse sprays on both screens.
- Sinks screen discharge -> upper lane of the Product and refuse chute bank -> product_area.concentrate_out on an ore feed, or product_area.tailings_out on a coal feed. Floats screen discharge -> lower lane -> product_area.tailings_out on an ore feed, or product_area.concentrate_out on a coal feed, which is how a dense-medium coal cyclone is run: the floats are the clean coal and the sinks are the refuse. The diverter flap is the only part that moves between the two recipes.
- Magnetic separator drum tailings overflow and all floor drainage -> Slime thickener cone -> rim launder -> black_water_out (south, 0.65 m); the cone's return pump lifts clear top water back to the spray header and its sludge valve is drawn to the floats chute. A Liquid Filter takes the black water on its own feed area, the second half of the Washery pairing.

**Paint.** painted: the cyclone barrel, the mixing box at the top of the tower, both screen hoods and the magnetic separator tank: upper surfaces and the two shapes that name the machine, roughly a fifth of the visible area; plain: tower steel, sumps, pumps, chutes, densifier, thickener cone, platforms and plinth stay plain steel and concrete

**Accents.** safety_yellow: platform handrails and kick plates, the pump coupling guards and a hazard band on the cyclone stand collar, all clear of the port edges by more than a metre; cable_black: motor cables on cleats from the screens, drum and pumps down the tower legs to the grey cabinet; AirBand: colour bands on the medium flow and return lines and on the water header, so the medium circuit reads apart from clean water; beacon_amber and beacon_green: the two-tier stack light over the control cabinet

**Moves.** FeedElevator (bucket chain climbs continuously while the module is fed, tipping onto the sieve bend); ScreenDecks (both decks shake in a short fast throw, about 0.008 m, and the bed visibly creeps down the slope); MagneticDrum (turns slowly, carrying a dark magnetite film round to the scraper); MediumPumps (guarded couplings spin whenever the plant is fed; the mixing box overflow weir runs a steady curtain when they do); MagnetiteScrew (turned by hand a few times a shift to top the circuit up; otherwise still); DiverterFlap (swung over when the recipe changes, so the sinks and floats chutes trade lanes)

**States.** idle: elevator, screens and drum still, no curtain on the mixing box overflow, density column reading low, amber lamp lit; running: elevator climbing, screens shaking, drum turning with a dark film on it, a steady overflow curtain off the mixing box, spray fans on both rinse decks, green lamp lit; blocked: screens stopped with beds standing on them, a heap at the upper chute lane, medium backed up to the mixing box lid and the density column pinned high

**Differs from the rung below.** hero changes from a 5.2 m welded jig body at ground level to a lined cyclone up at 5.0-6.4 m on a tower with a constant-head box above it: the silhouette goes from a long low tank to a tall thin tower, 6.6 m to 8.4 m; material era moves from riveted and welded steel with belt-driven motors (TL3) to post-war painted steel with rubber-lined slurry pumps, yellow rails and guards, pipe colour bands and a stack light (TL4); accent count goes from three to four and the paint moves from hoods at hand height to the top of an eight-metre tower; gains a whole second circuit the rungs below have nothing like: magnetite medium recovered by a magnetic drum and returned by pump

**Capital components.** frame, motor, moving_parts, piping, vessel

**Open questions.**
- Magnetite is the consumable that makes this rung work and the catalogue has no magnetite good (only hematite). Add magnetite as a good and let the hopper be a real consumption, or treat medium loss as an abstract efficiency penalty with a hand-charged hopper for show?
- Dense medium makes a sharper cut, not a different product. If concentrate and tailings stay the same goods as G2, the visible reward is only throughput. Should G3 unlock a higher-grade concentrate good instead, so the tower earns its cost in the recipe table?

## Separator G4 · Froth flotation (`separator_g4`)

separator · G4 · TL5 · metallurgy · module · footprint 4×3, up to 9.6 m

**Role.** Separates by surface chemistry rather than by weight: reagents make the wanted mineral water-repellent, air is beaten into the pulp and the wanted grains ride the bubbles into a froth that overflows the cell lips. The only rung that recovers particles finer than a dense-medium cyclone can touch, so it is what graphite, fine sulphides and the last recoverable coal come off. Feed is elevated from the north chute and water comes in on the west, as on every rung; the drained tailings leave east on the chute, but the froth concentrate is sub-0.1 mm and leaves the south pipe area as a thickened slurry, because nothing on a pad this size can turn it into a chute cake without losing the fines it exists to recover. The ladder's rule still holds: concentrate carries the valuable stream, which here is whatever the collector floats, and a reverse-flotation recipe that floats the gangue simply trades which of the two outlets carries the product.

**Real machine.** A bank of four mechanical flotation cells in the Denver Sub-A line that ran from the 1930s onward, modernised to the stainless tank cells of the 1990s: rotor and stator in a draft tube, air down the standpipe, adjustable froth weirs and dart-valve level control, with a reagent dosing skid alongside. References: the Denver Equipment Company handbook on Sub-A cells; Outokumpu and Metso TankCell practice; Wills, Mineral Processing Technology, flotation chapters on reagents, cell hydrodynamics and froth transport.

**Why it is better than the rung below.** Every rung below sorts by how a grain falls, and below about a tenth of a millimetre nothing falls usefully: fines go out with the water and are lost. Flotation ignores weight altogether, so those fines are recovered at high yield, and the reagent choice decides which mineral floats, which means one machine can pull a specific mineral out of a mixed feed instead of only splitting heavy from light. The cost is chemistry: reagents are consumed, the pulp must be conditioned first, and a mis-set dose floats the wrong thing. Automatic level control and on-line sampling are what keep the dose honest without a crew watching every lip.

**Hero.** A bank of four stainless flotation cells in a row east to west across the middle of the pad, each tank 1.4 m square and 2.0 m deep stepped down 0.15 m from its neighbour, lips at 2.6-2.15 m, with froth visibly standing over every lip and four drive pedestals on the deck above them.

**Tall element.** The sampling and reagent mast at the north-east: a 0.5 m stainless column carrying the on-line sampler head, the reagent header and a teal light band, topped by a slim beacon at 9.6 m.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `feed_in` | [1, 0] | north | in | bulk | 0.8 m | ['hematite', 'coal', 'sand'] |
| `water_in` | [0, 1] | west | in | liquid | 0.65 m | ['water'] |
| `tailings_out` | [3, 1] | east | out | bulk | 0.8 m | ['spoil'] |

**Connector areas.** Each stub is routed independently; slots are row-major and remain stable.

| Area / connection | Tile | Edge | Kind | Class | Slot | Height | Carries |
|---|---|---|---|---|---|---|---|
| `liquid_out_area.concentrate_slurry_out` | [0, 2] | south | out | liquid | row 0, column 0 | 0.65 m | ['hematite', 'coal', 'tin'] |
| `liquid_out_area.black_water_out` | [0, 2] | south | out | liquid | row 0, column 1 | 0.65 m | ['black_water'] |

**Slot form.** A 2.4 m stainless section with a glass level window and a froth lip launder wrapped round the outside just under the top flange, a light grey drive pedestal on the section lid with a teal strip at its base, a dart-valve actuator and position scale on the east face, and a small reagent injection quill with a sight tube beside the manway.

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Plinth and bund | carries the cell bank and keeps reagent and pulp spills inside the module | concrete raft 7.6 x 5.6 x 0.4 m with a 0.2 m kerb all round, a chequer-plate walkway trench and a fall to a grated collection sump at the south-west corner that drains to the thickener, not to the pipe stubs | concrete | whole footprint less a 0.15 m margin. Plan check across the raft: a 1.0 m west strip for the stair, 5.6 m of cell bank (four 1.4 m cells) and a 1.0 m east strip for the froth collecting box; a 1.6 m north strip carrying the conditioning tank, the feed elevator, the blower and the reagent rack, and a 1.6 m south strip carrying the tailings screen and the concentrate thickener. North to south that is 1.4 m of cell plus two 0.5 m froth launders and two 1.6 m strips, which is the full 5.6 m; both walkways are carried at 2.9 m on cantilever brackets off the cell skirt and stand on nothing. |
| Cell bank | the hero: four stirred cells in series, each giving the pulp another chance to float | four stainless tanks 1.4 x 1.4 x 2.0 m on a common stainless-clad skirt with cantilever brackets for the walkways, stepped 0.15 m down from west to east, each with a bolted draft tube, an adjustable froth weir and a glass level window, painted crown band around the top 0.35 m of each tank | stainless, blue, glass | centre, in a row east-west over 5.6 m, tanks 0.6-2.6 m falling to 2.15 m at the east end |
| Rotor drives and deck | turns the rotor in each cell, which shears the air into bubbles and keeps the sand in suspension | four 0.5 m drive pedestals with light grey casings and finned motors on a stainless deck 5.6 x 1.0 m at 3.2 m, guarded shaft covers, a teal strip light along the deck edge and cables in a tray to the cabinet | CasingGrey, stainless, led_teal, cable_black, safety_yellow | over the cell bank, deck at 3.2 m, pedestals 3.2-3.9 m |
| Air blower and standpipes | supplies the air the rotors shear; each cell gets its own measured flow | 0.7 m blower with an acoustic cover on the plinth, a 0.25 m stainless header along the north side of the bank with four branch standpipes, each with a flow indicator and a hand valve at 1.4 m | stainless, CasingGrey, AirBand | north strip, blower 0.4-1.6 m west of the reagent rack, header at 2.9 m, standpipes down into each draft tube |
| Feed mixer and conditioning tank | lifts the chute feed off the port mouth, wets it with water from the west port, then mixes it with the reagents and gives them the minutes they need before the first cell sees them | stainless bucket elevator in a 0.6 x 0.6 m casing with a boot and clean-out door at the feed port mouth and a head at 4.0 m, discharging into a mixing box 1.0 x 0.8 m at 3.6 m with a four-nozzle spray ring and a lined downcomer, into a stainless tank 1.5 m diameter and 2.4 m tall with a painted top band, a top-entry agitator on a grey pedestal, a baffle set, a level window and an overflow launder to the first cell | stainless, blue, CasingGrey, glass | north-west of the bank in the north strip, elevator boot 0.4-1.0 m under the feed port and casing to 4.0 m, tank 0.6-3.0 m with its overflow at 2.8 m |
| Reagent dosing skid and sampling mast | the tall element: meters collector and frother into the conditioner at a set rate, and carries an on-line sampler that cuts a slice of concentrate and tailings on a timer | bunded stainless rack 2.0 x 1.0 m with two 0.6 m drums with sight tubes, two metering pumps with stroke dials, a drip tray, a lockable grey cabinet front and yellow hazard edging on the bund kerb; above it a 0.5 m stainless column to 9.0 m with the reagent header at 2.2 m, a sampler head and two sample tubes at 4.0 m, a teal light band up the north face and a slim beacon at 9.6 m | stainless, cabinet_grey, safety_yellow, glass, led_teal, beacon_green, beacon_red | north-east corner of the north strip, rack 0.4-1.9 m with dials at 1.2 m, mast 0.4-9.6 m |
| Froth launders and concentrate thickener | catch the froth off every lip, run it east, and thicken it to a pumpable concentrate slurry, because a froth of sub-0.1 mm grains cannot be dewatered to a chute cake without losing the fines the rung exists to recover | stainless launders 0.5 m wide on both sides of the bank falling east at 3 degrees from 2.5 m with a slow scraper paddle over each lip and a wash-water spray bar above; a collecting box 0.8 x 0.8 m at the east end feeding a 1.2 m stainless thickener 2.4 m deep with a slow rake, a rim overflow launder at 2.0 m returning clear water to the Thickener cone and water return, a glass level window, and a small progressing-cavity underflow pump with a guarded coupling and a density loop feeding the concentrate stub at 1.25 m | stainless, glass, safety_yellow, cable_black | launders north and south of the cell bank at 2.15-2.5 m, collecting box in the 1.0 m east strip, thickener in the south strip at the south-east corner 0.2-2.4 m with its pump at 0.4 m |
| Level dart valves and tailings screen | hold the pulp level in each cell exactly at the lip, which decides how much froth carries over, then drain the last cell's underflow and send the solids down the south chute | four stainless dart valves in their seats with small actuators in light grey casings on brackets and position scales; a stainless vibrating screen 2.0 x 1.2 m at 15 degrees with a grey hood on rubber mounts, a drain pan to the Thickener cone and water return, and a chute to the east tailings port at 0.8 m | stainless, CasingGrey, cable_black | darts between and at the east end of the cells with actuators at 2.8 m; screen in the south strip 1.6-2.4 m, chute running east to the middle tile of the east edge |
| Thickener cone and water return | clears the drained water enough to leave, and returns the clear top water to the wash sprays instead of wasting it | 1.2 m stainless cone 2.4 m deep on three legs with a rim overflow launder at 2.0 m, a small return pump, a sight glass, and a sludge valve whose draw is run onto the tailings screen so the settled solids leave with the tailings | stainless, glass | south-west corner of the south strip, 0.2-2.4 m |
| Walkway, stair and control cabinet | access along both froth launders and to the dart valves, and the one panel the plant is set from | stainless-grid walkway 5.6 x 0.9 m at 2.9 m on both sides of the bank, carried on cantilever brackets off the cell skirt with tubular rails and a yellow kick plate, a 45-degree stair of ten treads in the west strip running north-south, and a light grey cabinet 1.0 x 1.6 m at 1.5 m with a teal edge strip and a level dial per cell | stainless, CasingGrey, safety_yellow, led_teal, cable_black | north and south of the cell bank, stair in the 1.0 m west strip, cabinet on the west end wall facing the south-west camera |

**Paths.**
- feed_in (north, 0.8 m bulk chute) -> elevator boot and casing of the Feed mixer and conditioning tank -> head at 4.0 m -> mixing box at 3.6 m, wetted at the spray ring by a branch of water_in. Docks a Crusher crushed_out (south, bulk 0.8 m) standing directly north, the first half of the Washery pairing.
- water_in (west, 0.65 m) -> spray ring on the mixing box, wash-water spray bar over the Froth launders and concentrate thickener, and make-up to the Thickener cone and water return.
- Reagent dosing skid and sampling mast -> reagent header -> Feed mixer and conditioning tank, where collector and frother meet the pulp.
- Feed mixer and conditioning tank overflow -> Cell bank cell 1 -> cells 2, 3 and 4 in series through the Level dart valves and tailings screen. Air blower and standpipes feed each draft tube; the Rotor drives and deck shear that air into bubbles.
- Cell bank froth over every lip -> Froth launders and concentrate thickener -> collecting box -> thickener -> underflow pump -> liquid_out_area.concentrate_slurry_out (south, upper stub). On a reverse-flotation recipe the froth is the gangue, so that stub carries the waste and the drained cell product takes the chute instead.
- Cell bank last-cell underflow -> Level dart valves and tailings screen -> chute -> tailings_out (east, 0.8 m bulk chute).
- Thickener rim overflow, the screen drain pan and all bund drainage -> Thickener cone and water return -> rim launder -> liquid_out_area.black_water_out (south, lower stub); the return pump sends clear top water back to the wash sprays and the sludge valve draws onto the tailings screen. A Liquid Filter takes the black water on its own feed area, the second half of the Washery pairing.

**Paint.** painted: the crown band around the top of all four cell tanks and the top band of the conditioning tank: a narrow high stripe on the two tallest vessels, about a tenth of the visible area, which keeps the stainless reading as stainless; plain: tank bodies, skirt, deck, launders, thickeners, screen, mast, walkways and plinth stay stainless, light grey casing and concrete

**Accents.** led_teal: the strip light along the drive deck edge, the band up the north face of the mast and the edge strip on the control cabinet; safety_yellow: the walkway kick plates, the thickener pump coupling guard and the hazard edging on the reagent bund, all more than a metre from any port; cable_black: motor and actuator cables in a tray from the deck down the west end wall to the cabinet; AirBand: colour bands on the air header and the four branch standpipes; beacon_green and beacon_red: the slim beacon at the top of the mast

**Moves.** Rotors (turn continuously; the pulp surface boils and the froth bed thickens over each lip); FrothPaddles (slow paddles sweep froth off the lips into the launders a few times a minute); DartValves (each dart rises and falls a few centimetres as its cell level drifts, hunting slowly around the set point); FeedElevator (bucket chain climbs continuously while the module is fed, tipping into the spray ring); ConcentrateThickenerRake (turns very slowly, dragging the settled concentrate to the apex where the underflow pump takes it); Sampler (a cutter sweeps across the two sample tubes on a timer, every few minutes)

**States.** idle: rotors and paddles still, pulp surfaces flat and below the lips, the thickener rake stopped, teal strips dim, beacon dark; running: all four surfaces boiling, a standing froth bed carrying over every lip into the launders, paddles sweeping, the thickener rake turning and its underflow pump running a dark slurry into the south stub, teal strips lit and the beacon green; blocked: rotors stopped, froth collapsed to a flat grey surface, the thickener standing full to its rim launder, a heap at the east chute lane and the beacon red

**Differs from the rung below.** hero changes from one lined cyclone high on a tower to four stainless cells in a row at working height: the silhouette goes from a thin tower to a long stepped bank with a deck over it, and the tall element moves to a slim mast at 9.6 m; material era moves from post-war painted steel with rubber-lined pumps (TL4) to stainless tanks, light grey drive casings, glass level windows and teal light bands (TL5); accent count goes from four to five, with teal light replacing the stack light as the running cue, and the paint shrinks to a narrow crown band instead of whole hoods and boxes; gains a reagent circuit and automatic level control: a dosing skid, a conditioning tank and four dart valves, none of which exist on any rung below; is the first rung whose product leaves wet: the concentrate goes out the south pipe area as a thickened slurry instead of down the chute

**Capital components.** vessel, motor, moving_parts, piping, frame, electrical_components

**Open questions.**
- Flotation reagents (collector and frother) have no good in the catalogue. Map them onto Solvent and an existing chemical, or add a Flotation Reagent good so the machine has a real running cost to match its recovery?
- concentrate_slurry_out carries hematite, coal and tin as a liquid connection, which is the first time a solid good travels as a slurry in this batch. Confirm that a good may ride a pipe stub this way, or the catalogue needs slurry goods and the recipe table follows.
- The diverter that swaps product and waste on G1-G3 is a chute flap. On this rung the swap is between a pipe stub and a chute port, so a reverse-flotation recipe changes which kind of run carries the product. Confirm that a recipe may do that, or reverse flotation belongs to a separate rung.

## Liquid Filter G1 · Sand and cloth (`liquid_filter_g1`)

liquid_filter · G1 · TL2 · chemistry · module · footprint 3×3, up to 4.2 m

**Role.** Separates a wet stream by size instead of density: dirty liquid comes in on the west port, is pumped up to a constant-head box, soaks down through a graded bed of gravel and sand, is polished through a rack of cloth bags and leaves clear on the east filtrate area, while the solids skimmed off the bed go south as cake. The clean-up end of the washery (black water back to usable water), and the module behind early tanning, brine preparation and pressed vegetable oil.

**Real machine.** A slow sand filter of the kind James Simpson built for the Chelsea Waterworks in 1829, with the cloth bag rack a chemical works of the same era hung after it: a brick tank on piers, a perforated underdrain, graded gravel under fine sand, a constant-head feed launder and a hand skim of the top layer. References: Simpson's Chelsea Waterworks filter beds; Baker, The Quest for Pure Water, on early sand filtration; Perry's Chemical Engineers' Handbook, filtration of liquids.

**Why it is better than the rung below.** Before this module a settlement can only let a tank stand and decant it, which drops sand and loses days, and never takes out the fine stuff that makes water useless for boiler feed or brine. A sand bed strains by size, so it catches particles that would never settle, and the bags behind it catch what the sand passes. It is slow, the whole bed stops when it blinds and it must be skimmed by hand, which is exactly the pressure that makes the press at G2 worth building.

**Hero.** The brick filter tank filling most of the pad: 4.4 x 2.6 m inside and 1.8 m deep with iron tie straps round it, holding 0.3 m of graded gravel under 0.7 m of pale sand with a standing head of liquid above, open to the sky so the skimmer can reach it.

**Tall element.** The head tank and feed launder on four brick piers at the north-west: a timber launder with its weir lip at 3.9 m and a boarded head box whose rail stands at 4.2 m, the only thing that breaks the skyline.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `slurry_in` | [0, 1] | west | in | liquid | 0.65 m | ['black_water', 'sour_water', 'water'] |
| `filtrate_out` | [2, 1] | east | out | liquid | 0.65 m | ['water', 'acid'] |
| `cake_out` | [1, 2] | south | out | bulk | 0.8 m | ['spoil', 'new:filter_cake'] |

**Slot form.** A 2.4 m section packed as a downflow sand bed: a coarse gravel band and a sand band showing through two small sight glasses one above the other, a hinged media hatch at the top flange for recharging by hand, a perforated underdrain plate visible through the manway and a plain drain cock with a sight funnel on the east face.

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Base slab and drain channel | carries the tank and piers and takes every drip to the cake bay rather than into the ground | concrete slab 5.6 x 5.6 x 0.25 m falling 1 in 80 to the south with a 0.1 m kerb and an open channel along the south edge | concrete | whole footprint less a 0.2 m margin |
| Filter tank, gravel and sand bed | the hero: holds the head of liquid and the graded bed that does the straining | brick tank 4.4 x 2.6 m inside, 1.8 m deep, walls 0.35 m thick with four iron tie straps, a perforated cast-iron false floor on brick piers at 0.4 m, 0.3 m of graded gravel and 0.7 m of fine sand above it, water line at 1.55 m | brick, iron, Water | centre and north, 0-1.8 m, long axis east-west |
| Head tank and feed launder | the tall element: holds the pumped feed at a constant head so the bed sees a steady trickle instead of a surge, and spreads it without digging a hole in the sand | four brick piers 3.4 m tall carrying a boarded head box 1.2 x 0.9 x 0.6 m with an overflow weir and a return leg down to the pump sump, and a timber launder 0.35 m wide falling east to a wide iron splash plate over the bed; rail at 4.2 m | brick, wood, iron | north-west, piers 0-3.4 m, box and launder 3.4-4.2 m, splash plate over the bed at 3.3 m |
| Cloth bag rack | polishes what the sand passes; the cloth half of the rung, and the part that is changed rather than washed | iron frame 2.2 x 0.9 m at 1.6 m hanging twelve cloth bags 0.25 m across and 1.2 m long over an open timber trough, each on a brass throat ring with a hand clamp | iron, wood, brass | east of the tank, frame 1.6-2.5 m, trough 1.0-1.6 m |
| Underdrain manifold and outlet | collects what comes through the false floor, carries it to the bag rack and then out east, with the cock that sets the rate | 0.15 m iron pipe from the underdrain plenum with a brass plug cock at 1.2 m, an open sight funnel so the filtrate can be seen running clear, and a flanged outlet to the east port at 0.65 m | iron, brass | east side, 0.4-1.6 m |
| Skimming gear, cake bay and chute | takes the blinded top layer off the bed by hand and sends it south as cake | a hand-wound rake on two iron rails along the tank rim with a crank at 1.1 m, a brick bay 1.2 x 1.0 x 0.6 m with a drain slot, and a boarded chute 0.5 m wide falling at 38 degrees to the port mouth at 0.8 m | iron, brick, wood | rails on the tank rim at 1.8 m, bay and chute south of the tank, 0-1.2 m |
| Head gauge board | shows how blinded the bed is, which is the one thing that decides when to skim: the difference between the head above the sand and the outlet level | cast-iron board 0.5 x 0.7 m at 1.4 m with a brass float gauge on a cord and pulley reading the tank head, a brass scale plate and a second pointer at the outlet level | iron, brass | south-west corner of the tank, facing the south-west camera |
| Working platform and steps | lets the skimmer reach the middle of the bed and the bag clamps without standing in the filtrate | planked platform 0.9 m wide at 1.9 m along the north and east sides of the tank on timber sleepers, with a plain rail on the outer edge and four steps at the east end | wood, iron | north and east of the tank, 1.9 m |
| Feed pump and rising main | lifts the feed from the port to the head box, because a launder four metres up cannot be filled by a pipe that arrives at knee height | single-acting cast lift pump with a 0.25 m barrel and a brass-lined bucket on a timber bedplate, a two-handed rocking lever 1.6 m long with a counterweight at 1.1 m, a small sump box with a foot valve under the west port, and a 0.1 m rising main up the north-west pier to the head box at 4.0 m with a brass air vessel and a relief cock at 1.3 m | iron, wood, brass | west edge beside the piers, pump 0-1.3 m, rising main 0.65-4.0 m |

**Paths.**
- slurry_in (west, 0.65 m) -> sump box and foot valve -> Feed pump and rising main -> head box at 4.0 m -> Head tank and feed launder -> overflow weir (surplus returning to the sump) -> launder -> splash plate -> standing head over the Filter tank, gravel and sand bed. A Separator's black_water_out docks here, the two modules turned to face each other, which is the second half of the Washery pairing (Crusher, Separator, Liquid Filter).
- Filter tank, gravel and sand bed -> perforated false floor -> Underdrain manifold and outlet -> Cloth bag rack -> trough -> outlet pipe -> filtrate_out (east, 0.65 m).
- Blinded top sand raked off by the Skimming gear, cake bay and chute -> brick bay -> chute -> cake_out (south, 0.8 m bulk chute).

**Paint.** painted: ; plain: brick tank and piers, cast-iron underdrain and rake rails, timber launder, platform and trough, concrete slab; none_reason: TL2 allows at most a tenth paint and a brick filter bed of this era carried none; the chemistry green arrives at G2 on the press castings, which is part of how the two rungs read apart.

**Accents.** brass: the twelve bag throat rings and hand clamps on the cloth rack, the pump bucket and its air vessel, the outlet plug cock, and the float gauge and scale on the head board, all at working height on the south and east faces

**Moves.** PumpLever (worked down and up by hand in spells; the head box overflow runs while it is being worked and the bed head holds steady after it stops); SkimmingRake (wound by hand along the rails a few times a shift, dragging a wave of grey sand to the bay end); FloatGauge (the float and its cord creep up as the bed blinds, and drop back after a skim); BagRack (the twelve bags swell and hang heavier as they load, and sag flat when the flow stops)

**States.** idle: pump lever parked up, flat still head, dry launder, bags hanging slack, float gauge at the bottom of its scale; running: the lever working, a thin sheet of liquid off the splash plate, a clear stream visible in the sight funnel, bags swollen and dripping into the trough; blocked: the head standing high and overflowing the weir back down the piers, the sight funnel barely trickling, the float gauge at the top of its scale and a heap at the chute mouth

**Differs from the rung below.** first rung

**Capital components.** vessel, filter_media, piping, frame, moving_parts

**Open questions.**
- The skimmed cake here is mostly spent sand, not process solids, so the south chute carries the filter medium away rather than a by-product. Should a sand-bed rung consume a sand or Filter Media input to stay honest, or is the loss folded into its efficiency?
- Filtrate is listed as water and acid. If the ladder is also to serve the tannery and the oil press, this port's carries list grows quickly; confirm whether one liquid filter serves every clear-liquid recipe or whether food-grade work needs its own module.
- The review asked for slurry_in to move to the north edge, on the ground that a Separator's south-facing black water can never meet a west-facing inlet. That half of the finding is void under DECISIONS.md section 2: both modules rotate, so the Liquid Filter is simply turned to face the Separator and the ladder keeps its west-in, east-out, south-cake contract on all four rungs. The other half stands and is done: the Washery pairing is now named in the circuits of all eight Separator and Liquid Filter briefs. Confirm that rotation is the intended answer to a docking clash, rather than moving ports to suit one neighbour.

## Liquid Filter G2 · Plate-and-frame press (`liquid_filter_g2`)

liquid_filter · G2 · TL3 · chemistry · module · footprint 3×3, up to 5.4 m

**Role.** The same size separation done under pressure instead of gravity: a ram pump forces slurry into a closed stack of cloth-lined plates, the liquid escapes through the cloth to a launder and the solids build into cakes that are dropped out when the stack is opened. Slurry in on the west port, filtrate out on the east and cake south. The rung that makes a washery, a brine plant or an electrolytic refinery keep up with the machines feeding it.

**Real machine.** A hand-closed plate-and-frame press of the Dehne and Shriver pattern, as built for chemical works, sugar houses and mines between about 1900 and 1935: cast plates and frames on two side bars between a fixed head and a follower, closed by a screw, fed through the centre eye, with sight cocks on an open filtrate launder. References: Shriver & Company filter press catalogues; Dehne of Halle press practice; Perry's Chemical Engineers' Handbook, filter presses and cake washing.

**Why it is better than the rung below.** A sand bed has only the weight of its own head pushing the liquid through, so it runs slowly and stops entirely when it blinds. A press puts several atmospheres behind the same cloth, so it filters many times faster per square metre and squeezes the cake far drier, which means less good liquid leaves with the solids. It also washes the cake in place, so a soluble product can be recovered instead of thrown away. The price is a batch cycle: the press must be opened, dropped and closed by hand, and that idle time is what the continuous drum at G3 removes.

**Hero.** The press itself lying east-west across the middle of the pad: a fixed head and a follower on two 4.0 m side bars at 1.1 m, carrying a pack of twenty-four cast plates and frames 0.8 m square, the head and tail castings painted and the pack a ribbed grey-black stack with cloth edges showing between every plate.

**Tall element.** The feed standpipe and pulsation bottle on the west end: a 0.25 m riser to an iron air bottle 0.5 m across whose relief bonnet stands at 5.4 m, with the feed gauge branch below it.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `slurry_in` | [0, 1] | west | in | liquid | 0.65 m | ['black_water', 'sour_water', 'water'] |
| `filtrate_out` | [2, 1] | east | out | liquid | 0.65 m | ['water', 'acid'] |
| `cake_out` | [1, 2] | south | out | bulk | 0.8 m | ['spoil', 'new:filter_cake'] |

**Slot form.** A 2.4 m section carrying a short horizontal press pack on brackets against its outside, the ribbed plate edges and cloth tapes showing between them, a painted head casting facing the stair landing with its closing handwheel at landing height, a row of small sight cocks discharging into a launder that runs down the outside to the chassis base, and a hinged cake table under the pack.

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Plinth and drip trays | carries the press and pump and catches everything that runs off a cloth when the pack is opened | concrete slab 5.6 x 5.6 x 0.3 m with a 0.12 m kerb, two galvanised drip trays 4.2 x 0.6 m under the side bars and a fall to a grated sump at the south-east whose collection is tipped onto the cake table with the next drop, so no solids sit in the floor | concrete, iron | whole footprint less a 0.2 m margin |
| Press frame and closing screw | the hero's backbone: holds the stack shut against the feed pressure and opens it for the cake drop | cast fixed head 1.0 x 1.0 m and a follower on two 0.12 m side bars 4.0 m long between two floor standards, closed by a 0.1 m square-thread screw with a four-arm handwheel at 1.2 m and a tell-tale spring indicator, the head and tail castings painted above their centrelines | iron, blue | centre, long axis east-west, bars at 1.1 m, standards 0-1.6 m |
| Plate and frame pack | the working surface: cloth over ribbed plates, with the frames making the space the cake grows in | twenty-four alternating cast plates and frames 0.8 x 0.8 m and 0.05 m thick hanging by lugs on the side bars, each dressed with a heavy woven filter cloth and a corner eye; the cloth is unbleached jute, pale when new and quickly stained to a dark cake colour, with its edges and tie tapes showing all down the stack | iron, dark | between head and follower, 0.7-1.5 m |
| Feed pump and pulsation bottle | pushes the slurry into the pack and keeps the pressure steady instead of hammering the cloths | twin-ram pump on a bedplate with a 0.5 m ribbed motor and a guarded belt, a suction from the west port at 0.65 m, a 0.25 m riser to a 0.5 m air bottle with a relief bonnet at 5.4 m, a brass pressure gauge at 1.4 m and a black cable on cleats to a cast junction box | iron, brass, cable_black | west end, pump 0.3-1.4 m, riser and bottle 1.4-5.4 m |
| Filtrate launder and outlet | carries the clear liquid away in the open, where a bad cloth shows itself at once as a cloudy cock | open cast launder 0.25 m wide the length of the pack at 0.85 m with a brass sight cock per plate discharging into it, falling east to a 0.15 m outlet pipe and a flange on the east port at 0.65 m | iron, brass | south side of the press, 0.85 m, outlet to the middle of the east edge |
| Cake table and chute | catches the cakes as the plates are drawn back one by one and sends them south | hinged steel table 3.6 x 0.8 m at 0.7 m under the pack, tipping to a covered chute 0.6 m wide falling at 40 degrees to the port mouth at 0.8 m, with a scraper bar and an inspection door | iron | under the pack, table 0.7 m, chute running south to the middle of the south edge |
| Wash and blow-down header | washes the cake in place and blows the last liquid out of it before the press is opened, so the cake leaves dry and the product is not lost | 0.05 m pipe along the north side at 1.6 m with two three-way cocks with lever handles, a small wash tank 0.6 x 0.5 m on a bracket at 2.4 m and a branch into the head casting | iron, brass | north side of the press, 1.6-2.4 m |
| Gauge board and control box | the two numbers of the cycle, feed pressure and filtrate rate, beside the switch that starts the pump | cast board 0.7 x 0.8 m at 1.4 m with two brass pressure gauges and a tell-tale flow indicator, and a grey control box 0.4 x 0.6 m beside it with a lever switch and the cable entering from below | iron, brass, cabinet_grey, cable_black | south-west, facing the south-west camera |
| Plate-shifting rail and working platform | lets one person draw twenty-four heavy plates back along the bars and stand clear of the cake drop | 0.08 m overhead rail 4.0 m long at 2.6 m on two standards with a plain trolley and a hook, and a chequer-plate walkway 3.6 x 0.8 m at 0.45 m along the north side with two steps | iron | over and north of the press, rail at 2.6 m, walkway at 0.45 m |

**Paths.**
- slurry_in (west, 0.65 m) -> Feed pump and pulsation bottle -> riser and air bottle -> centre eye of the Press frame and closing screw -> feed channel through the Plate and frame pack. A Separator's black_water_out docks here, the two modules turned to face each other: Crusher, Separator, Liquid Filter is the Washery pairing.
- Plate and frame pack: liquid passes the cloths and runs down the plate ribs -> sight cocks -> Filtrate launder and outlet -> filtrate_out (east, 0.65 m).
- Wash and blow-down header -> head casting -> Plate and frame pack, at the end of a cycle, then out through the same launder.
- Plate and frame pack opened on the Plate-shifting rail and working platform: cakes drop to the Cake table and chute -> cake_out (south, 0.8 m bulk chute).

**Paint.** painted: the head and tail castings above their centrelines and the pulsation bottle at the top of the riser: the two ends that frame the pack and the one high element, about a sixth of what is seen; plain: side bars, plates and frames, launder, drip trays, cake table and chute, pump bedplate, rail and walkway stay dark iron

**Accents.** cable_black: the pump motor cable on cleats from the bedplate to the cast junction box under the grey control box (TL3 cue, at the only drive); brass: the twenty-four sight cocks down the filtrate launder, the two pressure gauges on the board and the wash cocks

**Moves.** ClosingScrew (the four-arm handwheel is wound to drive the follower along the bars, closing and opening the pack); FeedPump (twin rams stroke steadily and the air bottle takes the pulse out of the line); CakeTable (tips down to shed the cakes into the chute, then springs back level)

**States.** idle: pack closed, rams still, every sight cock dry, the table level and empty; running: rams stroking, all twenty-four cocks running clear into the launder, cloth edges dark and swollen, gauge climbing as the cakes build; blocked: pump stopped with the gauge pinned at the relief setting, cocks barely weeping, the table down and a heap standing at the chute mouth

**Differs from the rung below.** hero changes from a 4.4 m open brick tank to a closed cast-iron stack on 4.0 m side bars with a ram pump beside it: the silhouette goes from a low walled bed to a machine with a 5.4 m riser, 4.2 m to 5.4 m; material era moves from brick, timber and cast iron worked by hand (TL2) to painted castings with a belt-driven motor and a cast junction box (TL3); accent count goes from one (brass) to two (brass and cable), and the module gains industry paint, which G1 has none of; the separation becomes a pressure batch instead of a gravity trickle, so the module gains a closing screw, a cake table and a wash header

**Capital components.** frame, motor, filter_media, piping, moving_parts

**Open questions.**
- Filter cloths are a consumable and the catalogue has Filter Media. Should a press consume Filter Media over time, giving the ladder a running cost that rises with grade, or is cloth wear abstracted into maintenance?
- There is no cloth or media material in the kit, so the cloth here, the drum cover on G3, the membrane skins on G4 and the bags on Particulate Filter G3 all carry a base material with the colour written into the form (the lagging token they used before would have rendered pipe insulation on a filter cloth). A small cloth/media material with a woven finish would serve five components across four modules; is it worth adding to the kit?
- The press is a batch machine: it stops to drop cake. If the simulation models only continuous throughput, G2 will read as simply slower than G3 rather than different in kind. Is a visible cycle (closed, filtering, open, dropping) wanted in the module's state cues, or should batch behaviour stay cosmetic?

## Liquid Filter G3 · Rotary vacuum drum (`liquid_filter_g3`)

liquid_filter · G3 · TL4 · chemistry · module · footprint 3×3, up to 7.0 m

**Role.** Turns the batch into a continuous one: a cloth-covered drum dips through a trough of slurry, vacuum inside it pulls filtrate through the cloth and holds a cake on the outside, the cake is washed and dried as the drum turns and a blade scrapes it off into the chute. Slurry in on the west port, filtrate out on the east, cake south, running without stopping, which is what a refinery or a chlor-alkali plant needs behind a continuous reactor.

**Real machine.** An Oliver continuous rotary vacuum filter of the type Oliver United Filters and later Dorr-Oliver sold from the 1900s through the post-war decades: a horizontal drum in an agitated trough, a segmented rotary valve head giving each sector pick-up, wash, dry and blow-back in turn, vacuum receivers and a wet vacuum pump. References: the Oliver filter as described in Dorr-Oliver Eimco practice; Perry's Chemical Engineers' Handbook, continuous vacuum filtration; Svarovsky, Solid-Liquid Separation, on drum filters and cake washing.

**Why it is better than the rung below.** The press filters hard but only in bursts: every cycle it must be opened, dropped, cloths cleaned and closed, and the cloths wear from handling. The drum does pick-up, wash, dry and discharge at four points around one turn, so every part of the cloth is working all the time and no one handles it. That is several times the throughput per square metre of cloth per day, with a cake washed to a set purity because the wash sprays sit at a fixed angle and the drum speed sets the contact time exactly. It costs a vacuum plant that must run whenever the filter does.

**Hero.** The drum in its trough across the middle of the pad: a 2.4 m diameter cloth-covered drum 3.0 m wide on bearings at 2.2 m, half-buried in a painted trough with a swinging rake agitator, its wet lower quarter dark and its upper surface carrying a pale band of cake that thickens round to the blade.

**Tall element.** The vacuum receivers on their stand at the north-east: two 0.8 m vessels side by side with sight glasses, their painted tops and vent bonnet at 7.0 m over the vacuum pump.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `slurry_in` | [0, 1] | west | in | liquid | 0.65 m | ['black_water', 'sour_water', 'water'] |
| `filtrate_out` | [2, 1] | east | out | liquid | 0.65 m | ['water', 'acid'] |
| `cake_out` | [1, 2] | south | out | bulk | 0.8 m | ['spoil', 'new:filter_cake'] |

**Slot form.** A 2.4 m section with a short cloth-covered drum lying in a painted half-trough clamped to its outside, the segmented valve head and its four bridge pipes facing the stair landing, a doctor blade and a small cake chute under the drum feeding a leg down the outside to the chassis base, and a vacuum line with a colour band running up to the section above.

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Plinth and bund | carries the drum standards, the trough and the vacuum stand, and holds a spill | concrete raft 5.6 x 5.6 x 0.35 m with a 0.2 m kerb, machined pads under the two drum standards and a fall to a grated sump at the south-west whose collection is drawn back into the trough by the slurry pump's flushing line | concrete | whole footprint less a 0.15 m margin |
| Drum and trough | the hero: the cloth surface that makes the cake, and the bath it picks up from | drum 2.4 m diameter x 3.0 m wide, its shell divided into twelve sectors under a caulked filter cloth with wire winding, the cloth a pale woven grey that darkens where the cake rides on it, on two plate standards; a painted trough 3.4 x 1.4 m holding it to the axis, with a swinging rake agitator, an overflow weir and a drain valve | iron, blue, dark | centre, axis east-west at 2.2 m, trough 0.35-2.2 m, drum 1.0-3.4 m |
| Drum drive and valve head | turns the drum slowly and gives each sector vacuum, wash, dry and a blow-back in turn: the part that makes the machine continuous | variable-speed geared drive 0.7 m on the east standard with a yellow mesh guard and a speed handwheel at 1.2 m; on the west trunnion a segmented rotary valve head 0.5 m across with a wear plate, four bridge settings and pipes to the receivers; black cables in conduit to the cabinet | iron, safety_yellow, cable_black | east and west ends of the drum axis at 2.2 m |
| Vacuum receivers and pump | the tall element: pulls the vacuum, separates filtrate from air and holds enough volume that the blow-back does not upset the line | two 0.8 m vessels 2.2 m tall side by side on a steel stand from 4.0 m, each sealed, with a sight glass, a painted top, a float switch and a 0.1 m drain leg to the extraction pump below; a liquid-ring vacuum pump with a 0.75 m motor on a bedplate, a guarded coupling and a vent bonnet at 7.0 m | iron, blue, safety_yellow, AirBand, cable_black | north-east, pump 0.35-1.6 m, receivers 4.0-6.6 m, bonnet at 7.0 m |
| Feed box and slurry pump | keeps the trough at a constant level whatever the line does, because the cake thickness depends on how deep the drum dips | rubber-lined slurry pump with a 0.55 m motor and a guarded coupling on the plinth taking suction from the west port, a 0.15 m rising main with a colour band and a hand valve at 1.2 m, into a steel feed box 0.9 x 0.7 m at 2.6 m with a float-operated overflow back to the pump suction, and a flushing branch to the floor sump | iron, AirBand, safety_yellow, cable_black | west side, pump 0.35-1.5 m, box 2.6-3.3 m |
| Wash spray bar and cloth wash | washes the soluble liquor out of the cake on the drum and washes the cloth clean after the blade so the next pick-up is even, using clarified filtrate taken back off the outlet manifold rather than the dirty feed | two stainless spray bars 3.0 m long, one over the drum at 4.2 m with nine fan nozzles on a pivoting bracket with a scale, one under the drum after the blade at 1.6 m, each with a hand valve and a flow indicator, both fed from a 0.05 m wash branch off the filtrate manifold upstream of the outlet flange with a non-return valve and an isolating cock at 1.2 m | stainless, iron | over and under the drum, north side, 1.6 m and 4.2 m |
| Doctor blade and cake chute | lifts the cake off the cloth at the end of the turn and drops it to the south port | a 3.0 m blade in a hinged holder on a counterweighted arm with a hand screw for the gap at 1.3 m, a blow-back air line to the sector behind it, and a covered chute 0.7 m wide falling at 42 degrees from 2.4 m to the port mouth at 0.8 m with an inspection door | iron, safety_yellow | south-east of the drum, blade at 2.4 m, chute to the middle of the south edge |
| Filtrate manifold and outlet | takes the filtrate off the receivers, breaks the vacuum in a sealed pot with a level-controlled pump and passes it out east at pipe height | 0.2 m pipework with colour bands from both receiver drain legs into a 0.6 m sealed seal pot 1.2 m tall with a sight glass and a float control, a small extraction pump with a guarded coupling that keeps the pot at level against the vacuum above it, a wash branch with a non-return valve, and a flanged outlet on the east port at 0.65 m | iron, AirBand | east side, 0.4-2.0 m |
| Platform, stair and control cabinet | access to the valve head, the spray bar bracket and the receiver glasses, and the panel that sets drum speed and vacuum | open-grid platform 4.4 x 0.9 m at 3.0 m with yellow handrails and kick plates, a 45-degree stair of eight treads at the west end and a caged ladder to the receiver stand; a grey cabinet 0.9 x 1.4 m at 1.5 m with a vacuum gauge, a speed dial and a two-tier stack light at 2.6 m | iron, safety_yellow, cabinet_grey, beacon_green, beacon_amber, cable_black | north of the drum, cabinet at the north-west corner facing the south-west camera, no rail within 1 m of a port |

**Paths.**
- slurry_in (west, 0.65 m) -> Feed box and slurry pump -> feed box overflow -> Drum and trough, held at a constant level by the float. A Separator's black_water_out docks here, the two modules turned to face each other: Crusher, Separator, Liquid Filter is the Washery pairing.
- Drum and trough: vacuum through the cloth builds a cake on the drum -> Drum drive and valve head (pick-up and dry sectors) -> Vacuum receivers and pump -> drain legs -> Filtrate manifold and outlet (sealed seal pot, level-controlled extraction pump) -> filtrate_out (east, 0.65 m).
- Filtrate manifold and outlet -> wash branch with its non-return valve, upstream of the outlet flange -> Wash spray bar and cloth wash -> cake on the drum (wash sector) and the bare cloth under the blade -> the same valve head and receivers, so wash liquor leaves with the filtrate.
- Drum and trough -> blow-back sector -> Doctor blade and cake chute -> cake_out (south, 0.8 m bulk chute).

**Paint.** painted: the trough sides and rim, the two receiver tops on the stand and the feed box: the vessel surfaces above the working line and the one high element, about a fifth of the visible area; plain: drum shell and cloth, standards, valve head, pumps, blade arm, chutes, pipework, platform and plinth stay plain steel and concrete

**Accents.** safety_yellow: the drive guard, the pump coupling guards, the blade arm counterweight and the platform handrails and kick plates, all more than a metre from any port; cable_black: motor and valve cables in conduit from the drive and pumps to the grey cabinet at the north-west corner; AirBand: colour bands on the vacuum lines, the filtrate manifold and the slurry rising main, so three services read apart at a glance; beacon_green and beacon_amber: the two-tier stack light over the control cabinet

**Moves.** Drum (turns slowly and continuously, about one revolution a minute, carrying a pale cake band up from the trough and round to the blade); TroughAgitator (a swinging rake sweeps to and fro through the slurry so the solids never settle out); ValveHead (the bridge ring stays still while the drum ports sweep past it, so each sector picks up, washes, dries and blows back in turn); DoctorBlade (held against the cloth by its counterweight; lifts clear on its hand screw when the cloth is changed)

**States.** idle: drum still with a dry pale band stopped at the blade, no spray, receiver glasses empty, amber lamp lit; running: drum turning, spray fans on the wash sector, the cake band thickening and breaking off at the blade in a steady fall, filtrate visible in both receiver glasses and the extraction pump running, green lamp lit; blocked: drum stopped, spray off, receivers full to the top of their glasses and a heap standing at the chute mouth

**Differs from the rung below.** hero changes from a 4.0 m horizontal plate stack to a 2.4 m drum turning in a trough: the silhouette gains a vacuum stand at 7.0 m instead of a 5.4 m riser, and the machine becomes round rather than linear; material era moves from cast iron and a belt drive (TL3) to post-war painted steel with a variable-speed geared drive, rubber-lined pump, stainless spray bars, yellow guards, pipe colour bands and a stack light (TL4); accent count goes from two to four, and the paint moves up from head castings at chest height to trough rim, feed box and receiver tops; the cycle becomes continuous: the press's closing screw, cake table and manual plate shifting are all replaced by one turning drum and a fixed blade

**Capital components.** vessel, motor, filter_media, moving_parts, piping, compressor

**Open questions.**
- The vacuum pump is a real machine with a real power draw that never appears at the edge, because electricity is never a visible connection. Confirm that a module may contain a vacuum plant of this size without any hint at the edge, or whether it should be a separate Vacuum Pump module bolted alongside (the Ventilation ladder already ends in one).
- Cake wash produces a wash liquor that is not the same thing as the mother filtrate, and both still leave through one port. If the recipes ever want them apart, a second filtrate outlet banks with this one into a pipe area on the east edge; the wash water itself is taken back off the manifold, so the rung needs no clean-water port.

## Liquid Filter G4 · Membrane (`liquid_filter_g4`)

liquid_filter · G4 · TL5 · chemistry · module · footprint 3×3, up to 8.0 m

**Role.** Separates at a scale no cloth reaches: pressure drives the liquid through a polymer skin with pores measured in nanometres, so dissolved salts and the finest colloids stay behind. This is the rung that makes ultrapure water for the fab, polishes brine before the Electrolyser and recovers product from streams the drum would pass straight through. Feed in on the west port; permeate and the concentrated reject leave together on the east, banked as two outlets of one class, because what a membrane rejects is dissolved and there is no cake on this rung at all.

**Real machine.** A spiral-wound reverse-osmosis and ultrafiltration skid of the kind built since the 1970s on the asymmetric membrane Loeb and Sourirajan made in 1960: pressure vessels racked in tiers, a high-pressure feed pump, cartridge prefilters, an energy-recovery device on the reject and a clean-in-place set. References: Loeb and Sourirajan's asymmetric cellulose acetate membrane (1960); Dow FilmTec spiral element data sheets; AWWA Manual M53, membrane treatment processes.

**Why it is better than the rung below.** Every rung below strains by size down to about a micrometre and passes everything smaller, so anything dissolved leaves with the filtrate. A membrane works three orders of magnitude finer and rejects dissolved salts themselves, which is the difference between clean water and ultrapure water, and between brine and brine a cell can use. It is also the only rung that concentrates a product rather than only clarifying a liquid, which is why its reject is worth a connection of its own instead of a chute. What it costs is pressure and care: the feed must be prefiltered or the elements foul, cleaning is a scheduled chemical wash, and elements are replaced rather than repaired.

**Hero.** Three tiers of membrane pressure vessels racked across the middle of the pad: eighteen white composite tubes 0.22 m across and 1.2 m long lying north-south in a stainless rack, six to a tier at 2.0, 3.0 and 4.0 m, their stainless caps and swing bolts facing the north walkway and their looping interconnectors and permeate take-offs facing south, so the south-west camera reads a grid of tube ends over the permeate manifold.

**Tall element.** The vent and sampling mast at the north-east: a 0.4 m stainless column carrying the air break, the sample coupons and a teal light band, its slim beacon at 8.0 m.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `slurry_in` | [0, 1] | west | in | liquid | 0.65 m | ['black_water', 'sour_water', 'water'] |

**Connector areas.** Each stub is routed independently; slots are row-major and remain stable.

| Area / connection | Tile | Edge | Kind | Class | Slot | Height | Carries |
|---|---|---|---|---|---|---|---|
| `filtrate_area.filtrate_out` | [2, 1] | east | out | liquid | row 0, column 0 | 0.65 m | ['water', 'ultrapure_water', 'acid'] |
| `filtrate_area.brine_out` | [2, 1] | east | out | liquid | row 0, column 1 | 0.65 m | ['new:brine', 'industrial_salt', 'acid'] |

**Slot form.** A 2.4 m stainless section with three short membrane vessels clamped horizontally around its outside, their swing-bolt caps facing the stair landing with pull space in front of them, a small permeate manifold with sample cocks and a conductivity cell at landing height, a brine take-off with a sight tube below it, a teal strip at the base of the manway and a cleaning-return quill beside it.

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Plinth and bund | carries the rack and the skids, and contains a cleaning chemical spill as well as a water one | concrete raft 5.6 x 5.6 x 0.35 m with a 0.2 m kerb all round, chemical-resistant lining under the cleaning skid and a fall to a grated sump at the south-west that is pumped back into the cleaning tank, since what collects there is wash liquor rather than solids | concrete | whole footprint less a 0.15 m margin |
| Membrane racks | the hero: hold the elements in series so the feed crosses every skin at working pressure, and let one be drawn without disturbing its neighbours | stainless frame 4.6 x 1.6 m and 4.6 m tall carrying eighteen single-element composite pressure vessels 0.22 m x 1.2 m lying north-south on 0.75 m centres, six to a tier, each in white-grey composite with a swing-bolt cap and a lifting handle at its north end, a permeate take-off and a looping interconnector at its south end and a numbered tag; 1.3 m of clear pull in front of every cap, over the walkway; a painted header band along the top tier | stainless, blue, CasingGrey | centre, tubes north-south, tiers at 2.0, 3.0 and 4.0 m, caps on the north face |
| High-pressure feed pump | makes the pressure the separation runs on, and is the only heavy machine on the pad | multistage centrifugal pump with a 1.2 m light grey casing and a finned motor on a stainless bedplate, a guarded coupling, a suction strainer with a swing-bolt cover, and a discharge manifold with a colour band, a slow-opening valve at 1.3 m and a spring relief valve set above working pressure whose discharge is piped down to the bund in sight of the walkway | CasingGrey, stainless, safety_yellow, AirBand, cable_black | west end, 0.35-1.8 m |
| Prefilter housings | takes out anything coarse enough to cut or foul an element; the cheap part that protects the expensive part | two stainless cartridge housings 0.35 m across and 1.4 m tall on a bracket, each holding wound white cartridges behind a swing-bolt lid, with a vent valve, a differential gauge between them and a drain to the bund | stainless, glass | west of the rack, 0.8-2.2 m |
| Permeate manifold and instrument rack | collects permeate from every vessel and proves it is clean before it leaves: the one measurement that says a membrane has failed | 0.15 m stainless manifold along the south face at 1.8 m with eighteen small take-offs, sample cocks with glass funnels, a conductivity cell and a flow indicator on a light grey instrument rack at 1.4 m, and a flanged outlet on the east permeate stub at 0.65 m | stainless, CasingGrey, glass, led_teal | south face of the rack, 1.4-1.8 m, outlet to the middle of the east edge |
| Reject loop and brine outlet | recovers the pressure in the reject stream and passes the concentrate out as a liquid, which is the only honest thing to do with dissolved salt | an energy-recovery turbine 0.5 m coupled back to the pump shaft with a guarded jackshaft, a 0.12 m reject line with a colour band and a throttling valve with a scale at 1.3 m, a 0.8 m break tank 1.2 m tall with a level window, a conductivity cell and a sample cock, and a short outlet to the east brine stub at 1.25 m; no part of the reject returns to the pump suction, so what the membrane rejects leaves the module | stainless, CasingGrey, glass, safety_yellow, AirBand, cable_black | east of the rack, turbine 0.6-1.4 m, break tank 0.4-1.6 m, outlet along the east edge |
| Cleaning skid | washes the elements chemically on a schedule, which is how a membrane plant stays alive | bunded stainless skid 1.8 x 1.0 m with a 1.0 m mixing tank with a level window, a small circulation pump, two dosing drums with sight tubes behind a lockable light grey door and yellow hazard edging on the kerb | stainless, CasingGrey, safety_yellow, glass | north-west, 0.4-2.0 m |
| Vent and sampling mast | the tall element: breaks the vacuum on drain-down, vents the cleaning tank and carries sample coupons an operator can pull without opening a vessel | 0.4 m stainless column from the plinth to 7.4 m with an air break and a vent bonnet, two sample coupon holders at 2.0 m, a teal light band up the south face and a slim beacon at 8.0 m | stainless, led_teal, beacon_green, beacon_red | north-east corner, 0.4-8.0 m |
| Walkway, stair and control cabinet | access along all three tiers for cap opening, element changes and interconnectors, and the panel that holds pressure, flow and permeate quality | stainless-grid walkway 4.6 x 0.9 m at 2.4 m on the north face with tubular rails and a yellow kick plate, a 45-degree stair of seven treads at the west end and a short upper landing at 4.4 m, both wide enough to draw a 1.0 m element straight out of its cap; a light grey cabinet 1.0 x 1.6 m at 1.5 m with a teal edge strip and three dials | stainless, CasingGrey, safety_yellow, led_teal, cable_black | north of the rack, cabinet at the west end facing the south-west camera |

**Paths.**
- slurry_in (west, 0.65 m) -> Prefilter housings -> High-pressure feed pump (relief valve on the discharge manifold) -> first tier of the Membrane racks, then in series through the second and third tiers. A Separator's black_water_out or a Contactor's liquid outlet docks here, the two modules turned to face each other: Separator, Contactor and Liquid Filter are the brine prep of a chlor-alkali plant, as Crusher, Separator and Liquid Filter are the Washery.
- Membrane racks: permeate leaves every vessel through its take-off -> Permeate manifold and instrument rack (conductivity cell and sample cocks) -> filtrate_area.filtrate_out (east, upper stub).
- Membrane racks: reject leaves the last tier -> Reject loop and brine outlet -> energy-recovery turbine -> throttling valve -> break tank -> filtrate_area.brine_out (east, lower stub), which is the polished brine an Electrolyser takes.
- Cleaning skid -> mixing tank and circulation pump -> Membrane racks on a wash cycle -> back to the skid; the Vent and sampling mast breaks the vacuum when the rack is drained down.

**Paint.** painted: the header band along the top tier of the rack: one narrow high stripe across the widest face, about a tenth of the visible area, which keeps eighteen white tubes and stainless steel reading as what they are; plain: vessels, rack frame, manifolds, pump casing, prefilters, cleaning skid, break tank, mast, walkway and plinth stay white composite, stainless, light grey and concrete

**Accents.** led_teal: the band up the south face of the mast, the edge strip on the control cabinet and the lit rim of the instrument rack; safety_yellow: the pump and jackshaft coupling guards, the walkway kick plate and the hazard edging on the cleaning bund, all more than a metre from any port; cable_black: motor cables in a stainless tray from the pump and the turbine along the rack base to the cabinet; AirBand: colour bands on the high-pressure discharge, the reject line and the cleaning return, so three duties read apart; beacon_green and beacon_red: the slim beacon at the top of the mast

**Moves.** FeedPump (runs continuously; the slow-opening valve on its discharge takes several seconds to travel on start-up); RecoveryTurbine (turns with the reject flow, visibly coupled back to the pump); CleaningPump (runs only on a wash cycle, when the rack's flow reverses and the tank level falls); VesselCaps (one cap swings open and its element is drawn out over the walkway when an element is changed; shut and bolted while the rack is live)

**States.** idle: pump still, no flow in the sample funnels, break tank level low, teal band dim, beacon dark, tubes dry-looking at their caps; running: pump running, every sample cock trickling clear, the conductivity dial low and steady, a steady stream in the break tank window, teal band lit and the beacon green; blocked: pump stopped against a closed valve, permeate funnels dry, the differential gauge across the prefilters pinned, the break tank full to its window and the beacon red

**Differs from the rung below.** hero changes from one 2.4 m drum in a trough to eighteen short pressure vessels in three tiers: the machine stops looking like a vessel and starts looking like a rack, and height goes 7.0 m to 8.0 m; material era moves from post-war painted steel with a vacuum plant (TL4) to stainless, white composite vessels, light grey casings, glass sight elements and teal light bands (TL5); accent count goes from four to five, with a teal band and beacon replacing the stack light, and the paint shrinks to a single header stripe; the separation moves from cake filtration to pressure-driven membranes, so the trough, the doctor blade, the whole vacuum set and the cake chute itself are gone: this is the one rung of the ladder that sends nothing out as a solid

**Capital components.** filter_media, motor, piping, frame, vessel, electrical_components

**Open questions.**
- Membrane elements are replaced, not cleaned forever. Should this rung consume Filter Media on a schedule (a real running cost that separates it from the cloth rungs), or is element life folded into maintenance like everything else?
- brine_out carries new:brine, which the catalogue lacks, alongside industrial_salt and acid. Condenser G2's coolant connection wants the same good. Add brine once for both, or is concentrated brine simply Industrial Salt in solution?
- Dropping cake_out leaves this rung without the ladder's bulk connection. If a G3 is ever replaced in place by a G4, the chute run the player had drawn has nowhere to land. Confirm that a rung may retire a connection, or the upgrade needs to warn before it is built.

## Particulate Filter G1 · Baffle and settling chamber (`particulate_filter_g1`)

particulate_filter · G1 · TL2 · chemistry · module · footprint 3×3, up to 3.6 m

**Role.** The first thing put in a dirty gas line: a brick box wide enough to slow the gas down, with baffles to knock the grit out of it. Sits between a Retort or Burner flue and the Condenser, so the heavy carry-over drops here instead of in the machines downstream, and the grit leaves as a bulk by-product on the south chute. Not efficient, but it is buildable on the first day of a gas works and it saves the condenser.

**Real machine.** A brick dust chamber of the kind every gasworks and boiler house built into its flue between about 1830 and 1880: a widened brick box on a sloping floor, staggered cast-iron baffle plates hung from rails, wedge-fastened cleaning doors and a hopper with a slide gate. References: Newbigging, Handbook for Gas Engineers and Managers, on settling boxes and flue dust; Babcock & Wilcox, 'Steam', dust chambers in boiler flues; Perry's Chemical Engineers' Handbook, gravity settling chambers.

**Why it is better than the rung below.** With nothing in the line, every grain the retort throws goes into the condenser and the contactor, fouls the tubes and the media and ends up in the tar. This rung exploits the one thing that costs nothing: make the duct wide and the gas slows, and anything heavy enough falls out of it. The baffles add a change of direction so grit hits a plate and drops. It catches only the coarse stuff, roughly the grains above a tenth of a millimetre, and it does it in a box the size of a room, which is exactly why the cyclone at G2 is worth building.

**Hero.** A low brick chamber filling most of the pad: 4.6 x 3.4 m outside, walls 0.35 m thick rising to a shallow arched crown at 2.2 m, banded by four iron tie rods with cast plate washers, with two wedge-fastened cleaning doors facing south-west.

**Tall element.** The outlet breeching hood on the east end: brickwork carried up to an iron bonnet whose crown stands at 3.6 m before the duct turns down to the port, the only part that rises above the chamber.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `gas_in` | [0, 1] | west | in | gas | 0.45 m | ['coal_gas'] |
| `gas_out` | [2, 1] | east | out | gas | 0.45 m | ['coal_gas'] |
| `dust_out` | [1, 2] | south | out | bulk | 0.8 m | ['new:fly_ash'] |

**Slot form.** A 2.4 m section with a plain widened belly and two staggered baffle shelves showing through a large hinged inspection door on the west face, a sloping dust shelf feeding a short leg pipe down the outside of the sections below it to the chassis base, wedge fastenings round the door and a U-tube draught gauge on a bracket beside the manway.

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Foundation and brick chamber | the hero: the wide slow volume the grit falls out of, the sloping floor that feeds it to the hopper, and the doors a man rakes it through | concrete raft 5.6 x 5.6 x 0.3 m carrying a brick box 4.6 x 3.4 m outside with 0.35 m walls, a shallow arched crown at 2.2 m, four iron tie rods with cast plate washers on the north and south faces, and a floor sloped 1 in 6 from both ends to a central slot; two wedge-fastened cast-iron doors 0.7 x 0.8 m in iron frames with rope gaskets at 0.9-1.7 m on the south face, with a rack of four long poking bars with ring handles clipped to the brickwork at 1.2 m between them | concrete, brick, iron | whole footprint less a 0.3 m margin, 0-2.2 m; doors south-west and south-east facing the standing platform |
| Baffle plates | turn the gas twice so grit strikes a plate and falls, instead of riding straight through | three staggered cast-iron plates 1.6 x 1.2 m and 0.03 m thick hung from two iron rails under the crown, each covering a little over half the width, with lifting lugs so a plate can be drawn out | iron | inside the chamber, hanging 0.9-2.1 m, spaced 1.1 m apart along the east-west axis |
| Inlet throat and damper | brings dirty gas in from the west port and lets the flow be shut off for cleaning | brick throat 0.5 x 0.4 m from the west port at 0.45 m opening into the chamber through a splayed mouth, with a cast-iron damper plate on a quadrant lever at 1.2 m and a small sighting port with a hinged cover | brick, iron | west end, 0.4-0.9 m |
| Outlet throat and breeching hood | the tall element: takes the cleaned gas off the top of the chamber, where the dust is not, and returns it to pipe height on the east | brick throat rising from the crown into an iron bonnet 0.8 x 0.6 m at 3.6 m, then a 0.34 m cast pipe turning down the east face to a flange at 0.45 m, with a second damper on a quadrant at 1.3 m | brick, iron | east end, 2.2-3.6 m then down to 0.45 m |
| Dust hopper, gate and chute | collects what falls, keeps the gas side sealed under a head of dust and sends the grit to the south port | brick hopper 1.8 x 0.9 m narrowing to a 0.3 m mouth under the floor slot, an iron slide gate on a rack and pinion with a wheel at 1.0 m, and a covered iron chute 0.5 m wide falling at 38 degrees to the port mouth at 0.8 m | brick, iron | centre-south under the chamber floor, 0.3-1.2 m, chute to the middle of the south edge |
| Draught gauge board | shows the pull across the chamber, which is how an operator knows the baffles are loading up | cast-iron board 0.5 x 0.7 m at 1.4 m with two U-tube manometers in brass cases and small impulse pipes to the inlet and outlet throats | iron, brass | south-west corner, facing the south-west camera |
| Steps and standing platform | gets a man up to the doors and the hopper gate without a ladder, carrying a full rake | four brick steps 1.0 m wide to a planked platform 2.4 x 0.9 m at 0.9 m on timber sleepers, with a plain iron rail on the outer edge | brick, wood, iron | south side along the cleaning doors, 0-0.9 m |

**Paths.**
- gas_in (west, 0.45 m) -> Inlet throat and damper -> splayed mouth -> Foundation and brick chamber, where the gas slows and turns past the Baffle plates -> Outlet throat and breeching hood -> east downcomer -> gas_out (east, 0.45 m). Docks a Retort gas_out on the west and a Condenser gas_in on the east, in one straight line.
- Grit knocked off the Baffle plates and dropped on the sloped floor -> floor slot -> Dust hopper, gate and chute -> slide gate -> dust_out (south, 0.8 m bulk chute). The two doors in the chamber wall are where the shelves and the hopper throat are raked out by hand.

**Paint.** painted: ; plain: brick chamber, hopper and steps, cast-iron baffles, doors, dampers, bonnet and chute, planked platform; none_reason: TL2 allows at most a tenth paint and a flue dust chamber of this era was brickwork and soot; the first painted element on this ladder is the pair of cyclone barrels at G2, which is one of the three things that tell the two rungs apart.

**Accents.** brass: the two manometer cases on the draught gauge board at the south-west corner, the only bright metal on the module

**Moves.** Dampers (each plate swings through a quarter turn on its lever when the chamber is isolated for cleaning); HopperGate (wound open for a few seconds to drop dust down the chute, then wound shut to keep the seal); CleaningDoors (swing out against their wedges when the chamber is raked; shut and wedged while it runs)

**States.** idle: dampers across, doors wedged shut, no haze in the sighting port, manometers level; running: a dark haze visible through the inlet sighting port, both manometers standing apart, a faint fall of grit at the chute mouth when the gate is drawn; blocked: manometers pinned apart, the hopper gate standing open with nothing moving and a heap at the chute mouth where the port has nowhere to take it

**Differs from the rung below.** first rung

**Capital components.** brick, frame, piping

**Open questions.**
- This rung is a brick box with no moving parts to speak of and the lowest efficiency on the ladder. Confirm it should be buildable at all, rather than being the free behaviour of an unfiltered flue, with the ladder starting at the cyclone.
- The dust leaves as fly ash here and as coke breeze or ore fines elsewhere, exactly as the worked example asks. One waste good or several is a decision the whole ladder shares; it is listed once here and once on G2 rather than four times.

## Particulate Filter G2 · Cyclone (`particulate_filter_g2`)

particulate_filter · G2 · TL3 · chemistry · module · footprint 3×3, up to 7.5 m

**Role.** Takes dust out of a gas stream without any filter medium. Sits in the gas line between a Retort or Burner flue and the Condenser or Contactor, so tar and liquor come out cleaner and downstream media last longer; the dust leaves as a bulk by-product (fly ash, coke breeze, ore fines).

**Real machine.** Twin reverse-flow cyclone separators of the Morse (1886) and Knickerbocker pattern as built into gasworks and cement plants about 1900-1930: tangential rectangular inlet, cylindrical barrel, long cone, vortex finder, dust hopper with a rotary or flap valve. References: Stairmand high-efficiency cyclone proportions (1951); Perry's Chemical Engineers' Handbook, gas-solids separation; Babcock & Wilcox 'Steam', flue dust collectors.

**Why it is better than the rung below.** G1 baffles only drop the coarse grit that falls out when the gas slows. A cyclone spins the gas so dust is thrown to the wall at many times gravity: it catches most particles above about 10 micrometres with no media to replace, at the price of a pressure drop the exhauster has to make up. Two smaller cyclones in parallel beat one large one, which is why the rung shows a pair.

**Hero.** Two riveted steel cyclones side by side on a braced steel frame in the middle of the pad: barrels 1.1 m across and 1.6 m tall over 2.6 m cones, tops at 6.2 m, turned so both cones and the shared dust hopper face the south-west camera.

**Tall element.** The clean-gas riser: both vortex finders join a 0.5 m header above the barrels and drop down the east side; its top bend at 7.2 m is the far-zoom cue.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `gas_in` | [0, 1] | west | in | gas | 0.45 m | ['coal_gas'] |
| `gas_out` | [2, 1] | east | out | gas | 0.45 m | ['coal_gas'] |
| `dust_out` | [1, 2] | south | out | bulk | 0.8 m | ['new:fly_ash'] |

**Slot form.** A 2.4 m section with four small multiclone inlets showing as a ring of rectangular doors, a dust-leg pipe running down the outside of the sections below it to the chassis base, and a draught gauge by the manway.

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Plinth and support frame | concrete pad carrying four braced columns that hold both cyclones by ring girders at the barrel-cone joint, so the cones hang free to expand | slab 5.4 x 5.4 x 0.25 m with four raised pads; four riveted angle columns 0.2 m square, 3.6 m tall, with a ring girder per cyclone | concrete, iron | whole footprint less a 0.3 m margin; columns on a 3.0 x 1.8 m rectangle, long axis north-south |
| Cyclone barrels | spin the gas; the painted upper shells | two riveted cylinders 1.1 m diameter x 1.6 m, flat tops with bolted covers | blue | centre, side by side north and south, 4.6-6.2 m |
| Cones | carry the dust spiral down to the hopper | two riveted cones 1.1 m to 0.3 m over 2.6 m with three stiffening bands | iron | under each barrel, 2.0-4.6 m |
| Inlet manifold | brings dusty gas up from the west port and splits it into the two tangential inlets | 0.34 m flanged pipe rising from 0.45 m to 5.4 m, then a Y-piece into two rectangular tangential inlets 0.5 x 0.25 m with a cleaning door on each | iron | west side, riser 0.6 m inside the west edge |
| Clean-gas header | collects clean gas from both vortex finders and returns it to pipe height | 0.3 m vortex finders into a 0.5 m header at 7.0 m, downcomer on the east side to a flange at 0.45 m, one butterfly damper with a quadrant lever at 1.3 m | iron | over the barrels, then down the east side |
| Dust hopper and chute | collects dust from both cones, seals the gas side with a double flap valve and carries it to the south port | pyramid hopper 1.6 x 0.9 m to a 0.3 m outlet with a poke hole, counterweighted double flap valve, then a covered chute 0.5 m wide falling at 40 degrees to the port mouth | iron | under the cones 1.0-2.0 m, then south to the middle of the south edge |
| Access platform | reach to the inlet cleaning doors and barrel covers | open-grid platform 2.6 x 0.9 m at 4.4 m with a plain iron handrail and a straight ladder with a safety hoop | iron | north side of the frame; ladder on the north-east column |
| Draught gauge board | shows the pressure drop across the cyclones, the one number an operator watches | cast-iron board 0.6 x 0.8 m at 1.4 m with two U-tube manometers in brass cases and impulse lines to inlet and outlet | iron, brass | south-west column, facing south-west |
| Rapper drive | a small motor-driven cam knocks the cones so dust does not hang up; the only electrical item | 0.3 m ribbed motor on a bracket with a cam and two spring hammers against the cone bands; a black cable on cleats runs down the column to a cast junction box at 1.2 m | iron, cable_black | on the frame between the cones at 3.2 m; junction box on the north-west column |

**Paths.**
- gas_in (west, 0.45 m) -> Inlet manifold riser -> Y-piece -> two tangential inlets -> Cyclone barrels -> vortex finders -> Clean-gas header -> east downcomer -> gas_out (east, 0.45 m). Docks a Retort gas_out (east, 0.45 m) on the west and a Condenser gas_in (west, 0.45 m) on the east, in one straight line.
- Cyclone barrels -> Cones -> Dust hopper and chute (flap valve seals the gas side) -> dust_out (south, 0.8 m bulk chute).

**Paint.** painted: the two cyclone barrels and their top covers (upper third of the machine, facing every camera); plain: cones, frame, manifold, header, hopper, chute and platform stay black iron

**Accents.** cable_black: the rapper motor cable and junction box on the north-west column (TL3 cue, near the only drive); brass: the two manometer cases on the gauge board

**Moves.** Rapper (cam turns and the two hammers tap the cones about once a second while running); FlapValve (upper and lower flaps open in turn every few seconds when dust is being discharged)

**States.** idle: rapper and flaps still; running: rapper tapping, flaps cycling, a thin dust fall in the chute; blocked: flaps held shut and a heap showing at the chute mouth when the dust port has nowhere to go

**Differs from the rung below.** hero changes from a low brick settling chamber (G1) to two tall steel cyclones: height 3 m to 6.2 m; material era moves from brick and cast iron (TL2) to riveted steel with the first electric drive (TL3); gains a painted element (the barrels) and the cable accent; G1 has neither

**Capital components.** frame, piping, motor

**Open questions.**
- Should the dust leave as a named good per source (fly ash, coke breeze) or as one 'dust' waste good?
- Gas ports at 0.45 m keep the Retort-Condenser line straight; a flue-gas variant at the 3.2 m exhaust tier would need a second contract.

## Particulate Filter G3 · Bag house (`particulate_filter_g3`)

particulate_filter · G3 · TL4 · chemistry · module · footprint 3×3, up to 9.2 m

**Role.** Puts a fabric in the gas path instead of relying on inertia: the gas passes through ninety-six felted bags, the dust builds a cake on them and the cake does most of the filtering, so the stream leaving is clean enough for a Cleanroom's supply or a Contactor's catalyst. Two compartments so one can be shaken off-line while the other keeps filtering. Gas west and east at pipe height, dust south on the chute, as on every rung of this ladder.

**Real machine.** A two-compartment shaker and reverse-air fabric filter of the sort American Air Filter and Wheelabrator built for foundries, cement works and boiler houses between about 1950 and 1975: a bolted steel casing on a frame, a tube sheet with snap-band thimbles, felted bags on a shaker bar, poppet dampers to isolate a compartment, twin hoppers with a screw conveyor and a rotary airlock. References: American Air Filter fabric-filter practice; Wheelabrator dust collectors; Perry's Chemical Engineers' Handbook, fabric filters and air-to-cloth ratios.

**Why it is better than the rung below.** A cyclone throws dust outward, so its grip falls away with particle size and below about ten micrometres most of the load goes straight through. A fabric filter strains instead, and the dust cake it builds is a finer filter than the cloth itself, so it takes out nearly everything down to a micrometre and holds that efficiency all day. The price is a bigger pressure drop, a casing an order of magnitude larger than the cyclone pair, and bags that must be shaken and eventually replaced. Two compartments are what let that cleaning happen without stopping the plant.

**Hero.** The bag house casing standing over the pad on its frame: two bolted-panel compartments together 4.6 x 2.6 m and 3.4 m tall, floors at 4.0 m and the tube sheet closing them at 7.4 m, with the top metre of the casing painted and the rest plain, and a hinged access door and a small sighting window on each compartment facing south-west.

**Tall element.** The clean-gas riser off the top plenum: a 0.5 m duct rising to a bend at 9.2 m before it turns down the east face to the port, with the differential-pressure impulse line clipped up its side.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `gas_in` | [0, 1] | west | in | gas | 0.45 m | ['coal_gas'] |
| `gas_out` | [2, 1] | east | out | gas | 0.45 m | ['coal_gas'] |
| `dust_out` | [1, 2] | south | out | bulk | 0.8 m | ['new:fly_ash'] |

**Slot form.** A 2.4 m section with a ring of short filter bags hanging from a tube sheet visible through a hinged media hatch on the west face, a snap-band clamp row just under the top flange, a small shaker crank and its guard on the section lid, a dust leg with a rotary airlock running down the outside to the chassis base and a differential gauge beside the manway.

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Plinth and support frame | carries the casing high enough that both hoppers and the screw run clear underneath | concrete raft 5.6 x 5.6 x 0.35 m with four pads, and four braced steel columns 0.25 m square 4.0 m tall with cross-bracing on the north and east faces and a cross-beam grillage under the hoppers | concrete, iron | whole footprint less a 0.25 m margin; columns on a 4.0 x 2.2 m rectangle, 0-4.0 m |
| Bag house casing | the hero: the two-compartment box that holds the bags, the tube sheet and the dirty and clean plenums apart | bolted steel panel casing 4.6 x 2.6 m and 3.4 m tall in two compartments with a central division plate, a horizontal tube sheet closing the top of both at 7.4 m, a hinged access door 0.8 x 1.6 m and a sighting window on each compartment, painted for the top 1.0 m under the tube sheet and plain below | iron, blue | centre on the frame, 4.0-7.4 m |
| Bags and tube sheet | the working surface: ninety-six felted bags on wire cages, hung from snap bands in the tube sheet that closes the casing, holding the dust cake that does the real filtering | tube sheet drilled with ninety-six 0.15 m thimbles at 7.4 m, bags 0.15 m across and 3.0 m long on wire cages hanging 4.4-7.4 m inside the casing below it, tops clamped in snap bands, felt a pale grey turning soot-dark toward the bottom; a bag and its cage are drawn straight up through its thimble from the clean plenum with the bolted covers off, so nobody enters the dirty side to change one | dark, iron | inside the casing, hanging from the tube sheet at 7.4 m down to 4.4 m |
| Shaker gear and dampers | cleans one compartment at a time: a poppet damper isolates it and a motor-driven shaker bar rocks the bag tops so the cake falls into the hopper | 0.55 m geared motor with a crank and a shaker bar over each compartment on the plenum roof under a yellow guard, their lift rods passing through sealed sleeves to the bag-top frames; two 0.5 m poppet dampers standing in the clean plenum on the clean side of each compartment with geared electric actuators and position flags on the plenum roof; cables in conduit down the north-east column | iron, safety_yellow, cable_black | shaker gear on the plenum roof 8.3-8.9 m, poppet dampers in the clean plenum at 7.8 m with their actuators above |
| Inlet plenum and dampers | brings the dirty gas up from the west port and splits it into the two hoppers so the dust enters below the bags, not on top of them | 0.45 m duct with a colour band rising from the west port at 0.45 m to 3.4 m, a splitter box with a hand damper and quadrant at 1.4 m, and two 0.35 m branches entering the hopper sides through splayed inlet boxes with wear plates | iron, AirBand | west face, riser 0.5 m inside the west edge, branches at 3.4-4.2 m |
| Clean-gas plenum and riser | the tall element: collects what has passed the bags and returns it to pipe height on the east | clean plenum 4.6 x 2.6 x 0.9 m above the tube sheet with two bolted inspection covers big enough to draw a bag through, a 0.5 m riser to a bend at 9.2 m, then a downcomer on the east face to a flange at 0.45 m with a butterfly damper and quadrant at 1.3 m | iron, blue | over the tube sheet 7.4-8.3 m, riser to 9.2 m, downcomer on the east face |
| Hoppers, screw conveyor and chute | takes the shaken-off cake from both compartments, moves it to one point and passes it out while holding the gas seal | two pyramid hoppers 2.2 x 2.4 m at 60 degrees to 0.3 m outlets with poke doors, a 0.3 m screw conveyor in a covered trough 4.2 m long with a geared drive under a guard, a rotary airlock valve, and a covered chute 0.6 m wide falling at 42 degrees to the port mouth at 0.8 m | iron, safety_yellow, cable_black | under the casing 1.6-4.0 m, screw at 1.5 m, chute south to the middle of the south edge |
| Platforms, stair and ladder | access to both access doors, the tube sheet covers and the shaker gear on top | open-grid platform 4.8 x 0.9 m at 4.2 m along the north face with yellow handrails and kick plates, a 45-degree stair of eleven treads from the floor, and a caged ladder from the platform to a top landing 2.4 x 0.9 m at 8.3 m on the plenum roof, where the inspection covers and the shaker gear are | iron, safety_yellow | north and east faces, no rail within 1 m of a port |
| Draught gauge and control cabinet | the number that runs a bag house: the pressure drop across the bags, which says whether they are loading, clean or torn, beside the switch for the shaker | grey cabinet 0.8 x 1.2 m at 1.5 m with a large differential-pressure gauge, a compartment selector, a cycle timer dial and a two-tier stack light at 2.7 m, with impulse lines running up to the dirty and clean plenums | iron, cabinet_grey, beacon_green, beacon_amber, cable_black | south-west column, facing the south-west camera |

**Paths.**
- gas_in (west, 0.45 m) -> Inlet plenum and dampers -> splitter box -> two branches into the hopper sides of the Bag house casing -> up through the Bags and tube sheet, leaving the dust cake on the outside of the bags -> clean side.
- Bags and tube sheet -> Clean-gas plenum and riser -> bend at 9.2 m -> east downcomer -> gas_out (east, 0.45 m). Docks a Retort or Burner line on the west and a Condenser or Contactor on the east, in the same straight line as G1 and G2.
- Shaker gear and dampers: a poppet damper drops to take one compartment off the clean plenum, the shaker bar rocks the bag tops and the cake falls -> Hoppers, screw conveyor and chute -> rotary airlock -> dust_out (south, 0.8 m bulk chute).

**Paint.** painted: the clean-gas plenum with the first section of its riser and the top 1.0 m of the casing under the tube sheet: a high band on a tall box, seen from every camera and from the strategy view, about a fifth of the visible area; plain: the rest of the casing, frame and columns, hoppers, screw trough, inlet ducting, chute, platforms and plinth stay plain steel and concrete

**Accents.** safety_yellow: the shaker guards, the screw drive guard and the platform handrails and kick plates, all more than a metre from any port; cable_black: the shaker, damper-actuator and screw motor cables in conduit down the north-east column to the grey cabinet; AirBand: a colour band on the dirty-gas riser, so dirty gas reads apart from clean at a glance; beacon_green and beacon_amber: the two-tier stack light over the control cabinet, amber while a compartment is shaking

**Moves.** ShakerBars (one bar at a time rocks the bag tops through a short fast throw for a few seconds, and the bags visibly ripple); PoppetDampers (one drops and lifts on its geared actuator to take its compartment off line, its position flag turning with it); DustScrew (turns steadily whenever dust is being discharged, feeding the rotary airlock); RotaryAirlock (turns slowly and continuously, dropping a pocket of dust into the chute at each vane)

**States.** idle: shakers still, dampers open, differential gauge near zero, screw stopped, green lamp dark; running: a steady differential on the gauge climbing slowly between cleans, screw and airlock turning with a thin dust fall in the chute, green lamp lit; amber while a compartment shakes and its bags ripple; blocked: differential gauge pinned high, both dampers shut, screw stopped with the trough full and a heap standing at the chute mouth

**Differs from the rung below.** hero changes from two 1.1 m cyclone barrels on an open frame to a 4.6 m bolted casing carried at 4.0 m: the machine goes from open steelwork you can see through to a solid box, and height goes 7.5 m to 9.2 m; material era moves from riveted steel with one small motor (TL3) to post-war painted panel steel with a geared shaker, electrically actuated poppet dampers, yellow guards and rails, a pipe colour band and a stack light (TL4); accent count goes from two to four, and the paint moves from two small barrels to the clean-gas plenum and the top of the casing; gains a consumable and a cleaning cycle: ninety-six bags, a shaker, two compartments and a screw conveyor, where the cyclone had no medium at all

**Capital components.** frame, filter_media, motor, piping, moving_parts

**Open questions.**
- Bags are a real consumable and the catalogue has Filter Media. Should this rung (and G4, which has none) consume Filter Media at a rate set by the dust load, which would give the ladder a running cost that the cyclone deliberately lacks?
- The bag house is the first rung that cannot take hot gas straight off a Retort without cooling: felted bags burn. Is a temperature gate on this module wanted (needs a Condenser or heat recovery upstream), or is that detail beyond what the recipe layer tracks?
- The bags and the drum cover on Liquid Filter G3 carry a base material with the felt colour written into the form, because the kit has no cloth or media material; the lagging token they used before would have rendered pipe insulation on a filter bag. A media material would serve five components across four modules.

## Particulate Filter G4 · Electrostatic precipitator (`particulate_filter_g4`)

particulate_filter · G4 · TL5 · chemistry · module · footprint 3×3, up to 11.0 m

**Role.** Charges the dust and pulls it out of the gas with an electric field rather than a fabric, so the gas keeps flowing almost unimpeded and the machine takes sub-micrometre fume the bags pass. The end of the ladder: what a fab's supply, a smelter fume line or a large power flue needs. Gas west and east at pipe height, dust south on the chute, same contract as the three rungs below.

**Real machine.** A dry plate precipitator descended from Frederick Cottrell's 1907 installations and built in this form by Lurgi and FLSmidth since: a gas-tight casing with distribution screens, collecting plates hung in rows with weighted discharge wires between them, a transformer-rectifier set on the top deck feeding high-voltage bushings, magnetic-impulse rappers, and a heated hopper with a rotary valve. References: Cottrell's precipitator patents and the Research Corporation installations; White, Industrial Electrostatic Precipitation (1963); Lurgi and FLSmidth dry ESP practice.

**Why it is better than the rung below.** A bag house strains the gas, so everything it catches it pays for in pressure drop, and the fan behind it burns power all day to push through a cake. A precipitator puts the work on the dust instead of the gas: particles are charged and driven sideways onto plates while the stream itself passes almost freely, so the pressure drop is a fraction of the bag house's and the efficiency stays high on sub-micrometre fume that fabric lets through. It is also the only rung that handles gas hot enough to destroy bags. What it costs is a large casing, a high-voltage set and rapping that has to be tuned, because dust knocked off at the wrong moment simply re-entrains.

**Hero.** The precipitator casing standing over the pad: a gas-tight box 4.4 x 3.0 m and 4.6 m tall of light grey panels with a painted top band, carried at 3.2 m on a steel frame, tops at 7.8 m, with a glazed sight port on the south-west face through which the corona shows as a faint blue glow when it is live.

**Tall element.** The outlet duct and beacon mast: a 0.5 m duct leaving the casing top, rising to a bend at 10.4 m before it drops down the east face, with a teal band and a slim beacon carried to 11.0 m alongside it.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `gas_in` | [0, 1] | west | in | gas | 0.45 m | ['coal_gas'] |
| `gas_out` | [2, 1] | east | out | gas | 0.45 m | ['coal_gas'] |
| `dust_out` | [1, 2] | south | out | bulk | 0.8 m | ['new:fly_ash'] |

**Slot form.** A 2.4 m stainless section with two short collecting-plate banks visible through a gas-tight glazed door on the west face, a small transformer-rectifier tank clamped to the outside with its glass bushing entering the section just under the top flange, a rapper head and yellow hazard edging beside the manway, and a heated dust leg with a rotary airlock running down the outside to the chassis base.

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Plinth and support frame | carries the casing high enough for the hopper and its valve, and holds it rigid because plate alignment is the whole machine | concrete raft 5.6 x 5.6 x 0.4 m with four machined pads, four braced stainless-clad columns 0.3 m square 3.2 m tall, and a stiff cross-beam grillage under the casing floor | concrete, stainless | whole footprint less a 0.25 m margin; columns on a 3.8 x 2.4 m rectangle, 0-3.2 m |
| Precipitator casing | the hero: the gas-tight volume that holds the field, with a slow even flow across its whole section | bolted light grey panel casing 4.4 x 3.0 m and 4.6 m tall with stiffener ribs, a painted top band 0.6 m deep, two gas-tight access doors with swing bolts and interlock hasps, a glazed sight port at 5.0 m, and lagged panels on all four faces and the floor, because the gas is hot enough to destroy a bag and the casing must stay above its dew point all the way round | CasingGrey, blue, stainless, glass, Lagging | centre on the frame, 3.2-7.8 m |
| Plates and electrodes | the working surfaces: rows of collecting plates with weighted discharge wires between them, where the dust is charged and driven out of the gas | eighteen collecting plates 3.0 m tall and 0.4 m wide hung in three rows on suspension bars, with weighted discharge wires on an insulated frame between each pair, all visible through an open access door; a faint corona glow along the wires when live | stainless, iron, ArcGlow | inside the casing, plates 3.8-6.8 m, wire frame hung from the roof bars at 7.2 m |
| Transformer-rectifier and bushings | makes the high voltage and gets it through the casing wall without a leak; the part of the machine that is fenced off | 1.4 x 1.0 x 1.2 m transformer-rectifier tank with cooling fins and a light grey cabinet beside it on the top deck, two glass bushings 0.5 m tall in lagged housings through the casing roof, a yellow hazard rail round the deck edge and an interlock box with a teal indicator | CasingGrey, glass, safety_yellow, led_teal, cable_black, Lagging | on the casing top deck, north-east quarter, 7.8-9.2 m |
| Rapper gear | knocks the dust off the plates and wires in sequence, because a precipitator that never raps simply buries its own field | eight magnetic-impulse rappers 0.25 m across in a row on the top deck with lift rods down to the plate suspension bars and the wire frame, a light grey sequence cabinet with a teal edge strip, and cables in a stainless tray | CasingGrey, stainless, led_teal, cable_black | top deck, south row, 7.8-8.6 m, rods down into the casing |
| Inlet nozzle and distribution screens | spreads the gas evenly across the whole section, which is what decides whether the field is used or wasted | 0.45 m duct with a colour band rising from the west port at 0.45 m to 3.6 m into a splayed nozzle 2.8 x 2.2 m, holding two perforated distribution screens on drawable frames with their own small rappers and a test port with a screwed cap | stainless, AirBand | west face, riser 0.5 m inside the west edge, nozzle 3.6-6.4 m |
| Outlet duct and beacon mast | the tall element: takes the cleaned gas off the casing top and brings it down to pipe height on the east, and carries the lamp that says whether the field is energised | 0.5 m stainless duct from the casing top rising to a bend at 10.4 m with a bolted test hatch, then a downcomer on the east face to a flange at 0.45 m with a butterfly damper and hand lever at 1.3 m; a 0.3 m mast alongside with a teal band and a slim beacon at 11.0 m | stainless, led_teal, beacon_green, beacon_red | east face, duct 7.8-10.4 m then down, mast to 11.0 m |
| Hopper, heater and rotary valve | collects the rapped-off dust in two hoppers steep enough for fly ash to run out of, keeps it dry and hot enough to flow, and passes it out while holding the gas seal | two pyramid hoppers side by side on the long axis, each 2.0 x 2.2 m in plan falling 1.65 m to a 0.3 m outlet, walls at 60 and 63 degrees with the valleys at 52 degrees, each with a lagged heating jacket, a level probe and a poke door; their two outlet legs join a single rotary airlock valve at 1.3 m with a geared drive under a guard, and a covered chute 0.6 m wide falls at 42 degrees to the port mouth at 0.8 m | stainless, Lagging, safety_yellow, cable_black | under the casing floor 1.55-3.2 m, airlock at 1.3 m, chute south to the middle of the south edge |
| Walkway, stair and control cabinet | access to both casing doors and the top deck, and the panel that holds the field: voltage, current and the rapping sequence | stainless-grid walkway 4.8 x 0.9 m at 3.4 m on the north and east faces with tubular rails and a yellow kick plate, a 45-degree stair of twelve treads and a caged ladder to the top deck; a light grey cabinet 1.0 x 1.8 m at 1.5 m with a teal edge strip, a voltage dial, a current dial and an interlock key | stainless, CasingGrey, safety_yellow, led_teal, cable_black | north and east faces, cabinet on the south-west column facing the south-west camera, no rail within 1 m of a port |

**Paths.**
- gas_in (west, 0.45 m) -> Inlet nozzle and distribution screens -> splayed nozzle and two perforated screens -> Precipitator casing, spread evenly across the full section.
- Precipitator casing: the gas passes between the Plates and electrodes, where the Transformer-rectifier and bushings charge the dust and drive it onto the plates -> Outlet duct and beacon mast -> bend at 10.4 m -> east downcomer -> gas_out (east, 0.45 m). Docks the same Retort or Burner line on the west and a Condenser or Contactor on the east as every rung below.
- Rapper gear strikes the plate bars and the wire frame in sequence -> dust sheets fall off the Plates and electrodes -> both hoppers of the Hopper, heater and rotary valve -> airlock -> chute -> dust_out (south, 0.8 m bulk chute).

**Paint.** painted: the 0.6 m top band around the casing, just under the deck: one high stripe on a large light grey box, about a tenth of the visible area, which keeps the machine reading as a modern casing rather than a painted vessel; plain: casing panels and their lagging, frame and columns, inlet nozzle, outlet duct, hoppers, deck equipment, walkway and plinth stay light grey, stainless and concrete

**Accents.** led_teal: the band up the mast, the edge strips on the rapper sequence cabinet and the control cabinet, and the interlock indicator on the top deck; safety_yellow: the hazard rail round the top deck where the high-voltage set stands, the airlock drive guard and the walkway kick plates, all more than a metre from any port; cable_black: high-voltage and rapper cables in a stainless tray from the top deck down the north-east column to the control cabinet; AirBand: a colour band on the dirty-gas riser, so inlet and outlet read apart on a machine whose two ducts are otherwise identical; beacon_green and beacon_red: the slim beacon at the top of the mast, green while the field is energised

**Moves.** Rappers (fire one at a time in a slow sequence, each a single sharp lift and drop, and a sheet of dust slides down the plates below it); ScreenRappers (tap the distribution screens every few minutes so they do not blind); RotaryAirlock (turns slowly and continuously, dropping a pocket of dust into the chute at each vane); OutletDamper (swings a quarter turn on its hand lever when the casing is isolated for entry)

**States.** idle: no glow at the sight port, rappers still, airlock stopped, teal bands dim and the beacon dark; running: a faint blue corona glow at the sight port, rappers firing in sequence with a visible dust sheet sliding each time, airlock turning with a thin fall in the chute, teal bands lit and the beacon green; blocked: sight port dark with the field tripped out, rappers stopped, the hopper level probe flagged, a heap standing at the chute mouth and the beacon red

**Differs from the rung below.** hero changes from a 4.6 m bag house casing full of hanging bags to a 4.4 x 3.0 m gas-tight box with a high-voltage deck on top of it: height goes 9.2 m to 11.0 m and the silhouette gains a transformer set and a mast above the casing; material era moves from post-war painted panel steel with a mechanical shaker (TL4) to stainless and light grey casing panels with glass bushings, teal light bands and a beacon (TL5); accent count goes from four to five, the paint shrinks from a whole upper casing to a single top band, and the running cue moves from a stack light to teal bands and a corona glow; the medium disappears entirely: ninety-six bags and their shaker are replaced by plates, wires and a rapping sequence, so this rung has no consumable at all

**Capital components.** frame, transformer, electrical_components, piping, moving_parts, sheet

**Open questions.**
- A precipitator is a high-voltage machine and its set is the single most visible thing on it, but electricity is never a visible connection. Confirm that a transformer-rectifier on the top deck reads as part of the machine rather than as a power hookup, since it is the one place the rule and the real engineering pull against each other.
- This rung has no consumable and a very low pressure drop, so on paper it beats the bag house on every axis except cost. It needs a real drawback to be a choice rather than a strict upgrade: a high build cost in Transformer and Electrical Components is the obvious one, or poor performance on high-resistivity dusts that the bag house handles fine.
