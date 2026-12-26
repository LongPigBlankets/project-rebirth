# Gas Power Plant · G1 · TL3

[Concept render](concept.png) · [Original ImageGen brief](brief.txt) · [Generation and attachment proposal](../../parallel-production.md#gas-power-plant)

[Model review and close-ups](pass.html) · [Editable Blender file](../../../../../../art_source/industrial_cores/large/power/power.blend)

## From the concept to the model

The approved concept established the striped chimneys, louvred air intakes, yellow fuel manifold, spiral tank stairs, brick control room and rear switchyard. The revised front has four open turbine trains. Each has a smaller high-pressure section and a larger low-pressure section. The two trains in each row share a chimney. Moving the tanks behind the trains leaves their casings visible from above. The visible parts represent machinery in a strategy game, with the rotating internals inside the casings.

The core has wider louvred filters, reinforced dark teal turbine casings and copper bands. The lighter attachment pairs are [available in four bays](turbine-block/review.md).

The layout reserves two 4 × 6 m attachment stations along each long side. Their couplings sit at X ±20 m and Y ±30 m, 1.52 m above grade. There is no freight dock or loading bay.

## Utility connections

The rear [H pylon](pylon.png) has splayed legs and three suspension strings. The [transformer banks](grid.png) connect by phase to the takeoffs. The centre drop carries the electricity port at X −3 m, Y 60 m, Z 20.5 m. The hot-water and coolant connections are the proposed pipe pair. The exhaust fitting represents a recoverable side stream. Both chimneys remain open.

| End | Connection | Flow | Height |
|---|---|---|---:|
| Front | Fuel gas | In | 0.45 m |
| Front | Service water | In | 0.65 m |
| Rear | Electricity cable | Out | 20.5 m |
| Rear | Exhaust | Out | 3.20 m |
| Rear | Hot water | Out | 1.05 m |
| Rear | Coolant | In | 0.65 m |

## Verification

The saved model measures 40 × 120 m. Its highest point is 54.508 m. The background check reopens the file and measures four stations and six terminal faces against their markers. It tests the sightlines above each of the eight turbine sections and all 156 inset panes. The source includes 78 mesh assemblies and 702,744 triangles before modifiers.

Both grades are installed under Power. G1 has four rotating shaft couplings. [G2](../grade-two/index.html#power) has two larger turbine trains and four cooler rotors. At full condition G1 supplies 5,000 kW and TL5+ G2 supplies 10,000 kW. An operator and a prepaid charge of 100 or 200 fuel units per hour respectively are required. The game currently serves shared demand. Each running block adds half the core rating. The four-block maximum is 15,000 kW or 30,000 kW. The pylon supplies the existing shared electricity balance. Heat recovery is available as an attachment. External grid cable routing remains a proposal.

Run these commands from the project root to rebuild and check the model.

```sh
blender -b -t 5 --factory-startup --python-exit-code 1 --python tools/blender/industrial_cores/large/build.py -- power
blender -b -t 3 --factory-startup --python-exit-code 1 --python tools/blender/industrial_cores/large/check.py -- power
blender -b -t 5 --factory-startup --python-exit-code 1 --python tools/blender/industrial_cores/large/power_install.py
blender -b -t 5 --factory-startup --python-exit-code 1 --python tools/blender/industrial_cores/large/power_install.py -- export
godot --headless --path . --import
godot --headless --path . --script res://tests/gas_power_plant_test.gd
godot --headless --path . --script res://tests/gas_turbine_block_test.gd
```
