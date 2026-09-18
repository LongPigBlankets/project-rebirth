# Component briefs: process_column

Rendered from `process_column.json` by `tools/component_briefs.py render`. Edit the JSON, not this file.

## Column G1 · Two-slot chassis (`column_g1`)

column · G1 · TL3 · chemistry · module · footprint 3×3, up to 9.0 m

**Role.** The stackable frame the whole separation family plugs into. Liquid feed is pumped in near the middle, a fired reboiler at the base boils it, and the vapour climbs through two stacked slot sections that each pull a cut off as a side draw; light ends leave overhead as vapour to a Condenser, the unvapourised residue leaves at the bottom. With two Fractionating Trays it is the early crude or tar tower (naphtha and kerosene, burn the residue); with a Contactor above and a Burner below it is the stale-fuel polishing column.

**Real machine.** A small riveted-steel bubble-cap fractionating tower of the 1920s pipe-still era: brick-pier reboiler, skirt-mounted shell in bolted courses, external side-draw rack with sight glasses, open stair tower. References: W. L. Nelson, 'Petroleum Refinery Engineering' (1936), crude-tower sections and side-stream draw-offs; Badger & McCabe, 'Elements of Chemical Engineering' (1936), bubble-cap tower construction; Standard Oil of Indiana / Universal Oil Products Whiting-pattern pipe-still towers, c. 1925.

**Why it is better than the rung below.** Before a column exists the settlement separates by boiling a batch in a Retort and catching whatever condenses: one cut per firing, the rest re-boiled or burnt. A column runs continuously and separates by counter-current contact, so one fire does the work of many batch firings and the reboiler heat is spent once instead of once per cut. Stacking is the second saving: sections sit on one skirt and one foundation and the liquid falls between stages for free, so no pump, no pipe run and no transport loss between separation steps.

**Hero.** The tower itself: a 2.4 m riveted shell standing on a 1.4 m skirt in the middle of the pad, two slot sections making a 5.2 m barrel of bolted flange rings from 1.8 m to 7.0 m, capped by a painted domed head at 7.9 m. It is turned so the manways and the side-draw rack face south-west and the stair faces north-east.

**Tall element.** The overhead vapour goose-neck: a 0.4 m pipe leaving the crown of the head, rising to a bend at 9.0 m with the trim condenser strapped under it, then falling down the east face. It is the far-zoom cue and grows by one section-height on each rung.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `feed_in` | [0, 2] | west | in | liquid | 0.65 m | ['crude_oil', 'tar', 'diesel', 'naphtha'] |
| `heat_in` | [0, 1] | west | in | heat | 1.05 m | ['heat'] |
| `coolant_in` | [1, 2] | south | in | liquid | 0.65 m | ['water'] |
| `vapour_out` | [2, 1] | east | out | gas | 0.45 m | ['fuel_gas', 'coal_gas', 'olefins'] |
| `bottom_out` | [0, 2] | south | out | liquid | 0.65 m | ['heavy_oil_fraction', 'vacuum_residue', 'tar'] |
| `side_draw_1` | [2, 2] | east | out | liquid | 0.65 m | ['diesel', 'kerosene', 'light_oil', 'aromatics'] |
| `side_draw_2` | [2, 0] | east | out | liquid | 0.65 m | ['naphtha', 'kerosene', 'solvent', 'light_oil'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Slab, skirt and drain grating | carries the tower, raises the shell so the bottom draw and the reboiler legs have fall, and catches drips and warm cooling water | concrete slab 5.6 x 5.6 x 0.4 m dished 60 mm to a 0.6 m cast grating at the south-east corner; on it a riveted steel skirt 2.5 m diameter x 1.4 m of 12 mm plate, base ring on eight anchor-bolt chairs, a 0.7 x 1.2 m bolted access door facing south-west and two 0.25 m vent slots | concrete, iron | slab over the whole footprint less a 0.2 m margin, 0 to 0.4 m; skirt centred, 0.4 to 1.8 m |
| Slot stack | the two filled slots; each section is a brief of its own and supplies the tower's outside between 1.8 and 7.0 m | two cylindrical sections 2.4 m diameter x 2.6 m, each with a 90 mm bolted flange ring at both ends (32 bolts), a 0.5 m manway facing north-west to the stair landing and a 0.15 m side-draw nozzle facing east | iron | centre, 1.8 to 7.0 m |
| Domed head | closes the top of the stack and collects the rising vapour; the painted element | torispherical head 2.4 m diameter and 0.62 m deep on a 0.28 m collar, with a 0.4 m crown nozzle, a weighted-lever relief valve on a nozzle beside it discharging upward through a bent tailpipe, and four lifting lugs | blue | centre, 7.0 to 7.9 m |
| Overhead vapour line and trim condenser | takes the overhead cut to the east port, and knocks the heaviest vapour back so the top section keeps a reflux liquid instead of losing everything overhead | 0.4 m riveted pipe from the crown nozzle up to a goose-neck bend at 9.0 m, then down the east face to a flange at 0.45 m, with a 0.4 m gate valve whose handwheel stands at 1.4 m and a bracket clamp at each section flange; strapped under the goose-neck a horizontal condenser shell 0.5 m diameter x 1.6 m with a copper coil inside, a 0.1 m reflux leg falling back into the top section's manway boss, and a warm-water spout into an open cast launder running down the east face to the slab grating | iron, copper | from the crown east and down the east face, 0.45 to 9.0 m; condenser 8.0 to 8.6 m; launder 8.0 m down to 0.5 m at the south-east corner |
| Reboiler kettle and heat throat | boils the bottom liquid and returns vapour to the stack; the only heat user | horizontal riveted kettle 1.1 m diameter x 2.2 m on two brick piers, a 0.5 m square refractory throat facing west at 1.05 m opening into a 0.9 m internal combustion drum, a 0.35 m vapour return leg into the skirt, a 0.2 m liquid leg from the sump, and 60 mm lagging over the top half | iron, refractory, brick, Lagging | west side, 0.6 to 2.4 m, kettle axis north-south |
| Feed pump skid | lifts feed from the west port to the feed nozzle between the two sections | 0.9 m ribbed motor belt-coupled to a duplex ram pump on a 1.8 x 0.9 m cast bedplate, suction flange at the west edge at 0.65 m, a 0.15 m discharge riser up the south-west face to the feed nozzle at 4.4 m, a pressure gauge in a brass case on the discharge, and a black cable on cleats to a cast junction box at 1.2 m | iron, brass, cable_black | south-west corner, bedplate 0.4 to 0.55 m, motor top 1.6 m |
| Bottom draw, seal pot and gauge board | takes residue off the sump without letting vapour follow it out, and carries the readings an operator walks the tower for | 0.35 m nozzle from the skirt sump into a 0.6 m diameter x 0.9 m seal pot with a 0.5 m gauge glass in a brass frame, then a 0.2 m line with a globe valve at 1.0 m to the south flange at 0.65 m; beside it a cast board 0.5 x 1.0 m at 1.4 m carrying two mercury thermometers in brass cases on capillaries to pockets at 4.4 m and 6.6 m and three brass gauge cocks, with a black cable from the upper pocket head down the cleat rail to the pump junction box | iron, brass, cable_black | south-west, inside and just outside the skirt line, 0.4 to 1.5 m; board facing the south-west camera |
| Side-draw rack | carries each section's cut down the east face to its own port | a bolted angle rack 0.5 m off the shell holding two 0.15 m draw lines, each with a 0.2 m sight-glass box at chest height on its own section, a globe valve with a 0.3 m handwheel at 1.3 m and a thermometer pocket above the valve | iron, brass | east face, 0.5 m outboard of the shell, 0.65 to 6.6 m |
| Stair tower | reaches both manways and the draw valves | bolted angle-steel tower 1.2 x 1.6 m in plan with two flights of 0.9 m open-tread stair, a landing at each section flange (4.4 m and 7.0 m), plain iron handrail and a 0.1 m toe-plate | iron | north side, 0 to 7.4 m, rising anticlockwise from the north-west |

**Paths.**
- feed_in (west [0,2], 0.65 m liquid) -> Feed pump skid suction -> duplex ram pump -> 0.15 m discharge riser up the south-west face -> feed nozzle into the joint between the two sections at 4.4 m.
- heat_in (west [0,1], 1.05 m square throat) -> Reboiler kettle and heat throat -> internal combustion drum -> 0.35 m vapour return leg -> skirt -> Slot stack. Docks a Burner heat_out (east [2,1], 1.05 m) standing directly west, the burner's own contract unchanged.
- Slot stack overhead vapour -> Domed head crown nozzle -> Overhead vapour line and trim condenser (reflux leg back into the top section) -> goose-neck -> east downcomer -> vapour_out (east [2,1], 0.45 m). Docks the installed Condenser gas_in (west [0,1], 0.45 m) standing directly east, so Burner, Column and Condenser sit in one straight west-east line.
- coolant_in (south [1,2], 0.65 m liquid) -> riser up the south-east corner -> trim condenser copper coil -> warm-water spout -> open launder -> grating in the Slab. Docks a Coolant Valve coolant_out (north [1,0], 0.65 m) standing directly south, the same pairing the installed Condenser uses.
- Slot stack bottom liquid -> skirt sump -> Reboiler kettle liquid leg and back -> Bottom draw, seal pot and gauge board -> globe valve -> bottom_out (south [0,2], 0.65 m).
- Lower section east nozzle -> Side-draw rack sight-glass box and globe valve -> side_draw_1 (east [2,2], 0.65 m); upper section east nozzle -> same rack -> side_draw_2 (east [2,0], 0.65 m).

**Paint.** painted: the domed head and its collar - the top 0.9 m of the tower and the one part of it every camera sees over the neighbours; plain: skirt, reboiler, pump skid, side-draw rack, stair tower, launder and slab stay dark riveted iron, brick and concrete; the slot sections carry their own colour from their own briefs

**Accents.** cable_black: the feed-pump motor cable on cleats and its cast junction box at 1.2 m on the south-west skirt, with the branch up the cleat rail to the upper thermometer head (TL3 cue, at the only drive); brass: the pressure gauge case on the pump discharge, the seal-pot gauge-glass frame, the two thermometer cases and the gauge cocks on the board, and the sight-glass boxes on the side-draw rack

**Moves.** FeedPump (the two rams stroke in opposition and the belt and motor pulley turn while feed is being taken); DrawValves (the handwheel stands a quarter turn open when that cut is being drawn, shut when it is not); ReliefValve (lifts and drops back in a puff when the tower is blocked)

**States.** idle: no glow in the heat throat, gauge glasses dark, pump still, draw valves shut, no drip in the sight-glass boxes; running: ember glow at the square throat and a heat shimmer over the reboiler, the pump rams stroking, liquid running in both sight-glass boxes, a level standing mid-glass at the seal pot, warm water trickling in the launder; blocked: seal-pot glass full to the cap, draw valves shut, pump stopped, the relief valve lifting and dropping on the head

**Differs from the rung below.** first rung

**Capital components.** vessel, piping, frame, motor, moving_parts, concrete, brick

**Open questions.**
- Slot count is the chassis grade, but the side draws are chassis ports while the cut is decided by the section in the slot. Should a side draw be labelled by slot number (draw 1 = lowest slot) and take whatever that section makes, or should the chassis refuse a configuration whose sections produce two of the same good?
- The overhead is a gas port at 0.45 m so the Column can dock the installed Condenser in a straight line, but a crude tower's overhead is mostly naphtha vapour, which the catalogue lists as a liquid. Is an overhead allowed to carry a liquid good as vapour, or must every overhead good have a gas-phase entry?
- Coolant enters at 0.65 m and leaves as warm water into a launder and a floor drain, because the installed Condenser also has no coolant return. If spent coolant is to become a good (hot water, black water) the ladder needs a return port on all three rungs before any geometry is cut.

## Column G2 · Three-slot chassis (`column_g2`)

column · G2 · TL4 · chemistry · module · footprint 3×3, up to 12.0 m

**Role.** The middle chassis: three slots, so three cuts off one fire. This is the tower that makes a crude run worth the plant - naphtha, kerosene and gas oil from one feed - and the first one where an upgrade slot (a caustic wash, a hydrotreat) is worth filling. Same drop-in contract as G1 plus one added side draw.

**Real machine.** A post-war welded crude tower of the 1950s: welded skirt, insulated and clad shell, external reflux drum and pump on a bracket platform, vertical thermosyphon reboiler, caged stair with yellow handrail, valved side-draw manifold. References: W. L. Nelson, 'Petroleum Refinery Engineering' (4th ed., 1958), crude and vacuum tower arrangements; Kern, 'Process Heat Transfer' (1950), vertical thermosyphon reboiler practice; Lummus and Foster Wheeler refinery tower general arrangements of the 1950s.

**Why it is better than the rung below.** G1 boils everything through one reboiler pass and takes whatever reflux the trim condenser happens to knock back. G2 runs a real reflux loop: the overhead is drummed, part is pumped back to the top of the stack under control and the rest leaves. Controlled reflux is what turns a rough split into three sharp cuts, so feed that G1 would have left in the bottoms leaves as a saleable middle distillate on the same fire. The vertical thermosyphon reboiler circulates by density difference instead of standing still and boiling, so the same throat puts more of its duty into the liquid and less into the shell.

**Hero.** The tower, now three sections: a 2.4 m clad shell on a 1.5 m welded skirt, a 7.8 m insulated barrel from 2.0 m to 9.8 m banded at each flange, capped by the painted head at 10.5 m. The reflux drum stands out on its own platform on the east face at 8.0 m, in full view of the north-east camera.

**Tall element.** The overhead line and its goose-neck at 12.0 m, with an amber stack light on a 0.6 m mast bolted to the top stair standard beside it.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `feed_in` | [0, 2] | west | in | liquid | 0.65 m | ['crude_oil', 'tar', 'diesel', 'naphtha'] |
| `heat_in` | [0, 1] | west | in | heat | 1.05 m | ['heat'] |
| `coolant_in` | [1, 2] | south | in | liquid | 0.65 m | ['water'] |
| `vapour_out` | [2, 1] | east | out | gas | 0.45 m | ['fuel_gas', 'coal_gas', 'olefins'] |
| `bottom_out` | [0, 2] | south | out | liquid | 0.65 m | ['heavy_oil_fraction', 'vacuum_residue', 'tar'] |
| `side_draw_1` | [2, 2] | east | out | liquid | 0.65 m | ['diesel', 'kerosene', 'light_oil', 'aromatics'] |
| `side_draw_2` | [2, 0] | east | out | liquid | 0.65 m | ['naphtha', 'kerosene', 'solvent', 'light_oil'] |
| `side_draw_3` | [2, 2] | south | out | liquid | 0.65 m | ['heavy_oil_fraction', 'lubricant', 'diesel', 'aromatics'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Slab, bund and skirt | carries the tower, holds any spill and drains it, and encloses the sump and the reboiler legs | concrete slab 5.6 x 5.6 x 0.5 m with a 0.15 m kerbed bund on the south and east edges and a 0.6 m grated sump at the south-east corner; on it a welded steel skirt 2.5 m diameter x 1.5 m of 16 mm plate, base ring on twelve anchor chairs, a 0.8 x 1.4 m bolted access door facing south-west, two 0.3 m vent slots and a lagged band at the top | concrete, iron, Lagging | slab over the whole footprint less a 0.2 m margin, 0 to 0.5 m; skirt centred, 0.5 to 2.0 m |
| Slot stack | the three filled slots; each section is a brief of its own and supplies the tower's outside between 2.0 and 9.8 m | three cylindrical sections 2.4 m diameter x 2.6 m, welded shells with a bolted flange ring at each joint, a 0.6 m manway facing north-west and a 0.15 m side-draw nozzle facing east on each | iron | centre, 2.0 to 9.8 m |
| Domed head | closes the stack and collects the overhead; the painted element | ellipsoidal head 2.4 m diameter and 0.6 m deep on a 0.4 m painted collar, a 0.45 m crown nozzle, a spring relief valve on a 0.3 m nozzle with its tailpipe turned up and away, and a 1.2 x 1.2 m grated crown platform with a yellow handrail | blue, safety_yellow | centre, 9.8 to 10.5 m; platform rail top at 11.6 m |
| Overhead vapour line and trim condenser | takes the overhead to the reflux drum and on to the east port, condensing the reflux cut out of it on the way | 0.45 m welded pipe from the crown to a goose-neck at 12.0 m, down the east face through an expansion loop at 6.0 m to the flange at 0.45 m, with a 0.45 m gate valve at 1.5 m and a 0.15 m painted service band at every flange; on a bracket at 8.8 to 9.5 m a horizontal condenser shell 0.6 m diameter x 2.0 m with a removable stainless tube bundle and a bolted channel cover, fed by a coolant riser up the south-east corner and drained by a closed 0.1 m warm-water line to the slab sump | iron, stainless, AirBand | from the crown east and down the east face, 0.45 to 12.0 m |
| Reflux drum and pump | holds the condensed overhead and returns a measured part of it to the top of the stack; the reason G2 makes sharp cuts | horizontal drum 1.0 m diameter x 2.4 m on a 2.6 x 1.4 m bracket platform with a yellow handrail, a level gauge bridle on the drum face, a 0.5 m motor-driven centrifugal pump below it with a yellow coupling guard, a 0.1 m reflux line rising to the top-section nozzle at 9.4 m and a 0.1 m product line down to the east downcomer | iron, safety_yellow | east face, platform at 8.0 m, drum axis north-south |
| Thermosyphon reboiler and heat throat | boils the bottom liquid by natural circulation and returns the vapour to the stack | vertical shell 0.9 m diameter x 3.2 m on a welded saddle frame west of the skirt, a 0.5 m square refractory throat facing west at 1.05 m into a refractory-lined firing chamber at its base, a 0.35 m boil-up return into the skirt at 1.7 m, a 0.25 m draw-off leg from the sump, 80 mm lagging under metal cladding and a yellow hazard band on the saddle frame at 2.4 m | iron, refractory, Lagging, safety_yellow | west side between the skirt and the west edge, 0.5 to 3.7 m |
| Feed pump skid | lifts feed from the west port and preheats it against the bottoms before the feed nozzle | 1.0 m totally enclosed motor on a 2.0 x 1.0 m welded bedplate driving a centrifugal pump, suction at the west edge at 0.65 m, a 0.5 m diameter x 1.6 m feed-bottoms preheater shell lying beside it, and a 0.2 m riser up the south-west face to the feed nozzle at 5.8 m | iron, stainless | south-west corner, bedplate 0.5 to 0.65 m, motor top 1.7 m |
| Bottom draw, level bridle and instrument cabinet | takes residue off the sump under level control and gathers the tower's local readings where an operator can see them without climbing | a 0.35 m sump nozzle to a 0.25 m line through the feed preheater to the south flange at 0.65 m, a control valve with a diaphragm actuator at 1.1 m, and a 1.2 m magnetic level bridle in a stainless chamber with a red-and-white follower strip; beside it a grey sheet cabinet 0.8 x 0.4 x 1.1 m on legs at 0.9 m with three indicating gauges and a glass-fronted chart on the door, and impulse tubing to the reboiler and the three draws | iron, stainless, signal_red, cabinet_grey | south-west, inside and just outside the skirt line, 0.5 to 1.9 m; cabinet facing the south-west camera |
| Side-draw manifold | carries three cuts down the east face, each through its own seal and control valve, to three ports | a welded pipe rack 0.6 m off the shell with three 0.15 m draw lines, each having a 0.4 m diameter x 0.7 m seal drum with a sight glass, a control valve at 1.3 m, a thermowell above it and a 0.15 m painted service band; the lowest line turns at 1.0 m to the south face of the south-east corner | iron, stainless, AirBand | east face and around the south-east corner, 0.65 to 9.2 m |
| Caged stair tower | reaches three manways, the reflux platform and the crown | welded tower 1.3 x 1.8 m in plan with three flights of 0.9 m stair, landings at 4.6 m, 7.2 m and 9.8 m, safety-yellow handrails and toe-plates, and a 0.6 m mast at the top carrying an amber stack light | iron, safety_yellow, beacon_amber | north side, 0 to 11.8 m |

**Paths.**
- feed_in (west [0,2], 0.65 m liquid) -> Feed pump skid suction -> centrifugal pump -> feed-bottoms preheater -> 0.2 m riser up the south-west face -> feed nozzle between the lower and middle sections at 5.8 m.
- heat_in (west [0,1], 1.05 m square throat) -> Thermosyphon reboiler and heat throat firing chamber -> boil-up return at 1.7 m -> skirt -> Slot stack. Docks a Burner heat_out (east [2,1], 1.05 m) standing directly west.
- Slot stack overhead -> Domed head crown nozzle -> Overhead vapour line and trim condenser -> Reflux drum and pump: the pumped part returns up the 0.1 m reflux line to the top-section nozzle at 9.4 m, the rest joins the east downcomer -> vapour_out (east [2,1], 0.45 m), which docks the installed Condenser gas_in (west [0,1], 0.45 m) standing directly east.
- coolant_in (south [1,2], 0.65 m liquid) -> riser up the south-east corner -> trim condenser tube bundle -> 0.1 m warm-water drain -> sump in the slab bund. Docks a Coolant Valve coolant_out (north [1,0], 0.65 m) standing directly south.
- Slot stack bottom -> skirt sump -> Thermosyphon reboiler draw-off leg and boil-up return -> Bottom draw, level bridle and instrument cabinet -> feed preheater -> control valve -> bottom_out (south [0,2], 0.65 m).
- Lower section east nozzle -> seal drum -> control valve -> turn at the south-east corner -> side_draw_3 (south [2,2], 0.65 m); middle section -> side_draw_1 (east [2,2], 0.65 m); upper section -> side_draw_2 (east [2,0], 0.65 m). All three run in the Side-draw manifold.

**Paint.** painted: the ellipsoidal head, its 0.4 m collar and the reflux drum shell on the east platform: the top of the tower and the one vessel that stands proud of it, about a tenth of what the cameras see; plain: clad and lagged barrel, skirt, reboiler, pump skid, manifold, stair and slab stay bare steel, cladding and concrete

**Accents.** safety_yellow: handrails and toe-plates on the stair tower, the reflux platform and the crown, the reflux-pump coupling guard at 8.0 m and the hazard band on the reboiler saddle at 2.4 m - all of it above 2.4 m or on the north face, never within 1 m of a port; beacon_amber: the stack light on the 0.6 m mast at the top of the stair tower at 11.8 m; signal_red: the follower strip on the magnetic level bridle, the one reading that stops the tower; AirBand: 0.15 m painted service bands at every valve and flange on the overhead line and the side-draw manifold

**Moves.** RefluxPump (motor fan and coupling turn under the yellow guard whenever reflux is running); FeedPump (motor fan turns while feed is being taken); BottomControlValve (the stem rises and falls in small steps as the level bridle moves); LevelFollower (slides up and down the red-and-white strip with the bottom level)

**States.** idle: throat dark, stack light off, both pumps still, all three sight glasses dry, follower at the bottom of the bridle; running: ember glow at the throat and shimmer above the reboiler cladding, drips in all three seal-drum sight glasses, both pumps turning, follower sitting mid-bridle, amber light steady; blocked: follower at the top of the bridle, bottoms control valve shut, amber stack light flashing, reflux pump stopped and the relief valve lifting on the head

**Differs from the rung below.** hero grows a section: the barrel goes from 5.2 m over two slots to 7.8 m over three and the tower from 9.0 m to 12.0 m, a third taller, and it gains a reflux drum on an outboard platform that G1 does not have; material era moves from riveted dark iron with brass gauge cases and black cables (TL3) to welded and clad painted steel with safety-yellow rails, a stainless level bridle and painted pipe service bands (TL4); accent count rises from two (cable, brass) to four (yellow rails and guards, amber stack light, red level strip, painted service bands), and the reboiler changes shape from a horizontal brick-pier kettle to a 3.2 m vertical thermosyphon shell

**Capital components.** vessel, piping, frame, motor, moving_parts, concrete, insulation

**Open questions.**
- Adding a side draw per rung means a G1 layout upgraded in place gains a live port pointing at whatever already stands there. Should the upgrade refuse when the new port's neighbour tile is occupied, or should the new draw start capped and be opened by the player?
- The reflux drum is drawn as part of the chassis, not as a slot. If reflux is what separates G1 from G2 in play as well as in looks, the recipe rules need to say what a G1 tower loses - a yield penalty, a grade cap on the cuts, or nothing.

## Column G3 · Four-slot chassis (`column_g3`)

column · G3 · TL5 · chemistry · module · footprint 3×3, up to 15.0 m

**Role.** The full tower: four slots, four side draws, and the height to run deep cuts or to stack upgrade sections above a separation section. This is the chassis a heavy sour crude route needs and the one that can carry structured packing, a catalytic Contactor and a Reactor in the same shell.

**Real machine.** A modern packed and trayed refinery tower, 1990s on: welded stainless-clad insulated shell, platformed at every manway, plate-type overhead exchanger, variable-speed feed pump, transmitters instead of local gauges, lit access. References: Kister, 'Distillation Design' (1992) and 'Distillation Operation' (1990), tower internals and instrumentation; Sulzer Chemtech and Koch-Glitsch column hardware bulletins; API 660 and API 620 shop practice for welded process towers.

**Why it is better than the rung below.** G2 controls reflux; G3 controls the heat as well. A pumparound loop takes heat out of the middle of the tower and puts it into the incoming feed, so the reboiler carries only the trim duty the split actually needs instead of the whole heat of the feed. Insulation is continuous and clad rather than banded, so the shell loses a fraction of what G1's bare riveted barrel lost. Four slots also mean that upgrade steps which used to need a second tower - a wash, a hydrotreat - happen inside this one, and the transfer between them costs nothing at all.

**Hero.** The tower at full height: a 2.4 m shell in continuous stainless cladding on a 1.6 m skirt, four sections making a 10.4 m barrel from 2.2 m to 12.6 m, ringed by a platform at every joint and capped by the painted head at 13.4 m. A 0.2 m pumparound loop runs outside the cladding from the second joint down to the feed skid, the one piece of pipework that reads as a loop rather than a line.

**Tall element.** The crown assembly at 15.0 m: the goose-neck of the overhead line, the plate exchanger hung beside it and a teal-lit mast standard, all standing above the crown platform handrail.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `feed_in` | [0, 2] | west | in | liquid | 0.65 m | ['crude_oil', 'tar', 'diesel', 'naphtha'] |
| `heat_in` | [0, 1] | west | in | heat | 1.05 m | ['heat'] |
| `coolant_in` | [1, 2] | south | in | liquid | 0.65 m | ['water'] |
| `vapour_out` | [2, 1] | east | out | gas | 0.45 m | ['fuel_gas', 'coal_gas', 'olefins'] |
| `bottom_out` | [0, 2] | south | out | liquid | 0.65 m | ['heavy_oil_fraction', 'vacuum_residue', 'tar'] |
| `side_draw_1` | [2, 2] | east | out | liquid | 0.65 m | ['diesel', 'kerosene', 'light_oil', 'aromatics'] |
| `side_draw_2` | [2, 0] | east | out | liquid | 0.65 m | ['naphtha', 'kerosene', 'solvent', 'light_oil'] |
| `side_draw_3` | [2, 2] | south | out | liquid | 0.65 m | ['heavy_oil_fraction', 'lubricant', 'diesel', 'aromatics'] |
| `side_draw_4` | [2, 0] | north | out | liquid | 0.65 m | ['naphtha', 'solvent', 'methanol', 'ethanol'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Slab, bund and skirt | carries the tower, contains and drains spill, and encloses the sump, the reboiler legs and the pumparound take-off | concrete slab 5.6 x 5.6 x 0.6 m with a 0.2 m kerbed bund on the south and east edges, a 0.6 m grated sump at the south-east corner and cast-in pipe sleeves at each port; on it a welded skirt 2.5 m diameter x 1.6 m of 20 mm plate, base ring on twelve anchor chairs, a 0.9 x 1.5 m hinged access door facing south-west with a teal strip over its head, four 0.3 m vent slots and full cladding | concrete, iron, stainless, led_teal | slab over the whole footprint less a 0.2 m margin, 0 to 0.6 m; skirt centred, 0.6 to 2.2 m |
| Slot stack | the four filled slots; each section is a brief of its own and supplies the tower's outside between 2.2 and 12.6 m | four cylindrical sections 2.4 m diameter x 2.6 m, welded with a flanged joint at each junction and clad over the insulation to 2.6 m outside diameter, each with a 0.6 m davit manway facing north-west and a 0.15 m side-draw nozzle facing east | stainless | centre, 2.2 to 12.6 m |
| Domed head | closes the stack and collects the overhead; the painted element | ellipsoidal head 2.4 m diameter and 0.6 m deep on a 0.5 m painted collar, a 0.45 m crown nozzle, a pilot-operated relief valve on a 0.3 m nozzle with an upturned tailpipe, and a 2.0 x 1.4 m grated crown platform with a yellow handrail and a glass-panelled wind screen on its north side | blue, glass, safety_yellow | centre, 12.6 to 13.4 m; platform rail top at 14.5 m |
| Overhead vapour line and plate exchanger | takes the overhead to the reflux drum and the east port, condensing the reflux cut in a fraction of the volume a tube bundle would need | 0.45 m welded and clad pipe from the crown to a goose-neck at 15.0 m, down the east face through an expansion loop at 8.0 m to the flange at 0.45 m, with a 0.45 m gate valve at 1.5 m and painted service bands at the valves and flanges; hung on a bracket beside the goose-neck at 13.2 to 14.6 m a gasketed plate pack 1.2 x 0.6 x 1.4 m between two tie-bar end frames, fed by a coolant riser up the south-east corner, drained by a closed 0.1 m line to the slab sump, and lit by a teal strip along the underside of its bracket | stainless, AirBand, led_teal | from the crown east and down the east face, 0.45 to 15.0 m |
| Reflux drum and pump | holds the condensed overhead and returns a measured part of it to the top section | horizontal drum 1.0 m diameter x 2.4 m with a water boot at one end on a 2.8 x 1.4 m platform, a level transmitter with a teal-lit face, a 0.5 m close-coupled pump under it behind a glass-panelled coupling guard, a 0.1 m reflux line to the top-section nozzle at 12.2 m and a 0.1 m product line to the east downcomer | stainless, glass, led_teal | east face, platform at 10.4 m, drum axis north-south |
| Thermosyphon reboiler and heat throat | boils the bottom liquid; on G3 it carries only the trim duty the pumparound leaves it | vertical shell 0.9 m diameter x 3.6 m on a welded saddle frame, a 0.5 m square refractory throat facing west at 1.05 m into a refractory firing chamber, a 0.35 m boil-up return into the skirt at 1.8 m, a 0.25 m draw-off leg, 100 mm insulation under stainless cladding and a yellow hazard band on the saddle frame at 2.6 m | iron, refractory, stainless, safety_yellow | west side between the skirt and the west edge, 0.6 to 4.2 m |
| Pumparound loop | takes heat out of the middle of the tower and puts it into the feed, so the reboiler does less work for the same split | a 0.2 m clad line from the second-joint draw nozzle at 7.4 m down the south face to a 0.4 m diameter x 1.8 m exchanger lying on the feed skid, then a 0.2 m return riser to the section below at 5.0 m, with a variable-speed 0.4 m pump under the exchanger, two isolating valves with stem position indicators and painted service bands | stainless, AirBand | south face, 0.5 m outboard of the cladding, 0.8 to 7.4 m |
| Feed pump skid | lifts feed from the west port, takes the pumparound and bottoms heat into it, and sets the rate | 0.8 m variable-speed motor on a 2.2 x 1.1 m welded bedplate driving a centrifugal pump behind a glass-panelled coupling guard, suction at the west edge at 0.65 m, a 0.5 m diameter x 2.0 m feed-bottoms exchanger beside it, a teal-lit local drive panel and a 0.2 m riser up the south-west face to the feed nozzle at 7.4 m | stainless, glass, led_teal | south-west corner, bedplate 0.6 to 0.75 m, motor top 1.8 m |
| Bottom draw, transmitter bridle and instrument cabinet | takes residue off the sump under level control, shows the level as a lit reading and gathers the tower's transmitters at ground level | a 0.35 m sump nozzle to a 0.25 m line through the feed-bottoms exchanger to the south flange at 0.65 m, a control valve with a smart positioner at 1.1 m, and a 1.4 m guided-wave level bridle with a teal-lit head and a red band at the trip level; beside it a light grey cabinet 1.0 x 0.4 x 1.3 m on legs at 0.9 m with a glass door, a row of lit indicator faces and stainless impulse tubing rising to the reboiler, the four draws and the bridle | stainless, led_teal, signal_red, CasingGrey, glass | south-west, inside and just outside the skirt line, 0.6 to 2.2 m; cabinet facing the south-west camera |
| Side-draw manifold | carries four cuts down the east face through their own seals and control valves to four ports | a welded rack 0.6 m off the cladding with four 0.15 m draw lines, each with a 0.4 m diameter x 0.7 m seal drum, a control valve at 1.3 m, a thermowell and a painted service band; the lowest line turns at 1.0 m to the south face of the south-east corner and the highest turns at 1.0 m to the north face of the north-east corner | stainless, AirBand | east face and around both east corners, 0.65 to 12.0 m |
| Stair tower and platform ring | reaches four manways, the reflux platform and the crown | welded tower 1.3 x 1.8 m with four flights of 0.9 m stair, a ring platform at every section joint (4.8 m, 7.4 m, 10.0 m, 12.6 m), yellow handrails and toe-plates, and continuous teal LED strips under the stringer and each platform edge | stainless, safety_yellow, led_teal | north side, 0 to 14.6 m |

**Paths.**
- feed_in (west [0,2], 0.65 m liquid) -> Feed pump skid suction -> variable-speed centrifugal pump -> feed-bottoms exchanger -> pumparound exchanger -> 0.2 m riser up the south-west face -> feed nozzle at 7.4 m between the second and third sections.
- heat_in (west [0,1], 1.05 m square throat) -> Thermosyphon reboiler and heat throat firing chamber -> boil-up return at 1.8 m -> skirt -> Slot stack. Docks a Burner heat_out (east [2,1], 1.05 m) standing directly west.
- Slot stack overhead -> Domed head crown nozzle -> Overhead vapour line and plate exchanger -> Reflux drum and pump: the pumped part returns up the 0.1 m reflux line to the top-section nozzle at 12.2 m, the rest joins the east downcomer -> vapour_out (east [2,1], 0.45 m), docking the installed Condenser gas_in (west [0,1], 0.45 m) standing directly east.
- coolant_in (south [1,2], 0.65 m liquid) -> riser up the south-east corner -> plate pack -> 0.1 m warm-water drain -> sump in the slab bund. Docks a Coolant Valve coolant_out (north [1,0], 0.65 m) standing directly south.
- Second-joint draw nozzle at 7.4 m -> Pumparound loop down the south face -> exchanger on the feed skid -> variable-speed pump -> 0.2 m return riser -> back into the section below at 5.0 m. An internal loop with no port: it exists to move heat from the tower into the feed.
- Slot stack bottom -> skirt sump -> Thermosyphon reboiler draw-off and boil-up -> Bottom draw, transmitter bridle and instrument cabinet -> feed-bottoms exchanger -> control valve -> bottom_out (south [0,2], 0.65 m).
- Lowest section east nozzle -> seal drum -> control valve -> turn at the south-east corner -> side_draw_3 (south [2,2], 0.65 m); second section -> side_draw_1 (east [2,2], 0.65 m); third section -> side_draw_2 (east [2,0], 0.65 m); top section -> turn at the north-east corner -> side_draw_4 (north [2,0], 0.65 m). All four run in the Side-draw manifold.

**Paint.** painted: the ellipsoidal head, its 0.5 m collar and the reflux drum shell: the top 1.1 m of the tower plus the one outboard vessel, about a tenth of what the cameras see and all of it above 10 m; plain: the whole clad barrel, skirt, reboiler, pumparound, feed skid, manifold, stair and slab stay stainless cladding and concrete

**Accents.** led_teal: continuous strips under the stair stringer and every platform edge, the lit faces of the reflux and bottom level transmitters and the drive panel, the strip over the skirt door and the strip under the plate-exchanger bracket (TL5 cue, on the tall element and at every place a person stands); safety_yellow: handrails and toe-plates on the stair, the four ring platforms and the crown, and the hazard band on the reboiler saddle at 2.6 m - all above 2.6 m or on the north face, never within 1 m of a port; glass: the wind screen on the crown platform, the coupling guards on both pumps and the instrument cabinet door; signal_red: the trip band on the bottom level bridle; AirBand: painted service bands at the valves and flanges of the overhead line, the pumparound and the side-draw manifold

**Moves.** FeedPump (turns at a visibly varying speed with the feed rate, seen through the glass coupling guard); PumparoundPump (turns whenever the tower is hot, stops when the reboiler is cold); RefluxPump (turns while reflux is running); ManwayDavits (swing a cover clear when a section is being serviced; parked closed in play); BottomControlValve (strokes in small steps as the guided-wave level moves)

**States.** idle: teal strips dim, transmitter faces dark, all three pumps still, throat dark, seal-drum glasses dry; running: teal strips and transmitter faces lit, ember glow at the throat, all four seal drums running, the three pumps turning at different speeds, a heat shimmer off the pumparound exchanger; blocked: the level bridle reading into its red trip band, bottoms valve shut, feed pump stopped, teal strips switching to a slow pulse and the relief valve lifting on the head

**Differs from the rung below.** hero grows another section: the barrel goes from 7.8 m over three slots to 10.4 m over four and the tower from 12.0 m to 15.0 m, and it gains a pumparound loop on the south face and a ring platform at every joint; material era moves from welded painted steel with banded lagging and local gauges (TL4) to continuous stainless cladding, plate exchangers, glass guards and lit transmitters (TL5); the horizontal tube-bundle overhead condenser is replaced by a plate pack a third its size; accent count rises from four to five and changes kind: teal LED strips run the full height of the stair and every platform, where G2 had one amber stack light and no lighting at all

**Capital components.** vessel, piping, frame, motor, moving_parts, concrete, insulation, durable_alloy

**Open questions.**
- A four-slot tower can hold a Contactor or a Reactor section as well as trays, so the chassis ports may carry goods no separation recipe produces (a washed kerosene, a hydrotreated diesel). Does a side draw take the grade of the section it comes from, or does the chassis publish one grade for the whole tower?
- The pumparound is modelled as chassis pipework with no port. If it is meant to reduce the tower's heat demand in play, that saving has to be a property of the G3 chassis rather than of any section, and the recipe rules have no place for it yet.
- At 15 m this is the tallest thing in the game on a 3x3 footprint. Confirm the strategy camera and the enclosure roof cut-out can take a 15 m tower on a 6 x 6 m pad before the G3 geometry is built.

## Fractionating Tray G1 · Bubble cap (`fractionating_tray_g1`)

fractionating_tray · G1 · TL3 · chemistry · slot_section · footprint 1×1, up to 2.6 m

**Role.** The section that actually separates. Dropped into a Column slot it gives the tower three contacting stages: vapour from the section below bubbles up through a layer of liquid held on each tray, the liquid runs back down a downcomer to the section beneath, and the cut that collects on the bottom tray leaves through the section's east nozzle into the chassis side-draw rack. Two of these in a G1 chassis make the first crude or tar tower.

**Real machine.** A riveted bubble-cap tray section of the 1920s and 30s, the standard tower internal before sieve decks: cast iron caps on riveted risers, segmental downcomer, an adjustable outlet weir. References: Badger & McCabe, 'Elements of Chemical Engineering' (1936), bubble-cap plate construction; AIChE 'Bubble Tray Design Manual' (1958), cap and riser proportions; W. L. Nelson, 'Petroleum Refinery Engineering' (1936), tray spacing in crude towers.

**Why it is better than the rung below.** There is no rung below: this is what a Column has instead of an empty shell. A single flash - which is all a Retort and Condenser give - takes one step of separation. Three bubble-cap trays take three, each one a fresh contact between rising vapour and falling liquid, so the cut that leaves the east nozzle is a far narrower boiling range for the same reboiler fire. The cap is what makes it work at low rates: the riser and its inverted cap hold a seal of liquid on the deck even when the tower is barely boiling, so an early plant that runs its column half-loaded still separates.

**Hero.** The section shell: a 2.4 m diameter riveted cylinder 2.6 m tall with a 90 mm bolted flange ring at each end, its top 0.7 m painted and the bare iron below carrying three raised rivet bands - one per tray - so the player counts the stages from outside.

**Tall element.** The section is a 2.6 m band of the chassis tower; its own vertical cue is the cleat rail carrying the thermometer-pocket cable, which runs the full height of the shell on the south-east quadrant and lines up with the rail on the section below.

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Section shell, flange rings and paint collar | the pressure boundary and the joint to the sections above and below; carries the tower's colour on this section | riveted cylinder 2.4 m diameter x 2.6 m of 10 mm plate with a 90 mm flange ring and 32 bolts at each end; the top 0.7 m above the upper rivet band is painted, the rest bare | iron, blue | the whole section, 0 to 2.6 m in section coordinates |
| Bubble-cap trays | the three contacting stages: vapour bubbles through liquid held on each deck | three decks of 12 mm plate at 0.75 m spacing, each carrying 19 cast bubble caps 0.1 m diameter with slotted skirts on 0.07 m risers, a 50 mm adjustable outlet weir bolted to the deck edge and a 0.08 m inlet seal pan; the decks and their caps are what an open manway shows | iron | inside the shell at 0.35 m, 1.10 m and 1.85 m |
| Downcomer box and sight glasses | carries liquid from each deck down to the next and shows outside that it is doing so | a bolted-on segmental box 0.5 x 0.25 m in plan and 2.3 m tall standing proud of the shell, with a 0.15 m sight glass in a brass frame at each deck level and a 0.1 m seal leg through the bottom flange into the section below | iron, brass | north-east quadrant of the shell, 0.1 to 2.4 m |
| Manway and cover | the way in to change caps or clean decks; the reason the trays can be seen at all | 0.5 m bolted manway with a 16-bolt raised-face cover, a cast hinge lug on one side and a lifting eye above; when open it shows the middle deck and its caps | iron | north-west face at 1.30 m, turned to the chassis stair landing |
| Side-draw pan and nozzle | collects the cut off the bottom deck and hands it to the chassis side-draw rack | a 0.6 m half-moon draw pan under the bottom deck feeding a 0.15 m flanged nozzle through the shell, with a 0.1 m internal standpipe that sets the pan level | iron | east face at 0.30 m, pan inside the shell at 0.25 to 0.35 m |
| Tray bands, cleat rail and thermometer pockets | tells the player from outside how many stages this section has, and carries the one electrical item on it | three raised rivet bands 0.1 m wide at the deck lines, a 0.06 m cleat rail up the south-east quadrant, two 0.05 m thermometer pockets tapped into the shell at the top and bottom decks, and a black cable from the upper pocket head down the rail to the section joint | iron, cable_black | outside the shell: bands at 0.35 m, 1.10 m and 1.85 m; rail from 0.1 to 2.5 m on the south-east |

**Paths.**
- No edge ports: a slot section is bolted between two flanged joints. Vapour enters through the bottom flange from the section or skirt below, passes up through the risers and caps of the three trays and leaves through the top flange; liquid enters over the top flange from above, crosses each deck, falls down the Downcomer box and seal leg into the section below; the cut collected on the bottom deck leaves through the Side-draw pan and nozzle into the chassis Side-draw rack and so to that slot's side_draw port. People reach the section by the chassis stair landing and the Manway; the thermometer cable joins the chassis cleat rail at the lower flange.

**Paint.** painted: the top 0.7 m of the shell, above the upper rivet band - the section's own band of tower colour, so a stack of sections reads as a striped tower rather than one long pipe; plain: the lower two-thirds of the shell, the downcomer box, manway, draw pan and rivet bands stay bare riveted iron

**Accents.** cable_black: the thermometer-pocket cable on the cleat rail up the south-east quadrant, the only electrical item on the section (TL3 cue); brass: the three sight-glass frames on the downcomer box

**Moves.** ManwayCover (swings clear to show the middle deck when the section is being serviced; parked bolted shut in play); DowncomerLevel (stands higher in each sight glass as the tower is pushed harder)

**States.** idle: all three sight glasses dry and dark, shell cold, cable slack; running: liquid standing a third of the way up each sight glass and visibly moving, a faint heat shimmer above the painted collar, the lowest glass darkest with the heaviest cut; blocked: all three glasses full to the top and still, liquid backing up into the deck above

**Differs from the rung below.** first rung

**Capital components.** vessel, sheet, fastener, iron

**Open questions.**
- Tray count per section (three at G1, five at G2, six at G3) is the visible difference between the rungs, but the recipe rules speak of one slot as one separation step. Should the section's tray count multiply the slot's separation, or is it purely a visual cue?
- The side-draw pan takes the cut off the bottom deck only. If a section is ever allowed to draw from an intermediate deck the shell needs a second nozzle, which would change the section outside on every rung.

## Fractionating Tray G2 · Sieve tray (`fractionating_tray_g2`)

fractionating_tray · G2 · TL4 · chemistry · slot_section · footprint 1×1, up to 2.6 m

**Role.** The same slot, more stages. A sieve deck is a perforated plate with no caps, so it is thin enough to stand five decks in the section where bubble caps stood three, and cheap enough to make the tower a commodity rather than a set of castings. This is the standard section for a working refinery column.

**Real machine.** A welded sieve-tray section of the 1950s and 60s: perforated decks on welded support rings, bolted manway with a davit, insulated and clad shell, external downcomer with gauge glasses. References: Kister, 'Distillation Design' (1992), sieve tray hydraulics and weeping; Van Winkle, 'Distillation' (1967), perforated plate design; Shell and BP refinery tower internals standards of the 1960s.

**Why it is better than the rung below.** A bubble cap is a casting, a riser and a slotted skirt on every hole; a sieve deck is a plate with holes punched in it. Losing the caps removes most of the metal and most of the pressure drop, so the deck spacing can fall from 0.75 m to 0.5 m and five stages fit in the same 2.6 m section - two-thirds more separation in the same shell, with less resistance for the reboiler to push against. The price is turndown: below about half rate the liquid weeps through the holes instead of standing on the deck, which is why the section carries a weep-warning glass at the bottom deck.

**Hero.** The section shell: a 2.4 m welded cylinder 2.6 m tall clad over 50 mm insulation to 2.6 m outside diameter, its top 0.7 m painted, with five shallow cladding bands at the deck lines and a davit manway on the north-west.

**Tall element.** The davit post beside the manway: a 1.4 m yellow-banded post standing proud of the cladding on the north-west, the one thing on the section that breaks its cylinder.

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Section shell, cladding and paint collar | the pressure boundary, its insulation and the section's band of tower colour | welded cylinder 2.4 m diameter x 2.6 m of 12 mm plate with a flanged joint at each end, 50 mm mineral insulation under a sheet cladding to 2.6 m outside diameter, five shallow raised bands at the deck lines, and the top 0.7 m of cladding painted | iron, stainless, blue | the whole section, 0 to 2.6 m in section coordinates |
| Sieve decks | the five contacting stages: vapour jets through the perforations and holds a layer of liquid on each deck | five perforated decks of 3 mm stainless plate at 0.5 m spacing on welded support rings, each with about 1,800 holes of 12 mm on a 35 mm triangular pitch, a 60 mm outlet weir and a bolted removable centre panel; the decks and their hole fields are what an open manway shows | stainless | inside the shell at 0.25 m, 0.75 m, 1.25 m, 1.75 m and 2.25 m |
| Downcomer and gauge glasses | carries liquid from deck to deck and shows the level and the weep point from outside | an external welded downcomer 0.45 x 0.22 m in plan and 2.3 m tall with a 0.15 m gauge glass in a stainless frame at each deck, a 0.1 m seal leg into the section below, and a red-banded weep-warning glass at the bottom deck | stainless, signal_red | north-east quadrant, 0.1 to 2.4 m |
| Davit manway | the way in to lift decks out; the section's silhouette break | 0.6 m manway with a raised-face cover on a 1.4 m davit post, sixteen swing bolts, and a yellow hazard band around the post and the cover rim | stainless, safety_yellow | north-west face at 1.30 m, post rising to 2.5 m, turned to the chassis stair landing |
| Side-draw pan and nozzle | collects the cut off the bottom deck and hands it to the chassis side-draw manifold | a 0.6 m half-moon draw pan under the bottom deck feeding a 0.15 m flanged nozzle through the shell and cladding, with an internal 0.1 m standpipe setting the pan level and a thermowell beside the nozzle | stainless | east face at 0.30 m, pan inside the shell at 0.20 to 0.30 m |
| Nameplate and tapping set | says what is in the section and gives the chassis its readings from it | a stamped plate 0.25 x 0.15 m reading the deck count, hole area and design rate, with two 0.05 m thermowells and a 0.025 m pressure tapping tapped through the cladding beside it and tubing dropped to the chassis rack | stainless, AirBand | south-west face at 1.5 m, facing the south-west camera |

**Paths.**
- No edge ports: the section is bolted between two flanged joints. Vapour enters through the bottom flange, jets up through the perforations of the five Sieve decks and leaves through the top flange; liquid enters over the top flange, crosses each deck and falls down the Downcomer and seal leg into the section below; the cut collected on the bottom deck leaves through the Side-draw pan and nozzle into the chassis Side-draw manifold and so to that slot's side_draw port. People reach the section by the chassis stair landing and the Davit manway; the thermowell and pressure tubing drop to the chassis instrument rack at the lower flange.

**Paint.** painted: the top 0.7 m of the cladding, above the highest deck band - the section's band of tower colour; plain: the lower two-thirds of the cladding, the downcomer, davit, draw nozzle and deck bands stay bare sheet and stainless

**Accents.** safety_yellow: the hazard band around the davit post and the manway cover rim on the north-west, well clear of the side-draw nozzle (TL4 cue); signal_red: the weep-warning glass band at the bottom deck, the one reading that says the tower is running too slowly to separate; AirBand: the painted service band on the thermowell and pressure tubing where it leaves the cladding

**Moves.** ManwayDavit (swings the cover clear of the opening and back; parked closed in play); DowncomerLevel (rises and falls through the five gauge glasses with the tower rate)

**States.** idle: all five gauge glasses dry, cladding cold, weep glass dark; running: liquid standing in all five glasses and visibly moving, cladding warm to a faint shimmer at the painted collar; blocked: glasses full to the top and still; at low rate instead the weep-warning glass at the bottom deck runs empty while the ones above stay full

**Differs from the rung below.** hero changes count and construction: three cast-cap decks at 0.75 m spacing become five perforated decks at 0.5 m, so the visible band count on the shell goes from three to five and the internals seen through the manway change from a field of cast caps to a punched plate; material era moves from a riveted iron shell with brass sight-glass frames (TL3) to a welded shell with mineral insulation, sheet cladding and stainless decks (TL4); the section gains a diameter, from 2.4 m bare to 2.6 m clad; accent count goes from two (cable, brass) to three (yellow davit band, red weep glass, painted service band) and the black cable disappears with the mercury thermometers

**Capital components.** vessel, sheet, fastener, insulation

**Open questions.**
- A sieve section separates better than a bubble-cap section but only above about half rate. If turndown is to be modelled at all, it has to be a property of the section rather than the chassis - and nothing in the recipe rules currently makes a module worse when it is run slowly.

## Fractionating Tray G3 · Valve tray (`fractionating_tray_g3`)

fractionating_tray · G3 · TL4 · chemistry · slot_section · footprint 1×1, up to 2.6 m

**Role.** The sieve deck's turndown problem solved. Each hole gets a liftable disc that rises with the vapour and drops back when the rate falls, so the deck keeps its liquid seal from full rate down to a fifth of it. The same slot, six stages, and a column that separates just as well when the settlement is running it at half load.

**Real machine.** A valve-tray section of the 1960s and 70s: Koch Flexitray or Glitsch Ballast type liftable discs on a perforated deck, twin segmental downcomers, bolted deck inspection hatches on the shell. References: Kister, 'Distillation Design' (1992), valve tray hydraulics and turndown; Koch-Glitsch 'Ballast Tray Design Manual'; Glitsch Bulletin 4900 valve unit proportions.

**Why it is better than the rung below.** A sieve deck holds liquid only while the vapour jets hard enough; at low rate it weeps and the stage stops working. A valve unit is a light disc on three legs that lifts as far as the vapour needs and sits down when the vapour stops, so the open area follows the rate instead of being fixed at build time. That buys two things: six decks fit where five did, because the discs recover pressure drop the fixed holes wasted; and the section keeps all six stages at a fifth of design rate, so a plant that runs its column in short bursts gets the same product quality as one running flat out.

**Hero.** The section shell: a 2.4 m welded cylinder 2.6 m tall clad to 2.6 m outside diameter with six deck bands, and a vertical row of six 0.25 m bolted inspection hatches up the south face - the tell-tale of a valve section and the one thing that reads at distance.

**Tall element.** The twin downcomer boxes: two welded boxes standing 2.3 m up the north-east and south-east quadrants, wider and more obvious than the single box of G1 and G2, plus the 1.4 m davit post on the north-west.

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Section shell, cladding and paint collar | the pressure boundary, its insulation and the section's band of tower colour | welded cylinder 2.4 m diameter x 2.6 m of 12 mm plate with a flanged joint at each end, 50 mm insulation under sheet cladding to 2.6 m outside diameter, six shallow raised bands at the deck lines, and the top 0.7 m of cladding painted | iron, stainless, blue | the whole section, 0 to 2.6 m in section coordinates |
| Valve decks | the six contacting stages, each holding its liquid seal from full rate down to a fifth of it | six decks of 3 mm stainless plate at 0.42 m spacing, each with about 90 liftable valve units - 48 mm discs on three legs standing 8 mm open at rest and 16 mm at full lift - plus a 50 mm outlet weir and a bolted centre panel; the field of discs, some up and some down, is what an open hatch shows | stainless | inside the shell at 0.20 m, 0.62 m, 1.04 m, 1.46 m, 1.88 m and 2.30 m |
| Deck inspection hatches | lets a deck be checked without opening the main manway; the section's outside signature | six 0.25 m bolted hatches in a vertical row up the south face, one just above each deck, each with a four-bolt cover, a lifting handle and a red band on the cover rim warning that it must not be opened while the tower is up | stainless, signal_red | south face at 0.30 m, 0.72 m, 1.14 m, 1.56 m, 1.98 m and 2.40 m, facing the south-west camera |
| Twin downcomer boxes | carries liquid from deck to deck down two paths, so six decks can be crossed in the same height | two external welded boxes 0.4 x 0.2 m in plan and 2.3 m tall, each with a 0.15 m gauge glass at alternate decks and a 0.1 m seal leg into the section below; decks alternate which box they drain to | stainless | north-east and south-east quadrants, 0.1 to 2.4 m |
| Davit manway | the way in to lift decks and replace valve units | 0.6 m manway with a raised-face cover on a 1.4 m davit post, sixteen swing bolts, and a yellow hazard band around the post and the cover rim | stainless, safety_yellow | north-west face at 1.30 m, post rising to 2.5 m, turned to the chassis stair landing |
| Side-draw pan and nozzle | collects the cut off the bottom deck and hands it to the chassis side-draw manifold | a 0.6 m half-moon draw pan under the bottom deck feeding a 0.15 m flanged nozzle through the shell and cladding, with an internal 0.1 m standpipe setting the pan level and a thermowell beside it | stainless | east face at 0.30 m, pan inside the shell at 0.15 to 0.25 m |
| Turndown plate and tapping set | says what the section will do and gives the chassis its readings | a stamped plate 0.25 x 0.15 m reading deck count, valve count and the turndown ratio, with two 0.05 m thermowells and a 0.025 m differential pressure tapping pair across the deck stack, tubing dropped to the chassis rack under a painted service band | stainless, AirBand | south-west face at 1.5 m, facing the south-west camera |

**Paths.**
- No edge ports: the section is bolted between two flanged joints. Vapour enters through the bottom flange, lifts the discs of the six Valve decks in turn and leaves through the top flange; liquid enters over the top flange, crosses each deck and falls down one of the Twin downcomer boxes into the section below, alternating boxes deck by deck; the cut collected on the bottom deck leaves through the Side-draw pan and nozzle into the chassis Side-draw manifold and so to that slot's side_draw port. People reach the section by the chassis stair landing, the Davit manway and the six Deck inspection hatches; thermowell and differential-pressure tubing drops to the chassis rack at the lower flange.

**Paint.** painted: the top 0.7 m of the cladding, above the highest deck band - the section's band of tower colour; plain: the lower two-thirds of the cladding, both downcomer boxes, the hatch row, davit and draw nozzle stay bare sheet and stainless

**Accents.** safety_yellow: the hazard band around the davit post and the manway cover rim on the north-west (TL4 cue); signal_red: a band on each of the six deck-hatch cover rims, marking the covers that must not be opened while the tower is up; AirBand: the painted service band on the thermowell and differential-pressure tubing where it leaves the cladding

**Moves.** ValveDiscs (lift about 8 mm as vapour rate rises and drop back when it falls; seen through an open Deck inspection hatch, some up and some down); ManwayDavit (swings the cover clear and back; parked closed in play); DowncomerLevel (rises and falls in the alternating gauge glasses with the tower rate)

**States.** idle: all gauge glasses dry, discs seated flat, cladding cold; running: liquid in every glass on both boxes, cladding warm, a faint chatter of discs where a hatch is open; blocked: both boxes' glasses full to the top and still, discs held fully lifted

**Differs from the rung below.** hero changes count and mechanism: five fixed perforated decks at 0.5 m become six decks at 0.42 m carrying about 90 liftable valve units each, and the single downcomer box becomes two, so the section is visibly busier on both east quadrants; accent count rises from three to four and the silhouette changes: a vertical row of six red-banded deck inspection hatches now runs up the south face, where G2 had a smooth clad wall and a single nameplate; the section stops being a fixed-geometry part: its one moving group, the valve discs, lifts and seats with the tower rate, which nothing below G3 does

**Capital components.** vessel, sheet, fastener, insulation, moving_parts

**Open questions.**
- G2 and G3 are both TL4, so they differ by hero scale, accent count and silhouette rather than by material era. Confirm that is acceptable for two adjacent rungs, or move the valve tray to TL5, which would leave no TL4 tray at all.
- The turndown a valve tray buys has no expression in the recipe rules. If it is to be more than a look, the owner needs to decide whether a column below some fraction of rate loses product grade, and whether G3 is what removes that penalty.

## Fractionating Tray G4 · Structured packing (`fractionating_tray_g4`)

fractionating_tray · G4 · TL5 · chemistry · slot_section · footprint 1×1, up to 2.6 m

**Role.** Trays replaced by geometry. Two beds of corrugated sheet give the vapour a vast wetted surface at almost no pressure drop, so a single slot does the work of several trayed ones and a vacuum column becomes possible at all. This is the section a deep-cut lubricant or vacuum-residue tower needs, and the one that lets a four-slot chassis reach cuts a trayed tower cannot.

**Real machine.** A structured-packing section of the 1980s on: corrugated stainless sheet elements in 0.2 m layers rotated 90 degrees between them, a trough-type liquid distributor over each bed, a support grid and a collector. References: Kister, 'Distillation Design' (1992), packed tower internals; Sulzer Chemtech Mellapak and Koch-Glitsch Flexipac bulletins; Billet, 'Packed Towers in Processing and Environmental Technology' (1995).

**Why it is better than the rung below.** A tray forces all the vapour through a layer of liquid, which costs pressure on every stage; six trays cost six pressure drops. Structured packing makes the liquid run as a thin film down a corrugated sheet and lets the vapour pass along the channels, so a metre of packing gives several theoretical stages at a fraction of a single tray's drop. Two 1.0 m beds in this section separate better than the six valve trays below it, and because the whole section barely resists flow, the tower above the reboiler can be run under vacuum - which drops boiling points far enough to cut heavy oil without cracking it. The catch is wetting: the beds only work if the distributor puts liquid on every square, which is why the distributor, not the packing, is the part under the glass port.

**Hero.** The section shell: a 2.4 m welded cylinder 2.6 m tall in continuous stainless cladding with no deck bands at all - two tall smooth bands instead, split by a single distributor collar at mid-height, its top 0.7 m painted.

**Tall element.** The distributor collar and its glass inspection port at 1.30 m, teal-lit from inside so the falling liquid curtain shows through it; with the davit post above it, it is the section's whole silhouette.

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Section shell, cladding and paint collar | the pressure boundary, its insulation and the section's band of tower colour | welded cylinder 2.4 m diameter x 2.6 m of 12 mm plate with a flanged joint at each end, 60 mm insulation under continuous stainless cladding to 2.6 m outside diameter, two smooth 1.0 m bands split by a raised 0.3 m distributor collar at mid-height, and the top 0.7 m painted | stainless, blue | the whole section, 0 to 2.6 m in section coordinates |
| Packed beds and support grids | the contacting surface: a thin liquid film on corrugated sheet with the vapour passing along the channels | two beds each 2.35 m diameter x 1.0 m of corrugated stainless sheet elements in five 0.2 m layers rotated 90 degrees between layers, each bed sitting on a welded gas-injection support grid 0.12 m deep with a hold-down grid above it | stainless | inside the shell, lower bed 0.25 to 1.25 m, upper bed 1.45 to 2.45 m |
| Liquid distributors | puts liquid evenly on every square of the bed below; the part that decides whether the packing works at all | two trough-type distributors 2.3 m across and 0.25 m deep, each a set of parallel troughs with 260 drip tubes on a 0.1 m grid and a parting box fed from the centre; the lower one sits under the distributor collar, the upper one just inside the top flange | stainless | inside the shell at 1.30 m and 2.48 m |
| Davit manway and glass port | the way in to lift a bed out, and the window on the distributor that makes the section readable | 0.6 m manway with a raised-face cover on a 1.2 m davit post and a yellow hazard band; beside it in the distributor collar a 0.2 m glass inspection port in a stainless holder with a teal LED ring inside it lighting the falling liquid curtain | stainless, glass, led_teal, safety_yellow | manway on the north-west at 1.90 m, glass port on the south-west at 1.30 m facing the south-west camera |
| Side-draw collector and nozzle | catches everything running off the bottom bed and hands it to the chassis side-draw manifold | a chimney-tray collector 2.35 m across with six 0.15 m vapour risers and hats, draining to a 0.15 m flanged nozzle through the shell and cladding, with a thermowell and a 0.025 m pressure tapping beside it under a painted service band | stainless, AirBand | east face at 0.30 m, collector inside the shell at 0.15 to 0.25 m |
| Bed differential head | the one reading that says whether the beds are wetting properly or flooding | a lit transmitter head 0.2 x 0.15 m on a stainless bracket with impulse tubing tapped above and below each bed, its face showing a teal bar that turns to a red band at the flood point, and tubing dropped to the chassis rack | stainless, led_teal, signal_red | south face at 1.6 m, facing the south-west camera |

**Paths.**
- No edge ports: the section is bolted between two flanged joints. Vapour enters through the bottom flange, passes up through the Side-draw collector's risers, along the channels of both Packed beds and out through the top flange; liquid enters over the top flange into the upper Liquid distributor, films down the upper bed, is gathered and redistributed by the lower distributor under the collar, films down the lower bed and lands on the Side-draw collector, which drains through the nozzle into the chassis Side-draw manifold and so to that slot's side_draw port; what the collector does not draw falls through its downcomer into the section below. People reach the section by the chassis stair landing and the Davit manway, and read it through the glass port and the Bed differential head, whose tubing drops to the chassis rack at the lower flange.

**Paint.** painted: the top 0.7 m of the cladding above the upper bed - the section's band of tower colour, kept to the same height as every other section so a mixed stack still reads as one striped tower; plain: both smooth 1.0 m bed bands, the distributor collar, davit, collector nozzle and instrument bracket stay stainless cladding

**Accents.** led_teal: the LED ring inside the glass inspection port lighting the distributor curtain, and the lit bar on the bed differential head (TL5 cue, both on the section's one readable feature); glass: the 0.2 m inspection port in the distributor collar; safety_yellow: the hazard band on the davit post, on the north-west and clear of the draw nozzle; signal_red: the flood band at the top of the bed differential scale; AirBand: the painted service band where the collector tubing leaves the cladding

**Moves.** DistributorCurtain (a curtain of liquid threads falls from the tubes onto the bed, thickening with the tower rate; the only motion, seen through the glass port); ManwayDavit (swings the cover clear and back; parked closed in play)

**States.** idle: glass port dark, LED ring off, transmitter bar unlit, cladding cold; running: the LED ring lit and a steady curtain of liquid threads falling behind the glass, the differential bar lit teal and low, a faint shimmer above the painted collar; blocked: the curtain gone to a flooded sheet of liquid standing in the distributor, the differential bar risen into its red flood band, the LED ring pulsing

**Differs from the rung below.** hero stops being a stack of decks: six valve trays at 0.42 m become two 1.0 m beds of corrugated sheet with a distributor over each, so the shell loses its six deck bands and the row of hatches and becomes two smooth bands split by one distributor collar - a completely different silhouette; material era moves from welded steel with sheet cladding and mechanical gauge glasses (TL4) to continuous stainless cladding with a glass inspection port, an LED-lit distributor and a lit differential transmitter (TL5); accent count rises from four to five and the section gains its first light: the teal ring behind the glass port is the only illuminated thing on any tray rung

**Capital components.** vessel, sheet, fastener, insulation, durable_alloy

**Open questions.**
- Packing is what makes a vacuum column possible, but nothing in the chassis provides vacuum. If deep cuts (lubricant base oil, vacuum residue) are to need one, the Column ladder needs an ejector or a vacuum pump somewhere - on the G3 chassis, as a fifth slot section, or as a separate module.
- The packed section has two beds and no trays, so 'tray count' stops being the ladder's visual language at G4. Confirm the owner is happy for the top rung to break the counting cue rather than showing, say, eight notional stages as eight bands.

## Contactor G1 · Basic scrubber (`contactor_g1`)

contactor · G1 · TL2 · chemistry · module · footprint 3×3, up to 7.0 m

**Role.** Washes a gas with a liquid. Standing in the gas line between a Retort and a Condenser it takes ammonia and tar fog out of raw coal gas with water, and the loaded liquor leaves north as ammonia liquor. The media decides the product, which is the whole point of the ladder: water gives ammonia liquor, wash oil gives benzole, lime slurry takes acid gases out. It is the module that turns Coal Gas G1 into scrubbed town gas.

**Real machine.** A gasworks coke-packed scrubber tower of about 1860 to 1900: square brick shell with iron corner straps, oak grid decks carrying broken coke, a reaction-driven rotating water spray at the top and a hydraulic seal at the base so the gas cannot follow the liquor out. References: Meade, 'Modern Gasworks Practice' (1916), washer-scrubbers and tower scrubbers; the Beckton and Nine Elms tower scrubbers of the London gasworks; Hughes, 'The Gas Engineer's Handbook', liquor seals and standpipes.

**Why it is better than the rung below.** There is no rung below: the alternative is no scrubber, where gas goes to the holder carrying its ammonia and its tar fog, fouls every main downstream and loses the ammonia entirely. Packing is what makes a tower beat a tank: broken coke spread over five grid decks gives hundreds of square metres of wetted film in six cubic metres of brickwork, so one pass at walking speed takes out what a bubbling tank could not manage in many. The water is gravity-fed and the spray turns on its own reaction, so the whole module runs without a single drive.

**Hero.** The brick tower: a 2.6 x 2.6 m square shaft of 0.34 m brickwork standing 5.4 m out of the slab a little north of centre, banded by iron corner straps and tie rods every 1.2 m, with a 0.6 m cleaning door on the south face through which the wet coke and the running film can be seen.

**Tall element.** The cast top cover with its painted hood and the overflow bell of the water standpipe beside it, topping out at 7.0 m - the only thing on the module above brick height.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `gas_in` | [0, 1] | west | in | gas | 0.45 m | ['coal_gas', 'fuel_gas', 'air_gas'] |
| `gas_out` | [2, 1] | east | out | gas | 0.45 m | ['coal_gas', 'fuel_gas', 'air_gas'] |
| `media_in` | [1, 2] | south | in | liquid | 0.65 m | ['water', 'aromatics', 'solvent'] |
| `spent_out` | [0, 0] | north | out | liquid | 0.65 m | ['ammonia_liquor', 'black_water', 'sour_water'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Slab and liquor sump | carries the tower and holds the liquor the tower drains into | concrete slab 5.6 x 5.6 x 0.3 m with a brick-lined sump 1.2 x 1.2 x 0.8 m sunk at the north-west corner, a cast grating over it and a brick kerb round the tower base | concrete, brick, iron | whole footprint less a 0.2 m margin, -0.5 to 0.3 m |
| Brick tower | the shell: holds the packing, the gas and the falling water | square brick shaft 2.6 x 2.6 m in plan and 5.4 m tall, walls 0.34 m of engineering brick in English bond, wrought-iron corner straps and four tie rods with cast washer plates every 1.2 m, a 0.6 x 0.9 m cast cleaning door on the south face at 1.2 m and a second at 3.6 m | brick, iron | centred 0.3 m north of the pad centre, 0.3 to 5.7 m |
| Coke packing on timber grids | spreads the water into a film over a huge surface so the gas meets liquid everywhere | five oak grid decks of 0.1 m square bars at 0.12 m gaps, at 0.9 m spacing, each carrying 0.35 m of broken coke of about 0.06 m size; the top deck is visible through the upper cleaning door | wood, dark | inside the tower at 1.0, 1.9, 2.8, 3.7 and 4.6 m |
| Rotating spray head | throws the wash liquor evenly over the top deck; the module's one moving part and it drives itself | cast-iron water box 0.6 x 0.6 x 0.4 m under the cover with a bronze bearing carrying a reaction-driven spray arm 1.1 m across with eight canted jets, turning about once a second on the water it throws | iron, brass | inside the tower under the cover, 5.0 to 5.5 m |
| Top cover and hood | closes the shaft, collects the washed gas and keeps rain out; the painted element | cast plate cover 2.8 x 2.8 m on a brick corbel with four lifting eyes, and above it a 1.1 m square hood 0.7 m tall with louvred sides over the spray box inspection opening | blue, iron | on top of the tower, 5.7 to 6.4 m |
| Gas bends | brings raw gas in low on the west and takes washed gas out on the east at pipe height | two 0.35 m cast-iron bends with bolted flanges: the inlet rises from the west flange at 0.45 m through the brickwork at 0.9 m below the bottom grid; the outlet leaves under the cover at 5.5 m and falls down the east face in three flanged lengths on cast brackets to the east flange at 0.45 m, with a 0.35 m butterfly damper and a lever at 1.3 m | iron | west face 0.45 to 0.9 m, east face 0.45 to 5.5 m |
| Liquor seal and draw | lets liquor out while keeping the gas in - the one detail that makes a gasworks scrubber safe to run | a 0.25 m cast standpipe from the tower base down into the sump, dipping 0.6 m under the liquor as a hydraulic seal, with an overflow bell that spills into the sump and a 0.15 m draw line with a brass cock at 0.9 m to the north flange at 0.65 m | iron, brass | north-west, from the tower base at 0.4 m down into the sump at -0.4 m, draw line up to the north edge at 0.65 m |
| Media riser and gauge board | carries wash liquor to the spray box and shows what the tower is doing | a 0.1 m riser from the south flange at 0.65 m up the south-east corner to the water box at 5.2 m, with a brass stop cock at 1.2 m and a small header tank 0.5 m across at 5.3 m; at 1.4 m a timber board 0.6 x 0.8 m carrying a hydraulic gauge in a brass case, a liquor sight box with a glass front, and the coke-charge record slate | iron, wood, brass | south-east corner riser 0.65 to 5.3 m; board on the south face of the tower at 1.4 m, facing the south-west camera |

**Paths.**
- gas_in (west [0,1], 0.45 m gas) -> west Gas bend -> through the brickwork at 0.9 m into the tower under the bottom grid -> up through the Coke packing on timber grids against the falling water -> under the Top cover and hood -> east Gas bend down the east face -> butterfly damper -> gas_out (east [2,1], 0.45 m). Docks a Retort gas_out (east [3,1], 0.45 m) on the west and the installed Condenser gas_in (west [0,1], 0.45 m) on the east, in one straight west-east line.
- media_in (south [1,2], 0.65 m liquid) -> Media riser up the south-east corner -> stop cock -> header tank -> water box -> Rotating spray head -> film over the coke on all five grids.
- Liquor draining off the bottom grid -> tower base -> Liquor seal standpipe dipping under the sump liquor -> overflow bell -> Slab and liquor sump -> brass cock -> spent_out (north [0,0], 0.65 m).

**Paint.** painted: the cast top cover and its louvred hood, the top 0.7 m of the module and the only part of it visible over a neighbouring tower; about a twelfth of what the cameras see, which is where a TL2 module should sit; plain: the brick shaft, iron straps and tie rods, both gas bends, the seal standpipe, the sump and the slab stay brick, dark iron and concrete

**Accents.** brass: the bronze spray bearing, the stop cock on the media riser, the draw cock on the liquor seal and the hydraulic gauge case on the board (TL2 cue, on every item a hand touches)

**Moves.** SprayArm (turns about once a second on the reaction of its own eight jets whenever wash liquor is running); DamperLever (the lever swings against its quadrant when the gas path is opened or shut)

**States.** idle: spray arm still, coke dry and pale behind the cleaning doors, no spill at the overflow bell, sump low; running: spray arm turning, the coke dark and glistening through both cleaning doors, a steady spill at the overflow bell and a ring of damp brick at the tower base; blocked: spray arm still with the riser full, liquor standing to the top of the sight box, the overflow bell drowned and the damper lever swung shut

**Differs from the rung below.** first rung

**Capital components.** vessel, piping, brick, coke

**Open questions.**
- The media decides the product, so one module id covers water washing, oil washing and lime washing. Does the Contactor take its media as a consumed input good through media_in, or as an installed capital item like a catalyst that the player swaps? The spray head, the packing and the liquor seal are drawn for a consumed liquid.
- Spent liquor leaves as one port carrying four different goods depending on the media. If regeneration at G3 is to emit what the media absorbed, that emission needs somewhere to go - a second outlet, or the same spent_out carrying a different good while regenerating.

## Contactor G2 · Packed contactor (`contactor_g2`)

contactor · G2 · TL3 · chemistry · module · footprint 3×3, up to 8.6 m

**Role.** The same wash done properly. A steel tower filled with manufactured packing and a pump that circulates the liquor round and round instead of using it once, so the media leaves loaded rather than dilute. This is the benzole washer of a working gasworks and the module that gets Coal Gas to G3 purified.

**Real machine.** A riveted-steel packed absorber of about 1900 to 1935 with Raschig-ring packing on a grid support plate, a cast distributor plate, an external liquor circulating pump and a mist catcher in the outlet: the standard benzole and ammonia washer of the interwar gasworks. References: Raschig's ring packing papers (1914) and Ullmann's on benzole recovery by wash oil; Meade, 'Modern Gasworks Practice' (1916), washer-scrubbers and final washers; Chilton and Colburn's packed-tower correlations (1935).

**Why it is better than the rung below.** G1 uses its water once: it falls through the coke, picks up what it can at the dilution the tower happens to give, and goes to the sump. G2 pumps the liquor back to the top many times before drawing it off, so the media leaves near saturation instead of near clean - the same absorption on a fraction of the liquid, and a spent liquor rich enough to be worth distilling. Manufactured rings also beat broken coke: a uniform ring bed has more surface and far more open area, so the tower can pass more gas for less resistance and stops channelling down a favourite path as a coke bed does within a month.

**Hero.** The riveted tower: a 1.8 m diameter steel shell 6.4 m tall on four braced columns, standing a little north of centre with its painted top band at 7.0 to 7.6 m and the ladder and gauge glasses down its south-west face.

**Tall element.** The mist-catcher dome and the vent standpipe above it at 8.6 m, a step taller than G1's brick and hood and the far-zoom cue for the pair.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `gas_in` | [0, 1] | west | in | gas | 0.45 m | ['coal_gas', 'fuel_gas', 'air_gas'] |
| `gas_out` | [2, 1] | east | out | gas | 0.45 m | ['coal_gas', 'fuel_gas', 'air_gas'] |
| `media_in` | [1, 2] | south | in | liquid | 0.65 m | ['water', 'aromatics', 'solvent', 'amine'] |
| `spent_out` | [0, 0] | north | out | liquid | 0.65 m | ['ammonia_liquor', 'sour_water', 'oil_waste', 'aromatics'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Slab, column frame and liquor tank | carries the tower and holds the circulating liquor under it | concrete slab 5.6 x 5.6 x 0.35 m; four braced riveted angle columns 0.18 m square, 1.4 m tall, on cast base plates; between them a riveted liquor tank 2.0 x 1.4 x 0.9 m with a bolted lid and a sight glass | concrete, iron | slab over the whole footprint less a 0.2 m margin, 0 to 0.35 m; frame and tank centred, 0.35 to 1.75 m |
| Tower shell | the absorber: holds packing, gas and falling liquor; carries the paint | riveted steel cylinder 1.8 m diameter x 6.4 m in four bolted courses with a torispherical bottom head, a 0.5 m manway at 2.2 m facing south-west, three gauge-glass bosses down the south-west face, and the top 0.6 m course painted | iron, blue | centred 0.3 m north of the pad centre, 1.75 to 8.15 m |
| Ring packing and support plate | the contacting surface: a uniform bed with far more open area than broken coke | a 3.6 m deep bed of 0.05 m stoneware Raschig rings on a cast gas-injection support plate 1.75 m across with 0.1 m risers, and a bolted hold-down grid on top; the bed shows through the manway | dark, iron | inside the shell, 2.6 to 6.2 m |
| Distributor plate | spreads the returning liquor over the whole bed, which is what stops a packed tower channelling | cast plate 1.75 m across with 64 drip nipples and twelve 0.1 m vapour risers with hats, fed by a 0.08 m feed ring off the circulating line | iron | inside the shell at 6.4 m, just above the bed |
| Circulating pump skid | sends the liquor round the tower many times before it is drawn off; the thing G1 has no equivalent of | 0.6 m ribbed motor belt-driving a centrifugal pump on a 1.4 x 0.8 m cast bedplate, suction from the liquor tank, a 0.1 m delivery riser up the south-east of the shell to the distributor at 6.4 m, a brass-cased pressure gauge, and a black cable on cleats to a cast junction box at 1.2 m | iron, brass, cable_black | south-east of the frame, bedplate 0.35 to 0.5 m, motor top 1.3 m |
| Gas bends | brings raw gas in low on the west and takes washed gas out on the east | two 0.35 m riveted bends with flanges: the inlet rises from the west flange at 0.45 m to a tangential entry into the shell below the support plate at 2.2 m; the outlet leaves the mist catcher at 8.0 m and falls down the east face on four brackets to the east flange at 0.45 m, with a butterfly damper and quadrant lever at 1.3 m | iron | west face 0.45 to 2.2 m, east face 0.45 to 8.0 m |
| Mist catcher and vent | takes the carried-over droplets out of the washed gas so the next module gets gas and not spray | a 1.2 m diameter dome on the shell top with a 0.5 m deep wire-mesh knitted pad on a grid, a drain leg returning to the shell, and a 0.15 m vent standpipe with a weighted flap valve rising to 8.6 m | iron | on the shell top, 8.15 to 8.6 m |
| Liquor seal and draw | lets loaded liquor out while keeping the gas in, and shows the level | a 0.2 m seal leg from the shell bottom head dipping 0.5 m into the liquor tank, a 0.1 m draw line with a globe valve at 1.0 m to the north flange at 0.65 m, and a 0.6 m gauge glass in a brass frame on the tank face | iron, brass | north-west, shell bottom 1.9 m down into the tank at 0.9 m, draw line to the north edge at 0.65 m |
| Ladder, platform and gauge board | reaches the manway and the distributor hand-hole and carries the readings | a straight iron ladder with a safety hoop from 0.8 m to a 1.6 x 0.8 m grated platform at 6.6 m with a plain handrail; at 1.4 m a cast board 0.5 x 0.8 m with a U-tube draught gauge in a brass case, a liquor thermometer and the media-strength hydrometer jar | iron, brass | south-west of the shell, ladder 0.8 to 6.6 m, board at 1.4 m facing the south-west camera |

**Paths.**
- gas_in (west [0,1], 0.45 m gas) -> west Gas bend -> tangential entry below the support plate at 2.2 m -> up through the Ring packing and support plate against the falling liquor -> Mist catcher and vent -> east Gas bend down the east face -> damper -> gas_out (east [2,1], 0.45 m). Docks a Retort gas_out (east [3,1], 0.45 m) on the west and the installed Condenser gas_in (west [0,1], 0.45 m) on the east.
- media_in (south [1,2], 0.65 m liquid) -> 0.1 m line along the south edge -> liquor tank under the frame, where fresh media joins the circulating inventory.
- Liquor tank -> Circulating pump skid suction -> centrifugal pump -> 0.1 m riser up the south-east of the shell -> Distributor plate at 6.4 m -> drip nipples -> down through the packing -> shell bottom head -> back to the tank through the seal leg. This is the loop that G1 does not have.
- Shell bottom head -> Liquor seal leg into the tank -> globe valve on the draw line -> spent_out (north [0,0], 0.65 m), taking loaded liquor off the circulating inventory.

**Paint.** painted: the top 0.6 m course of the tower shell, a band at 7.0 to 7.6 m that reads from every camera and sits above everything else on the module; plain: the lower three courses, the column frame, liquor tank, pump skid, both gas bends, mist catcher, ladder and platform stay dark riveted iron and concrete

**Accents.** cable_black: the circulating-pump motor cable on cleats and its cast junction box at 1.2 m on the south-east column (TL3 cue, at the only drive); brass: the pressure gauge on the pump discharge, the tank gauge-glass frame, the draught gauge case and the hydrometer jar mount on the board

**Moves.** CirculatingPump (belt and motor pulley turn continuously while the tower is washing); DamperLever (swings against its quadrant when the gas path is opened or shut); VentFlap (lifts and drops in a puff if the tower over-pressures)

**States.** idle: pump still, gauge glasses dark, packing dry and pale through the manway hand-hole, no film on the distributor; running: pump belt turning, liquor standing mid-glass in the tank, a steady draught reading on the board, wet packing and a visible drip curtain at the distributor hand-hole; blocked: tank glass full to the cap, pump stopped, draw valve shut and the vent flap lifting on the standpipe

**Differs from the rung below.** hero changes material and shape: a 2.6 m square brick shaft 5.4 m tall becomes a 1.8 m riveted steel cylinder 6.4 m tall on a braced column frame, raised clear of the ground with a liquor tank underneath; overall height goes from 7.0 m to 8.6 m; material era moves from brick, oak grids and broken coke with brass cocks (TL2) to riveted steel, stoneware ring packing and the first electric drive with black cable on cleats (TL3); accent count rises from one (brass) to two (brass plus the cable and junction box), and the module gains a circulating pump and a mist catcher, two assemblies G1 has no equivalent of

**Capital components.** vessel, piping, frame, motor, filter_media

**Open questions.**
- Circulating the liquor is what makes G2 better than G1, but in a slot the pump is gone and the section is fed by whatever falls from above. Should the slot form of a Contactor be one grade weaker than its stand-alone form, or should the chassis provide a circulating pump for any slot that holds one?

## Contactor G3 · Tray tower with regeneration (`contactor_g3`)

contactor · G3 · TL4 · chemistry · module · footprint 3×3, up to 10.4 m

**Role.** An absorber and a stripper working as a pair, so the media is recovered instead of thrown away. Rich liquor from the tall tower is heated and boiled clean in the short one, the lean liquor goes back, and what the media had absorbed comes off with the spent stream. This is amine treating, ammonia recovery and acid-gas removal, and it is where the Contactor starts costing fuel.

**Real machine.** A post-war amine or ammonia treating unit of the 1950s and 60s: trayed absorber, trayed regenerator with a reboiler, lean-rich cross exchanger, two circulating pumps, all on one structure. References: Kohl and Nielsen, 'Gas Purification' (5th ed.), amine absorber and regenerator design; Maddox, 'Gas Conditioning and Processing', volume 4; Girbotol process plant arrangements as built by Girdler in the 1950s.

**Why it is better than the rung below.** G2 sends its loaded liquor away and buys fresh, so the media is a running cost that rises with everything the plant cleans. G3 boils the absorbed load back out of the liquor in a second tower and returns the liquor lean, so the media becomes capital and only the absorbed material leaves. The lean-rich cross exchanger is what makes that affordable: hot lean liquor going back preheats cold rich liquor coming in, recovering most of the regeneration heat, so the fired reboiler only has to supply the difference. Trays replace random packing in both towers, which gives a defined number of contacting stages instead of a bed whose performance drifts as it fouls.

**Hero.** The pair of towers: a 1.5 m diameter absorber 8.0 m tall standing north-east and a 1.2 m diameter regenerator 5.2 m tall standing south-west, both clad, both with a painted top band, joined across the middle of the pad by the lean-rich exchanger and the two pump skids so that the loop reads at a glance.

**Tall element.** The absorber with its overhead knock-out and vent stack at 10.4 m, carrying an amber stack light on a bracket at 9.8 m.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `gas_in` | [0, 1] | west | in | gas | 0.45 m | ['coal_gas', 'fuel_gas', 'carbon_dioxide', 'air_gas'] |
| `gas_out` | [2, 1] | east | out | gas | 0.45 m | ['coal_gas', 'fuel_gas', 'hydrogen', 'nitrogen'] |
| `media_in` | [1, 2] | south | in | liquid | 0.65 m | ['amine', 'water', 'alkali', 'solvent'] |
| `spent_out` | [0, 0] | north | out | liquid | 0.65 m | ['sour_water', 'ammonia_liquor', 'oil_waste', 'acid'] |
| `heat_in` | [1, 0] | north | in | heat | 1.05 m | ['heat'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Slab, bund and structure | carries both towers and the exchanger, and contains any spill of media | concrete slab 5.6 x 5.6 x 0.5 m with a 0.2 m kerbed bund and a grated sump at the south-east; on it a welded structure of four 0.2 m columns carrying the absorber skirt at the north-east and a two-column saddle bay for the regenerator at the south-west | concrete, iron | whole footprint less a 0.2 m margin, 0 to 0.5 m; structure 0.5 to 2.0 m |
| Absorber tower | the contacting tower: rich liquor goes down, clean gas goes up | welded cylinder 1.5 m diameter x 8.0 m clad over 50 mm insulation, with fourteen sieve decks at 0.45 m spacing on welded rings, two 0.5 m davit manways at 2.6 m and 6.8 m, a chimney-tray collector at the base and a painted top band 0.8 m deep | iron, stainless, blue | north-east quadrant, 2.0 to 10.0 m |
| Regenerator tower | boils the absorbed load back out of the liquor so the media can be used again | welded cylinder 1.2 m diameter x 5.2 m clad over 60 mm insulation, with eight valve decks at 0.4 m spacing, a 0.5 m davit manway at 2.4 m, an overhead vapour nozzle to the spent line, a bottom sump with a level bridle, and a painted top band 0.8 m deep | iron, stainless, blue | south-west quadrant, 2.0 to 7.2 m |
| Reboiler and heat throat | supplies the fuel cost of regeneration; the port that makes G3 a heat consumer | horizontal kettle 0.8 m diameter x 2.2 m on a saddle frame under the regenerator, a 0.5 m square refractory throat facing north at 1.05 m into a refractory firing chamber, a 0.3 m boil-up return to the regenerator sump, a 0.2 m draw leg, 80 mm lagging under cladding and a yellow hazard band on the saddle at 2.4 m | iron, refractory, Lagging, safety_yellow | south-west, under the regenerator between it and the north edge run, 0.6 to 2.6 m, axis north-south |
| Lean-rich exchanger | moves heat from the hot lean liquor going back into the cold rich liquor coming in, so the reboiler only supplies the difference | a shell-and-tube exchanger 0.5 m diameter x 2.6 m lying across the middle of the pad on two saddles, with bolted channel covers at both ends, four flanged nozzles and a painted service band at each | stainless, AirBand | centre, axis north-east to south-west, 1.5 to 2.0 m |
| Rich and lean pump skids | moves rich liquor up to the regenerator and lean liquor back up to the absorber | two 0.6 m motor-driven centrifugal pumps on a common 2.4 x 1.0 m welded bedplate with yellow coupling guards, the rich pump taking the absorber sump through the exchanger to the regenerator's fourth deck at 4.4 m, the lean pump taking the regenerator sump through the exchanger to the absorber's top deck at 8.6 m | iron, stainless, safety_yellow | centre-south of the pad between the two towers, bedplate 0.5 to 0.65 m, motor tops 1.4 m |
| Gas bends and knock-out | brings sour gas in low on the west, takes treated gas out on the east and drops the carry-over first | a 0.35 m inlet from the west flange at 0.45 m rising to a tangential entry at 2.6 m; a 0.35 m outlet from the absorber top at 9.6 m into a 0.9 m diameter x 1.2 m knock-out drum with a mesh pad and a drain leg, then down the east face on four brackets to the east flange at 0.45 m, with a control valve at 1.3 m and a 0.15 m vent stack rising to 10.4 m carrying an amber stack light at 9.8 m | iron, stainless, beacon_amber | west face 0.45 to 2.6 m; absorber top and east face 0.45 to 10.4 m |
| Media make-up and spent draw | tops the inventory up from the south port and takes the regenerated-off load out at the north port | a 0.1 m make-up line from the south flange at 0.65 m along the south edge to the lean pump suction with a control valve and a strainer; a 0.1 m spent line from the regenerator overhead and its sump drain, joined at a 0.4 m diameter x 0.8 m seal drum with a sight glass, to the north flange at 0.65 m | stainless, signal_red | south edge at 0.65 to 1.0 m; north-west, seal drum at 0.6 to 1.4 m |
| Stair, platforms and instrument cabinet | reaches three manways and both tower tops, and gathers the readings at ground level | a welded stair 0.9 m wide with landings at 2.8 m, 5.4 m and 8.2 m serving both towers, safety-yellow handrails and toe-plates, a grated bridge between the two tower platforms at 5.4 m, and a grey cabinet 0.9 x 0.4 x 1.2 m on legs at 0.9 m with indicating gauges, a chart and impulse tubing to both towers and the reboiler | iron, safety_yellow, cabinet_grey | north face and up the west side of the absorber, 0 to 9.0 m; cabinet on the south face at the south-west |

**Paths.**
- gas_in (west [0,1], 0.45 m gas) -> inlet bend -> tangential entry to the Absorber tower at 2.6 m -> up through fourteen sieve decks against the falling lean liquor -> absorber top at 9.6 m -> knock-out drum -> east downcomer -> control valve -> gas_out (east [2,1], 0.45 m). Docks a Retort or Reactor gas outlet on the west and the installed Condenser gas_in (west [0,1], 0.45 m) on the east.
- heat_in (north [1,0], 1.05 m square throat) -> Reboiler and heat throat firing chamber -> boil-up return to the Regenerator tower sump. Docks the installed Heat Source heat_s (south [1,2], 1.05 m) standing directly north; a Burner cannot dock here, because its only heat outlet faces east.
- media_in (south [1,2], 0.65 m liquid) -> make-up line along the south edge -> strainer and control valve -> lean pump suction, where fresh media joins the circulating inventory.
- Absorber sump (rich liquor) -> rich pump -> Lean-rich exchanger tube side -> Regenerator tower fourth deck at 4.4 m -> down the valve decks against the boil-up -> regenerator sump (lean liquor) -> lean pump -> Lean-rich exchanger shell side -> Absorber tower top deck at 8.6 m. The loop that makes the media capital rather than a consumable.
- Regenerator overhead vapour and sump drain -> seal drum with sight glass -> spent_out (north [0,0], 0.65 m), carrying off whatever the media absorbed.

**Paint.** painted: the top 0.8 m band of both towers - two bands at different heights, which is how the player tells a G3 pair from a single G2 tower at distance; plain: the clad barrels of both towers, the structure, exchanger, both pump skids, the reboiler, the gas bends, the stair and the slab stay cladding, bare steel and concrete

**Accents.** safety_yellow: handrails and toe-plates on the stair, all three landings and the bridge, the two pump coupling guards and the hazard band on the reboiler saddle at 2.4 m - all above 2.4 m or on the north face, never within 1 m of a port; beacon_amber: the stack light on the absorber vent stack bracket at 9.8 m; signal_red: the band on the spent seal drum sight glass marking the level at which regeneration has to stop; AirBand: painted service bands at the four exchanger nozzles and along the rich and lean lines, so the hot and cold sides of the loop read differently

**Moves.** RichPump (turns whenever the absorber is loaded); LeanPump (turns whenever the regenerator is boiling, a beat behind the rich pump on start-up); GasControlValve (strokes with the treated-gas rate)

**States.** idle: both pumps still, throat dark, stack light off, seal-drum glass dry, both towers cold; running: both pumps turning, ember glow at the north throat and shimmer above the reboiler cladding, liquor visible in the seal-drum glass, amber light steady, the lean line visibly hotter than the rich line at the exchanger; blocked: seal-drum glass into its red band, rich pump stopped, throat damped to a dull glow, amber stack light flashing

**Differs from the rung below.** hero doubles: one 1.8 m tower becomes a pair - a 1.5 m x 8.0 m trayed absorber and a 1.2 m x 5.2 m trayed regenerator with an exchanger and two pumps between them - and overall height goes from 8.6 m to 10.4 m; material era moves from riveted steel with stoneware rings and one belt-driven pump (TL3) to welded clad steel with sieve and valve decks, two close-coupled pump sets and a shell-and-tube exchanger (TL4); accent count rises from two to four and the module gains a port: a heat throat on the north face, which is what regeneration costs

**Capital components.** vessel, piping, frame, motor, moving_parts, insulation

**Open questions.**
- heat_in is on the north face so it can dock the Heat Source, but every Burner rung emits heat eastward only, so a Burner cannot feed a Contactor without a Process Heat Recovery module between them. Either the Burner ladder needs a second outlet face or the Contactor should be allowed a west heat throat and a relocated gas inlet.
- Regeneration emits what the media absorbed, but the module has one spent_out port and it already carries the drained liquor. Should the emitted load leave as a gas on gas_out (which would mean treated gas and acid gas share a port) or does the ladder need a fifth port at G3?

## Contactor G4 · Catalytic reactor (`contactor_g4`)

contactor · G4 · TL5 · chemistry · module · footprint 3×3, up to 11.8 m

**Role.** The top of the contacting ladder: the media stops being an absorbent and becomes a catalyst, so the gas is not merely washed but converted as it passes. Claus tail-gas conversion, catalytic oxidation of a vent stream, methanol to olefins - anything where a gas has to be changed rather than stripped. It keeps the same four process ports and the heat throat, so it drops straight into a G3 layout.

**Real machine.** A modern catalytic converter vessel of the 1990s on: stainless-clad shell with two catalyst beds on gas-distribution grids, an interbed quench, a top-loading catalyst hatch and a bottom unloading nozzle, feed-effluent exchanger and a fired preheater. References: Kohl and Nielsen, 'Gas Purification', Claus catalytic converters and tail-gas units; Ullmann's 'Heterogeneous Catalysis and Solid Catalysts', fixed-bed converter internals; UOP and Haldor Topsoe converter bulletins.

**Why it is better than the rung below.** G3 recovers the media but the absorbed load still has to go somewhere; the plant ends up with a stream it has to treat again. A catalyst converts the load in place: the sulphur compound becomes sulphur, the vent hydrocarbon becomes carbon dioxide and water, the methanol becomes olefins. Nothing circulates, so both pumps and the whole rich-lean loop disappear and the only running cost is the preheat. The catalyst is capital, not a consumable - it is charged once through the top hatch and lasts until the vessel is opened - so the module's cost moves from a stream of media purchases to a single charge, which is what makes an endgame chemistry route affordable at all.

**Hero.** The converter: a 1.6 m diameter stainless-clad vessel 8.4 m tall on a 1.8 m skirt in the north-east of the pad, with a domed painted head, a top-loading catalyst hatch on a davit and two glass-ported bed windows lit teal on its south-west face, so the two beds can be seen and counted.

**Tall element.** The catalyst loading davit and the vent stack above the head, reaching 11.8 m, with a teal strip up the davit post and an amber light at the stack head.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `gas_in` | [0, 1] | west | in | gas | 0.45 m | ['fuel_gas', 'coal_gas', 'carbon_dioxide', 'methanol'] |
| `gas_out` | [2, 1] | east | out | gas | 0.45 m | ['olefins', 'fuel_gas', 'hydrogen', 'carbon_dioxide'] |
| `media_in` | [1, 2] | south | in | liquid | 0.65 m | ['water', 'solvent', 'amine', 'acid'] |
| `spent_out` | [0, 0] | north | out | liquid | 0.65 m | ['sour_water', 'sulfur', 'oil_waste', 'acid'] |
| `heat_in` | [1, 0] | north | in | heat | 1.05 m | ['heat'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Slab, bund and skirt | carries the converter, contains spill and encloses the outlet header | concrete slab 5.6 x 5.6 x 0.6 m with a 0.2 m kerbed bund and a grated sump at the south-east; a welded stainless-clad skirt 1.7 m diameter x 1.8 m with a 0.8 x 1.4 m hinged door facing south-west, a teal strip over the door head and four vent slots | concrete, stainless, led_teal | slab over the whole footprint less a 0.2 m margin, 0 to 0.6 m; skirt in the north-east quadrant, 0.6 to 2.4 m |
| Converter shell | the pressure boundary holding both catalyst beds; carries the paint | welded cylinder 1.6 m diameter x 8.4 m under continuous stainless cladding over 80 mm insulation, an ellipsoidal head with a 0.6 m top hatch, two 0.2 m glass bed ports on the south-west at 4.0 m and 7.2 m each with a teal LED ring, a 0.3 m unloading nozzle at the base and a painted head and 0.6 m collar | stainless, blue, glass, led_teal | north-east quadrant, 2.4 to 10.8 m |
| Catalyst beds and grids | the two converting stages; the media, now capital rather than a consumable | two beds of 4 mm extruded catalyst, the lower 2.0 m and the upper 1.6 m deep, each on a welded gas-distribution grid with a 0.1 m inert ball topping layer and a hold-down screen; the bed face behind each glass port is what the player sees | stainless, dark | inside the shell, lower bed 3.2 to 5.2 m, upper bed 6.4 to 8.0 m |
| Interbed quench | cools the gas between the beds so the second bed works at the right temperature; the module's one process control | a 0.1 m quench ring 1.4 m across with 24 nozzles fed from the south port line through a control valve with a positioner at 1.3 m, a mixing box below it, and a lit differential head showing the temperature rise across each bed | stainless, led_teal, signal_red | inside the shell at 5.8 m, valve and head on the south face at 1.3 and 1.6 m |
| Fired preheater and heat throat | brings the feed up to light-off temperature; a catalyst that is not hot enough does nothing at all | a refractory-lined box 1.2 x 1.0 x 1.6 m carrying a coiled feed tube of high-temperature alloy, a 0.5 m square refractory throat facing north at 1.05 m, clad insulation and a yellow hazard band on its frame at 2.0 m | stainless, refractory, safety_yellow | north-west quadrant, 0.6 to 2.2 m |
| Feed-effluent exchanger | heats the cold feed with the hot converted gas, so the preheater only makes up the difference | a stainless shell-and-tube exchanger 0.5 m diameter x 2.8 m on two saddles with bolted channel covers, four flanged nozzles with painted service bands, and clad insulation | stainless, AirBand | centre-south of the pad, axis west-east, 1.2 to 1.7 m |
| Gas lines and knock-out | runs the feed in on the west and the converted gas out on the east, dropping condensate on the way | a 0.35 m clad inlet from the west flange at 0.45 m to the exchanger and preheater and up to the shell top at 10.0 m; a 0.35 m outlet from the shell base through the exchanger to a 0.9 m diameter x 1.2 m knock-out drum with a mesh pad, then to the east flange at 0.45 m with a control valve at 1.3 m; a 0.15 m vent stack from the drum to 11.4 m with an amber light | stainless, AirBand, beacon_amber | west face 0.45 to 2.0 m, up the north-west of the shell to 10.0 m, east face 0.45 to 11.4 m |
| Catalyst hatch, davit and unloading chute | charges the beds from the top and drops the spent charge out at the bottom - the only handling the module needs in its life | a 0.6 m top hatch with a raised-face cover on a 2.2 m davit post with a teal strip and a yellow hazard band, a 0.3 m unloading nozzle at the shell base with a bolted cap over a short chute to a drum stand, and a spent-liquor drain from the knock-out joined to it | stainless, safety_yellow, led_teal | hatch and davit on the shell head, 10.8 to 11.8 m; unloading nozzle and chute on the north face of the skirt, 0.8 to 1.6 m |
| Stair, platforms and instrument cabinet | reaches the two bed ports, the quench valve and the top hatch, and gathers the readings at ground level | a welded stair 0.9 m wide with landings at 4.2 m, 7.4 m and 10.6 m, yellow handrails and toe-plates, teal strips under stringer and platform edges, and a light grey cabinet 1.0 x 0.4 x 1.3 m on legs at 0.9 m with a glass door and lit indicator faces, tubing to both beds, the quench and the preheater | stainless, safety_yellow, led_teal, CasingGrey, glass | west and north sides of the shell, 0 to 11.0 m; cabinet on the south face at the south-west |

**Paths.**
- gas_in (west [0,1], 0.45 m gas) -> Gas lines inlet -> Feed-effluent exchanger tube side -> Fired preheater coil -> riser up the north-west of the shell to the head at 10.0 m -> down through the upper Catalyst bed, the Interbed quench and the lower bed -> shell base -> back through the Feed-effluent exchanger shell side -> knock-out drum -> control valve -> gas_out (east [2,1], 0.45 m). Docks a Reactor or Column gas outlet on the west and the installed Condenser gas_in (west [0,1], 0.45 m) on the east.
- heat_in (north [1,0], 1.05 m square throat) -> Fired preheater and heat throat -> feed coil. Docks the installed Heat Source heat_s (south [1,2], 1.05 m) standing directly north, the same pairing as the G3 reboiler.
- media_in (south [1,2], 0.65 m liquid) -> quench line along the south edge -> control valve at 1.3 m -> Interbed quench ring at 5.8 m, where it cools the gas between the two beds; at start-up the same line washes the beds.
- Knock-out drum drain and the shell-base unloading chute -> joined line on the north face of the skirt -> spent_out (north [0,0], 0.65 m), carrying condensate in normal running and the washed-out spent charge when the beds are changed.

**Paint.** painted: the ellipsoidal head and its 0.6 m collar, the top of the converter and the only painted thing above 10 m on the pad; plain: the clad barrel, skirt, preheater, exchanger, gas lines, knock-out, stair and slab stay stainless cladding and concrete

**Accents.** led_teal: the LED rings inside both glass bed ports, the strip over the skirt door, the strip up the catalyst davit post and continuous strips under the stair stringer and platforms (TL5 cue, on the two features that tell the player what the module is doing); glass: the two 0.2 m bed ports on the south-west face and the instrument cabinet door; safety_yellow: handrails and toe-plates on the stair and three landings, the hazard band on the preheater frame at 2.0 m and the band on the catalyst davit - all above 2.0 m or on the north face, never within 1 m of a port; beacon_amber: the light at the head of the vent stack at 11.4 m; signal_red: the over-temperature band on the interbed differential head; AirBand: painted service bands at the exchanger nozzles and along the inlet and outlet runs

**Moves.** QuenchValve (strokes continuously in small steps as the bed temperatures move); CatalystDavit (swings the hatch cover clear when the charge is changed; parked closed in play); GasControlValve (strokes with the converted-gas rate)

**States.** idle: bed ports dark, LED rings off, throat dark, quench valve shut, cabinet faces unlit; running: both bed ports lit teal showing a still, packed bed face, ember glow at the north throat, a heat shimmer off the preheater cladding, the quench valve stepping, amber light steady; blocked: the interbed head into its red over-temperature band, both bed-port rings pulsing, the outlet valve shut, amber light flashing and the quench valve driven fully open

**Differs from the rung below.** hero collapses from two towers to one: the 8.0 m absorber and 5.2 m regenerator with their exchanger and two pumps become a single 1.6 m x 8.4 m converter with two catalyst beds and no circulating loop at all, while overall height rises from 10.4 m to 11.8 m; material era moves from welded clad steel with sieve and valve decks and mechanical gauges (TL4) to continuous stainless cladding with glass bed ports, LED-lit internals and a lit instrument cabinet (TL5); accent count rises from four to six and the module gains its first lit internals: two glass ports with teal rings let the player see the catalyst, which no rung below shows

**Capital components.** vessel, piping, frame, durable_alloy, catalyst_zeolite, insulation

**Open questions.**
- G4 on this ladder is called a catalytic reactor and the Reactor ladder also has catalyst beds. Confirm the division: Contactor G4 converts a gas passing through in one pass and keeps the gas-in, gas-out line, while a Reactor is fed and drained as a batch of process streams. If that is not the intended split, one of the two ladders should lose its top rung.
- media_in carries quench liquid on this rung rather than an absorbent, which is a real change of duty on a port whose name and carries list were set at G1. Should the port be renamed for the whole ladder, or is a duty change acceptable at the top rung?

## Reactor G1 · Fixed bed (`reactor_g1`)

reactor · G1 · TL3 · chemistry · module · footprint 3×3, up to 7.2 m

**Role.** The first vessel in the game where a catalyst makes a reaction go. Gas is preheated against its own product, passed down through two fixed beds and comes out changed: sulphur dioxide to trioxide, carbon monoxide and steam to hydrogen, ethanol to ethylene. A Burner docks on the west to fire the preheater, a Condenser docks on the east to catch what condenses. It is the module that opens catalytic chemistry.

**Real machine.** A riveted fixed-bed converter of about 1900 to 1935 as built for the contact sulphuric process: a steel shell with cast grid supports carrying a vanadium mass in two layers, an internal feed-effluent interchanger, a fired preheat coil and thermocouple pockets at every bed face. References: Riegel, 'Industrial Chemistry' (1937), contact converters; Ullmann's on contact sulphuric acid, Badische and Tentelew converter types; Perry's Chemical Engineers' Handbook, fixed-bed reactor supports and distributors.

**Why it is better than the rung below.** There is no rung below: the alternative is thermal chemistry in a Retort, which makes only what heat alone makes and needs a temperature high enough to break the bond by force. A catalyst lets the reaction go at a temperature a fired coil can reach and a shell can hold, so a conversion that would need a white-hot vessel runs in warm riveted steel. The internal interchanger is the second saving: the hot product leaving heats the cold feed coming in, so the fired preheater only supplies what the exchange cannot, and a reaction that gives out heat ends up nearly self-sustaining once lit.

**Hero.** The converter: a 1.6 m diameter riveted shell 4.4 m tall standing on a braced frame in the north-east of the pad, its bolted bed flanges showing as two raised rings, a painted top course, and a row of six thermometer pockets with brass cases down its south-west face - one pair per bed.

**Tall element.** The charging standpipe and its hopper over the shell head at 7.2 m, with the swan-neck feed riser beside it; it is how catalyst goes in and the only thing on the module above the shell.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `feed_in` | [1, 0] | north | in | gas | 0.45 m | ['coal_gas', 'fuel_gas', 'carbon_monoxide', 'air_gas'] |
| `heat_in` | [0, 1] | west | in | heat | 1.05 m | ['heat'] |
| `liquid_feed_in` | [0, 2] | south | in | liquid | 0.65 m | ['water', 'acid', 'solvent', 'ethanol'] |
| `product_out` | [2, 1] | east | out | gas | 0.45 m | ['olefins', 'hydrogen', 'fuel_gas', 'carbon_dioxide'] |
| `liquid_out` | [2, 2] | south | out | liquid | 0.65 m | ['acid', 'sour_water', 'ethanol', 'methanol'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Slab and braced frame | carries the shell high enough for the drain pot and the exchanger to sit under it | concrete slab 5.6 x 5.6 x 0.35 m; four braced riveted angle columns 0.18 m square, 1.6 m tall on cast base plates, with a ring girder carrying the shell and a cast drip tray under it | concrete, iron | slab over the whole footprint less a 0.2 m margin, 0 to 0.35 m; frame in the north-east quadrant, 0.35 to 1.95 m |
| Converter shell | holds both catalyst beds and the gas passing through them; carries the paint | riveted steel cylinder 1.6 m diameter x 4.4 m in three bolted courses with 60 mm flange rings at the bed joints, a dished head with a 0.4 m charging nozzle, 50 mm lagging over the middle course, and the top 0.6 m course painted | iron, blue, Lagging | north-east quadrant, 1.95 to 6.35 m |
| Catalyst beds and cast grids | the two converting stages; the reaction happens on the surface of the mass, not in the gas | two beds of granular catalyst mass, the lower 0.9 m and the upper 0.7 m deep, each on a cast grid plate 1.55 m across with 0.06 m slots and a 0.1 m layer of inert quartz above it; a hand-hole 0.25 m with a bolted cover at each bed face lets the mass be raked | iron, dark | inside the shell, lower bed 2.4 to 3.3 m, upper bed 4.3 to 5.0 m |
| Preheat coil box and heat throat | lights the beds off and holds them at working temperature; the only heat user | a brick-and-refractory box 1.2 x 1.0 x 1.4 m carrying a coiled feed tube of 0.1 m pipe in six turns, a 0.5 m square refractory throat facing west at 1.05 m, a cast inspection door on the south and 60 mm lagging over the top | brick, refractory, iron, Lagging | west side against the west edge, 0.35 to 1.75 m |
| Feed-effluent interchanger | heats the cold feed with the hot product so the fire only makes up the difference | a riveted shell-and-tube exchanger 0.45 m diameter x 2.4 m lying on two cast saddles under the converter frame, bolted covers at both ends, four flanged nozzles and a drain cock | iron, brass | centre of the pad under the frame, axis west-east, 0.9 to 1.35 m |
| Gas lines | brings feed in at the north, takes product out at the east | a 0.3 m riveted line from the north flange at 0.45 m along the north edge to the interchanger and the preheat coil, then a swan-neck riser up the north face of the shell to the head at 6.1 m; a 0.3 m line from the shell base through the interchanger and out to the east flange at 0.45 m, with a butterfly damper and a quadrant lever at 1.3 m | iron | north edge 0.45 to 6.1 m, east face 0.45 to 2.0 m |
| Liquid charge pot and drain | takes the liquid reagent or wash the recipe needs, and drains the condensate the product line drops | a 0.7 m diameter x 1.0 m riveted pot on legs with a 0.4 m gauge glass in a brass frame and a charging funnel, fed from the south-west flange at 0.65 m through a brass stop cock; a 0.1 m drain from the interchanger low point and the product line knock-out leg joins a 0.15 m line with a globe valve at 1.0 m to the south-east flange at 0.65 m | iron, brass | south face, pot at the south-west 0.35 to 1.35 m, drain line along the south edge to the south-east at 0.65 m |
| Charging standpipe and hopper | how the catalyst mass goes in and how the shell is vented on start-up | a 0.4 m standpipe from the head nozzle up to a 0.8 m cast hopper with a hinged lid at 7.2 m, a slide gate at 6.6 m with a hand lever, and a 0.1 m vent branch with a weighted flap | iron | on the shell head, 6.35 to 7.2 m |
| Ladder, platform, thermocouples and gauge board | reaches the hand-holes and the hopper, and carries the readings that say whether the beds are lit | a straight iron ladder with a safety hoop from 0.8 m to a 1.6 x 0.8 m grated platform at 5.2 m with a plain handrail; six 0.05 m thermocouple pockets with brass heads at the two faces of each bed and the outlet, their black cables gathered on a cleat rail down the south-west column to a cast junction box at 1.2 m; at 1.4 m a cast board 0.5 x 0.8 m with a draught gauge in a brass case and the six-point pyrometer dial | iron, brass, cable_black | south-west of the shell, ladder 0.8 to 5.2 m, board at 1.4 m facing the south-west camera |

**Paths.**
- feed_in (north [1,0], 0.45 m gas) -> north-edge line -> Feed-effluent interchanger tube side -> Preheat coil box coil -> swan-neck riser up the north face -> Converter shell head at 6.1 m -> down through the upper bed, the interbed space and the lower bed of the Catalyst beds and cast grids -> shell base.
- Converter shell base -> Feed-effluent interchanger shell side, giving its heat to the incoming feed -> east line -> butterfly damper -> product_out (east [2,1], 0.45 m). Docks the installed Condenser gas_in (west [0,1], 0.45 m) standing directly east.
- heat_in (west [0,1], 1.05 m square throat) -> Preheat coil box and heat throat firing chamber -> feed coil. Docks a Burner heat_out (east [2,1], 1.05 m) standing directly west.
- liquid_feed_in (south [0,2], 0.65 m liquid) -> brass stop cock -> Liquid charge pot, where the recipe's liquid reagent or wash is held and metered into the feed line ahead of the interchanger.
- Interchanger low-point drain and the product-line knock-out leg -> joined 0.15 m line along the south edge -> globe valve -> liquid_out (south [2,2], 0.65 m).

**Paint.** painted: the top 0.6 m course of the converter shell, a band at 5.75 to 6.35 m above everything but the charging hopper; plain: the lower two courses and their lagging, the frame, preheat box, interchanger, gas lines, charge pot, ladder and slab stay dark riveted iron, brick and concrete

**Accents.** cable_black: the six thermocouple cables gathered on the cleat rail down the south-west column to a cast junction box at 1.2 m - the only electrical items on the module and the readings the whole reaction depends on (TL3 cue); brass: the six thermocouple heads, the gauge-glass frame and stop cock on the charge pot, the interchanger drain cock and the draught gauge case on the board

**Moves.** SlideGate (the hand lever drags the gate across when catalyst is charged; shut in play); DamperLever (swings against its quadrant when the gas path is opened or shut); PyrometerPointer (the pointer swings round the six-point dial as the selector steps through the bed thermocouples)

**States.** idle: throat dark, pyrometer pointer at the bottom of the dial, no shimmer over the lagging, damper shut; running: ember glow at the square throat, a heat shimmer off the shell's lagged middle course, the pyrometer pointer high and stepping between beds, a steady draught reading; blocked: pointer driven to the top stop, damper lever swung shut, the vent flap on the standpipe lifting and dropping, and the charge-pot glass standing full

**Differs from the rung below.** first rung

**Capital components.** vessel, piping, frame, brick, catalyst_vanadium

**Open questions.**
- The Reactor carries both a gas pair (north in, east out) and a liquid pair (south in, south out) on every rung, because G2 and G4 are fed with oil while G1 and G3 work on gas. On any one recipe two of the four process ports idle. Does the owner want this one contract, or two Reactor ladders - gas-phase and liquid-phase - with a shared name?
- Catalyst is capital that is charged once and lasts until the vessel is opened, but the module shows a charging hopper and a slide gate as though it were fed. Should the hopper be dropped from all four rungs, or is a one-time charge worth showing as hardware?

## Reactor G2 · Fluidised regenerating bed (`reactor_g2`)

reactor · G2 · TL4 · chemistry · module · footprint 3×3, up to 10.4 m

**Role.** A reactor that cleans its own catalyst while it runs. Powdered catalyst circulates as a fluid between a reaction vessel and a regenerator that burns the coke off it, so a feed that would blind a fixed bed in a day runs for months. This is catalytic cracking: heavy oil in at the south, cracked vapour out at the east, and the coke that fouled G1 becomes the fuel that keeps G2 hot.

**Real machine.** A side-by-side fluid catalytic cracking unit of the 1950s: riser reactor, dense-phase regenerator, standpipes with slide valves, two-stage cyclones in both heads, air blower and a refractory-lined plenum. References: Sadeghbeigi, 'Fluid Catalytic Cracking Handbook'; Exxon Model IV and UOP side-by-side FCC arrangements, 1947-1960; Zenz and Othmer, 'Fluidization and Fluid-Particle Systems' (1960), standpipe and slide-valve practice.

**Why it is better than the rung below.** A fixed bed dies from the outside in: coke lays down on the catalyst and the operator either lives with falling conversion or shuts down and burns the bed clean. G2 never shuts down. Catalyst is carried as a powder in the feed vapour, does its work in seconds, is stripped and dropped into a regenerator where the coke is burnt off, and comes back hot. Two things follow: the coke that was a loss becomes the heat that vapourises the next charge, so the fired preheater carries only the start-up duty; and because the catalyst is always fresh, the reactor holds full conversion on the heavy, dirty feeds a fixed bed cannot take at all.

**Hero.** The vessel pair joined by their standpipes: a 1.4 m riser and reaction vessel 7.6 m tall in the north-east and a squatter 1.9 m regenerator 5.4 m tall in the south-west, both clad and both with a painted top band, tied together by two sloping refractory-lined standpipes crossing the middle of the pad at 3.0 and 4.6 m with a slide valve on each.

**Tall element.** The reactor head with its twin cyclone barrels showing as two bulges under the cladding, and the 0.3 m vapour line goose-neck above them at 10.4 m carrying an amber light at 9.6 m.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `feed_in` | [1, 0] | north | in | gas | 0.45 m | ['fuel_gas', 'coal_gas', 'olefins', 'air_gas'] |
| `heat_in` | [0, 1] | west | in | heat | 1.05 m | ['heat'] |
| `liquid_feed_in` | [0, 2] | south | in | liquid | 0.65 m | ['heavy_oil_fraction', 'vacuum_residue', 'crude_oil', 'naphtha'] |
| `product_out` | [2, 1] | east | out | gas | 0.45 m | ['olefins', 'naphtha', 'fuel_gas', 'hydrogen'] |
| `liquid_out` | [2, 2] | south | out | liquid | 0.65 m | ['heavy_oil_fraction', 'oil_waste', 'diesel', 'sour_water'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Slab, bund and structure | carries both vessels, the blower and the standpipe loads, and contains oil spill | concrete slab 5.6 x 5.6 x 0.6 m with a 0.2 m kerbed bund and a grated sump at the south-east; a welded structure of six 0.25 m columns with sliding saddles that let both vessels grow upward as they heat | concrete, iron | whole footprint less a 0.2 m margin, 0 to 0.6 m; structure 0.6 to 2.4 m |
| Reaction vessel and riser | where the feed meets the hot catalyst; the reaction is over in seconds in the riser | a 0.4 m refractory-lined riser rising from the standpipe junction at 2.6 m into a welded vessel 1.4 m diameter x 3.6 m, clad over 100 mm insulation, with a stripping section of eight baffle rings below it, a 0.5 m davit manway at 5.0 m and a painted top band 0.8 m deep | iron, stainless, refractory, blue | north-east quadrant, 2.4 to 10.0 m including the head |
| Regenerator vessel | burns the coke off the catalyst and sends it back hot; the reason the module runs continuously | welded vessel 1.9 m diameter x 3.4 m clad over 100 mm insulation, a refractory-lined air plenum with 36 bubble nozzles in its floor, a 0.5 m davit manway at 3.2 m, a dense-bed level bridle with a red trip band and a painted top band 0.8 m deep | iron, stainless, refractory, blue, signal_red | south-west quadrant, 2.4 to 5.8 m plus its head to 6.6 m |
| Cyclone pairs and heads | keeps the catalyst inside: two stages of cyclones in each head throw the powder back down before the gas leaves | two 0.5 m cyclone barrels with 1.6 m diplegs in the reactor head and two 0.6 m barrels with 1.4 m diplegs in the regenerator head, each pair on a plenum chamber with a bolted cover; the barrels show as paired bulges under the cladding of both heads | stainless, refractory | inside the reactor head at 8.0 to 10.0 m and the regenerator head at 5.8 to 6.6 m |
| Standpipes and slide valves | carries catalyst between the two vessels and meters it; the module's defining mechanism | two refractory-lined standpipes 0.35 m bore sloping across the pad - spent catalyst from the reactor stripper down to the regenerator at 4.6 to 3.0 m, regenerated catalyst back up to the riser foot at 3.6 to 2.6 m - each with a 0.35 m slide valve in a yellow-guarded frame driven by a hydraulic cylinder, and a pressure tapping either side of each valve | iron, refractory, safety_yellow | crossing the middle of the pad north-east to south-west, 2.6 to 4.6 m |
| Regeneration air blower | supplies the air that burns the coke off; drawn from atmosphere through its own filtered intake rather than from a port | a 1.0 m motor-driven centrifugal blower on a welded bedplate with a yellow coupling guard, a 1.2 m louvred and filtered intake stack rising to 4.0 m on the south-west corner, and a 0.4 m clad delivery line to the regenerator plenum with a butterfly valve and a positioner | iron, stainless, safety_yellow | south-west corner, bedplate 0.6 to 0.8 m, intake stack to 4.0 m |
| Feed injection and preheat throat | gets the oil and gas feed into the riser hot enough to vapourise on contact, and lights the unit from cold | a refractory-lined preheat box 1.2 x 1.0 x 1.6 m with a coiled feed tube, a 0.5 m square refractory throat facing west at 1.05 m, and six 0.05 m feed injection nozzles set in a ring round the riser foot at 2.8 m fed by a 0.15 m oil line from the south-west and a 0.2 m gas line from the north edge, each with a control valve and a painted service band | iron, refractory, stainless, AirBand, safety_yellow | west side against the west edge, 0.6 to 2.2 m; injection ring at the riser foot at 2.8 m |
| Product vapour line and knock-out | takes the cracked vapour east and drops the heaviest of it as a liquid before the port | a 0.3 m clad line from the reactor plenum at 10.0 m to a goose-neck at 10.4 m, down the east face to a 0.9 m diameter x 1.4 m knock-out drum with a mesh pad and a sloped bottom, then to the east flange at 0.45 m with a control valve at 1.3 m; the drum's 0.15 m drain runs along the south edge to the south-east flange at 0.65 m | stainless, AirBand, beacon_amber | east face, 0.45 to 10.4 m; drum at 1.2 to 2.6 m; amber light on a bracket at 9.6 m |
| Flue stack | takes the regenerator's combustion gas away; the visible proof that coke is being burnt | a 0.4 m clad flue from the regenerator plenum at 6.6 m turning up into a 0.5 m stack on the north-west, rising to 9.2 m, with a slide damper at 3.0 m and a soot door at its base | iron, stainless | north-west corner, 2.4 to 9.2 m |
| Stair, platforms and instrument cabinet | reaches both manways, both slide valves and both heads, and gathers the readings | a welded stair 0.9 m wide with landings at 3.4 m, 5.6 m and 8.2 m serving both vessels, safety-yellow handrails and toe-plates, a grated bridge over the standpipes at 5.6 m, and a grey cabinet 0.9 x 0.4 x 1.2 m on legs at 0.9 m with pressure and temperature gauges, the two slide-valve position indicators and a chart | iron, safety_yellow, cabinet_grey | north and west sides, 0 to 9.0 m; cabinet on the south face at the south-west |

**Paths.**
- liquid_feed_in (south [0,2], 0.65 m liquid) and feed_in (north [1,0], 0.45 m gas) -> their control valves -> Feed injection and preheat throat: the oil line through the preheat coil, the gas line straight -> six injection nozzles at the riser foot at 2.8 m -> up the riser, vapourising on the hot catalyst -> Reaction vessel and riser.
- heat_in (west [0,1], 1.05 m square throat) -> preheat box firing chamber -> feed coil. Docks a Burner heat_out (east [2,1], 1.05 m) standing directly west. Once the unit is lit the regenerator supplies most of the heat and the throat idles.
- Reaction vessel -> stripping baffles -> spent standpipe and slide valve down to the Regenerator vessel -> air-fluidised dense bed burns the coke off -> regenerated standpipe and slide valve back up to the riser foot. This circulating catalyst loop is the module, and it reaches no port.
- Reaction vessel head -> Cyclone pairs (catalyst returned down the diplegs) -> plenum -> Product vapour line goose-neck at 10.4 m -> east downcomer -> knock-out drum -> control valve -> product_out (east [2,1], 0.45 m). Docks the installed Condenser gas_in (west [0,1], 0.45 m) standing directly east.
- Knock-out drum sloped bottom -> 0.15 m drain along the south edge -> liquid_out (south [2,2], 0.65 m), carrying the heavy cycle oil the vapour drops.
- Regenerator head -> its Cyclone pair -> plenum -> Flue stack on the north-west, which vents the combustion gas. Air reaches the regenerator from the Regeneration air blower's own louvred intake, not from a port.

**Paint.** painted: the top 0.8 m band of both vessels - two bands at very different heights and diameters, which is how a G2 reads against the single shell of G1; plain: both clad barrels, the structure, standpipes, blower, preheat box, flue stack, vapour line, stair and slab stay cladding, bare steel and concrete

**Accents.** safety_yellow: the guard frames round both slide valves, the blower coupling guard, and handrails and toe-plates on the stair, three landings and the bridge - all above 2.4 m or inboard, never within 1 m of a port; signal_red: the trip band on the regenerator dense-bed level bridle, the reading that says the regenerator is about to carry catalyst over; beacon_amber: the light on the product vapour line bracket at 9.6 m; AirBand: painted service bands on the two feed injection lines and at the knock-out drum nozzles, so the oil and gas feeds read apart

**Moves.** SpentSlideValve (the gate slides across in small steps to meter catalyst down to the regenerator); RegenSlideValve (strokes against the reactor temperature, opening as the riser cools); AirBlower (turns continuously whenever the regenerator is burning); FlueDamper (slides part-open to hold the pressure balance between the two vessels)

**States.** idle: blower still, both slide valves shut, no shimmer at the flue stack, level bridle at the bottom, amber light off; running: blower turning, both slide valves stepping, a strong heat shimmer over the regenerator head and the flue stack, the level bridle mid-scale, amber light steady, the two standpipes visibly hotter than the vessels they join; blocked: level bridle in its red band, both slide valves driven shut, flue damper wide, the blower still turning and the amber light flashing

**Differs from the rung below.** hero doubles and changes mechanism: a single 1.6 m x 4.4 m fixed-bed shell becomes a 1.4 m riser and reaction vessel 7.6 m tall beside a 1.9 m regenerator, joined by two sloping standpipes with slide valves; overall height goes from 7.2 m to 10.4 m; material era moves from riveted iron with lagging, brass thermocouple heads and black cables (TL4 replaces all of it) to welded refractory-lined and clad vessels with hydraulic slide valves, a motor-driven air blower and a level bridle; accent count rises from two to four, and the module gains its first real machinery: two metering slide valves and a blower, where G1 had nothing that moved but a damper and a slide gate

**Capital components.** vessel, piping, frame, moving_parts, motor, insulation, catalyst_zeolite

**Open questions.**
- The regenerator needs combustion air and takes it from its own louvred intake rather than a port, unlike the Burner ladder, which makes air a visible connection. Should the Reactor gain an air port at G2 and above, or is a self-aspirating blower the owner's preferred answer for air on chemistry modules?
- Coke burnt in the regenerator is a real fuel that the module consumes and never buys. If that is to matter in play, the recipe rules need a way for a module to be partly self-heating, which nothing currently expresses.

## Reactor G3 · High-pressure (`reactor_g3`)

reactor · G3 · TL4 · chemistry · module · footprint 3×3, up to 11.6 m

**Role.** The synthesis vessel. Gas is compressed, passed over a catalyst basket at pressures that force the reaction to go where it would not go at all at atmospheric, and the product is dropped out cold while the unreacted gas goes round again. Ammonia from nitrogen and hydrogen, methanol from carbon monoxide and hydrogen: the two reactions the whole late chemistry tree hangs on.

**Real machine.** A Haber-Bosch type synthesis converter of the post-war generation: a forged multi-wall pressure shell with a bolted closure head and stud ring, a removable catalyst basket with an internal heat exchanger, an electrically started ignition heater and a let-down valve. References: Appl, 'Ammonia: Principles and Industrial Practice' (1999), converter internals; Kellogg and Uhde ammonia converter arrangements of the 1950s and 60s; ASME Section VIII Division 2 multi-wall vessel practice, and API 941 for hot hydrogen service.

**Why it is better than the rung below.** G2 makes a reaction faster; G3 makes one possible. Synthesis reactions that produce fewer molecules than they consume are driven by pressure, so a vessel that will hold two hundred atmospheres reaches a conversion per pass that no amount of catalyst at atmospheric can touch. The internal exchanger is what keeps that affordable: the cold gas entering runs down the annulus between the basket and the shell, keeping the forged wall cool while warming itself on the way to the bed, so the shell never sees reaction temperature and the heater only has to light the bed once. After start-up the reaction's own heat carries it, and the throat goes cold.

**Hero.** The converter: a red forged pressure shell 1.1 m in outside diameter with a 0.16 m wall, 7.4 m long, standing on a heavy foundation block in the centre-east of the pad, its bolted closure head and ring of 24 studs at the top and the cold-gas annulus line spiralling up its outside. It is the narrowest and by far the heaviest-looking vessel in the group.

**Tall element.** The closure head, its stud ring and the catalyst-basket lifting frame standing over it at 11.6 m, with a red stack light on the frame at 10.8 m.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `feed_in` | [1, 0] | north | in | gas | 0.45 m | ['hydrogen', 'nitrogen', 'carbon_monoxide', 'fuel_gas'] |
| `heat_in` | [0, 1] | west | in | heat | 1.05 m | ['heat'] |
| `liquid_feed_in` | [0, 2] | south | in | liquid | 0.65 m | ['water', 'methanol', 'solvent', 'ammonia'] |
| `product_out` | [2, 1] | east | out | gas | 0.45 m | ['ammonia', 'methanol', 'hydrogen', 'fuel_gas'] |
| `liquid_out` | [2, 2] | south | out | liquid | 0.65 m | ['ammonia', 'methanol', 'sour_water', 'oil_waste'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Foundation block and slab | carries a vessel that weighs more than everything else on the pad put together | concrete slab 5.6 x 5.6 x 0.6 m with a 2.0 x 2.0 x 1.2 m raised block under the converter, eight cast-in anchor bolts, a 0.2 m kerbed bund at the south and east, and a grated sump | concrete, iron | slab over the whole footprint less a 0.2 m margin, 0 to 0.6 m; block centre-east, 0.6 to 1.8 m |
| Converter shell | the pressure boundary; everything about the module is a consequence of what it has to hold | a forged multi-wall cylinder 1.1 m outside diameter with a 0.16 m wall, 7.4 m long, painted the red of a real high-pressure vessel, with a 0.3 m cold-gas annulus line spiralling up the outside in four turns, two 0.1 m instrument bosses and a 0.25 m bottom outlet nozzle | signal_red, iron | centre-east, 1.8 to 9.2 m |
| Closure head and stud ring | the only way in to the basket, and the painted element | a forged closure head 1.1 m across on a ring of 24 studs 0.06 m across with spherical nuts, a 0.2 m central gas nozzle, a lens-ring gasket groove and a painted 0.6 m collar below the flange; a two-post lifting frame 1.4 m wide stands over it carrying a chain block | blue, iron, safety_yellow | on the shell top, 9.2 to 10.2 m; lifting frame to 11.6 m |
| Catalyst basket and internal exchanger | holds the catalyst clear of the wall and hands the reaction's heat to the incoming gas, so the forged shell never sees reaction temperature | a removable basket 0.8 m across and 5.2 m tall of perforated high-temperature alloy with three catalyst layers and a 0.3 m tube-bundle exchanger down its centre, hanging from the closure head on four rods; the annulus between basket and shell is 0.1 m | stainless, dark | inside the shell, 2.6 to 7.8 m |
| Start-up heater and heat throat | lights the bed from cold; once the reaction runs it carries itself and the throat goes dark | a refractory-lined box 1.0 x 0.9 x 1.4 m with a coiled start-up gas tube, a 0.5 m square refractory throat facing west at 1.05 m, clad insulation, a hazard band on its frame at 2.0 m and a 0.1 m hot-gas line up the west face to the shell annulus at 3.0 m | iron, refractory, Lagging, safety_yellow | west side against the west edge, 0.6 to 2.0 m |
| High-pressure feed and let-down set | brings make-up gas up to pressure, into the shell and back down to pipe pressure at the outlet | a 0.1 m forged feed line from the north flange at 0.45 m through a 0.6 m diameter x 1.2 m guard filter with a lens-ring closure, then up the north face to the closure head nozzle at 10.0 m; a 0.1 m outlet from the shell bottom nozzle through a let-down valve with a 0.3 m body and a hand-wheel at 1.4 m into the separator; all joints lens-ring, all bolting stud and nut, painted service bands at every break | iron, stainless, AirBand | north face 0.45 to 10.0 m, south-east of the block 0.6 to 1.8 m |
| Product separator and cooler | drops the liquid product out of the let-down gas and sends the rest on as vapour | a 0.8 m diameter x 2.4 m vertical separator with a water-cooled jacket, a level bridle with a red trip band, a mesh pad in the top, a 0.2 m vapour line to the east flange at 0.45 m with a control valve at 1.3 m, and a 0.15 m liquid line along the south edge to the south-east flange at 0.65 m | stainless, signal_red, AirBand | east of the block, 0.6 to 3.0 m |
| Cooling and wash line | takes the liquid the recipe needs into the separator jacket and the start-up wash | a 0.1 m line from the south-west flange at 0.65 m along the south edge to the separator jacket inlet and a branch with a stop valve to the basket wash connection, with a strainer at 1.0 m and a painted service band | stainless, AirBand | south edge, 0.65 to 1.4 m |
| Stair, platforms and instrument cabinet | reaches the closure head, the let-down valve and the separator, and gathers the readings at ground level | a welded stair 0.9 m wide with landings at 3.6 m, 6.8 m and 10.0 m, safety-yellow handrails and toe-plates, a grated head platform 2.0 x 1.4 m under the lifting frame, a red stack light on the frame at 10.8 m, and a grey cabinet 1.0 x 0.4 x 1.2 m on legs at 0.9 m with pressure gauges to 250 atmospheres, a bed pyrometer and a chart | iron, safety_yellow, cabinet_grey, beacon_red | north and west of the shell, 0 to 10.8 m; cabinet on the south face at the south-west |

**Paths.**
- feed_in (north [1,0], 0.45 m gas) -> guard filter -> High-pressure feed line up the north face -> Closure head nozzle at 10.0 m -> down the cold annulus between basket and shell, keeping the forged wall cool -> up through the internal exchanger -> Catalyst basket layers -> shell bottom nozzle.
- Shell bottom nozzle -> let-down valve at 1.4 m -> Product separator and cooler: liquid drops out, vapour passes the mesh pad -> 0.2 m vapour line -> control valve -> product_out (east [2,1], 0.45 m). Docks the installed Condenser gas_in (west [0,1], 0.45 m) standing directly east.
- Product separator bottom -> level-controlled draw -> 0.15 m line along the south edge -> liquid_out (south [2,2], 0.65 m), the synthesised ammonia or methanol as a liquid.
- heat_in (west [0,1], 1.05 m square throat) -> Start-up heater firing chamber -> start-up gas coil -> 0.1 m hot-gas line up the west face into the shell annulus at 3.0 m, which lights the bed. Docks a Burner heat_out (east [2,1], 1.05 m) standing directly west; after light-off the throat goes dark.
- liquid_feed_in (south [0,2], 0.65 m liquid) -> strainer -> Cooling and wash line -> the separator's cooling jacket, with a branch to the basket wash connection used when the catalyst is changed.

**Paint.** painted: the closure head collar at 9.2 to 9.8 m, the top of the vessel and the one place a painted band does not fight the red of the pressure shell; plain: the forged shell carries the red of a real high-pressure vessel rather than industry paint; the foundation block, heater, feed lines, separator, stair and slab stay bare steel and concrete

**Accents.** signal_red: the forged converter shell itself, the owner's allowance for real red pressure vessels at TL4, plus the trip band on the separator level bridle; safety_yellow: handrails and toe-plates on the stair, three landings and the head platform, the hazard band on the heater frame at 2.0 m and the banded posts of the lifting frame - all above 2.0 m, never within 1 m of a port; beacon_red: the stack light on the lifting frame at 10.8 m, red rather than amber because a pressure trip on this module is not a nuisance; AirBand: painted service bands at every lens-ring break on the high-pressure lines and at the separator nozzles

**Moves.** LetDownValve (the stem turns down in small steps to hold shell pressure; the one control the operator touches); ChainBlock (runs the length of the beam and lifts the closure head and basket when the catalyst is changed; parked centred in play); SeparatorLevel (rises and falls in the bridle with the liquid product make); PressureGauge (the needle sits high and steady while the converter is up, and falls off the scale when it is let down)

**States.** idle: throat dark, pressure needle at zero, let-down valve shut, separator bridle empty, stack light off; running: pressure needle high and steady, a heat shimmer off the closure head, the let-down valve stepping, liquid visible in the separator bridle, stack light steady; blocked: bridle in its red trip band, let-down valve driven shut, the pressure needle above its red line and the red stack light flashing

**Differs from the rung below.** hero changes from two clad vessels to one forged shell: the 1.4 m riser and 1.9 m regenerator become a single 1.1 m outside-diameter, 0.16 m-walled red pressure vessel 7.4 m long on a concrete block, with a bolted closure head and a 24-stud ring; height rises from 10.4 m to 11.6 m and the module reads heavy rather than tall; accent count rises from four to five and the palette changes: the shell is signal red under the owner's real-red-pressure-vessel allowance and the stack light is red rather than amber, so nothing on the module reads as ordinary duty; the mechanism changes from circulating powder to static pressure: the standpipes, slide valves and blower disappear and the only moving things are a let-down valve, a chain block and two instrument pointers

**Capital components.** vessel, piping, frame, compressor, high_temperature_alloy, catalyst_iron

**Open questions.**
- The shell is painted signal red as a real high-pressure vessel, which leaves only the closure-head collar carrying industry paint. Confirm that a red vessel satisfies the TL4 paint rule rather than breaking it, or say whether the red should be confined to a band.
- High pressure implies a compressor upstream, and the Compressor ladder already exists with a mechanical-in and air-out contract that cannot deliver synthesis gas. Either the Reactor swallows its own compression - which the brief currently assumes, since feed_in is an ordinary 0.45 m gas port - or the Compressor ladder needs a gas-in and gas-out variant.

## Reactor G4 · Hydroprocessing with recycle (`reactor_g4`)

reactor · G4 · TL5 · chemistry · module · footprint 3×3, up to 13.4 m

**Role.** The endgame reactor: oil and hydrogen over a catalyst under pressure, with the unreacted hydrogen compressed and sent round again. It takes the sulphur and nitrogen out of a heavy sour cut, saturates what needs saturating, and turns residue into clean distillate. Nothing else in the chemistry tree lets a heavy sour crude reach the same endpoint as a light sweet one, and this is the module that does it.

**Real machine.** A modern hydrotreater or hydrocracker of the 1990s on: a tall multi-bed reactor with quench boxes and distributor trays between beds, a make-up hydrogen line, a recycle gas compressor, a hot separator and a feed-effluent exchange train. References: Ancheyta, 'Modeling and Simulation of Catalytic Reactors for Petroleum Refining' (2011); Chevron Lummus and UOP Unionfining and Unicracking process descriptions; API 941 (Nelson curves) for hot hydrogen service and API 934 for heavy-wall reactors.

**Why it is better than the rung below.** G3 buys conversion with pressure and throws the unconverted gas away with the product; a hydroprocessor cannot afford to, because hydrogen is the most expensive thing on the site. Recycle is the whole idea: the gas leaving the hot separator is compressed and returned, so hydrogen circulates many times for each molecule consumed and only the make-up has to be bought. Quench boxes between the beds are the second gain: each bed's heat is taken out by a shot of cold recycle gas before the next bed, so all four beds run at their best temperature instead of the last one running away, and a charge of catalyst lasts years rather than months.

**Hero.** The reactor: a 1.3 m diameter heavy-wall vessel 9.6 m tall in continuous stainless cladding on a 1.8 m skirt in the north-east of the pad, four bed bands showing under the cladding with a quench nozzle ring between each pair, a painted head and collar at the top and the catalyst davit standing over it.

**Tall element.** The reactor head, its catalyst davit and the recycle line goose-neck at 13.4 m, with teal strips up the davit post and a red stack light at 12.6 m.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `feed_in` | [1, 0] | north | in | gas | 0.45 m | ['fuel_gas', 'hydrogen', 'coal_gas', 'olefins'] |
| `hydrogen_in` | [2, 0] | north | in | gas | 1.05 m | ['hydrogen'] |
| `heat_in` | [0, 1] | west | in | heat | 1.05 m | ['heat'] |
| `liquid_feed_in` | [0, 2] | south | in | liquid | 0.65 m | ['heavy_oil_fraction', 'vacuum_residue', 'diesel', 'kerosene'] |
| `product_out` | [2, 1] | east | out | gas | 0.45 m | ['fuel_gas', 'hydrogen', 'olefins', 'carbon_dioxide'] |
| `liquid_out` | [2, 2] | south | out | liquid | 0.65 m | ['diesel', 'kerosene', 'naphtha', 'sour_water'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Slab, bund and skirt | carries the reactor, contains oil and contains a hydrogen leak by keeping the base open | concrete slab 5.6 x 5.6 x 0.7 m with a 0.2 m kerbed bund, a grated sump at the south-east and cast-in sleeves at every port; a stainless-clad welded skirt 1.4 m diameter x 1.8 m with a 0.9 x 1.5 m hinged door facing south-west, a teal strip over the door head and six open vent slots so nothing can pocket underneath | concrete, stainless, led_teal | slab over the whole footprint less a 0.2 m margin, 0 to 0.7 m; skirt in the north-east quadrant, 0.7 to 2.5 m |
| Reactor shell and beds | four catalyst beds in one heavy-wall vessel; the whole reaction happens here in one downward pass | a welded heavy-wall cylinder 1.3 m outside diameter with a 0.12 m wall, 9.6 m tall, under continuous stainless cladding over 100 mm insulation; four catalyst beds of 1.4 m each on gas-distribution grids with inert ball topping, an ellipsoidal head with a 0.6 m catalyst hatch, a 0.3 m unloading nozzle at the base, four raised bed bands under the cladding and a painted head and 0.6 m collar | stainless, blue, DurableAlloy_Pressure | north-east quadrant, 2.5 to 12.1 m |
| Quench boxes and distributor trays | cools the gas between beds with a shot of cold recycle and re-spreads it, so every bed runs at its best temperature | three quench boxes at the bed joints, each a 0.1 m ring with 20 nozzles fed from the recycle header through a control valve with a positioner, a mixing box below it and a perforated distributor tray with 140 chimneys; three lit differential heads on the south face show the temperature rise across each bed with a red band at the runaway point | stainless, led_teal, signal_red | inside the shell at 5.0 m, 7.2 m and 9.4 m; valves and heads on the south face of the shell at 1.3 to 2.2 m |
| Recycle gas compressor | sends the unreacted hydrogen round again; the reason the module is affordable at all | a two-stage centrifugal compressor 2.4 x 1.0 x 1.4 m on a grouted bedplate with a glass-panelled coupling guard, a 0.3 m suction from the hot separator overhead, a 0.3 m clad discharge header rising up the west face to the reactor inlet and the three quench rings, a spillback valve and a lit local drive panel | stainless, glass, led_teal, safety_yellow | south-west quadrant, bedplate 0.7 to 0.9 m, machine top 2.3 m |
| Make-up hydrogen line and knock-out | brings bought hydrogen in at compressor pressure, on its own tier so it cannot be cross-connected to the process gas line | a 0.15 m clad line from the north-east flange at 1.05 m to a 0.6 m diameter x 1.4 m knock-out pot with a mesh pad and a drain leg, a check valve and a control valve with a positioner at 1.3 m, then into the recycle discharge header; the line carries a teal-lit flow head and painted service bands, and its flanges are a different bolting standard from the 0.45 m process line | stainless, led_teal, AirBand | north-east corner, 1.05 to 2.6 m |
| Fired preheater and heat throat | brings the mixed oil and hydrogen feed up to reaction temperature; the one thing on the module that burns fuel | a refractory-lined box 1.4 x 1.1 x 1.8 m carrying a coiled feed tube of high-temperature alloy, a 0.5 m square refractory throat facing west at 1.05 m, clad insulation, a yellow hazard band on its frame at 2.2 m and a 0.2 m transfer line rising up the north-west of the shell to the head inlet at 11.8 m | stainless, refractory, safety_yellow | west side against the west edge, 0.7 to 2.5 m |
| Feed-effluent exchange train | heats the cold feed with the hot reactor effluent, so the fired preheater carries only the difference | two stainless shell-and-tube exchangers 0.5 m diameter x 2.8 m stacked on a saddle frame with bolted channel covers, eight flanged nozzles with painted service bands, clad insulation and a bypass valve with a position indicator | stainless, AirBand | centre-south of the pad, axis west-east, 1.0 to 2.2 m |
| Hot separator and product lines | splits the reactor effluent into the gas that goes round again and the clean liquid that leaves | a 1.0 m diameter x 3.0 m clad vertical separator with a mesh pad, a guided-wave level bridle with a teal-lit head and a red trip band, a 0.3 m overhead to the compressor suction, a 0.2 m vapour line to the east flange at 0.45 m with a control valve at 1.3 m, and a 0.15 m liquid line along the south edge through the exchange train to the south-east flange at 0.65 m | stainless, led_teal, signal_red, AirBand | east of the skirt, 0.7 to 3.7 m |
| Catalyst hatch, davit and unloading chute | charges four beds from the top and drops the spent charge out at the bottom | a 0.6 m top hatch with a raised-face cover on a 2.4 m davit post with a teal strip and a yellow hazard band, a swivel chute from the hatch for dense loading, and a 0.3 m unloading nozzle at the shell base with a bolted cap over a short chute to a drum stand with a red band | stainless, safety_yellow, led_teal, signal_red | hatch and davit on the shell head, 12.1 to 13.4 m; unloading nozzle on the north face of the skirt, 0.9 to 1.7 m |
| Stair, platforms and instrument cabinet | reaches the head, the three quench valves and the separator, and gathers the readings at ground level | a welded stair 0.9 m wide with landings at 4.6 m, 7.6 m, 10.2 m and a 2.2 x 1.4 m head platform at 12.2 m, yellow handrails and toe-plates, continuous teal strips under stringer and platform edges, a red stack light on the head platform standard at 12.6 m, and a light grey cabinet 1.1 x 0.4 x 1.3 m on legs at 0.9 m with a glass door and lit indicator faces tubed to all four beds, both separators and the compressor | stainless, safety_yellow, led_teal, CasingGrey, glass, beacon_red | north and west of the shell, 0 to 12.6 m; cabinet on the south face at the south-west |

**Paths.**
- liquid_feed_in (south [0,2], 0.65 m liquid) and feed_in (north [1,0], 0.45 m gas) -> Feed-effluent exchange train tube side, where the hot effluent warms them -> Fired preheater coil -> 0.2 m transfer line up the north-west of the shell -> Reactor shell head inlet at 11.8 m -> down through bed one, Quench box and tray, bed two, quench, bed three, quench, bed four -> shell base.
- heat_in (west [0,1], 1.05 m square throat) -> Fired preheater and heat throat firing chamber -> feed coil. Docks a Burner heat_out (east [2,1], 1.05 m) standing directly west.
- Reactor shell base -> Feed-effluent exchange train shell side -> Hot separator: the mesh pad splits the effluent. Overhead gas -> Recycle gas compressor suction -> two stages -> clad discharge header up the west face, feeding the reactor inlet and the three quench rings. This recycle loop reaches no port and is what makes hydrogen affordable.
- hydrogen_in (north [2,0], 1.05 m gas) -> Make-up hydrogen knock-out pot -> check valve and control valve -> recycle discharge header, topping the circulating hydrogen up for what the reaction consumed. It sits on the second gas tier, not the 0.45 m process tier, so a make-up line cannot be plugged into a process gas main by mistake.
- Hot separator vapour take-off -> control valve at 1.3 m -> product_out (east [2,1], 0.45 m), the purge gas. Docks the installed Condenser gas_in (west [0,1], 0.45 m) standing directly east.
- Hot separator bottom -> level-controlled draw -> 0.15 m line along the south edge through the exchange train -> liquid_out (south [2,2], 0.65 m), the treated distillate; the make-up knock-out drain joins it.

**Paint.** painted: the reactor head and its 0.6 m collar at 11.5 to 12.1 m, the top of the tallest vessel and all of it above 11 m; plain: the clad reactor barrel, skirt, preheater, exchange train, compressor, separator, hydrogen line, stair and slab stay stainless cladding and concrete

**Accents.** led_teal: continuous strips under the stair stringer and every platform, the strip over the skirt door and up the catalyst davit, the three quench differential heads, the separator level head, the make-up flow head and the compressor drive panel (TL5 cue, on the tall element and on every reading that matters); safety_yellow: handrails and toe-plates on the stair, three landings and the head platform, the compressor coupling guard, the hazard band on the preheater frame at 2.2 m and the band on the catalyst davit - all above 2.2 m or on the north face, never within 1 m of a port; glass: the compressor coupling guard panel and the instrument cabinet door; signal_red: the runaway bands on the three quench differential heads, the trip band on the separator level and the band on the catalyst unloading chute; beacon_red: the stack light on the head platform standard at 12.6 m, red because a hydrogen trip is not a nuisance; AirBand: painted service bands on the make-up hydrogen line, the exchange train nozzles and the separator lines

**Moves.** RecycleCompressor (runs continuously whenever the reactor is up; the coupling turns behind the glass guard and the spillback valve breathes); QuenchValves (each strokes in small steps as its bed's temperature rise moves); MakeUpValve (opens in pulses as hydrogen is consumed); CatalystDavit (swings the hatch cover and the dense-loading chute clear when the charge is changed; parked closed in play)

**States.** idle: compressor still, all teal strips dim, quench heads dark, throat dark, stack light off; running: compressor turning behind its glass guard, teal strips and all five lit heads bright, ember glow at the throat, a heat shimmer off the transfer line, the three quench valves stepping and the make-up valve pulsing; blocked: one or more quench heads into their red runaway bands, the separator level in its trip band, quench valves driven fully open, the compressor spillback wide, teal strips pulsing and the red stack light flashing

**Differs from the rung below.** hero grows and changes construction: a 1.1 m forged red pressure shell 7.4 m long becomes a 1.3 m clad heavy-wall reactor 9.6 m tall with four beds and three quench boxes on a skirt, and the module gains a two-stage recycle compressor that G3 has no equivalent of; height rises from 11.6 m to 13.4 m; material era moves from painted and forged steel with mechanical gauges and a grey cabinet (TL4) to continuous stainless cladding, a glass-guarded compressor and seven lit instrument heads (TL5); the red pressure shell disappears under cladding and red survives only as trip banding; accent count rises from five to six and the module gains a port: a make-up hydrogen inlet on the second gas tier at 1.05 m, the only port in the group that is deliberately un-connectable to the 0.45 m process line

**Capital components.** vessel, piping, frame, compressor, motor, durable_alloy, catalyst_co_mo

**Open questions.**
- hydrogen_in sits on the 1.05 m gas tier rather than the 0.45 m class tier, deliberately, so a make-up line cannot be plugged into a process gas main. Confirm the owner wants the second tier used this way, because it means one module carries two gas ports that look alike and do not connect to each other.
- Recycle means hydrogen circulates many times and only the make-up is bought. If the recipe rules charge the module the full hydrogen of the reaction, the recycle compressor is decoration; the saving has to be expressed as a reduced hydrogen input at G4 or the module is a downgrade in cost terms.
- The slot form of G4 loses the compressor and so runs once-through. Across Contactor and Reactor the same pattern keeps appearing - the slot form is a weaker machine than the stand-alone. The owner should rule once, for the whole batch, whether a slotted module is the same grade, one grade lower, or a different recipe set.
