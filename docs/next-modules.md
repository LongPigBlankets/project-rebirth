# The next modules: mockups of 25 and 26 December 2026

Five designs drawn at true scale first and then as images. The splitter, Compressor G1 and Furnaces G3 and G4 are in the game (26 December). Heat Source G2 waits for the owner's yes.
The full-size images are in `.asset-image/concepts/steelworks-g1/`, which is not in git; smaller copies are linked here.

| Module | Plot | Tallest | Image |
|---|---|---|---|
| Compressor G1 | 12 x 18 m | 9.6 m | [image](plans/compressor-g1.jpg), built |
| Heat Source G2, TL3 | 20 x 14 m, as G1 | 13 m | [image](plans/heat-source-g2.jpg), without bricks; the two older images are superseded |
| Furnace G3, TL4 | 20 x 24 m | 18 m | [image](plans/furnace-g3.jpg), one shell, built |
| Furnace G4, TL5 | 20 x 24 m | 19 m | [second image](plans/furnace-g4.jpg), built |
| Conveyor Splitter G1 | 2 x 2 m | 1.2 m | [image](plans/conveyor-splitter-g1.jpg), built (docs/goods-lines.md) |

## Owner's rulings

- "heat source g2 at tl3 using no bricks. Just metal and other materials from tl3."
- "furnace g3 should be tl4 so should use a singular EAF shell but more advanced materials like composites and alloys".
- "G4 furnace ... should use twin shell EAF where each shell is smaller than the single EAF in g3 but together they cover more surface".

`furnace_g3_twin_shell-v1.png` came before these and is superseded. TL5 for grade 4 is the owner's (26 December: "twin shell but at tl5 so more advanced than g3").
- 26 December, on the built G4: "Make those angled lifts vertical and powered" and "Also need the twin shell to have both shells'" (cut off there; read as: each shell has its own electrodes).

## Compressor G1

Two leather and iron bellows, 3.6 m across, under a 12 m yellow rocking beam. A belt from a motor or a shaft drives the beam. A booster
made from a ship's diesel lifts the pressure, a radiator with a fan cools the gas, and a 9 m white tank holds it. Gas enters in the west
and leaves in the east. In the image the intake pipe pokes slightly past the west edge; in the model it is blanked off, because the game has no gas inlet for it yet.

Built by `tools/blender/beam_compressor_builder.py`, moved by `scripts/beam_compressor_model.gd`. It is a prototype: no recipe runs in it.

## Heat Source G2: one boiler for solid, liquid and gas fuel

It gives heat and steam and needs water. The owner asked whether there should be two versions that switch. I propose one building with two
states: it burns what is at hand, solid fuel first, and changes by itself.

- Solid fuel comes in at the north: bucket lift, bunker, chute, stoker.
- Liquid or gas comes in at the south: day tank, pump, four burners.
- Water in at the north, steam out at the south, heat out at the west, fumes out at the north to a chimney. It has none of its own.
- No brick: dark steel panels in an I-beam cage, a lagged steel heat duct, black cables on a tray, cast junction boxes.
- When modelling: the burner flames must burn into the boiler, not out of it.

Still to decide: how much water, steam and heat an hour, and what each fuel is worth (docs/petrochemical-plan.md, fix P10, has a proposal).

## Furnace G3 and G4

| | G3 | G4 |
|---|---|---|
| Shells | one, 10.5 m | two, 8.2 m each |
| Melting surface (outside width) | 87 m² | 106 m², 22% more |
| Scrap | an enclosed belt climbs into the side | a flat belt and a vertical lift with an electric winder to a tower behind each shell, where the smoke warms the scrap |
| Electrodes | three, on arms from columns behind | three for each shell, on one mast; the current switches between them |
| Materials | carbon composite walls, ceramic composite roof, nickel alloy ribs, copper alloy arms | the reverse colours, stainless steel, glass control room, sampling robot |

Neither uses brick outside. In G4 one shell melts while the other pours and is loaded, so it never waits. Both tap into one trough that
ends at the east edge, as the lower grades do.

Built by `tools/blender/arc_furnace_builder.py` (`--grade 3` or `4`; `twin_furnace.py`, `advanced_kit.py`, `advanced_textures.py`) and moved
by `scripts/arc_furnace_model.gd`: electrodes trim and lift before the metal is poured, fans turn, skips climb, the robot turns to the spout.
`tests/arc_furnace_asset_test.gd` checks all three machines.

The paint and bright steel of G3 and G4 changed on 26 December to the smooth finishes first made for the Machine Tools, their ceramic is cleaner, and their control rooms have clear glass with desks and seats inside. Mixers G2 and G3 got the same.

Like Furnace G2 they are prototypes: they melt what their recipes allow and join a Ventilation, but have no worker and no molten iron
outlet. G3 takes its air from the north, G4 from the east. The G4 has the G3's recipes; its cost and materials are provisional.

### Review of materials, finishes and engineering, 26 December 2026

| Machine | Found | Now |
|---|---|---|
| G3, G4 | molten metal burnt out to pale yellow | deep orange |
| G3, G4 | stainless ducts looked frosted | finer, darker grain |
| G3, G4 | rusty flange on the air inlet | clean alloy flange |
| G3 | rockers did not touch their rollers | they rest on them |
| G3 | back of the transformer house blank, scrap bin nearly empty, water pipes entered the wall bare | doors and louvres, heaped bin, collars |
| G4 | one set of electrodes for two shells, sloping lifts | a set each, vertical powered lifts |
| G4 | rockers looked like the concrete, robot grey | dark rockers, orange robot |
| Compressor | leather too orange | darker and browner |

Left as it is: near by, G4 has 86,000 triangles in 49 surfaces, a quarter more than the compressor.

When Heat Source G2 is modelled: only two of the four burners show.

## The four shops the basic recipes still need, 26 December 2026

*Free drafts at true scale. The owner accepted these four as grade 1 on 26 December ("for g1 these are fine"). Assembly has since been built; Press, Drawing and Joining are not in the game.*

![Drafts of the four shops](plans/shops-g1-drafts.jpg)

The Machine Tool and the Mixer are done. Of the recipes in `recipe-rulings.md` and `manufacturing-block.md`, most of the rest are made in four modules that still have their first small models:

| Module | Makes | Main machine | Tallest |
|---|---|---|---|
| Press G1 | fasteners, copper plates, sheet, magnetic cores, insulators, glazing, tiles, blocks, tyres | a crank press with a 4 m flywheel, driven by a lorry engine | 7.8 m |
| Drawing G1 | pipe, wire | a 14 m draw bench, and four wire drums in a row | 5.4 m |
| Joining G1 | vessels, frames | a riveter whose lower arm reaches into the vessel, with plate rolls, a forge and a jib crane | 9.4 m |
| Assembly G1 | frames, windows; motors and electrical components at half speed | a gantry crane over a turntable on which a motor is built | 8.3 m |

- Proposed: all four on 16 x 10 m with the Machine Tool's conveyor along the back edge, so that the shops stand in a row on one belt. This replaces the larger plots in `manufacturing-block.md`. Today they stand on 12 x 6, 12 x 6, 8 x 6 and 12 x 8 m.
- Nothing stands behind the conveyor. Each machine away from it has rollers, skids or a hoist that lead to it.
- Later grades would keep the plot, as the Machine Tool does.
- Not settled in the drafts: where heat and exhaust connect on the Press and Joining, and whether Drawing G1 should also show an extrusion press.

### How the shops grow, 26 December 2026

Owner's rule: at higher grades the shop increasingly fills its whole footprint with large, hulking machinery that connects to each other, and shows only one mechanism that tells what the module does, such as pressing.

![Assembly, grades 1 to 4, as built](plans/assembly-in-game.jpg)

Assembly is built first, in four grades. The one mechanism is the same at every grade and in the same place: a motor's rotor going into its housing on a turntable. It was built on 26 December from the approved mockups (`plans/assembly-mockups.jpg`) and is in the game. The first drafts are in `plans/assembly-grades-drafts.jpg`.

| Grade | Machine | Tallest |
|---|---|---|
| G1 | an open yard; a gantry crane holds the rotor in slings | 8.2 m |
| G2 | the winder in the west third is cased in; press, motor, gears, pumps and an electric hoist stand open on a steel frame | 7.6 m |
| G3 | fitted shells on one axis, the west section in polished stainless steel; a yoke with three jaws slides the rotor home, fed from an oil pressure vessel on the roof | 8.1 m |
| G4 | a driverless works of about 2030 in one tall shell; robots hang from a bridge over the open bay; a switch cabinet with a high voltage sign stands out of the west end | 12.1 m |

- Owner, 26 December: G2 more exposed than the first draft, with its left third cased in; the first G4 was too futuristic, aim at a 2030 concept, fully autonomous with some parts visible. G2 and G3 approved. The draft that was called G5 became G4; there is no G5.
- All four stand on 16 x 10 m with the conveyor along the back edge. In G2 finished motors roll out under the deck; in G3 and G4 goods pass through two openings in the back.
- Owner, after the mockups: G3's west section in shiny stainless steel, and something else in place of the two fans at the far right. The oil pressure vessel is that something: it lies on saddles, with a valve block and two pipes down to the press.
- Goods come in at the west end of the back edge and leave at its east end, 0.8 m up, like the Machine Tool. The separate inlet for frames is gone.
- While an order runs, the rotor goes into the housing and comes out again, in 13 to 24 seconds. Gears, drums, fans and copper spools turn. The floor robot in G4 swings in only while the rotor is home.
- Building costs, hours and recipes are the old ones. The old models stay in `assets/buildings/reviewed`.
- The derelict works to the south has an Assembly G3. It now stands directly against the Machine Tool, so the short belt between them is gone.

Where the mockups were wrong, the models differ: G1's housing is open on the side where the rotor goes in; both of G2's tie rods run from the housing to the plate, its slab has no cut corner and its motor has the small gear; G3's ring has its three jaws; in G4 the robot under the bridge holds the rotor and the one on the floor bolts up the housing.

Built by `tools/blender/assembly_{bench,press,shell,robot}_builder.py` with the shared parts in `assembly_kit.py`, moved by `scripts/assembly_model.gd`, checked by `tests/assembly_test.gd`.

## Roofs, 26 December 2026

Forty buildings of the last ten days were looked at from above. The four plants, the tanks and the canvas of Mixed Storage G1 were fine. Ten models were rebuilt:

![Roofs before and after](plans/roofs-dec26.jpg)

- Mixers G2 and G3, Furnaces G3 and G4 and Machine Tool G5: folded metal sheets with laps, ridge and gutter in place of plain slabs. Roof windows are holes with a frame and clear glass, so the room shows below. A roof window of Mixer G3 with a ventilation box through it is gone.
- Palletised Storage G1: clear panes over the shelves, one boarded up, one patched, one broken.
- Mixer G1, Furnace G2 and Mixed Storage G2: sheets in two lengths and varied tones, with soft rust streaks. Before, the same rust picture repeated or the rust was hard rectangles.
- Loose Storage G4: panels, hatches and a walking strip on the bare white silo lids.

The shared parts are in `tools/blender/roof_kit.py`. Attachments were left alone.
