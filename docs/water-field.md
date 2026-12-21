# Water fields and rendering

`scripts/water_field.gd` holds the settlement valley’s base water in 330 × 330 cells
of 2 m each. Both axes run from −300 m to 360 m. Tile (0, 0) is cell (150, 150).
The shoreline mask samples 331 × 331 corners. All valley quality settings and mist
share the same transform in `shaders/river_coordinates.gdshaderinc`.

`terrain_layer.gd` builds the base water from `world.water_tiles`,
`world.water_surface` and the river courses. The expanded region uses its own
surveyed channels. Both surfaces overlay the same live water data.

## Per-cell data

| Array | Unit | Meaning |
|---|---|---|
| `surface` | m | Water surface height (world Y). `DRY` (−1000) where there is no water. |
| `depth` | m | Water column above the bed. |
| `vel_x`, `vel_z` | m/s | Depth-averaged current. |
| `turbulence` | 0…1 | Local mixing: foam, chop and whitewater. |
| `sediment` | 0…1 | Suspended silt, for the water colour. |
| `pollutant` | 0…1 | Industrial discharge, for the water colour. |
| `wet_memory` | 0…1 | How recently the ground was under water; banks stay dark and glossy while it fades. |

`upload()` packs them into two textures that every water-aware shader samples:

- `field_a` (RGBA float): surface (dilated three cells into dry ground so the water
  mesh meets banks level instead of dropping away), depth, vel_x, vel_z.
- `field_b` (RGBA8): turbulence, sediment, pollutant, wet memory.

`WaterField.uv_transform()` gives the world-to-texture mapping (origin and size in
metres) for the `field_rect` shader uniform.

The shore mask that shapes banks (`terrain_layer.gd`) covers the same extent at the
same 2 m spacing. Inside the map it is filtered from the water tiles, so banks match
navigation. Beyond the map's north and south edges the river is scenery, and its
banks follow the smooth course in `scripts/river_course.gd` instead of one-tile steps.

## The stand-in's hydraulics

The stand-in keeps each river physically consistent, so the current the shaders draw
matches the depth under it (`tests/river_hydraulics_test.gd` checks it):

- **Continuity.** Each river has a design discharge: 8 m³/s for the western river and
  2.5 m³/s for the floodplain river. In every 2 m row of cells the river carries exactly
  that discharge, shared across the row by depth^(2/3) as in Manning's equation, so water
  runs fast over shallow, narrow sections and slowly through deep pools. The direction
  still follows the channel.
- **Capacity.** Before the terrain is drawn, every metre of each river's playable reach
  is measured. Where a section is too small to pass its discharge at a plausible mean
  speed (1.8 m/s in the western river's pools and runs, 3.5 m/s down its rapids, 1.3 m/s
  in the floodplain river), the middle of the section is deepened. The banks do not move.
- **Mixing** rises with the Froude number as flow turns supercritical (above about 0.75),
  on top of the rapids' own whitewater.
- **Bridge piers.** The concrete bridge's piers stand in scour holes up to 0.7 m deep.
  Water breaks on their upstream noses, runs about 30% faster past their sides and leaves
  a whitewater wake with slack water right behind each pier.

Measured before these rules, the western river's discharge ranged from 0.7 to 24.5 m³/s
along its length and fell to 0.7 m³/s in a 0.1 m deep section just below the bridge.
With them it stays within sampling noise of the design, 5.4 to 9.0 m³/s from the 5th to
the 95th percentile of its sections, and the channel under the bridge keeps 0.6 to
1.1 m of water. Since the river took to flat pools and drops of at least half a metre
it carries 5.6 to 9.1 m³/s, about 1 m/s through the pools.

## What reads it

- **Water surface mesh.** Built over wet cells and a two-cell margin; its vertex shader
  reads the surface height, so a changing level needs no mesh rebuild unless water
  reaches new cells.
- **Water shaders.** Flow direction and speed where the obstacle-detail flow map does not
  reach, silt and pollution optics, turbulence foam.
- **Ground and debris shaders.** The local water level for the submerged bed, the
  splash line and wet rocks.
- **Water wheel.** `level_at()` places the wheel's froth and spray at the actual surface.

## Detail over the field

A rapid needs more than 2 m cells can hold. Rapids listed in `RiverCourse.WEST_DETAILED`
carry a quarter-metre patch (`scripts/rapid_detail.gd`, described in
[western-river.md](western-river.md)): a half-float texture of surface height,
aeration and current (m/s) over a rectangle on whole metres, and its own quarter-metre
mesh. The main water mesh leaves the rectangle out, and every water shader blends the
patch in over its outer 1.5 m, so the two meet exactly. The patch adds detail around boulders and steep drops.

## Live sections

The [active river manager](../scripts/water/active_rivers.gd) steps connected groups
of 16 × 16 cells. It publishes a new dictionary of packed floats per water tick.
`WorldSnapshot` carries those values while the mutable solvers stay in the simulation.
`scripts/water/reach_textures.gd` uploads a page table when the set of active keys
changes and refreshes the data atlas when a new frame arrives.

Each 32 × 16 texel page contains two adjacent RGBA fields. The first holds
X and Z velocity in m/s, stage offset in metres and depth in metres. The second
holds mixing, sediment and pollutant concentrations in kg/m³, and a blend weight.
The weight tapers at the perimeter where surveyed flow takes over. Connected
neighbours exchange water and tracers before publication.

The table uses the game tile coordinates with an eight-tile Z offset so the
starting bridge is near the centre of its page. Addressing and sampling are shared
by the regional shader and all three valley shaders in
`shaders/hydraulics.gdshaderinc`. See [the expanded world](expanded-world.md#water-from-the-mountains-to-the-sea)
for triggers, timing and boundary behaviour.
