# The western river

A steep river runs down the west side of the annex (world x −100…0 m, z 100…200 m).
It falls 5.24 m across the annex's 100 m, 3° on average, in pools and four rapids,
and leaves the map at the floodplain level. North of the annex it keeps climbing
into the hills; south of it, it runs on through its own valley. The course, levels
and bank heights are pure functions in `scripts/river_course.gd` (`west_*`).

## Course

- **Width.** 4 to 7 tiles (9 to 13 m), wandering ±5 m around x = −84 m. At least three
  dry tiles stay between it and the annex's west edge.
- **Level.** 5.12 m where it enters the annex, then pools falling about 3 cm per
  metre and four rapids (at z 118, 141, 166 and 193 m) dropping 0.6 to 0.9 m over
  5 to 7 m each. The last rapid ends at the map edge at −0.12 m, the floodplain
  level. Each water tile's level is in `world.water_surface`.
- **Banks.** The river runs in a gorge 1.4 to 3.4 m deep. Each rim rises and falls
  every 15 to 30 m, never faster than half a metre per tile, so the rims stay
  walkable. On the east side the gorge opens twice onto low gravel beaches
  (z 146…156 and 176…188 m, 0.2 to 0.7 m above the water) below the second and third
  rapids.
- **Upland.** The annex rises to the gorge's rim: level with the west bank on the
  narrow west strip, and on the east side a 4 m flat rim, then an even slope down to
  the floodplain at x = −24 m. The western high hill still rises from it. Tile
  heights are rounded to the half-metre lattice, so every slope stays walkable
  except a few short edges. Everything in the annex is reachable from the camp, the
  west strip too, over the concrete bridge.
- **Concrete bridge.** A large concrete road bridge crosses the gorge at rows 53 to
  55 (z 106 to 112 m, tiles x −45 to −38): a 16 m deck, 6 m wide, at 8 m, level
  with the higher rim at its ends; where a bank lies lower, its approach climbs to
  the deck half a metre per tile. Two piers with cutwaters, two abutments. It is
  a fixed landmark (`world.fixed_bridges`), not a building: nothing can be built on
  it, and its deck is walkable. It records a `condition` (1.0) so it can be damaged
  or broken later; nothing changes it yet.
- **Coves.** Three paths lead down the east bank from the upland to the water, on
  rows 51, 66 and 81 (z 102, 132 and 162 m). Each is three tiles wide and descends
  in half-metre steps to a landing just above the water beside a one-tile bay. The
  landing is within drinking reach, and a river fishing spot sits at each bay.
  The paths are drawn as trodden dirt and kept clear of grass.

## Rules

- **Drinking.** Settlers drink from banks at most 0.75 m above the water, which on
  the western river means the beaches and the cove landings (`water_access.gd`,
  `DRINK_REACH`).
- **Water wheels.** A wheel's bank may stand at most 0.6 m above the water it turns
  in (`power_network.gd`, `WHEEL_REACH`), so wheels go on the beaches. Every tile of
  the western river counts as flowing water.
- **Bridges.** Wooden bridges span 2 to 10 m of water on the floodplain river and
  the pond; their decks sit at floodplain height, so they stay off the gorge, which
  has its concrete bridge.
- **Hills** still flatten beside the floodplain river and pond, not beside the gorge.
- The ruined garage moved to tile (−24, 93) and the day-12 refugees arrive at
  (−24…−20, 51), both east of the river.

## Dam sites

`RiverCourse.west_dam_sites()` records, for each stretch of gorge with banks at least
1.8 m high on both sides (no rapids, no beaches), where a dam crest would be
shortest. They are data for a future water simulation; nothing builds dams yet.

| z (m) | Crest length (m) | Greatest height (m) |
|---:|---:|---:|
| 114 | 9.1 | 2.2 |
| 128 | 9.9 | 1.9 |

## Rendering

- The terrain cuts the gorge into the upland: rock walls from the rim down to the
  waterline, dry above the splash zone, and gentle gravel slopes at the beaches. The
  walls change along the gorge: sheer rock in places, elsewhere a shorter cliff
  stepped by ledges over an apron of fallen rock and gravel, from just under the
  water to 1.4 m above it, that reaches up to a metre into the channel before
  dropping away. Bedding shows as wavy layers of lighter and darker stone on the
  steep faces. The walls still reach the rim before a dry tile's centre, so every
  dry tile keeps its walking height.
- The bed: pools of differing depth along a wandering deepest line, a plunge pool
  about a metre deeper below each rapid, and a shallower tail before the next one.
  Over most of its bed the river runs 0.25 to 1.8 m deep. Down each rapid a smooth, deeper tongue runs between shallow rock,
  crossed by ribs of harder rock. Whitewater follows the shallow rock and thins over
  the tongue.
- Fallen boulders line the foot of both walls, thickest at the rapids, some breaking
  the surface, with whitewater around them.
- Under the concrete bridge the banks are kept clear, so both piers stand in open water,
  in scour holes; water breaks on their noses and trails whitewater downstream. The
  channel there keeps its depth: the river carries its full discharge through every
  section (see [water-field.md](water-field.md)).
- Boulders are strewn across the rapids, some breaking the surface, and the water
  field carries whitewater mixing around and below them and along the banks.
- The water field holds the sloping level, a current from the local fall (about
  1.3 m/s over pools, 3 m/s down the rapids) and mixing on the steep reaches, so the
  same water shaders draw it without any river-specific code.
- The annex has a half-metre terrain mesh. Along both rivers beyond the detailed
  squares the terrain ring is refined to 1 m, and every edge between a finer and a
  coarser mesh is stitched, so gorges crossing a mesh edge leave no cracks.
- In the wet corner where a cove bay meets the river, the bed stops short of the
  landing's centre, so the landing keeps its walking height.
- The concrete bridge (`scripts/concrete_bridge.gd`, `shaders/concrete.gdshader`) is
  flat-shaded, weathered concrete: blotchy patina, formwork bands, rain streaks,
  grime under overhangs, dirt and lichen on top, and dark, mossy staining near the
  water.

## Tests and captures

`tests/western_river_test.gd` covers the course, levels, rapids, banks, drinking,
bridges (the concrete bridge too), coves, wheels, reachability, terrain agreement,
the water field and dam sites. `tests/bridge_span_test.gd` covers bridge spans and
`tests/building_flatten_test.gd` site flattening. `tests/river_look_capture.gd` has
eight views of the western river: `west-overview`, `west-gorge`, `west-rapids`,
`west-beach`, `west-cascade`, `west-bridge`, `west-bridge-low` and `west-cove`.
