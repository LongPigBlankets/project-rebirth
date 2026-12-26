# Coolant Tanks and Liquid Storage

Rules: `scripts/coolant.gd`. Models: `tools/blender/coolant_tank_builder.py` and `tools/blender/liquid_store_builder.py` for grade 1, `tools/blender/tank_builder.py` for all others, coloured by `scripts/tank_finish.gd`. Test: `tests/cooling_production_test.gd`. Numbers set by the owner on 24 December 2026.

| Grade | Liquid Storage holds | Coolant Tank holds | Coolant Tank gives | Cooling Station needs |
|---|---|---|---|---|
| 1 | 500 | 500 | 5 an hour | 5 an hour |
| 2 | 1,000 | 500 | 10 an hour | 5 an hour |
| 3 | 1,600 | 500 | 20 an hour | 10 an hour |
| 4 | 2,400 | 500 | 40 an hour | 20 an hour |

From grade 2 up, one Coolant Tank keeps two Cooling Stations of its own grade running. Cooling Stations exist at grades 1 and 2 so far; the grade 3 and 4 needs are already in `NEEDS`.

- The coolant is Water at every grade, and any Coolant Tank serves any Cooling Station.
- Pump → Liquid Storage → Coolant Tank → Cooling Station → next Cooling Station. Each step connects by touching or through Water Pipe, except a Pump, which needs at least one pipe.
- Coolant Tank G1, 12 × 6 m: in on the west side, middle tile; out on the north side, third tile from the west. Turned three times it stands flush with the north end of a Cooling Station's east side, plugs straight in, and takes water from a Liquid Storage south of it.
- Coolant Tanks G2 to G4, 10 × 6 m, not yet enlarged: in on the east side, middle tile; out on the north side, fourth tile from the west. 
- Liquid Storage G1, 10 × 6 m: in on the west, out on the east, middle tiles. Beside a Coolant Tank G1 turned the same way it plugs straight in, and both show their fronts on the works' outer edge.
- Liquid Storage G2 to G4, 8 × 6 m, not yet enlarged: in on the east, out on the west, middle tiles. All rotate. Every port has a flange at 0.65 m for the module beside it and one at 0.35 m for Water Pipe.
- The grade 1 station takes coolant in on its east side and passes it on from its west side. The nearest station is served first.
- Water Pipe carries 30 an hour at grade 1 (`docs/goods-lines.md`), so a tank refills over time, not at once.
- Coolant is only drawn while a station works. With too little it works that much slower; with none it waits.
- Coolant Tanks have round ends. Liquid Storage has straight cut corners.
- The grade 2 Coolant Tank fits under a steel hall's roof; the others stand outside and connect through pipe.

## The grade 1 Coolant Tank

Built 25 December 2026 after the mockup `.asset-image/concepts/steelworks-g1/coolant_tank_g1-v1.png`, 6.3 m tall. One oblong tank of
corrugated galvanised sheet, 11 × 5 m and 3.75 m deep, on fifteen brick piers, five steel beams and a timber floor. Five frames of old
I-beams, two posts and a beam each, keep the water from pushing the long walls apart. A third of it is open; boards cover the rest. The blue
pipe climbs the west end and pours over the rim; the outlet runs from the floor. Differences from the mockup: its first top beam was cut
short with water running out of it, so the beam is whole here, and the handrail has a gap for the ladder.

`scripts/coolant_tank_view.gd` sets the water and the red pointer on the board to what the tank holds, from 1.30 m (empty) to 4.80 m.
Clean sheet, paint and boards are the Loose Stores' materials (`Loose.coat`). 38,700 / 14,600 / 3,100 triangles.
Build: `blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/coolant_tank_builder.py -- --output
assets/buildings/tanks`, then import. The older timber tank's model file is still in the project, unused.

## The grade 1 Liquid Storage

Built 25 December 2026 after the mockup `.asset-image/concepts/steelworks-g1/liquid_storage_g1-v1.png`, 6.5 m tall with its ladder. A bolted
tank of pressed-steel panels, each 1.22 m square, three rows high; the cut corners are exactly one panel wide, so the tank is 9.05 × 5.39 m.
Two thirds stand on a brick base, the rest over an open bay with a small pump. The pump is there because the Coolant Tank fills over its rim,
5.7 m up, higher than the store's water. It is scenery: no power, no crew, no animation.

`scripts/liquid_store_view.gd` sets the water under the roof's old factory windows and the column in the window on the front, from 1.76 m
(empty) to 5.15 m. `Coolant.view(kind)` names the script for each rebuilt vessel. 29,800 / 8,000 / 4,200 triangles. Build:
`blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/liquid_store_builder.py -- --output
assets/buildings/tanks`, then import. The older riveted tank's model file is still in the project, unused.

## Models at a distance

`tools/blender/tank_builder.py` draws each of the other tanks three times: `Tank_near` (0–40 m), `Tank_medium` (40–100 m) and `Tank_far` (from 100 m),
with thin parts left out and fewer sides round the curves. `scripts/tank_finish.gd` sets the distances. Coolant Tanks have 15,300–22,900 /
7,600–16,100 / 5,200–8,800 triangles, Liquid Storage 3,700–21,300 / 2,500–3,200 / 1,200–1,900. `tests/generated_modules_test.gd` checks this.
