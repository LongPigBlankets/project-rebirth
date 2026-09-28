# The western river

A steep river runs down the west side of the annex (world x −100…0 m, z 100…200 m).
It falls 5.24 m across the annex's 100 m, 3° on average, in steps: nearly flat pools
and four drops of 1.1 to 1.4 m. It leaves the map at the floodplain level. North of
the annex it keeps climbing into the hills the same way; south of it, it runs on
through its own valley. The course, levels and bank heights are pure functions in
`scripts/river_course.gd` (`west_*`).

## Course

- **Width.** 4 to 7 tiles (9 to 13 m), wandering ±5 m around x = −84 m. At least three
  dry tiles stay between it and the annex's west edge.
- **Level.** 5.12 m where it enters the annex, then pools falling 0.25% (2.5 mm per
  metre; real pools fall well under 1%) and four drops that take the rest of the
  fall (`WEST_RAPIDS`):

  | Drop at z (m) | Over (m) | Height (m) | Kind |
  |---:|---:|---:|---|
  | 118 | 4.0 | 1.10 | boulder rapid |
  | 141 | 1.5 | 1.20 | ledge |
  | 166 | 3.0 | 1.40 | boulder rapid |
  | 193 | 3.5 | 1.32 | boulder rapid, the exit cascade |

  No drop is under half a metre (`WEST_MIN_DROP`). The last pool reaches the map edge
  at −0.12 m, the floodplain level. North of the annex the river climbs 3° on
  average the same way: a drop in the middle of every 20 to 28 m, 1.0 to 1.4 m high,
  pools between. Each water tile's level is in `world.water_surface`.
- **Banks.** The banks stand on the valley floor the gorge is cut into
  (`west_valley_level`), which keeps the river's earlier even profile, so walking
  heights did not move when the water took to steps. The gorge is therefore
  shallowest just above each drop and deepest below it: its rims stand about 0.9 to
  3.3 m over the water, never less than 0.45 m (`WEST_LOW_BANK`) before rounding to
  the half-metre tiles. Each rim rises and falls every 15 to 30 m, never faster than
  half a metre per tile, so the rims stay walkable. On the east side the gorge opens
  twice onto low gravel beaches (z 146…156 and 176…188 m, 0.25 to 0.35 m above the
  water) below the second and third drops.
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
| 114 | 9.1 | 1.8 |

Heights are the lower bank over the water. The site at z 128 m dropped out when the
pools levelled: the water now stands higher there, just above the ledge at 141 m.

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
  about a metre deeper below each drop, and a shallower tail before the next one.
  The bed steps down with the water at each drop. Over most of its bed the river
  runs 0.4 to 1.4 m deep. Down each drop a smooth, deeper tongue runs between shallow
  rock, crossed by ribs of harder rock; the drop's boulders keep clear of it.
  Whitewater follows the shallow rock and thins over the tongue.
- Fallen boulders line the foot of both walls, thickest at the rapids, some breaking
  the surface, with whitewater around them.
- Under the concrete bridge the banks are kept clear, so both piers stand in open water,
  in scour holes; water breaks on their noses and trails whitewater downstream. The
  channel there keeps its depth: the river carries its full discharge through every
  section (see [water-field.md](water-field.md)).
- Boulders are strewn across the rapids, some breaking the surface, and the water
  field carries whitewater mixing around and below them and along the banks.
- The water field holds the stepped level, the current from continuity (about 1 m/s
  through the pools, 1.6 m/s at the drops on its 2 m cells) and mixing on the steep
  reaches, so the same water shaders draw it without any river-specific code.
- Spray and a low mist rise where each drop lands in the pool below.
- The annex has a half-metre terrain mesh. Along both rivers beyond the detailed
  squares the terrain ring is refined to 1 m, and every edge between a finer and a
  coarser mesh is stitched, so gorges crossing a mesh edge leave no cracks.
- In the wet corner where a cove bay meets the river, the bed stops short of the
  landing's centre, so the landing keeps its walking height.
- The concrete bridge (`scripts/concrete_bridge.gd`, `shaders/concrete.gdshader`) is
  flat-shaded, weathered concrete: blotchy patina, formwork bands, rain streaks,
  grime under overhangs, dirt and lichen on top, and dark, mossy staining near the
  water.

## The detailed rapid

The water field's 2 m cells can only tilt the surface down a drop: seen from above,
that reads as a flat sheet with whitewater painted on. Rapids listed in
`WEST_DETAILED` (the exit cascade at z 193 m so far, as the test piece) get a
quarter-metre surface instead (`scripts/rapid_detail.gd`), baked when the terrain
is built (about 0.25 s):

- **Lip.** The pool draws down about 14 cm to the brink over the last 2.5 m, most
  over the tongue, the line of the deepest bed (`west_tongue_x`), and slides over
  the lip glassy.
- **Face.** The surface steepens toward the foot. Whitewater starts some way down,
  except in the tongue, which stays a dark, unbroken V.
- **Foot.** A dip where the water lands, a boil 1.5 m below, and a white band 2 to 4
  m long across the channel.
- **Standing waves.** A train about 3.1 m apart (2πv²/g at 2.2 m/s), up to 0.3 m
  crest to trough, bending back toward the banks and shrinking over 12 m. The
  first crests break white.
- **Eddies.** Along both banks below the drop, slack water turns back upstream,
  with foam lines at their edges.
- **Boulders.** Water heaps up on the upstream face of each one that stands out of
  the water (by a third of its speed head) and breaks white round it. Behind it
  lies a dip, then a V-shaped wake that only fast water raises. A boulder just under
  the surface pours over into a hole with a white band behind it. The current
  splits round boulders as in potential flow past a cylinder.

The patch is a small half-float texture (height, aeration, current) over a
quarter-metre mesh; the main water mesh leaves the patch out. The water shaders of
every quality blend the patch's surface in over its outer 1.5 m, so it meets the
field's surface without a seam. High and Medium draw its whitewater as bubbly foam
wherever the water is aerated, with streaks trailing downstream from it and clear
water between; Standard does the same more simply, with half the relief's slope so
its shiny finish does not glare. Gameplay keeps the field's levels. The patch costs
about 0.1 to 0.25 ms a frame at 3600×2025 on an M5 Pro, measured twice, alternating
with the build before it.

## Tests and captures

`tests/western_river_test.gd` covers the course, levels, rapids, banks, drinking,
bridges (the concrete bridge too), coves, wheels, reachability, terrain agreement,
the water field, the drops and dam sites. `tests/rapid_detail_test.gd` covers the
detailed rapid: its fall, glassy lip and tongue, white band, standing waves, the
boulders' pillows, gameplay levels left alone, and the seam with the main surface.
`tests/bridge_span_test.gd` covers bridge spans and `tests/building_flatten_test.gd`
site flattening. `tests/river_look_capture.gd` has nine views of the western river:
`west-overview`, `west-gorge`, `west-rapids`, `west-beach`, `west-cascade`,
`west-cascade-low` (the exit cascade from low downstream), `west-bridge`,
`west-bridge-low` and `west-cove`.
