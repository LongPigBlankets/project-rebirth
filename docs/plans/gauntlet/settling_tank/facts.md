# Settling Tank: what the game has today

Worked out from the catalogue on 27 December 2026. Offsets are tiles of 2 m from the north-west corner: (east, south).

| Id | Tech Level | Plot | Height | Openings |
|---|---|---|---|---|
| settling_tank_g1 | 2 | 16 x 16 m | 3.596 | feed_in in liquid at (0, 3) west h 0.65; clear_out out liquid at (7, 3) east h 0.65; sludge_out out liquid at (4, 7) south h 0.65 |
| settling_tank_g2 | 4 | 26 x 20 m | 5.127 | feed_in in liquid at (0, 4) west h 0.65; clear_out out liquid at (12, 4) east h 0.65; sludge_out out liquid at (6, 9) south h 0.65 |

## Recipes, a batch

| Order | Grades | Takes | Makes | Works together with |
|---|---|---|---|---|
| Dirt · Screen and wash spoil (Screen and wash spoil) | g1, g2 | 10 spoil, 3 water, 0.01 electricity | 6 dirt, 2 sand, 3 wastewater | - |
| Sand G2 · Wash and screen (Wash and screen) | g1, g2 | 5 sand, 2 water | 4 sand G2, 1 spoil | - |
| Water · Clarify and polish (Clarify and polish) | g1, g2 | 4 black water, 1 filter media, 0.01 electricity | 3 water, 1 spoil | - |
| Water · Recover coal fines (Recover coal fines) | g1, g2 | 4 black water, 1 filter media G2, 0.01 electricity | 3 water, 0.25 fuel coal, 0.75 spoil | - |
| Water · Settle and filter (Settle and filter) | g1, g2 | 10 wastewater, 1 filter media, 0.01 electricity | 7 water, 3 sludge | - |
| Diesel G2 · Recover stale fuel (Recover stale fuel) | g1, g2 | 20 diesel, 2 filter media | 16 diesel G2, 4 oil waste | - |
| Alkali G2 · Chemical plant (Chemical plant) | second machine: g1, g2 | 1 industrial salt, 1 limestone | 1 alkali G2 | mixer → settling_tank (by mix_out into feed_in) → granulator (by clear_out into slurry_in) |
| Alkali G3 · Chemical plant (Chemical plant) | second machine: g1, g2 | 1 industrial salt, 1 water, 1 electricity | 1 alkali G3 | electrolyser → settling_tank (by liquor_out into feed_in) |
| Alkali G3 · Press bauxite residue (Press bauxite residue) | second machine: g1, g2 | 4 red mud, 1 electricity | 1 alkali G3 | liquid_filter → settling_tank (by filtrate_out into feed_in) |
| Thermoset Plastics G4 · Polymer plant (Polymer plant) | second machine: g1, g2 | 1 aromatics, 1 chlorine | 1 thermoset plastic G4 | mixer → liquid_reactor (by mix_out into process_in) → settling_tank (by liquor_out into feed_in) |
| Thermoplastics G3 · Polycarbonate line (Polycarbonate line) | second machine: g1, g2 | 1 phosgene, 1 aromatics, 1 electricity | 1 thermoplastic G3 | liquid_reactor → contactor (by vapour_out into gas_in) → settling_tank (by liquor_out into feed_in) |

The pictures of the old models: `res://assets/buildings/settling_tank/settling_tank_g1.glb`, `res://assets/buildings/settling_tank/settling_tank_g2.glb`
