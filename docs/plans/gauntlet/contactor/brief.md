# Contactor: design and brief

![Free drafts of the four grades, front and rear](draft.jpg)

Four grades on 12 x 18 m: Tech Levels 2, 3, 4, 5; 13.5, 16.5, 20.4 and 23.5 m tall (limits 14, 17, 21, 24). The draft is `docs/plans/contactor_draft.py`; the texts for the mockups are `docs/plans/briefs/contactor_g1.md` to `_g4.md`. The recipe split is still a *proposal*. The orchestrator has said yes to the new carbon dioxide opening, to steam from G2, to the retort in every grade, and to G1's own coal.

**The real machine.** Gas goes up a tower, a cold liquid rains down through a packing, and the liquid takes something out of the gas: tar and ammonia out of coal gas, sulfur and carbon dioxide out of fuel gas. With hot gas from a Gas Reactor the liquid itself becomes the product, acid or formaldehyde. A second, slimmer column boils the loaded liquid with steam, so that it can be used again.

**The mechanism: falling rain.** A tall framed strip of thick glass in the tower shows wet packing with liquid falling over it. It looks south-east at every grade, stands between two walkways and grows with the grade: 4.1, 6.0, 8.8 and 8.0 m tall (G4 has a second strip, 2.6 m, higher up). In the game it can be one sheet of drops behind the pane that sinks by one pattern length and starts again; the frame hides both ends. The blower's wheel turns along with it: a belt pulley at G1, a coupling at G2 and G3, the wheel behind a bolted round pane of thick glass at G4. At G1 the pulleys are 1.44 and 0.6 m across, so the engine turns 2.4 times as fast as the fan.

**The outline.** One tall tower with a thicker head and the glass strip, and a slimmer column behind it. The head is a wine vat at G1, the liquid spreader and drop catcher at G2 and G3, a bevelled crown with a second stage at G4.

## Places, the same at every grade

Metres from the south-west corner: x east, y north.

| Place | G1 | G2 | G3 | G4 |
|---|---|---|---|---|
| Tower (4.3, 9.4) | silo and boiler rings, 3.6 m across, wooden slats, vat of 4 m on top | enamelled steel, 3.6 m, stainless head | stainless, 4.1 m, white head | eight-sided casing, 4.8 m, second stage on top |
| South-west: blower | lorry fan, belt, lorry engine | motor in line | larger | cased, wheel behind thick glass |
| South (7, 3): liquor tank | patched plate, plank lid | cream steel, dosing tank beside it | white, larger | eight-sided |
| South-east: circulation pump, cooler above it | three lorry radiators on a timber stand | two fans on a steel table | four large fans | pump house, six fans of 1.1 m, 5.9 m² together (G3: 5.8) |
| East (10.2, 6.8): filters | iron box of sawdust | **+ two filter vessels** | taller | **+ twin polishing columns, 17 m**, filters in their foot |
| East (10.2, 9.4): drum | drip drum | drop catcher | **+ guard bed**, 9.8 m | 2.7 m across, 10 m |
| North-east (10, 13.2) | coal store | **+ stripping column**, 2.0 m across, 11.7 m | 2.6 m across, 15.3 m | cased, 2.6 m across, 16.7 m |
| Behind it, y 16.4 | coal store | **+ reboiler, reflux drum, air-cooled condenser with two fans** | larger | one body with fans |
| Between the columns (7.5, 13.2) | (room) | **+ plate exchanger** with the pump for the loaded liquid before it | the same | cased, the pump's motor on the roof |
| North-west (4, 15) | brick retort, sheet flue | closed screw retort with a bolted door and an ash bin, hopper, **+ sulfur box** | the same, larger | one closed body |

## What each grade opens (*proposal*)

Today nearly every grade makes everything. The split follows the equipment, as at the Liquid Reactor; equipment recipes should not run one grade lower at half speed. Every grade makes twice as much as the one below and keeps its recipes.

| Grade | Equipment | Recipes it opens | In all |
|---|---|---|---|
| G1 | tower, cooler, retort | Coal Gas G1; Acid G1 (contact process), Acid G2 (acid works, and from mineral chlorides), Formaldehyde | 5 |
| G2 | stripping column with steam | Carbon Dioxide (filter and scrub), Fuel Gas G3 (sour gas), Water from sour water | |
| | two filters, closed circuit | Coal Gas G2, Fuel Gas G3 (gas plant), Phosgene | |
| | closed retort with oxygen | Carbon Monoxide (partial oxidation) | 12 |
| G3 | guard bed | Coal Gas G3, Thermoplastics G3 (polycarbonate) | 14 |
| G4 | second washing stage, polishing columns | Semiconductor Gases, Thermoplastics G4 (specialist polymers) | 16 |

## The way of every stream

- **Gas:** west edge, blower, tower foot; up through the rain; out at the head; down into the drum; filters; east edge. At G3 the drum is the guard bed; at G4 the polishing columns come after it.
- **Coal gas made here:** retort, pipe along the west edge under the walkway, into the inlet before the blower. From G2 a thin pipe beside it brings oxygen from the inlet to the retort. G1 bakes with its own coal and has a flue: that coal replaces the 1 heat which the recipe Coal Gas G1 asks for today, as Liquid Reactor G1 burns its own fuel. From G2 the retort is a closed screw heated by a branch of the pipe from `heat_in`, and needs none. Coke and ash leave through a bolted door at its east end into a closed bin, at G4 through a door in the body's east side; they are carried away by hand.
- **Liquid, G1:** front edge, liquor tank, pump, radiators, up to the vat; from there it runs down through the tower by its own weight and back to the tank.
- **Liquid from G2:** tank, pump, cooler, then up the riser at (8.2, 9.4), at G4 (8.45, 9.4), into the tower's head; at G4 a branch at 14.6 m feeds the lower stage. Loaded, from the tower's foot to a pump of its own at (8.1, 11), at G4 inside the exchanger's casing, and through the plate exchanger up to the stripping column (9.0, 11.4 and 11.0 m); clean and hot from that column's foot through the exchanger back to the tank.
- **Steam from G2:** north edge, in at the top of the reboiler, a branch to the retort; its water leaves at the foot through a trap. The column's vapour goes into the condenser, a finned air cooler with two fans on top of the frame, and drips through a short pipe into the reflux drum below, whose liquid runs back into the column at 5.0 m.
- **What was taken out, from G2:** the drum's gas goes to the sulfur box, leaves its sulfur there, and the carbon dioxide leaves at the north edge.
- **Out:** product liquor at the east edge from the tank, spent liquor at the north edge from the tower's foot.
- **By hand, as today:** coal, filter media, sulfur, ammonia, sludge.
- **Cooling is by air everywhere,** because the module has no opening for cooling water. Every closed vessel has a safety valve. No pipe passes through a motor: the pump in the way to `liquor_out` sits in the line at (10.4, 3) with its motor upright on top.

## Openings

| Opening | Edge, metres along it | Tile (east, south) | Height | Class | Grades |
|---|---|---|---|---|---|
| `gas_in` | west, y 5 | (0, 6) | 0.45 | gas | all |
| `gas_out` | east, y 5 | (5, 6) | 0.45 | gas | all |
| `media_in` | south, x 7 | (3, 8) | 0.65 | liquid | all |
| `liquor_out` | east, y 3 | (5, 7) | 0.65 | liquid | all |
| `spent_out` | north, x 1 | (0, 0) | 0.65 | liquid | all |
| `heat_in` | north, x 7 | (3, 0) | 1.05 | heat | G2 to G4 (today from G3) |
| `carbon_dioxide_out` | north, x 5 | (2, 0) | 0.45 | gas | G2 to G4 (new; two recipes make this gas and it has no way out today) |

All keep the edges they have today. **The west edge fits the Gas Reactor:** its `product_out` is at (8, 6) on its east edge, y 5 m, so with both flush the two flanges meet without any extra pipe. A second Contactor against the east edge meets `gas_out` the same way. The Liquid Reactor gives its vapour on the north edge: turn the Contactor so that its west edge faces south, and the port slides 10 m along the shared edge. Next to the openings stand only low machines; the cooler's table has its legs on both sides of the liquor pipe.

## Look

- **G1:** rings of many faded colours (cream, blue-grey, green, a faded greyish ochre, grey), odd plates, rust runs, grey timber, grey-brown old brick, telegraph poles under the walkways. No purple.
- **G2:** off-white and cream paint, stainless steel, dark steel frames; one purple band on the tower's head; teal only on the blower's motor and the pumps' motors; plates, drives and valve wheels in steel; yellow rails.
- **G3:** stainless steel and white over dark steel, cream guard bed; two purple bands (tower, stripping column); yellow rails; no teal.
- **G4:** off-white enamel bodies with bevelled corners and roof edges, stainless edges, dark glass strips; two purple bands; fine steel railings, yellow ladders only.

## For the builder

- The tower's glass must stay free: the walkway at mid height (G3, G4) is open in front of it, and no pillar stands in the line of sight.
- Pipes under the walkway stay below 3.2 m: the gas pipe from the blower at 2.0 to 2.6 m, the west pipe at 2.55 m. Two of G4's pillars stand on the roof of the pipe house.
- Ladders: a person needs 0.5 m of free depth behind every ladder and must stay on the slab. `contactor_draft.py` prints for each ladder what stands in his way (`PLOT LADDER`; today nothing). Tower at the north-east side (G4: its upper ladder on the north side, from a small balcony), liquor tank on the west side, stripping column on the south-east side.
- Long upright pipes are held by arms: the riser to the tower and its walkways, G4's gas pipe to the platform at 12.9 m.
- Pumps, plate exchanger and small pipes are placeholders in shape, not in place.

## Changed after the review

**Must**

1. G2, G3: the pump at (10.4, 3) sits in the line with its motor upright on top. At G1 to G3 the riser stands on the casing of the circulation pump, x 9.58.
2. G2, G3: the condenser is a finned air cooler with two fans on top of the frame, with a short pipe down into the reflux drum.
3. G4: the blower's wheel turns behind a bolted pane of thick glass; the roof piece is the motor's cooling louvres.
4. G2 to G4: a pump of its own lifts the loaded liquid, at (8.1, 11); at G4 in the exchanger's casing, motor on the roof.
5. Ladders moved: tower G2 to G4 to the north-east side; liquor tank to the west side, at y 2.3 instead of 3.0, clear of the blower's duct; frame G2 to G3's place; G1's riser moved to y 11.2 and held to both walkways beside the ladder. G4's upper ladder stands on the north side.
6. Hopper legs at y 15.6; the foot pipe runs up into the reboiler; the reflux pipe enters square on x 10 at z 5.0; the manhole looks west-north-west at z 2.3; G3's guard bed ladder is at the north-west side.

**Should**

1. The texts G2 to G4 name the riser, at G4 with its branch.
2. The riser is held to the tower and its walkways, G4's gas pipe to the platform at 12.9 m; also the gas pipe at G2 and G3 to the stripping column's walkway.
3. G4: stripping column 2.64 m, guard bed 2.7 m, six fans of 1.12 m with 5.9 m² together.
4. G4: the open stack on the coal body is gone.
5. G4: one short yellow ladder each at blower house, pump house and boiler body, in draft and text.
6. No climber stands off the plot: stripping columns to the south-east side, G3's guard bed to the north-west side.
7. Teal at G2 only on the blower's motor and the pumps' motors; none at G3.
8. The retort has a bolted door and a closed ash bin at its east end instead of the second drive; at G4 a door in the coal body.
9. The brief says that G1's own coal replaces the 1 heat of Coal Gas G1.

**Could:** 1, 2 (ochre) and 5 done. 3, 4 and 6 are still open.
