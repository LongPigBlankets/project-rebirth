# Petrochemical steam cracker · independent concept review

**Build the left [twin-stack firebox](concepts.png).** The rust box with shoulder pipes, narrowed upper stage and paired flues distinguishes the cracker from the silver distillation towers. The right cylindrical heaters are individually clear, but three in front of a stacked rack squeeze the entrance and lose separation from a refinery when viewed across a full plot.

## Build priorities

- Keep one braced firebox over an open undercroft, two stepped convection housings, two uncapped flues and a row of round access doors. Support the stair at each landing and leave an opening in each deck rail. Tuck stairs inside the pad edge and the heat zone clear of the rear hall glazing. [Linde's steam cracker furnace](https://www.linde-engineering.com/en/products-and-services/process-plants/petrochemical-technologies/steam-cracking-furnaces) gives the equipment reference.
- Visually separate the exhaust hoods from the curved process lines. Route the latter to the furnace and show a short return to the paired horizontal coolers. Keep their removable faces clear of the front pump, pipework and framework. Add saddles under each shell and connect the blue motor to a driven body.
- Preserve slim air gaps between the silver runs and oxide-red steel panels. Recess the rear window grid, put drainage below the standing seams and keep the warehouse ridge below the flue shoulders.

## Bay check

A 14 × 32 m core fits two 16 × 16 m bays per long side on a 50 × 50 m plot. These are example inward-facing connections, in Blender metres from the core centre, with +Y toward the rear. Place each module against the core, centring 6 m deep pads 1 m north of the bay centre. End the core fittings flush with the boundary.

| Bay | Module | Rotation | Module port | X | Y | Z |
| --- | --- | --- | --- | ---: | ---: | ---: |
| Left rear | `flow_heater_g1` | 0° | `hot_out` | −7 | +9 | 0.45 |
| Left front | `process_column_g1` | 180° | `gas_in` | −7 | −7 | 0.45 |
| Right rear | `heat_exchanger_g1` | 0° | `gas_in` | +7 | +9 | 0.45 |
| Right front | `condenser_g3` | 0° | `gas_in` | +7 | −7 | 0.45 |

These four hosts correspond to the G2 olefins line. It calls for heater → exchanger → condenser → column. The opposite ends of the exchanger and condenser still need a return path. Keep cooling water on a separate run. The G2 heater and exchanger require larger bays.

The [catalogue](../../../../../data/catalog/buildings.json) and [supplementary ports](../../../../../data/catalog/process_ports.json) establish these positions. [Current connections](../../../../../scripts/industrial_modules.gd) require adjacent compatible endpoints. Routing through a core would need explicit support. This is a concept review, with model clearances and mesh alignment left for the build check.
