# Design intent documents

Owner-authored design direction for Project Rebirth. These documents guide what gets built; they are not specifications of the current game. The JSON catalogs in `data/catalog/` and the per-asset docs in `docs/` describe what is implemented.

| Document | Covers |
| --- | --- |
| [Goods & Recipes Catalogue](goods-recipes-catalogue.md) | Goods and grade ladders (carbon and fuel, metals, chemicals, plastics, rubbers, consumables, petrochemicals, construction materials, equipment, vehicles, alloys and parts, electronics), their recipes and the modules they need. Not exhaustive; more goods will be added. |
| [Buildings & Modules](buildings-and-modules.md) | Companion to the catalogue: modules as capabilities, monotonic module ladders, upgrade multipliers, stacking in the Process Column, the chassis-with-slots pattern (Workshop, Farm, Cleanroom, Column), building clusters, heat distribution, storage, defence, and the building data model. |
| [Mines and Quarries](mines-and-quarries.md) | Site access, parallel seams, ore recovery and grades, processing choices, reinforcement and reopening. |
| [Expeditions & Communications](expeditions-and-comms.md) | The home Valley versus temporary Expedition Zones, how expeditions write the valley's future, expedition interactions and holding costs, and Communications grade as the gate on control, range and transport. |

Shared conventions: grades run G1 upward and a higher grade satisfies a lower one within a ladder. A module ladder never removes a recipe. The two carve-outs are the sCO₂ turbine as its own building and nuclear beside the boiler.

Implementation status of the goods catalogue (what is in `data/catalog/`, overlaps, and where the recipes are not yet specified): [../goods-catalogue-status.md](../goods-catalogue-status.md).
