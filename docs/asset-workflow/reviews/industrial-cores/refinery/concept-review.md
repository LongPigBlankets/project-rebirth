# Petroleum refinery · independent concept review

**Build the left [paired columns](concepts.png).** The slender tower, shorter broad tower and exposed square of four air coolers are a readable combination from above. The right repeated rack and one large red tower would hide much of the machinery behind side attachments. The paired layout also clearly conveys atmospheric and vacuum separation, as described by the [US Energy Information Administration](https://www.eia.gov/TODAYinEnergy/detail.php?id=9130).

## Build priorities

- Offset the two towers along the length of the pad so their circular walks can pass each other. Retain dished heads, red insulation bands and different diameters. Connect caged ladders to openings in the platforms. Support both skirts on the slab.
- Show different side draws entering a pipe rack. Keep the two overhead routes distinct, brace the long drops and give the broad tower its own recovery connection. Trace the light tower overhead through the cooler to a horizontal receiver and the paired pumps, with a visible return. Leave the receiver ends accessible.
- Preserve a clear 2 × 2 fan array over the front rack. Use shallow blade guards and a restrained cabin on one side with brick skirt, inset glass and pitched roof. Keep the cabin stair and access lane inside the footprint and outside the pump envelopes.

## Bay check

A 14 × 32 m core fits two 16 × 16 m bays per long side on a 50 × 50 m plot. These are example inward-facing connections, in Blender metres from the core centre, with +Y toward the rear. Place each module against the core, centring 6 m deep pads 1 m north of the bay centre. End the core fittings flush with the boundary.

| Bay | Module | Rotation | Module port | X | Y | Z |
| --- | --- | --- | --- | ---: | ---: | ---: |
| Left rear | `process_column_g2` | 0° | `fraction_out` | −7 | +9 | 0.65 |
| Left front | `heat_exchanger_g1` | 0° | `gas_out` | −7 | −7 | 0.45 |
| Right rear | `settling_tank_g1` | 0° | `feed_in` | +7 | +9 | 0.65 |
| Right front | `condenser_g3` | 0° | `gas_in` | +7 | −7 | 0.45 |

The rear pair represents a liquid side draw and settling. The front pair represents vapour cooling and condensation. Keep the condenser's condensate and cooling outlets accessible. This layout illustrates equipment options and does not change crude separation recipes.

The [catalogue](../../../../../data/catalog/buildings.json) and [supplementary ports](../../../../../data/catalog/process_ports.json) establish these positions. [Current connections](../../../../../scripts/industrial_modules.gd) require adjacent compatible endpoints. Routing through a core would need explicit support. This is a concept review, with model clearances and mesh alignment left for the build check.
