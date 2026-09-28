# The northern strip

The strip north of the original map (rows −25 to −1, world z −50 to 0 m) carries the
floodplain river into the map from the hills. It has a bend with a cut bank and a
point bar, and east of it a backswamp. Course and shapes are pure functions in
`scripts/river_course.gd` (`north_bend`, `north_cut_bank`) and
`scripts/north_swamp.gd`.

## The bend

- **Course.** Below the strip's north edge the river leaves its old line and swings
  up to 9 tiles (18 m) west, returning by row 0, so both ends meet the original
  course and the valley beyond the map. It widens to 7 tiles over the bend.
- **Cut bank.** On the outer (west) bank the bend undercuts an old terrace. Its edge
  over the water stands 0.5 to 2 m high, highest at the apex (rows −17 to −11),
  in half-metre steps along the bank. Behind the edge the terrace is flat for three
  tiles, then falls to the floodplain half a metre per tile, so it can be walked
  onto from the west. The terrain draws a steep earth face from the terrace top to
  the water, paler and layered above the splash zone.
- **Point bar.** The bed is deepest under the cut bank (over 1.2 m) and rises to a
  gravel bar a few centimetres under the surface on the inside of the bend.

## The backswamp

- **Place.** About 32 by 20 m of low ground centred at x 120 m, z −34 m, about 50 m
  east of the river, where the ground and water shaders draw still water.
- **Pools.** Four pools of standing water at the floodplain level, 37 water tiles in
  all. They are not connected to the river: no wheels, no river drinking or
  fishing.
- **Boggy floor.** 67 tiles of peat and sedge between the pools. Walkable, but
  nothing is built on it: "Too boggy to build here."
- **Hollow.** A rise half a metre high rings the floor, a metre on its north-east
  side.
- **Look.** Dark peat between tussocks of yellowing sedge, glistening where water
  stands; soft peat banks and a dark mud bed in the pools; murky water (silt 0.7 in
  the water field); reed and cattail beds in patches with open peat between them;
  lily pads on the pools. On Forward+ the water field's wet memory darkens the floor
  further.

## Tests and captures

`tests/north_strip_test.gd` covers the course, the cut bank, reachability of the
strip, the terrain's agreement with walking heights, the depth under the bend, and
the swamp's pools, boggy floor, rim and building rule. `tests/river_look_capture.gd`
has the views `north`, `north-bend` and `north-swamp`.
