# Southwest neighbourhood

The normal settlement map includes the district south of the western river crossing. The starting camp, the valley ruins and the existing resource sites stay in place. The extension covers 260 × 320 m, from tile (-130, 100) through (-1, 259). The two western channels meet above town. Follow the eastern bank south to the road behind the assembly works.

To open the camera over the boulevard, run this from the Godot project root.

```sh
AGENT_GODOT_WINDOW=1 godot -- --neighbourhood
```

Use WASD to pan, Q and E to rotate and the wheel to zoom. The camera shortcut uses normal settlement saves. Older valley saves gain the extension on load. The retired preview stored different sites under the same IDs, so saves marked as preview layouts remain separate and cannot load into the expanded map.

## Layout

The district has three supermarkets, three warehouses, a U-shaped assembly works, twenty detached houses and eight apartment blocks. Each has independent salvage. Use the inspector to change ruin damage or overgrowth. The six-lane boulevard is 240 m long. The avenue connects the industrial yards and the southern shopping street to the northern approach.

Front doors sit 4–8 m from the local carriageway, including the 2 m pavement on two-lane streets. The service lane has direct paths. Houses have gated plots, raised beds and trees. Commercial and apartment forecourts have two rows of 2.5 × 5 m bays and a 6 m manoeuvring aisle. The warehouse yards have deeper loading bays. Scale references include [Kingston's residential design examples](https://www.kingston.gov.uk/sites/default/files/2025-04/residential_design_spd_appendices.pdf#page=16) and [Warrington's parking layouts](https://www.warrington.gov.uk/sites/default/files/2019-08/design_guidance_note_1_-_parking_and_servicing.pdf#page=16).

| Road | Width | Surface |
| --- | ---: | --- |
| Service road | 4 m | Unmarked chipseal with two wheel tracks |
| Local street | 8 m | Broken white centre line and drains |
| Avenue | 16 m | Two lanes each way with a solid yellow centre line |
| Boulevard | 24 m | Three lanes each way and a narrow planted reservation with unlit twin-arm lamps |

Street surfaces and paths are walkable. Fences block movement between adjacent tiles except at gates and missing panels. The planted median has openings for junctions, crossings and forecourt access. Twenty abandoned vehicles and nine large craters occupy navigation cells. Cracks and scattered debris are cosmetic. Damaged lamps remain unlit. Roads confer no speed bonus.

The layout is defined in `scripts/neighbourhood.gd` and `scripts/street_plan.gd` on the 2 m grid. `scripts/street_view.gd` uses those same locations to draw roads, parking and street furniture.

## Wreck salvage

Select an abandoned vehicle, choose a settler with Survival and use **Survey wreck**. Once surveyed, [dismantle](frontier-progression.md#dismantling-equipment) the vehicle to free its wiring, electrical components, engine and motor. Without a mechanic these become scrap. Eligible goods can then be collected by hand. Stale diesel requires a vehicle. Assign a driver, select the vehicle in the wreck inspector and use **Send to wreck**. For pickups and lorries, use **Load next good** and **Unload at Storage** for each good. Motorised carts can use **Load all salvage** for a mixed load.

| Vehicle | Wire | Stale diesel | Metal Scrap | Broken glass | Electrical components |
| --- | ---: | ---: | ---: | ---: | ---: |
| Car | 2 | 1 L | 4 kg | 1 kg | 1 |
| Pickup | 4 | 3 L | 8 kg | 2 kg | 2 |
| Lorry | 8 | 10 L | 20 kg | 4 kg | 4 |

Some vehicles also keep larger parts. Chances and quantities are provisional.

| Part | Vehicles that can have it | Chance | Amount |
| --- | --- | ---: | ---: |
| Engine | Fuel vehicles | 35% | 1 |
| Motor | Electric cars | 60% | 1 |
| Battery | All | 40% | 1 |
| Tyres | All | 50% | 2, or 4 on a lorry |

About one car in eight is electric and has no diesel. The site fixes each vehicle's contents, so they stay the same in every game and after loading. Engines and motors are too heavy to carry by hand. The mountain pass pileups follow the same rules, except that burned vehicles yield only scrap. The lorry at the substation keeps its original load.

All goods use grade one. Each vehicle stores its own survey and remaining goods. A partial load leaves the wreck in place. The last collection removes it and reopens its tiles. The starting camp's broken pickup retains its original dismantling order.

## Verification

Run from the project root. The first three checks use headless Godot. The remaining commands render the comparison plate, neighbourhood and salvage inspector into `test-results/`.

```sh
godot --headless --script res://tests/streets_test.gd
godot --headless --script res://tests/neighbourhood_test.gd
godot --headless --script res://tests/wreck_salvage_test.gd
AGENT_GODOT_WINDOW=1 godot --script res://tests/wreck_salvage_capture.gd
AGENT_GODOT_WINDOW=1 godot --script res://tests/streets_test.gd
AGENT_GODOT_WINDOW=1 godot --script res://tests/neighbourhood_capture.gd -- --neighbourhood
```
