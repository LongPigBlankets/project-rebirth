> **Status: design intent.** This is the owner's direction for modules, module ladders, how modules cluster into buildings, and the rules governing both. It is guiding, not exhaustive, and not a record of what is implemented: the game's JSON catalogs in `data/catalog/` and the per-asset docs in `docs/` describe what exists in the game. Follow this document when designing new content, and extend it as the design grows.

# Buildings & Modules

Companion to the Goods & Recipes Catalogue. This document covers the **places** — what modules exist, how they cluster into buildings, and the rules that govern both.

---

## 1. Core principles

**Buildings are clusters of modules, not primitives.** A "smelter" is furnace + process chamber + ventilation + exhaust + casting mould bolted together. The player never buys a smelter; they discover that a combination makes one.

**Modules provide capabilities, not identities.** A recipe demands a set of capabilities at minimum levels — `heat ≥ 1500`, `vessel: refractory`, `exhaust`, `injection(air)`. Any module cluster that satisfies the set can run the recipe.

**All module ladders are monotonic upgrade paths.** One module, one path, always improving. A grade **never removes a recipe, only adds**. This holds even where it is slightly inaccurate (an electric arc furnace retains the blast furnace's ore-smelting recipes), because the rule's clarity is worth more than the edge case.

**Two carve-outs**, where the working fluid or chemistry is genuinely different: the **sCO₂ turbine** is its own building rather than the top of the steam ladder, and a **nuclear reactor** would sit beside the boiler rather than above it.

**Every module grade improves every recipe it runs**, not just the new ones:

| Multiplier | G1 | G2 | G3 | G4 | G5 |
|---|---|---|---|---|---|
| **Throughput** | 1x | 2x | 4x | 8x | 16x |
| **Energy per run** | 1x | 1.5x | 2.25x | 3.375x | 5.06x |
| **Labour per run** | 1x | 2x | 1.5x | 1x | 0.5x → 0x |
| **Catalyst quantity** | 1x | 2x | 4x | 8x | 16x |
| **Catalyst life** | same at every grade | | | | |
| **Construction cost** | per module, per grade — no formula | | | | |

Throughput doubles per grade; energy rises by half, so **energy per unit output falls by ~25% each step**. That is the felt reward: the same output for less fuel.

**Labour is deliberately non-monotonic.** G2 needs *more* hands than G1 — a bigger plant with the same manual methods. G3 and G4 mechanise it back down. G5 relies on robots and reaches zero. This matches a settlement that starts with twenty people: early scaling hurts, and mechanisation is the relief rather than the reward.

**Catalyst quantity scales with throughput but life does not** — a bigger reactor needs proportionally more platinum, and it lasts as long. Catalysts remain non-depreciating capital, so this is a one-time cost that grows with plant size.

**Construction cost is authored per module per grade**, not derived. Each module has quirks — a G3 Electrolyser needs a very different bill from a G3 Machine Tool — and a formula would flatten them.

**Equipment goods install modules.** The good is the machine; the module is that machine installed. A Motor is manufactured in an Assembly shop, then consumed as capital to install the Motor module. Salvaged industrial scrap short-circuits that step, which is why working salvage is worth more intact than melted.

---

## 2. Stacking — the Process Column

**If the throughput is a fluid, it can stack. If it is a solid or a force, it cannot.** Fluids fall downhill for free, so a tower buys gravity flow between stages; solids need conveyors and floor access, forces need foundations and alignment.

**Stackable**: Column (chassis), Fractionating Tray, Contactor, Condenser, Separator, Liquid Filter, Particulate Filter, Reactor
**Not stackable**: Burner, Furnace, Press, Rolling Mill, Machine Tool, Assembly, every prime mover

### Column chassis
Grade = slot count. G1 two slots · G2 three · G3 four. Cost and pumping requirements rise with height.

**Owner geometry revision, 1 October 2026:** 8m cylinder diameter; G1 frame 10m high at TL2–3, G2 15m at TL4 and G3 20m at TL5. The rounded dome requested in the 2 October revision has a 3.5m shell rise and adds 3.75m including its flange and vent: filled heights 13.75/18.75/23.75m, without moving slots. The empty review state keeps the cap removed. A 1m permanent filled bottom section supports 4m module slots separated by 1m pipe/service bays. Slot bottoms are fixed at 1/6/11/16m. Modules initially share a generic cylinder exterior; the column grade supplies floor, frame and access. G1 filled, empty and both one-module appearances are approved. G2 filled/empty now has 1.2m green bands. G3 filled/empty adds the fourth slot at TL5; scoped contracts are in `docs/asset-workflow/reviews/process-column-g2/` and `process-column-g3/`. The 12×12m overall floor is a pending layout proposal, not the cylinder diameter. The new v2-8m interface does not accept the old 2.4m v1 assets automatically.

**What stacking buys**: no inter-module transport cost, shared shell and foundation, heat integration (one stage's overhead vapour warms the next stage's reboiler).
**What it must not buy**: recipes that are otherwise impossible. If stacking is the only route to something, it is a hidden requirement rather than a choice.

### The grammar of a tower
One feed in at the top, a side draw off every slot, one bottom product. Order within a tower is fixed by physics, so the chassis places modules correctly rather than asking the player to sequence them.

Two kinds of slot, and mixing them is the point:
- **Additive slots** produce a new good (a gas oil draw). Genuinely optional
- **Upgrade slots** raise a grade (caustic wash on sour kerosene, hydrotreating). Become mandatory the moment a downstream recipe demands the higher grade

*Worked example — the crude tower: a 2-slot column giving naphtha and kerosene is a legitimate early configuration. Early refineries did exactly this and burned the residue. Deeper cuts become worthwhile only when the settlement has a use for diesel.*

---

## 3. Module ladders

### Thermal
| Module | Ladder |
|---|---|
| **Burner** (merged with Heat Source; two outputs — heat + ash/slag/dross) | **The generalist: burns any fuel to heat.** G1 Firebox/grate (solids + ash) → G2 Forced-draught (adds gas and liquid fuels: no ash, controllable; still fires solids) → G3 Recuperative (preheats air from exhaust; doubles as heat exchanger) → G4 Oxy-fuel (consumes Oxygen; gated behind the cryogenic condenser) |
| **Furnace** | Blast Furnace (G1, TL2, 10×10 m) → Hot-Blast Furnace (G2, TL3, 10×10 m) → Twin Electric Arc Furnace (G3, TL4, 12×10 m; generates its own heat) |
| **Process Chamber** | Process Chamber → Ultra High Temperature Process Chamber. *The open reaction vessel* |
| **Retort** | G1 Copper → G2 Brick → G3 Alloy. **Absorbs the Sealed Chamber capability** — seals against air, vents outlet-only. Grades are **temperature ranges**: G1 to ~250°C (distilling liquids), G2 to ~1100°C (coking, zinc), G3 above (controlled atmosphere, reactive metals). **Carries its own heat source; no Burner module is needed**: G1 a firebox cradle, G2 a producer-fired setting, G3 electric heating |
| **Boiler** | Boiler → Electric Boiler (*sidegrade: clean process heat from surplus power, not a power upgrade*) |
| **Heat Battery** | G1 Sand/crushed rock (600-800°C) → G2 Ceramic/firebrick → G3 Molten salt → G4 Molten silicon or graphite (1800°C+, **needs inert gas or vacuum**) |

| **Process Heat Recovery** *(owner, 2026-09-18)* | A large heat connector: up to six sources within 12 m through buried pipes, three adjacent outlets, 10 % loss. See below |

*Heat Battery round trip: 30-40% back to electricity (Carnot-limited), 90%+ as process heat. A poor grid battery and an excellent kiln feed. Duration scales with grade and insulation goods.*

### Separation
| Module | Ladder |
|---|---|
| **Column** (chassis) | G1 two slots → G2 three → G3 four |
| **Fractionating Tray** | G1 Bubble cap → G2 Sieve tray → G3 Valve tray → G4 Structured packing |
| **Contactor** — *media slot decides the product* | G1 Basic Scrubber → G2 Contactor → G3 Tray tower with regeneration → G4 Catalytic Reactor |
| **Condenser** | G1 Passive → G2 Electric → **G3 Cryogenic (terminal TL5 rung)**. Operating capability also depends on coolant, feed preparation and pressure. Warm-service bypass preserves compatible lower-temperature duties. Cryogenic condensation supports a separation chain; fractionation and specialised hydrogen liquefaction remain separate process requirements. Same G2→G3 footprint, height ceiling and docks. Owner direction 2026-09-27. |
| **Separator** (wet, by density) | G1 Hand jig → G2 Pulsating jig → G3 Dense medium (magnetite) → G4 Froth flotation. *Also: Centrifuge* |
| **Liquid Filter** (wet, by size) | G1 Sand/cloth → G2 Plate-and-frame press → G3 Rotary vacuum drum → G4 Membrane |
| **Particulate Filter** (dry, gas-borne) | G1 Baffle → G2 Cyclone → G3 Bag house → G4 Electrostatic |
| **Reactor** | G1 Fixed bed → G2 Fluidised regenerating bed → G3 High-pressure → G4 Hydroprocessing with recycle |

**Contactor media**: water → ammonia · creosote/wash oil → benzole · lime → acid gases · bog iron → sulfur · Filter Media → generic absorption · catalyst → synthesis. Regeneration restores a fraction at a fuel cost and **emits whatever the media absorbed**.

### Chemical & electrical
| Module | Ladder |
|---|---|
| **Electrolyser** | G1 Rudimentary cell → G2 Membrane → G3 High-current smelting cell (molten salt; aluminium, magnesium, lithium) |
| **Carbon Source** | Carbon Source → Pure Carbon Source |
| **Injection Lance** | Injection Lance → Electric Injection Lance |

### Mechanical & power
| Module | Ladder |
|---|---|
| **Compressor** | G1 Bellows/blower → G2 Piston → G3 Multistage centrifugal → G4 Hyper/hermetic |
| **Ventilation** | Mechanical → Electric → **Vacuum Pump** |
| **Exhaust** | Smoke Tower → Exhaust Tower |
| **Cooling** | Cooling Rack → Chemical Cooling Store |
| **Casting Mould** | G1 Casting Mould → G2 Precision Casting Mould → G3 Automated Precision Casting Cell (TL5) |
| **Crusher** | Crusher → Fine Grinder |
| **Water Pump** | Water Pump → Groundwater Pump → Air-Water Collector |
| **Hydro** | Water Wheel → Hydro Turbine → High Power Hydro Turbine (dam-scale) |
| **Mechanical transmission** | Piston Chamber → Shaft Drive → Direct Drive |
| **Steam** | Steam Engine → Steam Turbine → Supercritical Turbine |
| **sCO₂ Turbine** | *Own building, not a rung.* Different working fluid (CO₂ as a good), near-critical compressor, printed-circuit heat exchangers. Suits nuclear, concentrated solar and waste heat rather than a coal boiler |
| **Gas turbine** | G1 Open Cycle → G2 Combined Cycle. **A specialist**: gas and liquid fuels only, straight to shaft power, far more efficient than Burner → Boiler → steam |
| **Hydrogen turbine** | *Later; not in the game yet.* The specialist for Hydrogen |
| **Generator** | Electric Magnetic → Dynamo → AC → Turbogenerator → Permanent Magnet → Magnetless |
| **Cable** | One shared black overhead cable visual; support ladder: G1 timber → G2 100kV → G3 400kV → G4 800kV. Underground cables are thin straight light threads and require a known voltage strictly below 100kV. |
| **Pipe** | **Pipe** carries steam, water, hot water, CO₂, CO and waste water only → **Reinforced Pipe** carries every other liquid or gas |
| **Conveyor** | Flat belt: G1/TL2 canvas (1x) → G2/TL3 rubber + geared motor (3x) → G3/TL4 precision alloy/sensing (6x) → G4/TL5 sealed drum drive (12x). Single for Regular goods; synchronized side-by-side double flat route required for Large goods. Very large goods never use belts. Grade does not override size clearance. |

**Pipe module appearance (owner clarification, 2026-09-27):** G1 brown clay outside with a continuous lead lining inside, clay socket joints and gravity drainage only. Its contents identifier is coloured woven cloth tied around the exterior, with a compact knot and tucked ends, not paint; G2 copper only, with iron flanges and supports; G3 and above machined alloys. At TL4–5, chamfer the flanges and put three black external ribs at uniform quarter-length spacing on each section between flanges. Preserve contents bands and connection positions. This supersedes the old asset-roadmap black-iron G1 look. These are **module visual grades**, separate from the Piping production-good grades in `goods-recipes-catalogue.md` / `grades.json`; recipes and Pipe versus Reinforced Pipe compatibility are unchanged. See `data/catalog/pipe_visuals.json` for the candidate appearance contract.


*Permanent magnets appear at both ends of the generator ladder, which is historically correct: early magnetos used weak steel magnets and were terrible, dynamos beat them by self-exciting, and neodymium brought them back a century later. **Magnetless** as the final rung is the settlement that cannot get dysprosium and builds wound-rotor machines instead.*

### Forming & manufacturing
| Module | Ladder |
|---|---|
| **Press / Forming** | Hand hammer → Drop hammer → Hydraulic press → Isostatic press |
| **Rolling Mill** | Hand rolls → Two-high → Four-high with tension → Cold mill, controlled atmosphere |
| **Machine Tool** | Lathe/drill → Milling machine → Precision grinder → CNC/EDM |
| **Drawing & Extrusion Works** | G1-G4. **No capability split** — simply holds both drawing recipes and extrusion recipes. Wire is a drawing recipe; pipe and profile are extrusion recipes. Nothing lets one produce the other |
| **Additive Works** | G1-G4. Parallel module, *not* a forming upgrade. ~1/10 throughput, high energy per kilo, unfused powder loss. Justified only where geometry is otherwise impossible |
| **Joining** | Rivet → Forge weld → Arc weld → Vacuum brazing |
| **Surface Treatment** | Pickling → Plating → Anodising → Coating |
| **Assembly** | G1 Bench → G2 Fitting shop (jigs, interchangeable parts) → G3 Production line → G4 Clean/precision |

*Assembly demands a **higher labour count and skill mix** than any process module, and its grade caps the **complexity** of what can be built — a recipe with twenty distinct component inputs cannot run on a bench. That is a cleaner gate on final goods than tooling grade alone.*

### Cleanroom — a chassis with slots
Kept as an ordinary module so the grade system stays intact. It provides a **controlled environment capability** like any other module provides heat or pressure, and it takes **attachment slots for lithography**, the way the Workshop takes tool rooms and the Farm takes crop modules.

| G | Environment | Serves |
|---|---|---|
| G1 | Filtered room | **Medical**: sterile dressings, IV Fluid, surgical instrument prep, antibiotic fermentation (Antibiotics G2), autoclave work |
| G2 | HEPA + positive pressure | **Medical G3** (vaccines, cultured biologics) **and Chips G1-G2** via the first lithography attachments |
| G3 | ULPA + airlocks + gowning | Chips G3, precision optics coating, Medical Equipment G3 assembly |
| G4 | ISO class 1 + vibration isolation | Chips G4, Optics G4 (EUV mirrors), semiconductor-grade everything |

Consumes Particulate Filter at grade, Ventilation and power continuously; produces nothing; imposes a labour overhead for gowning and protocol.

*The G1 rung matters more than it looks. A filtered room is reachable long before any electronics chain exists, and it is what turns **sterile technique** from a hope into a capability — penicillin fermentation, IV fluid and safe surgery all live there. A settlement builds its first cleanroom for medicine, then discovers years later that it is also where chips begin.*

**Attachments** (slot into the Cleanroom chassis)

| Attachment | Needs | Adds |
|---|---|---|
| Sterile ward | Cleanroom G1 | Bandage G2-3, IV Fluid, surgical recipes |
| Fermenter | Cleanroom G1 | Antibiotics G2-G3 |
| Biologics suite | Cleanroom G2 | Vaccines G2-G3 |
| Contact printing | Cleanroom G2 | Chips G1 |
| Projection | Cleanroom G2 | Chips G2 |
| DUV | Cleanroom G3 | Chips G3 |
| EUV | Cleanroom G4 | Chips G4, Optics G4 |

Each attachment adds the recipes it can run without removing the ones below, consistent with the never-removes-a-recipe rule. The attachment's requirement is a **cleanliness floor** — EUV will not slot into a G2 Cleanroom.

*This is the fourth user of the chassis-with-slots pattern, alongside Workshop, Farm and Process Column.*

### Workshop
**Rudimentary Workshop G1 → Workshop G2 → Modern Workshop G3 (TL3–4) → Advanced Workshop G4 (TL5)**
Attachment submodules: Forge · Chemical Room · Tools Room · Electrical Room · Computer Room · High Performance Computer Room · Mechanical Room

Owner-confirmed room ladders (2026-09-29); room grade is independent of the host's grade:

| Room chain | G1 | G2 | G3 |
|---|---|---|---|
| Forge | TL2 | TL3–4 | TL5 |
| Mechanical Room | TL2–3 | TL4–5 | — |
| Electrical Room | TL2–3 | TL4–5 | — |
| Chemical Room | TL2–3 | TL4–5 | — |
| Computer → HPC | Computer, TL3 | HPC, TL5 | — |

Mechanical and Electrical remain separate attachments. Computer and HPC are two grades of one chain. Only Forge has three grades. Chemical Room follows G1 TL2–3 → G2 TL4–5 (owner confirmed). Tools remains listed; its technology ranges have not been newly assigned. The authoritative structured record is `data/catalog/workshop_room_ladders.json`.

G2 has four generic side sockets; G3/G4 have six. A suggested room arrangement is not a fixed industry lock. A room keeps its equipment grade when its host upgrades; the host collar and any explicitly reserved stack clearance must still fit. G1's visual shelter has no implemented attachment sockets yet.


*The Workshop is Assembly G1 with attachment slots. **Workshop, Farm, Cleanroom and Process Column all use the chassis-with-slots pattern** — four uses, so it is a general concept rather than a special case.*

---

## 4. Buildings

### The starting set and its ladders

| Building | Ladder | Notes |
|---|---|---|
| **Water Pump** | Basic Water Pump → Groundwater Pump | Well vs river intake give different water grades |
| **Low-density Housing** | Communal Tent → Communal Shack → Shared House → Generous Housing → Luxury Housing | One dwelling per plot. Shared House introduces electricity and heating services. Generous Housing and Luxury Housing have domestic plumbing. |
| **Dense Housing** | Basic Apartments (50 beds, TL2–3) → Modern Apartments (100 beds, TL3–4) → Luxury Apartments (150 beds, TL5) | Modern Apartments introduce electricity and domestic plumbing. Luxury Apartments add lifts and require Construction Equipment G3. |
| **Rudimentary Workshop** | → Workshop → Modern Workshop (TL3–4) → Advanced Workshop (TL5) | Attachment slots; general assembly + research mode |
| **Heating** | Campfire → *(see Heat distribution below)* | No separate heating building — heat is piped or wired from existing sources |
| **Kiln / oven** | — | Enclosed heat: brick, lime, pottery, charcoal, malt |
| **Waste Sink** | Latrine → **Public Toilets** | *Demand falls once housing has plumbing* — Plumbed houses and apartments absorb their own sanitation |
| **Crude smithy / anvil** | → Forge attachment on Workshop | Reworks cache scrap into tools |
| **Watchtower / palisade** | see Defence ladders | |
| **Fire suppression** *(later)* | not designed yet | An **amenity module** in the same family as security, food distribution and clinics: it serves the buildings around it. Until it exists no module carries a fire point, extinguisher or fire sign of its own (owner, 2026-09-18) |

### Process heat and the Process Heat Recovery module *(owner, 2026-09-18)*

**Heat is one good, ungraded.** Recipes differ only in the **quantity** of heat they take, and heat sources differ in the quantity they make: a higher Burner rung makes more. It is hot combustion gas: through the square refractory heat port (1.05 m, 1.10 m throat) between two touching modules, or through a short buried pipe into a Process Heat Recovery module. It is never stored or hauled.

**Waste heat is deliberate, and it is a balancing lever.** A Burner has a single heat port, so the one consumer docked on it often takes less than the Burner makes, and the rest is vented and lost. Process Heat Recovery exists to **carry that unused heat over from several buildings and use it onward**. Steam, hot water and later thermal oil or molten salt are the media that move heat over distance, each with a temperature ceiling no furnace process can live under.

**Process Heat Recovery** is a large connector. It gathers the **unused heat** of up to **six** sources standing near it and hands it to up to **three** modules that touch it.

| Aspect | Rule |
|---|---|
| Sources | **Burner, Gas Turbine, Hydrogen Turbine, Heat Battery.** Up to **6** per Recovery module, each within a **12 m radius** (6 tiles) of it. What travels is the heat the source made and its own docked consumer did not take; from a turbine that is its exhaust, a free byproduct of power. A source keeps serving its own heat port first |
| Inlet side | A **ground port**: a port that can connect only to the ground, through at most **six** buried pipes, never to another module's port. One long header pipe runs along the module with a **flanged branch for each connected source**, and each branch turns down **into the ground**. The model shows as many branches as there are connections, up to six, so the player reads the number of sources from the module itself |
| Making a connection | Done **on the Recovery module**: pick a source in range, then **select the underground tiles** the pipe follows from the source to the module. Confirming creates the buried pipe at once; there is no construction job for it |
| Drawing the pipe | The selected tiles form **one unbroken run** from the source to the module (owner, 2026-09-18). While drawing, every tile **within 5 tiles of the cursor** is pre-shown at **50 % transparency: green where the pipe may go next, red where it may not**, so the player sees the legal route before clicking |
| Underground layer | The pipe lives on its own layer under the map tiles. Later: a **map mode** that shows buried pipes, and a **depth** setting per pipe so several networks can cross without joining |
| Outlets | **Three heat ports, east, south and west** at the centre tiles of a 3x3 footprint, 1.05 m, and they **require explicit adjacency**: the consumer docks tile to tile like any other port. These are the legacy Heat Source's outlet positions, so compounds laid out around a Heat Source still work |
| Loss | **10 % in every case**, whatever the number of sources or the length of the pipe |
| One module per source | A source feeds **one** Recovery module, never several |
| No chaining | A Recovery module is **never connected to another** Recovery module, by buried pipe or by port |
| Pipe colour | **Heat pipes are orange**, the heat class colour in `data/catalog/style_tokens.json` (`ed9753`), on the header, the branches, the buried pipes in the future underground map mode and the port pads. **Never red: red is reserved for mechanical transmission** |
| Construction | Refractory-lined header and ducts: Brick or Refractory, Frame, Sheet, Insulation, Piping. No fuel, no workers, no recipe |

Proposed, not yet ruled on:

- **The source end must not dangle.** Owner rule "no dangling ends": a burner throat glowing at open grass reads as broken. A one-tile **flue riser** piece on the tile in front of the source's heat port, turning down into the ground, mirrors the branches on the Recovery module; the buried path starts on that tile, which therefore has to be free.
- **Path rules beyond the unbroken run.** The run stays inside the 12 m radius and does not pass under water or through a cliff edge. Passing under buildings is allowed, since it is underground; whether two pipes may share a tile waits for the depth setting.

**What this needs when it is built**: the Recovery module model with a variable number of inlet branches (0 to 6, a kit function like `port_fitting()` rather than six models), the flue riser kit piece, a `heat_links` record on the module (`source building id`, `tiles`), a tile-selection tool on the module's inspector with the green and red tile preview around the cursor, and the pass-through in the module simulation (the unused heat of the connected sources x 0.9, shared between the outlets that are connected and asking; whatever the outlets do not take is vented in turn), and a heat source that reports what it made, what its port delivered and what was left over.

### Heat distribution
There is **no Public Heating building**. Any Burner or Boiler can run a district heating recipe, and housing declares a heating requirement that three different supplies can satisfy.

| Supply | How it reaches the consumer | Trade-off |
|---|---|---|
| **Hot water / steam** | Boiler → Pipe → housing port | Cheapest per unit heat, but Pipe runs cost material and lose heat over distance |
| **Electricity** | Cable → housing port, high draw | No new infrastructure if the grid already reaches the building, but resistive heating is the most wasteful use of power in the game |
| **Piped gas** | Coal gas or Fuel Gas → Reinforced Pipe → housing port | Burns at the point of use, so no distribution loss; needs a gas works and a distribution network |

*This turns winter heating into a genuine infrastructure choice rather than a building unlock. A settlement with a gas works pipes gas; one with hydro and no pipes burns electricity and regrets it; one with a central boiler runs hot water and has to maintain the mains.*

*Steam cannot be stored, so steam district heating must be generated on demand — which couples housing comfort to the boiler's duty cycle.*

### Climate Control — the per-building end
An equipment good installed per building. Heat pumps are the reason this ladder matters: a resistive heater turns 1 kWh of electricity into 1 kWh of heat, while a heat pump moves 3-4 kWh with the same energy.

| G | What it is | Provides | Needs |
|---|---|---|---|
| G1 | Stove / fireplace | Heat only, local combustion | Solid Biofuel or Fuel Coal. No distribution required |
| G2 | Radiator / gas burner | Heat only, point-of-use | A district supply: hot water, gas, or electricity |
| G3 | Air conditioner | **Cooling**, plus resistive heat as a poor fallback | Compressor G3, Refrigerant, Electricity |
| G4 | Heat pump | Heating **and** cooling, COP 3-4 | Compressor G3, Refrigerant, Electricity, Electrical Components G3 |
| G5 | Ground-source heat pump | Same, higher COP, holds up in deep cold | **Drill G3** for the ground loop |

**COP falls as the temperature gap widens.** An air-source pump at 10°C outside is excellent; at -15°C it is barely better than resistive heating. So a settlement committed to heat pumps still needs peak capacity on the coldest nights — a backup boiler, a **Heat Battery** charged on surplus power, or the ground-source upgrade. Winter becomes a planning problem rather than a solved checkbox.

*Heat Battery + heat pump is the strong pairing: run the pump when power is surplus, store the heat, release it overnight. It also gives the Heat Battery a domestic use rather than only an industrial one.*

### District vs local — a trade-off, not a progression

| | District | Local |
|---|---|---|
| Efficiency | One large efficient plant | Many small units |
| Losses | Pipe heat loss over distance | None |
| Cooling | Cannot provide it | G3+ can |
| Build cost | Mains network | Per building |
| Failure | One outage affects everyone | Isolated |

The historical arc is stove → district → per-house heat pumps, and the game should let a settlement sit anywhere on it.

**Cooling is a separate housing requirement**, satisfied only by Climate Control G3+. Unlike heating it is a productivity and health modifier in summer rather than a survival requirement — heating should kill; cooling should cost output.

### Storage
Four parallel ladders, same escalation shape.

| Type | Ladder | Notes |
|---|---|---|
| **Dry** | Dry Storage → Large Dry Storage → Industrial Dry Storage | Ores, grain, coal, parts |
| **Liquid** | Liquid Storage → Large → Industrial | Fuel, acid, water, oil. Higher grades need Vessel-grade containment |
| **Gas** | Gas Storage → Large → Industrial | **Steam cannot be stored.** Gas holders buffer hours, not weeks — gas behaves like electricity |
| **Frozen** | Frozen Storage | Food, vaccines, biological samples. Requires Compressor G2 and **continuous power**; a long outage spoils the entire stock at once |

### Farms — attachment-slot pattern, in build order
The Farm chassis takes attachment modules, and the order they unlock is the settlement's agricultural progression.

1. **Fish Farm** — among the first buildings. Stocked ponds, dependent on water grade and thermal discharge
2. **Farm + Animal Husbandry** — meat, milk, eggs, tallow, hides, bone, manure
3. **Farm + Grains, Vegetables, Legumes** — staples and the nitrogen fixer
4. **Farm + Fruit, Sugar Beets, Sugarcane** — sugar and fermentables
5. **Farm + Specialist** — wine grapes (skip directly to wine), hops, oilseed, tea and coffee, mushrooms

*Farm grade and its attachments set **crop grade** — seed is not a good. Breeding lab and seed store are attachments that raise it.*

### The retort family — one lineage, each visibly the previous plus a part
- **Kiln** = heat + open chamber + ventilation intake
- **Retort** = built-in heat + sealed chamber + outlet-only vent + condenser
- **Still** = gentle heat + sealed liquid vessel + condenser
- **Chem plant** = sealed chamber + pressure + condenser + catalyst bed

*A retort with no condenser still makes coke — it just vents the tar and gas as pollution. Cheap version works, poisons the valley, wastes four byproducts.*

### Industrial buildings
| Building | Modules |
|---|---|
| **Smelter** | Furnace + Process Chamber + Ventilation + Exhaust + Casting Mould + Carbon Source |
| **Gas works** | Retort + Condenser + Contactor (xN media) + Particulate Filter + Ventilation/exhauster + gasholder |
| **Washery** | Crusher + Separator + Liquid Filter |
| **Refinery** | Burner + Column (xN Fractionating Trays + Contactors) + Condenser + Compressor |
| **Acid works** | Burner + Contactor + lead-lined chamber (early); Reactor + Compressor (contact process) |
| **Chlor-alkali plant** | Electrolyser + brine prep (Separator + Contactor + Liquid Filter) |
| **Arc furnace hall** | Furnace G3 + Carbon Source + Exhaust + Casting Mould + Pure Carbon (electrodes) |
| **Foundry** | Burner + Casting Mould + Crusher + Cooling |
| **Machine shop** | Machine Tool + Press + Rolling Mill + Tool (capital) |
| **Fab** | Cleanroom + Lithography + Process Chamber + Retort + Vacuum Pump + Contactor + Liquid Filter G4 |

### Agricultural buildings
**Farm** — grade and attachments set **crop grade**; seed is not a good. Attachments: breeding lab, seed store, irrigation, greenhouse.
**Digester** — Retort (sealed) + warmth. Perished Food and manure → Methane + Fertiliser.
**Brewery / distillery** — Process chamber + Column + Condenser. Also the **penicillin fermenter** at Antibiotics G2.

### Defence buildings
| Ladder | Grades |
|---|---|
| **Fortification** (passive, no garrison) | Palisade → Barbed Wire → Two-Layer Defensive Line |
| **Manned Defences** (require garrison) | Raised Earthworks → Wooden Wall → Concrete Wall → Bunkers/Pillboxes |
| **Surveillance Towers** | Wooden Watchtower → Metal Outpost → Reinforced Tower → Automated Surveillance Tower |
| **Armoury** | Armoury → Arsenal |
| **Training Grounds** | Training Grounds → Barracks → Military Base |

*Four ladders because they do four different jobs: Fortification slows, Manned Defences protect the garrison, Surveillance warns, Training Grounds supply the people. Walls without towers means being surprised; towers without garrison means watching your own destruction.*

*Training Grounds G2+ permanently removes settlers from industry. Militia are cheap and weak and go back to work; soldiers are expensive, effective and do nothing else.*

---

## 5. Building data model

**BuildingType** (static): asset, footprint, allowed recipes, port layout, max HP, base maintenance, construction recipe.
**BuildingInstance** (runtime): position, rotation, current recipe, mode, HP, **condition**, staff assigned, inventory buffers, stats.

- **Condition** is separate from HP. Condition decays without maintenance and scales throughput and accident probability; HP is damage. They interact but are not the same number
- **Ports**, not "input location / output location": each is `{offset, direction, kind: in|out|utility, transport_class}`
- **Utility hookups** (power, water, heat) are separate from item ports
- **pollution_cell** derived from position — emissions land on a map cell, not a global sink
- Cross-reference by **id, never by object** (RefCounted cannot collect cycles)

### Modes
Every building can be set to **production**, **research**, or split. Research mode consumes a trickle of the building's normal inputs and emits knowledge in its domain — a chem plant on research makes Chemistry. This is why no separate research lab is needed.

---

## 6. Open questions
- ~~Does the attachment-slot pattern generalise?~~ **Resolved**: Workshop, Farm and Process Column all use it. It is a general chassis concept
- ~~Cleanroom as a building-wide condition~~ **Resolved**: it is an ordinary graded module acting as a chassis, with lithography as its attachments
- ~~Public Heating as a district utility~~ **Resolved**: removed. Burners and Boilers run district heating recipes; housing accepts hot water, electricity or piped gas. *Owner, 2026-09-18: a future **District Heating** module may also burn gas directly, producing heating hot water or steam a little less efficiently than a Boiler on a Burner*
- Should a module's grade be visible in the building's silhouette at far zoom, or only on inspection?


**Coolant Tank ladder (owner direction, 2026-09-27):** G1 wooden water tower (TL1) → G2 existing metal tank (TL3; retained ID `coolant_valve`) → G3 vacuum-insulated liquid-nitrogen tank (TL4) → G4 four-container nitrogen bank plus helium Dewar (TL5). G1–G3 retain the 3×3 tile site; G4 expands to 4×4 tiles / 8×8 m by owner exception. Preserve the northwest placement anchor and north tile [1,0] dock at 0.65 m, growing 2 m east/south only if those tiles are free; the ladder reserves 6.8 m headroom. These are storage/delivery appearance grades, not free refrigeration or coolant production. New liquid goods, phase-aware return/recovery, replenishment and recipes remain a separate functional pass. Geometric upgrade compatibility does not establish fluid compatibility.
