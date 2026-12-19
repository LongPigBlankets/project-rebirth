# Goods and icon audit

This review includes the equipment, plastics, fuel and vehicle changes. The rifle is a [concept](../../art_source/goods_icons/ai/ranged_weapons_rifle.png) awaiting review.

## Coverage

The [goods catalogue](../../data/catalog/goods.json) has **266 distinct IDs and display names**. Each has a nonempty PNG at the path used by [GoodIcons](../../scripts/good_icons.gd). The [598 grade records](../../data/catalog/grades.json) all belong to known goods and each good and level pair occurs once.

There are **285 top-level PNGs** in the runtime goods directory. Comparing decoded pixels with transparent background colours discarded found no identical pairs at native resolution or after scaling to 60 × 60. Iron now uses weathered cast ingots, and Steel shows stacked I-beams with exposed cut ends. Methanol and Ethanol still share similar silhouettes. The oils and gas cylinders also share silhouettes but differ in colour or labelling.

## Icons outside the catalogue

The following 19 PNGs have no active good ID. These are candidates for archiving after reviewing their use. No files were removed.

| Icon stems | Disposition |
|---|---|
| blunt_weapons, weapons, plastic | Merged into Melee Weapons and Salvaged Plastic. The active plastic model remains `loose_plastic.glb`. |
| basic_tools, beeswax, car_engine, concrete, dairy_products, frozen_raw_food, fuels, iron_parts, parts, steel_parts, wild_game | Retired goods. The [old-save importer](../../scripts/data/goods_migration.gd) needs their ID strings, which work independently of the PNGs. |
| broken_car, broken_electronics, e_waste, mixed_scrap | Spare artwork checked explicitly by the [installed icon test](../../tests/goods_icons_installed_render_test.gd). No current catalogue or gameplay icon lookup found. Update the test if archiving these. |
| stale_diesel | Also checked explicitly by that test. This could be a grade-specific icon for Diesel G1. The separate loose_stale_diesel.glb model is used for G1 cargo and should stay. |

The loose models for basic_tools, car_engine, concrete and fuels also appear retired. The Blender source archives can remain available independently of what ships with the game.

## Current catalogue decisions

| Area | In game |
|---|---|
| Vehicles | Pickup Truck has two grades and Lorry has one. Each keeps its own icon and deployed vehicle ID. |
| Petroleum Coke | Green, calcined and needle grades are separate from Charcoal. |
| Weapons | Only Melee Weapons and Ranged Weapons can be equipped. Broken items remain salvage. |
| Plastic | Salvaged Plastic covers starting supplies, recovered materials, tent construction and steel armour. |
| Wood | Raw Wood burns directly. One kilogram of Solid Biofuel supplies the same heat as two kilograms of Wood. |

The [design catalogue](../design/goods-recipes-catalogue.md) separates Fuel Coal from Metallurgical Coal by use even though both mention lignite and bituminous grades. Metallic scrap, alloy scrap and furnace waste also have different sources or processing roles. Keep these separate pending recipe design. Catalogue-only goods may represent planned production chains. Lack of a recipe alone is insufficient evidence for removal.
