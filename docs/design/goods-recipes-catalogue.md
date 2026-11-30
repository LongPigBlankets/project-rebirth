> **Status: design intent.** This is the owner's direction for goods, grades, recipes and the modules each recipe needs. More goods will be added. It is guiding, not exhaustive, and not a record of what is implemented: the game's JSON catalogs in `data/catalog/` and the per-asset docs in `docs/` describe what exists in the game. Follow this document when designing new content, and extend it as the design grows.

# Goods & Recipes Catalogue

Consolidates everything defined so far. Grades run G1 upward; higher satisfies lower within a ladder. **Salvage is the G1 rung of many ladders** (Salvaged Motor, Salvaged Car, Salvaged Armour, Stale Diesel): it is found in ruins, scrap and expedition sites rather than manufactured, is derated and unreliable, and the first manufactured rung is G2. Two exceptions: **Broken Tools** and **Broken Ranged Weapons** are separate goods, found as salvage and repaired into their ladders, so Tool and Ranged Weapons have no salvaged rung. Module ladders are capability-based (generic name + grade, monotonic upgrade, never removes a recipe) except the two carved-out technology splits: sCO₂ turbine as its own building, and nuclear beside the boiler rather than above it.

---

## 1. Carbon & Fuel

### What burns where (owner, 2026-09-18)
- **The Burner is the generalist.** It burns any fuel — solid (Fuel Coal, Solid Biofuel, Coke), liquid or gas — and turns it into heat. Every rung keeps the fuels of the rung below (a module ladder never removes a recipe): G1 fires solids on a grate, G2 adds gas and liquid fuels under forced draught.
- **The turbines are the specialists.** The **Gas Turbine** (G1 Open Cycle, G2 Combined Cycle) burns gas and liquid fuels only and turns them into shaft power far more efficiently than Burner → Boiler → steam. The **Hydrogen Turbine**, later and not in the game yet, does the same for Hydrogen.
- **District Heating** (a future module) may also burn gas, making heating hot water or steam a little less efficiently than a Boiler fed by a Burner. It buys convenience, not efficiency.
- Vehicles and the Engine good are outside this: a powertrain draws its own fuel (see Vehicles). Lamps and cooking are settler consumption, not module fuel.

### Coal — input only, never consumed directly
| Grade | Good | Routes out |
|---|---|---|
| G1 | Bog coal | Fuel Coal only |
| G2 | Lignite | Fuel Coal; retort (poor coke, generous tar) |
| G3 | Bituminous | Coking grades. Also Fuel Coal |
| G4 | Washed bituminous | Coking, sulfur removed |

**Recipes**
- Wash: Coal G3 + Water → Coal G4 + Spoil + Black water · *Crusher, Separator, Liquid filter*
- Anthracite is mined directly to Fuel Coal G3; never appears as Coal

### Fuel Coal — burn only, never a reductant
G1 Lignite (kilns, lime, brick, drying) · G2 Bituminous (boilers, steam) · G3 Anthracite (domestic, smokeless, indoor)

### Solid Biofuel
G1 Leaves, straw, grass — open kilns, dryers, digesters. *Barred from boilers: ash slagging*
G2 Agricultural & forestry waste — bark, sawdust, prunings, husks
G3 Wood — forges, charcoal feed, wood-gas producers
G4 Dense lignin matter — boiler co-fire, gasifier

**G4 recipes** (two eras)
- Torrefaction: Biofuel G2/G3 + Heat → Biofuel G4 · *Retort G1, low heat.* Net energy loss, bought for density
- Pulping/fermentation residue: byproduct of wood ethanol or pulp

### Coke — reductant and structural carbon
G1 Charcoal — reduces iron, crushes under load (small furnaces only), case-hardening pack
G2 Coal coke — blast furnace unlock; carries sulfur unless coal washed
G3 Needle coke — electrodes, crucible steel; feeds Pure Carbon

**Recipes**
- Charcoal: Biofuel G3 → Coke G1 + Wood tar + Methanol + Acetic acid · *Retort G1, Condenser*
- Coal coke: Coal G3/G4 → Coke G2 + Coal gas + Tar + Ammonia liquor · *Retort G2, Condenser, Contactor*
- Beehive (no condenser): Coal G3 → Coke G2 + pollution. Cheap, loses all byproducts
- Needle coke: Vacuum residue → Coke G3 + Coker naphtha · *Burner G3, Retort G2, Column*

### Tar — merged coal tar and petroleum bitumen
G1 Crude tar — waterproofing, timber dipping, burns badly
G2 Road tar — roads, roofing, sleepers, poles, pipe coating
G3 Pitch — electrode and briquette binder, high-temp roofing

*Design decision: G3 allowed on paving despite inaccuracy, to avoid an exact-grade mechanic.*

**Recipes**
- Dehydration: Tar G1 → Tar G2 + Light oil + Water · *Burner, Column G1, Condenser*
- Distillation: Tar G1 → Pitch + Creosote + Phenol + Naphthalene + Benzene + Toluene · *Burner, Column G2, Condenser*
- Gum residue from stale fuel recovery is Tar G1

### Pure Carbon
G1 Powdered carbon — steel injection, carbon black for rubber and ink
G2 Hard carbon — battery anodes
G3 Graphite — crucibles, lubricant, moulds, brushes
G4 Synthetic graphite — arc electrodes, purity work

**Recipes**
- Carbon black: Heavy oil or Methane + partial combustion → Pure Carbon G1 · *Burner G2, Particulate filter*
- Activated carbon: Coke G1 + Steam → Filter Media G2 · *Retort G2* (adjacent good, see §6)
- **Hard carbon**: Biofuel G2/G3 or pitch + pyrolysis 1000–1500 °C under inert gas → Pure Carbon G2 · *Retort G3, Ventilation (inert purge).* Non-graphitising by design — disordered structure is the point. Feedstock decides yield: sugar/lignin/phenolic resin all work
- **Graphitisation**: Coke G3 + Tar G3 (pitch binder) → baked → Pure Carbon G4 · *Press (extrusion), Retort G3 (bake ~1000 °C), Furnace G3 (Acheson, 2800–3000 °C, weeks).* Enormous electricity. Produces the arc electrodes that the arc furnace itself needs — a genuine loop
- Natural graphite: mined, flotation → Pure Carbon G3 · *Crusher, Separator G4*

### Coal gas — graded by cleaning train, not by source
G1 Raw foul gas — burnable on site, corrosive
G2 Scrubbed town gas — pipeable, indoor burning
G3 Purified gas — chemical feedstock, engines

Uses: lighting, cooking, process heat in a Burner, self-heating the retort, Gas Turbine fuel, gas engines, hydrogen, syngas, carbon black.
*Hard to store — behaves like electricity. Needs a gasholder.*

### Ammonia liquor — ungraded byproduct
Fertiliser, nitriding gas, later nitric acid.

---

## 2. Metals — first recipes by capability tier

### Sources for mining and recycling

| Source | Materials and recipe implications |
| --- | --- |
| Primary mine deposits | Coal, natural graphite, iron ore (G1–G3), galena (lead), cassiterite (tin), zinc ores, manganese ore, bauxite (aluminium), chromium ore and copper ore. Alluvial cassiterite uses the placer route. Bauxite supplies alumina for aluminium smelting. |
| Primary quarry materials | Limestone, clay, silica sand and quartz. Dolomite is excluded from the resource roster. |
| Brine and desalination | Lithium comes from lithium-bearing brine. Desalination is the sole production source for Industrial Salt (sodium chloride). |
| Recycling | Recover late-game metals from e-waste and materials salvaged from existing buildings. The downstream refining recipes can operate on recovered concentrates, components and alloys. |
| Incidental mine byproducts | Tungsten, antimony and other geologically compatible ores or minerals can accompany an approved host deposit. Their presence and quantities depend on the material extracted. They have no dedicated seams, guaranteed output share or player-set percentage. |

Ore recovery and beneficiation can target the primary product’s grade. Incidental materials count against the mass extracted and are recorded at the quantity actually recovered. A tungsten-bearing byproduct can supplement recycled tungsten. See the [mine module briefs](mine-module-briefs.md) for the implications for assay, sorting and loadout.

### Tier 1 — open fire and crucible (under 700 °C)
| Metal | Recipe | Modules |
|---|---|---|
| Steel, scrap | Forge rework — cut, heat, hammer, never melt | Burner G1, Press G1 |
| Tin, scrap | Melt from solder and plate, 232 °C | Burner G1, Casting mould |
| Lead, scrap | Pot melt and skim, 327 °C | Burner G1, Casting mould |
| Zinc, scrap | Melt die-cast fittings, 380 °C | Burner G1, Casting mould |
| Aluminium, scrap | Melt at 660 °C under salt flux | Burner G1, Casting mould |

*Scrap aluminium is the best deal in the game: 660 °C for a metal whose ore route needs an arc furnace and a dam.*

### Tier 2 — charcoal and bellows (1100–1300 °C)
| Metal | Recipe | Modules |
|---|---|---|
| Lead, ore | Roast galena, reduce with charcoal | Burner G2, Process chamber, Exhaust |
| Copper, clean wire | Straight remelt and cast | Burner G2, Casting mould |
| Tin, ore | Pan alluvial cassiterite, reduce | Separator G1, Burner G2 |
| Iron, ore | Bloomery — solid-state reduction, forge the bloom | Burner G2, Process chamber, Ventilation, Press |
| Silver | Cupellation — air over molten lead | Burner G2, Process chamber |

### Tier 3 — refractory furnace and forced blast (1400–1600 °C)
| Metal | Recipe | Modules |
|---|---|---|
| Copper, mixed scrap | Fire refining — air blow, then poling | Burner G3, Process chamber, Casting mould |
| Iron, ore | Blast furnace → pig iron | Furnace G1, Carbon source, Ventilation, Exhaust, Casting mould |
| Manganese | Ferromanganese in blast furnace | Furnace G1, Carbon source |
| Steel | Puddling or crucible | Furnace G1, Process chamber, Injection lance |
| Zinc, ore | Sealed retort, condense vapour | Retort G2, Condenser |

### Tier 4 — acid and electricity
| Metal | Recipe | Modules |
|---|---|---|
| Copper, electrical | Electrorefining in sulfuric acid | Electrolyser G1, Liquid filter |
| Gold, from slime | Anode slime, cupelled | Burner G2, Process chamber |
| Nickel | Recover nickel from salvaged alloys and components, then refine | Furnace G2, Process chamber, Electrolyser |
| Alloy scrap | Sort and remelt — stainless, tool steel, Ti, W, Co | Separator G2, Furnace G2 |

### Tier 5 — arc furnace (heavy power)
Silicon (quartz + carbon) · Ferrochrome · Magnesium (recovered material) · Aluminium (Hall-Héroult + cryolite, ~14 MWh/t) · Calcium carbide

### Tier 6 — hydrogen, vacuum, leaching
Molybdenum, tungsten (hydrogen reduction) · Cobalt (leach + electrowin) · Gold from e-waste (acid leach) · Titanium from salvaged titanium-bearing components and alloys

### Tier 7 — solvent extraction
Lithium from brine · Rare earths · Tantalum · Platinum group refining

### Iron — three competing recipes
- **Blast furnace**: Ore + Coke G2 + Limestone → Pig iron + Slag + CO₂ + Coal gas. Cheap, needs coking coal
- **Electric smelting**: Ore + Pure Carbon G1 + Electricity → Pig iron + CO offgas · *Furnace G2/G3, Carbon source, Injection lance.* No coking coal needed — for hydro valleys
- **Hydrogen DRI + EAF**: Ore + Hydrogen + Heat → Sponge iron + Water vapour, then melt · *Shaft furnace, then Furnace G3.* Endothermic, so hungrier than it looks; consumes electricity twice over

### Copper — the ladder
G1 Fire-refined — castings and brass only
G2 Remelted clean wire
G3 Electrolytic — electrical use
G4 Oxygen-free / silver-bearing — high current, high temperature

*Early cementation route: scrap iron + copper solution → copper powder. Crude, pre-acid.*

*Conductor renamed to **Conductive Alloy** (§12). Core material split out as **Magnetic Core** (§12) — the two want opposite properties, so they are two goods.*

*Electrical Steel folded into **Magnetic Core** (§12).*

---

## 3. Chemicals

Eighteen graded goods replacing the earlier flat recipe list. Named compounds (nitric acid, caustic soda, cryolite) become **recipe names** rather than separate goods. Methanol, ethanol, ethylene, acetylene and ammonia moved to §7.

### Acid
One good. G1 Weak — acetic, dilute sulfuric · G2 Sulfuric — the workhorse · G3 Strong mineral — nitric, hydrochloric · G4 Hydrofluoric

**Recipes**: lead chamber (roast pyrite/bog iron → SO2 + air + water + nitre; *Burner, Contactor, lead-lined chamber*) · contact process (vanadium catalyst; *Reactor, Compressor*) · salt + sulfuric → HCl · chlorine + hydrogen burned → clean HCl · ammonia + oxygen + platinum → nitric · fluorspar + sulfuric → HF (**requires Monel or nickel vessel**)

**Consumed by**: copper electrorefining, batteries, phosphate fertiliser, wood hydrolysis, e-waste leaching, tanning, pickling, nitration, explosives, fluoropolymers.

*Abstraction accepted: recipes cannot name a specific acid. G4 exists mainly because HF gates all fluorine chemistry and needs special vessels.*

### Alkali
G1 Wood-ash lye and lime · G2 Soda ash · G3 Caustic soda (NaOH/KOH) · G4 Anhydrous / high purity

*NaOH and KOH are interchangeable for game purposes. Real differences are edge cases: potash soap is soft and liquid where soda soap is hard, and alkaline batteries specifically want KOH. Both absorbed into recipe flavour.*

**Recipes**: leach wood ash · Solvay or Leblanc for soda ash · causticise soda ash with quicklime · chlor-alkali electrolysis (co-produces Chlorine + Hydrogen)

### Chlorine
Kept as its own good — used far too widely to be a grade of anything.
**Made by**: brine electrolysis (*Electrolyser*, with brine prep: Separator, Contactor, Liquid filter)
**Consumed by**: PVC via EDC, water treatment, bleach, phosgene, titanium tetrachloride, hydrochloric acid, chlorinated solvents

*Only chlorine makes PVC — the chlorine is in every repeat unit. Fluorine gives PTFE and PVDF instead, a different and far more expensive family.*

### Fluorine
**Made by**: electrolysis of hydrofluoric acid + potassium salt
**Consumed by**: PTFE, PVDF, FKM seals, refrigerants, uranium chemistry, NF3 for semiconductor etch

### Oxygen
**Made by**: air separation (*Compressor, Electric Condenser*); electrolysis byproduct
**Consumed by**: steelmaking (BOF), oxy-fuel burners, welding, medical, rocket oxidiser, wastewater aeration

### Nitrogen
**Made by**: air separation
**Consumed by**: inert blanket for retorts and dry rooms, ammonia synthesis, liquid nitrogen for cryogenics, food packaging, purging

### Air Gas
The rarities from the same plant, graded by separation difficulty.
G1 Compressed air · G2 Argon · G3 Neon, krypton, xenon · G4 Helium

**Consumed by**: argon for welding shields and every superalloy melt; neon for lithography lasers; xenon for ion thrusters; helium for leak testing and cryogenics

### Limestone
Its own good — used far too widely to be only a flux.
**Uses**: flux (via Crusher), lime (via Burner), cement raw feed, flue-gas desulfurisation

### Flux
G1 Ground limestone — *Limestone + Crusher* · G2 Fluorspar and borax · G3 Cryolite · G4 Synthetic slag conditioners

*Grinding is genuinely all Flux G1 needs — you are increasing surface area so it slags properly. Cryolite at G3 is **made**, not mined: hydrofluoric acid + alumina + soda ash, which ties the aluminium chain to the fluorine chain.*

### Industrial Salt
Sodium chloride from desalination. **Uses**: chlor-alkali, soda ash, curing and preserving, hide treatment, de-icing.

### Mineral Salts
G1 Naturally occurring salts recovered incidentally from eligible mine feed · G2 Refined · G3 Synthesised
Absorbs sulfates, nitrates, ammonium salts, copper sulfate, phosphates. *Copper sulfate for vineyards, sodium sulfate from the HCl route, nitrates for explosives and fertiliser.*

### Lithium Salt
G1 Brine concentrate · G2 Carbonate · G3 Hydroxide (what modern cathodes want)

### Fertiliser
G1 Compost and manure · G2 Bone meal and potash · G3 Superphosphate · G4 NPK compound

### Explosive
What stops mining being a man with a pick.
G1 Black powder · G2 Dynamite · G3 TNT and ANFO · G4 Shaped and precision

### Solvent
G1 Turpentine and ethanol · G2 Acetone and naphtha · G3 Chlorinated · G4 Specialised (NMP, photoresist strippers)

### Pigment
G1 Earth — ochre, iron oxide · G2 Lead and zinc white · G3 Titanium dioxide · G4 Organic and phthalocyanine

### Toiletries
G1 **Soap** — tallow or oil + Alkali G1. Glycerine is a byproduct
G2 Hard soap, tooth powder, shaving soap — + Alkali G2, salting out
G3 Shampoo, toothpaste, deodorant — + synthetic surfactants, Pigment, fragrance
G4 Cosmetics and personal care — + emulsifiers, preservatives, packaging

### Cleaning Products
G1 Lye, sand scour, vinegar — Alkali G1, Acid G1
G2 Washing soda, bleach, scouring powder — Alkali G2, Chlorine
G3 Synthetic detergent — surfactants from Olefins or Aromatics, builders, Mineral Salts
G4 Enzymatic and specialised — biological detergent, degreasers, CIP chemicals for food and pharma plant

*Both ladders are **consumer demand**, not industrial inputs — they drive settler health, morale and disease rates rather than feeding other recipes. Cleaning Products G4 is the exception: clean-in-place chemistry is a hard requirement for food processing and pharmaceutical production.*

### Other chemical goods defined elsewhere
| Good | Section |
|---|---|
| Quicklime / slaked lime | Recipe on Limestone |
| Ammonia, methanol, ethanol, acetylene, phosgene, formaldehyde | §7 Petrochemicals |
| Calcium carbide | §7 (arc furnace, ~3 MWh/t) |
| Filter Media, named reagents, catalysts | §6 Consumables |
| Sodium metal | §2 Metals — Downs cell, reductant for titanium and zirconium |

---

## 4. Plastics — two ladders, split by processing behaviour

Two goods, each with its own four-grade ladder: **Thermoset Plastics** and **Thermoplastics**. They are not interchangeable — a recipe names one or the other.

### Thermoset Plastics — moulded once, chars rather than melts
First ladder, **four grades**. The named polymers are *examples* of what a grade stands for; they guide which recipes make that grade (several recipes can produce the same grade) and are not goods themselves.

| Grade | Example polymer | Chain | Modules |
|---|---|---|---|
| G1 | Phenolic (Bakelite) | Coal + wood | 5 |
| G2 | Urea-formaldehyde | Coal + air + water | 7 |
| G2 | Melamine | Coal + air + water | 8 |
| G3 | Unsaturated polyester | Coal + oil *or* carbide | 9 |
| G4 | Epoxy | Coal + salt + oil | 10 |

Progression axis: **fibre reinforcement** (chopped → glass → carbon).

### Thermoplastics — remeltable, extrudable
Second ladder, **four grades**; the twelve polymers below are examples that guide the recipes for each grade.

| Grade | Example polymer | Chain | Modules |
|---|---|---|---|
| G1 | PVC (carbide route) | Limestone + coal + salt | 6 |
| G1 | PVC (oil route) | Oil + salt | 7 |
| G1 | Polystyrene | Coal + ethylene source | 8 |
| G2 | Polyethylene | Oil | 6, but Compressor G4 (1400 bar) |
| G2 | Polypropylene | Oil + Ziegler-Natta catalyst | 6 |
| G2 | PET | Oil or rich coal tar | 8 |
| G3 | Acetal | Wood or coal gas | 5 modules but high knowledge cost — unzipping, needs end-capping, anhydrous feed |
| G3 | Polycarbonate | Coal + salt (phosgene) | 9 |
| G3 | Nylon | Coal + air + water | 9 |
| G3 | ABS | Coal + carbide + ammonia | 12 — three monomer chains converge |
| G4 | PTFE | Fluorspar + salt + methane | 8. Needs Monel vessels |
| G4 | Polyimide | Oil or rich coal tar | 10 |

Progression axis: **chemistry** (chlorine → cracking → ammonia → fluorine).

**Five routes to PVC/plastics**: coal tar (thermosets, 4 modules, no electrolyser — earliest) · carbide (6, no oil) · wood ethanol (6, competes with food) · light sweet oil (7, only route needing cryogenics, but widest byproduct spread) · CO₂ + hydrogen (6, but G4 reactors twice and zeolite catalysts — endgame)

**Salvaged Plastic** is its own good, and recycled is *worse* than virgin: mixed, contaminated, degraded chains. Drainage pipe and floor tiles only.

*Food-safe is a boolean flag, not a grade.*

---

## 5. Rubbers

One good, **Rubber**, four grades; as with plastics the named rubbers are examples that guide the recipes for each grade.

| Example | Grade | Chain | Modules |
|---|---|---|---|
| Natural rubber | G1 | Latex plantation | 3 — cheapest polymer in the game |
| Reclaimed rubber | G1 | Scrap tyres | 4 |
| SBR | G2 | Coal or wood ethanol (Lebedev) | 8 |
| Butyl | G2 | Oil | 7 |
| Neoprene | G3 | Carbide + salt | 7 |
| Nitrile | G3 | Ethanol + ammonia | 9 |
| Silicone | G4 | Sand + coal + salt | 7 |

---

## 6. Consumables & Media

### Filter Media — consumable with `runs_per_unit`, regenerable
G1 Clay / fuller's earth — fuel polishing, water clarification, decolourising
G2 Activated carbon — from Coke G1 or bone char, steam-activated. Organics, drinking water, sugar
G3 Ion exchange resin — demineralised water, boiler feed, metal recovery from leach liquor
G4 Membrane — ultrapure water, gas separation, semiconductors

Regeneration restores a fraction at a fuel cost, and **emits whatever the media absorbed**.

### Named reagents (chemically specific, not interchangeable)
Bog iron oxide → H₂S removal (converts to iron sulfide; spent oxide sells to the acid works) · Wash oil / creosote → benzole absorption · Lime → acid gas · Amine → CO₂ capture

### Catalysts — capital, not consumed
**Decision: indefinite, non-depreciating.** One payment, runs forever. Optionally non-recoverable until the building is demolished. Catalyst *grade* sets recipe yield (iron 60% → promoted iron 85% for ammonia), so upgrading is a capital swap rather than a new recipe.

Specific catalysts: iron (ammonia) · cobalt/iron (Fischer-Tropsch) · Cu-Zn (methanol) · vanadium (sulfuric acid) · platinum (nitric acid) · zeolite (cracking, MTO) · Co-Mo (hydrotreating) · alumina (ethanol dehydration) · Ziegler-Natta (polypropylene)

Early recipes genuinely need no catalyst: coking, charcoal, fuel polishing, thermal cracking. First catalyst encounter should be ammonia synthesis.

---

## 7. Petrochemicals & Hydrocarbon Goods

Nineteen goods covering the whole gas, liquid and chemical-feedstock layer. Two deliberate merges: **Olefins** folds ethylene, propylene and butadiene into one graded good; **Lubricant** folds base oil and wax together.

### Gases

| Good | Grades | Made by | Consumed by |
|---|---|---|---|
| **Coal gas** | G1 raw foul · G2 scrubbed town gas · G3 purified | Retort + condenser + contactor train | Lighting, cooking, process heat, Gas Turbine fuel, gas engines, retort self-heating |
| **Fuel Gas** | G1 LPG (propane, butane) · G2 Syngas (CO + H2) · G3 purified / hydrogen-rich | G1 from cracker and refinery tops; G2 from gasification or reforming; G3 scrubbed | Burning (Burner, Gas Turbine, District Heating) accepts G1+; **synthesis demands G2+** (methanol, Fischer-Tropsch, ammonia) |
| **Methane** | — | Natural gas, anaerobic digestion, coal gas fraction | Reforming to syngas, carbon black, PTFE chain, fuel |
| **Ethane** | — | Natural gas, cracker | Steam cracking to Olefins |
| **Olefins** | G1 mixed (unseparated) · G2 polymer-grade light (ethylene-rich) · G3 polymer-grade heavy (propylene, butadiene) | Cracking, ethanol dehydration, MTO | G1 burn or crude polymer; G2 polyethylene, PVC via EDC, glycol; G3 polypropylene, acrylonitrile, SBR, nitrile |
| **Acetylene** | — | Calcium carbide + water | VCM, neoprene, welding, interwar chemistry backbone |
| **Hydrogen** | — | Electrolysis, reforming, chlor-alkali byproduct | Hydrotreating, ammonia, DRI steel, fuel cells, hydrogenation; as a fuel its specialist is the **Hydrogen Turbine** (not in the game yet) |
| **Carbon monoxide** | — | Carbide furnace offgas, gasification, coke oven | Phosgene (polycarbonate), acetic acid, Mond nickel refining. *Otherwise vented* |
| **Carbon dioxide** | — | Combustion, calcination, fermentation, amine capture | Carbonated drinks, urea, sCO2 working fluid, carbonates, EOR |
| **Ammonia** | — | Haber-Bosch; early routes from urine, bone retort, coke liquor | Fertiliser, nitric acid, nitriding, refrigerant, acrylonitrile |

*Olefins grade is set by **separation difficulty**, not chemistry: G1 comes straight off the cracker, G2 needs Compressor + cryogenic Condenser, G3 needs more column stages. Maps directly onto module grades.*

### Liquids

| Good | Grades | Made by | Consumed by |
|---|---|---|---|
| **Naphtha** | G1 stale (salvaged, light ends lost) · G2 fresh | G2: crude column, plastic pyrolysis, delayed coking, Fischer-Tropsch; G1 → G2 by stale fuel recovery | Cracker feed, solvent, motor spirit blending |
| **Kerosene** | — | Crude column middle cut | Lamps, jet fuel, heating, Gas Turbine fuel, solvent |
| **Diesel** | G1 stale (salvaged: water, microbes, gums) · G2 fresh | G2: crude column, FT; G1 → G2 by stale fuel recovery | Engines, trucks, locomotives, Gas Turbine fuel |
| **Heavy oil fraction** | — | Crude column bottoms | Burner and boiler fuel, vacuum column feed, coker feed, bitumen |
| **Methanol** | — | Wood distillation; syngas + Cu-Zn catalyst | Formaldehyde, acetic acid, MTO, fuel |
| **Ethanol** | — | Grain/sugar fermentation; wood acid hydrolysis | Dehydration to Olefins, solvent, antiseptic, fuel |
| **Lubricant** | G1 mineral oil + wax · G2 synthetic · G3 fire-resistant phosphate ester | Vacuum column; synthesis | Bearings, hydraulics, engines, greases. **Wax fraction**: candles, waterproofing, investment casting patterns, polish, MDF moisture barrier |
| **Sour water** | — | Refinery and coke oven condensate | Stripped to recover Ammonia + H2S; H2S to Claus to Sulfur |

### Solids & mixtures

| Good | Grades | Made by | Consumed by |
|---|---|---|---|
| **Tar** | G1 crude · G2 road tar · G3 pitch | Retort, tar dehydration, tar distillation | G1 waterproofing; G2 roads, roofing, sleepers; G3 electrode and briquette binder |
| **Aromatics** | — | Tar distillation, catalytic reforming, benzole scrubbing | **Phenol** to thermosets and antioxidant; **benzene/toluene** to nylon, styrene, explosives; **xylene** to PET; **naphthalene** to phthalic anhydride; **creosote** to timber treatment and benzole washing |
| **Sulfur** | — | Claus unit from H2S; pyrite roasting | Sulfuric acid, vulcanisation, vineyard dusting, gunpowder |

*Phenol is folded into Aromatics as an aromatic; Propylene is folded into Olefins. This resolves the "phenol or propylene" question by keeping both as members of larger families.*

### Crude oil — input only, routed by recipe, never a satisfaction ladder
G1 sour heavy · G2 sour medium · G3 medium sweet · G4 light sweet

Nothing consumes crude except a Column, so the "higher satisfies lower" rule never fires. Progression comes from **deposit distribution**, not grade: light sweet exists in small shallow pockets and old tank farms — enough to learn on, not to industrialise. Heavy sour is the big field still there in year thirty, and it needs vacuum column + coker + hydrotreater + Claus before reaching the same endpoint.

*Crude grade does not change **what** you build at the end — it changes how much plant sits in front of it. The last four nodes (cracker, compressor, cryogenic condenser, polymerisation reactor) are identical on every route.*

### Stale fuel recovery
Decades-old stored fuel fails two different ways: **diesel** grows water, microbes and dissolved gums but keeps its boiling range; **naphtha and petrol** lose their light ends to evaporation, so distillation cleans them but cannot restore volatility.

- Diesel G1 (stale) → Separator (outside) → Column, 2 slots: Contactor above, **Burner below** → Diesel G2 + Oil waste
- Naphtha G1 (stale) → same shape at higher tray grade → Naphtha G2 + Oil waste
- As **cracker feed** naphtha is finished at that point; as **motor spirit** it needs butane blended back in
- **Oil waste** absorbs water bottoms, bio sludge, filter cake, spent media and gum residue. Sinks: burn dirty in a Burner, landfill, or coke it later
- Antioxidant (phenol, via Aromatics) is an **optional input** raising shelf life or output grade
- Gum residue is effectively Tar G1 — so salvage feeds the tar line before any coal chemistry exists

---

## 8. Manufacturing goods

### Wire and pipe
Wire: Casting mould → Rolling mill (hot rod) → **Drawing** → Process chamber + varnish (enamelled)
Pipe: Casting mould → **Extrusion** over a mandrel (soft copper), or Rolling mill + piercing (seamless steel)

**Drawing & Extrusion Works G1–G4** — one module, two capabilities (`draw`, `extrude`), never substitutable. Wire is always drawn; extrusion never makes wire. G4 adds seamless tube, fine profiles, cladding, powder compaction.

**Additive Works G1–G4** — parallel module, not a forming upgrade. ~1/10 the throughput, high energy per kilo, unfused powder loss. Justified only where geometry is otherwise impossible (internal cooling channels, lattices, one-piece assemblies). Feedstock gate sits on the recipe: G1 coarse milled powder, G2+ spherical gas-atomised.

### Module upgrade multipliers (apply to every recipe, not just new ones)
The doubling ladder in [Buildings & Modules](buildings-and-modules.md) is authoritative: throughput 1x / 2x / 4x / 8x / 16x, energy per run 1x / 1.5x / 2.25x / 3.375x / 5.06x (energy per unit output falls ~25% per grade), labour per run 1x / 2x / 1.5x / 1x / 0.5x → 0x. Alongside it: yield ~0.85 / 0.92 / 0.96 / 0.98, tooling `runs_per_unit` rising.

---

## 9. Heat Battery (new module)
Charges on surplus electricity, discharges as heat or (poorly) back to electricity.

G1 Sand / crushed rock — 600–800 °C
G2 Ceramic / firebrick — higher ceiling, better cycling
G3 Molten salt — nitrate to 565 °C, chloride higher
G4 Molten silicon or graphite — 1800 °C+, but **graphite needs inert gas or vacuum**, tying it to the nitrogen supply

Round trip to **electricity** is Carnot-limited: 30–40%, not 50–60%.
Round trip to **process heat** is 90%+ — so it is a poor grid battery and an excellent kiln feed.
Duration scales with grade and with insulation goods (rock wool → aerogel). Large masses lose proportionally less.

---

---

## 10. Minerals, Glass & Construction Materials

### Sand
G1 Pit / river sand — concrete, mortar
G2 Washed or manufactured sand — better concrete, filter beds · *Crusher, Separator, Liquid filter*
G3 Silica sand, low iron — container and flat glass
G4 High-purity quartz — optical, crucibles, semiconductor

**Desert sand is useless for concrete.** Wind-rounded grains do not interlock. River and crushed-rock sand work; dune sand does not. Deposits should reflect this.

### Glass
G1 Bottle glass — impure sand + soda ash + lime. Green, bubbly
G2 Flat glass — cylinder/crown blowing early; **float on a tin bath** later
G3 Low-iron / borosilicate — solar glass, labware, cookware
G4 Alkali-free / fused silica — displays, optical fibre, lenses

**Recipes**
- Batch: Sand G3 + Soda ash + Limestone → Glass · *Burner G3, Process chamber*
- **Cullet**: Broken glass (city scrap) + minor batch → Glass. ~30% less energy, lower melt temperature, cullet can replace most of the batch. A settlement stripping ruins makes glass far cheaper than one starting from sand
- Float: Glass G2 + molten Tin → flat sheet · *Process chamber, Cooling*

### Cement
G1 Lime mortar — lime + sand
G2 Pozzolanic — lime + fly ash or calcined clay
G3 Portland — rotary kiln, 1450 °C, + gypsum
G4 Blended low-carbon — clinker cut with slag, fly ash, calcined clay

**~60% of cement CO2 comes from calcination, not fuel.** Driving CO2 out of limestone *is* the reaction. Clean fuel does not fix cement; only blending reduces it. This is the emission the player cannot engineer away.

### Concrete
G1 Mass concrete — cement + aggregate + water
G2 Reinforced — + Rebar + plasticiser
G3 Prestressed / UHPC — + silica fume, steel or PP fibre, tensioned strand

### Rebar
G1 Mild steel · G2 Galvanised or epoxy-coated · G3 Stainless or glass-fibre bar (marine, permanent)

### Concrete Block / Precast
G1 CMU — cement + sand + fly ash
G2 Precast panel — Concrete G1 + Rebar G1
G3 Prestressed — Concrete G2 + tensioned wire (sleepers, bridge beams)

### Roof Tiles
G1 Thatch or timber shingle · G2 Clay tile or slate · G3 Concrete tile · G4 Metal sheet or membrane

### Insulation
G1 Straw, sawdust, EPS · G2 Glass wool, rock wool · G3 Polyurethane foam · G4 Aerogel, multi-layer
*Grade drives Heat Battery duration and building running cost.*

### Windows
Frame: G1 timber or PVC · G2 aluminium with nylon thermal break · G3 composite with PU break
Glazing: G1 single float · G2 double with low-E silver coat + argon · G3 triple/laminated with PVB + krypton
Hardware: G1 zamak · G2 brass + tool steel · G3 stainless + control unit

### Pipe
There are no separate plastic, copper and steel pipe goods: **Piping** (§12) is the one good, and its grade says what it is made of. All of it is extruded or drawn — **one module (Drawing & Extrusion Works) serves every Piping grade.**

---

## 11. Equipment

**The Compressor is the only module that is also a good** (owner, 2026-09-18). It is manufactured in an Assembly shop and consumed as capital, *together with other construction goods*, to install the Compressor module. **Every other module is built directly from construction goods** — parts, alloys, materials and the component goods below — with no matching equipment good: there is no Generator, Pump, Conveyor or Vacuum Pump good. Motor, Engine, Drill, Lighting and Hydraulic Equipment are component and consumer goods that recipes and construction costs consume; they are not modules. A salvaged G1 short-circuits the manufacturing step, which is why working salvage is worth more intact than melted.

### Compressor
Used far more widely than its name suggests — it is a prerequisite for iron, not a reward for construction.

| G | What it is | Inputs |
|---|---|---|
| G1 | Bellows, water-powered blower | Frame G1, Insulator G1 (leather/cork), Moving Parts G1 |
| G2 | Piston / reciprocating | Vessel G2, Moving Parts G2, Motor G2 or Engine G2, Piping G2 |
| G3 | Multistage centrifugal | Moving Parts G3, Vessel G4, Motor G3, Electrical Components G3 |
| G4 | Hyper / hermetic | Moving Parts G4, Vessel G5, High-Temp Alloy, Chips |

**Consumed by**: blast air for furnaces and cupolas, forced-draught burners, the gas works exhauster, refrigeration and the coolant-driven Condenser ladder, air separation (N2/O2/Ar), high-pressure synthesis (ammonia 200 bar, methanol, Fischer-Tropsch, polyethylene 1400 bar), gasholders and compressed cylinders, 700-bar hydrogen, pneumatic conveying, air brakes, turbochargers, and the compressor section of every gas turbine.

### Motor
| G | What it is | Inputs |
|---|---|---|
| G1 | Salvaged — found, not made; reconditioned by rewinding | *recondition:* Wire G2 (rewind), Insulator G2 |
| G2 | DC brushed — commutator, brushes, wound field. *No magnets needed* | Wire G2, Magnetic Core G1, Moving Parts G2, Insulator G2 |
| G3 | AC induction — robust, still no magnets | Wire G2, Magnetic Core G2, Moving Parts G2, Insulator G3 |
| G4 | PM servo | Wire G3, Magnetic Core G3, Nd-Fe-B + dysprosium, Moving Parts G3, Chips |
| G5 | SynRM / wound-rotor — **no rare earths** | Magnetic Core G3-4, Wire G3, Moving Parts G4, Chips G3, Electrical Components G4 |

*G5 needs less material and more control, so it is the rung where Chips become more valuable than Neodymium. A settlement that never found rare earths can still reach the top of the ladder if its electronics are good.*

### Engine
G1 Salvaged and reconditioned
G2 Stationary single-cylinder gas or oil engine — cast iron, slow, forgiving. *Vessel G1-2, Moving Parts G2, Tool G4*
G3 Multi-cylinder diesel — injectors, precision bores. *Requires Tool G5, Moving Parts G3, Fastener G3*
G4 Turbocharged with ECU — Inconel turbine wheel, Chips, Electrical Components G4

### Generator — a module, not a good
G1 Salvaged · G2 Dynamo (DC) · G3 Alternator (AC) · G4 Turbogenerator, hydrogen-cooled
Construction cost: a **Motor** of the matching grade (the same machine run backwards) + Frame + Wire + Electrical Components, all rising by grade. **No Engine**: a Generator makes no power of its own. Its shaft power comes from outside the module — a steam engine, turbine, water wheel or equivalent prime mover on the shaft network.

**Genset** is therefore a pairing, not a Generator cost: a prime mover beside a Generator. Portable power, and what a settlement builds before it has a grid.

### Pump — a module, not a good
Shares the Compressor ladder's shape; liquids rather than gas. Built from construction goods (Vessel, Moving Parts, Piping, Motor or Engine).
G1 Hand / salvaged · G2 Piston and gear · G3 Centrifugal, multistage · G4 Hermetic and high-pressure

### Drill
G1 Hand auger and pick
G2 Pneumatic rock drill — *needs the Compressor, the early reason to build one*
G3 Rotary rig — diesel and hydraulic
G4 Deep and directional — Chips, Moving Parts G4

### Lighting
Each rung uses a different chain already built, and lighting drives settler productivity and safety — so it is a consumer of industry, not only an input.
G1 Oil lamp — tallow, glass, wick
G2 Gas mantle (Welsbach: thorium or cerium oxide, fed by the gas works) or carbon arc
G3 Incandescent — tungsten filament, Vacuum Pump, argon fill, glass bulb
G4 LED — GaN chip, YAG phosphor, driver

### Hydraulic Equipment
Pneumatics folds into this ladder — near-identical components, working fluid is just air from the Compressor.

| G | What it is | Inputs |
|---|---|---|
| G1 | Salvaged — cylinders and rams found with perished seals, derated | *recondition:* Insulator G2 (new seals), Lubricant G1 |
| G2 | Low pressure — gear pumps, mineral oil, rubber seals | Vessel G2, Piping G2, Moving Parts G2, Insulator G2, Lubricant G1 |
| G3 | High pressure — piston pumps, precision valves, PTFE seals | Vessel G4, Piping G4, Moving Parts G3, Insulator G4, Electrical Components G3, Lubricant G2 |
| G4 | Servo — proportional valves, position feedback | Moving Parts G4, Chips, Lightweight Alloy G4, Electrical Components G4 |

**Hydraulic fluid is its own consumable**: G1 mineral oil, G2 synthetic, G3 fire-resistant phosphate ester. A leak near a furnace is a real failure mode.

**Consumed by**: presses, excavators, brakes, aircraft controls, injection moulding, forging.

### Conveyor — a module (line piece), not a good
The table is its construction cost per grade. Grade means **throughput**, nothing else. Metal frame and a rubber belt; no belts-vs-screws-vs-elevators distinction.

| G | Frame | Belt | Drive | Relative throughput |
|---|---|---|---|---|
| G1 | Frame G1 | Insulator G1 (canvas, leather) | hand or shaft drive | 1x |
| G2 | Frame G2 | Rubber G1 | Motor G2 | 3x |
| G3 | Frame G2 | Rubber G2 | Motor G3 | 6x |
| G4 | Frame G3 | Rubber G3 | Motor G4-5 + Chips | 12x |

---

## Vehicles

### Powertrain as a tag, not a good
A Truck G4 can be built as ICE, hybrid, electric or hydrogen. These are **separate recipes producing the same good at the same grade**, differing only in a `powertrain` tag set at manufacture.

- Goods table stays at one entry per vehicle; stockpiles key on **(good, grade, powertrain)**
- The tag decides which fuel the vehicle draws in service — and therefore what infrastructure the settlement must run
- Recipes consuming vehicles can accept any powertrain or demand a specific one

| Tag | Fuel drawn | Infrastructure implied |
|---|---|---|
| Steam | Fuel Coal / Solid Biofuel | Water stops, ash disposal |
| ICE | Diesel or Motor spirit | Refinery or FT plant, fuel depots |
| Hybrid | Diesel + Battery | Both, plus battery supply |
| Electric | Electricity | Grid reach, chargers, battery supply |
| Hydrogen | Compressed hydrogen | Electrolyser, Compressor G4, tank farm |

*This is the point of the tag: it is not cosmetic. Running four powertrains means running four fuel chains, so most settlements will standardise — and that standardisation is a real strategic commitment.*

### Agricultural Equipment
Abstraction of all farm vehicles and implements.
G1 Hand tools — plough, scythe, flail. *Frame G1, Tool G2*
G2 Animal-drawn — seed drill, harrow, cart. *+ Moving Parts G1, Wire G1*
G3 Tractor and implements — *Engine G3, Hydraulic G2, Moving Parts G2, Sheet G2*
G4 Combine and precision — *Chips, Hydraulic G3, Motor G4, Electrical Components G3*

### Truck
G1 Salvaged truck — found, derated, unreliable
G2 Pickup truck
G3 Large van
G4 Lorry
G5 Articulated or driverless lorry — *+ Chips G3, Electrical Components G4*

### Car
G1 Salvaged car · G2 Steam car · G3 Diesel car · G4 Modern car · G5 Driverless car

*G3 to G4 is mainly **fuel consumption and powertrain tolerance**: G3 accepts one powertrain, G4 accepts any and burns significantly less. G5 adds autonomy.*

### Locomotive
G1 Motorised cart on rails · G2 Steam locomotive · G3 Diesel · G4 Electric · G5 High-power electric

*Electric grades require Overhead Catenary or third rail, so the locomotive grade gates on grid build-out rather than on manufacturing alone.*

### Ship
G1 Small · G2 Medium · G3 Large
Powertrain tag applies: sail and steam at G1-2, diesel and electric above.

---

### Construction Equipment — a *cost*, not a producer
Consumed as capital on **advanced** construction recipes only. Early and mid-tier buildings (including the blast furnace, which gates too much downstream) require none.

| G | What it is | Inputs |
|---|---|---|
| G1 | Hand tools, winch, scaffold, jackhammer | Frame G1, Tool G2, Moving Parts G1, Fastener G1, Piping G2 + Compressor G1 |
| G2 | Excavator, loader, mixer, dump truck | Frame G2, Sheet G2, Moving Parts G2, Hydraulic G2, Vessel G2, Wire G2, Engine G3 |
| G3 | Tower crane, hoist, concrete pump | Frame G3, Moving Parts G3, Hydraulic G3, Electrical Components G3, Wire G3, control unit |
| G4 | Heavy lift, automated plant | Frame G4, Moving Parts G4, Hydraulic G4, Chips, Lightweight Alloy |

*G4 is optional — three grades may be enough unless you want a gate on dams, launch pads and supercritical plant. Tall housing is the intended G3 gate.*

---

## 12. Alloys & Parts

Five alloy families, each with its own ladder, plus a matching **Parts** good made by forming and machining. Parts inherit the alloy grade; the *manufacturing* module grade decides yield and precision.

### Iron
G1 Bloomery / wrought iron — soft, fibrous, forge-welds well
G2 Cast iron — brittle, excellent in compression
G3 Ductile iron — magnesium-treated, tough

### Steel
G1 Puddled / crucible — variable carbon
G2 Mild steel — structural, plate, rebar
G3 Alloy steel — Cr-Mo, boiler tube, shafts, gears
G4 Tool steel — hardened, cutting and forming

### Durable Alloy — hardness and wear
G1 Case-hardened steel — carbon pack in a Retort
G2 Tungsten carbide + cobalt
G3 Silicon carbide / CBN
G4 Synthetic diamond

### Conductive Alloy — carries current
Low resistivity is the whole point.

G1 Iron wire, salvaged mixed copper — overhead lines, fencing, telegraph, low duty
G2 Electrolytic copper — general wiring, enamelled winding wire
G3 Oxygen-free or silver-bearing copper — high current, high temperature
G4 Superconductor, carbon fibre conductor

**Consumed by**: Wire (part), motor and generator windings, transformer windings, busbar, cable.

### Magnetic Core — carries flux
**High** resistivity is the point — silicon is added to electrical steel precisely to raise it and cut eddy currents. The opposite of Conductive Alloy, which is why they are separate goods.

| G | Material | Made from | Used in |
|---|---|---|---|
| G1 | Soft iron, plain laminations | Steel G2 + Sheet G2, annealed | Electromagnets, relays, early dynamos |
| G2 | Non-oriented silicon steel | + metallurgical Silicon, cold-rolled | Motors, generators, small transformers |
| G3 | GOES (grain-oriented) | + controlled rolling and annealing under inert gas | Distribution and power transformers |
| G3 | **Ferrite** — sibling recipe, same grade | Iron oxide + zinc/nickel oxide, sintered | High-frequency: switch-mode supplies, inductors, induction heating |
| G4 | Amorphous / nanocrystalline | Rapid-quench ribbon casting | Lowest loss, compact, high frequency |

*Ferrite sits beside GOES rather than above it — a ceramic, not an alloy, and better at high frequency while worse at bulk power. Same grade, different recipe, different job.*

**Consumed by**: Transformer, Motor, Generator, Electrical Components (inductors), induction heating.

### Flexible Alloy — spring, fatigue and formability
G1 Spring steel
G2 Beryllium-copper — springs, contacts, non-sparking
G3 Maraging steel — high strength, low distortion
G4 Nitinol / shape memory

### Lightweight Alloy — strength per mass
G1 Cast aluminium (recycled, silicon-bearing)
G2 Wrought aluminium (6xxx/5xxx extrusion and sheet)
G3 Magnesium alloy / Al-Li
G4 Ti-6Al-4V / Al-Sc / Al-Be

### High-Temperature Alloy
G1 Stainless steel · G2 Nichrome · G3 Inconel · G4 Single-crystal blade alloy

### Parts goods — nine, condensed

**The part is the good; the alloy family sets the grade.** This avoids 7 families x N part types. A Moving Part G1 is babbitt-and-cast-iron; G3 is alloy steel and ceramic hybrid bearings. The alloy families are stocked goods and the *inputs* to these recipes.

| Part | What it absorbs | Typical alloy family | Modules |
|---|---|---|---|
| **Fastener** | Bolts, rivets, nails, screws, pins, clips | Steel, Flexible | Press, Machine Tool |
| **Insulator** | Ceramic bushings, thermoset mouldings, seals, gaskets, bobbins | *Non-metal:* Ceramic, Thermoset, Rubber, PTFE | Press, Burner (fire), Casting mould |
| **Frame** | Beams, angle, rail, chassis, structural sections, brackets | Steel, Lightweight | Rolling mill, Press, Joining |
| **Sheet** | Plate, sheet, foil, stamped panels, cladding | Steel, Lightweight, Conductive | Rolling mill, Press |
| **Vessel** | Tanks, drums, housings, pump bodies, engine blocks, pressure shells | Iron, Steel, High-Temp | Casting mould, Press, Joining |
| **Piping** | Pipe, tube, ducting, manifolds, heat exchanger tube | Clay or Lead · Steel *or* Thermoplastic G2+ · Copper G3+ · High-Temp G2+ | Drawing & Extrusion, Rolling mill |
| **Wire** | Wire, cable core, rod, springs, mesh, filament | Conductive Alloy, Flexible | Drawing & Extrusion, Process chamber (anneal, varnish) |
| **Tool** | Cutting tools, dies, moulds, jigs, hand tools, drill bits | Durable, Steel G4 | Machine Tool, Press, Burner (heat treat) |
| **Moving Parts** | Gears, bearings, shafts, valves, cams, blades, impellers, pistons, linkages | Steel, Durable, High-Temp, Flexible | Machine Tool, Casting mould, Press, Additive |

**Grade rules**
- Part grade = grade of the alloy consumed
- The **forming module grade** sets throughput, yield and achievable tolerance — a G4 alloy worked on a G1 Machine Tool still yields a G4 part, but with poor tolerance and high scrap
- Higher satisfies lower within each part ladder

**The recursive one**: **Tool** is the capital input for the Machine Tool, Press and Casting mould modules. Better tools require the tools you are trying to make, so precision compounds slowly and cannot be skipped by finding a blueprint. This is the real gate on late-game goods, not tech unlocks.

**Moving Parts is deliberately the broadest** — it absorbs everything that rotates, slides or transmits force, and it is the part most sensitive to both alloy grade and module grade. Expect it to be the bottleneck good in most machinery recipes.

### Part grade ladders

**Tool** — six grades, tracking *power source and control*, not cutting material. **Broken Tools** is a separate good, found as salvage and repaired into Tool G1–G2; it is not a rung of this ladder. The edge material (carbide, SiC, diamond) is a separate input that rises alongside, not the thing that defines the grade.

| G | Tool | Bill of materials |
|---|---|---|
| G1 | Hand tool | Iron G1, wood |
| G2 | Steel hand tool | Steel G2–G4, wood or thermoset handle |
| G3 | Powered hand tool | Thermoset G1 housing, Wire, Moving Parts G1, Fastener G1. *Bakelite housings are historically correct here* |
| G4 | Bench tool | Thermoplastic G2–3, Sheet G2, Rubber, Moving Parts G2, Fastener G2–3 |
| G5 | Machine tool | Electronic Components G2, Plastic G3–4, Hydraulic Equipment G1, Moving Parts G3, Fastener G4 |
| G6 | Precision / CNC | Everything at G5 **plus** Chips + control unit, Durable Alloy G4 edge, Vessel G2, Frame G2, Hydraulic G2 |

*G6 adds control on top of G5 rather than swapping it out — precision comes from control, not from a harder edge.*

**Vessel** — five grades
- G1 Clay or iron — jars, riveted iron, barrels, atmospheric only
- G2 Steel — welded, low pressure
- G3 Hard plastic + aluminium — corrosion-resistant, light, still low pressure
- G4 Durable Alloy G1 + Conductive Alloy G1 — hardened and lined, moderate pressure and wear; bronze and brass fittings, jackets and tube sheets
- G5 Durable Alloy G2+ , High-Temp Alloy G1+ and Conductive Alloy G2+ — stainless, Monel, Inconel; high pressure, corrosive service, and copper or aluminium where heat has to move through the wall

*Three properties are in play at the top of this ladder and they pull different ways. **Durable** resists wear and abrasion (slurry vessels, reactor liners). **High-Temp** resists heat and corrosion (pressure shells, chemical service). **Conductive** moves heat through the wall (jackets, coils, heat exchanger bodies, condenser shells) — which is the opposite of what an insulated pressure vessel wants. A recipe should name which it needs rather than accepting any G5 vessel.*

**Piping** — the only pipe good; each grade has its own materials
- G1 Clay or Lead — gravity drainage, no pressure
- G2 Steel **or** Thermoplastic G2+ — welded or seamless steel, HDPE/PP pressure pipe; water, gas and bulk runs
- G3 Copper G3+ — drawn and thin-wall seamless tube; plumbing, heat exchanger tube, refrigeration
- G4 High-Temperature Alloy G2+ — high pressure, chemical service, furnace and turbine piping

**Wire**
- G1 Iron — fencing, mesh, chain, springs, and as a poor conductor (telegraph). *Textile braiding is the insulation, not the wire*
- G2 Copper G1+ — general wiring, enamelled
- G3 Conductive Alloy + rubber — insulated cable, stranded
- G4 G3 + Conductive Alloy G3+ + Insulator G2 — high voltage, high temperature, fine filament

**Fastener**
- G1 Forged nail and rivet · G2 Cut thread, standard sizes · G3 High-tensile alloy steel, plated · G4 Stainless, titanium, Inconel

**Insulator**
- G1 Fired ceramic and cork · G2 Thermoset mouldings and rubber · G3 Engineered polymer, silicone, mica · G4 PTFE, polyimide, high-voltage porcelain

**Frame**
- G1 Timber and wrought iron · G2 Rolled steel section · G3 Alloy steel and aluminium extrusion · G4 Titanium and composite

**Sheet**
- G1 Hand-beaten plate · G2 Hot-rolled · G3 Cold-rolled, galvanised, coated · G4 Foil, clad, precision-gauge

**Moving Parts**
- G1 Cast iron and babbitt · G2 Alloy steel, ball bearings · G3 Hardened, ground, ceramic hybrid · G4 Superalloy, single-crystal, magnetic bearings


---

## 13. Electronics

### Printed Circuit Board
G1 Phenolic paper + copper foil — single sided, punched. Thermoset G1 + Copper foil
G2 FR-4 — glass fibre + epoxy + flame retardant, double sided, plated through holes
G3 Multilayer — laser vias, gold plating, impedance control
G4 Flex / RF — polyimide or PTFE substrate

### Electrical Components
**Merged with Electrical Equipment** — one good standing in for breakers, resistors, capacitors, inductors, relays, switches, connectors and contactors. Keeps the energy network to five pillars: generation, storage, Wire, Transformer, and Components as the glue.

| G | What it is | Inputs |
|---|---|---|
| G1 | Salvaged — pulled from broken electronics, untested, derated | found, not made |
| G2 | Basic — carbon resistor, paper-oil capacitor, ferrite inductor, switch, relay, breaker | Wire G2, Insulator G2, Pure Carbon G1 (resistive element), Thermoset G1, Sheet G2 |
| G3 | Precision — ceramic and electrolytic capacitors, diodes, transistors, connectors, contactors | Insulator G3, Conductive Alloy G2, Chips G1, Thermoplastic G3, silver or gold plating |
| G4 | Power / high-reliability — film and tantalum capacitors, MLCC, IGBT and SiC modules, vacuum interrupters, rad-hard screened | Insulator G4, Tantalum, Chips G3, Alumina substrate, Conductive Alloy G3 |

*The G2 to G3 step is where **Chips first appear as an input** — a good place for the player to feel the electronics chain arrive.*

### Chips
G1 Salvaged die — recovered working ICs from e-waste
G2 Discrete and mature node — diodes, transistors, simple logic. Contact or projection lithography, aluminium interconnect
G3 Integrated circuit — DUV lithography, copper interconnect, hafnium oxide
G4 Leading edge — EUV, cobalt/ruthenium interconnect

**Hard requirements**: Cleanroom at grade, Ultrapure Water (Filter Media G4), Semiconductor gases, Vacuum Pump, high-purity quartz.
*Lithography is the module whose grade decides whether you make diodes or CPUs. Everything else in a fab is incremental.*

### Computers
G1 Salvaged / repaired — assembled from recovered boards and chips
G2 Control unit — microcontroller class, industrial automation
G3 General computer — CPU G3 + memory + storage
G4 High-performance — HBM, SiC power, liquid cooling

### Transformer
G1 Salvaged / rewound — recovered core, new windings
G2 Distribution — Magnetic Core G2 + Conductive Alloy G2 windings + transformer oil + ceramic insulator
G3 Power — Magnetic Core G3 (GOES), hydrogen or ester cooling, tap changer
G4 Low-loss — Magnetic Core G4 (amorphous)

**The convergence point**: a transformer needs Conductive Alloy + Magnetic Core + Insulator + Steel + Lubricant (insulating oil) — five ladders at once. This is the "your chemistry must be broad, not deep" moment in the tech tree.

---

## 14. Food & Agriculture

The demand line that drives population. Wild forage (berries, fish, game, mushrooms) remains a separate finite-with-regen deposit class; this section is what replaces it once agriculture arrives.

### Bottle — one grade, two recipes
A single ungraded good with two production routes.
- **Glass**: Silica sand + Alkali G2 + Limestone → *Burner G2, Casting mould.* Cullet from ruins cuts energy ~30%
- **Plastic**: Thermoplastic G2+ → *Press, Injection mould*

**Bottled X** is a recipe pattern, not a good family: Bottle + Water / Carbonated Beverage / Wine / Beer / Milk → the bottled version. Either bottle works for every drink.

### Field crops

| Good | Grades | Notes |
|---|---|---|
| **Grains** | G1 landrace · G2 selected · G3 improved + fertilised | Wheat, barley, oats. Staple calories and the brewing feedstock |
| **Rice** | G1 · G2 · G3 | Separate from Grains: needs paddy irrigation, different land and water profile |
| **Starch Roots** | G1 · G2 · G3 | Potato, cassava, turnip. Higher calories per hectare than grain, poor storage |
| **Vegetables** | G1 · G2 · G3 | Nutrition and settler health; short shelf life |
| **Fruit** | G1 wild/orchard · G2 cultivated · G3 intensive | Includes wine grapes and hops' companion crops |
| **Sugar Beets** | — | Temperate sugar source. Byproducts: pulp to Animal Feed, tops to Agricultural Waste |
| **Sugarcane** | — | Warm-climate sugar. Byproduct **bagasse** is a strong Solid Biofuel G2 |
| **Hops** | — | Beer only. Perennial, needs trellis (Wire + Frame) |
| **Grasses** | G1 wild pasture · G2 sown ley · G3 silage | Grazing, hay, silage. Feeds livestock and the Solid Biofuel G1 line |

| **Legumes** | G1 · G2 · G3 | Beans, peas, lentils. Protein crop **and** nitrogen fixer — planting them raises soil grade, reducing Fertiliser demand on the following crop |
| **Oilseed** | G1 · G2 · G3 | Rapeseed, sunflower, soy, olive. Pressed for Vegetable Oil; press cake is Animal Feed G2 |
| **Tea & Coffee** | G1 · G2 · G3 | Pure morale goods. Climate-restricted, so usually a trade good rather than home-grown |
| **Mushrooms** | G1 foraged · G2 cultivated · G3 controlled substrate | Cultivated on Forestry Waste and Agricultural Waste — turns a residue into food |

*Crop grades are **seed and husbandry**, not processing: G1 is what you find, G2 is selection over generations, G3 needs Fertiliser G3+ and Agricultural Equipment G3. **Seed is not a good** — crop grade comes from the Farm module's grade and its attachments (breeding lab, seed store).*

### Livestock & animal products

| Good | Grades | Notes |
|---|---|---|
| **Animal Feed** | G1 grass and waste · G2 compounded · G3 formulated | Grasses + Agricultural Waste + Grains. The input that lets herds exceed pasture |
| **Meat** | G1 · G2 · G3 | Preservation depends on Salt, smoking (Retort), or refrigeration (Compressor) |
| **Eggs** | — | Fast protein, low infrastructure |
| **Milk** | — | Perishable without refrigeration; drives the Dairy chain |
| **Dairy Products** | G1 cheese and butter · G2 aged and cultured · G3 processed | Cheese is milk storage — the pre-refrigeration answer |
| **Fish** | G1 wild caught · G2 stocked pond · G3 managed fishery | The transition from wild forage to cultivation. Stocked ponds depend on water grade and thermal discharge |
| **Honey** | — | Hives need flowering crops nearby. Byproduct **beeswax** feeds candles, waterproofing and investment casting patterns |

**Byproducts of slaughter** feed existing chains: Tallow → Toiletries G1 and candles · Hides → Leather · Bone → bone char (Filter Media G2) and Ammonia liquor · Manure → Fertiliser G1

### Preserved food

Three goods, three recipe families. Each preserved good accepts any grade of its raw input and **stops decaying**.

| Good | From |
|---|---|
| **Preserved Meat** | Meat |
| **Preserved Vegetables** | Vegetables |
| **Preserved Fruit** | Fruit |
| **Preserved Fish** | Fish — smoking and salting were the historical routes |

**Recipes** (any of the three goods can be made by any applicable method)

| Method | Inputs | Modules | Notes |
|---|---|---|---|
| **Smoking** | Raw food + Solid Biofuel G2-3 | Retort G1 | Earliest. Meat and fish only. Adds flavour, partial preservation |
| **Salting / curing** | Raw food + Industrial Salt | Process chamber | Meat and vegetables. Cheap, needs a salt source |
| **Pickling** | Raw food + Vinegar or Acid G1 + Industrial Salt | Vessel G1, Process chamber | Vegetables and fruit. Uses the vinegar line |
| **Drying** | Raw food + heat | Burner G1, Ventilation | All three. Lowest quality, lowest cost |
| **Tinning / canning** | Raw food + Sheet G2 (tin-plated) or Bottle | Press, Burner G2 (retort sterilise), Joining | Best quality and shelf life. Needs the tinplate or glass chain |
| **Sugaring** | Fruit + Sugar | Burner G1, Vessel G1 | Jam and preserves |

*Tinning is the recipe that makes preservation industrial rather than domestic — it needs Sheet, Tin and a sterilising retort, so it arrives with metallurgy rather than with agriculture.*

### Sugar
G1 Raw sugar — Sugar Beets or Sugarcane + Limestone + CO2 (carbonatation) · *Crusher, Process chamber, Contactor*
G2 Refined sugar — + Filter Media G2 (activated carbon decolourising)
G3 Syrup and glucose — Grains or Starch Roots hydrolysed with Acid G2 or enzymes

**Consumed by**: Cooked Food, Preserved Fruit (sugaring), Ethanol, carbonated beverages, Yeast culture, and as a settler morale good in its own right.

### Processed food

| Good | Made by | Modules |
|---|---|---|
| **Flour** | Grains milled | Crusher / millstone, water wheel or Motor |
| **Bread** | Flour + Water + Yeast, baked | Burner G1, Process chamber |
| **Cooked Rice** | Rice + Water, boiled | Burner G1 |
| **Vinegar** | Ethanol + air, acetic fermentation | Process chamber. *Also Acid G1 for industry* |
| **Vegetable Oil** | Oilseed pressed, optionally solvent-extracted | Press G2, Separator, Liquid filter. *Solvent extraction at G3 raises yield but consumes Solvent G2* |

### Cooked Food
A composite good: several raw or preserved foods, processed and cooked together. The settler-satisfaction good — variety and quality matter more than calories.

G1 Basic meal — 2 food inputs + Fuel · *Burner G1*
G2 Balanced meal — 3-4 inputs incl. protein + Salt · *Burner G1, Process chamber*
G3 Prepared meal — 4+ inputs + Sugar + Dairy + spices · *Burner G2, Process chamber, Bottle or Sheet packaging*

*Grade drives morale and health multipliers, not calories. A settlement eating G1 forever is fed but unhappy.*

### Frozen food
Requires **Compressor G2+** and continuous power — freezing is the first food technology that fails catastrophically when the grid does.

- **Frozen Raw Food** — any raw food + refrigeration. Halts decay entirely while powered
- **Frozen Cooked Food** — Cooked Food + refrigeration. Convenience and buffer stock

*Design note: a frozen stockpile is a liability as well as an asset. Lose power for long enough and the whole store becomes Perished Food at once, which makes cold storage a genuine risk decision rather than a free upgrade.*

### Perished Food
What everything becomes when decay finishes. Not a dead end — it is the input to four industrial chains.

| Recipe | Output | Modules |
|---|---|---|
| Compost | Fertiliser G1 | Process chamber, time |
| Anaerobic digestion | Methane + Fertiliser G2 | Retort (sealed), warmth |
| Rendering | Tallow + bone char feed | Burner G1, Separator |
| Animal Feed | Animal Feed G1 | Crusher, Burner G1 (sterilise) |

*Spoilage becomes a resource rather than a pure loss, which softens the punishment for over-producing food and gives the digester an early reason to exist.*

### Fermentation

| Good | Grades | Notes |
|---|---|---|
| **Yeast / Ferments** | G1 wild · G2 cultured · G3 selected strains | Wild yeast off grape skins; cultured on sugar. Gates beer, wine, bread and ethanol quality |
| **Beer** | G1 · G2 · G3 | Malted Grains + Hops + Yeast + Water. Byproduct: **fermentation CO2**, and spent grain → Animal Feed |
| **Wine** | G1 · G2 aged · G3 fine | Fruit + Yeast. Oak barrel ageing; byproduct pomace → Animal Feed or compost |
| **Ethanol** | see §7 | Grain/sugar ferment, or wood acid hydrolysis. The bridge from agriculture to chemistry |

*Malting is a recipe on Grains: steep, germinate, kiln-dry with Solid Biofuel or Fuel Coal G1.*

### Residues — where agriculture feeds industry

| Good | Source | Consumed by |
|---|---|---|
| **Agricultural Waste** | Straw, stalks, husks, tops, bagasse | Solid Biofuel G2, Animal Feed G1, compost, wood-sugar hydrolysis |
| **Forestry Waste** | Bark, sawdust, prunings, offcuts | Solid Biofuel G2, particleboard, hydrolysis feed |
| **Lignin** | Residue from wood hydrolysis and pulping | **Solid Biofuel G4** (dense lignin matter), Pure Carbon G2 (hard carbon) feedstock, binder |

*This is the loop that makes agriculture worth the investment beyond calories: waste streams feed fuel, carbon and chemistry. The wood ethanol route consumes Acid G2 and returns Lignin — so the food chain and the plastics chain share a plant.*

### Design notes
- **Perishability** is a per-good decay rate, not a grade. Milk, Meat, Vegetables and Fruit spoil fast; Grains, Rice and Flour keep; Dairy, Beer and Wine improve or hold
- **Vegetable Oil** serves three chains: cooking fat for Cooked Food, saponification for Toiletries G1 (alongside tallow), and a biological route into Lubricant G1. Press cake returns to Animal Feed
- **Industrial Salt is also a food good** — settlers consume it directly, and salt hunger is a genuine pressure. A settlement without a salt source has a trade reason before it has an industrial one
- Preservation recipes are the early answer, producing **Preserved Meat / Vegetables / Fruit**: salting, smoking, drying, pickling, sugaring, and later tinning (Sheet G2 + Bottle) and freezing (Compressor G2)
- Anything that finishes decaying becomes **Perished Food**, which composts, digests, renders or feeds animals rather than vanishing
- **Ethanol competes directly with food** — the same grain and sugar feed both. That tension is the point, and it sharpens once population outgrows the forage curve

---

## 15. Textiles & Clothing

Settler need goods with seasonal pressure, plus one industrial line. Clothing wears out on a decay rate, so this is a permanent demand rather than a one-time build.

### Raw fibre

| Good | Grades | Source | Notes |
|---|---|---|---|
| **Fibre Crops** | G1 · G2 · G3 | Flax, hemp, cotton, jute | Retting and scutching before spinning. Hemp and flax are temperate; cotton needs warmth |
| **Wool** | G1 coarse · G2 fine · G3 selected fleece | Sheep, goats | Scoured with Alkali G1-2; the grease recovered is lanolin for Toiletries |
| **Silk** | G1 wild/tussah · G2 cultivated · G3 fine reeled | Silkworms on mulberry | Slow, labour-heavy, climate-restricted. Feeds Luxury Clothing and, at G3, parachutes and insulation |

*Synthetic fibre is not a separate good — Thermoplastic G2 (polyester, nylon) and Aramid feed the same spinning recipes at higher grades.*

### Fabric
**Fabric** — G1 coarse homespun · G2 woven cloth · G3 fine and finished · G4 technical

| G | Made from | Modules |
|---|---|---|
| G1 | Fibre Crops G1 or Wool G1, hand-spun | Tool G2 (spindle, handloom) |
| G2 | Any fibre, spun and woven | Motor G2, Moving Parts G2 (spinning frame, power loom) |
| G3 | + bleaching (Chlorine), dyeing (Pigment), fulling | + Contactor, Process chamber |
| G4 | Thermoplastic G2-4 or Aramid, extruded and woven | Drawing & Extrusion G3, Motor G3 |

### Leather
**Leather** — G1 rawhide and bark-tanned · G2 chrome-tanned · G3 finished and dyed

Hides + Alkali G1 (liming) + tannin or Mineral Salts (chromium sulfate) → *Vessel G1, Process chamber, Liquid filter*
**Emits toxic sludge and heavy-metal waste water** at G2-3 — one of the dirtier early industries, and a reason to site the tannery downstream of nothing you care about.

**Leather Goods** — G1 belts, straps, harness, footwear · G2 bags, boots, gloves, upholstery · G3 fine goods
*Also an industrial input: drive belts, bellows, seals and gaskets before rubber exists.*

### Clothing

| Good | Grades | Made from | Role |
|---|---|---|---|
| **Clothing** | G1 rough · G2 serviceable · G3 good | Fabric + Thread + Fastener G1-2 | Baseline settler need. Wears out; shortage costs health and morale |
| **Cold Weather Clothing** | G1 layered wool · G2 lined and windproof · G3 insulated technical | Wool, Leather, down or Insulator G2, Fabric G3-4 | **Seasonal requirement**, not a luxury. Without it, winter labour output falls and illness rises |
| **Luxury Clothing** | G1 fine wool · G2 silk · G3 tailored | Silk, Fabric G3, Pigment, fine Fastener | Pure morale and status. Also a high-value trade good per unit mass |

### Industrial Protective Equipment
G1 Leather apron, gloves, goggles — *Leather Goods G1, Glass*
G2 Overalls, hard hat, boots, respirator — *Fabric G2, Thermoset G1, Filter Media G1-2*
G3 Flame-resistant, chemical suit, welding gear — *Aramid or Fabric G4, Insulator G3-4, Glass G3*
G4 Clean-room and full protective — *Fabric G4, Filter Media G4, sealed systems*

**Modelled as a catalyst, not a consumable.** IPE is `capital` on a building — a one-time payment that is not consumed per run. While installed at grade, it **reduces injury and death rate** at that workplace; it does not gate production. Higher grades cut the rate further and cover more hazard types.

| Hazard | Mitigated from |
|---|---|
| Burns, molten metal, sparks | G1 |
| Dust, falling objects, noise | G2 |
| Chemical splash, fume, flame | G3 |
| Particulate, biological, ultra-clean | G4 |

*A settlement can always run a smelter or tannery with no IPE at all — it just pays in people. This is the good that makes the pollution and hazard systems land on settlers rather than only on the map.*

---

## 16. Medicine

Disease and injury are the main population risks in a settlement, so this is a health system rather than a product line. Most of it falls out of chains that already exist — coal tar, ethanol, chlorine and the fermenter.

### Iodine
From Iodine brine or seaweed ash + Chlorine · *Contactor, Separator, Condenser*
**Uses**: antiseptic (tincture with Ethanol), goitre prevention as a food additive, contrast medium at G3 medicine, and polariser film for displays.

### Antibacterials
Topical and surface — applied to wounds and instruments, not systemic.
G1 Ethanol, vinegar, honey, boiled dressings
G2 Iodine tincture, carbolic (phenol from Aromatics), hypochlorite from Chlorine
G3 Modern antiseptics — chlorhexidine, povidone-iodine

*Carbolic acid is the Lister moment: phenol off the tar still turns surgery from usually fatal to usually survivable. Cheap, early, and enormous.*

### Antibiotics
Systemic. The single biggest survival multiplier in the catalogue.
G1 **Sulfa drugs** — sulfanilamide from coal tar aniline. *Reactor G2, Column.* Historically 1935, and reachable from Aromatics alone
G2 Penicillin — fermentation. *Same fermenter as beer, plus sterile technique and Cleaning Products G4*
G3 Broad-spectrum — tetracycline, streptomycin. Deeper fermentation and purification
G4 Modern synthetics

*G2 is the gate that makes the brewery worth more than beer. It also introduces **resistance**: overuse should degrade effectiveness over time, pushing the player up the ladder.*

### Painkillers
Distinct from anaesthetics — these keep an injured worker functional rather than unconscious.
G1 Willow bark, opium poppy — *the starting healer already remembers this*
G2 Aspirin — salicylic acid from phenol. *Reactor G2*
G3 Paracetamol, ibuprofen — Aromatics + Reactor G3
G4 Modern analgesics

### Anaesthetics
All three early routes come from chains already built.
G1 Ether — Ethanol + Acid G2 · *Column, Condenser*
G2 Chloroform — Methane + Chlorine · *Reactor G2*. Nitrous oxide — ammonium nitrate heated · *Retort*
G3 Modern inhaled and injectable — fluorinated agents, so gated on Fluorine
G4 Precision anaesthesia with monitoring — needs Medical Equipment G3+

### Bandage
G1 Boiled Fabric G1 strips
G2 Sterile dressing — Fabric G2 + autoclave · *Retort or Vessel G2 under pressure*
G3 Adhesive, antiseptic-impregnated, sutures, plaster casts (Gypsum) · *+ Antibacterials G2*
G4 Advanced wound care — synthetic, haemostatic

*Sutures, splints and casts fold in here rather than being separate goods.*

### IV Fluid
Saline and glucose solutions. Simple chemistry, demanding purity.
Ultrapure Water (Filter Media G3-4) + Industrial Salt or Sugar G2 → sterile Bottle · *Liquid filter G3-4, Vessel G2, autoclave*

**The purity gate is the point**: IV fluid is unmakeable until water treatment is good, which ties trauma survival to the filtration chain.

### Vaccines
Prevention rather than treatment — the difference between a bad winter and a collapse.
G1 Variolation and cowpox — no industry needed, just knowledge and a source
G2 Cultured — eggs or broth, inactivated. *Requires Compressor G2 cold chain and Cleaning Products G4*
G3 Modern — cell culture, adjuvants, refrigerated distribution
G4 mRNA and engineered — Chips-era biotech

*Vaccines are the one medical good that acts on the **population** rather than the patient, and the cold chain means losing power costs you the whole stock.*

### Medical Equipment
Masks to ventilators. Imaging split out below.
G1 Hand instruments — Steel G2, boiled. Scalpels, forceps, splints, masks, stretchers
G2 Sterilisable and mechanical — Stainless (High-Temp Alloy G1), autoclave, syringes, microscopes, dental
G3 Diagnostic and powered — ECG, anaesthesia machines, ventilators, centrifuges, dialysis · *Motor G3, Electrical Components G3, Chips G2*
G4 Surgical suite — monitoring, lasers, precision instruments · *Chips G3, Lightweight Alloy G4*

### Medical Imaging Equipment
Its own good — a different engineering problem from instruments, and the deepest dependency chain in the catalogue.

| G | What it is | Gated on |
|---|---|---|
| G1 | X-ray | Vacuum Pump, Transformer G3, Conductive Alloy G2, Sheet (lead shielding) |
| G2 | Ultrasound, fluoroscopy | Chips G2, Insulator G3 (piezo ceramic), Electrical Components G3 |
| G3 | CT | Chips G3, Motor G4, Moving Parts G3, high-output X-ray tube |
| G4 | MRI | **Conductive Alloy G4** (superconducting wire) + **Air Gas G4** (liquid helium) + Chips G3 + Magnetic Core G4 |

*MRI at G4 sits behind two separate G4 ladders at once, which makes it a reasonable "you have arrived" marker for a settlement.*

### Robots
Three goods, one shared grade structure. They differ in what they are built to do, not in how they are made.

| G | Tier | Inputs |
|---|---|---|
| G1 | **Salvaged** — industrial arm or unit found and reconditioned, limited program | *recondition:* Moving Parts G2, Electrical Components G2, Chips G1 |
| G2 | **Human-operated** — teleoperated or assisted. A person is still in the loop | Moving Parts G3, Motor G4, Hydraulic G3, Chips G2, Electrical Components G3, Lightweight Alloy G2 |
| G3 | **Autonomous** — operates unsupervised within its domain | Moving Parts G4, Motor G5, Hydraulic G4, Chips G3, Computers G3, sensors, Lightweight Alloy G4 |

**Medical Robots** — surgical assistance, precision positioning, pharmacy and lab automation. G2 is the realistic ceiling for surgery; G3 handles dispensing, sample handling and diagnostics.

**Industrial Robots** — welding, assembly, machining, materials handling, hazardous-environment work. The strongest labour multiplier in the game, and the only way to run high-hazard recipes with no injury rate at all.

**Agri-Forestry Robots** — planting, weeding, harvesting, felling, yard work. Effective against the labour ceiling on agriculture, which is what otherwise caps population growth.

*Robots replace **labour**, not modules. A recipe's `labour[]` requirement is met by settlers or by robots at a conversion rate set by grade — so the decision is whether to spend people or capital, and a settlement short of settlers but rich in industry can substitute. G3 also removes the IPE injury rate entirely, since nobody is in the room.*

### Design notes
- Medicine acts on **rates**, not stock: illness incidence, injury severity, mortality, recovery time. A settlement with Antibiotics G2 and Bandage G2 survives things that would otherwise end it
- **IPE reduces the injuries; medicine treats the ones that happen.** They are complementary, and the cheap path is usually IPE first
- Antibiotic **resistance** and vaccine **cold chain** are the two mechanics that stop medicine being a solved problem once unlocked
- Most of the early ladder is free-riding on existing chains: phenol from tar, ethanol from the still, penicillin from the brewery, saline from the water plant
- **Robots are listed here for convenience but serve three domains** — medical, industrial and agricultural. They are a labour substitute, which makes them the answer to a settlement that has industry but not people

---

## 17. Weapons, Defence & Optics

Raiders, guards and the palisade already exist in the design; this is what arms them. Most of it converges on three chains the settlement already runs: **Steel + Tool grade** for the weapon, **Explosive + Mineral Salts** for the propellant, and **Conductive Alloy** for the case.

### Melee Weapons
G1 Salvaged and improvised — found blades, sharpened bar, salvaged tool, spear · *found, or Iron G1*
G2 Forged — blade, axe, pike · *Steel G2-3, Tool G2, Burner G2*
G3 Alloy — Durable Alloy edge, Flexible Alloy spine, modern combat knife · *Durable Alloy G2, Tool G4*

### Ranged Weapons
Five rungs.
G1 Air-pump weapons — pre-charged air rifles: quiet, no propellant chain · *Steel G2, Vessel G2 (air reservoir), Moving Parts G1; charged by hand pump or Compressor G1*
G2 Black-powder firearms — musket, revolver · *Steel G3, Tool G4; fires Munitions G1 (Explosive G1)*
G3 Simple bolt rifles · *Steel G3, Tool G4, Moving Parts G2; fires Munitions G2*
G4 Advanced modern rifles · *Steel G4, Tool G5, Moving Parts G3, Lightweight Alloy G2, Thermoplastics G3; fires Munitions G3*
G5 Night-capable weapons — **requires Optics G3** · *+ Chips G2, Electrical Components G3, Lightweight Alloy G3*

**Darkness rule.** G1–G4 take a **75 % damage malus when the target is in the dark**: after dusk and before dawn (19:00–05:00; the sun sets 18–19 and rises 05–06) with no lighting within 10 m of the target. **G5 takes no malus** and fights at full damage at night. Lighting near the target (a campfire, a lit kiln, furnace or oven, later the Lighting good) lifts the malus for everyone, so lighting the perimeter is the cheap answer and G5 the expensive one. Implemented in `scripts/combat_system.gd` from `data/catalog/combat.json` ("darkness").

**Broken Ranged Weapons** is a separate good: what ruins and defeated raiders yield. It is repaired into Ranged Weapons (Tool G2+, Moving Parts, Steel) rather than being a rung of the ladder.

*G5 is the night-fighting tier, which is why Optics gates it rather than metallurgy.*

### Munitions
G1 Ball and shot — Lead + Explosive G1 · *Casting mould*
G2 Cartridge — Conductive Alloy G2 (brass case) + Lead core + Explosive G2 + primer (Mineral Salts) · *Press, Drawing & Extrusion G2*
G3 Jacketed and steel-core — + Steel G4, smokeless propellant (Explosive G3) · *Press G3*
G4 Specialised — tracer, armour-piercing, sabot · *+ Durable Alloy, Tungsten*

### Large Munitions
G1 Cannonball, mortar bomb — Cast Iron, Explosive G1
G2 Artillery shell — Steel G3 body, Explosive G3, mechanical fuze · *Press G3, Machine Tool*
G3 Rocket — solid or liquid propellant, fins · *Vessel G4, High-Temp Alloy G2*
G4 Precision guided — *+ Chips G3, Optics G3, Electrical Components G4*

### Armour
G1 Salvaged — found plate, improvised, quilted · *recondition: Sheet G2, Fabric G2*
G2 Metal-ceramic — steel plate with alumina or silicon carbide strike face · *Sheet G3, Durable Alloy G3, Insulator G3*
G3 Aramid and composite — aramid fabric, UHMWPE, ceramic strike face, spall liner · *Fabric G4, Thermoplastic G3, Durable Alloy G3*

*Armour is also a vehicle input, not just personal — Military Vehicles G2+ consume it by the tonne.*

### Military Vehicles
G1 Technical — salvaged truck with a mounted weapon · *Truck G1-2, Ranged Weapons G3*
G2 Armoured car — *Armour G2, Engine G3, Frame G2, Moving Parts G2*
G3 Tank — *Armour G3, Engine G4, Hydraulic G3, Large Munitions G2, Moving Parts G3*
G4 Modern AFV — composite armour, autoloader, sensors · *+ Chips G3, Optics G3, Electrical Components G4*

### Flying Vehicles
G1 Balloon and airship — *Fabric G3, Hydrogen or hot air, Frame G1.* Observation and light transport
G2 Propeller aircraft — *Lightweight Alloy G2, Engine G4, Fabric G3, Moving Parts G3*
G3 Jet — *Lightweight Alloy G4, High-Temp Alloy G3-4, turbofan, Chips G3*

*Not exclusively military: G1 is reconnaissance and mapping, G2 is transport and crop-dusting, G3 is long-range logistics.*

### Drones
G1 Salvaged — hobby or industrial unit found and repaired · *recondition: Chips G1, Motor G4*
G2 Reconnaissance — *Motor G4, Chips G2, Optics G2, battery, Lightweight Alloy G3*
G3 Armed and autonomous — *Chips G3, Optics G3, Computers G3, Munitions*

### Optics
**Not primarily military** — this good gates microscopes, cameras, lithography and imaging as much as it gates weapons.

| G | What it is | Also used by |
|---|---|---|
| G1 | Ground glass — lens, telescope, magnifier · *Glass G2, grinding, Tool G4* | Medical Equipment G2 (microscope), surveying |
| G2 | Coated optics — binoculars, scope, camera lens · *Glass G3, Vacuum Pump (coating)* | Photography, projection |
| G3 | Precision — night vision, thermal, laser rangefinder · *Vacuum Pump, Chips G2, Germanium (IR), rare earths* | Astronomy, industrial inspection |
| G4 | Lithographic — fused silica, EUV mirrors · *High-purity quartz, ULE glass, Molybdenum* | **Chips G3-G4 depend on this** |

*Optics G4 is where the weapons branch and the semiconductor branch meet: the same lens-grinding capability that makes a rangefinder eventually makes a stepper.*

### Communications Equipment
G1 Salvaged — field telephone, found set · *recondition: Conductive Alloy G2, Wire*
G2 Valve radio — *Vacuum Pump, Conductive Alloy G2, Magnetic Core G2, Transformer G2, Glass G2*
G3 Solid-state radio — *Chips G2, Electrical Components G3, PCB G2*
G4 Encrypted and networked — *Chips G3, Computers G3, Optics G4 (fibre), satellite link*

*Military in emphasis but civilian in effect: G2 alone changes how a settlement coordinates scouts, mines and outlying farms, and it is the first good that makes the map feel connected.*

### Rations & Field Supplies
Two catch-all goods that price **expedition duration**, so the player is not micromanaging five stockpiles per party. Consumed per person per day in the field, by civilians and military alike.

**Rations**
G1 Basic — Preserved Meat/Vegetables + Bread or Flour. Calories only; morale and health slowly decline
G2 Comprehensive — + Preserved Fruit, Dairy, Sugar, Salt. Sustains indefinitely
G3 Flexible / Surplus — + Cooked Food G2-3, Tea & Coffee, Honey. Raises morale in the field and allows longer deployments

**Field Supplies**
G1 Basic — Bandage G1, Fabric G2, Tool G2, Fuel
G2 Comprehensive — + Antibacterials G2, Painkillers G2, Munitions, IPE G2, spare Moving Parts
G3 Flexible / Surplus — + Antibiotics G2, Medical Equipment G1, Comms spares, Construction Equipment G1 for field repairs

*Grade sets **range and duration**, not combat power: G1 supports short local expeditions, G2 sustained regional operations, G3 extended and offshore deployments. Running out mid-expedition forces a return or a loss.*

### Fortification — passive barriers
Slows and channels attackers. No garrison required.
G1 **Palisade** — Sawn Lumber, Fastener G1 · *Construction Equipment G1*
G2 **Barbed Wire** — Wire G1-2, stakes · cheap, wide coverage, stops infantry not vehicles
G3 **Two-Layer Defensive Line** — personnel obstacle + vehicle blocker (ditch, dragon's teeth, concrete barrier) · *Concrete G2, Frame G2, Construction Equipment G2*

### Manned Defences — fighting positions
Require garrison. These are where defenders stand.
G1 **Raised Earthworks** — soil, timber revetment · *Construction Equipment G1*
G2 **Wooden Wall** — Sawn Lumber, Frame G1
G3 **Concrete Wall** — Concrete G2, Rebar · *Construction Equipment G2*
G4 **Bunkers / Pillboxes** — Concrete G3, Armour G2, Sheet G3 · *Construction Equipment G3.* Protects the garrison rather than only blocking the attacker

### Surveillance Towers — detection and warning
The good that converts "an invasion happened" into "an invasion is coming", which the expedition design depends on.
G1 **Wooden Watchtower** — Sawn Lumber, Frame G1. Line of sight only
G2 **Metal Outpost** — Frame G2, Sheet G2, Optics G1. Extends range, survives weather
G3 **Reinforced Tower** — + Armour G2, Comms G2, Optics G2. Reports rather than just sees
G4 **Automated Surveillance Tower** — + Optics G3, Chips G3, Electrical Components G4, power feed. No garrison, continuous, night-capable

### Armoury
Where weapons are stored and issued. Determines how fast a settlement can arm itself when something arrives.
G1 **Armoury** — Frame G2, Sheet G2, Lock. Stores Melee and Ranged Weapons, Armour, Munitions; issues to settlers on alarm
G2 **Arsenal** — + Vessel G2 (magazine), climate control, Construction Equipment G2. Safe storage of Large Munitions and Explosive, faster issue, maintenance reduces weapon decay

*Weapons in an Armoury are **retrievable stock**, not equipped. The gap between alarm and armed is a real interval, and Armoury grade shortens it.*

### Training Grounds
Turns settlers into soldiers, and from G2 sustains a standing force.
G1 **Training Grounds** — cleared land, Melee/Ranged Weapons, Frame G1. Converts settlers to militia; they return to work afterwards
G2 **Barracks** — Frame G2, housing, Rations G2 · *permanent soldiers who no longer contribute labour.* Higher skill, always ready
G3 **Military Base** — + Armoury G2, Manned Defences G3, Comms G2, Medical Equipment G2, vehicle yard. Trains specialists, supports expeditions, and is the home-map equivalent of a restored expedition site

*The cost of G2+ is the point: a standing army is settlers permanently removed from industry. Militia are cheap and weak; soldiers are expensive and effective; the player chooses how much of the workforce to take off the line.*

### Demolition
Folded into **Large Munitions G1** rather than a separate good: blasting charges, mines, grenades and breaching charges are the same chemistry and the same manufacture. Uses: mining and quarrying, clearing rubble and landslides, felling structures, and — per the expedition design — **destroying infrastructure behind you** so it cannot be used against the valley.

### Design notes
- **The propellant chain is the real gate on firearms**: Explosive G1 (black powder, from Mineral Salts + Sulfur + Pure Carbon G1) is reachable very early; Explosive G3 (smokeless) needs Acid G3 and nitration, which is mid-game chemistry
- **Brass cartridge cases were historically the hard part**, not the gun — deep-drawn Conductive Alloy G2 needs Press and Drawing & Extrusion G2. A settlement can forge rifles long before it can feed them
- Weapons compete with industry for the same **Tool G4-G5** capacity, so arming the settlement has a direct opportunity cost in machinery
- Optics and Communications both cross over into civilian use, so neither is wasted investment if the raiders never come
- **Defence splits into four ladders on purpose**: Fortification slows, Manned Defences protect, Surveillance warns, Training Grounds supply the people. A settlement with walls and no watchtowers is surprised; one with towers and no garrison watches its own destruction
- **Rations and Field Supplies price duration**, which is what stops expeditions being free. Range comes from Comms, endurance comes from supply

---

## 18. Open items
- Aromatics from tar distillation (creosote, phenol, naphthalene, benzene, toluene) still need their own ladder or a generic Aromatics good
- ~~Process Chamber / Sealed Chamber / retort vessel~~ **Resolved**: **Retort absorbs the Sealed Chamber capability** — it is the module that seals against air and vents outlet-only, which is what distinguishes pyrolysis from burning. **Process Chamber stays separate** as the open reaction vessel. Two modules, not three
- ~~Conductor vs Conductive Alloy~~ **Resolved**: **Conductive Alloy** carries current (low resistivity); **Magnetic Core** carries flux (high resistivity). Two goods, opposite properties, no abstraction needed
- ~~Parts goods multiply fast~~ **Resolved**: nine part goods (Fastener, Insulator, Frame, Sheet, Vessel, Piping, Wire, Tool, Moving Parts). The part is the good; the alloy family sets the grade
- ~~Salvaged variants~~ **Resolved (owner, 2026-09-18)**: **salvage is the G1 rung of the good itself** — Salvaged Motor, Salvaged Engine, Salvaged Car, Salvaged Truck, Salvaged Armour, Stale Diesel, Stale Naphtha and so on. **Broken Tools and Broken Ranged Weapons are the exceptions: separate goods**, repaired into Tool and Ranged Weapons rather than sitting on those ladders as G1. There is no separate "Salvaged X" input good. G1 is found rather than made, is finite, and may need a reconditioning recipe; G2 is the first rung a settlement manufactures
- Still open: whether Insulator belongs with the metal parts at all, since it is the only one of the nine made from non-metals. Arguably it is a separate "Non-Metal Parts" good
