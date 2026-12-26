# Repairable sites

An old Process Chamber, a mine, a factory and a block of flats near the camp can be brought back into use. The chamber starts the first steelworks. The mine and the factory give the settlement grade 2–3 machines it cannot yet build, which opens most of the [blocked production paths](design/production-dependencies.md). Quantities, hours and grades are provisional.

| Site | Distance from the depot | Modules | Hours per module | Second skill |
| --- | ---: | --- | ---: | --- |
| Old steelworks, on the open ground east of camp | 210 m | Process Chamber G1 | 24 | See below |
| Hillside mine, on the plateau west of camp | 1.3 km | Shaft Development G1, Ore Sorter G2, Concentrate Beneficiation G1, Quarry Development G1 | 24 | Mining L1 |
| Manufacturing works, in the valley to the south | 2.0 km | Furnace G3, Casting Mould G2, Rolling Mill G3, Press G3, Drawing & Extrusion G3, Machine Tool G3, Assembly G3 | 48 | Metallurgy L3 |
| Mine apartments, 125 m south of the mine | 1.4 km | Apartment block G1 with 24 beds | None | See below |

Select the region button to find them. Walkers, pickups and lorries can reach each delivery bay from the start.

## The old steelworks

The first repair a settlement can make. The ruin holds only a [Process Chamber](process-chamber-asset.md#the-found-chamber-and-the-built-one);
the player adds the furnace, Casting Mould and Cooling round it, and later Ventilation, an Exhaust and a lance.

1. **Search its equipment shed** with a Survival settler. It holds 1 welding kit and 1 set of construction equipment.
2. **Deliver** 10 bricks, 5 iron and 5 concrete blocks.
3. **Order the repair and send five settlers**, one of them with Mechanics L1. The other sites ask for ten with Mechanics L3,
   which a new settlement does not have. The crew camps there. Afterwards the chamber's worker goes home at night.

In a simulated game the shed was searched after 1.8 hours and a crew that set out in the morning finished after 47 hours, 24
of them at work. The tools stay in the yard: select the delivery bay to load them onto a vehicle. The works still needs the mine's second kit.

## Repairing a module at the mine or the works

1. **Search the mine's equipment shed** with a Survival settler. It holds 2 welding kits, 1 set of construction equipment and 2 sets of mining equipment. With the single kit at the old steelworks, this is the only welding equipment at the start, so the works depends on it.
2. **Deliver the parts.** The panel lists what the site still needs. A vehicle parked at Storage loads missing parts before it leaves. A settler can also carry parts in. The yard only accepts what its modules need.
3. **Order the repair.** This uses the parts and borrows the equipment. Every module needs the welding kits and construction equipment, so a site repairs one module at a time. The shaft and quarry also need mining equipment.
4. **Send the crew.** Ten settlers with Mechanics L3 must be present, and one of them needs the site's second skill. Work pauses while anyone is missing. They practise Mechanics as they work.

The equipment returns to the yard after each repair. Park a vehicle in the bay and choose **Load equipment onto vehicle** to take it to the works.

## The mine apartments

The block takes 60 concrete blocks, 80 bricks, 40 wire, 20 electrical components and 24 windows, and borrows 1 set of construction equipment. Once those are in its yard and the settlement has five settlers with Construction L3 or better, **Repair** sends the nearest idle ones. The block is finished as soon as all five are there. There is no repair clock or animation yet.

The repaired block's panel lists its residents. **Assign mine workers** gives a bed to everyone working at the mine, and any other settler can be added or moved out. Residents walk home at 22:00, sleep inside and leave at 06:00, with meals from Storage. A resident more than 600 m away at nightfall sleeps wherever other settlers there would.

The walk takes between one and two hours each way at a settler's usual pace, so residents sleep about seven hours. Camping at the mine loses no time but gives very little [rest](rest-and-housing.md). The block can be insulated and heated from its panel.

## The storehouse and the wrecks

The last conveyor from Assembly runs into a collapsed storehouse. Its **dispatch floor** holds the works' final batch: 2 engines, 3 motors, 1 compressor and 2 rack servers at grade 3, and 2 servo hydraulic units and 4 bench tools at grade 4. The [usual rule](frontier-progression.md#dismantling-equipment) applies to the machines: a skilled mechanic keeps them, anyone else gets scrap. The **fallen roof** covers 180 metal scrap, 90 e-waste, 45 alloy scrap, 25 broken glass and 20 plastic.

Two lorries, a pickup and four cars stand on the mine's roads. They hold the same kinds of parts as the wrecks in town.

## Working far from camp

Walking to the mine takes about 16 hours, mostly because of the climb. Repair crews and the operators who follow them therefore stay out: they stop at 22:00 wherever they are, carry on at 06:00, take one meal a day from Storage and carry their own water. When unassigned they return to ordinary needs. In a simulated game a crew leaving camp at midnight finished the mine's first module after 66 hours and the works' first module after 106.

A repaired module is an ordinary building and takes the same orders as one built by the settlement, without the research needed to build another.

## Conveyors

Belts join the modules in process order: shaft to sorter to beneficiation at the mine, and casting to the three forming lines, then machining and assembly, at the works. They block walking and building, rust while the module that feeds them is derelict and carry crates while it is producing.

The belts are scenery for now. Production everywhere still draws on and returns to communal storage, so a belt does not limit or speed up output.

## Implementation

[restoration.gd](../scripts/restoration.gd) defines the layouts, bills, deliveries and repair clock. [outskirt_sites.gd](../scripts/outskirt_sites.gd) holds the storehouse and the wrecks, and [residents_panel.gd](../scripts/residents_panel.gd) the list of residents. Module state lives in each building's `stats` and yard contents in `frontier.yards`. [restoration_view.gd](../scripts/restoration_view.gd) draws the belts, shed and bay, and [restoration_panel.gd](../scripts/restoration_panel.gd) is the panel. The level ground comes from `YARDS` in [geography.py](../tools/terrain/geography.py). The quarried hill, roads, paths and trees around the mine come from [minescape.py](../tools/terrain/minescape.py). Moving a yard requires a [terrain rebuild](expanded-world.md#rebuilding-the-terrain).

`tests/found_chamber_test.gd` plays the old steelworks from the first walk to full output. `tests/restoration_test.gd` checks the layout, routes, deliveries, crews and production. `tests/restoration_capture.gd` renders the sites and the panels.
