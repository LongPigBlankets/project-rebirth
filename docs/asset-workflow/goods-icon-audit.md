# Goods and icon audit

This review covers the lorry and rubber artwork update. It leaves inventory IDs, prices, grades, recipes, saved stock and cargo models unchanged.

## Coverage

The [goods catalogue](../../data/catalog/goods.json) has **269 distinct IDs and display names**. Each has a nonempty PNG at the path used by [GoodIcons](../../scripts/good_icons.gd). The [605 grade records](../../data/catalog/grades.json) all belong to known goods and each good and level pair occurs once.

There are **285 top-level PNGs** in the runtime goods directory. Comparing decoded pixels with transparent background colours discarded found no identical pairs at native resolution or after scaling to 60 × 60. Iron and Steel, then Methanol and Ethanol, were the closest active pairs by normalised squared pixel difference at 60 px. Change the silhouette or marking on one icon in each pair to help players distinguish them. The oils and gas cylinders also share silhouettes but differ in colour or labelling.

## Icons outside the catalogue

The following 16 PNGs have no active good ID. These are candidates for archiving after reviewing their use. No files were removed.

| Icon stems | Disposition |
|---|---|
| basic_tools, beeswax, car_engine, concrete, dairy_products, frozen_raw_food, fuels, iron_parts, parts, steel_parts, wild_game | Retired goods. The [old-save importer](../../scripts/data/goods_migration.gd) needs their ID strings, which work independently of the PNGs. |
| broken_car, broken_electronics, e_waste, mixed_scrap | Spare artwork checked explicitly by the [installed icon test](../../tests/goods_icons_installed_render_test.gd). No current catalogue or gameplay icon lookup found. Update the test if archiving these. |
| stale_diesel | Also checked explicitly by that test. This could be a grade-specific icon for Diesel G1. The separate loose_stale_diesel.glb model is used for G1 cargo and should stay. |

The loose models for basic_tools, car_engine, concrete and fuels also appear retired. The Blender source archives can remain available independently of what ships with the game.

## Goods to reconcile

| Area | Findings and suggested direction |
|---|---|
| Trucks | Pickup Truck exists separately and as Truck G2. [Deployed vehicle accounting](../../scripts/goods_accounting.gd) counts pickups under pickup_truck and lorries under truck at the default G1. The ladder calls G1 Salvaged truck and G4 Lorry. Choose one representation for pickups and map deployed vehicles to their corresponding grades, preserving the separate pickup and lorry artwork. |
| Charcoal | Standalone Charcoal and Coke G1 are both called Charcoal. The [recipes](../../data/catalog/recipes.json) use the standalone item. The Coke Charcoal recipe outputs Metallurgical Coal G2, labelled Lignite. Reconcile this output with the Coke ladder before merging either stock. |
| Weapons | [Combat](../../data/catalog/combat.json) gives Blunt Weapons and Weapons the same stats. The separate Melee Weapons ladder has no combat entry. Consider treating the starting blunt gear and repaired axes as different melee grades. Keep Broken Weapons as a repair input and distinguish it from Broken Ranged Weapons. |
| Plastic | Starting Plastic and Salvaged Plastic both depict crushed waste. Tent construction and steel armour use Plastic. Office salvage supplies Salvaged Plastic. Use one ID for salvaged stock if those sources should be interchangeable. Keep the two manufactured polymer families separate. |
| Wood | Solid Biofuel G3 is called Wood. Forestry supplies standalone Wood and pressing produces Solid Biofuel G2. A fuel-use rule or a distinct name for prepared firewood would avoid confusing construction logs with compressed slabs. |

The [design catalogue](../design/goods-recipes-catalogue.md) separates Fuel Coal from Metallurgical Coal by use even though both mention lignite and bituminous grades. Metallic scrap, alloy scrap and furnace waste also have different sources or processing roles. Keep these separate pending recipe design. Catalogue-only goods may represent planned production chains. Lack of a recipe alone is insufficient evidence for removal.
