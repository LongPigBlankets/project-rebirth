# Settling Tank: review of the finished model

*28 December 2026, one reviewer, look and engineering in one pass. Nothing in the model was changed.*

**Result: three faults to mend, all small.** Both grades read at once as a settling tank, follow their mockups in outline, layout and colour, and fill their plots.

Close-ups: `/private/tmp/claude-501/s/259892951655/scratchpad/gauntlet/st_close_1.jpg` to `st_close_23.jpg`. Views are turn/tilt/width/x/height/z.

## MUST

1. **G1 and G2: the water turns into a white disc against the sun.** Place: whole basin, centre (11, 9). With the camera facing the sun, G1's basin is plain white, and G2's nearly so: mud cloud, ripples and inclined plates are gone. It starts about 20 degrees to either side as crumpled silver foil. At G1 the wet patches of the slab burn out as well. Players turn the camera freely and the sun moves, so they will meet it.
   *Fix:* raise the roughness of `Settling_Water` (0.24) to about 0.5 and of G1's `Settling_Stains` (0.34) to about 0.6, in `finishes_()`. These values are my estimate, not tried. Check at 142/48 and 30/36.
   *Pictures:* `st_close_20.jpg`, top row; `st_close_23.jpg`, top row. Seen in the photo studio (sun 1.5); the game's midday sun is set up to 2.3 before its look settings, so I expect the same there.
2. **G1 and G2: both sand filters have an open hole in the top.** Place: (19.2, 17.9) and (19.2, 19.45), top of the dome, 20 cm wide at G2, 12 cm at G1. A pump presses water through these vessels, so it would shoot out. At G2 the dark hole shows in the normal front view.
   *Fix:* a bolted blind cap on the neck, as on the closed drum, at most 0.15 m in radius so that it clears the safety valve. In `sand_filters()`.
   *Pictures:* `st_close_15.jpg`, first two; `st_close_16.jpg`, second.
3. **G2: the end walls of the hopper under the press flicker in a chequered pattern.** Place: x 5.08 and x 10.2, y 20.4 to 21.6, z 1.6 to 2.8; seen from the west, and from the east through the press's last window. Inner and outer wall lie in one plane, because the inner one is moved only downwards. At G1 the same walls show the black inside colour instead of old plate. The smallest of the three.
   *Fix:* in `hopper()`, move the inner wall 2 to 3 cm towards the middle instead of 1 cm down.
   *Pictures:* `st_close_12.jpg`, second (G2) and third (G1); `st_close_11.jpg`, second.

## LATER

- G1, G2: the water over the weir is a row of white wedges and looks like teeth; thinner and more broken would do.
- G1, G2: the scum in the trough is square yellow chips; round and uneven would do.
- G2: the outer ribs of the concrete basin are thin and partly vanish, so the wall looks patchy; the mockup has clear ribs.
- G2: the ladder of the cased unit (14.75, 22.4) ends at a fan hood, with too little room to step off.
- G1: a post of the wash pipe (14.95, 24.45) hides the switchboard's third gauge from the front.
- G1: rust on the hinged plate (3.0, 10 to 11.5) and on the end of the spare plates is blurred.
- G1: the fine grain of the bridge's boards shimmers slightly close up.
- G1, G2: no power line comes in from outside to transformer or cased unit.

## Looked at and in order

- **Streams:** each one followed in brief, builder and pictures from inlet to outlet. Apart from the two filter tops, every pipe I saw begins and ends in something, and the valves stand before the joints.
- **Bridge:** in the builder, both arms are the same arm turned by half a circle; rakes push inwards, scum boards outwards, for a counter-clockwise turn. For the clearance through the whole turn I rely on the figures in `build.md`; I did not run that test again.
- **Rest:** nothing seen that floats or overhangs the plot; no terracotta, no purple; medium and far versions keep outline and colours.
