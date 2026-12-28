# Condenser, grades 2 and 3: the one review

**G2 passes; nothing serious.** It follows its mockup shape by shape, fills its plot, and its tubes read as tubes from the game's distance.

**G3 has three points to mend, all on the tents,** and all quick. The outline is the approved one: two tents in one body, the shared plate with fins running over it, rounded bodies, both bent windows, collars and guards like those of the Compressor G4. But the fins, which the owner asked for twice, run together into one pale surface.

Places are plot metres (x east, y north), z is height. Lines are those of `tools/blender/condenser_plant_builder.py`. I tried every change under MUST, "Numbers" and LATER 1 and 2 on a copy outside the repository: they build, G3 near falls from 128,411 to 127,931 triangles, middle and far stay the same, and the picture comes very close to the mockup (`cnr_h.jpg`: mockup, now, tried).

## MUST (G3 only)

1. **The fins do not read as separate, and rungs cross them that lead nowhere.** Three thin tubes a bay lie across the fins (z about 7.1, 8.4 and 9.6). They join no header, end as open, hollow stubs 15 cm outside the last fin (from the front at x 10.0 to 11.2, y 1.3), are in neither the mockup nor the middle version, and turn the fins into a grid.
   - Delete lines 477 to 479. That frees 480 triangles.
   - Shade the fins after the table below.
2. **The dark sheet under the fins sticks out below the rounded front and rear plates** at all four lower corners, as a thin sharp wedge (x 0.6 and 11.4, y 1.05 and 11.95, z 6.2 to 6.6). It spoils exactly the rounded edge the owner asked for, and shows in the middle version too.
   - Line 420: `y0-.05, y1+.05` becomes `y0+.12, y1-.12`, so that the sheet ends inside the plates.
   - Line 417: the first two radii `.42, .42` become `.30, .30`.
3. **The bright rod round each front plate runs through the fans' collars** on both sides and below (fan middles x 3.3 and 8.7, z 7.87; the rod lies 1.51 m from the middle, the collar reaches 1.56).
   - Line 423: `front3(-.16)` becomes `front3(-.05)`; the rod then follows the plate's edge, as in the mockup.
   - Line 176: both `R+.20` become `R+.17`.

## Numbers for fins and fans

Brightness of 255, measured on the right tent and its fan, now and tried in the same light (darkest 5 %, lower quarter, middle, brightest 5 %):

| | Mockup | Now | Tried |
|---|---|---|---|
| Fins | 60, 79, 96, 157 | 84, 113, 126, 197 | 70, 81, 96, 172 |
| Fan blades | 7, 38, 90, 219 | 28, 78, 139, 191 | 29, 63, 112, 191 |

The flanks and roots are too light, so the bright rims have nothing to stand against. Depth and thickness are right.

| Line | What | From | To |
|---|---|---|---|
| 33 | `ALU` | `acaeab` | `9c9a95` |
| 123 | flank to rim | `.58+.48*(1-abs(s))` | `.45 if far() else .32+.84*(1-abs(s))` |
| 475, 476 | root of the fins | `.20`, `.16` | `.05`, `.04` |
| 453 | front and rear panel | `.20 if d == 0 else .54+.52*(1-abs(u))` | `.05 if d == 0 else .45 if far() else .32+.84*(1-abs(u))` |
| 431 | beams between the bays, else the palest thing there | `.42+.62*…+.55*…` | `.24+.32*…+.40*…` |
| 420 | sheet under the fins | `1a1e20` | `0d0f10` |
| 199 | blades, at G3 only | `.48+.42*(u+1)/2+.20*s` | `.06+1.04*((u+1)/2)**1.6+.10*s` |
| 202 | hub, at G3 only | `b5b2aa`, cap `a3a19a` | `868a8b` for both |

The far version needs its own value because its fins have no rim. The fins come out darker than the brief's "pale satin aluminium"; I followed the mockup, which the owner approved. For a paler look raise `ALU` alone, not the flanks. The exact replacements stand in `cnr_changes.txt`, in the scratchpad's `gauntlet` folder.

## LATER, the cheap ones first

1. **G3, branch pipe behind the tents:** the flange at (6, 13.13, 9.5) touches the rear panel's fins. Line 576: `flange((6., y, zb)` to `(7.5, y, zb)`. Tried.
2. **G3, solvent vessels:** their bolted foot rings overlap by 8 cm. Line 563: `4.50` to `4.40`. Tried.
3. **G2, reserve pump:** its motor is grey; the owner's motors are teal or blue. Line 355: `5a6368` to a dull blue such as `41627a`.
4. **G2, column ladder (9.6 m):** no safety cage; the Compressor's review asked for the same. Line 329: last value of `con.rung_way` to `True`, then check it against the east edge.
5. **G2, fan:** give the blades the same gradient and hub as G3 (drop the grade from lines 199 and 202). The mockup's are metal, the model's cream.
6. **Both, inlet vessel (2, 15):** it catches drops, but nothing leads them away. One low pipe south to the condensate tank, in `inlet2()` and `vapour3()`; at G3 between x 2.0 and 2.7, clear of the pipe at x 3.
7. **G2, catch pot (8.62, 11.2):** its pipes lie at z 1.32 and 1.62, the drum's liquid stands at 2.53. The pot would fill from the drum, not drain into it. A small pump, or both pipes above 2.6.
8. **G3, solvent:** both pipes to the tower hang on the eastern vessel; the western one is joined only at the top, so no liquid reaches it, and no pump lifts the solvent to z 5.75. Take the upper pipe from the western vessel and add a small pump.
9. **G3, cold machine (8.2 to 10.9, 17.0 to 17.9):** it makes cold and has nothing to give its heat to. A grille or a small fan on its roof.
10. **G3, coolant:** no valve on either pipe; G2 has two. On the upright pipes, about z 1.4.
11. **G3, `gas_out`:** the pipe leaves the tower's foot without a flange on the wall. `pipes3()`: a `tongue` at x 11.75.
12. **G3, frosted plates:** near they match the mockup (middle 216; mockup 213); the middle version is darker (180), a small step when one zooms.

## Engineering

I followed every stream from edge to edge. Vapour, condensate from both eaves and the valley, tar and liquor, the gas that is left, coolant and electricity all have a way in, a machine that fits and a way out, except for points 6 to 9. No pipe hangs, slants or ends in the air apart from the stubs in MUST 1. The fans push air into the tents: blades and turning direction agree. Only G2 shows motors, one teal and one grey.

**Access is good.** I laid a plan through both models from z 0.42 to 1.80 and walked a person 0.6 m wide through it from all edges: both ladders of G2, the tower's ladder of G3, the pumps, the outlet valves and both windows of the drum can be reached. The walk along G2's eave is 0.45 m wide between pipe and railing: narrow, but passable.

## Materials, motion, distance

- No terracotta, brick or purple; amber only behind the drum's glass, blue only behind the tower's. Stainless steel is dark enough, with clear bands. Beside Compressor G4 and Contactor G4, G3 is of one family.
- Fans and liquids seen at rest and at two moments (G2: one for each): the fans clear collar and guard, no edge of the liquids' picture shows.
- Middle and far versions keep outline, colours, fans and windows.

## `build.md`

Right: all six triangle counts, both heights, nothing outside the plot. Not right: "no pipe end left open" (the audit does not follow the cross tubes) and that all remaining cuts are meant (rod through collar; flange on the rear fins).

## Pictures and what I did not judge

About 60 views, `cnr_*.jpg` in the scratchpad's `gauntlet` folder; `cnr_h.jpg` first, `cnr_walk.png` for access. **Not judged:** the running game (night, snow, neighbours, flicker of the dense tubes and fins, frame time), starting and stopping of the motion, the collision and clearance checks on the changed copy, LATER 3 to 12 in a build.
