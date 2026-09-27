# Water field: the contract between water state and water rendering

`scripts/water_field.gd` holds everything the renderer needs to draw water, as a grid
of 2 m cells over the whole landscape (the map and the surrounding hills, world
−160…360 m on both axes). Cells line up with map tiles: tile (0,0) is cell (80,80).

Today a stand-in fills it from the fixed map (`terrain_layer.gd` builds it from
`world.water_tiles`, `world.water_surface` and the river courses). A water simulation
can write the same arrays and call `upload()` instead; nothing else in rendering reads
gameplay water directly.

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

## What reads it

- **Water surface mesh.** Built over wet cells and a two-cell margin; its vertex shader
  reads the surface height, so a changing level needs no mesh rebuild unless water
  reaches new cells.
- **Water shaders.** Flow direction and speed where the obstacle-detail flow map does not
  reach, silt and pollution optics, turbulence foam.
- **Ground and debris shaders.** The local water level for the submerged bed, the
  splash line and wet rocks.
- **Water wheel.** `level_at()` places the wheel's froth and spray at the actual surface.

## Adapting a simulation

The Codex surface-water solver (`scripts/water/surface_water.gd` in the
`machine-tool-g4-direct` worktree) already produces bed, depth and face flows on 2 m
cells. Mapping its region onto this grid is an offset copy: surface = bed + depth,
velocity = face flow ÷ (cell width × depth), turbulence from its mixing field,
sediment and pollutant from its quality concentrations normalised to the display
thresholds. Call `upload()` after each hydraulic step that changed anything.
