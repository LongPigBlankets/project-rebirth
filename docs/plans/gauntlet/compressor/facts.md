# Compressor: what the game has today

Worked out from the catalogue on 27 December 2026. Offsets are tiles of 2 m from the north-west corner: (east, south).

| Id | Tech Level | Plot | Height | Openings |
|---|---|---|---|---|
| compressor_g1 | 2 | 12 x 18 m | 9.7 | mechanical_in in mechanical at (0, 5) west h 1.05; air_out out air at (5, 7) east h 1.05 |
| compressor_g2 | 3 | 8 x 6 m | 5.1 | electricity_in in electricity at (0, 1) west h 1.05; air_out out air at (3, 1) east h 1.05; coolant_in in liquid at (2, 2) south h 0.65 |
| compressor_g3 | 4 | 8 x 6 m | 5.6 | electricity_in in electricity at (0, 1) west h 1.05; air_out out air at (3, 1) east h 1.05; coolant_in in liquid at (2, 2) south h 0.65 |
| compressor_g4 | 5 | 8 x 6 m | 5.6 | electricity_in in electricity at (0, 1) west h 1.05; air_out out air at (3, 1) east h 1.05; coolant_in in liquid at (2, 2) south h 0.65 |

## Recipes, a batch

| Order | Grades | Takes | Makes | Works together with |
|---|---|---|---|---|
| Methanol · CO₂ hydrogenation (CO₂ hydrogenation) | second machine: g1, g2, g3, g4 | 11 carbon dioxide, 1.5 hydrogen, 0.01 electricity | 10 methanol, 4.5 water | gas_reactor → compressor (by touch into its side) |
| Ammonia · Ammonia synthesis (Ammonia synthesis) | second machine: g1, g2, g3, g4 | 1 nitrogen, 1 hydrogen | 1 ammonia | gas_reactor → compressor (by touch into its side) |
| Methanol · Methanol synthesis (Methanol synthesis) | second machine: g1, g2, g3, g4 | 5 fuel gas G2, 0.01 electricity | 5 methanol | gas_reactor → compressor (by touch into its side) |
| Air Gas G1 · Compress and dry (Compress and dry) | g1, g2, g3, g4 | 1 mechanical power | 1 air gas | - |
| Air Gas G1 · Electric compressor (Electric compressor) | g1, g2, g3, g4 | 0.01 electricity | 1 air gas | - |
| Supercritical CO₂ · CO₂ compressor and heater (CO₂ compressor and heater) | g3, g4 | 1 carbon dioxide, 1 heat G2 | 1 supercritical co2 | - |

The pictures of the old models: `res://assets/buildings/steelworks/salvage/compressor_beam.glb`, `res://assets/buildings/reviewed/compressor_g2.glb`, `res://assets/buildings/reviewed/compressor_g3.glb`, `res://assets/buildings/reviewed/compressor_g4.glb`
