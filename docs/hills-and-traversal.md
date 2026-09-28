# Hills and difficult terrain

Four playable hills rise to **2m, 4m, 3m and 6m** in the northwest, northeast,
southeast and western annex respectively. The southeast bluff has an exposed
east face with no climbable ramp. The original camp, excavation and shores stay
flat. Tree/resource roots, grass, rocks, loose piles, buildings and vehicles all
follow the authoritative ground height. Cameras and mouse picking do too.

## Traversal rules

- Existing 2m navigation cells store heights in 0.5m increments. Integer heights
  are full levels and half heights provide transitions; rendering interpolates
  between the samples so travellers do not pop vertically from cell to cell.
- Neighbours differing by **more than 0.5m** have no traversable connection in
  either direction. Settlers and carts use the same rule. Diagonals require both
  adjoining cardinal transitions to be valid; avoidance, overlap repair and
  waypoint shortcuts cannot bypass a cliff.
- Actual uphill travel uses **50% movement speed** and **150% normal rest, food
  and water drain**. This multiplies existing carrying/starvation modifiers and
  also applies to cart drivers. It does not alter recipe work rates.
- Downhill and level travel use normal speed and normal meter drain. There is no
  extra downhill penalty (nor free immunity from ordinary hunger/thirst/rest).
- Only time actually spent moving uphill gets the extra drain. Waiting, blocked
  movement and time after reaching a destination cost the normal amount.
- Construction flattens its own site. A building's footprint and its one-tile access
  ring may vary by at most **1 m**; placing it levels them to the site's median
  height, on the half-metre lattice. Water tiles are left alone, and ring tiles under
  trees, resources or other buildings keep their ground. Rougher sites are refused:
  "The ground here varies by more than 1 m. Flatten it first." A player flattening
  tool comes later. Bridges are exempt: they span water and rest on the banks.
  Flat hilltops can support suitable buildings.
- Nothing is built on the northern backswamp's boggy floor: "Too boggy to build
  here." It is walkable; its pools are water. See [northern-strip.md](northern-strip.md).

## Implementation and persistence

`terrain_elevation.gd` owns deterministic generation, quantized heights,
interpolation, transition rules and terrain-ray picking. `terrain_navigation.gd`
provides the existing grid API. Flat worlds retain native AStarGrid2D;
elevated worlds use explicit AStar2D edges and a corner filter. Uphill edges have
double cost, so route planning accounts for the slower climb. Graph topology is
reused while occupied points change; no graph rebuild occurs per simulation tick.
See [Godot's AStar2D API](https://docs.godotengine.org/en/4.6/classes/class_astar2d.html).

The simulation remains planar for collision/logistics bookkeeping; elevation is
sampled for movement rules and visual placement. Need costs accumulate during
the existing swept movement steps and are consumed once per fixed simulation
step. This preserves results across 1x, 2x, 5x and variable frame durations.

Heights are saved explicitly. Old saves without height data receive the hills on
load, with their existing buildings and access pads kept flat and graded around
the edges. Explicit empty height arrays remain flat; malformed/null fields are
handled safely. Current height data is exposed to the renderer through detached,
read-only snapshots.

No grass density, culling margin, mipmaps or lighting preset was changed. The whole
map (250 × 250 m) and the annex (100 × 100 m) are drawn at half-metre resolution
in 25 m chunks (116 in all), stitched crack-free to the coarser surroundings and
excluded from shadow passes; a small hill-only shadow caster supplies relief
shadows, the annex upland's included. Normals come from the whole height grid, so
chunk edges leave no seams. When construction reshapes the ground,
`terrain_layer.update_terrain()` resamples the changed tiles and rebuilds only the
chunks they touch, plus the relief shadow casters (about 20 ms for one building). A single height field drives both
visuals and navigation. The annex's upland and the western river's gorge are
described in [western-river.md](western-river.md).

Tests: `hills_test.gd`, `hills_render_test.gd`, updated `landscape_test.gd`, and the
existing cross-speed, simulation, collision, site access and needs regressions.
