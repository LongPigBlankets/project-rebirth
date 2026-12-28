# Settling Tank: design and brief

![Free drafts of both grades, front and rear](draft.jpg)

Two grades on 20 x 26 m: Tech Levels 2 and 4; 6.9 and 10.8 m tall (limits 7 and 11). The draft is `docs/plans/settling_tank_draft.py`; the texts for the mockups are `docs/plans/briefs/settling_tank_g1.md` and `_g2.md`. The recipe split and the two new openings are *proposals for the owner*. This is the second version; what the review changed stands at the end.

**The real machine.** Muddy water flows into the middle of a wide round basin and creeps outwards, slower and slower. Lime and a flocculant bind the fine dirt into flakes, and the flakes sink. At the rim the clear water trickles over a toothed weir. Rakes push the mud down the sloping floor into a pit in the middle; a pump takes it out, and a filter press squeezes it into cakes. What floats is skimmed off the top.

**The mechanism: the turning bridge.** 15.6 m long, right across the basin, with two wheels at each end on a rail on the rim and a pivot on the hollow column in the middle. Behind each arm a comb of rods with rakes at the floor drags through the water; before each arm a board, set aslant, pushes the scum outwards and into a trough at the north rim. In the middle stands a gateway of two posts and a crossbeam; eight tie rods run from it down to the main beams. It turns counter-clockwise, seen from above. For the game: one turn in about 80 s, which is 0.6 m a second at the rim. G1: timber, driven at one end by an old teal motor, flat belt, large pulley and gearbox, chain to the wheel. G2: white lattice steel, both ends driven, in cases.

**Why the feed comes from below.** The bridge sweeps the whole circle, so a pipe overhead would be cut off once in each turn. The feed runs under the raised basin and up inside the column into the feed well. The mud pit is a ring round the column. The bridge's power cable comes up in the same column, in its own tube, to slip rings under the pivot. It starts at the switchboard (13.9, 25.2), at G2 inside the cased unit (12.2 to 15.3, 22.5 to 24.2), and runs in a conduit on the slab to (11.35, 20), south beside the mud pipe on x 11 and into the column's foot.

**The outline.** A wide low disc with one long pale line across it; the high parts stand behind it and at its left. Nothing in front of the basin is higher than its rim, except the closed drum in the south-west corner.

## Places, the same at both grades

Metres from the south-west corner: x east, y north, z over the ground (slab 0.25).

| Place | G1 | G2 |
|---|---|---|
| Basin, centre (11, 9), 15 m across, on 12 outer and 8 inner piers | riveted plate in many colours, brick piers; rim z 3.5 | concrete with a stainless rim; rim z 3.9; **+ ring of 240 inclined plates**, 0.15 m apart, under the clear water, radius 5.15 to 6.45 |
| Feed well, in the middle | dark staves with an iron hoop, 2.5 m across | stainless, 3.8 m across |
| South-west (3.85, 3): closed drum; (6.25, 1.6): charcoal drum for its vapour | 4.5 m, patched | 5.7 m, stainless |
| South-east (17.7 and 19.2, 1.4): two clay filters; the west one at x 17.7 (G2 17.75) | open to the front, clay on a pallet | the same; before them the **+ closed plate settler** (14.8 to 16.95, 0.8 to 2.0) |
| West edge (1.02, 3): feed pump and three-way valve | | |
| West (0.5 to 3.0, 7 to 15.55): platform | timber, z 4.2 | steel, z 4.6 |
| hung in it, (1.75, 9): mixing tank; on it, (1.5, 12.3) flocculant, (1.5, 14.4) lime | patched | taller; below, a cased station that dissolves the flocculant |
| (1.5, 18): lime | old grain bin, 6.65 m | silo with filter, 10.8 m |
| North-west (1.1 to 2.0, 24.5 to 25.5): bucket lift; (3.0 to 4.5, 22.3 to 25.4): screen; (2.4 to 10.7, 22.5 to 23.7): sand spiral | lift 6.7 m, spiral open | lift 6.95 m, spiral mostly covered |
| (1.6, 21.25): return tank | patched | stainless |
| (7.2, 17.8): mud tank; (5, 17.8): press pump; (11, 17): mud pump | patched | stainless |
| North (4.7 to 12.1, 21): filter press on a stand, z 2.95 | open, 26 plates, screw with a hand wheel and motor | **covered**, glass front, 40 plates, hydraulic ram |
| North-east (15.2, 18.7): clear water tank; (17.35, 18.7): pump; (19.2, 17.9 and 19.45): two sand filters | patched | cream, stainless |
| North-east corner (18, 23.9): wash water, raised | staves, 6.7 m | light grey, 9.6 m |
| (12.2 to 15.6, 22.5 to 25.5) | switchboard, transformer, spare plates | **+ hydraulics and air**, one cased unit |

## What each grade opens (*proposal*)

G2 makes twice as much as G1. The inclined plates do most of it: all water has to rise between them, and mud sinks only about 0.3 m before it lands on one. They add about 135 m² of settling floor to the 80 m² inside the ring; G1 has about 120 m² in all. The larger well, better dosing, silo, press and tanks do the rest.

| Grade | Equipment | Recipes it opens | In all |
|---|---|---|---|
| G1 | basin, dosing, sand filters | Water, three ways; Alkali G2; Alkali G3 (Chemical plant) | |
| | lift, screen, sand spiral | Dirt from spoil; Sand G2 | |
| | closed drum, clay filters | Diesel G2, recover stale fuel | 8 |
| G2 | closed plate settler | Thermoset Plastics G4; Thermoplastics G3 (Polycarbonate line): solvents that must not see the open air | |
| | covered press | Alkali G3, press bauxite residue: caustic mud | 11 |

The cost is nothing: the three recipes run at both grades today, but their partners (Liquid Reactor G3 and G4, red mud from wet refining) come at Tech Level 4 or later.

## Openings

| Opening | Edge, metres along it | Tile (east, south) | Height | Class | Grades |
|---|---|---|---|---|---|
| `feed_in` | west, y 3 | (0, 11) | 0.65 | liquid | both |
| `clear_out` | east, y 3 | (9, 11) | 0.65 | liquid | both |
| `sludge_out` | south, x 11 | (5, 12) | 0.65 | liquid | both |
| `solids_in` (spoil, sand), **new** | west, y 25 | (0, 0) | 0.8 | bulk | both |
| `solids_out` (dirt, sand, spoil, fuel coal), **new** | east, y 21 | (9, 2) | 0.8 | bulk | both |

- With the south edges in line, `feed_in` lies exactly opposite the `liquor_out` of Liquid Reactor and Contactor, and `clear_out` opposite the Granulator's `slurry_in`: all at y 3.
- Today spoil, sand and dirt have no opening at all. Filter media comes on pallets and is changed by hand.

## How high every liquid stands

| | G1, z | G2, z | What moves it on |
|---|---|---|---|
| Lime and flocculant tanks | 4.3 to 5.2 | 4.7 to 6.1 | own weight |
| Mixing tank | 3.8 | 4.2 | own weight |
| Basin and feed well | 3.20 | 3.60 | over the weir |
| Channel behind the weir | 2.95 | 3.35 | own weight, drop box, pipe at z 1.7 |
| Clear water tank, at most | 2.7 (rim 3.1) | 3.1 (rim 3.5) | clear pump; if it stops, the tank rises to the channel's level and does not run over |
| Scum trough, lip; floor; its pipe | 3.18; 3.05; 2.93 | 3.58; 3.45; 3.33 | own weight |
| Mud tank, at most | 2.7 | 3.1 | press pump |
| Closed drum, full up to its outlet | 3.9 | 5.1 | its height over the filters' inlet, 0.7 m at G1 and 2 m at G2. The feed pump only fills the drum: it breathes, so no pressure stays in it |
| Wash water, raised | 4.6 to 6.2 | 6.3 to 9.0 | own weight, pipe at z 4.2 |
| Sand spiral | 2.55 | 2.55 | own weight, over the weir box at 2.5 |
| Press gutter | 3.1 to 3.0 | 3.1 to 3.0 | own weight |
| Return tank, at most | 1.9 (rim 2.45) | 1.9 (rim 2.55) | own weight, pipe at z 0.6, to the feed pump |

## The way of every stream

- **Dirty water:** west edge at y 3, feed pump, three-way valve (1.75, 3), north along x 1.75, up at y 6.55 (z 4.5; G2 4.9) into the mixing tank. Lime and flocculant run in. Down and east along y 9 under the basin (0.44 m across, z 0.9), up inside the column, out of its four windows into the feed well.
- **Clear water:** weir, channel, drop box on the east rim (18.7, 9), north along x 18.7, west along y 15.75, clear water tank, pump, down through two sand filters, south along the east edge (x 19.2, z 0.47), `clear_out`. A branch of the pump fills the raised wash water tank through a non-return valve (18.02, 23.35), so that the tank cannot empty itself into `clear_out`.
- **Mud:** rakes, pit round the column. From there two ways: south along x 11, pump (11, 1), `sludge_out`; or north, valve (11, 15.6), pump (11, 17), mud tank, press pump, into the press's west end. Cakes fall through a hopper onto the belt along y 21 and go to `solids_out`. The squeezed water runs down a gutter into the return tank and joins the feed again.
- **Scum and coal fines:** the board pushes them into the trough at the north rim, whose lip lies 2 cm under the water and has a flap to close it; they run into the mud tank. **Recover coal fines** presses twice: first the scum alone, with the mud pump standing and its valve shut, which gives the fuel coal; then the mud, which gives the spoil.
- **Waste liquids:** the 3 wastewater of Dirt from spoil leave the pit, and the 4 oil waste of Recover stale fuel leave the foot of the closed drum, both through `sludge_out`.
- **Stale fuel and solvents, the closed way:** three-way valve, closed drum. Water and dirt sink to its foot and go along y 3 (z 0.47) and x 10.3 to the pump for `sludge_out`. The clean liquid leaves high on the south side, along the front edge (y 0.5, z 0.47), G2 through the plate settler, down through the clay filters, whose outlets join at (17.7, 2.3), `clear_out`. The drum breathes through a pipe into a drum of charcoal, whose outlet has a rain cap.
- **Streams that share an outlet:** water and closed way both end in `clear_out`, basin and drum both in `sludge_out`. Every branch has its own valve before the joint, because a standing pump holds nothing back. One recipe runs at a time.

  | Joint | Valves before it |
  |---|---|
  | `clear_out`, (19.2, 3) | both clay filters (18.5, 3); clear water (19.2, 4.2) |
  | `sludge_out`, (11, 1.7), between valve and pump | basin mud (11, 2.55); closed drum (5.9, 3); G2 plate settler (15.87, 2.5) |
  | feed pump, (0.3, 3) | return line (0.3, 4.2), shut while fuel or solvent runs |
  | mud tank | basin mud (11, 15.6) |
- **Spoil and sand:** west edge at y 25, bucket lift, 45-degree chute, vibrating screen under a spray. Clods slide from its low end down a steep chute onto the belt. Fine sand and water fall into the trough; the spiral carries the sand up to the east at 15 degrees, out of the water, and drops it at z 3.7 into one straight chute at 45 degrees, down to the belt. The dirty water runs over the weir box into the return tank and passes the basin. So the washing water, which comes in through `feed_in`, goes round and is used again.
- **Lime:** blown from a truck through the filling pipe (1.5, 19.42) into the bin; screw at the foot, upright screw at (1.5, 16.2), spout at 45 degrees into the lime tank. **Flocculant:** powder from sacks. **Water for both tanks:** a small pump (3.27, 12.6) takes it from the channel.
- **Filters:** sand and clay are changed by hand through the manholes; there is no backwash.

## Look

- **The bridge is the lightest thing on the plot at both grades,** at least two steps lighter than what stands behind it.
- **G1:** the bridge in pale, sun-bleached timber. Tanks in several faded colours: pale blue, washed green, slate and grey, only a few plates cream. Roofs, lids and press plates darker and stained with mud; grey timber, grey-brown brick, dark iron, old steel pipes. Teal only on the bridge's motor; the other motors are grey-green. Ladders dark iron, railings timber.
- **G2:** pure white for the bridge only. Press housing, lift, water tower and machine case light grey; clear water tank, silo, dosing tanks and drive cases cream; the rest pale concrete and stainless steel; dark bands. Yellow on ladders, railings and two small lamps. No teal.
- **The water is the accent:** cloudy ochre-brown in the middle, clear dark grey-green at the weir, with ripples, light streaks and the floor's slope seen through it. Never blue, never one flat colour. At G2 the inclined plates are seen through the clear ring.
- Dark green rings mark the liquid pipes near the openings. No purple, no terracotta.

## Access

- Platform by a ladder at its south end (2.6, 6.93); a chain gate at (3.0, 9.95 to 11.55), where the bridge stands at rest. On the platform's edge lies a hinged plate, 1.25 m wide: folded down it closes the gap of 0.2 to 0.5 m to the bridge, folded up it stands clear while the bridge turns (as drawn). A stop button hangs on the gate's post.
- Ladders at both grades: closed drum (3.85, 4.33), lime silo (2.7, 18; G2 2.85), clear water tank (13.55, 18.7; G2 13.28), press walk (12.36, 19.7), raised tank (16.28, 23.9; G2 16.18). G2 also the cased unit (14.7, 22.37).
- Checked in the draft: every climber has 0.5 x 0.7 m free all the way up, and every ladder's foot can be reached on foot from the edge of the plot.

## For the builder

- **What turns:** one part about the upright axis (11, 9): bridge, gateway, tie rods, carriages, drive, combs, rakes, scum boards; with it the light streaks behind the combs (half a centimetre over the water). At rest it stands at -13 degrees. The four wheels (0.2 m radius, on radius 7.41) may roll as well, 37 turns to one of the bridge.
- **What it sweeps:** a disc of 7.82 m radius from z 1.46 (rakes) up to the gateway. The argument `sweep` of the draft lists what stands near it: everything keeps 6 cm or more, except wheels on rail, combs in water, the pivot, and the rubber strips at the ends of the scum boards, which brush the ring and the trough's lip. The rakes keep 0.1 m over the mud floor; the floor falls from z 2.1 at the wall to 1.25 at radius 1, so their height follows it.
- **Both arms are the same arm,** the west one turned by half a circle, never its mirror image. On every rake the outer end goes ahead and the inner end trails, so that it pushes the mud inwards. On the scum boards the inner end goes ahead and the outer end trails: they push outwards.
- **Tie rods** (0.84 m beside the middle line) end on cleats on the main beams, above the beam that carries the comb: 2.3 and 4.6 m from the pivot at G1, 3.3 and 6.1 m at G2, the same on all four corners. They pass no motor and no drive case.
- The basin's underside is at z 1.96. Pipes under it lie on x 11, y 9 and y 3 and pass between the piers (outer ring radius 7.08 at 15, 45, 75 degrees and so on; inner ring radius 3.6).
- The scum trough (x 10.65 to 11.35) cuts the weir at the north; the channel runs on below it. No water surface inside the trough. Below its lip the ring is closed; at G2 no plates stand under it and a sheet closes the gap below. Its pipe, level in the draft, needs a little fall.
- The channel opens through the rim into the drop box (18.46, 9). The drive platform of G1 has a slot for the chain.
- The ring before the weir keeps the scum in: it dips 0.28 m at G1. At G2 it reaches down to the lower edge of the plates (0.98 m).
- The rinsed pan under the grid lies at 30 degrees and shakes with the screen. Its lip (z 2.8) ends just inside the trough's north wall, whose rim is lowered to z 2.73 there; the spiral is 0.94 m across, so that it passes under the lip.
- The motors of belt, spiral, screen, lift, both lime screws and all stirrers are drawn and should stay visible.
- In the glass of G2 (press, plate settler) something real has to stand: plates, ram, a dark back wall, a lamp.
- The arguments `clash`, `walk`, `hang` and `box:` of the draft list touching pieces, the free floor, hanging pieces and what stands in a box. Nothing hangs; every touching pair left is a pipe in its vessel, a joint, or (G2) the foot plates of two platform posts at the edge of the flocculant station's case.
- Not in the draft: the non-return valve behind the feed pump; the conduit to the column's foot; small brackets of the cable on the bridge.

## Changed after the review

**Must**
1. Tie rods end before the drives, at 4.6 m (G1) and 6.1 m (G2), on cleats above the comb's beam. `clash` now tests rods, drives, carriages and combs of the bridge against each other.
2. Valves before every joint: the east clay filter leads into the west one's pipe; the drum's drain and G2's plate settler join at (11, 1.7), between mud valve and pump; the settler's drain has its own valve.
3. The west arm's rakes are the east arm's turned by half a circle; all push inwards.
4. Both texts: `clear_out` and the feed with their open flanges, the thick pipe into the water tower; hidden and small parts out.

**Should**
1. Bridge paler. G1: lids, roofs and press plates dark and muddy, fewer cream tanks. G2: white only on the bridge, the rest light grey, cream and stainless steel. In draft and texts.
2. Valve in the mud line (11, 15.6), non-return valve below the raised tank, shut-off valve in the return line (0.3, 4.2).
3. Trough's lip 2 cm under water with a flap; boards aslant with a rubber strip; ring closed below the trough, no plates under it.
4. Outlet of wastewater and oil waste named; scum pressed before the mud.
5. Spiral rises to z 3.7 at 15 degrees; one straight chute at 45 degrees.
6. Clay filters 0.1 m apart (G2: 7 cm between the bands).
7. Hinged plate and stop button at the gate.
8. Way of the bridge's current described; at G2 the switchboard is in the cased unit.
9. Texts: a gateway of two posts and a crossbeam, through which one walks.

**Could**
1. 240 inclined plates. 2. G1's clear water tank 0.2 m higher. 3. The pipe from the mud pump runs at z 0.47. 4. Manholes on the sand filters. 5. Text and brief agree on the well. 6. Scum board and trough in G2's text. 7. Notes for the builder. 8. Height, not pressure, drives the closed way.

**Added by the coordinator:** the rinsed pan under the screen stands at 30 degrees instead of 21.
