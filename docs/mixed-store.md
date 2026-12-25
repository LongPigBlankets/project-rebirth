# Mixed Storage

Six bays on 10 × 6 m that take goods of any kind. Each bay is fitted out for what the settlement has: pallets, one loose good, or one liquid. Bays change over by themselves as the stock does.

| | Grade 1, tech level 1 | Grade 2, tech level 2 |
|---|---|---|
| Building | Canvas yard: timber posts, board walls, three canvases | Goods hall: steel frame, sheet roof, yellow edge |
| Packed goods | Pallets on the ground, two high behind the front row | Racks, two levels; three in the two middle bays |
| Loose goods | Pen with a front board | Pen with tall sides |
| Liquids | Up to eight drums and a caged tank | Two joined upright tanks, tall in the middle bays, with a level pointer |
| Drawn full at (provisional) | 400 kg | 800 kg |
| Cost (provisional) | 30 Wood | 15 Steel, 10 Sheet, 15 Wood, 5 Moving Parts, 1 Vessel |
| Conveyors and pipes | None, all by hand | Packed goods in at the west end and out at the east end of the back; loose goods in and out and a Pump's Water Pipe at the back |

Owner, 2026-12-25: the store's sign is its roof, a pitched middle third with its ridge from front to back, and outer thirds that slant away from it. Grades 1 and 2, at tech levels 1 and 2.

## Rules

- Both grades count as Storage everywhere (`Definitions.general_store`): settlers and vehicles unload here, founders drink here, and site deliveries can be picked up here.
- Goods belong to the settlement's one stock. The capacity is where the bays are drawn full, not a limit.
- Loose Stores and Palletised Storage are drawn full first. The Mixed Storages show what those have no room for, all filling together.
- Each kind of goods gets as many bays as it fills. With too little room, whoever has the most bays for the least goods gives one up. With more than six kinds, the smallest are not shown.
- A bay keeps its goods while they need it, and is only given up once they shrink 12% of a bay below it, so nothing flickers.
- Heavy goods stand lowest. Pipes, loose parts and gas cylinders carry nothing on top.
- Not shown: molten and hot metal, frozen goods, heat and power, and whole machines and vehicles.
- A Pump's water that arrives through a Water Pipe joins the drinking water. It does not feed Coolant Tanks; Liquid Storage does that.

## Files

- `tools/blender/mixed_store_builder.py` draws both models: `Steel` is the building with empty bays, `Fit_*`, `Heap`, `Pointer` and `Load_*` are what the game puts in them.
- `scripts/mixed_store.gd` decides what each bay is for and fills it. Pallets are the Palletised Storage's own.
- `tests/mixed_store_test.gd` covers the models, the change-overs, the stacking and the rules.
- Mockups: `.asset-image/concepts/steelworks-g1/mixed_storage_g1-v2.png` and `mixed_storage_g2-v1.png`.
