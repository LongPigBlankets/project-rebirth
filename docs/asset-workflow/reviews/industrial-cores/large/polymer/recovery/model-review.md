# Solvent Recovery & Purification · G1

Blender review of [variant B](b.png) against the [standalone build](../../../../../../../art_source/industrial_cores/large/polymer/recovery/solvent_recovery.blend). The model and visual review are by the same author.

## Layout and finish

- The 40 × 60 m attachment rises 28.60 m at the overhead pipe. The striped process tank, eight-fan gallery, three horizontal receivers and two-storey pump hall follow B. A horizontal reboiler completes the lower return loop. A fifth flange matches the existing core.
- The stair flights and service decks retain yellow guardrails. The tank, motors, receiver bands, service hood, fan gallery and pump house share a dark blue-grey finish. Standing seams, louvred roof vents, edge flashing, a low-side gutter and two downpipes finish the pump room. It has 116 recessed transparent window lights.
- Two 6 m steel shelving banks stand between the condenser gallery and pump hall. Each bank has five levels with eight pallet spaces apiece. The narrowest clear width between rack feet is 3.598 m. The racks carry 25 pallets of nested yellow and white hard hats, 24 of capped bottles in blue trays and 21 of lined baskets of ivory and amber nurdles. Ten spaces remain open. The loads are decorative and do not consume inventory.
- The first render showed coincident surfaces on the fan roof and a transfer line too close to the filter body. The revised deck has a separate panel skin and the outer pipe runs beyond the filter.

## Reproduction

Run from the project root in background mode.

```sh
blender -b -t 6 --python-exit-code 1 --python tools/blender/industrial_cores/large/build_polymer_recovery.py -- build review attached
```

The output directory is `art_source/industrial_cores/large/polymer/recovery`. Open Overview, Reverse and Pumps for site review. Yard shows both banks from above, Stock looks down the aisle and [Plastics](../../../../../../../art_source/industrial_cores/large/polymer/recovery/Plastics.png) shows the upper shelves. Seam cuts above the flanges. The linked Attached-G1 and Attached-G2 scenes use the installed core sources.

## Checks and scope

The builder verifies plot bounds, ray-tests every pane, checks the fan animation tracks and checks the stock clearances and the actual flange end faces in all four placements on each core. Per-grade results are recorded beside the linked scenes. The working preview animates eight fans and four pump couplings over four seconds.

The source model has 675,280 triangles before bevel modifiers, counting linked meshes once. The game export retains 184 surfaces with finish channels, plus separate glazing. The maximum measured service flange discrepancy on either core is under 0.004 mm.

## Installed role

Both Polymer Works grades accept this TL4 attachment in any of their four bays. Its two jobs can run all 18 core orders. All five solvent and five thermoset recipes receive the 1.5× speed multiplier, including both chlorinated solvent routes. Thermoplastics and rubber run at core speed. Solvents and Toxic Waste go to stock. Plastics and rubber go to the core loading bays.

Water Treatment Facility G2 filters five Toxic Waste with one G2+ Filter Media and one Electricity into one Toxic Sludge and four Wastewater. The two chlorinated solvent routes, parts degreasing, gold concentration and gold refining supply the waste. See the [installed orders](../../paths.html#polymer).

Export the game model after rebuilding the source.

```sh
blender -b art_source/industrial_cores/large/polymer/recovery/solvent_recovery.blend -t 6 --python-exit-code 1 --python tools/blender/industrial_cores/large/export_core.py
godot --headless --import
godot --headless --script tests/oil_bays_test.gd
```
