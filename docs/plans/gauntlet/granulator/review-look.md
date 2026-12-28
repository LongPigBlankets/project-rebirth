SEND BACK

# Granulator: review of the look

Places are plot metres: x east, y north, z height. My pictures lie in `/private/tmp/claude-501/s/259892951655/scratchpad/gauntlet/rebirth-module/photo/` (`glk_*`; the view after each name takes them again with `module.py photo`) and, for the three versions, in `/private/tmp/claude-501/s/259892951655/scratchpad/gauntlet/glk/`. Light values are measured in the pictures, 0 to 255. Functions are those of `tools/blender/granulator_plant_builder.py`, unless named otherwise.

Outline, proportions, drum, ducts, cyclones, lift and rear follow the mockups, and the steel has its broad bands. G2 reads as the better G1. What fails is what one sees through the glass at the front of G2, and the product itself from close by.

## Must

1. **G2, cradle casing (x 4.35 to 12.95, y 1.0, z 1.25 to 2.7): the band of glass shows an empty box.** It is 8.6 m long, at the very front, and the largest thing G2 adds there. Behind it stand pale trestles with crossed braces before a pale blue-grey back wall (139, without any gradient), so the glass reads as pale blue boards. The rollers the brief wants to see lit there are not behind the glass: they turn at z 2.2 to 3.3, behind the closed white head (z 2.7 to 3.35). From the game's 36 degrees only what lies below about z 2.0 can show through the band. The west roller peeps over the edge, the east one is almost hidden.
   Right: cut the head away at both roller stations (about x 5.1 to 6.5 and 10.9 to 12.3), so that rollers and tyres stand in plain view, as in the mockup. Behind the glass: closed, solid pedestals instead of the braced trestles, a dark back wall and floor, lamplight on the pedestals, and one or two real things such as the oil unit for the bearings with its pipes. (`casing2`, `trestle`, `cradle`)
   *Pictures: `glk_d_2`, G2@30/36/9/-0.5/2.5/7; `glk_c_0`, G2@20/12/6/-2/2.5/8; beside the mockup in `../../glk_cradle.jpg`.*
2. **G1 and G2, the loose product is not round, and on G1's screen it is burnt out.** The granules are the accent of the set.
   - The single grains are six-sided double points. In the fall from the lip (x 13.6 to 14.3, y 2.3 to 4.2, z 2.6 to 3.4) and along the edges of heap and screen they show as small white diamonds and hexagons, already at a view 9 m wide. Right: balls with 20 faces, or two rings between the poles, at least for the falling grains and the uppermost ones. That costs about 1,000 triangles for the falling grains; G2 has 2,300 to spare. (`ICO`, `ICF` and `grains` in `plant_kit.py`, new in this set; `falling`, `granules`)
   - On G1's open screen (x 10.4 to 13.0, y 6.75 to 8.55, z 13 to 14) 63 per cent of the grain surface is pure white, 250 or more; it reads as a white patch with black specks. The heap in the hood stays at 235 and shows its grains well. Right: the same lightness on the screen, about a tenth darker. (`screen`)
   *Pictures: `glk_a_0`, G1@30/30/9/5.5/4/5.5; `glk_a_1`, G1@60/20/6/5.5/3.8/5.5; `glk_e_5`, G1@30/36/4/2.6/12/1.5.*

## Should

1. **G1 and G2, glass hood (x 13.35 to 15.6, y 1.55 to 5.45, z 2.1 to 2.6): the heap does not read as a heap.** The grains cover the hopper from wall to wall, so from the game's distance bed, fall and heap are one white speckled field beside a white drum. Right: take out the flat floor of grains and leave the steel slopes of the hopper, in shade, visible all round, most of all in the north and south; then the broad heap keeps its height and stands out. (`granules`: the sheet laid at the foot of `HEAP`)
   *Picture: `glk_d_0`, G1@30/36/5/5.5/4/5.5; beside both mockups in `../../glk_hoods.jpg`.*
2. **G2, fluid bed (x 5.2 to 11.75, y 11.75 to 14.25, z about 5.7): the grains look like torn white paper hanging behind the window.** The sheet ends 12 cm before the panes in a jagged, wavy edge, there is nothing below it, and at both ends and at the dividing wall one looks past it. In the far version it ends slanted, well before the corners. Right: carry the bed to the walls and down below the sill, with a calm edge along the glass; the bubbling belongs in the middle of the surface and in the loose grains. (`bed2`)
   *Pictures: `glk_e_0`, G2@210/36/4/-1.5/4.6/-5; `glk_c_2`, G2@200/20/6/0/4/-4; `../../glk/lodc.jpg`, third row.*
3. **G1 and G2, glass hood: the panes have no reflection, and what stands behind them on the north side is a flat slate board.** The wall at y 5.4 is one even grey (139 to 140 over most of it), with a grille pasted on. The mockups have soft light streaks on the panes and dark depth behind. Right: one soft, slanting light streak on the south and south-east panes, and on the inside of the wall sheet joints and a gradient that darkens towards the roof. The same streak would help the cradle's band. (`see`, `east_hood`; materials `LIT` and `CLEAR` in `finishes_`)
   *Pictures: `glk_d_0`; `glk_e_6`, G2@0/25/6/4.6/3.8/6.*
4. **G1 and G2, bolts on the flanges are black thorns.** They are three-sided points that stick out of the rim, so the collars of the silo's chute (x 13.2 to 14.95, y 13, z 10 to 12.2 at G1), the big ducts, lift head and cyclones look like studded dog collars; the rivets on the drum's seams are rows of small triangles. The Contactor and the Electrolyser have low, flat heads. Right: low four-sided heads in the flange's own dark steel, at most half as high; fewer of them pays for it. (`bolts`)
   *Pictures: `glk_d_8`, G1@30/25/3/5.3/11.5/-4; `glk_c_3`, G2@30/30/6/6.4/13/-4; compare `glk_d_9`, Contactor G3@30/25/5/0/13/0.*
5. **G1 and G2, gear ring and pinion (x 8.3 to 9.05, y 1.5 to 2, z 3 to 5.5): single teeth flash pure white beside black ones,** like piano keys (up to 254; 11 per cent of the pinion). When the drum turns, tooth after tooth will flash there, at the very front. The colour is dark enough; it is the polished finish on flat faces. Right: a duller material for the teeth than for the tyres, so that the brightest tooth stays below 200. (`gear` in `plant_kit.py`, called in `drum` and `pinion` with `SLEEK`, roughness 0.34)
   *Picture: `glk_d_3`, G1@30/36/10/-1/4.5/5.5.*

## Could

1. G1 (open) and G2 (behind glass), springs under the screen: stacked black double cones, like turned table legs. A slim steel coil or a few flat rings with gaps between them; they are what says "vibrating". (`spring` in `plant_kit.py`) *Picture: `glk_d_7`, G1@30/25/3/2.6/11.3/2.*
2. G2, round window of the coating drum (5.45, 14.25, 2.03), the only sight of a new machine: from the rear view the safety valve and its pipe on the air vessel (3.95, 17.1) stand exactly before the grains. Turn the outlet to the west and set the vessel a little aside. (`air`) *Picture: `rear_g2.jpg`.*
3. Far version, both grades: the drum's knockers turn into flat squares, some almost black, some pale grey, like a chequer. Eight-sided and in a dull paint, so that all keep one dark grey. (`drum`) *Picture: `../../glk/lodc.jpg`, first row.*
4. `lod.jpg` was taken without the game's finish, so its drum looks burnt out (about 17,000 pure white pixels against 10,000 with the finish). Take it again with the finish before the owner sees it.

The middle version loses nothing but the ladders' cages. I found no flickering faces in the still pictures; I did not see the drum in motion.
