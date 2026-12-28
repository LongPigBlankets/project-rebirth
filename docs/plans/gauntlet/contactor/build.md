# Contactor: the build

Models `assets/buildings/contactor_plant/contactor_g1.glb` to `_g4.glb`, builder `tools/blender/contactor_plant_builder.py`, motion `scripts/contactor_model.gd` (called by nothing). This is the state after the pass on both reviews (stage 6). The pictures `front_g*.jpg` and `rear_g*.jpg` still show stage 4.

| Grade | Height | Near | Middle | Far | Parts that hang | Places cut | Pipe audit | Clearance (12 moments) |
|---|---|---|---|---|---|---|---|---|
| G1 | 13.5 m | 99,096 | 30,513 | 11,166 | 0 | 186 | 3 open ends, all meant: engine exhaust, outlets of two weighted valves | engine pulley on its own shaft |
| G2 | 16.3 m | 123,862 | 48,582 | 16,094 | 0 | 220 | no loose end | blower coupling on its own shaft |
| G3 | 20.3 m | 127,670 | 50,604 | 17,610 | 0 | 236 | no loose end | blower coupling on its own shaft |
| G4 | 23.5 m | 103,486 | 47,678 | 13,594 | 0 | 180 | no loose end | nothing touches |

Limits: 130,000, 60,000 and 22,000 triangles. The places cut (`collisions.py`) were read through line by line; what remains is pipes entering vessels, brackets on walls and edge beams, posts through decks, valves on their pipes and two foundations that join. No safety valve, fan or rail is among them, except where a valve stands on its own vessel and a fan on its own roof. Every ladder has 0.7 m of free space in front from foot to top. The `Port_` marks have not moved.

Blades of the fans, G2, G3, G4: cooler 2.9, 3.5, 3.7 m²; condenser 1.5, 1.5, 1.75 m².

## The look: what was done

**Must**
1. G1 cooler, two surfaces in one plane: done; the inner box stands back 3 cm on all sides of all three radiators.
2. G1 ducts, rust in rectangles: done; the picture runs along the pipe now, rust sits at the joints and along the underside. The ducts are also a shade darker.
3. G1 sheets: done; chips, narrow runs under every hoop and bolt row, the drum's lid in ten sheets with riveted straps and a rusty rim.
4. G3 tower steel: done; it runs from 49 to 146 of 255 in the front view, the mockup from 45 to 149.
5. G4 coal lock: done; moved to (3.66, 15.55) on a bolted plate. The small hood is gone.
6. G4 pump house and boiler house, splinters along the sill: done; no surface shares a plane any more.
7. G1 far version, missing riser: done.

**Should**
1. Rain: done; two sheets, one behind the other. Patterns 3.0 and 1.7 m, in the low windows (G1, top of G4) 1.04 and 0.79 m, because there is no more room above the glass. Drops are spread evenly, about one in five is 0.6 to 1.05 m long, the bars are half as thick.
2. G1 timber: done; grey-brown, every board its own shade, 40 boards on each lid. Vat, lid and platform measure within 15 of 255 of the mockup.
3. G1 foot of the vat: done together with engineering must 1.
4. G1 coal and engine: done; black-grey coal, a faded engine with cylinder head, ribs and plugs.
5. White and cream lids: done; one smooth sheet with rounder shoulders.
6. G3 skirts: done; skirt and vessel have the same number of sides.
7. Round ends: done; flat faces with a fan cover or bolts.
8. Large gas pipe: done; a pair of flanges on the level part and on the way down, the same on the column's bow; dark and bright band.
9. G2 back of the tower: done, with one difference: the manhole sits at the lower walkway (height 4.4), because the purple band fills the wall above the upper one.
10. Purple band in the far version: done; 2 cm proud, as many sides as the head.

**Could:** all five done. The boiler house has one kind of glass all round.

## The engineering: what was done

**Must**
1. G1 vat: done; posts, ring of head beams, three iron beams, boards. A flanged pipe with a valve leads from the vat's floor into the tower.
2. G1 drum vent: done; a weighted lever valve that blows outwards.
3. G2, G3 reflux drum valve: done; on a side branch at (8.6, 17.74), clear of the cooler.
4. G2, G3 condenser flange: done; the joint is at 7.95 m, both grades have the same two fans.
5. G3 cooler fans: done; four rings of 0.71 m, all inside the flat top and 2 cm apart.
6. G2, G3 sulfur gas pipe: done; it passes between the rails. The drum was lowered 18 cm for it.
7. G2 to G4 dosing pipe: done; straight east at y 1.12 into the inlet pipe. G4 has a small pump in that line.
8. G3 pipe at the column's foot: done at G2 too; it branches off the pipe from column to boiler.
9. G2, G3 coal screw: done; a blind flange carries the motor.
10. G3 two valves in pipes: done; one moved out to x 11.14, the other blows south, and the coal gas pipe is 20 cm higher.
11. G4 second stage: done; the liquid enters at 19.4 m.
12. G4 silo: done, see look must 5.
13. G4 balcony struts: done; from the wall to the edge beam.
14. Long uprights: done; G4 has a light truss at 18.3 to 18.7 m that holds the gas pipe and the riser. G3 has brackets at 11.8 and 14.2 m on the gas pipe (14.2 instead of 15.7, below the purple band) and at 11.8 m on the vapour pipe.
15. Missing safety valves: done; G4 column (on its vapour pipe), boiler house and twin columns (on their link), G2 drop catcher, G1 retort (on the header that joins both barrels).

**Should**
1. G4 condenser: done; two larger fans instead of a third.
2. G1, G2 water from the drum: done; a thin pipe west into the line at the tower's foot.
3. Valves that touch: done.
4. Ladder brackets: done; they reach the wall or a tie beam. The coal and boiler house ladders at G4 stayed in place, because there is no room to climb further along, and got a longer bracket on the side of the cut corner.
5. Pillar: done; turned from 203 to 208 degrees at both grades.
6. G4 pipe at the column's foot: done; on the middle line into an upright part of the foot, at 0.52 m.

**Could:** all done. The boiler's safety valve sits on the vapour pipe now, where nothing is above it. The return pipe at G4 runs in the middle of the tank, 18 cm lower, and the tower's lower ladder moved 25 cm along the walkway to make room. When work stops the drops slow down and fade.

**Found on the way and mended:** at G2 and G3 the wheels of the two filter valves stood in the filters' legs; they are lever valves now. The front ends of the dosing line's flanges touched the inlet valve.

## What changed in `tools/blender/plant_kit.py`

- Steel: `glow`, `shine`, `smooth`, `bright`. Neutral grey, a broad dark and a narrow bright band to the south and south-east. `plot()` hands these shapes and greys to the older builders' functions in memory only; their files and the installed buildings are unchanged.
- Shapes that replace faulty ones: `dome` and `lid` (smooth), `cover` (flat round ends), `motor_up`, `exchanger`, `upright` (one number of sides from skirt to lid), `stripe`, `steps` and `way_up` (brackets that reach a round wall), `old_tube` (rust along the pipe), thinner broken cracks in `ground`.
- New: `roof_fans` (as large as fits inside the flat roof, returns the blade area), `fan`, `glazed` (a house with a band of glass and no two surfaces in one plane), `wall`, `ribbon`, `on_dome`, `grey_timber`.
- Thin pipes and their flanges have fewer sides.
- The kit's own example still builds.

## Where the models differ from the mockups
- All: no people. Pipes, ladders and supports follow the approved draft where a mockup hides or blocks them.
- G1: no orange bottle. The blower stands 0.35 m further west and the riser moved a little, to free the ladder.
- G2, G3: the cooler's frame has short corner braces, because a long one ran through the pump motor. A ladder was added to the coal hopper.
- G4: the pump house ladder is on its north side, away from the liquor outlet. The twin columns' ladder has a cage. The blower wheel has nine curved blades instead of broad flat ones.

## Still weak
- The gasifier and the rear equipment at G4 come from the draft alone, because its mockup shows only the front.
- In the shade the steel still takes some blue from the sky.
