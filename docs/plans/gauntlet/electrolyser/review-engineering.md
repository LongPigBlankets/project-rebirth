CHANGES

# Electrolyser: engineering review

Places are plot metres: x east, y north, z height above the ground. "Measured" means the near model cut into its drawn parts and tested triangle against triangle. "Seen" means a close-up, some of them cut open. My pictures are `elA_sheet*.jpg` to `elD_sheet*.jpg` in `/private/tmp/claude-501/s/259892951655/scratchpad/gauntlet/eng/`.

The current is what fails: at every grade plus and minus touch somewhere. The pipe runs, the crane's motion and the fit of the rack hold up, apart from the points under Should.

`collisions.py --full` does not list two parts drawn by the same source line, nor moving parts. I tested both separately; nothing below depends on its list alone.

## Must

1. **G2, short circuit between the first closed cell and the first plate cell.** (7.2, 4.33), z 2.12 to 2.18. The plus strap of the closed cell (x 6.58 to 7.69, y 4.30 to 4.40) runs through the upright of the plate cell's minus contact bar (x 7.15 to 7.25, y 4.26 to 4.35, z 2.05 to 2.30). *Right:* this strap at y 4.10, which leaves 11 cm of air. *Measured* (all copper of both poles is one connected body) and *seen* from the north and from below (`elA_sheet0`).
2. **G3, short circuit between the first stack and the second plate cell.** x 7.15 to 7.69, y 5.61 to 5.67, z 2.13 to 2.18. The stack's plus strap (y 5.61 to 5.71, z 2.12 to 2.18) lies inside the minus contact bar (y 5.58 to 5.67, z 2.13 to 2.20) for half a metre. *Right:* all straps of the stacks 17 cm lower, z 1.95 to 2.01, so that they pass under the contact bars; or this one strap at about y 5.42. *Measured* and *seen* (`elA_sheet0`).
3. **G1 to G3, both poles leave the machine through one piece of bare steel, which joins them.** G1: both risers stand on the rusty iron lid of the terminal box (2.75 to 3.27, 1.99 to 2.87, z 1.74 to 1.79). G2: both bars pass the dark steel plate on the rectifier house (x 3.36 to 3.44, y 2.02 to 2.84, z 2.18 to 2.72). G3: the same (x 3.38 to 3.46, y 2.00 to 2.85, z 2.18 to 2.72). *Right:* a porcelain plate, as this model already has where the bars enter the hot cell (8.13, 14.8), or one porcelain bushing for each pole. *Measured* and *seen* (`elA_sheet1`).

## Should

1. **G1, the rinse does not reach the plates.** Rinsing place (9.25, 1.74). Lowered, the plates hang from z 0.73 to 1.88. The trough ends at z 1.02 and its water stands at 0.92, so only the lowest 19 cm of 1.15 m get wet. G2 and G3 cover the plates. *Right:* trough walls up to about z 1.55, just under the stand's side beams (from 1.57), and water at about 1.45; the cells have 1.50. *Measured* and *seen* in a section (`elD_sheet0`).
2. **G1 to G3, water that starts from nothing or cannot leave.** The rinsing place has neither supply nor drain at any grade; at G2 and G3 its spray pipes (about y 1.0 and 2.5, z 1.93 and 2.0) are closed tubes joined to nothing. G1's wash pots (1 and 3, 13.9) have no water supply and no drain. The drip pots at G1 (1 and 3, 15.95) and G2 (1 and 3, 15.4) have no drain for what they catch. *Right:* a thin branch with a valve from the feed line to the rinse and a drain at its foot; the same for G1's wash pots; a small valve and a pipe at the foot of each drip pot, one for each gas, never joined. *Following the streams in the builder; pots seen* (`elC_sheet3`).
3. **G2, strap of the last closed cell runs into a support.** (7.6, 11.4). The strap (y 11.34 to 11.44, z 2.12 to 2.18) cuts the porcelain of the bar support at y 11.5 and passes 1 cm from its steel cross-beam (y 11.45 to 11.55, z 2.03 to 2.13). *Right:* strap at y 11.2. *Measured* and *seen* (`elC_sheet2`).
4. **G3, safety valves of both gas mains blow into the hall.** Hydrogen (5.2, 6.0), outlet at z 5.3; chlorine or oxygen (6.5, 6.0), outlet at z 5.8. They stand 1.3 m apart under the closed roof strip, over bare copper bars; hydrogen would gather under the ridge. *Right:* lead both outlets west under the crane rail (below z 6.2) and up outside the west wall to about z 12, at least 2 m apart. *Builder and seen* (`elB_sheet2`).
5. **G3, outlets of both drying columns go through their foundations.** (1 and 3, 16.25 to 16.52), z 0.27 to 0.63. Pipe and collar cut the concrete foot (top 0.36) and the bolted base ring (0.36 to 0.46). *Right:* leave the skirt above the ring, at about z 0.8, and bend down to 0.45 before the edge. *Measured* and *seen* (`elC_sheet0`).
6. **G2, G3, the washers' ladder cannot be reached on foot.** Its foot (2.95, 12.7) lies in a yard of 3.1 m² (G2) and 2.1 m² (G3) shut in by the return pipe (z 0.5 to 0.8, along x 4.0 from y 9 to 16 and along y 9 to the feed tank), the pump line, the filters and the tank. *Right:* a small stile over the pipe at about (3.7, 9.0), like the one over `liquor_out` at G3. *Measured* (map of the free floor for a person 0.44 m wide) and *seen* in plan (`elD_sheet0`).
7. **G2, G3, no room to step off that ladder.** It arrives at x 2.95 in front of the washer at x 3, where rail (y 12.89) and shell (y 13.22) leave 0.33 m; decks at z 6.6, G3 also 11.2. *Right:* a side landing west of the ladder, x 2.0 to 2.7, y 12.15 to 12.89, from which one walks straight in between the washers (0.64 m). *Measured* and *seen* (`elC_sheet1`).
8. **G2, G3, nothing drives the bridge and no current reaches the crane.** End carriages at x 4.45 and 11.6 (G2), 4.62 and 11.24 (G3): wheels without a motor; no cable to bridge or hoist. G1 has both, a motor at the wheel and a cable in loops. *Right:* a small motor on one wheel of each end carriage; at G2 a cable in loops along the runway, at G3 a slim conductor rail beside the crane rail. *Seen* (`elB_sheet2`, `elD_sheet2`) and in the builder.
9. **G3, the feed screw has no drive and its spout is level.** The screw (y 17, z 1.3, x 0 to 7.2) is 7 m long; the only motor (7.2, 17, 4.98) turns the bucket lift. The spout from the lift to the hopper (x 7.76 to 8.70, y 16.8, z 4.80) is level, so powder stays in it. *Right:* a motor with gearbox on the screw at the lift's foot; the lift about 0.6 m higher, so that the spout falls at 45° from z 5.6 to the hopper's side at 4.75. *Seen* (`elC_sheet0`) and in the builder.
10. **G3, ladder of the rectifier house ends beside live insulators.** Ladder (3.62, 5.4); the nearest insulator stands at (2.51, 5.88), z 4.5 to 5.36, with the cables from the mast on it. Whoever steps onto the roof stands within reach. *Right:* ladder at about y 1.3, beside the roof fans, as at G2. *Measured* and *seen* (`elC_sheet2`).
11. **G1 to G3, drops hang still in the air when the work stops.** `run()` stops the clock but leaves the drops visible, and `rest()` shows them too, so every idle or unpowered plant shows frozen drops under the rack. *Right:* fade them with `speed` as well, as `scripts/contactor_model.gd` does. *Read in `scripts/electrolyser_model.gd`.*

## Could

- G2, G3: the gas main at y 13.03 (z 4.45 and 4.55) passes the shell of the washer at x 3 with 1 cm of air. *Measured.*
- G2, G3: the feed valve (2.95, 11.88, z about 3.3) stands 0.64 to 0.66 m in front of the washers' ladder; x 3.9 to 4.2 is free. G1: the platform of the transformers comes within 0.66 m of the rail ladder (4.1, 7.3, z 1.6). The rule is 0.7. *Measured.*
- G1: 2.5 cm of air between the plus strap at y 5.05 and the minus upright at (7.2, 4.93); the strap at y 5.15 would do. *Measured.*
- G2: the straps enter the lids of the closed cells without a bushing; G1 has a porcelain block there. G3: the electrodes pass bare steel collars on the hot cell's roof. A pale ring round each. *Seen* (`elA_sheet2`).
- G3: the lowered rack has 0.6 cm of air to the porcelain blocks and 1.6 cm to the contact bars of its cell. Narrower blocks. *Measured.*
- G1, G2: the ropes start at the middle of the drum's underside instead of at its side. *Seen* (`elB_sheet0`).
- G1: a corner post of the rinsing stand goes 1 cm into the first plank of the walk (10.69, 2.63, 0.9). *Measured.*
- G3: feed and drain join single thin plates of the stacks (x 6.71) instead of the end plates.

## Checked without a finding

- **Streams.** Feed from the west edge through tank and pump to every cell, used liquor back to its tank, out at the east edge and round through the cooler: each climb has a pump. Hydrogen and the other gas have their own mains, washers, water seals and drains and never meet in a pipe. Hot cell: feed, nitrogen, waste gas and metal channel are complete.
- **Audit.** G1 has four open ends, all outlets of weighted safety valves; G2 and G3 none. The leaning pipes it names are branches, flanges and brackets.
- **Current, the rest.** The bars from the mast's cables to the machine, along both rows and to the hot cell stand on porcelain. No pipe, rail or post touches bare copper, apart from must 1 to 3 and should 3.
- **Crane.** The rack fits the cell and the rinse at every grade and meets nothing on its way (58 moments of a cycle and a sweep in 60 steps; bridge at least 5 cm from G3's ribs and 7 cm from G2's end stops). Rods rest on their bars, ropes and mast tubes reach the hook at every height, wheels stay on the rails, the end of the cycle joins its start. Drops fall only while the rack hangs wet.
- **Structure and access, the rest.** Runways, hall, cooler frames and long pipes are held; roof equipment stands inside flat parts; every closed vessel has a safety valve; railings are closed. All other ladders can be reached. Openings lie on the edge, in the middle of their tile, at the right height and free in front; nothing passes the edge of the plot.
