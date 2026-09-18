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
| **Furnace** | Blast Furnace → Electric Arc Furnace (generates its own heat; no separate burner) |
| **Process Chamber** | Process Chamber → Ultra High Temperature Process Chamber. *The open reaction vessel* |
| **Retort** | G1 Copper → G2 Brick → G3 Alloy. **Absorbs the Sealed Chamber capability** — seals against air, vents outlet-only. Grades are **temperature ranges**: G1 to ~250°C (distilling liquids), G2 to ~1100°C (coking, zinc), G3 above (controlled atmosphere, reactive metals). **Carries its own heat source; no Burner module is needed**: G1 a firebox cradle, G2 a producer-fired setting, G3 electric heating |
| **Boiler** | Boiler → Electric Boiler (*sidegrade: clean process heat from surplus power, not a power upgrade*) |
| **Heat Battery** | G1 Sand/crushed rock (600-800°C) → G2 Ceramic/firebrick → G3 Molten salt → G4 Molten silicon or graphite (1800°C+, **needs inert gas or vacuum**) |

| **Process Heat Recovery** *(owner proposal, 2026-09-18)* | A large heat connector: one heat inlet, up to three heat outlets. See below |

*Heat Battery round trip: 30-40% back to electricity (Carnot-limited), 90%+ as process heat. A poor grid battery and an excellent kiln feed. Duration scales with grade and insulation goods.*

### Separation
| Module | Ladder |
|---|---|
| **Column** (chassis) | G1 two slots → G2 three → G3 four |
| **Fractionating Tray** | G1 Bubble cap → G2 Sieve tray → G3 Valve tray → G4 Structured packing |
| **Contactor** — *media slot decides the product* | G1 Basic Scrubber → G2 Contactor → G3 Tray tower with regeneration → G4 Catalytic Reactor |
| **Condenser** — *grade set by coolant good, not the module* | Condenser → Electric Condenser. Air → tar; water → tar + liquor; brine; refrigerant → light oils; liquid nitrogen → air separation, hydrogen |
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
| **Casting Mould** | Casting Mould → Precision Casting Mould |
| **Crusher** | Crusher → Fine Grinder |
| **Water Pump** | Water Pump → Groundwater Pump → Air-Water Collector |
| **Hydro** | Water Wheel → Hydro Turbine → High Power Hydro Turbine (dam-scale) |
| **Mechanical transmission** | Piston Chamber → Shaft Drive → Direct Drive |
| **Steam** | Steam Engine → Steam Turbine → Supercritical Turbine |
| **sCO₂ Turbine** | *Own building, not a rung.* Different working fluid (CO₂ as a good), near-critical compressor, printed-circuit heat exchangers. Suits nuclear, concentrated solar and waste heat rather than a coal boiler |
| **Gas turbine** | G1 Open Cycle → G2 Combined Cycle. **A specialist**: gas and liquid fuels only, straight to shaft power, far more efficient than Burner → Boiler → steam |
| **Hydrogen turbine** | *Later; not in the game yet.* The specialist for Hydrogen |
| **Generator** | Electric Magnetic → Dynamo → AC → Turbogenerator → Permanent Magnet → Magnetless |
| **Cable** | Cable → High Voltage → Ultra High Voltage |
| **Pipe** | **Pipe** carries steam, water, hot water, CO₂, CO and waste water only → **Reinforced Pipe** carries every other liquid or gas |
| **Conveyor** | G1 canvas belt (1x) → G2 rubber + Motor G2 (3x) → G3 (6x) → G4 (12x). *Grade means throughput, nothing else* |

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
**Rudimentary Workshop → Workshop → Advanced Workshop**
Attachment submodules: Forge · Chemical Room · Tools Room · Electrical Room · Computer Room · High Performance Computer Room · Mechanical Room

*The Workshop is Assembly G1 with attachment slots. **Workshop, Farm, Cleanroom and Process Column all use the chassis-with-slots pattern** — four uses, so it is a general concept rather than a special case.*

---

## 4. Buildings

### The starting set and its ladders

| Building | Ladder | Notes |
|---|---|---|
| **Water Pump** | Basic Water Pump → Groundwater Pump | Well vs river intake give different water grades |
| **Housing** | Communal Tents → Improvised Housing → **Simple House** (wood or brick; requires electricity) → **Modern House** (brick, concrete or wood; electricity + plumbing) | Where settler knowledge lives. Variants are cosmetic-plus-material, not separate ladders |
| **Dense Housing** | Communal Apartments → Medium Apartment Building (electricity, plumbing) → Large Apartment Building (electricity, plumbing, **lifts**) | The Construction Equipment G3 gate lands here, not on the blast furnace |
| **Rudimentary Workshop** | → Workshop → Advanced Workshop | Attachment slots; general assembly + research mode |
| **Heating** | Campfire → *(see Heat distribution below)* | No separate heating building — heat is piped or wired from existing sources |
| **Kiln / oven** | — | Enclosed heat: brick, lime, pottery, charcoal, malt |
| **Waste Sink** | Latrine → **Public Toilets** | *Demand falls once housing has plumbing* — Modern Houses and apartments absorb their own sanitation |
| **Crude smithy / anvil** | → Forge attachment on Workshop | Reworks cache scrap into tools |
| **Watchtower / palisade** | see Defence ladders | |

### Process heat and the Process Heat Recovery module *(owner proposal, 2026-09-18)*

**Heat is the adjacency good.** It is hot combustion gas through the square refractory heat port (1.05 m, 1.10 m throat) between two touching modules: never piped, never stored, never hauled, lost if unused. Steam, hot water and later thermal oil or molten salt are the media that move heat over distance, each with a temperature ceiling no furnace process can live under. That leaves one problem: a heat source has one outlet, and a compound often wants heat in several places.

**Process Heat Recovery** is the answer: a module that is nothing but a large connector. Its inlet docks to the heat outlet of a **Burner**, to the exhaust of a **Gas Turbine** or **Hydrogen Turbine**, or to a **Heat Battery**, and it hands that heat to **up to three adjacent modules**.

| Aspect | Proposed rule | Why |
|---|---|---|
| Footprint and ports | 3x3; `heat_in` north at the centre tile, `heat_out` east, south and west at the centre tiles, all at 1.05 m | Port for port the old Heat Source with its fuel chute swapped for a heat inlet, so every compound laid out around a Heat Source still works, and it sits in the same family as the 3x3 shaft corner, tee and cross |
| What it carries | The source's heat, shared between the outlets that are connected and asking; an outlet with no taker costs nothing | One Burner G3 can run a Process Chamber and a Retort instead of needing two burners |
| Source | Burner: full temperature. Turbine exhaust: **recovered** heat, a free byproduct of power but low temperature. Heat Battery: whatever its grade stores | This is what makes it *recovery*: a Gas Turbine with one of these beside it is combined heat and power, and Gas Turbine G2 (Combined Cycle) is the same idea turned back into steam |
| Loss | A small loss per module (about 5-10 %) | Keeps a direct burner-to-consumer dock the better layout where it fits |
| Chaining | **No second hop**: a recovery module does not feed another recovery module (under option B below: nor may one source feed several) | Otherwise heat ducts become a free distribution network and steam and hot water lose their job |
| Temperature | Passes on the source's temperature tier and never raises it | Turbine exhaust cannot smelt steel; a Burner G3 through a recovery module still can |
| Construction | Refractory-lined duct: Brick or Refractory, Frame, Sheet, Insulation; a damper per outlet from G2 up | No fuel, no workers, no recipe: a connector |

The owner agrees with these rules (2026-09-18). What is still open is **how the source reaches the Recovery module**:

**Option A — strict adjacency.** The source's heat port docks on the Recovery module's inlet, tile to tile, as every other port does. Costs: every turbine and the Heat Battery need a heat outlet placed where a 3x3 module can dock, and a compound has to pack source, connector and three consumers edge to edge.

**Option B — near adjacency (owner, 2026-09-18).** The source only has to stand **within 12 tiles** of the Recovery module; the game routes a buried flue between them automatically. It models short-distance heat transfer without redesigning any source. *(To confirm: whether 12 is the radius, 24 m from footprint to footprint, or the side of a 12x12 box, about 12 m.)* Underground brick flues to a distant stack or kiln were ordinary in nineteenth-century works, so the fiction holds. Under this option the owner's caveats apply, and they replace the "no second hop" rule above with something stricter:

- a source feeds **one** Recovery module, never several;
- a Recovery module is **never linked to another** Recovery module, by flue or by port.

Proposed additions for option B, to keep it from becoming a free heat network and to keep it readable:

| Rule | Why |
|---|---|
| A source gives its heat **either** through its docked heat port **or** through its buried flue, never both | One heat stream, no splitting logic at the source |
| The three outlets of the Recovery module still dock **by strict adjacency** | Only the source side is relaxed; consumers keep the port language |
| Loss grows with the flue's length (a few per cent per tile on top of the connector's own loss) | A close source stays better than a far one, and steam or hot water stay the answer beyond 12 tiles |
| The flue does not cross water or a cliff edge | It is a trench, not a teleport |
| Both ends show it: a one-tile **flue riser** is placed automatically on the tile in front of the source's heat port and of the Recovery inlet, and the route is drawn as a line of inspection covers when either module is selected or the Ports view is on | Owner rule "no dangling ends": a burner throat glowing at open grass would read as broken. The riser needs that tile free, which is the only placement constraint |
| The link is chosen by the player when the Recovery module is placed (it lists the sources in range) rather than guessed | Two burners in range would otherwise make the pairing ambiguous |

Recommendation: **option B**. It needs one new model (the Recovery module) and one small kit piece (the flue riser) instead of new heat ports on every turbine and battery, it frees compound layouts from five-module jigsaw packing, and the two owner caveats plus the rules above keep heat a short-range good.

Still open under either option: whether one Recovery module may take **several sources** (up to three, mirroring its outlets), which is what would give a single large consumer more process heat than one burner can make. If so, the heat it hands on should carry the **lowest** temperature tier among its sources. The alternative is a second heat port on large consumers.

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
| **Arc furnace hall** | Furnace G2 + Carbon Source + Exhaust + Casting Mould + Pure Carbon (electrodes) |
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
