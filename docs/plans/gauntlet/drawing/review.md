# Drawing & Extrusion, grades 1 to 3: the one review

All three follow their mockups and the brief shape by shape, and each grade reads as the bigger brother of the one before. Outline, proportions, finish and fullness are right. The wound coils and the harp can be read at every distance, crane beams are yellow, motors blue or teal, nothing leaves the plot and nothing hangs loose.

- **G1: good, no MUST.** The best of the three: many old paints, timber, a gear and chain one can follow.
- **G2: good, one MUST** (a door in the air with a pipe through it).
- **G3: good, three MUST** (blind roof windows, a cabinet over the roof's edge, a robot in terracotta).

All four are small changes. Places are plot metres (x east, y north), z is height. Lines are those of `tools/blender/drawing_plant_builder.py`.

## MUST

1. **G2, pump house, west wall (x 10.99, y 6.0 to 6.9, z 6.05 to 8.05): a door opens into the air six metres up, and an oil line runs through its leaf** (y 6.75, z 6.42; the second line passes 15 cm beside the frame). No platform, and no such door in the mockup. The pumps are reached by the ladder and the open bay anyway.
   *Do:* line 652, delete the last call, `door((x0+.04, 6.9), (x0+.04, 6.0), …)`.
2. **G3, rear roof of the hall (x 6.0 to 7.3 and 7.75 to 9.05, y 8.8 to 9.5, z 4.6 to 5.7): the two roof lights are flat grey slabs with a frame.** The owner's rule: a roof window is a real hole with clear glass and something behind it, never a slab. Seen from the rear only.
   *Do:* delete the loop in lines 798 and 799; the plated roof behind it is complete.
3. **G3, platform of the tower (x 12.55 to 12.82, y 7.02 to 7.78, z 12.6): the tall cabinet stands 27 cm over the edge of the flat roof.** The slope falls away beneath it, with an open gap of up to 40 cm. Seen from the north and west.
   *Do:* line 883, in `case(x-.30, x+1.75, 7.02, 7.78, …)` the first level `(zp, 0)` becomes `(zp-.42, 0)`. The body then reaches down into the slope. Do not move it: the gearbox needs its width.
4. **G3, robot behind the glass (x 8.2, y 5 to 6, z 5 to 7.7): it reads as terracotta, not as orange.** Middle colour on the picture 176, 120, 86 from the front right and 162, 118, 87 from the front left; the mockup's lit parts are about 231, 151, 93. Terracotta is ruled out, and this is the telling part of the grade.
   *Do:* a material of its own beside `DIM` in line 90, white, roughness .5, with a faint light of its own of about (.20, .07, .01). Use it instead of `COAT` for the orange parts in `link3` (lines 829 and 830) and `rail3` (line 840). `ORANGE3` (line 826) to about `f57d1a`. The light values are my estimate: photograph from `30/36` and `-30/20` and aim at 220, 135, 60 or brighter.

## LATER

The first seven cost a line or less each and could go into the same build.

1. **G3, north door of the tower (x 14.6 to 15.2, y 8.2):** it opens straight against the goods line, 0.3 m away. The east door is enough. Line 869, delete `door((15.2, y1), (14.6, y1), …)`.
2. **G2, last die at the east pane (12.22, 1.63, 2.0):** the ring is empty, and the wire goes through the glass 20 cm beside it. Line 689, for the east end use `(X[4], 1.50, 1.845)`. G3 has the same fault by 4.5 cm only (line 851, y 1.35).
3. **G2, first die post (x 3.98, y 1.5 to 1.8):** the west pane runs through it. Line 688, two panes, one on each side of the post.
4. **G2 and G3, dark bands round the bodies:** a white upright slit at every cut corner, full height. Line 531, after `gran.belt`: one upright `rod(COAT, …)` at each corner of `rows_`, from `z0` to `z1`, about `out*1.7` wide. Leave the shared kit alone.
5. **G2, rear louvre of the pump house (x 11.4 to 12.6, z 6.6 to 8.6):** the dark post at x 12.05 shows through its slats. Line 652, `(11.4, 12.6)` becomes `(11.25, 11.80)`, the flat wall between corner and post.
6. **G1, water tub (z 0.34):** the lowest ring crosses itself, and a cream sliver hangs out beside a foot. Line 452, the cut `.38` becomes `.20` for the rings at `.34` and `.20`.
7. **G1, way to the drive house ladder (12.04, 6.7):** it can be reached, but only sideways through 0.39 m between the house's north posts and the goods line. Lines 378 and 379, `y1-.10` becomes `y1-.25`, and the braces in line 381 follow; then it is 0.54 m. The yard between drums and draw bench is closed to anyone wider than about 0.3 m. Three window frames in the rack instead of five (line 491, rear posts moved up to them) open it 0.7 m wide from the east.
8. **All grades, cooling water** (tub, trough, bath): no way in and none out. A thin pipe with a tap and a drain with a valve each.
9. **G1, drums:** nothing shows what turns them. A small old blue motor behind the bed (about x 7.7, y 3.5), in `drums1`, line 284.
10. **G3, copper rod:** it begins in a dark box in the gallery (x 3.2 to 3.4), with 0.43 m of open air to the hall it comes from. A closed duct between the two at about x 3.3 to 3.5, z 0.7 to 1.0, just under the glass, in `drums3`, line 847. At G2 rod and finished coils have no conveyor or crane either; the approved mockup shows it so.
11. **G3, rubber line:** the hopper (z 17) has no feed pipe and the curing pipe no steam line. Two short pipes from the cabinet, `rubber3`, line 885.
12. **G2, on the press table (8.2 to 8.6, 5.2 to 6.1):** the dull red billet ends look like dark red puddles. Line 606, fewer and in grey steel.
13. **G1:** the west hoist ends at y 8.49, just short of the goods line at y 9. **G2 and G3:** door sills 0.45 to 0.65 m above the slab, without a step.

## The way of the goods

Followed from edge to edge: billet and rod through press, bench or loader; wire through die and drum in turn, over the harp to the coil, at G3 on through rubber head and curing pipe to the reel; plastic from the hopper to the water. Every step has a machine that could do it, except for the gaps named above.

## Moving parts, middle and far versions

Three moments of each cycle photographed, and the clearance and motion checks run again. Drums touch nothing, wheels only their shafts, the robot's joints stay together, every loop closes. Drums and wheels turn the way the wire runs. One touch is missing in `build.md`: G2's loader grazes the two posts of its slide by 2 mm when it is lowered (line 586, `ZP-.97` to `ZP-.99`); nobody will see it.

Middle and far versions of all three keep outline, colours, coils, drums and harp. Far, G2's dryer loses its bent pipe; good enough there.

## What I checked in `build.md`

- **Right:** all nine triangle counts to the last one, the moving parts and their times, nothing hanging.
- **The list of cuts:** run again and read through; only the points above are real.
- **Known to the builder, but worse than he writes:** "the wire leaves the drum guard of G2 and G3 straight through the end pane; no slot is drawn". There is a ring for it, only in the wrong place (LATER 2).

## Pictures

The builder's sheets, the three mockups, 48 close views and 24 of moments, versions and rear sides, in the scratchpad's `gauntlet/drv` folder. The walking plans are `reach1.png` to `reach3.png`: green can be walked 0.6 m wide, yellow 0.4 m.

## Not judged

- The running game: night, snow, neighbours, frame time, flicker, and whether coils and billets glow while work stands still.
- Motion as film; I saw still pictures and figures.
- Whether my changes look right: none was built. Points 2 and 3 are measured, the colours in point 4 are estimated.
