# Rolling Mill G1 to G3: the one review

All three follow their mockups and the brief closely in outline, fullness, colour and finish, and they read at game distance: the glowing snake, the flywheel and arches, the teal motors, the white hoods and the yellow crane all survive in the far version. Nothing hangs in the air. Five things must change before the installation, all small.

- **G1: good.** No MUST of its own, only the shared one (1).
- **G2: good.** One MUST of its own: the white zinc (4).
- **G3: good.** Three MUST of its own: the flickering duct ends (2), the blocked ladder (3) and a small stovepipe (5).

Places are plot metres (x east, y north from the south-west corner), z is the height. Lines are those of `tools/blender/rolling_mill_builder.py`; "script" is `scripts/rolling_plant_model.gd`. *Measured*, *calculated* and *estimated* are marked.

## MUST

1. **All grades: the arriving cold length slides into the one already lying there.** Cold end of the rack, x 7.9 to 9.8, y 0.95 to 5.85, z about 0.4 to 1.2. Every 4 s, from about t 3.0 to 4.0, two beams merge into one, and at G3 two sheets flicker in each other. Seen at 3.0, 3.2 and 3.35 s. The waiting length is part of the fixed yard (lines 316 to 320), so it cannot make room (script, line 109).
   *Do:* take `pocket(kind)` out of line 320 and give it a part of its own, `<Group>Pocket`, in `goods_parts` (line 259). Add "Pocket" to the list in script line 140 and to `dress` in line 156. After script line 109 let it sink below the arriving length between about t 3.0 and 3.5 and return at the wrap, where both coincide. Depth, estimated: 0.36 m frames, 0.10 rebar, 0.06 sheet. It should cost no extra draw, because the yard then loses its `Rolling_Goods` surface (calculated).
2. **G3: both ends of the smoke duct over the stands flicker in patches.** x 3.55 and 17.75, y 14.1, z 6.05 to 6.75. Line 947 draws an end cap in the same plane where the duct of line 945 already closes itself. Seen close up.
   *Do:* delete line 947.
3. **G3: nobody can climb the ladder to the oil unit's deck.** Ladder at x 12.10, y 19.15 (line 964). The cooling-water pipe (line 1013) crosses at x 12.35, z 3.9, 0.25 m in front of the rungs. Seen, and calculated from the code.
   *Do:* carry the pipe past the ladder low down and take it up behind: after `(19.76,20.50,.65)` go `(10.8,20.50,.65), (10.8,20.50,3.8), (10.8,18.35,3.8), (10.8,18.35,4.56)`. By my figures this clears deck leg, beam, table and furnace; run `collisions.py` afterwards.
4. **G2: the zinc bath is white ice.** x 0.65 to 7.55, y 0.55 to 1.85. The brief asks for "smooth silver skin with soft crystal patches, no white ice". Measured on the stage: model about (228, 239, 241), mockup (190, 200, 207) and (178, 189, 197).
   *Do:* line 125, colour `cfd3d5` to about `8f969a`; line 140, `make(ZINCB, (1,1,1), .35, .20)` to about `.70, .28`. Aim at 170 to 200 on the stage; the values are estimates. The builder must have `rolling_zinc_color.png` painted anew, or the old picture stays.
5. **G3: a small capped pipe stands on the filter house's roof and reads as a stovepipe.** x 13.2, y 17.0, z 10.55 to 11.12, 0.20 m thick. The brief: "No chimney and no stovepipe at any grade, however small." It shows in the ordinary front view. The mockup has only a thin rod there.
   *Do:* line 960, delete `bright_up((13.2, 17.0, 0), ...)`, or put a thin rod of about 0.03 m radius in its place.

## LATER

1. G1 climbing turns: the corners of the pieces sink below the roller line by up to 7.8, 9.9, 12.4 and 13.5 cm in sections 1 to 4 and stand up to 16 cm above it at the crests (measured, 161 moments). `build.md` says "slightly". Hardly visible in pictures. Take heading and height from both ends of the piece instead of ±0.25 m (script, lines 76 to 88).
2. All grades, carrier: its beam ends stick out over the pocket and the last length passes through them as it drops. Start the beams one pitch further east (line 393: `a` at 9.30, not 9.30 less one pitch).
3. G3 finishing stand (x 17, y 9.6): the lower thin roll lies 13 cm below the sheet and inside its backing roll. Line 989, `(z-.26,.13)` to `(z-.13,.13)`.
4. G1 tank pipe: starts 8.5 cm outside the tank's shell (calculated). Line 579, x 14.40 to 14.60.
5. G3 oil lines: the first hose (x 3.58) hangs 17 cm beyond the start of its pipe (x 3.75), and the thin pipes end open. Line 965, start at about 3.55 and close the ends.
6. G3 sheet stacks: paler and flatter than the mockup. Lines 304 to 306, tones about ×0.8 (estimated).
7. G1 beams: bluish grey, about (101, 106, 110), where the mockup is a warm dark iron, about (90, 81, 74) (measured over an area, shadows included).
8. Beam joints read as joints near, with end plates, gussets and bolts. At game distance the cross looks like a star, and at G1 the plates hardly differ from the beams (lines 283, 291 to 293).
9. G2 and G3 furnace table (lines 798, 813 to 816): its rollers stand about 0.2 to 0.29 m above the main table at G2, less at G3 (calculated). The ingot in the furnace mouth never moves, and glows even when the metal is lead.
10. G2 water pipe into the cooler (17.8, 19, 5.36), lines 819 and 923: no flange where it enters.
11. G3: the water pipe along y 20.5 lies at knee height across the way to the ladder. It stays so after fix 3.

## Drawing cost

Measured in Forward+ with a real window; the sun's shadow comes on top.

| | G1 | G2 | G3 |
|---|---|---|---|
| Near: objects → draws | 71 → 43 (+38) | 67 → 39 (+34) | 71 → 43 (+38) |
| Near, without the 36 pieces | 35 | 31 | 35 |
| Far: draws | 38 | 37 | 41 |
| Three copies, near | 59 | 55 | 59 |
| Three copies, far | 50 | 49 | 53 |

**The 65 to 69 surfaces are not 65 to 69 draws.** The 36 travelling pieces share 5 meshes and one material and cost 8 draws, also with the script running. No rework is needed before the installation. Cheapest savings, all calculated:

- Low and top shafts from one mesh through `draw.once` (`couplings23`, `shafts1`): 1 draw at G1, 2 at G2 and G3.
- One material for each fan, hub and blades together: 2 at G2, 5 at G3.
- In the far version, shafts into the fixed model: 3 to 4. Blade and pusher with one material each.
- Fold the tiny surfaces of the fixed model into others: `Salvage_Black`, `Drawing_Glare`, `Salvage_Zinc`, and the 16 triangles of `Advanced_Enamel` at G1.

RunA, RunB, Rack and Last must keep materials of their own, since each cools by itself.

**For the installation:** `_remake` in `scripts/shared_finish.gd` keys its copies by the mesh's name. If the pieces ever get a CARVED entry, or a coat laid along the grain (timber, boards, slate), each gets a mesh of its own and the sharing is lost.

## The way of the metal, drives, water and smoke

The metal's way is whole: furnace, table, stands, turns, cut or finishing stand, run-out, rack, yard. The rolls, gears, belt and both lanes of the two-high stands turn the right way (worked out from the code). Smoke goes into the air at G1 and through a square duct to the open flange on the west edge at G2 and G3, as the owner asked. There is no chimney, apart from the stub in MUST 5. The faults in pipes and ladder are those listed above.

## Moving parts, middle and far versions

- Clearance over the whole 8 s loop, 16 moments: 37, 20 and 20 pairs touch, as `build.md` says. The flywheel touches only its shaft and bearings; the rest are rolls, bearings, blade guides and goods on their supports.
- Pieces reach at most 0.55 m from the middle of the table, the rim is at 0.65 m. At G2 and G3 they never sink.
- The middle and far versions keep the outline and the glow (judged from `lod.jpg`).

## What I checked in `build.md`

- Confirmed: near triangles 88,358, 81,311 and 80,937; surfaces 69, 65 and 69 near and 65, 64 and 68 far; 0 parts in the air; 328 places cut at G1 and 208 at G2; the touching pairs. I read the lists of cuts: apart from the LATER points they are joints, parts set into each other and goods on rolls. The list does not show the MUST points; those came from pictures and code. The lines of one goods group against another mean nothing, since the groups never show together.
- Not repeated: middle and far triangle counts, the rest-pose test, the 15 pairs of goods and metal, the loading of the second file.

## Not judged

- The running game: night, snow, neighbours, exposure, frame time.
- The motion as a film; I saw single moments and measured the rest.
- How my fixes look. None was tried.
