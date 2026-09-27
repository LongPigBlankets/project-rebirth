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
- **Banks.** The river runs in a gorge 2 to 3.4 m deep. On the east side the gorge
  opens twice onto low gravel beaches (z 146…156 and 176…188 m, 0.2 to 0.7 m above
  the water) below the second and third rapids.
- **Upland.** The annex rises to the gorge's rim: level with the west bank on the
  narrow west strip, and on the east side a 4 m flat rim, then an even slope down to
  the floodplain at x = −24 m. The western high hill still rises from it. Tile
  heights are rounded to the half-metre lattice, so every slope stays walkable
  except a few short edges, and everything east of the river is reachable from the
  camp. The west strip beyond the gorge cannot be reached.

## Rules

- **Drinking.** Settlers drink from banks at most 0.75 m above the water, which on
  the western river means the beaches (`water_access.gd`, `DRINK_REACH`).
- **Water wheels.** A wheel's bank may stand at most 0.6 m above the water it turns
  in (`power_network.gd`, `WHEEL_REACH`), so wheels go on the beaches. Every tile of
  the western river counts as flowing water.
- **Bridges** cross only the floodplain river; bridge decks sit at floodplain height.
- **Hills** still flatten beside the floodplain river and pond, not beside the gorge.
- The ruined garage moved to tile (−24, 93) and the day-12 refugees arrive at
  (−24…−20, 51), both east of the river.

## Dam sites

`RiverCourse.west_dam_sites()` records, for each stretch of gorge with banks at least
1.8 m high on both sides (no rapids, no beaches), where a dam crest would be
shortest. They are data for a future water simulation; nothing builds dams yet.

| z (m) | Crest length (m) | Greatest height (m) |
|---:|---:|---:|
| 114 | 9.1 | 2.1 |
| 128 | 9.9 | 1.8 |

## Rendering

- The terrain cuts the gorge into the upland: rock walls from the rim down to the
  waterline, dry above the splash zone, gentle gravel slopes at the beaches, pools
  about 1.3 m deep and shallow rapids with an uneven bed. The walls rise at least as
  fast as the distance from the water tiles, so every dry tile's centre keeps its
  walking height.
- Boulders are strewn across the rapids, some breaking the surface, and the water
  field carries whitewater mixing around and below them.
- The water field holds the sloping level, a current from the local fall (about
  1.3 m/s over pools, 3 m/s down the rapids) and mixing on the steep reaches, so the
  same water shaders draw it without any river-specific code.
- The annex has a half-metre terrain mesh. Along both rivers beyond the detailed
  squares the terrain ring is refined to 1 m, and every edge between a finer and a
  coarser mesh is stitched, so gorges crossing a mesh edge leave no cracks.

## Tests and captures

`tests/western_river_test.gd` covers the course, levels, rapids, banks, drinking,
bridges, wheels, reachability, terrain agreement, the water field and dam sites.
`tests/river_look_capture.gd` has five views of it: `west-overview`, `west-gorge`,
`west-rapids`, `west-beach` and `west-cascade`.
