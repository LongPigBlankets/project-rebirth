# Electrolyser: the build, second version

**In the game since 2 January 2027:** see [`../installed.md`](../installed.md).

Models `assets/buildings/electrolyser_plant/electrolyser_g1.glb` to `_g3.glb`, builder `tools/blender/electrolyser_plant_builder.py` (with `_g2_builder.py`, `_g3_builder.py`), motion `scripts/electrolyser_model.gd`. Layout after `brief-2.md` and `docs/plans/electrolyser_draft.py`. 

| Grade | Height | Near | Middle | Far | Parts that hang | Places cut |
|---|---|---|---|---|---|---|
| G1 | 7.4 m | 126,005 | 40,573 | 15,274 | 0 | 236 |
| G2 | 10.4 m | 120,813 | 51,725 | 19,146 | 0 | 268 |
| G3 | 13.2 m | 129,861 | 54,794 | 21,339 | 0 | 276 |

Limits: 130,000, 60,000 and 22,000 triangles; 8, 11 and 14 m. The lists of places cut were read through. What is left is meant: pipes entering vessels, flanges, braces in posts, bars on porcelain, brackets on walls.

## The hydrogen cells
- G2 one, G3 two, each 12 m long and 2 m across: some 38 round ribs, each one turned shape, 30 cm apart, with dark grooves; two bolted end plates, 12 (G2) or 16 (G3) tie rods, five saddles on porcelain. Lye enters from below through a thick plate at y 5.9, both gases leave through another one at y 12.66.
- G3: every fourth rib is broader, stands out 3 cm and has a gold colour painted as metal with bands of light.
- Middle version: the same ribs with fewer sides and a simpler edge. Far version: half as many, twice as thick, the gold ones kept.
- G1: a small cell of old boiler lids and wheel rims in faded blue, green, cream and black, held by threaded rods between two rusty plates.

## Checks
- **Motion** (headless Godot): the rack hangs over its cell, goes to the rinse at y 2.15, sinks, comes back, sinks into its cell and ends where it began (56, 58 and 58 s). Drops and rings are gone at rest, while travelling and 4 s after the power fails.
- **Clearance** (45 moments of a full cycle): bridge, drum, rope and mast touch nothing that is fixed. The rack touches only the liquor, the rinsing water and its rests.
- **Copper** (rack raised, in the cell, in the rinse): opposite poles never touch; the least distance is 5.6 cm at every grade. No copper touches bare steel. It touches porcelain, insulating board, rubber and one carbon brush.
- **Audit**: loose ends only at the outlets of G1's two weighted valves and where a thin branch joins G1's feed pipe. One slanted pipe, the chute from G3's bucket lift.
- Pipe joints looked at from the front, the rear and against the sun; middle and far versions looked at in Blender only.

## Where it differs from the draft
- G2 and G3: the washers (and G3's drying columns) are 1.16 m across instead of 1.36 and stand at x 0.95 and 2.67. In the draft the eastern one stood in the way of the crane's western rail and of the hall's last rib. The openings are still at x 1 and 3; at G3 a low cased box behind each column makes up the difference.
- G1: the rods of the improvised cell sit at its corners and sides, because the draft's went through the lids. The two gas pipes changed places, because they crossed. Five posts of the runway moved by 10 to 40 cm to clear pipes and vats.
- G2: the switch cabinet of the hydrogen cell bridges a gap in the plus bar.
- G3: filters, purifier and pumps of the lye stand in one low white case under the cells, with a lying cooler beside it. A small yellow davit on the hot cell reaches its electrodes.

## Where it differs from the mockups
- All: no people. The rinsing place is empty at rest, because the one rack that moves needs it.
- G2: the drums have a riser and a return, not bare legs. G3: tank with a cooler and four fans instead of the large house, one nitrogen pipe with one valve, hopper joined to its lift.
- G3: the glass is paler than in the mockup, so that the crane shows through.

## Still weak
- G3 has only 139 triangles to spare near and 661 far.
- The ribs of the far version are coarse when seen from close by.
- The rinsed rack does not change colour.
- The crane's way to the plate store (G2) and the copper yard (G1) was not played; only the way between cell and rinse was.
- Not seen in the running game, at night or beside other buildings.

## After the review (28 December)
- **Owner:** gantry yellow at every grade (bridge, trolley, metal runway beams), motors teal, posts dark. G1's bridge has faded, rusty yellow girders in place of timbers; its runway stays timber.
- **Review, MUST 1:** the four stubs behind G3's drying columns are bolted manholes now, 14 cm deep, square to the north and inside the railing.
- **Review, LATER 1:** tin boxes over G1's knife switches, because the first gas churn stands a metre away.
- Clash check, pipe audit and the three distances (`lod.jpg`) run again: nothing hangs, no new open pipe end, all three versions look alike. The five other LATER points in `review.md` are open. Motion was not run again; the crane kept its sizes.
