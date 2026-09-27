# Design Summary — Goods, Modules & Buildings

Consolidates everything settled in this session. Grades run G1 (crude) upward; unless noted, a higher grade satisfies a recipe asking for a lower one.

---

## 1. Goods

### Fuel & carbon chain

**Coal** — input only, never used directly
| Grade | Good | Notes |
|---|---|---|
| G1 | Bog coal | Fuel Coal only, nothing else |
| G2 | Lignite | Fuel Coal, or retort (poor coke, generous tar) |
| G3 | Bituminous | The only coking grades. Also fuel |
| G4 | Washed bituminous | Sulfur removed; the good coke feed |

Washing is the G3→G4 recipe. Emits coarse spoil + black water.

**Fuel Coal** — burn only, never a reductant
- G1 Lignite — kilns, lime, brick, drying
- G2 Bituminous — boilers, steam
- G3 Anthracite — domestic heat, smokeless, indoor use. *Mined directly; never appears as Coal.*

**Solid Biofuel**
- G1 Leaves, straw, grass — open kilns, dryers, digesters, compost. Barred from boilers (ash slagging)
- G2 Agricultural & forestry waste — bark, sawdust, prunings, husks, stalks. Low-grade process heat
- G3 Wood — forges, charcoal feed, wood-gas producers
- G4 Dense lignin matter — boiler co-fire, gasifier. Two recipes: torrefaction (retort at low heat, net energy loss, bought for density) or pulping/fermentation residue

**Coke** — reductant and structural carbon
- G1 Charcoal — reduces iron but crushes under load (small furnaces only); case-hardening pack
- G2 Coal coke — blast furnace unlock; carries sulfur unless coal was washed
- G3 Needle coke — electrodes, crucible steel; feeds Pure Carbon

**Tar** — merged coal tar and petroleum bitumen
- G1 Crude tar — waterproofing, crude timber dipping
- G2 Road tar — roads, roofing, sleepers, poles, pipe coating
- G3 Pitch — electrode and briquette binder, high-temp roofing

*Decision: G3 is allowed on paving despite being inaccurate, to avoid an exact-grade mechanic.*

**Pure Carbon**
- G1 Powdered carbon — steel injection, carbon black for rubber and ink
- G2 Hard carbon — battery anodes
- G3 Graphite — crucibles, lubricant, moulds, brushes
- G4 Synthetic graphite — arc electrodes, purity work. Made from Coke G3 + Tar G3

**Coal gas** — ungraded by source, graded by cleaning train
- G1 Raw foul gas — burnable on site, corrosive
- G2 Scrubbed town gas — pipeable, indoor burning
- G3 Purified gas — chemical feedstock, engines

Uses: lighting (Welsbach mantle), cooking, process heat, self-heating the retort, gas engines, hydrogen, syngas for methanol/FT, carbon black. *Hard to store — behaves like electricity, needs a gasholder.*

**Ammonia liquor** — ungraded byproduct. Fertiliser, nitriding gas, later nitric acid.

### Waste & salvage

**Scrap categories** (each a different processing chain, mapped to map districts)
- Household electricals — copper, hand-strippable, high value, depletes first
- Scrap car parts — bulk steel, cast iron, aluminium, lead, zinc; needs shredder + magnets
- Broken electronics — gold, silver, palladium, tantalum, tin; needs acid; worst waste
- City scrap — glass, roofing, bikes, pipe; low value, lasts longest
- Industrial scrap — machinery, pipework, circuitry; **worth more intact than melted**; source of exotic alloys, reverse-engineering samples, and salvaged capital goods

Processing grade determines capture: G1 hand-picking, G2 shred + magnetic/eddy separation, G3 chemical recovery.

**Stock** (finished goods left in place, distinct from scrap)
- Survives: tiles, brick, glass panes, copper pipe, stainless, tools, fasteners
- Recoverable with work: timber, stale fuel (re-distil), lubricants, paint, steel stock
- Dead: cement and plaster (set solid), batteries, electrolytic capacitors, adhesives
- Jackpot: sealed/boxed electrical components, bearings in grease, wire reels
- Condition depends on shelter; intact roof = intact stock. Never regenerates.

**Waste streams** — air (CO₂, SO₂, NOₓ, particulates, VOCs, PFCs), water (waste water, sour water, acid mine drainage, brine, heavy metals, thermal), solid (tailings, red mud, slag, bottom ash, spent pot lining, toxic sludge, scrap, e-waste, bio waste, spent catalyst).

Emissions route to a **map cell**, not a global sink. Fields: air, surface water, groundwater, soil. Water flows downstream, air pools in the valley. Pollution degrades goods' grades (water, soil) and deposit regeneration rates.

### Food (wild, finite-with-regen)
Berry bushes, fish ponds, wild game, mushrooms. Logistic regen curves with different time constants (mushrooms weeks → deer years). Regen tied to cell condition: fish to water grade and thermal discharge, game to forest cover and noise, mushrooms to undisturbed woodland, berries to soil grade. Seasonal windows force preservation (drying, smoking, salting).

---

## 2. Modules

Buildings are clusters of modules. A recipe demands capabilities at minimum levels.

| Ladder | Grades |
|---|---|
| **Water Pump** | Water Pump → Groundwater Pump → Air-Water Collector |
| **Burner** (merged with Heat Source; 2 outputs: heat + ash/slag/dross) | Firebox/grate (solids + ash) → Forced-draught (gas/liquid, no ash, controllable) → Recuperative (preheats air from exhaust; doubles as heat exchanger) → Oxy-fuel (consumes oxygen; gated behind cryogenic condenser) |
| **Retort** | Copper Retort → Brick Retort → Alloy Retort |
| **Separator** (wet, by density) | Separator → Centrifuge |
| **Liquid Filter** (wet, by size) | Sand/cloth → press → rotary drum → membrane |
| **Particulate Filter** (dry, gas-borne) | Baffle → Cyclone → Electrostatic |
| **Condenser** — *grade set by coolant good, not the module* | Condenser → Electric Condenser. Air → tar; water → tar + liquor; brine; refrigerant → light oils; liquid nitrogen → air separation, hydrogen |
| **Contactor** — *media slot decides the product* | Basic Scrubber → Contactor → Catalytic Reactor. Water→ammonia, creosote oil→benzole, lime→acid gases, bog iron→sulfur, activated carbon→organics, catalyst→synthesis. Catalysts are consumable capital, poisoned by sulfur; spent catalyst is a recoverable-metal waste |
| **Furnace** | Blast Furnace → Electric Arc Furnace (EAF generates its own heat; no separate burner) |
| **Process Chamber** | Process Chamber → Ultra High Temperature Process Chamber |
| **Carbon Source** | Carbon Source → Pure Carbon Source |
| **Ventilation** | Mechanical → Electric → Vacuum Pump |
| **Exhaust** | Smoke Tower → Exhaust Tower |
| **Injection Lance** | Injection Lance → Electric Injection Lance |
| **Casting Mould** | Casting Mould → Precision Casting Mould |
| **Cooling** | Cooling Rack → Chemical Cooling Store |
| **Crusher** | Crusher → Fine Grinder |
| **Electrolyser** | Rudimentary Cell → Membrane Electrolyser → Membraneless Electrolyser |
| **Boiler** | Boiler → Electric Boiler (*sidegrade: clean process heat from surplus power, not a power upgrade*) |
| **Hydro** | Water Wheel → Hydro Turbine |
| **Mechanical transmission** | Piston Chamber → Shaft Drive → Direct Drive |
| **Steam** | Steam Engine → Steam Turbine → Supercritical Turbine |
| **Gas turbine** | Open Cycle → Combined Cycle |
| **Generator** | Electric Magnetic → Dynamo → AC Generator → Turbogenerator → Permanent Magnet → Magnetless |
| **Cable** | Cable → High Voltage → Ultra High Voltage |
| **Pipe** | Pipe → Reinforced Pipe |
| **Sealed Chamber** | Required for pyrolysis; ventilation is outlet-only. Shared by retort and still, distinguished by heat grade and charge type (solid bed vs liquid) |

### Still-open module notes
- Vacuum Pump gates vacuum arc remelting, Pidgeon process, semiconductor work
- Pressure vessel concept (boiler at grade) also serves autoclave, Bayer digester, ammonia converter, FT reactor

---

## 3. Buildings

Buildings are named clusters, not primitives. A "smelter" is furnace + crucible + blast + exhaust + casting.

**Starting six (plus additions)**
1. Communal tents — housing; where settler knowledge lives
2. Rudimentary workshop — general assembly + research mode
3. Boiler — split: hearth/firebox first, pressure vessel is a later step
4. Kiln/oven — enclosed heat: brick, lime, pottery, charcoal, malt
5. Basic water pump — well vs river intake (different water grades)
6. Dry storage
7. Food source — fields, foraging, fishing
8. Hearth/campfire — heat module predating the boiler
9. Waste sink — latrine, midden, dump
10. Crude smithy/anvil — reworks cache scrap into tools
11. Watchtower/palisade

**Retort family** (one lineage, each visibly the previous plus a part)
- Kiln = heat + open chamber + ventilation intake
- Retort = heat + sealed chamber + outlet-only vent + condenser
- Still = gentle heat + sealed liquid vessel + condenser
- Chem plant = sealed chamber + pressure + condenser + catalyst bed

Retort without a condenser still makes coke — it just vents tar and gas as pollution.

**Gas works** — retort + condenser + contactor (×n media) + particulate filter + ventilation/exhauster + gasholder.

---

## 4. Systems

**Recipes** — multi-output. `produces[] / consumes[] (min_grade) / emits[] (routed to a pollution field) / capital[] (runs_per_unit depreciation) / energy{} / labour[] / requires[] (capability + level)`. Byproduct vs waste is a price threshold, not a category. Every waste needs at least one sink recipe or the LP is infeasible.

**Progression** — five attributes on recipes, no authored tech tree:
- `knowledge_cost{domain: n}` — domains produced by buildings in research mode
- `remembered` — available at zero knowledge, reduced yield until practice fills
- `practice_yield` / `adjacent_recipes` — running a recipe drifts toward neighbours
- `sample_discount` — owning a dismantlable example cuts the cost
- `tooling_min_grade` — the real reason you can't build a jet engine on day one

**Settlers** — knowledge lives in people. Domain skills (industrial: metallurgy, chemistry, mechanical, electrical, electronics, materials, agro/bio; survival: foraging, scavenging, wilderness, fieldcraft, healing) plus 1–3 personally remembered recipes. Decades post-apocalypse means survival skills are common and industrial ones rare; elders are decaying knowledge sources who must be apprenticed before they die. Refugees are the main source of industrial knowledge — and the main destabilisation risk.

**Icons** — three orthogonal channels: silhouette = category (~12 primitive shapes), colour = material family (~10 hues), modifier = grade. Wastes get their own silhouette language (heap, wisp, stained puddle), desaturated.

**Code structure** (Godot 4.6) — `sim/` as plain RefCounted classes with no scene-tree dependency, `game/` as Nodes subscribing via signals, `data/` as .tres resources, one autoload. Cross-reference by id, never by object (RefCounted can't collect cycles).

---

## 5. Open items
- Generator ladder has permanent magnets at both ends (historically correct; needs flavour text)
- Electricity "grade" as cleanliness is a hack — prefer a carbon attribute on the recipe
- Tar aromatics (creosote, phenol, naphthalene, benzene, toluene) are distillation outputs, not tar grades — may need their own small ladder
- Telemetry: tutorial cliff at turns 11–13 on the search step; `tile_stockpile_only` state killing production; revenue drop at turn 22 unexplained to the player
