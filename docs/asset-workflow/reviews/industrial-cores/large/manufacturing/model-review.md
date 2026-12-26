# Manufacturing Core G1 · TL3

[Compare the renders](pass.html) · [Approved wide mockup](concept-wide.png) · [Blender source](../../../../../../art_source/industrial_cores/large/manufacturing/manufacturing.blend)

The restored factory occupies 40 × 120 m, or 20 × 60 tiles. Both side walls reach the 16.71 m truss line. Ten open steel trusses span the front hall at intervals up to 8 m. The top of the ridge beam is 22.026 m above grade. The south end receives steel stock. The north end dispatches finished machinery.

## Three independent reviews of the first Blender pass

| Area | Finding | Revision |
|---|---|---|
| Lathes, mills and bridge | The stock looked chalky, the chuck intruded into the chip return and mill controls overlapped the table. | Brushed metal, shoulder grooves and turned ends distinguish the workpieces. Spindle height rose from 3.24 to 3.42 m. The left mills face the aisle and controls hang from the fixed head. A hook and festoon cable replace the refinery lifting fixture. |
| Assembly and handling | Short jibs could not reach the line. Some rotors lacked support and the line ended between test bays. | Extended the jibs across the line, lifted the slings, seated the rotors on saddles and fitted a transverse rail shuttle. Added pallet stops, tools, parts bins and banded stock racks. |
| Envelope and dispatch | A post crossed the intake, a cabinet obstructed a transfer and the steep lorry ramp and shutter braces impeded dispatch. The exterior had a blank upper wall. | Moved the supports, cabinet and braces. Extended the levellers to 5 m. Added recessed high lights, roof transition panels, wider roof rib spacing, office glazing and dock lighting. |

## Comparison with the approved design

The front retains two long lathes, orange mills and a yellow double-girder bridge. The blue motor line leads to twin gabled halls with glazed ridge monitors. The model uses a full crane walkway and operator cab. The stronger rail structure and office obscure a little more of the line at low angles. The floor view shows the routing. The two vehicle docks share the rear wall of the test halls to preserve direct reversing access on this footprint. The wide mockup showed a separate end building.

## Import lifts and attachment slots

The two front roller tables set the centre lines of the lifts. Their new import markers sit at X 4.71 and 9.08 m on the south edge, Y −60 m. Each lift takes a tray from a 1.03 m feed height to its own conveyor at 17.41 m. One platform is shown at each stop. The conveyors pass above the travelling crane, through openings in the trusses, then into two separate portals on the first bay of the east test hall. The receiver occupies the first 8 m of that hall. Both rear ridges keep the same pitch.

The side walls now run to the plot edges. Four framed slots have their roller sills at X ±20 m, Y ±30 m, Z 1.52 m. Beams above the openings support the roof and keep the slots clear.

## Roof revision

Both rear monitors originally had a 10.43° pitch. They now follow the 18.99° slope of the larger roof faces below them. The monitor rise is 519.5 mm over a 1.51 m run. The rear elevation shows both pairs of parallel slopes.

The front hall has no roof sheeting. Posts carry the trusses, with a ridge beam, longitudinal ties and end bracing above the crane. The top of the crane assembly clears the lowest beam over its runway by 719 mm. The crane and fitting close-ups hide the trusses for inspection. The lathe and crane close-ups also hide the lift equipment.

Nine open channels collect water from the sloped surfaces. Four gutters below the raised glazing drain onto splash trays on the roofs below. The main roofs drain to the two outer eaves and the central valley. Both loading canopies drain back to the outer door jambs. The open trusses carry no sheeting.

## Verification

Blender reopened the saved file. The checks verify the four 4 × 6 m stations centred at Y ±30 m on both sides, roller sill centres at X ±20 m and Z 1.52 m, the site bounds and TL3. Mesh checks cover the chucks against the beds, the intake against the side walls and roof frame and tool stores against roller inlets. The two dock levels match the kit’s pickup and lorry bed heights above the slab. The window audit tests 1,154 registered panes, including the new upper windows. The saved mesh passed 54 vertical probes between beams and a check of all eight rear roof planes. The audit also samples the two import routes for tray clearance, checks mesh intersections against the crane and roof frame, tests all four side openings and verifies a fall in each gutter. These are geometry checks. Cargo motion and water flow have no simulation in the model.

The editable source contains 74 mesh assemblies and 436,768 base triangles before Blender modifiers. The runtime export separates the strapped loads from the overhead conveyors. Godot animates the loads, lift platforms and lathe spindles during production. The trays illustrate work in progress and do not represent inventory.

## In game

Both grades are in the Manufacturing menu and use the same 20 × 60 tile model. G1 starts at TL3. G2 starts at TL5+ and runs twice as fast. Each grade has four worker positions and runs two independent orders. The two pallet inlets coincide with the import rollers. Staff approach along the outer front aisles. The four side stations each accept one workshop. Each adds two jobs, up to ten for the whole site.

The [manufacturing recipe review](recipe-bonuses.html) lists all 142 orders and their matching workshops. Assign an order to its specialist workshop to gain 50% speed on that job. This affects neither output per batch nor orders in other bays. The [TL6 robotics workshop](robotics-automation/model-review.md) specialises in assembly of all three robot families and medical imaging equipment. Each of the 142 orders has one specialist across the six workshop types. The installed Electronics Assembly workshop specialises in controllers, servers and personal devices.

The review also lists 77 orders outside the core that share a standalone machine with at least one manufacturing recipe. In 52 cases that machine is the primary host. In the remaining 25 it is an alternative. The catalogue selects primary machines in Alloys and parts, Machinery and Electronics, excluding diamonds and linked processes. It also includes the six Health assembly orders. For example, Communications Equipment belongs to Defence and fieldwork, while the two G4 Construction Equipment orders have a rail works as primary host.

## Rebuild from the project root

```sh
blender -b -t 5 --factory-startup --python-exit-code 1 --python tools/blender/industrial_cores/large/build.py -- manufacturing
blender -b -t 3 --factory-startup --python-exit-code 1 --python tools/blender/industrial_cores/large/check.py -- manufacturing
blender -b -t 3 art_source/industrial_cores/large/manufacturing/manufacturing.blend --python-exit-code 1 --python tools/blender/industrial_cores/large/manufacturing_compare.py
blender -b -t 5 art_source/industrial_cores/large/manufacturing/manufacturing.blend --python-exit-code 1 --python tools/blender/industrial_cores/large/export_core.py
godot --headless --path . --import
godot --headless --path . --script res://tests/petroleum_refinery_test.gd
godot --headless --script tests/manufacturing_bays_test.gd -- --audit > /tmp/bays.log
python3 tools/review_manufacturing.py /tmp/bays.log
```
