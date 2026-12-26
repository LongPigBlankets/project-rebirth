# Cooling, grade 1: the U-bend and the long bath

Built 25 December 2026 on 14 x 22 m (7 x 11 tiles), 8.9 m tall, after the mockup
`.asset-image/concepts/steelworks-g1/cooling_ubend_bath-v1.png`. The owner asked for a conveyor with sprays that follows a U-bend, a longer
and wider bath that fills the plot, and a Coolant Tank of any grade flush against the outer side, feeding the bath through a pipe.

## How it works

1. Glowing ingots come in from the casting wheel on the north side, 0.8 m up, in two rows on a roller track.
2. The track runs south, turns round a half circle and climbs back north. Both legs pass under four arches from an old car wash, which
   spray them. Trays catch the water, and a hand-rocked pump lifts it out of a sump and back to the arches.
3. At the top each pair stands on a steel table. A pusher shoves it down a short slide into the far end of the bath, under a steam hood.
4. A drag carries the ingots south along the bath, 15.6 m long and 4 m wide, four abreast. They go in dull red and come out black.
5. A roller ramp lifts them over the bath's south wall and down to the south edge, 0.8 m up, for settlers to haul away.

The drive is a tractor wheel turned by hand. The coolant main comes in on the east side, crosses over the track, pours into the bath through
three spouts and leaves on the west side for a second station.

An ingot is 0.73 x 0.28 x 0.15 m, the size of those on the casting wheel, the pickup and the lorry. One batch is 24 ingots: 6 Hot Cast Steel
into 6 Steel every half hour, so up to 12 an hour (owner, 24 December), with 5 coolant an hour.

**The track and the bath hold about fourteen batches**, so the first cold ingots roll out after about seven hours of work. The Steel itself is
ready after every batch from the first. This is only a matter of what is drawn, and the building's panel says so.

## In the game

- `scripts/cooling_ubend_model.gd` works everything out from the recipe's progress and the number of batches done: no clock of its own,
  nothing extra in a saved game. Stopped work, or no coolant, keeps the pose and turns the water off; an unusable building shows no ingots.
- `shaders/cooling_ingots.gdshader` lays all 340 ingots along their way in one drawing, shared by every station.
  `shaders/station_water.gdshader` draws the bath, the sprays and the spouts. The way's numbers stand in the builder, the script and the
  shader; the test compares the last two.
- Ports, from the north-west tile: casting (4, 0) north, steel (1, 10) south, coolant in (6, 3) east, coolant on (0, 3) west. The coolant
  ports have flanges at 0.65 m for a tank and 0.35 m for Water Pipe. Costs, crew, recipes and research are unchanged.
- A Coolant Tank G1 turned three times, flush with the north end of the east wall, plugs straight in. The place in the documented steelworks is in
  `graded-tools-and-steelworks.md`.
- At 9 m it no longer fits under the 5.2 m steel hall.
- Picking: the yard, and the steam hood over the bath's north end.
- Grade 2 keeps its old 6 x 6 m model.

The wheel's last ingots and the track's first have the same colour. Since the review the wheel hands them over at yellow-orange, and they
darken along the track to dull red.

## Review against the mockup, 25 December 2026

Done together with the grade 1 Coolant Tank, so that the two read as one pair: ingots that visibly cool along the way, a hood of clean sheet
with seams, bath walls of brown boards whose grain runs along them, a larger tractor wheel and gearbox in grey-green, a larger roof over the
bench, dark cold ingots on the pallet and in the bin, water stains on the slab, and steam from the stack while it works. The steam is drawn by
`station_water.gdshader` and moves with the ingots, so it stops with them and on pause.

## Build and tests

`blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/cooling_ubend_builder.py --
--output assets/buildings/steelworks/salvage`, then import.

| Distance | Triangles with all ingots |
| --- | ---: |
| Near, to 40 m | 59,738 |
| Medium, to 100 m | 22,420 |
| Far | 10,012 |

- `tests/cooling_asset_test.gd`: size, ports, triangle limits; follows every ingot over two rows' time and checks that it stays on its
  rollers, over the bath's wall and clear of the others; shader and script agree; stopped, saved and unusable stations.
- `tests/cooling_production_test.gd`: coolant use, shortages, two stations on one tank, every grade of tank and storage.
- `tests/steel_render_test.gd -- cooling` (needs a window): the game's own state drives it, with a tank plugged in.

Frame rate was not measured. The old spray conveyor's files are still in the project, unused.
