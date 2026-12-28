# Electrolyser, second version: what changes

Owner, 28 December: hydrogen electrolysers must be recognisable. G1 has an improvised cell and is mostly for metal; G2 has one long cell, 12 m by 2 m; G3 has two, in better materials, with strong ribs, some of them in gold-coloured metal. The first version is in commit 6a030d83. `brief.md` still holds for the recipes, the openings, the mechanism (the dripping rack) and the equipment that is not named here.

Draft: `docs/plans/electrolyser_draft.py`, pictures `draft.jpg`. Mockups: `docs/plans/electrolyser-g2-mockup.jpg` and `-g3-mockup.jpg` (new). G1 has no new mockup: layout from the draft, finish from its old mockup.

## Places (metres from the south-west corner; the draft holds every number)

| Place | G1 | G2 | G3 |
|---|---|---|---|
| Hydrogen | front right, x 7.75 to 10.95, y 2, lying east-west: 14 boiler lids and wheel rims of many colours between two plates, on timber; two milk churns as gas pots on a shelf behind it | one cell, middle x 10.75, y 1.45 to 13.45, z 2.3, radius 1; two gas drums over its north half | two cells, x 8.62 and 10.84, the same size; one drum over each, every drum joined to both cells |
| Copper row, x 4.3 to 6.7, y 3.2 to 11.75 (G3 11.4) | 4 vats, and 3 more at x 8.0 to 10.4, y 6.05 to 12.25 | 6 cells | 6 cased cells |
| Bars at z 2.3 | plus on the outside (y 0.75, then x 7.15), minus inside (y 1.05, then x 6.9) | the same; plus to the south end plate, minus round the north to the north one | the same; plus also rises at y 12.6 to the electrodes of the hot cell |
| Hoist | spans both rows, runway x 3.62 and 11.55 | spans the copper row only, x 3.62 and 7.42 | the same, under the glass hall (x 3.5 to 7.52, ribs at y 1.3, 4.3, 7.3, 10.3, 13.3) |
| Between copper row and hydrogen cell | gas pipes to the wash pots | lye round: cooler, two filters, pump; two water purifiers; switch cabinet | (second cell) |
| North-east | liquor tank (10.2, 15.85) | the same with the air cooler over it | hot cell, x 8.05 to 11.5, y 14.2 to 17.6 |
| North, in the crane's lane | copper yard | plate store | liquor tank under its cooler (5.4, 15.9) |
| West, x 0.3 to 3.45 | as before | as before | as before |

## Streams that changed

- **Current for the hydrogen cell** goes in at one end plate and out at the other; the cell stands on porcelain and touches no bare steel.
- **Hydrogen** and **the other gas** rise out of a thick outlet plate at y 12.6 to 12.9 into a drum each, then go west at z 2.88 (G1 2.55), under the raised rack and over the plate store: hydrogen along y 13.9 to the washer at x 3, the other gas along y 13.03 to the washer at x 1.
- **Lye** falls from the drums, is cooled, filtered and pumped back into the bottom of the cell. At G3 the pumps, coolers and filters still have to find their place: the draft leaves them out. There is room under the drums between the saddles and at y 13.5 to 14.1.
- **Feed** runs at z 0.7 under the raised walk to the west side of every cell; **used liquor** falls into a drain on their east side (x 6.86, z 0.5) and flows to the liquor tank; from there it passes under the hydrogen cells along y 13 to the east edge.
- The hot cell is out of the crane's reach now: its electrodes need a small davit of their own on its roof.

## Where the mockups are wrong and the draft is right

- G2: the drums have no pipes down to the cell. Each has a riser and a lye return.
- G3: the air cooler and tank at the back became one large house with two fans; build the tank with the cooler and four fans over it. The hopper on the hot cell hangs in the air and its lift touches nothing. The nitrogen pipe has a cluster of valves lying on the slab; it is one pipe from the south edge at x 11, with one valve.
- No people.
