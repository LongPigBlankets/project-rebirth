# Metal refining · independent concept review

**Build the left [tankhouse](concepts.png).** The yellow travelling bridge, lifted copper plates and two long teal banks read immediately as metal refining. The right rotary vessel and circular mould table would suit a foundry, with less separation from the game's existing hot metal equipment. The left model's three glazed sawteeth also distinguish it from the other four cores.

## Build priorities

- Put a suspended comb of copper sheets directly over one row. Match the sheet spacing and orientation to the hanger bars in the cells. Attach both sides of the comb to the trolley with lifting gear and allow a clear vertical path. [Metso's tankhouse crane](https://www.metso.com/portfolio/tankhouse-cranes/) and [electrorefinery photograph](https://www.metso.com/globalassets/industry-pages/metals-refining/hydrometallurgy/electrorefining/electrorefining-4834-12-22-en-mng.pdf#page=5) show this machinery in context.
- Use the front half as a cutaway so players can see both cell rows. Keep a continuous central walk, insulated busbars along the cells, a clear crane runway on both sides and braced columns to the pad. Leave a small access opening in the front rail. Reserve rear depth for the enclosed hall, control equipment and a supported green mist collector connected to the cells.
- Inset the clear glazing behind the dark mullions. Add valley gutters, roof seams and brick piers. Check that the front crane remains visible over the side equipment at play scale.

## Bay check

A 14 × 32 m core fits two 16 × 16 m bays per long side on a 50 × 50 m plot. These are example inward-facing connections, in Blender metres from the core centre, with +Y toward the rear. Place each module against the core, centring 6 m deep pads 1 m north of the bay centre. End the core fittings flush with the boundary.

| Bay | Module | Rotation | Module port | X | Y | Z |
| --- | --- | --- | --- | ---: | ---: | ---: |
| Left rear | `electrolyser_g2` | 0° | `liquor_out` | −7 | +9 | 0.65 |
| Left front | `liquid_filter_g2` | 0° | `filtrate_out` | −7 | −7 | 0.65 |
| Right rear | `settling_tank_g1` | 0° | `feed_in` | +7 | +9 | 0.65 |
| Right front | `mixer_g1` | 0° | `feed_in` | +7 | −7 | 0.65 |

These examples support wet processing. The liquid reactor needs 14 × 20 m and exceeds a standard bay. Give the filter's solids discharge a clear lane.

The [catalogue](../../../../../data/catalog/buildings.json) and [supplementary ports](../../../../../data/catalog/process_ports.json) establish these positions. [Current connections](../../../../../scripts/industrial_modules.gd) require adjacent compatible endpoints. Routing through a core would need explicit support. This is a concept review, with model clearances and mesh alignment left for the build check.
