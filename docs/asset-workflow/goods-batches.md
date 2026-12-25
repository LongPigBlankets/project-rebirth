# Catalogue review

## Current catalogue

The catalogue now contains 315 goods. The [current audit](goods-icon-audit.md) reviews the icons, cargo and by-products. The earlier detail pass revised 103 Blender icons. The original batch numbers below remain as references to the first review. The following changes supersede the affected entries.

- [Molybdenum Ore](../../art_source/goods_icons/ai/molybdenum_ore.png) and [Platinum-group Ore](../../art_source/goods_icons/ai/platinum_group_ore.png) use new [Blender icon scenes](../../tools/goods_icons/goods/recovered.py). Thin blue-grey plates with pale quartz distinguish molybdenite from the dark rock with a pale vein. Both use [loose ground piles, pickup beds and lorry hoppers](../../tools/blender/hopper_loads.py). The Mixed Ore icon uses a common centreline for the handle and socket. The pick and question mark appear only in the icon.
- Recovered ores use the [original Project Rebirth scenes](../../art_source/goods_icons/kit/ores/README.md). The first group contains Bauxite, Chromium Ore, Cobalt Ore, Copper Ore and Gold Ore. The second contains Cassiterite, Galena, Ilmenite, Lithium Ore and Manganese Ore. The third contains Nickel Ore, Rare Earth Ore, Silver Ore, Tantalum Ore and Zinc Ore. All fifteen are ungraded. Each travels loose in pickup beds and in lorry hoppers. Recovery from Mixed Ore remains a design proposal.
- Batches 01–04 now show five frozen food types and Frozen Cooked Food with a larger snowflake, one cotton boll, a 4×4 aramid weave and folded black rubber with boots and an amber bale. The other crop icons use the same ink and highlight treatment as the pantry goods.
- Batches 05–13 and 17–27 received material and modelling revisions. The existing imported artwork in 14–16 and the original Explosive and Car icons remain in use.
- Wild game yields Meat and Hides. Milk, Cheese and Butter are separate goods. Honey is the hive product. Cooked Mushrooms shows one oversized slice in a skillet for readability at 60 px. These foods use labelled crates and containers. Neither cold-store grade has a freezing recipe yet.
- Broken Glass sorts into Glass Cullet. The loose cullet uses an open pickup bed or a hopper on the lorry. Melt it to make Window Glazing or Small Containers. Construction uses Concrete Blocks and finished Window Glazing.
- Recovered Cars can be dismantled for Engines. Diesel G1 is stale and requires a vehicle for collection. G2 cans from the garage can be carried and used for refuelling.
- Iron has four grades and Steel has three. Tool has six, with only G1–G3 usable as handheld equipment. Moving Parts has four. Consolidated construction costs and salvage inventories sum overlapping entries.
- Old saves map generic dairy to Cheese and generic frozen stock to Frozen Meat. Previously carried or dropped Car Engines transfer to storage because an Engine exceeds personal capacity. Stored fuel converts to Diesel G2.

## Retort Gas

Owner approved the [third Blender revision](../../art_source/goods_icons/kit/retort_gas/retort_gas.blend) and its production routes. The [installed icon](../../assets/goods/retort_gas.png) uses the G1 copper retort, the cloud from the [concept](../../art_source/goods_icons/ai/retort_gas.png) and a flange perpendicular to the redesigned outlet. The approved proportions leave 1.52 px at either side and 4.69 px above and below at 60 px. The physical G1 building keeps its original port.

Retorts G1–G3 heat 2 Raw Coal G2+ with 1 Low Heat to produce 2 kg of Retort Gas. The 8 kg local buffer feeds one adjacent receiver through Gas Out. Burners G1–G4 take 2 kg for 2 Low Heat. Condensers G1–G3 take 2 kg and 1 Water to return 1 Tar, 1 Ammonia Liquor and 1 Fuel Gas together. There is no ground or vehicle load.

Rebuild with the [goods icon builder](../../tools/goods_icons/goods/retort_gas.py) through the shared render and export scripts, using 5 px outer and 2.6 px inner ink at 512 px. Run `godot --headless --script tests/retort_gas_test.gd` to verify the icon and connected recipes.

## Waste collection and treatment

The four approved references are in `art_source/goods_icons/ai`. Use `tools/goods_icons/render.py` and `export.py` with the builders in `goods/sanitation_waste.py`. The editable scenes are under `art_source/goods_icons/kit/<id>`. Liquid samples are open in the icons and sealed in transit. Rebuild the three drum GLBs with `export_loose.py` using `wastewater sludge toxic_sludge`. Wastewater and Sludge use road tankers. Toxic Sludge uses a yellow drum with a curved hazard stencil and a framed tank.

Build the bag, spill and eight pickup and lorry fills with `./tools/asset-build solid_rubbish_freight`. The litter is decorative and independent of recovered materials. The four goods have catalogue and freight support. Collection and treatment recipes remain design proposals.

## Tyre and process icons

The four references under `art_source/goods_icons/ai` and their matching Blender scenes in `art_source/goods_icons/kit` use the IDs `tyre`, `molten_glass`, `polluted_exhaust` and `supercritical_co2`. The builders live in `tools/goods_icons/goods/process_stock.py`. Use the regular kit render and export commands. The tyre also uses `export_loose.py`.

The tyre has a hollow bead, raised sidewall rings and staggered tread blocks. The icon has a wider tread for readability. The 620 mm ground model lies flat and keeps its scale on both vehicle decks. Each tyre uses a single instance in the vehicle load. The pickup carries ten tyres clear of its arches and the lorry carries 216 below its side rails. The review shows ground stock and four load levels on each truck.

The glass gather and suspended drop distinguish glass from a molten metal crucible. The striped chimney marks dirty exhaust, and the CO₂ gauge points into the high-pressure sector. These three goods stay inside the process. Recipes in the review remain proposals.

All four icon margins measure between 1.52 and 1.76 px at 60 px. The freight test checks the tyre layout, changes to the unit count, unloading and the three building-only goods.

## Recovery and fabrication

The four new ImageGen references in `art_source/goods_icons/ai` cover Mixed Ore, Diamond, Carbon Fibre and Window. Tungsten Ore uses the existing Blender crystal pair. Keep the pickaxe and question mark on the Mixed Ore icon only. The rocks in a ground pile or vehicle must never identify the contents of an unsorted lot.

The matching Blender scenes and metrics are in `art_source/goods_icons/kit/<id>`. Rebuild the icons with `tools/goods_icons/render.py` and `export.py`. The Carbon Fibre and Window builders in `goods/recovered.py` also provide physical models to `export_loose.py`. The three bulk goods use `tools/blender/hopper_loads.py`. Diamond uses the shared freight crate and container.

Checked the five installed icons against the references and kit at 60 px. Each side has 1.52–1.99 px of clear margin. Godot captures cover the ground and four fill levels on both vehicles. Finished windows measure 1.20 × 1.10 m with the handle folded within the 80 mm rack spacing. The review keeps the mining, recovery and fabrication recipes as design proposals.

## Original review

Each row groups five goods checked against the concept, rendered Blender icon, small UI version, ground stack, pickup and lorry. Crated goods display their printed poster at all crate LODs and use a single labelled container on the lorry. These are visual packing decisions. A container does not simulate refrigeration.

| Batch | Goods | Visual comparison and transport decision |
|---|---|---|
| 01 | Eggs, honey, frozen raw food, frozen cooked food, rations | The three shell colours, grooved honey dipper and field pack remain distinct. Moved the ice crystals closer to the food and added noodle and steak detail. Crates protect fragile and prepared foods. |
| 02 | Tea and coffee, yeast, hops, tallow, animal feed | Retained the cup, sachet, cones and rendered-fat crock on the first four cases. The open feed sack on the label travels closed, stitched and stamped in 10 kg sacks. |
| 03 | Grasses, sugarcane, sugar beets, legumes, oilseed | Fresh crop symbols identify harvested loads. Grass travels baled and cane in bound lengths. Tightened the cane bands. Pale tapered beet roots fill the hopper. Dry beans and sunflower seeds travel loose like grain, with raised sides on the lorry. |
| 04 | Fibre crops, silk, aramid, rubber, leather goods | Baled fibre and bound stacks of rubber replace the illustrative plant and sample products in transit. Purple and gold wound bolts use the existing 10-unit fabric layout. Rechecked the jacket and boot label after texture import. |
| 05 | Luxury clothing, cold-weather clothing, industrial protective equipment, thermoplastic, thermoset plastic | The green dress, scarf and reflective bands distinguish garments at small scale. The bottle and telephone represent polymer families. Use cases for folded garments and assortments of moulded parts. |
| 06 | Bandage, antibiotics, antibacterials, painkillers, iodine | Gauze spiral, capsules, spoon, elbow and crystals separate the small medical symbols. Sealed packs travel as labelled cases. |
| 07 | Anaesthetics, vaccines, IV fluid, medical equipment, field supplies | The mask, shield, hanging bag and satchel identify four case loads. The monitor retains its bright trace, wheels and lead as a standalone trolley. Measured capacity is 3 on the pickup and 54 on the lorry. |
| 08 | Filter media, alumina, cobalt–molybdenum, copper–zinc and Fischer–Tropsch catalysts | Kept the pleated filter, pellets, lobes, two-colour plate and bars legible inside their labels. Pack the small components in cases. |
| 09 | Iron, platinum, vanadium, zeolite and Ziegler–Natta catalysts | Highlighted dark ingot edges, separated the platinum foils and restored the formula placard. Four case loads. The distinctive tank travels in its own frame. |
| 10 | Melee weapons, broken ranged weapons, munitions, large munitions, optics | Laid both crossed and broken weapons flat. Standard ammunition and optics travel cased. The long ammunition case has steel straps and a flattened gold stencil. |
| 11 | Communications equipment, drones, drill, industrial and medical robots | Box the communications equipment and cone drills. Transport drones and robots individually. Checked the rotor envelopes and reduced the lorry to 22 rows of 3 drones. |
| 12 | Medical imaging, harvesting robot, tractor, construction and military equipment | Main subjects retain their characteristic forms. Secondary examples such as the crane stay in the icon. The 1.315 m-wide scanner required one column. One pickup slot each, six scanners or twelve harvesters per lorry. Three separate vehicle units. |
| 13 | Pickup, lorry, aircraft, locomotive, ship | Refined cab slopes, steps, wheel arches and hubs. These display as separate world units in ground inventory, with side and rear views in the review. They do not replace the driveable rigs. |
| 14 | Meat, water, hot water, cleaning products, toiletries | Existing artwork distinguishes the packed goods. Blue and red-marked drums separate cold and hot water visually, using the same fill stages as other drummed liquids. |
| 15 | Alkali, fertiliser, flux, industrial salt, lime | Cased alkali, dry sacks for the four powders. Corrected fertiliser from teal to olive. Existing salt and lime artwork uses different silhouettes. |
| 16 | Lithium salt, mineral salts, pigment, tantalum, tungsten | Pink and blue sacks follow the mineral colours. Cased pigments, strapped ingots and green-tipped rods. The installed tungsten art shows rods, which differ from the original component assortment. |
| 17 | Explosive, car, motorised cart, wheelbarrow, car engine | Use the installed explosive label and red sedan icon. The parked car has a lower roofline. The carts follow the game designs. The silver engine travels individually, two or twenty-six per vehicle. |

## Existing game references

Where there is no dedicated poster, the comparison shows the previous game symbol. Some symbols were generic blocks or dots. Compare those rows for identification and consistency with related goods, not fidelity to a missing mockup.

| Batch | Goods | Visual comparison and transport decision |
|---|---|---|
| 18 | Berries, mushrooms, fish, wild game, dairy products | Red and blue fruit, gilled caps, fresh silver fish, raw joints and a milk bottle with cheese replace repeating dots. Protect these perishable loads in cases. |
| 19 | Cooked fish, meat and mushrooms, beeswax, hides | Serving dishes and warmer colours distinguish cooked foods. Pack food and cast wax. Raw hides retain their uneven contours as loose stacks. |
| 20 | Brick, concrete, glass, copper foil, fuels | Use strapping on masonry, racks for panes, chocks on foil rolls and handled fuel cans. Toned the masonry toward fired clay and grey aggregate. |
| 21 | Iron, pig iron, steel, sponge iron, iron parts | The three strapped billets run from charcoal to cool silver. Sponge iron travels in sided bins, small parts in cases. |
| 22 | Steel parts, mixed parts, basic tools, broken tools, armour | Bolts and paired cogs differentiate two spare-part cases. Hammers lie flat with an obvious break on the damaged one. Armour travels by unit. |
| 23 | Weapons, broken weapons, ranged weapons, salvaged plastic, waste metal | Crossed tools and bow travel flat. Restored the crushed bottle to the plastic symbol after comparing the poster. Loose plastic uses the raised sides and swarf uses the hopper. |
| 24 | Metallurgical coal, fuel coal, charcoal, coke, bog iron oxide | Brown fractured coal, blue coal with flame, timber splits, grey porous lumps and rust-coloured nodules retain the load palettes. All five use their existing hopper models. |
| 25 | Clay, dirt, spoil, molten hematite and molten steel | Soft cuts, smooth earth and a lower stony bank separate the three hopper materials. Compared spoil to the original mound. Molten materials use distinct ladles for local display only. |
| 26 | Hot cast steel, semiconductor gases, steam, heat, electricity | Show a casting on its mould and a gas manifold locally. Preserve the vapour, flame and bolt symbols for services, without creating freight. |
| 27 | Mechanical power, carbon, engine knowledge | The last three use a gear, a carbon badge and a handbook. These are connections or research, with no physical haul. |

## Existing sets

These 140 goods already had both installed artwork and a world model. The review uses the existing installed art for the second column. For liquids and bulk materials, the cargo meshes show representative levels of fullness. Quantities are held in inventory.

| Batch | Goods | Visual comparison and transport decision |
|---|---|---|
| 28 | Blunt weapons, small containers, leather, medicine, broken plastic | The crossed tools, bottle with tub and leather outline agree with the world models. Keep the previously requested loose packing for these and the plastic pieces. Use the medicine case and labelled container. |
| 29 | Wire, fasteners, frames, insulators, moving parts | Spools, frames and gears retain useful unit silhouettes. Case the screws and brittle insulators for truck travel while keeping the individual ground models. |
| 30 | Sheet, tools, vessels, metal scrap, broken glass | Sample shapes follow the illustrations. Keep shaped items as units. Transport mixed metal offcuts and broken glass loose in the pickup and in the lorry hopper. |
| 31 | Preserved fish, fruit, meat, vegetables, bread | The bright tins, jars, ham and loaves remain readable on cases. Pack to protect glass and bread. |
| 32 | Cooked food, cooked rice, fruit, vegetables, starch roots | Prepared dishes and fresh produce keep their case labels. The loose tubers are identifiable by their shape and colour in the hopper. |
| 33 | Flour, sugar, rice, grains, wool | The two dry powders use striped sacks. The light and golden grain heaps follow the reference colours. Raised sides retain the loose balls of wool. |
| 34 | Milk, beer, wine, bottled water, carbonated beverage | The mug and glass are presentation symbols. Replaced exposed drinks on truck beds with labelled cases and containers. Preserve the bottle and glass models in ground inventory. |
| 35 | Vinegar, vegetable oil, ultrapure water, kerosene, solvent | Case the first three packaged liquids on trucks. The last two cans have their own handles and strong blue or cream markings. Keep them as units. |
| 36 | Chips, circuit boards, computers, batteries, electrical components | Retain the small chip and layered board layouts and computer units. Battery and electrical cases preserve the earlier packaging choice. |
| 37 | Motors, transformers, compressors, engines, hydraulics | Green, ceramic, teal, red and gold silhouettes distinguish individual machines. Their existing bed grids preserve model dimensions. |
| 38 | Clothing, fabric, thread, insulation, lighting | Keep the labelled clothing case, exposed fabric bolts, spool box and strapped insulation packs. Lamps remain recognisable units. |
| 39 | Wood, sawn lumber, window frames, glazing, window hardware | Log ends, tied boards and upright racks remain distinct. Loose fittings are small enough to case together. |
| 40 | Concrete blocks, rebar, cement, roof tiles, copper plates | The newer block artwork omits the pourer. Keep the pallets, rod bundles, red-marked sacks, tile stacks and banded plates. |
| 41 | Agricultural waste, forestry waste, lignin, perished food, biowaste | Mixed stems, bark, powder and spoiled food use the hopper. The pail is the distinctive unit off the truck. Secure pails in cases on trucks. |
| 42 | Silicon, hematite, ferrochrome, ferromanganese, slag | Rock colours distinguish the loose bulk loads. The two ferroalloys use small trays in storage and hopper loads in transit. |
| 43 | Sand, gypsum, limestone, alloy scrap, solid biofuel | The first four use loose loads. Pressed biofuel intentionally follows the revised slab design, including the stacked truck load. |
| 44 | Copper, aluminium, zinc, lead, tin | Orange, silver and dark cast shapes follow the metal references. Keep these dense manufactured goods palletised. |
| 45 | Gold, silver, platinum group metals, rare earths, lithium | The illustrations include end products such as jewellery. Ship the metal stock and packaged material on pallets. |
| 46 | Conductive, durable, flexible, lightweight and high-temperature alloys | The lightning and strength symbols belong to the labels. The load itself shows plates, coils, tubes or castings on skids. |
| 47 | Cobalt, nickel, titanium, magnesium, molybdenum | Sheet, puck, ingot and rod silhouettes agree with the metal forms in the references. Keep the five pallet layouts. |
| 48 | Sodium metal, calcium carbide, magnetic cores, sulfur, piping | Labelled packs and pallets distinguish the first three. Sulfur pieces and pipe assemblies use existing unit models. Sulfur is a candidate for a future bulk carrier. |
| 49 | Air gases, hydrogen, nitrogen, oxygen, carbon dioxide | The game uses labelled cylinders in place of some molecule illustrations. Keep the grade-specific cylinders and full-height bottle layouts. |
| 50 | Acetylene, coal gas, methane, ethane, fuel gas | Short cylinders repeat the icon colours and front markings. Methane uses the installed red bottle instead of the earlier rectangular tank. |
| 51 | Fluorine, chlorine, phosgene, ammonia, carbon monoxide | Cylinders retain distinct formula labels and colours. They travel upright in their existing bottle grids. |
| 52 | Acid, ammonia liquor, formaldehyde, lubricant, diesel | Keep the handled cans. The lubricant label uses a retail pack and diesel retains the stale and clean grades. |
| 53 | Crude oil, heavy, medium and light oil fractions, vacuum residue | Use the existing drum profiles. The three fraction colours follow the sample bottles from dark brown to gold. |
| 54 | Amine, aromatics, olefins, naphtha, ethanol | Caged liquid tanks, a gas bottle and two drum variants carry the materials depicted by the sample vessels. |
| 55 | Black water, sour water, oil waste, tar, methanol | The reference samples are represented by sealed drums in transit. Dark bands, amber, black and pale pink distinguish the loads. |
