# Contactor as a glass rain tower, grades 1 to 4: the one review

All four follow their mockups and the brief shape by shape, and each grade keeps the machines of the one before and adds to them. The falling water is plain at the game's 90 m at every grade, the glass is clear, and beside the three Gas Reactors at one scale nobody will mix them up: square and upright here, round with a dome there. G4's cut corners run through basin, glass, frame, belt and both heads, and it still reads as a square. I found no pipe end in the air, nothing over the edge and no crooked pipe.

Places are plot metres (x east, y north), z is height.

## MUST

1. **G3 and G4: the flat steel looks like painted concrete.** At G3 that is the tower itself: the four posts and all beams (x 1.4 to 7.2, y 6.5 to 12.3, z 1.2 to 16.2), the basin, the rim of the head, the gas duct (x 7.2 to 10.7, y 9.4, z 9.6 to 17.8) and the front tank (x 5.55 to 8.45, y 1.55 to 4.45). At G4 it is the duct (up to z 20.9), the basin and the tank. Beside the round vessels, which shine well, they stand dull and even, and the ruling asks for a dark and a bright band. On one panel of G4's duct the mockup runs from 73 to 205 (of 255), the model from 117 to 124; G3's duct is about 25 steps darker than in its mockup. The G3 duct is the dullest thing in the front view, right beside the glass.
   - **Cause:** `flat_steel` in the builder reckons its brightness only at the corners of each face. A post 15 m long has corners at its two ends and nothing between, so no band can appear.
   - **Do:** for steel, cut every long face of `girder`, `trunk` and `belt` into lengths of about 0.7 m (near and middle version). Give each duct panel and each storey of a post one narrow bright band beside a dark one, from about 0.65 to 1.45 instead of 0.8 to 1.2. Make the base colour `FLAT` about 20 steps lighter. There is room: G3 has 103,390 of 130,000 triangles, G4 90,220. Then build G3 and G4 again; G1 and G2 do not use this steel.

Nothing else.

## LATER

The first three cost little and could go into the same build.

1. **G4, side pipe into the belt (x 7.4, y 7.7, z 14.0):** the slats cut its flange in half, with a ragged edge. Put a flat plate of about 0.6 x 0.6 m on the belt and let the flange sit on it.
2. **G4, ladder of the stripping column (south-east side, up to z 12.5):** no safety cage, though the tower's and the polishing columns' ladders have one, and so has this column at G2 and G3. Check the plot's edge before adding it.
3. **G1, inside of the water deck (z 12.4 to 12.9):** the bare inner wall is pure black and shows as a dark wedge at the north-west corner from the front. Use wet dark timber.
4. **G1 to G3, gallery, north-east part (x 5.45 to 8, y 10 to 13.3):** nobody can get there. The ladder's hole takes the whole width of the walkway and the gas duct bars the east side. A step over the duct with two treads on each side would do. It shows only from behind.
5. **G2 to G4, square gas duct where it enters the slatted head (x about 7.2, y 9.4):** it goes straight into the blades without a collar. A flat frame round it would look built.
6. **G3, coal silo, the two northern posts (x 2.12 and 4.28, y 17.31, z 5.9):** they stand in front of the cut-off corners and their tops end free; they touch the body by about 4 cm. Add a bracket.
7. **G4, condenser house (north-east corner):** nearly black from the north and east, light steel in the mockup. The shared steel on flat walls does that; one step lighter.
8. **G2 to G4, fan house:** louvres on a machine that moves process gas, against the rule in the README. The approved mockups show them, so I would leave them.

**The rain with the game's own finish** is not disturbing. In `lod.jpg` it is about 15 steps lighter than in G3's mockup, in my own pictures with that finish no lighter at all, and it still reads as strands before a dark core. I would not touch it.

## Middle and far versions

Judged from `lod.jpg`. Middle: nothing missing, outline, colours and rain the same. Far: window bars, thin ladders and lower rails go, and the riser turns a little paler at G2 and G3; good enough at that distance. The dull steel of the must shows in all three.

## Own pictures

All five `contactor_rain_*.png` have their smaller steps for a distance switched on. None is larger than 1024. `contactor_rain_packing` could be 512: it covers 3 m, so 1024 gives 340 points a metre where the closest zoom shows 100 (200 on a 4K screen). That would save about 4 MB of memory. Keep the falling water at 1024, its strands are thin.

## Pictures

`review.jpg`, `lod.jpg`, the four mockups, and 84 new views in seven sheets, `crr_1.jpg` to `crr_7.jpg` in the scratchpad's `gauntlet` folder: 78 of these models and six of the Gas Reactor, the Liquid Reactor G3 and the Electrolyser G3.

## Not judged

- Motion: the fall of the water, its loop, the fans, starting and stopping. Still pictures only.
- The running game: frame time with several see-through layers, night, rain and snow, the tower in front of water or of another tower.
- The middle and far versions close up; I saw them only in the builder's sheet.
- The builder's lists of collisions (84 to 95 places a grade); I looked at the places I photographed.
- Walking routes on the ground between the machines in the north, which are narrow at every grade.
