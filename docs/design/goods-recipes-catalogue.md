> **Status: design intent.** This is the owner's direction for goods, grades, recipes and the modules each recipe needs. More goods will be added. It is guiding, not exhaustive, and not a record of what is implemented: the game's JSON catalogs in `data/catalog/` and the per-asset docs in `docs/` describe what exists in the game. Follow this document when designing new content, and extend it as the design grows.

# Goods & Recipes Catalogue

Consolidates everything defined so far. Grades run G1 upward; higher satisfies lower within a ladder. **Salvage is the G1 rung of many ladders** (Salvaged Motor, Salvaged Car, Salvaged Armour, Stale Diesel): it is found in ruins, scrap and expedition sites rather than manufactured, is derated and unreliable, and the first manufactured rung is G2. Two exceptions: **Broken Tools** and **Broken Ranged Weapons** are separate goods, found as salvage and repaired into their ladders, so Tool and Ranged Weapons have no salvaged rung. Module ladders are capability-based (generic name + grade, monotonic upgrade, never removes a recipe) except the two carved-out technology splits: sCO₂ turbine as its own building, and nuclear beside the boiler rather than above it.

---

## Working one building grade lower

Goods of G2 and above can also be made in the building one grade below the listed one, in the same line of buildings. Each batch takes twice as long there and uses the same ingredients. For example, a G3 machine tool can make Tool G6, which the G4 machine tool itself needs. G1 goods, field work and maintenance cover keep their listed buildings. The recipe list marks these orders "half speed".

---

## 1. Carbon & Fuel

See [Mining, recovery and metal states](mining-and-metal-states.md) for the proposed feed controls. Recipes set minimum grades and players select eligible stock. Ore is ungraded.

### What burns where (owner, 2026-09-18)
- **The Burner is the generalist.** It burns any fuel — solid (Fuel Coal, Solid Biofuel, Petroleum Coke), liquid or gas — and turns it into heat. Every rung keeps the fuels of the rung below (a module ladder never removes a recipe): G1 fires solids on a grate, G2 adds gas and liquid fuels under forced draught.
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
G3 Compressed wood — forges, charcoal feed, wood-gas producers
G4 Dense lignin matter — boiler co-fire, gasifier

**G2 compressed slabs** (in game)

Both the Rudimentary Workshop and Workshop offer two pressing recipes. One
worker takes four base hours to turn 5 kg of either Agricultural Waste or
Forestry Waste into 4 kg of Solid Biofuel G2 and 1 kg of Lignin G1.

- Gardens G1–G4 add 1, 1, 4 and 25 kg of Agricultural Waste per harvest to
  storage alongside vegetables, starch roots or fruit.
- Gathering from backyard vegetable plots leaves trimmings on the ground as
  each group of four is cleared, including a partial group.
- The final cut of each tree leaves 5 kg of Forestry Waste at the stump.
  Haul ground residues into storage before pressing them.

**Using firewood and biofuel in game**

The Heat Source burns 2 kg of raw Wood or 1 kg of Solid Biofuel for one Heat.
Boilers use the same fuel quantities for 2 kg of steam or two units of hot water,
but require G2 or higher when using slabs. Neither route requires a separate
firewood item. The upgraded Workshop can use a full batch of slabs in either
of two eight-hour recipes.

| Product | Solid Biofuel | Water | Output |
|---|---|---|---|
| Ethanol | 4 kg | 2 units | 1 L |
| Methanol | 4 kg | 0 | 1 L |

**G4 recipes** (two eras)
- Torrefaction: Biofuel G2/G3 + Heat → Biofuel G4 · *Retort G1, low heat.* Net energy loss, bought for density
- Pulping/fermentation residue: byproduct of wood ethanol or pulp

### Petroleum Coke

- G1 Green petroleum coke
- G2 Calcined petroleum coke
- G3 Needle coke for electrodes and synthetic graphite

The catalogue retains the ID `coke` for existing inventories. Charcoal is a
separate wood product. The coking furnace upgrades Metallurgical Coal or
Charcoal to Metallurgical Coal G2. The following refinery routes are proposals. Batch quantities are provisional.

- A delayed coker takes 10 L Vacuum Residue, 2 steam, low heat and power. One shared run gives 3 kg green coke, 4 L Heavy Oil Fraction, 2 L finished Naphtha G2, 1 kg Fuel Gas and 2 L Sour Water. Count Toxic Sludge once when stripping the water. [Coking reference](https://www.eia.gov/tools/glossary/index.php?id=delayed+coking)
- Calcine 5 kg green coke with medium heat, power and controlled airflow for 4 kg G2 and polluted exhaust. Primary aluminium uses 0.4 calcined coke and 0.1 pitch per unit for anodes. Remelting scrap skips that cost. [Calcination](https://www.metso.com/metals-refining/pyro-processing-systems/calcining/petroleum-coke-calcining-systems/) and [anodes](https://alustory.international-aluminium.org/primary-production/anode-production/)
- Co-fire G1 in coal boilers for steam turbines or gasify the blend for a fuel gas turbine. Grind G2 for Carbon G1. A stabilised pitch mixture with G1 filler is a proposed alternative for hard carbon. Graphitise G2 or selected G3 with pitch at superhigh heat for synthetic graphite.

### Spoil recovery

Sand, salt, flux, coal and water processing leave mixed mineral rejects. Keep contaminated material contained. Washing 10 kg of tested inert Spoil with 3 L water yields 6 kg Dirt, 2 kg coarse Sand, 3 L Wastewater and 2 kg retained rejects. Suitable screened aggregate can also enter Concrete Blocks G1. No guaranteed sulphur recovery.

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
- Activated carbon: Charcoal + Steam → Filter Media G2 · *Retort G2* (adjacent good, see §6)
- **Hard carbon**: Biofuel G2/G3 or pitch + pyrolysis 1000–1500 °C under inert gas → Pure Carbon G2 · *Retort G3, Ventilation (inert purge).* Non-graphitising by design — disordered structure is the point. Feedstock decides yield: sugar/lignin/phenolic resin all work
- **Graphitisation**: Petroleum Coke G3 + Tar G3 (pitch binder) → baked → Pure Carbon G4 · *Press (extrusion), Retort G3 (bake ~1000 °C), Furnace G3 (Acheson, 2800–3000 °C, weeks).* Enormous electricity. Produces the arc electrodes that the arc furnace itself needs — a genuine loop
- Natural graphite from a clean seam goes directly to Carbon G3. Mixed Ore can also yield Carbon G3 through separation or flotation. Both share one stock.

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

The [mining design](mining-and-metal-states.md) supersedes individual graded ore deposits. Survey the vein, extract ungraded Mixed Ore, and identify products during sorting and beneficiation. Hematite becomes Iron Ore. Smelting yields molten metal, then hot cast metal and cooled stock. Both hot states use paired 120 × 60 icons.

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
| Nickel | Roast sulfide to matte, refine | Furnace G2, Process chamber, Electrolyser |
| Alloy scrap | Sort and remelt — stainless, tool steel, Ti, W, Co | Separator G2, Furnace G2 |

### Tier 5 — arc furnace (heavy power)
Silicon (quartz + carbon) · Ferrochrome · Magnesium (dolomite) · Aluminium (Hall-Héroult + cryolite, ~14 MWh/t) · Calcium carbide

### Tier 6 — hydrogen, vacuum, leaching
Molybdenum, tungsten (hydrogen reduction) · Cobalt (leach + electrowin) · Gold from e-waste (acid leach) · Titanium (Kroll: magnesium + argon + vacuum)

### Tier 7 — solvent extraction
Lithium from brine · Rare earths · Tantalum · Platinum group refining

### Iron — three competing recipes
- **Blast furnace**: Ore + Metallurgical Coal G2 + Limestone → Pig iron + Slag + CO₂ + Coal gas. Cheap, needs coking coal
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

### Ore recovery and catalysts

- Separate Magnesium Ore from compatible Mixed Ore. The refinery takes the concentrate, metallurgical silicon, medium heat and power to yield magnesium, slag and carbon dioxide. [USGS magnesium production](https://pubs.usgs.gov/of/2001/of01-341/of01-341.pdf#page=24)
- Separate Vanadium Ore from a qualifying parcel and refine solid Vanadium. Alternatively, each 10 kg Metal Scrap batch gives 10 kg Waste Metal, with a provisional 5% chance of replacing 1 kg with Vanadium. Use Vanadium, oxygen and low heat for Vanadium Catalyst. The oxide is internal to the workshop. The catalyst remains installed on the Acid G1 (Sulfuric) line. [Royal Society of Chemistry](https://periodic-table.rsc.org/element/23/vanadium)
- Refine 4 Bauxite with 2 Alkali G3 (Caustic soda), 2 Water and medium heat for 2 Alumina and 4 Red Mud. Activate Alumina in the catalyst workshop or supply the primary aluminium cell. That cell uses 2 Alumina, 0.1 Flux G3 (Synthetic cryolite), 0.4 Petroleum Coke G2 (Calcined petroleum coke), 0.1 Tar G3 (Pitch), nitrogen and electricity per aluminium unit. Red Mud is charged only at refining. [Alumina refining](https://aluminium.org.au/about-aluminium/how-aluminium-is-made/alumina-refining/)

### Acid
Use exact grades for industrial acid inputs. G1 is sulfuric acid including dilute electrolyte, G2 is hydrochloric acid and G3 is hydrofluoric acid. Vinegar is its own good and no grade of acid (owner, 26 December 2026).

Vinegar cleans oxidised copper contacts before remelting and supplies descaling cleaner. Copper electrolysis and electrorefining take G1. Each industrial acid-consuming run produces one Toxic Sludge stream. Wet gold concentration and refining each have one such stream. Finished jewellery and culinary vinegar do not incur that cost. [Copper cleaning](https://www.exploratorium.edu/explore/science/activity/copper-caper) and [electrorefining](https://web.mit.edu/2.813/www/Class%20Slides%202012/Materials%20Production%202012.pdf#page=41)

**Recipes**: lead chamber (roast pyrite/bog iron → SO2 + air + water + nitre; *Burner, Contactor, lead-lined chamber*) · contact process (vanadium catalyst; *Reactor, Compressor*) · salt + sulfuric → HCl · chlorine + hydrogen burned → clean HCl · ammonia + oxygen + platinum → nitric · fluorspar + sulfuric → HF (**requires Monel or nickel vessel**)

**Consumed by**: copper electrorefining, batteries, phosphate fertiliser, wood hydrolysis, e-waste leaching, tanning, pickling, nitration, explosives, fluoropolymers.

G3 gates fluorine chemistry and needs special vessels.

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
G1 Compressed air · G2 Industrial inert supply (argon) · G3 Specialty supply (neon, krypton, xenon) · G4 Cryogenic supply (helium)

Grades represent gas supply capabilities. G2+ consumers can use G2–G4. Player controls can reserve scarce grades.

**Consumed by**: argon for welding shields and every superalloy melt; neon for lithography lasers; xenon for ion thrusters; helium for leak testing and cryogenics

### Limestone
Its own good — used far too widely to be only a flux.
**Uses**: flux (via Crusher), lime (via Burner), cement raw feed, flue-gas desulfurisation

### Flux
G1 Ground limestone — *Limestone + Crusher* · G2 Fluorspar and borax · G3 Cryolite · G4 Synthetic slag conditioners

*Grinding is genuinely all Flux G1 needs — you are increasing surface area so it slags properly. Cryolite at G3 is **made**, not mined: hydrofluoric acid + alumina + soda ash, which ties the aluminium chain to the fluorine chain.*

### Industrial Salt
Sodium chloride specifically. **Uses**: chlor-alkali, soda ash, curing and preserving, hide treatment, de-icing.

### Mineral Salts
G1 Natural deposits · G2 Refined · G3 Synthesised
Absorbs sulfates, nitrates, ammonium salts, copper sulfate, phosphates. *Copper sulfate for vineyards, sodium sulfate from the HCl route, nitrates for explosives and fertiliser.*

### Lithium Salt
G1 Brine concentrate · G2 Carbonate · G3 Hydroxide (what modern cathodes want)

### Fertiliser
G1 Compost and manure · G2 Bone meal and potash · G3 Superphosphate · G4 NPK compound

### Explosive

All four grades have two routes. The player can place a production order at an Armoury of at least the corresponding grade with matching research, or recover finished stock. Each site has one finite inventory. Production costs and times remain provisional.

| Grade | Proposed salvage site |
|---|---|
| G1 (Black powder) | Abandoned mine stores |
| G2 (Dynamite) | Quarry storehouse |
| G3 (TNT and ANFO) | Industrial mining depot |
| G4 (Shaped and precision) | Specialist demolition depot |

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
G1 Lye, sand scour, vinegar — Alkali G1, Vinegar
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
| G3 | Polycarbonate | Integrated polymer plant | 9 |
| G3 | Nylon | Coal + air + water | 9 |
| G3 | ABS | Coal + carbide + ammonia | 12 — three monomer chains converge |
| G4 | PTFE | Fluorspar + salt + methane | 8. Needs Monel vessels |
| G4 | Polyimide | Oil or rich coal tar | 10 |

**Phosgene** is a stockable hazardous gas. Pickup, lorry and pipe are its only transport modes. The G3 polycarbonate line can draw from a separate supplier.

Progression axis: **chemistry** (chlorine → cracking → ammonia → fluorine).

**Five routes to PVC/plastics**: coal tar (thermosets, 4 modules, no electrolyser — earliest) · carbide (6, no oil) · wood ethanol (6, competes with food) · light sweet oil (7, only route needing cryogenics, but widest byproduct spread) · CO₂ + hydrogen (6, but G4 reactors twice and zeolite catalysts — endgame)

**Salvaged Plastic** is its own good, and recycled is *worse* than virgin: mixed, contaminated, degraded chains. Drainage pipe and floor tiles only.

*Food-safe is a boolean flag, not a grade.*

---

## 5. Rubbers

**Rubber** has three grades. Both Polymer Works grades share the three synthetic recipes with the presses.

| Grade | Source or inputs | Where |
|---|---|---|
| G1 (Salvaged) | Damaged tyres on wrecks, or two intact Tyres per unit | Vehicle salvage or Waste Treatment Plant G1–G2 |
| G2 (Standard) | Olefins + Aromatics | Polymer Works or Press G2+ |
| G3 (High-performance) | Olefins + Chlorine | Polymer Works or Press G3+ |
| G3 (High-performance) | Silicon + Methanol | Polymer Works or Press G4 |

Basic tyres accept salvaged rubber. Steel belts and textile cords require standard rubber or better. G3–G4 protective gear and G3–G4 polymer insulators require high-performance rubber. Ceramic insulators have separate recipes.

---

## 6. Consumables & Media

### Filter Media — consumable with `runs_per_unit`, regenerable
G1 Clay / fuller's earth — fuel polishing, water clarification, decolourising
G2 Activated carbon — from Charcoal or bone char, steam-activated. Organics, drinking water, sugar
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
| **Naphtha** | G1 stale (salvaged, light ends lost) · G2 fresh | G2: crude column, plastic pyrolysis, delayed coking, Fischer-Tropsch; G1 → G2 by stale fuel recovery | Cracker feed, solvent |
| **Kerosene** | — | Crude column middle cut | Lamps, jet fuel, heating, Gas Turbine fuel, solvent |
| **Diesel** | G1 stale (salvaged: water, microbes, gums) · G2 fresh | G2: crude column, FT; G1 → G2 by stale fuel recovery | Engines, trucks, locomotives, Gas Turbine fuel |
| **Medium oil fraction** | — | Crude column, increased by medium specialisation | Diesel and kerosene processing |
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

### Crude oil — player-selected feeds and refinery specialisation
G1 sour heavy · G2 sour medium · G3 medium sweet · G4 light sweet

Columns accept all enabled grades above or at the recipe minimum. [Specialisation](mining-and-metal-states.md#grade-controls) biases output toward heavy, medium or light fractions. A balanced setting is available. Progression comes from **deposit distribution**, not grade: light sweet exists in small shallow pockets and old tank farms — enough to learn on, not to industrialise. Heavy sour is the big field still there in year thirty, and it needs vacuum column + coker + hydrotreater + Claus before reaching the same endpoint.

*Crude grade does not change **what** you build at the end — it changes how much plant sits in front of it. The last four nodes (cracker, compressor, cryogenic condenser, polymerisation reactor) are identical on every route.*

### Stale fuel recovery
Decades-old stored fuel fails two different ways: **diesel** grows water, microbes and dissolved gums but keeps its boiling range; **naphtha** loses its light ends to evaporation, so distillation cleans them but cannot restore volatility.

- Diesel G1 (stale) → Separator (outside) → Column, 2 slots: Contactor above, **Burner below** → Diesel G2 + Oil waste
- 5 L Naphtha G1 + 1 L Light Oil + filter media + hydrogen + low heat → 5 L Naphtha G2 + 1 L Oil Waste. Install a CoMo catalyst in the finishing unit.
- As **cracker feed** naphtha is finished at that point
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
| G5 | SynRM / wound-rotor — **no rare earths** | Magnetic Core G3-4, Wire G3, Moving Parts G4, Chips G2 (Integrated circuit), Electrical Components G4 |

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

Use one drill for each new tool or refit above G1. Tool G2 needs Drill G1, Tool G3 needs Drill G2 and Tools G4–G6 need Drill G3. Players may use a higher drill up to G3. Reserve Drill G4 for Mining Equipment G5. Keep tungsten and diamond tooling routes for G3 and G4 drills.

### Mining Equipment

Install one kit on each specialised extraction face. Ordinary digging stays available from the start. Sorting, crushing and beneficiation operate independently of the kit. Each kit is a single 60-weight case that fills one pickup. Lorries use the standard container.

| Grade | Extraction equipment | Minimum drill | Other inputs, one each |
|---|---|---|---|
| G1 | Hand extraction kit | None | Frame G1, Tool G1, Moving Parts G1, Fastener G1 |
| G2 | Auger and winch | G1 | Frame G1, Moving Parts G1, Fastener G1, Wire G1 |
| G3 | Pneumatic rig | G2 | Frame G2, Moving Parts G2, Compressor G2, Hydraulic Equipment G2, Piping G2 |
| G4 | Hydraulic rotary rig | G3 | Frame G3, Moving Parts G3, Engine G3, Hydraulic Equipment G3, Durable Alloy G2 |
| G5 | Deep directional rig | G4 | Frame G4, Moving Parts G4, Motor G4, Hydraulic Equipment G4, Durable Alloy G3, Integrated Electronics G2, Optics G2 |

The kit drives the moving rig. Separately install fixed clamps or feeds at faces G3–G5 using Hydraulic Equipment G2–G4 respectively. Mechanical sorters use Hydraulic Equipment G2. Crushers and beneficiation presses use G3. Manufacturing uses independent hydraulic drives on presses, rolling mills, machine tools, assembly and drawing lines.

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
The proposed Lorry powertrain options can be built as ICE, hybrid, electric or hydrogen. These are **separate recipes producing the same good at the same grade**, differing only in a `powertrain` tag set at manufacture.

- Goods table stays at one entry per vehicle; stockpiles key on **(good, grade, powertrain)**
- The tag decides which fuel the vehicle draws in service — and therefore what infrastructure the settlement must run
- Recipes consuming vehicles can accept any powertrain or demand a specific one

| Tag | Fuel drawn | Infrastructure implied |
|---|---|---|
| Steam | Fuel Coal / Solid Biofuel | Water stops, ash disposal |
| ICE | Diesel | Refinery or FT plant, fuel depots |
| Hybrid | Diesel + Battery | Both, plus battery supply |
| Electric | Electricity | Grid reach, chargers, battery supply |
| Hydrogen | Compressed hydrogen | Electrolyser, Compressor G4, tank farm |

*This is the point of the tag: it is not cosmetic. Running four powertrains means running four fuel chains, so most settlements will standardise — and that standardisation is a real strategic commitment.*

### Agricultural Equipment

Install one set of the exact garden grade. G1 uses hand tools, G2 uses a cart and implements, G3 uses a tractor in the service yard and G4 fits precision implements to the gantry. G3 and G4 require Hydraulic Equipment G2 and G3 respectively in their recipes. Only Garden G4 requires an Agri-Forestry Robot. Water, glass, light and existing crop recipes still apply. The robot changes the quantity harvested while the crop stays G1.

### Building a vehicle

Every powered vehicle needs a Chassis and either Diesel G2 or electricity in its recipe. Motorised carts and ships use a Frame. Steam locomotives burn coal and balloons have no engine, so neither takes diesel.

Motorised carts, wheelbarrows, pickups (G2), lorries and cars (G2–G4) leave the building as vehicles, parked on clear ground beside the entrance. Powered ones start with a full tank or battery. Salvaged G1 pickups and cars go to Storage until they are reconditioned. Locomotives, ships, aircraft and military vehicles also go to Storage, because nothing can drive them yet.

| Vehicle | Full tank, Diesel G2 | One unit lasts | Full range |
|---|---:|---:|---:|
| Motorised cart | 5 | 1 km | 5 km |
| Pickup | 30 | 3 km | 90 km |
| Car | 20 | 4 km | 80 km |
| Lorry | 70 | 2 km | 140 km |

Load makes no difference. A vehicle with a driver fills up from stored Diesel G2 whenever it passes Storage or a Workshop. A settler can also carry fuel to it. Diesel it carries as cargo goes into the tank one unit at a time when it runs dry on the road. An electric car has the same 80 km range as other cars, and one Battery recharges it fully.

An electric car charges from the settlement's electricity while it stands near Storage or a Workshop. If it runs flat elsewhere, a settler can bring it a Battery. Cars carry 20 weight units.

Recipes that use up a finished pickup or car take one that is parked, empty and without a driver.

### Pickup Truck and Lorry

Pickup Truck has G1 Salvaged pickup and G2 Reconditioned pickup. Lorry has one grade.
Existing pickup deployments use `pickup_truck` and lorries use `truck`. When an older
save contains a Truck G2, it becomes a G1 pickup. All other old Truck grades count
as G1 lorries. Neither change alters a deployed vehicle's load capacity.

### Reworking salvaged machines

Five machines reuse their salvaged G1 rung to reach G2 with fewer materials than a new build. The savings apply only to this step. Quantities are placeholders.

| Machine | Replace | Reuse |
|---|---|---|
| Motor | Wire G2+, Lubricant | Core, shaft and housing |
| Engine | Moving Parts, Fastener, Lubricant | Block and pipework |
| Compressor | Moving Parts G2+, Fastener, Lubricant | Pressure vessel and frame |
| Hydraulic Equipment | Moving Parts G2+, Insulator G2+, Lubricant | Cylinders and pipework |
| Transformer | Wire G2+, Insulator G2+ | Core and tank |

### Vehicle recovery

A broken vehicle stays at its discovery site. It cannot carry people or goods. Send workers with Moving Parts and Tools G2+ to repair it in place, or dismantle it there for Metal Scrap. Both actions claim the same wreck. Repair restores the existing asset and scrapping removes it permanently. Workshops cannot repair vehicles. This restriction also covers damaged pickups, lorries and other passenger vehicles regardless of their grade. Drones cannot carry passengers and use the Workshop rules below.

| Asset | G1 source and condition | Result of on-site repair | Other manufactured grades |
|---|---|---|---|
| Car | Ruined garage, damaged | G2 (Regular) | G3 (Modernised hybrid), G4 (Electric) |
| Locomotive | Abandoned railway depot, broken | G2 (Regular coal) | G3 (Regular diesel), G4 (Electric) |
| Ship | Abandoned port, broken | G2 (Diesel) | G3 (Electric) |

A working freight locomotive needs at least one wagon. Electric rail service also requires a powered line. A repaired ship can enter service at its port.


---

### Construction Equipment

Reserve one reusable set for every construction job, including module builds and extensions. Release it on completion or cancellation. One starting G1 set allows the crew to erect the workshop and first furnace. Simultaneous jobs require separate sets. A higher set may do a lighter job.

| Grade | Role | Typical job |
|---|---|---|
| G1 | Hand tools, winch and scaffold | Starter construction, utility networks, early metallurgy |
| G2 | Excavator, loader and mixer | Earthmoving, industrial foundations and G2 bridges |
| G3 | Tower crane, hoist and concrete pump | Tall housing, G4 manufacturing, data centres and G3 bridges |
| G4 | Heavy lift and automated plant | G4 bridges and supercritical plants |

The G1 replacement kit takes a Frame G1 and a Tool G1. Construction Equipment G2 through G4 takes matching hydraulic equipment. Provide a staffed assembly route to the first crane and the first servers before requiring automated G4 production.


---

## 12. Alloys & Parts

Five alloy families have separate grade ladders. The current game uses graded Iron and Steel directly for metal inputs and **Moving Parts** for mechanisms. Parts inherit the alloy grade; the *manufacturing* module grade decides yield and precision.

### Iron
G1 Pig Iron / Cast Iron · G2 Forgeable Iron · G3 Refined Iron · G4 High-Purity Iron

Casting and cooling retain the grade. Hot Cast Iron describes the intermediate state across all grades.

### Steel
G1 Basic Steel — early forgings and simple fittings
G2 Structural Steel — beams, plate and rebar
G3 Engineering Steel — pressure equipment, shafts and gears

Molten Steel, Hot Cast Steel and cooled Steel share these three grades. Transfer liquid iron straight to the chamber, or cast and cool iron before storage and pay for a remelt later. Both routes cast and cool the steel once.

### Durable Alloy — hardness and wear
G1 Case-hardened steel — carbon pack in a Retort
G2 Tool steel or cemented carbide. For tungsten tool steel, remelt Engineering Steel with Tungsten and Carbon G3+ using Heat G3+. The carbide and alloy tool-steel routes remain available.
G3 Silicon carbide / CBN
G4 Diamond-faced or multilayer carbide composite

### Diamond — synthetic only

Exclude diamonds from all deposits, Mixed Ore, sorting and site recovery. For coal-derived feed, distil coal tar to pitch and graphitise it to make Carbon G4. Natural graphite (Carbon G3) also qualifies. Players choose eligible grades as usual.

| Grade | Production | Uses |
|---|---|---|
| G1 Industrial grit | Graphite G3+, Heat G3+ and electricity in a high-pressure, high-temperature (HPHT) press | Optional diamond wire for silicon wafer slicing |
| G2 Selected crystals | The same feed with controlled, slower growth | Drill G3, diamond-faced Durable Alloy G4, fine-wire dies for Wire G4 and seeds for G3 |
| G3 Precision diamond | Chemical vapour deposition (CVD) on G2 seed stock using methane, hydrogen and electricity, followed by polishing | Drill G4, precision finishing for Optics G4 and jewellery for Luxury Goods |

Keep tungsten tooling for both advanced drills. Standard wafer and wire lines remain available. Charge abrasive and die wear across a production batch. The press can start without a pre-existing diamond supply. Treat the seed as part of the finished CVD crystal.

The production choices draw on [GIA’s review of diamond growth](https://www.gia.edu/hpht-and-cvd-diamond-growth-processes). The industrial uses follow the [USGS industrial diamond review](https://pubs.usgs.gov/myb/vol1/2019/myb1-2019-diamond-industrial.pdf#page=3). Grades and heat bands are gameplay choices.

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
| **Piping** | Pipe, tube, ducting, manifolds, heat exchanger tube | Clay · Steel with ceramic lining *or* Lead · Copper G3+ · High-Temp G2+ | Drawing & Extrusion, Rolling mill |
| **Wire** | Wire, cable core, rod, springs, mesh, filament | Conductive Alloy, Flexible | Drawing & Extrusion, Process chamber (anneal, varnish) |
| **Tool** | Cutting tools, dies, moulds, jigs, hand tools, drill bits | Durable Alloy G2, Engineering Steel | Machine Tool, Press, Burner (heat treat) |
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
| G2 | Steel hand tool | Steel G2–G3, wood or thermoset handle |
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
- G1 Clay — gravity drainage, no pressure
- G2 Steel with a Ceramics G1 lining, **or** Lead — water, gas and bulk runs. Never use lead for drinking water. Metal pipe needs no plastic. HDPE/PP pressure pipe is a possible later route
- G3 Copper G3+ — drawn and thin-wall seamless tube; plumbing, heat exchanger tube, refrigeration
- G4 High-Temperature Alloy G2+ with a Ceramics G2 (Porcelain) lining — high pressure, chemical service, furnace and turbine piping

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

The proposed ladder keeps bare boards separate from populated controllers. Each damaged device contributes one salvage outcome. Loose chips are manufactured only. Existing Electrical Components G1 (Salvaged) and Servers G1 (Recovered server) remain separate finds.

| Grade | Supply |
|---|---|
| G1 (Salvaged board) | Recover from machinery or office equipment. Test before populating. |
| G2 (Phenolic paper) | Laminate copper foil on phenolic resin and mill-made paper. |
| G3 (FR-4) | Use glass fibre, epoxy, copper foil and conductive alloy. |
| G4 (Multilayer) | Build up an FR-4 board with additional copper foil. |
| G5 (Flex / RF) | Laminate copper foil on a specialist polymer substrate. |

Sort 5 kg E-Waste from damaged devices into 2 kg Metal Scrap, 1 kg Salvaged Plastic, 1 kg Broken Glass and 1 kg Waste Metal. Working boards and controllers are separate finds.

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

All grades need Silicon Wafer, Ultrapure Water, Semiconductor Gases and Air Gas G3+ (Specialty supply). G1 (Discrete and mature node) starts in a basic cleanroom. G2 (Integrated circuit) and G3 (Leading edge) share installed Optics G4 (Lithographic). The line keeps the optics between runs.

### Integrated Electronics

| Grade | Controller inputs |
|---|---|
| G1 (Salvaged controller) | Recover an intact unit from a control room or office. |
| G2 (Basic controller) | PCB G2 (Phenolic paper) or a tested PCB G1 (Salvaged board) with Chips G1 (Discrete and mature node) |
| G3 (Embedded controller) | PCB G3 (FR-4) with Chips G2 (Integrated circuit) |
| G4 (High-performance controller) | PCB G4 (Multilayer) or G5 (Flex / RF) with Chips G3 (Leading edge) |

Manufactured controllers also use wire, electrical components and tin. Machines that needed a basic, embedded or high-performance controller retain that capability requirement.

### Computers · Servers

G1 (Recovered server) comes from offices. G2 (Local server), G3 (Rack server) and G4 (Compute cluster) use one basic, two embedded and four high-performance controllers respectively.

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
- **Glass Cullet** is sorted, crushed glass. The Workshop turns three Broken Glass into one Glass Cullet. The Kiln melts one Glass Cullet into one Window Glazing. The Workshop melts three Glass Cullet into one Small Containers unit.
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
| **Oil Crops** | Single grade | Rapeseed, sunflower, soy and olives. Press for Vegetable Oil and Animal Feed G2 (Compounded). |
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
| **Cheese** | — | Stores milk as pressed curds |
| **Butter** | — | Churned milk fat |
| **Fish** | G1 wild caught · G2 stocked pond · G3 managed fishery | The transition from wild forage to cultivation. Stocked ponds depend on water grade and thermal discharge |
| **Honey** | — | Hives need flowering crops nearby |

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
| **Pickling** | Raw food + Vinegar + Industrial Salt | Vessel G1, Process chamber | Vegetables and fruit. Uses the vinegar line |
| **Drying** | Raw food + heat | Burner G1, Ventilation | All three. Lowest quality, lowest cost |
| **Tinning / canning** | Raw food + Sheet G2 (tin-plated) or Bottle | Press, Burner G2 (retort sterilise), Joining | Best quality and shelf life. Needs the tinplate or glass chain |
| **Sugaring** | Fruit + Sugar | Burner G1, Vessel G1 | Jam and preserves |

*Tinning is the recipe that makes preservation industrial rather than domestic — it needs Sheet, Tin and a sterilising retort, so it arrives with metallurgy rather than with agriculture.*

### Sugar
G1 Raw sugar — Sugar Beets or Sugarcane + Limestone + CO2 (carbonatation) · *Crusher, Process chamber, Contactor*
G2 Refined sugar — + Filter Media G2 (activated carbon decolourising)
G3 Syrup and glucose — Grains or Starch Roots hydrolysed with Acid G1 or enzymes

**Consumed by**: Cooked Food, Preserved Fruit (sugaring), Ethanol, carbonated beverages, Yeast culture, and as a settler morale good in its own right.

### Processed food

| Good | Made by | Modules |
|---|---|---|
| **Flour** | Grains milled | Crusher / millstone, water wheel or Motor |
| **Bread** | 1 Flour + 1 Water → 1 Bread | Any kitchen |
| **Cooked Rice** | 1 Rice → 1 Cooked Rice | Any kitchen |
| **Vinegar** | Ethanol + air, acetic fermentation | Process chamber. *Also cleans metal and limescale* |
| **Vegetable Oil** | Oil Crops pressed, optionally solvent-extracted | Press G2, Separator, Liquid filter. *Solvent extraction at G3 raises yield but consumes Solvent G2* |

### Cooked Food
The playable kitchen recipe converts 10 Vegetables, 5 Meat, 5 Flour and 5 Water into 5 Cooked Food. See [Kitchens and gardens](../recipe-def.md#kitchens-and-gardens) for ingredient sources.

The following meal grades are design proposals.

G1 Basic meal — 2 food inputs + Fuel · *Burner G1*
G2 Balanced meal — 3-4 inputs incl. protein + Salt · *Burner G1, Process chamber*
G3 Prepared meal — 4+ inputs + Sugar + Dairy + spices · *Burner G2, Process chamber, Bottle or Sheet packaging*

*Grade drives morale and health multipliers, not calories. A settlement eating G1 forever is fed but unhappy.*

### Frozen food
Requires **Compressor G2+** and continuous power — freezing is the first food technology that fails catastrophically when the grid does.

- **Frozen Fish, Frozen Meat, Frozen Vegetables, Frozen Fruit and Frozen Starches** — refrigerate each food separately. Prepare starch roots before freezing. Halts decay entirely while powered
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
| **Lignin** | Byproduct of pressing biomass, wood hydrolysis and pulping | **Solid Biofuel G4** (dense lignin matter), Pure Carbon G2 (hard carbon) feedstock, binder |

*This is the loop that makes agriculture worth the investment beyond calories: waste streams feed fuel, carbon and chemistry. The wood ethanol route consumes Acid G1 and returns Lignin — so the food chain and the plastics chain share a plant.*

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
| **Fibre Crops** | Single grade | Flax, hemp, cotton, jute | Retting and scutching before spinning. Hemp and flax are temperate; cotton needs warmth |
| **Wool** | Single grade | Sheep, goats | Scoured with Alkali G1-2; the grease recovered is lanolin for Toiletries |
| **Silk** | G1 wild/tussah · G2 cultivated · G3 fine reeled | Finite urban salvage | Textile mill G1, brick houses G2, concrete villas G3. Any recovered silk can line a luxury coat. G2+ also feeds fine fabric. Trade is planned. |

*Synthetic fibre is not a separate good — Thermoplastic G2 (polyester, nylon) and Aramid feed the same spinning recipes at higher grades.*

### Fabric
**Fabric** — G1 coarse homespun · G2 woven cloth · G3 fine and finished · G4 technical

| G | Made from | Modules |
|---|---|---|
| G1 | Fibre Crops or Wool, hand-spun | Tool G2 (spindle, handloom) |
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
| **Luxury Goods** | G1 jewellery and fur coat, sold together | Leather G3, Silk G1+, Gold, Silver and Diamond G3 | One stock target of five complete sets from Settler Demand 9. Finished leather stands in for the fur-on hide. |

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
Concentrate seawater at the coast or pump a surveyed underground deposit to supply Brine. The iodine recovery line takes Brine, Chlorine and power and returns Iodine and Wastewater. Both sources use one Brine inventory for gameplay. Industrial Salt can also come from evaporation. Lithium recovery still needs a lithium-bearing field.

An eligible nitrate-bearing deposit has a proposed 5% chance per 20-unit batch of yielding 19 Mineral Salts and 1 Iodine. Otherwise all 20 units are Mineral Salts. The outcome is fixed when extracted. [USGS iodine sources](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026_ver.1.2.pdf#page=105)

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
G1 Ether — Ethanol + Acid G1 · *Column, Condenser*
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

Each grade unlocks a local medical production order through matching research. Packs support population Immunity. All grades require refrigerated storage and transport. Production costs remain provisional.

| Grade | Settlers supported per pack | Additional source |
|---|---:|---|
| G1 (Starter immunisation) | 5 | Ruined hospital pharmacy |
| G2 (Cultured) | 10 | Ruined hospital pharmacy |
| G3 (Modern) | 15 | None |
| G4 (mRNA and engineered) | 20 | None |

Provisional salvage limit per surviving hospital cache is one or two sealed packs total across G1 and G2. A depleted cache or shelled foundation yields none.

### Clinics and Medicine

Clinics use up Medicine to treat injured settlers (owner, 22 December 2026). Each settler treated uses 1 Medicine, which lasts them until midnight.

| Clinic | Settlers treated a day | Beds |
|---|---:|---:|
| Improvised Medical Station G1 | 5 | 1 |
| Community Clinic G2 | 25 | 5 |
| Medical Centre G3 | 150 | 30 |

Without Medicine in Storage a clinic treats nobody. Clinics also make Medicine from Field Supplies. Antibiotics, Painkillers, IV Fluid and Vaccines have no effect on patients yet.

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

G1 robots and G1 drones require a Workshop with **either a fitted G2+ attachment or an assigned L3+ Mechanic**. A high Workshop grade alone does not qualify. Recover one matching damaged unit, deliver it and the parts to the Workshop, then replace that chassis with one working unit on completion.

| G1 robot | Proposed salvage location | Repair parts |
|---|---|---|
| Agri-Forestry | Mechanised farm or forestry depot | Motor, Hydraulic Equipment, Integrated Electronics G2+ |
| Industrial | Assembly works or bottling plant | Motor, Moving Parts, Integrated Electronics G2+ |
| Medical | Hospital equipment room | Medical Equipment G2+, Optics G1+ |

The Workshop repairs medical units before clinic installation. The following Compute rules apply to all three robot families.

| Robot grade | Compute to make or commission | Compute per active robot | G4 garden harvest | G4 manufacturing output |
|---|---|---|---|---|
| G1 Salvaged | 4 | 1 | 100 kg | 100% |
| G2 Human-operated | 6 | 1 | 125 kg | 125% |
| G3 Autonomous | 10 | 1 | 150 kg | 150% |

A powered G1 Data Centre with 100 servers supplies 100 Compute per cycle. Unused capacity expires. MRI work shares this supply.

Install one Agri-Forestry Robot in each G4 garden and one Industrial Robot on each G4 manufacturing line. These lines are Machine Tool, Press, Rolling Mill, Drawing & Extrusion, Assembly, Joining, Surface Treatment and Additive Works. Keep installed tooling, server and utility requirements. Bonuses apply once to main product quantity. Carry fractional units between cycles. Medical robots retain their specific healthcare effects.

Industrial and agricultural robots use Hydraulic Equipment G2 for G2 production and G3 for G3. Medical robots use G3 and G4 respectively.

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

In game, both improvised and repaired melee weapons use this ladder. Broken Melee Weapons are salvage for the repair recipe. The Armoury offers the grades of Melee Weapons and Ranged Weapons that are in storage.

G1 Salvaged and improvised — found blades, sharpened bar, salvaged tool, spear · *found, or Iron G1*
G2 Forged — blade, axe, pike · *Steel G2-3, Tool G2, Burner G2*
G3 Alloy — Durable Alloy edge, Flexible Alloy spine, modern combat knife · *Durable Alloy G2, Tool G4*

### Ranged Weapons
Five rungs.
G1 Air-pump weapons — pre-charged air rifles: quiet, no propellant chain · *Steel G2, Vessel G2 (air reservoir), Moving Parts G1; charged by hand pump or Compressor G1*
G2 Black-powder firearms — musket, revolver · *Steel G3, Tool G4; fires Munitions G1 (Explosive G1)*
G3 Simple bolt rifles · *Steel G3, Tool G4, Moving Parts G2; fires Munitions G2*
G4 Advanced modern rifles · *Steel G3, Tool G5, Moving Parts G3, Lightweight Alloy G2, Thermoplastics G3; fires Munitions G3*
G5 Night-capable weapons — **requires Optics G3** · *+ Chips G2, Electrical Components G3, Lightweight Alloy G3*

**Darkness rule.** G1–G4 take a **75 % damage malus when the target is in the dark**: after dusk and before dawn (19:00–05:00; the sun sets 18–19 and rises 05–06) with no lighting within 10 m of the target. **G5 takes no malus** and fights at full damage at night. Lighting near the target (a campfire, a lit kiln, furnace or kitchen, later the Lighting good) lifts the malus for everyone, so lighting the perimeter is the cheap answer and G5 the expensive one. Implemented in `scripts/combat_system.gd` from `data/catalog/combat.json` ("darkness").

**Two ways to make G2 (owner, 22 December 2026).** The Armoury G2 makes it from Wood, Steel, Lead and Munitions G1, with no weapon to start from. It can also refit a Broken Ranged Weapon.

**Broken Ranged Weapons** is a separate good: what ruins and defeated raiders yield. It is repaired into Ranged Weapons (Tool G2+, Moving Parts, Steel) rather than being a rung of the ladder.

*G5 is the night-fighting tier, which is why Optics gates it rather than metallurgy.*

### Munitions
G1 Ball and shot — Lead + Explosive G1 · *Casting mould*
G2 Cartridge — Conductive Alloy G2 (brass case) + Lead core + Explosive G2 + primer (Mineral Salts) · *Press, Drawing & Extrusion G2*
G3 Jacketed and steel-core — + Durable Alloy G2, smokeless propellant (Explosive G3) · *Press G3*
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
G1 Technical — pickup with a mounted weapon · *Pickup Truck G1-2, Ranged Weapons G3*
G2 Armoured car — *Armour G2, Engine G3, Frame G2, Moving Parts G2*
G3 Tank — *Armour G3, Engine G4, Hydraulic G3, Large Munitions G2, Moving Parts G3*
G4 Modern AFV — composite armour, autoloader, sensors · *+ Chips G3, Optics G3, Electrical Components G4*

### Flying Vehicles
G1 Balloon and airship — *Fabric G3, Hydrogen or hot air, Frame G1.* Observation and light transport
G2 Propeller aircraft — *Lightweight Alloy G2, Engine G4, Fabric G3, Moving Parts G3*
G3 Jet — *Lightweight Alloy G4, High-Temp Alloy G3-4, turbofan, Chips G3*

*Not exclusively military: G1 is reconnaissance and mapping, G2 is transport and crop-dusting, G3 is long-range logistics.*

### Drones

- **G1 (Salvaged)**. Recover a damaged survey drone from a ruined survey office or farm depot. Repair it with a battery and Integrated Electronics G1+ in a Workshop under the same attachment or Mechanic rule as robots.
- **G2 (Reconnaissance)**. Assemble a new drone from a battery, Optics G2+, a frame, Lightweight Alloy G2+ and Integrated Electronics G2+.
- **G3 (Armed and autonomous)**. The fleet depot refits one available G2 drone with a reusable licence and advanced control research. Reserve the donor during the job, replace it on completion and release it unchanged on cancellation.

### Optics
Install G1 optics in the workshop tools room and survey bench, G2 in the precision room, G3 for laser metrology and CNC alignment, and G4 on the shared Chips G2 (Integrated circuit) and G3 (Leading edge) lithography line. They remain fitted between batches. Each Ranged Weapon G3–G5 and Military Vehicle G2–G4 takes its own set of optics, starting at G1 and stepping up to G3. Integrated Electronics G2 (Basic controller) accepts Chips G1+ (Discrete and mature node).

| G | What it is | Also used by |
|---|---|---|
| G1 | Ground glass — lens, telescope, magnifier · *Glass G2, grinding, Tool G4* | Medical Equipment G2 (microscope), surveying |
| G2 | Coated optics — binoculars, scope, camera lens · *Glass G3, Vacuum Pump (coating)* | Photography, projection |
| G3 | Precision — night vision, thermal, laser rangefinder · *Vacuum Pump, Chips G2, Germanium (IR), rare earths* | Astronomy, industrial inspection |
| G4 | Lithographic — fused silica, EUV mirrors · *High-purity quartz, ULE glass, Molybdenum* | **Chips G2 (Integrated circuit) and G3 (Leading edge) depend on this** |

*Optics G4 is where the weapons branch and the semiconductor branch meet: the same lens-grinding capability that makes a rangefinder eventually makes a stepper.*

### Communications Equipment

Capabilities are cumulative. Each equipped unit or fitted watchtower gets the sight multiplier once. One crew member carrying a kit provides the mission link for that crew. A watchtower installation affects only the tower. Kits remain reusable.

| Best carried kit | Carrier sight range | Other main-map regions | Off-map expedition minimaps |
|---|---|---|---|
| None | 1× | Departure orders only | Locked |
| G1 (Field radio) | 2× | Departure orders only | Locked |
| G2 (Field computer) | 2× | Live view, reports and control | Locked |
| G3 (Rugged laptop) | 2× | Live view, reports and control | Live observation, departure orders only |
| G4 (Long-distance terminal) | 2× | Live view, reports and control | Live control, including new orders and recall |

Before G2, a crew can leave for another region with orders but provides no live reports or view. The player waits for its return. A G3 expedition can be watched from departure but cannot be redirected or recalled. G4 adds both actions.

Each kit uses an aluminium chassis, batteries, plastics and Integrated Electronics at the corresponding grade. G4 terminals share a server at the local network hub.

[Electronic enclosures](https://www.covestro.com/en/applications/cases-for-consumer-electronics), [keycaps](https://www.razer.com/gb-en/gaming-keyboards-accessories/razer-pbt-keycap-upgrade-set) and [epoxy encapsulation](https://next.henkel-adhesives.com/us/en/products/compounds-for-electronics/central-pdp.html/loctite-stycast-eo-1058/68676IB.html) inform the materials. The part counts are game abstractions.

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
- All Explosive grades have local Armoury orders and finite salvage routes.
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
