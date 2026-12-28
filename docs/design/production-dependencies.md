# Production dependency review

The audit starts with the camp supplies, gathering, potential seeded cache goods and the G1 construction kit. It then adds the contents of the valley and neighbourhood ruins, wrecks, the substation lorry and map caches. Recovery orders still require their host and inputs. Each pass checks construction grades, equipment loans, all mandatory line stages, recipe inputs, catalyst retention and one-time installations. Higher grades satisfy minimums within the specified grade range. Goods of G2 and above can also use a building one grade lower, at half speed.

This is a best-case test of availability. It ignores quantities, walking access, ruin damage, power throughput and research timing. Each loop shows one possible route. Brackets show the accepted grades when the example uses one of several options. A good can have more than one blocked production path. The [full audit](production-dependencies.csv) lists the alternatives and all affected orders.

Build and recipe tooltips flag these paths. The warnings are static catalogue notes. They never disable an order or change its costs.

| Result | Affected entries |
|---|---|
| Blocked before map salvage | 58 buildings · 235 goods grades · 401 recipes |
| Still blocked with salvage | 0 buildings · 0 goods grades · 2 recipes |
| On a circular path | 0 buildings · 0 goods grades · 0 recipes |
| Blocked downstream | 0 buildings · 0 goods grades · 2 recipes |

## What existing salvage can supply

- **Roof Tiles G1 (Wood shingles)** — Ruined bungalow #1 (5), Ruined bungalow #40 (5), Ruined bungalow #44 (5)
- **Moving Parts G1 (Wood, fired clay or cast metal)** — u-shaped assembly works #14 (680), u-shaped assembly works #34 (680), textile mill #11 (264)
- **Hydraulic Equipment G1 (Salvaged)** — u-shaped assembly works #14 (40), u-shaped assembly works #34 (40), l-shaped foundry #13 (16)
- **Wire G1 (Basic wire)** — u-shaped assembly works #14 (3000), u-shaped assembly works #34 (3000), oil refinery #15 (1500)
- **Tool G1 (Hand tool)** — u-shaped assembly works #14 (100), u-shaped assembly works #34 (100), machine shop #10 (60)
- **Motor G1 (Salvaged)** — u-shaped assembly works #14 (112), u-shaped assembly works #34 (112), textile mill #11 (32)

With those potential sources, the following buildings have a route to all their requirements.

- Additive Works G4 · Electron beam and powder recovery
- Armoury G3
- Armoury G4
- Assembly G3 · Production line
- Assembly G4 · Clean / precision
- Automated Surveillance Tower G4
- Burner G3
- Burner G4
- Cable-stayed bridge G4
- Cleanroom G3 · ULPA, airlocks and gowning
- Cleanroom G4 · Vibration-isolated fab
- Composite suspension bridge G3
- Concentrate Beneficiation G1
- Concentrate Beneficiation G2
- Concentrate Beneficiation G3
- Concrete Bunker G4
- Concrete Bunker G4 + Tower
- Crusher G1 · Jaw crusher
- Crusher G2 · Fine grinder
- Data Centre G1
- Drawing & Extrusion G3 · Automated extrusion line
- Dry Storage G3 · Industrial dry storage
- Dry Storage G4 · Automated high-bay warehouse
- Food Hall
- Furnace G3 · Twin electric arc furnace
- Garden G3
- Garden G4
- Gas Reactor G3 · High-pressure synthesis
- Gas Turbine G1 · Open-cycle industrial turbine
- Gas Turbine G2 · Modern heat-recovery turbine
- Gas storage G3 · Industrial pressure spheres
- Joining G4 · Vacuum brazing
- Machine Tool G4 · CNC and EDM cell
- Machine tools G3 · Precision grinder
- Masonry Wall G3
- Masonry Wall G3 + Tower
- Medical Centre G3
- Modern Public Toilets G3
- O&M Centre G1
- O&M Centre G2
- O&M Centre G3
- Precision Casting Mould
- Press G3 · Hydraulic forging press
- Press G4 · Hot isostatic press
- Process Column G3
- Process Heat Recovery G1 · Buried-header heat connector
- Process Heat Recovery G2 · Induced-draught heat main
- Reinforced Tower G3
- Retort G3
- Rolling Mill (G3)
- Steel and concrete bridge G2
- Supercritical Turbine
- Surface Treatment G4 · Coating
- Ultra High Temperature Process Chamber G3
- Ultra High Temperature Process Chamber G4
- Ventilation G3 · Vacuum pump set
- Waste Treatment Plant G2
- Water Treatment Facility G2

## Construction loops after salvage

Each row follows an unmet requirement back to the same building. No salvage, grade or host edits are applied by this audit.

| Building | Example path |
|---|---|

## Other blocked buildings

| Building | Still needs |
|---|---|
