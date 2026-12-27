# Condenser: what the game has today

Worked out from the catalogue on 27 December 2026. Offsets are tiles of 2 m from the north-west corner: (east, south).

| Id | Tech Level | Plot | Height | Openings |
|---|---|---|---|---|
| condenser | None | 6 x 6 m | None | gas_in in gas at (0, 1) west h 0.45; coolant_in in liquid at (1, 2) south h 0.65 |
| condenser_g2 | 4 | 6 x 6 m | 6.8999999999999995 | gas_in in gas at (0, 1) west h 0.45; coolant_in in liquid at (1, 2) south h 0.65; gas_out out gas at (2, 1) east h 0.45; condensate_out out liquid at (0, 0) north h 0.65; electricity_in in electricity at (1, 0) north h 1.05; liquor_out out liquid at (2, 2) east h 0.65 |
| condenser_g3 | 5 | 6 x 6 m | 6.8999999999999995 | gas_in in gas at (0, 1) west h 0.45; coolant_in in liquid at (1, 2) south h 0.65; gas_out out gas at (2, 1) east h 0.45; condensate_out out liquid at (0, 0) north h 0.65; electricity_in in electricity at (1, 0) north h 1.05; liquor_out out liquid at (2, 2) east h 0.65 |

## Recipes, a batch

| Order | Grades | Takes | Makes | Works together with |
|---|---|---|---|---|
| Molten Magnesium · Reduce magnesium concentrate (Reduce magnesium concentrate) | g2, g3 | 1 magnesium ore, 1 silicon, 1 heat G2, 0.01 electricity | 1 molten magnesium, 1 slag, 1 carbon dioxide | - |
| Molten Zinc · Retort and condenser (Retort and condenser) | er, g2, g3 | 12 zinc ore, 1 heat | 6 molten zinc | - |
| Condense Retort Gas · Tar, Ammonia Liquor and Fuel Gas (Condense Retort Gas · Tar, Ammonia Liquor and Fuel Gas) | er, g2, g3 | 2 retort gas, 1 water | 1 ammonia liquor, 1 tar, 1 fuel gas | - |
| Olefins G2 · Ethane steam cracking and separation (Ethane steam cracking and separation) | second machine: g3 | 1 ethane, 1 steam, 1 heat G2, 0.02 electricity | 1 olefins G2, 1 hydrogen | flow_heater → condenser (by gas_out into gas_in) → process_column (by gas_out into gas_in) |
| Ethanol · Dissolve and ferment · Sugar (Dissolve and ferment · Sugar) | er, g2, g3 | 100 sugar, 1 water, 1 yeast, 1 steam, 0.01 electricity | 60 ethanol, 45 carbon dioxide | - |
| Ethanol · Saccharify and ferment · Rice (Saccharify and ferment · Rice) | er, g2, g3 | 100 rice, 1 water, 1 yeast, 1 steam, 0.01 electricity | 43 ethanol, 32.25 carbon dioxide, 10 agricultural waste | - |
| Ethanol · Saccharify and ferment · Grains (Saccharify and ferment · Grains) | er, g2, g3 | 100 grains, 1 water, 1 yeast, 1 steam, 0.01 electricity | 36 ethanol, 27 carbon dioxide, 20 agricultural waste | - |
| Ethanol · Saccharify and ferment · Starch Roots (Saccharify and ferment · Starch Roots) | er, g2, g3 | 100 starch roots, 1 water, 1 yeast, 1 steam, 0.01 electricity | 18 ethanol, 13.5 carbon dioxide, 3 agricultural waste | - |
| Ethanol · Extract and ferment · Sugar Beets (Extract and ferment · Sugar Beets) | er, g2, g3 | 100 sugar beets, 1 water, 1 yeast, 1 steam, 0.01 electricity | 11 ethanol, 8.25 carbon dioxide, 4 agricultural waste | - |
| Ethanol · Crush and ferment · Sugarcane (Crush and ferment · Sugarcane) | er, g2, g3 | 100 sugarcane, 1 water, 1 yeast, 1 steam, 0.01 electricity | 7 ethanol, 5.25 carbon dioxide, 13 agricultural waste | - |
| Ethanol · Sort and ferment · Perished Food (Sort and ferment · Perished Food) | er, g2, g3 | 100 perished food, 1 water, 1 yeast, 1 steam, 0.01 electricity | 6 ethanol, 4.5 carbon dioxide | - |
| Solvent G3 · Closed solvent plant (Closed solvent plant) | g3 | 1 solvent G2, 1 electricity, 1 filter media G3 | 1 solvent G3 | - |
| Solvent G3 · Solvent recovery plant (Solvent recovery plant) | g3 | 1 filter media G2, 1 heat | 1 solvent G3 | - |
| Thermoset Plastics G3 · Polymer plant (Polymer plant) | second machine: g2, g3 | 1 olefins G2, 1 aromatics | 1 thermoset plastic G3 | mixer → liquid_reactor (by mix_out into process_in) → condenser (by vapour_out into gas_in) |
| Thermoplastics G3 · Polymer plant (Polymer plant) | second machine: g2, g3 | 1 olefins G3, 1 aromatics | 1 thermoplastic G3 | liquid_reactor → condenser (by vapour_out into gas_in) → granulator (by liquor_out into slurry_in) |

The pictures of the old models: `res://assets/buildings/retort/condenser.glb`, `res://assets/buildings/reviewed/condenser_g2.glb`, `res://assets/buildings/reviewed/condenser_g3.glb`
