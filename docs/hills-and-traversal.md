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
- Building footprints and their access apron must be level. No automatic terrain
  flattening on new construction. Flat hilltops can support suitable buildings.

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

No grass density, culling margin, mipmaps or lighting preset was changed. The
320,000-triangle central ground remains excluded from shadow passes; a small
hill-only shadow caster supplies new relief shadows. The annex has its own
half-metre terrain mesh, stitched crack-free to the coarser surroundings, and its
upland casts shadows through the same caster. A single height field drives both
visuals and navigation. The annex's upland and the western river's gorge are
described in [western-river.md](western-river.md).

Tests: `hills_test.gd`, `hills_render_test.gd`, updated `landscape_test.gd`, and the
existing cross-speed, simulation, collision, site access and needs regressions.
