# Specialty chemical plant · independent concept review

**Build the left [batch reactor hall](concepts.png).** The blue, teal and blue kettles, dosing deck and striped yellow press give the building a recognizable front. The right tower's stacked pots would be partly hidden by the right attachments. Their projecting decks also compete for space with the connections and leave little room to service the drives.

## Build priorities

- Keep three separate top drives, domed bolted heads, side ports and bottom valves. Let the bowls project below the raised platform with a visible support ring around each opening. [De Dietrich's reactor range](https://www.dedietrich.com/en/equipment/process/reaction-agitation/glass-lined-reactors) and [jacketed vessel drawings](https://www.ddpsinc.com/hubfs/DDPS%20SA%20Reactor%20Cut%20Sheets%20-%20300%20through%2010000%20gallons.pdf#page=4) give shape and fitting references.
- Three vessels around 2.3 m across at 3 m centres leave room for a side stair and the narrow office. Step the silver dosing cones back in depth so their discharges pass beside the drives. Allow access to both decks. Route vents to a supported scrubber clear of the office air intake.
- Set the filter press forward, leave room for the plate pack to open and take the pump line into its end plate. Keep the timber-coloured cladding, teal roof seams, inset glass and small canopy separate from the process frame. Check the press and all three drives in a full plot.

## Bay check

A 14 × 32 m core fits two 16 × 16 m bays per long side on a 50 × 50 m plot. These are example inward-facing connections, in Blender metres from the core centre, with +Y toward the rear. Place each module against the core, centring 6 m deep pads 1 m north of the bay centre. End the core fittings flush with the boundary.

| Bay | Module | Rotation | Module port | X | Y | Z |
| --- | --- | --- | --- | ---: | ---: | ---: |
| Left rear | `gas_reactor_g1` | 0° | `product_out` | −7 | +9 | 0.45 |
| Left front | `mixer_g1` | 0° | `mix_out` | −7 | −7 | 0.65 |
| Right rear | `contactor_g2` | 0° | `gas_in` | +7 | +9 | 0.45 |
| Right front | `settling_tank_g1` | 0° | `feed_in` | +7 | −7 | 0.65 |

Keep the gas service at the rear and the liquid service at the front. These examples illustrate two equipment pairs. Some other orders need a cooler, column or granulator. The 14 × 20 m liquid reactor needs more space than one bay.

The [catalogue](../../../../../data/catalog/buildings.json) and [supplementary ports](../../../../../data/catalog/process_ports.json) establish these positions. [Current connections](../../../../../scripts/industrial_modules.gd) require adjacent compatible endpoints. Routing through a core would need explicit support. This is a concept review, with model clearances and mesh alignment left for the build check.
