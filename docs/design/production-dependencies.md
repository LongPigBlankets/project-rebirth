# Production dependency review

The audit starts with the camp supplies, gathering, potential seeded cache goods and the G1 construction kit. It then adds the contents of the valley and neighbourhood ruins, wrecks, the substation lorry and map caches. Recovery orders still require their host and inputs. Each pass checks construction grades, equipment loans, recipe inputs, catalyst retention and one-time installations. Higher grades satisfy minimums within the specified grade range.

This is a best-case test of availability. It ignores quantities, walking access, ruin damage, power throughput and research timing. Each loop shows one possible route. Brackets show the accepted grades when the example uses one of several options. A good can have more than one blocked production path. The [full audit](production-dependencies.csv) lists the alternatives and all affected orders.

Build and recipe tooltips flag these paths. The warnings are static catalogue notes. They never disable an order or change its costs.

| Result | Affected entries |
|---|---|
| Blocked before map salvage | 84 buildings · 421 goods grades · 681 recipes |
| Still blocked with salvage | 71 buildings · 373 goods grades · 627 recipes |
| On a circular path | 32 buildings · 228 goods grades · 319 recipes |
| Blocked downstream | 39 buildings · 145 goods grades · 308 recipes |

## What existing salvage can supply

- **Roof Tiles G1 (Wood shingles)** — Ruined bungalow #1 (5), Ruined bungalow #40 (5), Ruined bungalow #44 (5)
- **Moving Parts G1 (Wood, fired clay or cast metal)** — u-shaped assembly works #14 (1380), u-shaped assembly works #34 (1380), oil refinery #15 (950)
- **Hydraulic Equipment G1 (Salvaged)** — u-shaped assembly works #14 (70), u-shaped assembly works #34 (70), l-shaped foundry #13 (16)
- **Wire G1 (Basic wire)** — u-shaped assembly works #14 (3000), u-shaped assembly works #34 (3000), oil refinery #15 (1500)
- **Tool G1 (Hand tool)** — u-shaped assembly works #14 (100), u-shaped assembly works #34 (100), machine shop #10 (60)
- **Motor G1 (Salvaged)** — u-shaped assembly works #14 (152), u-shaped assembly works #34 (152), oil refinery #15 (40)

With those potential sources, the following buildings have a route to all their requirements.

- Additive Works G1 · Press and sinter
- Additive Works G2 · Wire-arc deposition
- Additive Works G3 · Laser powder-bed fusion
- Cleanroom G1 · Filtered room
- Electrolyser G1 · Early cell bank
- Electrolyser G2 · Industrial paired cell bank
- Heat Battery G1 · Crushed-rock bin
- Mechanical transmission G2 · Shaft drive
- Retort G1
- Surface Treatment G2 · Plating
- Surface Treatment G3 · Anodising
- Transformer G1 · 100–400 kV
- Transformer G2 · 400–800 kV

## Hypothetical salvage for review

Each row independently treats one more grade as available in sufficient quantity and repeats the same test. The totals overlap. No new salvage is placed in the game.

| Additional grade | More building types | More recipes | Example buildings |
|---|---:|---:|---|
| Piping G4 (High-Temperature Alloy G2+) | 16 | 91 | Community Clinic G2, Condenser, Condenser G2 · Electric condenser |
| Construction Equipment G3 (Tower crane, hoist, concrete pump) | 14 | 33 | Armoury G3, Armoury G4, Automated Surveillance Tower G4 |
| Hydraulic Equipment G3 (High pressure) | 8 | 73 | Concentrate Beneficiation G1, Concentrate Beneficiation G2, Concentrate Beneficiation G3 |
| Construction Equipment G2 (Excavator, loader, mixer, dump truck) | 8 | 31 | Armoury G3, Burner G3, Dry Storage G3 · Industrial dry storage |
| Hydraulic Equipment G2 (Low pressure) | 3 | 7 | Ore Sorter G1, Ore Sorter G2, Ore Sorter G3 |
| Tool G5 (Machine tool) | 1 | 0 | Precision Casting Mould |
| Computers · Servers G3 (Rack server) | 0 | 1 | — |
| Industrial Robots G1 (Salvaged) | 0 | 0 | — |

## Construction loops after salvage

Each row follows an unmet requirement back to the same building. No salvage, grade or host edits are applied by this audit.

| Building | Example path |
|---|---|
| Additive Works G4 · Electron beam and powder recovery | Construction Equipment G3 (Tower crane, hoist, concrete pump) [accepts G3–G4] → Construction Equipment G3 · Assembly → Moving Parts G4 (Superalloy, single-crystal, magnetic bearings) [accepts G3–G4] → Moving Parts G4 · Refit previous grade → Additive Works G4 · Electron beam and powder recovery |
| Assembly G3 · Production line | Construction Equipment G3 (Tower crane, hoist, concrete pump) [accepts G2–G4] → Construction Equipment G3 · Assembly → Assembly G3 · Production line |
| Assembly G4 · Clean / precision | Computers · Servers G3 (Rack server) [accepts G3–G4] → Computers · Servers G3 · Server assembly → Assembly G4 · Clean / precision |
| Burner G3 | Construction Equipment G2 (Excavator, loader, mixer, dump truck) [accepts G2–G4] → Construction Equipment G2 · Assembly → Durable Alloy G4 (Diamond or coated composite) [accepts G3–G4] → Durable Alloy G4 · Diamond facing → Diamond G2 (Selected crystals) [accepts G2–G3] → Diamond G2 · HPHT · controlled crystal growth → Heat G3 (High heat) [accepts G3–G4] → Heat G3 · Oxy-fuel furnace · gas → Burner G3 |
| Burner G4 | Construction Equipment G3 (Tower crane, hoist, concrete pump) [accepts G3–G4] → Construction Equipment G3 · Assembly → Durable Alloy G4 (Diamond or coated composite) [accepts G3–G4] → Durable Alloy G4 · Diamond facing → Diamond G2 (Selected crystals) [accepts G2–G3] → Diamond G2 · HPHT · controlled crystal growth → Heat G3 (High heat) [accepts G3–G4] → Heat G3 · Oxy-fuel furnace · gas → Burner G4 |
| Cleanroom G3 · ULPA, airlocks and gowning | Construction Equipment G3 (Tower crane, hoist, concrete pump) [accepts G2–G4] → Construction Equipment G3 · Assembly → Integrated Electronics G3 (Embedded controller) [accepts G2–G4] → Integrated Electronics G3 · Populate and test → Cleanroom G3 · ULPA, airlocks and gowning |
| Cleanroom G4 · Vibration-isolated fab | Computers · Servers G3 (Rack server) [accepts G3–G4] → Computers · Servers G3 · Server assembly → Cleanroom G4 · Vibration-isolated fab |
| Concentrate Beneficiation G1 | Hydraulic Equipment G3 (High pressure) [accepts G3–G4] → Hydraulic Equipment G3 · Refit previous grade → Flexible Alloy G4 (Shape memory or precision spring) [accepts G2–G4] → Flexible Alloy G4 · Precision spring → Molybdenum G1 → Molybdenum · Refinery → Molybdenum Ore G1 → Molybdenum Ore · Beneficiation → Concentrate Beneficiation G1 |
| Concentrate Beneficiation G2 | Hydraulic Equipment G3 (High pressure) [accepts G3–G4] → Hydraulic Equipment G3 · Refit previous grade → Flexible Alloy G4 (Shape memory or precision spring) [accepts G2–G4] → Flexible Alloy G4 · Precision spring → Molybdenum G1 → Molybdenum · Refinery → Molybdenum Ore G1 → Molybdenum Ore · Beneficiation → Concentrate Beneficiation G2 |
| Concentrate Beneficiation G3 | Hydraulic Equipment G3 (High pressure) [accepts G3–G4] → Hydraulic Equipment G3 · Refit previous grade → Flexible Alloy G4 (Shape memory or precision spring) [accepts G2–G4] → Flexible Alloy G4 · Precision spring → Molybdenum G1 → Molybdenum · Refinery → Molybdenum Ore G1 → Molybdenum Ore · Beneficiation → Concentrate Beneficiation G3 |
| Condenser | Piping G3 (Copper G3+) [accepts G3–G4] → Piping G3 · Copper pipe → Drawing & Extrusion G3 · Automated extrusion line → Construction Equipment G2 (Excavator, loader, mixer, dump truck) [accepts G2–G4] → Construction Equipment G2 · Assembly → Tyre G1 → Tyre · Textile cord tyre → Sulfur G1 → Water · Strip sour water and recover sulfur → Sour Water G1 → Ammonia · Recover ammonia from retort liquor → Ammonia Liquor G1 → Ammonia Liquor · Retort condensate → Condenser |
| Condenser G2 · Electric condenser | Piping G3 (Copper G3+) [accepts G3–G4] → Piping G3 · Copper pipe → Drawing & Extrusion G3 · Automated extrusion line → Construction Equipment G2 (Excavator, loader, mixer, dump truck) [accepts G2–G4] → Construction Equipment G2 · Assembly → Tyre G1 → Tyre · Textile cord tyre → Sulfur G1 → Water · Strip sour water and recover sulfur → Sour Water G1 → Ammonia · Recover ammonia from retort liquor → Ammonia Liquor G1 → Ammonia Liquor · Retort condensate → Condenser G2 · Electric condenser |
| Condenser G3 · Cryogenic condenser | Piping G3 (Copper G3+) [accepts G3–G4] → Piping G3 · Copper pipe → Drawing & Extrusion G3 · Automated extrusion line → Construction Equipment G2 (Excavator, loader, mixer, dump truck) [accepts G2–G4] → Construction Equipment G2 · Assembly → Tyre G1 → Tyre · Textile cord tyre → Sulfur G1 → Water · Strip sour water and recover sulfur → Sour Water G1 → Ammonia · Recover ammonia from retort liquor → Ammonia Liquor G1 → Ammonia Liquor · Retort condensate → Condenser G3 · Cryogenic condenser |
| Drawing & Extrusion G3 · Automated extrusion line | Hydraulic Equipment G2 (Low pressure) [accepts G2–G4] → Hydraulic Equipment G2 · Assembly → Piping G3 (Copper G3+) [accepts G2–G4] → Piping G3 · Copper pipe → Drawing & Extrusion G3 · Automated extrusion line |
| Furnace G2 · Hot-blast furnace | Piping G3 (Copper G3+) [accepts G2–G4] → Piping G3 · Copper pipe → Drawing & Extrusion G3 · Automated extrusion line → Construction Equipment G2 (Excavator, loader, mixer, dump truck) [accepts G2–G4] → Construction Equipment G2 · Assembly → Flexible Alloy G2 (Spring copper) [accepts G2–G4] → Flexible Alloy G2 · Copper–nickel → Copper G2 (Remelted copper) [accepts G2–G4] → Cool Copper G2 → Hot Cast Copper G2 (Remelted copper) → Cast Copper G2 → Molten Copper G2 (Remelted copper) → Molten Copper G2 · Refine and recast → Furnace G2 · Hot-blast furnace |
| Furnace G3 · Twin electric arc furnace | High-Temperature Alloy G3 (Nickel superalloy) [accepts G2–G4] → Cool High-Temperature Alloy G3 → Hot Cast High-Temperature Alloy G3 (Nickel superalloy) → Cast High-Temperature Alloy G3 → Molten High-Temperature Alloy G3 (Nickel superalloy) → Molten High-Temperature Alloy G3 · Selected remelt → Furnace G3 · Twin electric arc furnace |
| Joining G4 · Vacuum brazing | Computers · Servers G4 (Compute cluster) [accepts G3–G4] → Computers · Servers G4 · Server assembly → Frame G4 (Reinforced composite) [accepts G3–G4] → Frame G4 · Composite frame → Joining G4 · Vacuum brazing |
| Machine Tool G4 · CNC and EDM cell | Computers · Servers G4 (Compute cluster) [accepts G3–G4] → Computers · Servers G4 · Server assembly → Fastener G3 (High-tensile alloy steel, plated) [accepts G3–G4] → Fastener G3 · Press / machine tool → Machine Tool G4 · CNC and EDM cell |
| Machine tools G3 · Precision grinder | Hydraulic Equipment G4 (Servo) [accepts G2–G4] → Hydraulic Equipment G4 · Refit previous grade → Fastener G3 (High-tensile alloy steel, plated) [accepts G3–G4] → Fastener G3 · Press / machine tool → Machine tools G3 · Precision grinder |
| Ore Sorter G1 | Hydraulic Equipment G2 (Low pressure) [accepts G2–G4] → Hydraulic Equipment G2 · Assembly → Flexible Alloy G2 (Spring copper) [accepts G2–G4] → Flexible Alloy G2 · Copper–nickel → Copper G3 (Electrolytic) [accepts G2–G4] → Cool Copper G3 → Hot Cast Copper G3 (Electrolytic) → Cast Copper G3 → Molten Copper G3 (Electrolytic) → Molten Copper G3 · Electrorefine remelted stock → Acid G2 (Sulfuric) → Acid G2 · Contact process → Vanadium Catalyst G1 → Vanadium Catalyst · Make vanadium catalyst → Vanadium G1 → Waste Metal · Recover trace vanadium → Ore Sorter G1 |
| Ore Sorter G2 | Hydraulic Equipment G2 (Low pressure) [accepts G2–G4] → Hydraulic Equipment G2 · Assembly → Flexible Alloy G2 (Spring copper) [accepts G2–G4] → Flexible Alloy G2 · Copper–nickel → Copper G3 (Electrolytic) [accepts G2–G4] → Cool Copper G3 → Hot Cast Copper G3 (Electrolytic) → Cast Copper G3 → Molten Copper G3 (Electrolytic) → Molten Copper G3 · Electrorefine remelted stock → Acid G2 (Sulfuric) → Acid G2 · Contact process → Vanadium Catalyst G1 → Vanadium Catalyst · Make vanadium catalyst → Vanadium G1 → Waste Metal · Recover trace vanadium → Ore Sorter G2 |
| Ore Sorter G3 | Hydraulic Equipment G2 (Low pressure) [accepts G2–G4] → Hydraulic Equipment G2 · Assembly → Flexible Alloy G2 (Spring copper) [accepts G2–G4] → Flexible Alloy G2 · Copper–nickel → Copper G3 (Electrolytic) [accepts G2–G4] → Cool Copper G3 → Hot Cast Copper G3 (Electrolytic) → Cast Copper G3 → Molten Copper G3 (Electrolytic) → Molten Copper G3 · Electrorefine remelted stock → Acid G2 (Sulfuric) → Acid G2 · Contact process → Vanadium Catalyst G1 → Vanadium Catalyst · Make vanadium catalyst → Vanadium G1 → Waste Metal · Recover trace vanadium → Ore Sorter G3 |
| Press G3 · Hydraulic forging press | Hydraulic Equipment G4 (Servo) [accepts G3–G4] → Hydraulic Equipment G4 · Refit previous grade → Fastener G3 (High-tensile alloy steel, plated) [accepts G3–G4] → Fastener G3 · Press / machine tool → Press G3 · Hydraulic forging press |
| Press G4 · Hot isostatic press | Computers · Servers G4 (Compute cluster) [accepts G3–G4] → Computers · Servers G4 · Server assembly → Fastener G3 (High-tensile alloy steel, plated) [accepts G3–G4] → Fastener G3 · Press / machine tool → Press G4 · Hot isostatic press |
| Process Column G1 | Piping G2 (Steel or lead with polymer fittings) [accepts G2–G4] → Piping G2 · Lead pipe · industrial use → Thermoplastics G3 (Acetal, polycarbonate, nylon, ABS) [accepts G2–G4] → Thermoplastics G3 · Polycarbonate line → Aromatics G1 → Aromatics · Column → Process Column G1 |
| Process Column G2 | Piping G2 (Steel or lead with polymer fittings) [accepts G2–G4] → Piping G2 · Lead pipe · industrial use → Thermoplastics G3 (Acetal, polycarbonate, nylon, ABS) [accepts G2–G4] → Thermoplastics G3 · Polycarbonate line → Aromatics G1 → Aromatics · Column → Process Column G2 |
| Process Column G3 | Piping G2 (Steel or lead with polymer fittings) [accepts G2–G4] → Piping G2 · Lead pipe · industrial use → Thermoplastics G3 (Acetal, polycarbonate, nylon, ABS) [accepts G2–G4] → Thermoplastics G3 · Polycarbonate line → Aromatics G1 → Aromatics · Column → Process Column G3 |
| Retort G3 | Piping G4 (High-Temperature Alloy G2+) → Piping G4 · Specialist pipe → Thermoplastics G3 (Acetal, polycarbonate, nylon, ABS) [accepts G3–G4] → Thermoplastics G3 · Polycarbonate line → Aromatics G1 → Tar G3 · Distil coal tar → Retort G3 |
| Rolling Mill (G3) | Construction Equipment G3 (Tower crane, hoist, concrete pump) [accepts G2–G4] → Construction Equipment G3 · Assembly → Assembly G4 · Clean / precision → Computers · Servers G4 (Compute cluster) [accepts G3–G4] → Computers · Servers G4 · Server assembly → Sheet G3 (Cold-rolled, galvanised, coated) [accepts G3–G4] → Sheet G3 · Press / rolling mill → Rolling Mill (G3) |
| Surface Treatment G4 · Coating | Computers · Servers G3 (Rack server) [accepts G3–G4] → Computers · Servers G3 · Server assembly → Cleanroom G3 · ULPA, airlocks and gowning → Optics G4 (Lithographic) → Optics G4 · Precision finishing → Surface Treatment G4 · Coating |
| Ultra High Temperature Process Chamber G3 | High-Temperature Alloy G3 (Nickel superalloy) [accepts G2–G4] → Cool High-Temperature Alloy G3 → Hot Cast High-Temperature Alloy G3 (Nickel superalloy) → Cast High-Temperature Alloy G3 → Molten High-Temperature Alloy G3 (Nickel superalloy) → Molten High-Temperature Alloy G3 · Selected remelt → Ultra High Temperature Process Chamber G3 |
| Ultra High Temperature Process Chamber G4 | Construction Equipment G3 (Tower crane, hoist, concrete pump) [accepts G3–G4] → Construction Equipment G3 · Assembly → Durable Alloy G3 (Advanced wear materials) [accepts G3–G4] → Durable Alloy G3 · Hard facing → Ultra High Temperature Process Chamber G4 |

## Other blocked buildings

| Building | Still needs |
|---|---|
| Armoury G3 | (Construction Equipment G2 (Excavator, loader, mixer, dump truck) OR Construction Equipment G3 (Tower crane, hoist, concrete pump) OR Construction Equipment G4 (Heavy lift, automated plant)) |
| Armoury G4 | (Construction Equipment G3 (Tower crane, hoist, concrete pump) OR Construction Equipment G4 (Heavy lift, automated plant)) |
| Automated Surveillance Tower G4 | (Construction Equipment G3 (Tower crane, hoist, concrete pump) OR Construction Equipment G4 (Heavy lift, automated plant)) |
| Cable-stayed bridge G4 | (Construction Equipment G4 (Heavy lift, automated plant)) |
| Community Clinic G2 | (Piping G2 (Steel or lead with polymer fittings) OR Piping G3 (Copper G3+) OR Piping G4 (High-Temperature Alloy G2+)) |
| Composite suspension bridge G3 | (Construction Equipment G3 (Tower crane, hoist, concrete pump) OR Construction Equipment G4 (Heavy lift, automated plant)) |
| Concrete Bunker G4 | (Construction Equipment G3 (Tower crane, hoist, concrete pump) OR Construction Equipment G4 (Heavy lift, automated plant)) |
| Concrete Bunker G4 + Tower | (Construction Equipment G3 (Tower crane, hoist, concrete pump) OR Construction Equipment G4 (Heavy lift, automated plant)) |
| Crusher G1 · Jaw crusher | (Hydraulic Equipment G3 (High pressure) OR Hydraulic Equipment G4 (Servo)) |
| Crusher G2 · Fine grinder | (Hydraulic Equipment G3 (High pressure) OR Hydraulic Equipment G4 (Servo)) |
| Dry Storage G3 · Industrial dry storage | (Construction Equipment G2 (Excavator, loader, mixer, dump truck) OR Construction Equipment G3 (Tower crane, hoist, concrete pump) OR Construction Equipment G4 (Heavy lift, automated plant)) |
| Dry Storage G4 · Automated high-bay warehouse | (Construction Equipment G3 (Tower crane, hoist, concrete pump) OR Construction Equipment G4 (Heavy lift, automated plant)) |
| Food Hall | (Construction Equipment G2 (Excavator, loader, mixer, dump truck) OR Construction Equipment G3 (Tower crane, hoist, concrete pump) OR Construction Equipment G4 (Heavy lift, automated plant)) |
| Frozen Storage G1 · Cold store | (Piping G3 (Copper G3+) OR Piping G4 (High-Temperature Alloy G2+)) |
| Frozen Storage G2 · Automated high-bay cold store | (Piping G3 (Copper G3+) OR Piping G4 (High-Temperature Alloy G2+)) |
| Garden G3 | (Agricultural Equipment G3 (Tractor and implements)) AND (Construction Equipment G2 (Excavator, loader, mixer, dump truck) OR Construction Equipment G3 (Tower crane, hoist, concrete pump) OR Construction Equipment G4 (Heavy lift, automated plant)) |
| Garden G4 | (Agricultural Equipment G4 (Combine and precision)) AND (Agri-Forestry Robots G1 (Salvaged) OR Agri-Forestry Robots G2 (Human-operated) OR Agri-Forestry Robots G3 (Autonomous)) AND (Construction Equipment G3 (Tower crane, hoist, concrete pump) OR Construction Equipment G4 (Heavy lift, automated plant)) |
| Gas Reactor G1 · Fixed bed | (Piping G2 (Steel or lead with polymer fittings) OR Piping G3 (Copper G3+) OR Piping G4 (High-Temperature Alloy G2+)) |
| Gas Reactor G3 · High-pressure synthesis | (Vessel G4 (Hardened and lined) OR Vessel G5 (Stainless, Monel, Inconel)) AND (Piping G4 (High-Temperature Alloy G2+)) AND (Construction Equipment G2 (Excavator, loader, mixer, dump truck) OR Construction Equipment G3 (Tower crane, hoist, concrete pump) OR Construction Equipment G4 (Heavy lift, automated plant)) |
| Gas Turbine G1 · Open-cycle industrial turbine | (Vessel G4 (Hardened and lined) OR Vessel G5 (Stainless, Monel, Inconel)) AND (High-Temperature Alloy G4 (Blade alloy)) AND (Piping G4 (High-Temperature Alloy G2+)) |
| Gas Turbine G2 · Modern heat-recovery turbine | (Vessel G5 (Stainless, Monel, Inconel)) AND (High-Temperature Alloy G4 (Blade alloy)) AND (Piping G4 (High-Temperature Alloy G2+)) |
| Gas storage G1 · Gasholder | (Piping G2 (Steel or lead with polymer fittings) OR Piping G3 (Copper G3+) OR Piping G4 (High-Temperature Alloy G2+)) |
| Gas storage G2 · Large telescopic holder | (Piping G2 (Steel or lead with polymer fittings) OR Piping G3 (Copper G3+) OR Piping G4 (High-Temperature Alloy G2+)) |
| Gas storage G3 · Industrial pressure spheres | (Piping G4 (High-Temperature Alloy G2+)) AND (Construction Equipment G2 (Excavator, loader, mixer, dump truck) OR Construction Equipment G3 (Tower crane, hoist, concrete pump) OR Construction Equipment G4 (Heavy lift, automated plant)) |
| Hot Water Pipe | (Piping G2 (Steel or lead with polymer fittings) OR Piping G3 (Copper G3+) OR Piping G4 (High-Temperature Alloy G2+)) |
| Hot Water Pipe Elbow | (Piping G2 (Steel or lead with polymer fittings) OR Piping G3 (Copper G3+) OR Piping G4 (High-Temperature Alloy G2+)) |
| Masonry Wall G3 | (Construction Equipment G2 (Excavator, loader, mixer, dump truck) OR Construction Equipment G3 (Tower crane, hoist, concrete pump) OR Construction Equipment G4 (Heavy lift, automated plant)) |
| Masonry Wall G3 + Tower | (Construction Equipment G2 (Excavator, loader, mixer, dump truck) OR Construction Equipment G3 (Tower crane, hoist, concrete pump) OR Construction Equipment G4 (Heavy lift, automated plant)) |
| Medical Centre G3 | (Piping G2 (Steel or lead with polymer fittings) OR Piping G3 (Copper G3+) OR Piping G4 (High-Temperature Alloy G2+)) AND (Construction Equipment G2 (Excavator, loader, mixer, dump truck) OR Construction Equipment G3 (Tower crane, hoist, concrete pump) OR Construction Equipment G4 (Heavy lift, automated plant)) |
| Modern Public Toilets G3 | (Piping G2 (Steel or lead with polymer fittings) OR Piping G3 (Copper G3+) OR Piping G4 (High-Temperature Alloy G2+)) AND (Construction Equipment G2 (Excavator, loader, mixer, dump truck) OR Construction Equipment G3 (Tower crane, hoist, concrete pump) OR Construction Equipment G4 (Heavy lift, automated plant)) |
| Precision Casting Mould | (Tool G5 (Machine tool) OR Tool G6 (Precision / CNC)) |
| Process Heat Recovery G1 · Buried-header heat connector | (Piping G4 (High-Temperature Alloy G2+)) AND (High-Temperature Alloy G2 (Nickel–chromium family) OR High-Temperature Alloy G3 (Nickel superalloy) OR High-Temperature Alloy G4 (Blade alloy)) |
| Process Heat Recovery G2 · Induced-draught heat main | (Piping G4 (High-Temperature Alloy G2+)) AND (High-Temperature Alloy G2 (Nickel–chromium family) OR High-Temperature Alloy G3 (Nickel superalloy) OR High-Temperature Alloy G4 (Blade alloy)) |
| Public Toilets G2 | (Piping G2 (Steel or lead with polymer fittings) OR Piping G3 (Copper G3+) OR Piping G4 (High-Temperature Alloy G2+)) |
| Reinforced Tower G3 | (Construction Equipment G2 (Excavator, loader, mixer, dump truck) OR Construction Equipment G3 (Tower crane, hoist, concrete pump) OR Construction Equipment G4 (Heavy lift, automated plant)) |
| Steel and concrete bridge G2 | (Construction Equipment G2 (Excavator, loader, mixer, dump truck) OR Construction Equipment G3 (Tower crane, hoist, concrete pump) OR Construction Equipment G4 (Heavy lift, automated plant)) |
| Supercritical Turbine | (Vessel G4 (Hardened and lined) OR Vessel G5 (Stainless, Monel, Inconel)) AND (Piping G4 (High-Temperature Alloy G2+)) AND (High-Temperature Alloy G3 (Nickel superalloy) OR High-Temperature Alloy G4 (Blade alloy)) AND (Construction Equipment G4 (Heavy lift, automated plant)) |
| Ventilation G2 · Electric fan set | (Piping G2 (Steel or lead with polymer fittings) OR Piping G3 (Copper G3+) OR Piping G4 (High-Temperature Alloy G2+)) |
| Ventilation G3 · Vacuum pump set | (Piping G2 (Steel or lead with polymer fittings) OR Piping G3 (Copper G3+) OR Piping G4 (High-Temperature Alloy G2+)) AND (Construction Equipment G2 (Excavator, loader, mixer, dump truck) OR Construction Equipment G3 (Tower crane, hoist, concrete pump) OR Construction Equipment G4 (Heavy lift, automated plant)) |
