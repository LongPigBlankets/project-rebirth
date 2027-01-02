# Compressor, G2 to G4: the build

**In the game since 2 January 2027:** see [`../installed.md`](../installed.md).

Models `assets/buildings/compressor_plant/compressor_g2.glb` to `_g4.glb`, builder `tools/blender/compressor_plant_builder.py` (with `_g3_builder.py`, `_g4_builder.py`), motion `scripts/compressor_plant_model.gd`. Layout after `brief.md` and `docs/plans/compressor_draft.py`, finish after the mockups.  Pictures: `front_g*.jpg`, `rear_g*.jpg`, `review.jpg`.

| Grade | Height | Near | Middle | Far | Parts that hang | Places cut |
|---|---|---|---|---|---|---|
| G2 | 13.36 m | 77,598 | 31,388 | 11,898 | 0 | 124 |
| G3 | 15.16 m | 98,264 | 39,510 | 16,015 | 0 | 159 |
| G4 | 16.96 m | 109,522 | 44,917 | 20,017 | 0 | 160 |

Limits: 130,000, 60,000 and 22,000 triangles; 13.35, 15.15 and 16.95 m (the last centimetre is the wire of the fan guards). The places cut that involve pipes, coolers and snails were read through; what is left is meant: pipes that enter vessels and walls, flanges, feet, braces in posts, rods in their glands.

## Openings
Tiles are 2 m, counted east and south from the north-west corner. **Heights count from the ground**, as in the other new plants; the slab is 0.15 m thick. The brief says "over the slab"; the kit counts from the ground.

| Opening | Place | Tile | Height |
|---|---|---|---|
| `electricity_in` | west, y 7 | (0, 5) | 1.05 |
| `air_out` | east, y 3 | (5, 7) | 1.05 |
| `coolant_in` | south, x 7 | (3, 8) | 0.65 |
| `gas_in` (G3, G4) | west, y 1 | (0, 8) | 0.45 |
| `heat_in` (G3, G4) | south, x 5 | (2, 8) | 1.05 |
| `supercritical_out` (G3, G4) | south, x 9 | (4, 8) | 0.65 |

## Moving parts
`CompressorWheel` (1.5 radians a second) and `CompressorFan1` to `4` (2.4, one of seven blades every 0.4 s) at every grade; `CompressorPulley` at G2; the piston rods `CompressorRodWest1`, `CompressorRodEast1` at G2 and G3, a second pair at G3. All start and stop within 4 s; `rest()` puts everything back exactly as drawn. The belts themselves stand still: their grooves run along them, so that nothing shows it.

## Checks
- **Clearance** (15 moments of 20 s): the fans touch nothing at any grade. The wheel touches only its shaft's seat in the back wall (G3, G4), the pulley only the motor's shaft, the rods only their glands.
- **Audit**: no loose end, no leaning or slanted pipe. The lines that remain (THROUGH, SIDE) are tees, where a pipe joins its own header: dryers, G3's and G4's low intake and outlet pipes.
- **Three distances** looked at in Godot: outline, colours and fans hold. The guards over the fans go away in the far version so that the blades stay clear.
- Looked at closely: wheel and window, pistons and snails with their pipes, the mouth from above, dryers, pumps, cabinet, tank tops, ladder gaps.

## Where it differs from the draft
- **Fans** 2.66 to 2.70 m across, in collars only 5 to 8 cm wider, a little closer together: otherwise the collars would have cut the leaning walls. A hatch lies between them.
- **G2**: air pipe by the tank at x 9.90 instead of 9.75. Pipes to and from the finned block raised (6.92, 8.08 and 8.6 m by grade), so that one can walk under them.
- **G3**: crankcase ends at y 12.08, vertical pipe at x 7.95, tank at x 9.90, so that its walkway stays inside the plot.
- **G4**: hull ends at y 12.32; towers 1.76 m instead of 2.04 m across and at x 9.70, so that one can pass them on the platform; their ladder in the east.
- **Added**: the warm coolant goes from the last cooler into the finned block, is sprayed there and leaves as vapour; a teal coolant pump also at G3 and G4; four changeover valves on the two dryers of G2 and G3; an oil line at G2; relief valves and gauges; ladders to the house roof, the crankcase and the tanks; a door to the filters.

## Where it differs from the mockups
- No people. Slab, walls and tanks are cleaner; G2 has faint rust runs on the funnel but no puddles and no rusty bolts.
- G2: no second small motor at the cabinet. The wheel's outer bearing stands on a trestle, so the hub is a bolted bearing with a polished cap.
- G3: the motor is teal, not steel (owner's rule for motors).
- G4: carbon wheel with two pale rings, so that one sees it turn; fan blades pale instead of dark, so that they are plain from above.
- Flat steel (G4's ribs, posts, frames) is painted with narrow bright and dark bands, after `steel_face` of the glass Contactor.

## Still weak
- The rods slide, but nothing shows the crank inside; the G4 snails show no movement at all.
- The two cut corners of the funnel that the picture light does not reach carry a warmer colour, because they looked green. Under the game's sun this may show the other way round.
- G4's far version has 1,983 triangles to spare, the tightest of the nine.
- The slow running down of the wheel and fans was written but not watched; the pictures and the clearance check show them turning.
- Not seen in the running game, at night, in snow or beside other buildings.

## After the review
- **G3, the way to the ladders and the filter door** (the one serious fault): the air line along the east side now runs 2.35 m high at every grade, the low cross-pipe is lifted over people's heads, the door stands further north. A walk through the finished models with a person 0.5 m wide reaches both ladders, the crankcase and the door at G2 and G3. At G4 the towers and the door are reached; the ladder to the house roof still leaves only 0.4 m.
- Also mended: a drain with a steam trap under the heater drum (G3, G4), the switch cabinet's plate (G4), the coolant's blank plate (G2), the snails' outlets (G4), the two ladders in each other's way (G3), lighter blades in the finned block.
- Built and checked again: triangles close up 77,598, 98,696 and 109,838, all within the limits; no open pipe end; no part hangs in the air.
- Left as they are: points 7 to 13 of the review's second list.
