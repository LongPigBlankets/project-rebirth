# Granulator: what the game has today

Worked out from the catalogue on 27 December 2026. Offsets are tiles of 2 m from the north-west corner: (east, south).

| Id | Tech Level | Plot | Height | Openings |
|---|---|---|---|---|
| granulator_g1 | 4 | 16 x 16 m | 7.339 | slurry_in in liquid at (0, 3) west h 0.65; powder_out out bulk at (7, 3) east h 0.8 |
| granulator_g2 | 6 | 26 x 20 m | 7.339 | slurry_in in liquid at (0, 4) west h 0.65; powder_out out bulk at (12, 4) east h 0.8 |

## Recipes, a batch

| Order | Grades | Takes | Makes | Works together with |
|---|---|---|---|---|
| Industrial Salt · Evaporate salt from brine (Evaporate salt from brine) | g1, g2 | 1 brine, 1 heat | 1 industrial salt | - |
| Lithium Salt G1 · Concentrate lithium brine (Concentrate lithium brine) | g1, g2 | 1 brine, 0.01 electricity | 1 lithium salt | - |
| Alkali G2 · Chemical plant (Chemical plant) | second machine: g1, g2 | 1 industrial salt, 1 limestone | 1 alkali G2 | mixer → settling_tank (by mix_out into feed_in) → granulator (by clear_out into slurry_in) |
| Alkali G4 · Chemical plant (Chemical plant) | second machine: g1, g2 | 1 alkali G3, 1 electricity | 1 alkali G4 | process_column → granulator (by fraction_out into slurry_in) |
| Fertiliser G2 · Compound mineral fertiliser (Compound mineral fertiliser) | g1, g2 | 1 ammonia, 1 mineral salts G2, 1 acid | 1 fertiliser G2, 1 toxic sludge | granulator → mixer (by slurry_in into mix_out) |
| Fertiliser G2 · Ammonium sulfate fertiliser (Ammonium sulfate fertiliser) | g1, g2 | 1 ammonia liquor, 1 acid, 1 filter media G2, 1 steam | 1 fertiliser G2, 1 toxic sludge | granulator → mixer (by slurry_in into mix_out) |
| Fertiliser G2 · Compound fertiliser from liquor (Compound fertiliser from liquor) | g1, g2 | 1 ammonia liquor, 1 mineral salts G2, 1 acid, 1 filter media G2, 1 steam | 1 fertiliser G2, 1 toxic sludge | granulator → mixer (by slurry_in into mix_out) |
| Fertiliser G3 · Controlled-release fertiliser (Controlled-release fertiliser) | g1, g2 | 1 fertiliser G2, 1 sulfur, 1 electricity, 1 mineral salts G3 | 1 fertiliser G3 | granulator → mixer (by slurry_in into mix_out) |
| Thermoset Plastics G1 · Sort and reclaim · 50 / 50 (Sort and reclaim · 50 / 50) | second machine: g1, g2 | 2 salvaged plastic | 1 thermoset plastic, 1 thermoplastic | waste → granulator (by filler_out into slurry_in) → drawing_extrusion (by stock_out into stock_in) |
| Thermoset Plastics G2 · Polymer plant (Polymer plant) | second machine: g1, g2 | 1 ammonia, 1 formaldehyde | 1 thermoset plastic G2 | mixer → liquid_reactor (by mix_out into process_in) → granulator (by liquor_out into slurry_in) |
| Thermoplastics G1 · Polymer plant (Polymer plant) | second machine: g1, g2 | 1 olefins, 1 chlorine | 1 thermoplastic | liquid_reactor → granulator (by liquor_out into slurry_in) |
| Thermoplastics G2 · Polyolefin line (Polyolefin line) | second machine: g1, g2 | 1 olefins G2 | 1 thermoplastic G2 | gas_reactor → drawing_extrusion (by product_out into process_in) → granulator (by melt_out into slurry_in) |
| Thermoplastics G3 · Polymer plant (Polymer plant) | second machine: g1, g2 | 1 olefins G3, 1 aromatics | 1 thermoplastic G3 | liquid_reactor → condenser (by vapour_out into gas_in) → granulator (by liquor_out into slurry_in) |

The pictures of the old models: `res://assets/buildings/granulator/granulator_g1.glb`, `res://assets/buildings/granulator/granulator_g2.glb`
