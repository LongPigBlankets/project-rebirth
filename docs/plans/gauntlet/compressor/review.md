# Compressor, grades 2 to 4: the one review

All three follow their mockups and the brief shape by shape: outline, proportions, colours and finish are right, and each grade reads as the bigger brother of the one before. The four fans fill the funnel's mouth, level with the rim, and are the first thing one sees from the game's view at every distance. The wheel is plain at every grade and the glass is clear. Round steel shines, and G4's flat steel has its dark and bright bands. At G4 the front right snail is plain and the one behind it half hidden by its own pipe; the two in the west hide behind the wheel and show only from the west and the rear, as in the mockup. I found no open pipe end, nothing over the plot's edge, no crooked pipe and nothing that hangs.

There is one serious fault, in the engineering. It does not show from the front.

Places are plot metres (x east, y north), z is height. Line numbers are those of `tools/blender/compressor_plant_builder.py`.

## MUST

1. **G3: nobody can walk to any ladder or to the only door.** The ladder to the house roof (8.05, 13.6), the tank's ladder (8.85, 13.4), the crankcase ladder (7.64, 9.35) and the door to the filters (7.8, 15.0) stand in yards closed by pipes at knee to chest height. I laid a plan through the model from z 0.4 to 1.8 and walked a person 0.4 m wide through it from all four edges: none of the four can be reached. The README has this rule from an earlier set ("no yard closed by pipes").
   - **What closes them:** the air line from the tank at z 1.4 along the whole east side (x 11.55); the low pipe at y 12.50, x 7.95 to 9.90, z 0.82; the intake pipe in the west (x 2.6, z 0.55 to 1.35). The door has only 0.65 m between it and the tank, less than its own leaf.
   - **Do:**
     - `SIZES`, line 26: `line` from 1.4 to 2.35, so that one walks under the east line. Its stands (`post`) grow by themselves.
     - `air()`, line 486: lift the cross-piece at y 12.50 over people's heads. The points `(9.90, 12.50, .82), (7.95, 12.50, .82)` become `(9.90, 12.50, .82), (9.90, 12.50, 2.35), (7.95, 12.50, 2.35)`.
     - `house()`, line 110: the door at G3 from y 15.0 to 16.85, north of the tank's widest point.
     - I tried all three in the plan: the ladders and the door can then be reached from the east edge by a person 0.5 m wide.
   - **Take G2 and G4 along in the same build.** They are not as bad. G2 is reached from the west edge only; `line` 2.35 in line 25 opens the east too. At G4 only the roof ladder (8.1, 13.5) is poor: one squeezes 0.4 m wide from the north. With `line` 2.35 in line 27 the east opens there too, still only 0.4 m wide; in line 498 bring the pipe down to 1.4 at (10.6, 5.35) before it enters the dryers' hull.

Nothing else.

## LATER

The first six cost a line or two each and could go into the same build.

1. **G3 and G4, heater drum (x 3.3 to 8.4, y 1.75, z 1.62):** steam comes in from below at x 5 and its water has no way out. `co2()`, line 471: a thin pipe with a steam trap from the drum's underside at x 7.0 straight down into the coolant pipe, which runs right below it (z 0.65).
2. **G4, switch cabinet (west edge, y 6.05 to 7.15):** the plate of the electric opening is 0.1 m wider than the cabinet and stands out into the air at its north side. `electric()`, line 504: y 6.10 to 7.30.
3. **G2, warm coolant into the finned block (x 3.95, y 13.0):** the blank plate sits 0.17 m higher than the pipe, so the flange hangs over its lower edge. It can be seen in the front view. `coolant()`, line 453: at G2 give `cap_plate` the height `zi`, not `zp`.
4. **G4, outlets of the two western snails (x 2.95, y 6.45 and 9.85, z 3.5):** the flange cuts through the thin start of the shell and shows as a broken ring from the west and the rear. The eastern ones do the same underneath (x 9.1, z 2.5). `turbo()`, line 345: last value of `snail_` from .55 to about 1.0, and in `air()`, lines 492 and 493, start the pipes at `z+.97` and `z-.97`.
5. **G3, two ladders in each other's way:** the tank's ladder stands 0.6 m in front of the roof ladder; a climber needs 0.7 m. `SIZES`, line 26: `climb` from 13.6 to 14.0 (the way to it is then 0.4 m wide). Leave the tank's ladder where it is, its free room ends just before the pipe at y 12.5.
6. **All grades, finned block:** its blades are so dark that the panels look like black holes, worst at G4 from the rear (brightness about 50 of 255; the intake below about 65, with plain slats). `block_()`, line 117: the slat colour `s` at G4 near the house's `5e6264`, at G2 and G3 one step lighter.
7. **G3 and G4, funnel:** it reads light grey, at G3 with a touch of green (147, 150, 142), where the mockup is off-white. G4's front right cut corner is a little greener than its neighbours too. The special tint for the two corners (`CORNER`) will be wrong as soon as the building is turned in the game. `main()`: `OX` at G3 a step warmer, `CORNER` closer to `OX`; `funnel()`: the plates about a tenth lighter.
8. **G2 and G3, tank ladder (8.7 and 9.2 m high):** no safety cage; G4's has one. `tank()`, line 387: last value of `con.rung_way` to `True`, then check it against the pipe at y 12.5.
9. **G2 and G3, the two dryer bottles (x 10.35, y 1.5 and 4.45):** they can be shut off by their valves but have no safety valve. `dryers()`, line 404.
10. **G3, carbon dioxide pump (0.75 to 2.75, 0.5 to 1.5):** three plungers and no motor that drives them. A small teal motor in `co2()`, line 462.
11. **G2 and G3, crankcase deck (z 4.55):** the railing is open under each cooler, and one passes there only bent, with about 1.3 m of height. `crank()`, line 294: close the gaps.
12. **G2 to G4, the pipe up to the finned block:** 6 to 8 m tall with no hold on the way (G2 (6.35, 11.55), G3 (7.95, 12.5), G4 (8.35, 12.62)). One bracket to the house wall halfway, in `air()`.
13. **G4, hull roof (z 5.2):** two manholes, no ladder and no railing. The mockup has none either.

I would leave the clean slab, the missing puddles and the missing rust as they are: from Tech Level 3 up there is no rust.

## The way of air and coolant

Followed from edge to edge at each grade. Air: intake house, large stage, cooler, small stage, finned block, tank, dryers, east edge; each of the two rows has its own cooler at G3 and G4, and the snails take air in at the middle and give it off at the rim. Coolant: front edge, pump, front cooler, second cooler, finned block. Carbon dioxide: west edge, pump, heater, front edge. All of it holds together except the heater's water above. Fan blades are set and turned so that they lift the air.

## Middle and far versions

I photographed G4's middle version and all three far versions; G2's middle version I saw in the builder's sheet, G3's not at all. Outline, colours, fans, wheel and snails stay. Far, the ladders become two bare posts and G2's tank loses its three dark hoops; good enough there.

## What I checked in `build.md`

- **Right:** the triangles of all nine versions, to the last one; the three heights; every opening with its tile and height; nothing outside the plot; no loose or slanted pipe (I ran the audit again, and what it lists are tees); the clearance of the moving parts (run again, the same touches: shaft in its seat, pulley on its shaft, rods in their glands).
- **Not quite right:** "ladders to the house roof, the crankcase and the tanks; a door to the filters": they are there, but at G3 out of reach. "One can pass" the towers on G4's platform: 0.4 m between tower and railing.
- **Read, not run again:** the list of places cut (124, 159, 160). I judged the places I photographed.

## Pictures

`review.jpg`, the front and rear pictures, the three mockups, and 24 new views: sheets `cpr_1.jpg` to `cpr_3.jpg` and `cpr_4_0.jpg` to `cpr_4_3.jpg` in the scratchpad's `gauntlet` folder. The walking plans are `cpr_reach.png` (from the front edge only) and `cpr_reach2.png` (from all edges); green is where one can go.

## Not judged

- Motion as such: wheel, belts, rods and fans starting, turning and running down. I saw still pictures and the clearance figures only. That the belts stand still while the wheel turns, and that nothing moves at the snails, is the builder's own remark.
- The running game: night, snow, neighbours, frame time, and whether the dark roof floors, 1.2 cm above the coat, flicker at a distance.
- G3's middle version.
