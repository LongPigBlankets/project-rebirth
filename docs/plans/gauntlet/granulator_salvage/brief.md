# Granulator, the new first grade (Tech Level 2): brief for the builder

![Free draft, front and rear, and all three grades](draft.jpg)

One grade on 18 x 18 m, 11 m tall. Owner, 28 December: the Granulator gets a first grade at Tech Level 2; the two finished models become G2 (Tech Level 4) and G3 (Tech Level 6). **Build it to the mockup** `docs/plans/granulator-salvage-g1-mockup.jpg` for finish, materials and detail, and to the draft `docs/plans/granulator_salvage_draft.py` for places and sizes; where they differ, the draft wins unless this page says otherwise.

**Files.** `tools/blender/granulator_salvage_builder.py`, built on `tools/blender/plant_kit.py`; model `assets/buildings/granulator_plant/granulator_salvage.glb`; notes in `build.md` here. Look at how the salvage models were made: `liquid_reactor_builder.py` (G1), `gas_reactor_builder.py`, `settling_tank_plant_builder.py` (G1). Do not touch the two finished Granulators or the shared kit.

**What it does.** Brine becomes wet salt in an open pan, a turning drum over a fire dries it into white grains, a screen sorts them. By hand and with recovered machines. Beside it, for old plastic, a shredder and a washing trough. It also dries Alkali G2.

**The mechanism: the turning drum**, an old riveted boiler shell patched from plates of many colours. Only the drum turns (tyres and gear ring with it): about one turn in 9 s, counter-clockwise seen from the east. The small toothed wheel, the pulley and the belt's motor turn with it if that costs little; so do the shredder's flywheel and the two paddle wheels (slow). Nothing else moves.

## Places, metres from the south-west corner (x east, y north, z over the ground, slab top 0.25)

| Part | Place |
|---|---|
| Drum | axis (4.4, 4, 4.15) to (12.4, 4, 3.65), radius 1.15; tyres at 9 % and 91 % of its length on two railway wheels each; gear ring at 21 %, motor and belt on a brick block |
| Fire chamber | brick, x 7.65 to 11.22, y 2.4 to 5.6; three iron doors south; the drum turns free in the gap between its walls, 5 cm at least |
| Feed box, west end | x 3.15 to 4.75, on timber posts; grain screw enters from behind; zinc pipe from its roof to the dust bin (1.75, 10.7), from there to the chimney (2.1, 13.8), 11 m |
| Grain house, east end | x 12.15 to 13.95, old bus windows with clear panes; behind them the drum's open mouth, falling white grains, a tin chute |
| Shaking screen | x 12.1 to 14, y 5.9 to 9.6, hung on four rods in a timber frame |
| Bucket lift | (13.05, 10.2), 8.8 m; buckets visible in its open front |
| Silo | (15, 13), radius 1.65, on legs; funnel, slide, open trough to the east edge at y 13 |
| Rain barrel | (16.3, 16.2) on a high stand; thin pipe to the washing trough |
| Salt pan | x 4 to 11.2, y 8.6 to 13.2, on brick walls; the smoke of the fire goes under it to the chimney |
| Heat channel | covered brick, x 12 to 18, y 10.66 to 11.34, from the east edge into a chamber beside the pan |
| Brine vat | (1.75, 5.9); pump beside it lifts the brine into the pan |
| Shredder | (16.1, 2.6), hopper, flywheel, belt, small motor; platform and ladder on its west side |
| Washing trough | x 15.35 to 16.85, y 4.5 to 8.3, two paddle wheels |
| Sack shed | x 5.6 to 12.1, y 14.6 to 17.6 |

## Openings (they end exactly at the edge, z over the slab)

`slurry_in` west y 3, liquid 0.65 · `powder_out` east y 13, bulk 0.8 · `heat_in` east y 11, heat 1.05 (not y 9 as at the higher grades: the screen stands there) · plastic is brought by hand to the heap in front, `solids_in` south x 13. No ammonia opening at this grade. Write the final places into `build.md`.

## The way of every stream

Brine: west edge, vat, pump, pan. Wet salt: raked to the east side of the pan, by hand to the grain screw's foot, screw, feed box, drum. Dry grains: out of the drum's mouth, chute, screen; the good ones into the foot of the lift, silo, trough, east edge; lumps go by hand back to the pan. Fire: chamber, under the pan, chimney. Damp air: feed box, dust bin, chimney. Plastic: heap, hopper, shredder, bath; flakes float to the north end and up the slope onto the screen's chute.

## Look

Everything recovered, 1960s to 1990s: old timber, grey-brown brick, rusty iron, zinc, and **metal in many faded colours** (cream, blue, green, teal, ochre), as at Assembly G1 and Machine Tool G1. No terracotta, no bright red brick, no purple, no stainless steel, nothing Victorian. Rust and scratches come from the picture on the metal, not from many small blotches in the shape. No people in the model.

## Where the mockup is wrong

- It leaves out the grain screw behind the feed box, the brine pump and the flue under the pan: they are in the draft.
- The pipe from the feed box makes a needless loop: run it straight, two elbows.
- Its rain pipe crosses in front of the heat channel's mouth: keep it 0.5 m clear of every opening.
- The brick is a little too red: grey-brown.

## Checks before you hand over

`--audit` without an open pipe end, `collisions.py`, the three detail levels, the drum's turn free of every wall, pictures from the front and the rear, and close ones of: the drum in its fire chamber, the grain house, the shredder with its bath, every pipe joint. Then photograph the model and the mockup side by side, compare them shape by shape, and mend what differs.
