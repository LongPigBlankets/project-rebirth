# Granulator, the new first grade: the one review

It follows the mockup and the brief shape by shape, and the plot is full. Its job is plain from the front: patched drum over the fire, white grains behind the old bus windows, salt pan, scrap plastic in the hopper. Every stream leads from machine to machine; I found no pipe end in the air, nothing over the edge and no crooked joint. Beside the Liquid Reactor G1 and the Settling Tank G1 it looks like the same family.

Places are plot metres (x east, y north), z is height.

## MUST

1. **All 18 pictures `saltworks_*.png` are imported without smaller steps for a distance** (`mipmaps/generate=false`; the files Godot made hold none, those of `salvage_zinc` hold ten). At the camera's usual 90 m one screen point covers, each way, 7 picture points of the paving, 28 of the brick and 36 of the timber, and the game picks a few of them instead of their average. Brick, paving and barrels turn into hard speckle, where the Liquid Reactor G1 stays calm in the same view. By my sums the brick is twice as noisy as it should be (14.5 against 6.7). It will also sparkle when the camera moves; that I conclude, I have not seen it move. It is part of why the timber looks striped. **Do:** set `mipmaps/generate=true` in the 18 `.import` files and import again. The model itself stays as it is. `plant_granules_color` and `_normal`, which G2 and G3 share, need the same; so do the nine pictures of the Settling Tank and the three of the new Electrolyser, and some older ones already in the game.

Nothing else.

## Size of the pictures

On a screen of 1080 lines the game shows about 16 points a metre at 90 m, 31 at 45 m (where the middle version takes over) and 100 at the closest zoom, 14 m; a 4K screen shows twice that.

| Picture, 2048 now | Points a metre | Verdict |
|---|---|---|
| Masonry | 430 | 1024 will do, even at the closest zoom |
| Peeling paint, colour | 366 | 1024 will do |
| Peeling paint, relief | 366 | 1024 will do |
| Paving, relief | 114 | 1024 will do |
| Paving, colour | 114 | Keep 2048: one picture covers the whole yard, and at 1024 joints and mud blur closer than about 25 m |
| Paving, gleam (the sixth) | 114 | 1024 will do |

That takes about 37 MB on disk to 22. In memory the 18 pictures need about 146 MB today, because they are not compressed; the five halved ones save 63. Shrink the finished files, do not paint them again at half size: the relief is reckoned from point to point and would come out twice as steep.

## LATER

1. **Feed box, posts through the roof (x 3.17 and 4.63, y 2.62 and 5.38, z 5.64):** the timber corners and their iron strips stick 3 to 5 cm out of the tin. Seen from close by only. Make the posts 8 cm shorter; worth doing with the next build.
2. **Sack shed, front braces (y 14.7, z 3.45):** they end about 13 cm below the beam they should carry. Lengthen them.
3. **Trough at the east edge (x 18, y 13, z 0.7):** the bed of grains ends as a thin sheet with a gap under it. Turn its end down to the floor.
4. **Cone roofs of vat, silo and rain barrel:** the palest timber on the plot, about 30 steps (of 255) lighter than the mockup. Tone 1.45 to 1.75 down to about 1.1.
5. **Sacks:** 47 steps lighter than the mockup; one step darker.
6. **Water:** the bath (x 15.4 to 16.9, y 4 to 8) has a pipe in but no drain, and the rain barrel no visible inlet.
7. **Electricity:** eight motors, no switchboard, no cable.
8. **Grain screw (x 4.25, y 4.8):** inside the feed box its spout ends beside the drum's mouth and has no chute into it. Nobody can see it.

Belts and gear ring have no guards; at this grade I would leave that.

**Salt, sacks, cream paint, timber:** not disturbing. By rough samples most things are 13 to 30 steps lighter than in the painting, so it is mainly the studio's light; salt and cream are the closest (13 and 16). The drum's green plate (49), the sacks (47) and the cone roofs (31) are furthest off; the green looks good on the part that names the module, the other two are points 4 and 5. Judge the timber again after the must.

## Middle and far versions

Judged from `lod.jpg`. Middle: nothing missing, colours and outline the same; only the ribs of the tin roofs grow flatter and the chimney's wires thicker. Far: sacks become blocks and the gear ring a smooth collar, as the builder says; good enough at that distance.

## Pictures

`review.jpg`, `front_g1.jpg`, `rear_g1.jpg`, `lod.jpg`, `draft.jpg`, the mockup, and 60 new views in five sheets, `gs_review_1.jpg` to `gs_review_5.jpg` in the scratchpad's `gauntlet` folder: 53 of this model, seven of the Liquid Reactor G1, Settling Tank G1, Assembly G1, Machine Tool G1 and the Granulator at Tech Level 4.

## Not judged

- Motion, tooth against tooth, the grains' fall: still pictures only.
- The running game: its light, its finish, night, neighbours, and how the middle version looks there.
- What the pictures cost in the game; the memory figure is a sum, not a measurement.
- Whether every collision in the builder's list of 401 is harmless; I looked at the places I photographed.
