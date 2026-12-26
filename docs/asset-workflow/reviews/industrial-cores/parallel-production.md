# Industrial cores — staged repairs, manufacturing chains and grid power

**Feature proposal · Project Rebirth**

Players build individual machines early, recover regional industrial sites in the mid game and eventually modernise them or build new G2 plants. The first two sites to design are the Manufacturing Core and the Gas Power Plant. Restoring the factory creates a reason to rebuild the grid. Restoring the power plant gives several regions a reason to connect.

## Regional sites

- **Manufacturing Core.** Place one recoverable factory in each of three distinct regions. Give the sites different surviving equipment and repair needs. The player can specialise them or duplicate a critical supply chain.
- **Gas Power Plant.** New maps include one [repairable G1 station](large/power/extensions/review.md) in Central Valley, 425 m from the map centre. Repair its core and its northeast Exhaust Treatment block separately.
- **Other industrial cores.** Aim for roughly one major site per region overall, with room for two in the northern coastal region. Count the three factories and the gas station toward this distribution.
- **Later expansion.** Reserve nuclear power plants for off-map regions. Fuel, operation and output are outside this proposal.

## How the refineries and Chemical Plant work today

The player can build these cores directly and select one recipe per building, or two per site on the Metal Refinery and Manufacturing Core and their attachments. All seven share a 40 × 120 m footprint and four worker positions. A process core upgrade changes speed. A generating station upgrade changes rated power and fuel consumption.

| Core | G1 tech | Recipes per grade | What the player can do |
|---|---|---:|---|
| Metal Refinery | TL3 | 47 | Cast and cool liquid metal into solid metal or alloy. Four TL4 attachments add 94 recipes. |
| Petroleum Refinery | TL4 | 13 | Choose a crude split, process heavy fractions, separate vacuum residue or recover and refine fuels. |
| Petrochemical Plant | TL4 | 15 | Process gases and selected oil products into olefins, aromatics, hydrogen and other intermediates. |
| Chemical Plant | TL4 | 37 | Produce acids, alkalis, reagents, lithium salts, catalysts, cleaners and paint, or process solvents. |
| Polymer Works | TL4 | 10 | Turn feedstocks such as olefins into thermoplastics and thermosets. Finished plastic is collected at the rear bays. |
| Manufacturing Core | TL3 | 142 | Draw wire, press, machine, join and assemble. |
| Gas Power Plant | TL3 | 1 | Supply 5,000 kW at G1 or 10,000 kW at G2 to the shared electricity balance. |

**Running a batch.** The player selects an unlocked recipe and assigns workers. The building checks for a qualified worker on site, compatible input grades and any required catalyst. Missing staff or supplies pause progress. Changing recipes resets progress. The game checks supplies as work advances and deducts ingredients at completion. A reusable catalyst must be available and remains after the batch. Crew productivity and building condition affect elapsed time. At standard productivity, an hour of base work takes 40 minutes on a specialist metal attachment at G1 and 20 minutes at G2. A combined casting and cooling job takes 80 minutes at G1 or 40 minutes at G2.

**Continuous generation.** One operator starts the turbines. At full condition a G1 plant consumes 100 Methane per operating hour and generates 5 MWh. G2 consumes 200 and generates 10 MWh. These fuel costs are provisional. The plant reserves fuel at startup, supplies outstanding demand each minute and discards surplus. The shared electricity balance currently works without a cable route. The rear ports mark future connections.

**Two ways to run a process.** The standalone Acid G2 order requires a gas reactor connected to a heat exchanger and then a contactor. The game reserves those machines for one job. The Chemical Plant can run the same order internally, with the same inputs, catalyst and output. This is one of 11 integrated Chemical Plant recipes. The other 26 share existing orders. The Petrochemical Plant has four integrated recipes and Polymer Works has ten. The standalone routes remain available.

**What happens between batches.** A petroleum heavy cut consumes 10 Crude Oil and yields 2 Light Oil, 2 Medium Oil and 6 Heavy Oil. A subsequent catalytic cracking batch uses 1 Heavy Oil and 1 Heat with a reusable zeolite catalyst. It yields 1 Fuel Gas, 1 Olefins and 1 Light Oil. After one batch of each, 5 Heavy Oil remain. Today the player switches orders or runs a second refinery. The proposed system would let both jobs run inside one refinery and route the heavy fraction between them.

Ordinary ingredients come from shared stock. The Metal Refinery and its four attachments each run two jobs. Each station runs its own recipes at 1.5× speed, doubled by a G2 core. The [recipe list](large/paths.html#metals) shows each bill. The refinery holds its own liquid metal by material and grade. An order can also draw from the existing standalone production supply. No other refinery can drain its local ladles.

Select a casting order on the core to cast and cool in one job. Leave iron liquid to feed steelmaking directly. Casting consumes exactly the selected grade, and steel also requires water. Solid treatments such as case hardening finish in the Alloying Chamber. The simulation transfers liquid through the shared refinery inventory. The [side casting wing](large/metals/attachments-g1/index.html#casting) replaces the furnaces when Smelting or the Alloying Chamber is fitted. The front bays each have a raised return at 6.27 m. The lower channel feeds iron into the southeast receiving ladle. The game checks the connection before production and lights the returns and moulds that are in use.

## Recover a plant in stages

Early workshops, furnaces, retorts, condensers, filters and mixers remain buildable. Use them to make repair supplies and to serve settlements too small for a core. Recovered G1 sites start as ruins. The working assumption is that new construction becomes available at G2, alongside modernisation of a recovered G1 site.

| Stage | Work completed | Base jobs | Usable bays | Maximum jobs | Operating rate |
|---|---|---:|---:|---:|---:|
| Ruin | Survey, salvage and clear wreckage | 0 | 0 | 0 | 0% |
| Emergency | Restore one safe line and essential utilities | 1 | 0 | 1 | 50% |
| Partial | Restore the main floor, services and first two bays | 2 | 2 | 6 | 75% |
| Full G1 | Restore the remaining bays and rated capacity | 2 | 4 | 10 | 100% |
| Modernised G2 | Upgrade machinery, controls and utility connections | 2 | 4 | 10 | 200% |

The emergency line is a temporary exception. From partial restoration onwards a core runs **two to ten jobs**. Repairing a bay makes space available. An installed, working attachment adds the two jobs. A damaged or missing attachment takes only its own pair offline.

For the first balance pass, use a ten-settler repair crew with a Mechanics L3 lead. Require construction equipment, welding equipment and concrete blocks. Add motors, moving parts and machine tools for manufacturing, and vessels, piping and electrical equipment for the gas station. Show repair costs, missing skills and the next benefit before the player commits. Final quantities and specialist requirements remain open.

## Manufacturing Core

Start with drawing and extrusion, pressing, machining, joining and assembly. These can turn metals into wire, fasteners, moving parts, electrical components, motors and integrated electronics. Keep primary smelting and chip fabrication at their specialist sites. The factory can import their products.

Each job selects a recipe independently. Duplicate recipes are allowed. An attachment can run any eligible factory job in either of its two positions. Matching equipment gives those positions **50% faster processing**. A drawing line benefits wire, a machine shop benefits moving parts, and an electronics line benefits board assembly. A condenser benefits condensation-heavy recipes on compatible process cores.

Apply the bonus once, only to that attachment’s own jobs. A standard one-hour recipe takes 60 minutes at G1 or 40 minutes with matching equipment. At G2 it takes 30 or 20 minutes respectively. The batch bill remains unchanged. At full staffing, ten one-hour jobs with all eight attachment positions matched can complete 14 batches per hour at G1 or 28 at G2.

### Five manufacturing specialists for four bays

These are proposed bonuses for the 136 orders shared by G1 and G2. Each has exactly one matching specialist. Both grades retain the full recipe list regardless of layout. Duplicate bays let a factory specialise in high-volume goods.

| Attachment | Orders | Products | Visible equipment |
|---|---:|---|---|
| Machining and fabrication | 45 | Tools, drills, moving parts, vessels, welding equipment | Lathes, milling machines and a welding bay with rotators for vessels |
| Mechanical assembly | 31 | Engines, compressors, motors, hydraulics, construction equipment, appliances | Gantry cranes, assembly stands and test benches |
| Forming and drawing | 27 | Wire, fasteners, magnetic cores, insulators | Coil reels, drawing dies, presses and moulds |
| Power electrics | 20 | Transformers, electrical components, batteries, lighting | Coil winders, busbars and fenced test cells |
| Electronics and automation | 13 | Integrated electronics, servers, personal electronics, industrial and agricultural robots | Board assembly, inspection benches and robot calibration cells |

Try Motor G2 as a tutorial. Its bill requires one each of Wire G2, Magnetic Core G1, Fastener G1 and Moving Parts G1. Three inputs compete for two forming positions. The player can run the third in a core position, import it or install a second forming line. Machining supplies the moving parts and mechanical assembly finishes the motor. A second factory could concentrate on controllers and robots instead.

## Proposed attachment families

Use a 40 × 60 m bay for each side station. Two bays fit down either side and leave the front and rear of the core clear. Keep the centre of each attachment interface 30 m from the end of the plant. The complete site measures 120 × 120 m. Treat each attachment as a staffed production line containing several machines. Standalone machines remain useful before a core is available.

The [order-by-order proposal](large/attachments.csv) covers 358 process orders per grade across cores and attachments. The Metal Refinery has one dedicated slot for each type of attachment. Each count below is the number of orders that would get a speed bonus in that bay. Where duplicates are allowed, each adds a pair of matching slots. A job can only get one bonus.

| Core | Specialists and eligible orders | First layout to try |
|---|---|---|
| Metal Refinery | Smelting 18, Alloying Chamber 58, wet refining 13, electrolysis 5 | Feed molten iron straight to steelmaking. Reserve the other side for concentrates and cell banks. |
| Petroleum Refinery | Distillation 6, fuel conversion 4, fuel recovery 3 | Fit two distillation bays, one conversion line and one recovery line. Swap recovery for another conversion line as stale fuel runs out. |
| Petrochemical Plant | Gas treatment 5, cracking 4, reforming 3, synthesis 3 | Put the gas treatment and cracking trains on the intake side, with reforming and synthesis downstream. |
| Chemical Plant | Reactor train 11, catalyst preparation 11, salt separation 8, blending 7 | Use the separator for alkalis and lithium salts. Keep the blending line available for paint and cleaning supplies. |
| Polymer Works | Blending 5, granulation 4, solvent recovery 3, purification 3 | Pair the column and condenser in solvent recovery. Combine contactors and settling tanks for purification. Some plastics qualify in more than one bay. |
| Manufacturing Core | Machining and fabrication 45, mechanical assembly 31, forming and drawing 27, power electrics 20, electronics assembly 9, robotics and automation 10 | Start with machining, mechanical assembly and forming. Choose between grid equipment and automation for the fourth bay. |
| Gas Power Plant | Gas turbine, conditioning, heat recovery, steam turbine, exhaust treatment | Each gas turbine block adds 2,500 kW at G1 or 5,000 kW at G2 with sufficient fuel. Gas treatment and heat recovery are alternative uses of a bay and add no electrical capacity. |

The power station currently has one continuous generation order per grade. Each of the four bays can take a turbine block, sharing the operator and burning 50 fuel units per hour at G1 or 100 at G2. One bay can instead take the installed Multi-Fuel Conditioning Block. Up to two Heat Recovery Blocks, Steam Turbine Blocks and one Exhaust Treatment Block can use the remaining bays. Only running turbines contribute electrical power.


## Chain jobs inside one site

Allow any compatible output to feed one or more other jobs in the same facility, including across attachments. The player chooses the links. A link consumes no extra job slot. A chain can use every available position, including a ten-step chain in a fully fitted plant.

1. Check goods and grade requirements on each link. Accept higher grades where the recipe permits them. Preserve exact-grade and maximum-grade limits.
2. Credit only completed batches to a shared on-site buffer. Reserve linked goods for the next job before exporting a surplus. Never count the same unit twice.
3. Show the net shortage per good and grade at the selected operating rates. The player supplies that difference through the input bank. An upstream shortfall slows or pauses dependent jobs. Other jobs continue.
4. Let the player prioritise competing consumers. Rotate equal-priority claims. Retain or export surplus, byproducts and waste through compatible routes. A blocked output stalls only the jobs that need that space.
5. Reserve ingredients and output space together. Return unused inputs on cancellation and release catalysts when the batch ends. A circular chain needs real starting inventory. Preserve progress, reservations, priorities and links across saves.

### Example using existing recipes

At standard G1 speed, run each of these jobs once per hour after the line has filled.

| Job | Inputs per batch | Output |
|---|---|---|
| Draw copper wire | 1 Copper G1 | 1 Wire G2 |
| Assemble electrical components | 1 Wire G2 and 1 Insulator G1 | 1 Electrical Components G2 |
| Populate and test a board | 1 Printed Circuit Board G2, 1 Chips G1, 1 Wire G2, 1 Electrical Components G2 and 1 Tin G1 | 1 Integrated Electronics G2 |

The two downstream jobs need two Wire G2 per hour. The first job makes one. **Supply one more Wire G2 per hour** or use a fourth slot for another drawing job and deliver one more copper instead. The electrical component stays inside the plant. The other external inputs are copper, insulator, board, chips and tin. The first finished board must wait for the upstream batches unless the player supplies starting stock.

## Gas Power Plant

This station is a regional grid asset. The following figures are placeholder power units at full restoration, adequate fuel and full dispatch. Each working gas turbine attachment adds 2,500 at G1 or 5,000 at G2. The figures apply to the whole station, regardless of how many recipe positions are busy.

| Working gas turbine attachments | Available jobs | G1 power | G2 power |
|---:|---:|---:|---:|
| 0 | 2 | 5,000 | 10,000 |
| 1 | 4 | 7,500 | 15,000 |
| 2 | 6 | 10,000 | 20,000 |
| 3 | 8 | 12,500 | 25,000 |
| 4 | 10 | **15,000** | **30,000** |

Apply the repair rate once to G1 capacity. Emergency operation gives 2,500 with no attachments. Partial restoration with two working attachments gives 7,500. The G2 column already includes doubling. The matching-recipe bonus can speed support work but cannot multiply rated electrical output a second time.

### Multi-Fuel Conditioning Block · TL3

One 40 × 60 m block occupies one bay and serves the whole plant. Without it, the plant burns Methane. With it, choose which fuels may be used. The controller fills a complete hour from available stock, starting with the most efficient enabled grades. The core reserves its fuel first, then the turbines in bay order. A shortfall leaves the unfunded unit idle and its partial supply untouched. Prepaid loads survive pauses and saves.

| Output penalty | Compatible fuels |
|---|---|
| 0% | Methane, Hydrogen, Fuel Gas G3 (Purified / hydrogen-rich) |
| 10% | Ethane, Fuel Gas G2 (Syngas), Fuel Gas G1 (LPG), Diesel G2 (Diesel), Coal Gas G3 (Purified gas) |
| 20% | Naphtha G2 (Naphtha), Coal Gas G2 (Scrubbed town gas), Methanol, Ethanol |
| 30% | Coal Gas G1, Light Oil |

G1 uses 100 units per hour for 5,000 kW and 50 per turbine for 2,500 kW. G2 doubles both. The conditioner generates no power. One conditioner leaves room for three turbines and a maximum of 12,500 kW or 25,000 kW. Pure hydrogen receives full output as a gameplay reward.

Weight the penalty by units in the active loads and apply it once to combined output. For example, 60 Methane and 40 Fuel Gas G2 lose 4%, delivering 4,800 kW. With an extra turbine, 100 Methane and 50 Light Oil lose 10% and deliver 6,750 kW. Gases and liquids use equivalent game units for balance.

The block starts with one cartridge. One Filter Media G2 (Activated carbon) treats 1,000 alternative fuel units. Light Oil costs double. Methane bypasses the filter. The installed [Variant A block](large/power/conditioning/review.md) shows the two leading fuels on the lower halves of its buffer tanks.

### Heat recovery and steam turbines · installed

Each block diverts exhaust through a heat exchanger and returns it to the existing stacks. An open bypass keeps the turbines running if there is no water or no demand. Recovery captures heat and does not scrub pollutants. Heat moves with its carrier. The recovery block has no independent Heat output and makes no additional electricity.

| Operating mode | G1 per hour | G2 per hour |
|---|---|---|
| Process steam | 4 Water → 4 Steam carrying Low Heat | 8 Water → 8 Steam carrying Low Heat |
| District heating | 16 Water → 16 Hot Water | 32 Water → 32 Hot Water |

These alternatives share the same exhaust budget. One block handles up to one core’s full exhaust flow. Up to two blocks split the available exhaust, including the flow from running turbine attachments. A second recovery block needs extra turbine flow to raise total recovery. G2 doubles throughput. An optional reheater could spend energy to raise the outgoing heat grade.

### Installed thermal pipes

Boiler orders now fill local buffers. The heat-fed steam orders offer a choice of Heat G1–G4 or the lowest available grade. Electric and direct fuel recipes start with Low Heat. Connect the raised pipe to a matching engine or turbine inlet. At a process site without a dedicated inlet, end the line facing the footprint and select a steam-consuming order. A recipe calling for both steam and heat can pay its heat requirement from the incoming steam, one unit per qualifying unit consumed. Any shortfall still needs a separate heat supply.

**Steam carries one heat grade.** Keep process or pressure requirements distinct from the carried heat. Each quantity of steam has a heat grade and distance to the next loss. The receiving recipe checks the grade on arrival. A separate future exchanger could also take its heat and return condensate. Spending the same thermal energy twice is prohibited. Ordinary furnace Heat remains available for direct use at source.

**Pipe length.** Count the route actually traversed, including bends. At the current 2 m scale, 500 pipe tiles remove one grade. Apply the loss on reaching each threshold. Carry unused distance across connected sections, buffers and saves. Keep batches separate when their heat or remaining range differs. Do not cool stationary stock by elapsed time.

| Steam at source | At 1 km | At 2 km | At 3 km | At 4 km | Plain water from |
|---|---|---|---|---|---|
| G4 Superhigh Heat | G3 High | G2 Medium | G1 Low | Hot Water | 9 km |
| G3 High Heat | G2 Medium | G1 Low | Hot Water | Hot Water | 8 km |
| G2 Medium Heat | G1 Low | Hot Water | Hot Water | Hot Water | 7 km |
| G1 Low Heat | Hot Water | Hot Water | Hot Water | Hot Water | 6 km |

At the next loss after Low Heat, steam condenses. The resulting Hot Water starts a fresh 5 km range from the condensation point. Direct Hot Water starts at its outlet. At 5 km as Hot Water it becomes Water. Preserve quantity and count any excess distance after crossing a boundary. Show the arrival state before placing the route. An incompatible receiver cannot consume a degraded stream as its original input.

**Scope.** Supercritical CO₂ remains a separate good with its existing compressor, heater and turbine recipes. Steam alone carries a Heat grade. The 5 km hot-water rule applies to condensed steam and directly supplied Hot Water.

**Selected heat recovery layout.** [Variant B, vertical boiler](large/power/heat-recovery/review.md) uses two exhaust ducts and the existing chimney. The player connects one water inlet and four outlets along the short end. The red-banded raised port carries steam with its heat, the orange port carries water, the teal port carries CO₂ or supercritical CO₂, and the wider graphite port carries the remaining exhaust. The core supplies hot turbine exhaust via its side connection. The CO₂ outlet reserves space for either product. No free supercritical conversion is implied.

Each Steam Turbine Block uses 4 steam/h at G1 or 8 at G2 for up to 1,250 or 2,500 kW respectively. The turbine uses piped steam first, then stored steam from running recovery blocks. It scales down with steam supply. Condensate goes into the hot water outlet. When that buffer fills, surplus is lost at the cooling bank. The core must be operating. Recovery uses piped water first and then settlement reserves.

### Exhaust treatment · installed

[Plant and block renders](large/power/extensions/review.md) show a ground-level generator replacing the entire rear chimney on a 12 × 12 m pad. The fitted generator covers the scrubber load and adds no net grid power. The standalone Exhaust Scrubber draws 15 kW during treatment. Connect its intake to the rear exhaust of a plant or leave it free to process up to 100 units/h of industrial Polluted Exhaust. A mounted unit takes precedence. Each starts with one G2 filter cartridge good for 1,000 units of exhaust. Hydrogen uses neither filter life nor scrubber power.

These are provisional gameplay ratios. One unit of non-hydrogen fuel burned produces one exhaust unit. Use the actual blend across funded loads, including gas turbine blocks.

- Methane, Ethane, Ethanol, Methanol, Fuel Gas G3 and Coal Gas G3 produce only CO₂. A CO₂-only stream yields 60% captured Carbon Dioxide. The rest vents.
- Fuel Gas G1–G2, Coal Gas G1–G2, Diesel G2, Naphtha G2 and Light Oil produce 80% CO₂ and 20% Polluted Exhaust. Any toxic content selects treatment for the whole stream. It converts 90% of the toxic fraction and releases the remaining 10%. The converted fraction becomes 90% vented CO₂, 4% Sulphur, 3% Carbon, 2% Nitrogen and 1% Mineral Salts. The clean capture bonus does not apply a second time.
- Hydrogen produces no tracked exhaust. Its heat remains available for steam generation.
- Outputs credit the current production stock. Residual emissions accumulate in the pollution fields of the plant or independent scrubber cell. The separate CO₂ and exhaust pipe stubs reserve physical routes for future gas distribution.

The electric arc furnace, specialist arc furnace and primary aluminium orders use 0.2 MWh per one-hour batch (200 kW).

### Future grid

Show rated power, fuel-limited generation, plant consumption, local demand and net grid export separately. A disconnected plant can supply its own local network. Only a live grid connection carries surplus to other regions. Limit actual export by available fuel, grid demand and transmission capacity. Show which constraint is limiting delivery.

## Site layout and controls

Keep the front for deliveries and the rear for collection. Put shared inlet and outlet banks on either side of the pedestrian aisle. Use separate connections for solids, liquids, gases and utilities. Dedicate a local channel to hot metal. The Metal Refinery’s front-right molten outlet is the exception to rear dispatch. Keep the Polymer Works loading bays clear. Give the power plant a dedicated grid connection.

Show the two base jobs and four attachment pairs in their physical positions. Each job shows its recipe, cycle time, progress, links and blocking reason. A site summary shows gross consumption, internal transfers, required imports and available exports per hour. Flag incompatible grades, missing connections and unavailable starting stock before a chain starts.

## Scope and open decisions

The [installed order review](large/paths.html) covers six process cores and the Gas Power Plant. Staged recovery, other attachments, simultaneous jobs, regional electricity transmission and internal transfers are proposed changes.

- Decide whether a shared crew covers the whole plant or each pair needs additional workers.
- A 120 × 120 m site leaves four 40 × 60 m bays. Keeping the original four 40 × 80 m attachments requires a 120 × 160 m site.
- Choose the three manufacturing regions when laying out the grid. Test a blocked byproduct, a missing wire delivery, a broken attachment and a grid disconnection before balancing costs.
