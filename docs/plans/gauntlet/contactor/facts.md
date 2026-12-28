# Contactor: what the game has today

Worked out from the catalogue on 27 December 2026. Offsets are tiles of 2 m from the north-west corner: (east, south).

| Id | Tech Level | Plot | Height | Openings |
|---|---|---|---|---|
| contactor_g1 | 2 | 6 x 6 m | 7.1 | gas_in in gas at (0, 1) west h 0.45; gas_out out gas at (2, 1) east h 0.45; media_in in liquid at (1, 2) south h 0.65; spent_out out liquid at (0, 0) north h 0.65; liquor_out out liquid at (2, 2) east h 0.65 |
| contactor_g2 | 3 | 6 x 6 m | 8.7 | gas_in in gas at (0, 1) west h 0.45; gas_out out gas at (2, 1) east h 0.45; media_in in liquid at (1, 2) south h 0.65; spent_out out liquid at (0, 0) north h 0.65; liquor_out out liquid at (2, 2) east h 0.65 |
| contactor_g3 | 4 | 6 x 6 m | 10.5 | gas_in in gas at (0, 1) west h 0.45; gas_out out gas at (2, 1) east h 0.45; media_in in liquid at (1, 2) south h 0.65; spent_out out liquid at (0, 0) north h 0.65; heat_in in heat at (1, 0) north h 1.05; liquor_out out liquid at (2, 2) east h 0.65 |
| contactor_g4 | 5 | 6 x 6 m | 11.9 | gas_in in gas at (0, 1) west h 0.45; gas_out out gas at (2, 1) east h 0.45; media_in in liquid at (1, 2) south h 0.65; spent_out out liquid at (0, 0) north h 0.65; heat_in in heat at (1, 0) north h 1.05; liquor_out out liquid at (2, 2) east h 0.65 |

## Recipes, a batch

| Order | Grades | Takes | Makes | Works together with |
|---|---|---|---|---|
| Carbon Dioxide · Filter and scrub (Filter and scrub) | g1, g2, g3, g4 | 1 polluted exhaust, 1 filter media G2, 1 amine, 1 steam | 1 carbon dioxide, 1 water | - |
| Water · Strip sour water and recover sulfur (Strip sour water and recover sulfur) | g2, g3, g4 | 1 sour water, 1 steam, 0.01 electricity, 1 filter media G2 | 1 water, 1 sulfur, 1 ammonia, 1 toxic sludge | - |
| Coal Gas G1 · Retort / scrubber (Retort / scrubber) | g1, g2, g3, g4 | 1 coal G2, 1 heat | 1 coal gas | - |
| Coal Gas G2 · Retort / scrubber (Retort / scrubber) | g2, g3, g4 | 1 coal gas, 1 water | 1 coal gas G2 | - |
| Coal Gas G3 · Retort / scrubber (Retort / scrubber) | g3, g4 | 1 coal gas G2, 1 filter media G2 | 1 coal gas G3 | - |
| Fuel Gas G3 · Gas plant (Gas plant) | g1, g2, g3, g4 | 1 fuel gas G2, 1 filter media G2 | 1 fuel gas G3 | - |
| Fuel Gas G3 · Sour gas treatment (Sour gas treatment) | g1, g2, g3, g4 | 1 fuel gas G2, 1 amine, 1 steam | 1 fuel gas G3, 1 carbon dioxide, 1 sulfur | - |
| Carbon Monoxide · Partial oxidation · advanced gasifier (Partial oxidation · advanced gasifier) | g1, g2, g3, g4 | 1 carbon, 1 oxygen | 1 carbon monoxide | - |
| Phosgene · Chemical plant (Chemical plant) | second machine: g1, g2, g3, g4 | 1 carbon monoxide, 1 chlorine, 0.01 electricity | 1 phosgene | gas_reactor → contactor (by product_out into gas_in) |
| Formaldehyde · Chemical plant (Chemical plant) | second machine: g1, g2, g3, g4 | 1 methanol, 1 oxygen | 1 formaldehyde | gas_reactor → heat_exchanger (by product_out into gas_in) → contactor (by gas_out into gas_in) |
| Acid G1 · Contact process (Contact process) | second machine: g1, g2, g3, g4 | 1 sulfur, 1 water, 1 oxygen | 1 acid | gas_reactor → heat_exchanger (by product_out into gas_in) → contactor (by gas_out into gas_in) |
| Acid G2 · Acid works (Acid works) | second machine: g1, g2, g3, g4 | 1 hydrogen, 1 chlorine, 1 water | 1 acid G2 | gas_reactor → contactor (by product_out into gas_in) |
| Acid G2 · Recover hydrochloric acid from mineral chlorides (Recover hydrochloric acid from mineral chlorides) | second machine: g1, g2, g3, g4 | 1 mineral salts G2, 1 acid, 1 heat, 1 water | 1 acid G2, 1 toxic sludge | flow_heater → contactor (by gas_out into gas_in) |
| Thermoplastics G3 · Polycarbonate line (Polycarbonate line) | second machine: g1, g2, g3, g4 | 1 phosgene, 1 aromatics, 1 electricity | 1 thermoplastic G3 | liquid_reactor → contactor (by vapour_out into gas_in) → settling_tank (by liquor_out into feed_in) |
| Thermoplastics G4 · Specialist polymer line (Specialist polymer line) | second machine: g1, g2, g3, g4 | 1 thermoplastic G3, 1 fluorine, 1 electricity | 1 thermoplastic G4 | liquid_reactor → contactor (by vapour_out into gas_in) |
| Semiconductor Gases · Purification (Purification) | g1, g2, g3, g4 | 1 air gas G3, 1 filter media G4 | 1 semiconductor gases | - |

The pictures of the old models: `res://assets/buildings/reviewed/contactor_g1.glb`, `res://assets/buildings/reviewed/contactor_g2.glb`, `res://assets/buildings/reviewed/contactor_g3.glb`, `res://assets/buildings/reviewed/contactor_g4.glb`
