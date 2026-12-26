# Goods and icon audit

This review includes the equipment, plastics, fuel and vehicle changes. The [approved rifle](../../art_source/goods_icons/ai/ranged_weapons_rifle.png) now represents Ranged Weapons in inventory, in loose cargo and on equipped characters.

## Coverage

The [goods catalogue](../../data/catalog/goods.json) has **296 distinct IDs and display names**. Each has a nonempty PNG at the path used by [GoodIcons](../../scripts/good_icons.gd). The [632 grade records](../../data/catalog/grades.json) all belong to known goods and each good and level pair occurs once.

There are **316 top-level PNGs** in the runtime goods directory. Comparing decoded pixels with transparent background colours discarded found no identical pairs at native resolution or after scaling to 60 × 60. Iron now uses weathered cast ingots, and Steel shows stacked I-beams with exposed cut ends. Methanol and Ethanol still share similar silhouettes. The oils and gas cylinders also share silhouettes but differ in colour or labelling.

## Cargo and by-products

The [freight layouts](../../scripts/goods_loads.gd) and [cargo renderer](../../scripts/cargo_visual.gd) use these rules. Model counts indicate how full a vehicle looks. The simulation still applies its weight and deck limits.

| Goods | Ground and pickup | Lorry |
|---|---|---|
| Tyre | Four-high ground stacks and five two-high stacks in a pickup | Three across, 18 rows and four layers, 216 tyres in total |
| Molten Glass, Polluted Exhaust and Supercritical CO₂ | Building connections only | No vehicle load |
| [Bauxite, Chromium Ore, Cobalt Ore, Copper Ore and Gold Ore](../../art_source/goods_icons/kit/ores/README.md) | Loose heaps and four pickup fills. Gold Ore uses the recovered cubic Pyrite design. | Four open hopper fills |
| Cassiterite, Galena, Ilmenite, Lithium Ore and Manganese Ore | Loose heaps and four pickup fills. The stream in the Cassiterite icon stays at the source. | Four open hopper fills |
| Nickel Ore, Rare Earth Ore, Silver Ore, Tantalum Ore and Zinc Ore | Loose heaps and four pickup fills. Silver uses the Galena crystal shapes with a lighter palette. | Four open hopper fills |
| Mixed Ore and Tungsten Ore | Loose rock piles and four pickup fill levels | Four hopper fill levels |
| Carbon, including G3 Graphite | Fine black and dark grey powder | Open hopper |
| Diamond | Labelled crate | One labelled container for any load |
| Carbon Fibre | Strapped 10 kg rolls, up to six per pickup | 77 rolls on the open deck |
| Finished Window | Single unit or A-frame rack, up to eight per pickup | 16 racks of eight |
| Salvaged Plastic and Sulfur | Growing heap and a loose bed at four fill levels | Open hopper at four fill levels |
| Flexible Alloy | Silver strip coil on a pallet | Pallet rows |
| Molybdenum | Strapped rods on short transverse bearers, up to 15 bundles in the pickup | 3 across and 54 rows |
| Diesel | G1 uses the stained can and G2 the clean can. Pickup rows narrow over the wheels. | One 2.38 m wide road tanker. Mixed loads have separate placards for each compartment. |
| Water, milk, beverages, oil fractions, crude, fuel and industrial residues | Beer uses a tin and wine a bottle on the ground. The other goods keep their existing packages. | A single road tanker at all four fill levels |
| Gases, methanol, ethanol and sour water | Existing cylinders or drums | One or two framed tanks with shell and frame colours from the icon |
| Specialty liquids | Pickup cans, bottles or reservoirs | Caged reservoirs use the pickup colours. Amine and aromatics reuse the actual pickup reservoirs. |
| Frozen fish, meat, vegetables, fruit, starches and cooked food | Labelled ground crates and insulated travel chests | Refrigerated container with twin condensers, snowflakes and cargo posters |
| Hot Water | Pipe only. Old portable stock cools to water, litre for litre. | No vehicle freight |

Hot water fills connected orange pipes at 1.05 m above the ground. Each segment stores 2 L. The boiler holds 8 L and stops before burning more fuel if the next batch would overflow. No hot water consuming building currently exists.

The [loose exporter](../../tools/goods_icons/export_loose.py) keeps the translucent wall separate from the opaque liquid and print for bottled water, ultrapure water, vinegar, milk and carbonated beverages. Metal drums intentionally conceal their contents.

The recent icon pass uses the sulfur mesh for Petroleum Coke and hematite for Metallurgical Coal. The locomotive is side-on. Fabric has a continuous drape. The redesigned salvaged plastic icon keeps its existing loose model. The household studies use early 2000s furniture and appliances. The ground wafer stack lies flat. Legumes have rounded kidney beans and Leather Goods has a fitted jacket, angled pockets and oxblood lace-up boots.

Wood Ash replaces the retired Engine Knowledge catalogue entry. Burning wood returns 0.05 kg of ash per kg of firewood. The workshop leaches ash into G1 Alkali and uses Vegetable Oil with the alkali to make G1 Toiletries (Soap). The kiln continues to make Charcoal. Inspect Engine retains the engine and awards a research milestone. Knowledge and Research are interface icons under `assets/ui`.

## Vehicle and oil review

The five [household, industrial and railway studies](../../art_source/goods_icons/ai/household-and-rail.md) are installed with one grade each. The final freight wagon uses the requested side view.

The builder compared the [vehicle icons](../../tools/goods_icons/goods/fleet.py) with the WPA references at full size and 60 px. Godot captures covered both ends of each parked vehicle and a ground bottle. The saloon now uses wheel arches and five-spoke wheels. The second pass brought the headlights clear of the bonnet, kept the reflections within the glass and added the rear bumper. The locomotive uses six visible axles, a pair of radiator banks and thicker yellow rails. The cab backs the sloped windscreens. The [oil bottle](../../tools/goods_icons/goods/liquids.py) shows amber above and below the sunflower print, using vertex colours on the outer surface up to the fill line.

| World model | Triangles in the source GLB | Surfaces | Scale and use |
|---|---:|---:|---|
| Car | 9,000 | 1 | 4.42 m long |
| Locomotive | 14,000 | 1 | 16 m long |
| Vegetable Oil | 3,000 | 1 | Existing cargo scale |
| Pickup | 101,000 near, 17,625 medium, 6,187 far | 51 across all three levels | Shares the driveable pickup and its 30 m and 75 m transitions |

These GLBs use no additional texture maps. The [pickup](../../scripts/pickup_view.gd) uses the weathered blue-grey body in the world and retains its existing gold inventory icon. The shared model costs more geometry up close than the previous parked prop. Frame times with many parked vehicles have not been measured. This pass changes appearance only.

The freight crate, catalogue validation, truck build time, goods accounting, goods migration and installed icon render tests passed. This is a builder review pending owner feedback.

## Construction Equipment

The [Blender builder](../../tools/goods_icons/goods/earthmoving.py) follows the [saved mockup](../../art_source/goods_icons/ai/construction_equipment.png). The inventory view groups a red breaker, a counterweighted tower crane with an open hook and a crawler dozer with a curved blade. The dozer appears as the stationary world unit for the default grade and Grade 2. Grade 3 has its own tower crane. It has no work cycle, operator, new ports or changes to transport rules.

The builder reviewed the installed icon at 60 px and checked both front quarters and the rear of the parked dozer in Godot. The [world mesh](../../assets/goods/props/loose_construction_equipment.glb) measures 4.80 m long, 3.79 m wide and 3.05 m high. The pivot is at ground level. The track shoes, cab fittings and blade increased the mesh from 3,000 to 8,500 triangles on one vertex-coloured surface with no textures. Frame time with multiple units has not been measured.

All seven structural mesh checks and the icon margin check passed. The freight crate, installed icon render and catalogue validation suites passed. The revision is ready for owner review.

### Grade 3 tower crane

Use F12 and enter `spawn crane` to place one on clear, level ground near camp. The cheat creates a Grade 3 Construction Equipment pile. The pile uses a 6 m square base, an upright mast and a 40 m working jib. The model is stationary and has no lifting cycle. Its picking shapes cover the base and mast. It follows existing pile navigation rules.

The [crane builder](../../tools/blender/tower_crane.py) uses the yellow lattice crane in the [construction mockup](../../art_source/goods_icons/ai/construction_equipment.png). Run `./tools/asset-build tower_crane --output .asset-image/builds/tower-crane-review --execute` with a fresh output directory. The [installed model](../../assets/buildings/construction/tower_crane.glb) uses the existing fortification weathering map. The mast, upper assembly, trolley and hook have separate meshes. The three detail levels have 10,324, 4,972 and 2,368 triangles respectively, each with five surfaces. They switch at 90 m and 190 m.

The builder compared the crane in Godot with the 45.4 m ruined office tower on level ground. The crane peaks at 50.4 m and the lower jib chords start at 46.1 m. Cab and base close-ups and a distant view were checked. The [crane test](../../tests/tower_crane_test.gd) checks the spawn command, all three heights, the working span and the Grade 2 dozer.

## Clinical equipment

The [clinical builder](../../tools/goods_icons/goods/clinical.py) matches the saved [Medical Equipment](../../art_source/goods_icons/ai/medical_equipment.png) and [IV Fluid](../../art_source/goods_icons/ai/iv_fluid.png) references. The ECG screen tilts with the housing. A mask connects to a front socket by a ribbed hose. For the parked model the mask hangs on a short bracket. The 735 × 554 mm footprint retains three trolley positions on a pickup and 54 on a lorry.

The IV pouch keeps the vertical profile, clear drip chamber, curved fluid line and short tubing of the approved illustration. It deliberately leaves about 18 px clear on each side at 60 px, outside the standard two-pixel margin. The builder checked the two icons at inventory size and the labelled IV crates, container and trolley loads in Godot. Both revisions are ready for owner review.

## Clothing review

The [outerwear](../../tools/goods_icons/goods/garments.py) and [everyday clothing](../../tools/goods_icons/goods/textiles.py) scenes were checked against the original illustrations at full size and 60 px. The parka has a recessed fleece hood and draped scarf. The leather jacket has a shaped waist and welted boots. The high-visibility set uses separate gloves and curved eye protection. The gown has a bias fold and a scalloped hem.

The everyday trousers and canvas shoes keep the narrow composition of the reference. This leaves 11.5 px of space on each side at 60 px, outside the usual two-pixel margin. The five sets retain their labelled ground crates, pickup crates and lorry containers. These were checked in Godot at quarter, half, three-quarter and full loads.

## Follow-up list

Work in groups of five. Compare each revision against its saved illustration at full size and 60 px, then check the ground and freight views. Keep existing vehicle models where specified.

| Group | Requested revisions |
|---|---|
| 1 · installed | Iodine, Painkillers, Antibacterials, Bandage, Thermoset Plastics |
| 2 · installed | Thermoplastics, Field Supplies, CoMo Catalyst, Fischer–Tropsch Catalyst, Iron Catalyst |
| 3 · installed | Platinum Catalyst, Vanadium Catalyst, Ziegler–Natta Catalyst, Munitions, Optics |
| 4 · installed | Drill (stepped cone), Industrial Robots, Agri-Forestry Robots, Agricultural Equipment, Military Vehicles |
| 5 · installed | Pickup Truck (metallic blue icon, playable model retained), Lorry (playable model), Flying Vehicles, Ship (broadside), Car |
| 6 · installed | Motorised Cart (original G1 model and icon installed), Wheelbarrow (industrial model installed), Berries (three-fruit icon installed), Mushrooms (paired edible mushrooms installed), Fish (single rainbow trout) |
| 7 · installed | Cooked Meat (two roasted drumsticks), Hides (rounded loose stacks), Iron (ingot sprite installed), Pig Iron (merged into G1), Broken Tools (icon and loose model installed) |

Group 1 was checked against each reference at 60 px. The bottles now show an amber or pale yellow fill line. The painkillers show a bent arm with a tapered wrist, curled fingers and three red pain arcs above a caplet and two scored tablets. The bandage roll faces left with two plasters in front. The Thermoset Plastics icon groups the helmet, rotary phone and terminal housing together. The front flange was removed to let the remaining objects fill the square. All five retain the labelled crates and containers checked in Godot.

The [G1 cart source](../../art_source/motorised_cart/motorised_cart_g1.blend) was recovered from the `mine-module-pr-series` checkout. The cart and lorry use the playable scenes when parked. The motorised cart icon follows the recovered chassis. Four crates fit inside the cargo trunk at full load.

The [approved concept sheet](../../art_source/goods_icons/ai/mushrooms_and_broken_tools.png) shows Mushrooms on the left and Broken Tools on the right. The [mushroom scene](../../tools/goods_icons/goods/foraging.py) pairs a chestnut cap with a smaller tilted golden cap and visible gills. The [tool scene](../../tools/goods_icons/goods/workstock.py) keeps the snapped claw hammer from the concept and replaces the spanner with a bent flat-head screwdriver with a red grip. The screwdriver runs alongside the handle in the icon. At 60 px the closest wooden splinters are about 8.3 px apart, up from 5.6 px in the crossed layout. Loose cargo keeps the crossed arrangement. All four revisions have 1.5–2 px margins at 60 px.

Pig Iron shares G1 with Cast Iron. The foundry still holds 2,100 kg of G1 iron before salvage. Its freight uses three tapered, weathered ingots on a timber skid. Sponge Iron has no active recipe yet. Keep it as feedstock for the [planned hydrogen reduction route](../design/goods-recipes-catalogue.md#iron--three-competing-recipes).

## Fish, Cooked Meat and Hides

The final three [mockups and Blender revisions](reviews/river-fish-cooked-meat-hides.md) were compared at large size and 60 px. Fish and Cooked Meat use the revised labels on crates and lorry containers. Hides use a flatter version of the layered pelts for loose cargo. All three were checked on the ground and at 25%, 50%, 75% and 100% capacity on both vehicles.

## Catalyst review

All nine [Blender scenes](../../tools/goods_icons/goods/process_supplies.py) share a flat navy delta and arrow. The emblem is slightly taller than the [mockups](../../art_source/goods_icons/ai) to keep each margin under 2 px at 60 px. Each specimen was checked against its illustration at large size and at 60 px.

| Catalyst | Distinguishing detail |
|---|---|
| Co-Mo | Teal and graphite trilobes with continuous cut faces |
| Fischer–Tropsch | Pale and blue-grey bars side by side over a wide copper-coloured base |
| Iron | One dark ingot above two, with warm highlights along the rims |
| Platinum | Three thin stacked plates over two splayed blanks |
| Vanadium | Five staggered cubes with mottled ochre tops and blue-grey sides |
| Ziegler–Natta | Domed yellow tank in a blue frame, formula plate and sample beaker |
| Alumina | Six pale pellets with cool shadows, a smaller pile than the illustration |
| Cu-Zn | Smooth copper and zinc plates with the right edge visible |
| Zeolite | Fine amber granules visible through the side of the dish |

The eight dry catalysts retain labelled ground crates, pickup crates and lorry containers. Ziegler–Natta keeps its separate framed tank model on the ground and on open vehicle beds. Ground and vehicle captures were reviewed in Godot at 25%, 50%, 75% and full truck capacity.

## Thermoplastics through Drill

All five icons were compared with their saved illustrations at large size and 60 px. The inventory margins range from 1.5 to 2 px.

| Good | Changes from the previous render |
|---|---|
| Thermoplastics | Ribbed bottle, hollow pipe with a shaded bore and loose blue pellets in varied orientations |
| Field Supplies | Bowed canvas satchel, rolled gauze, folded cloth, open-ended spanner and a leather strap with a brass buckle |
| Munitions | Olive tin with a paired gold stencil and three brass rounds in front |
| Optics | Coated convex lens and a curved microscope stand with two objectives and a side focus wheel |
| Drill | A single gold stepped cone bit with twin flutes and a steel hex shank replaces the three-roller bit. |

All five use labelled crates on the ground and in pickups, and labelled containers on lorries. Drills follow the standard boxed payload limits of 60 on a pickup and 1,000 on a lorry. Ground and vehicle views were checked in Godot, including all four fill levels.

## Robots and vehicles

The five [illustrations](../../art_source/goods_icons/ai) were checked against the Blender renders at large size and 60 px. The [robots](../../tools/goods_icons/goods/equipment.py) have 1.5–1.9 px margins. The [vehicle icons](../../tools/goods_icons/goods/fleet.py) retain the wide compositions from the illustrations. This leaves more vertical space than the standard 2 px target, about 13 px for Agricultural Equipment, 17 px for Military Vehicles and 16 px for Pickup Truck.

| Good | Comparison and in-game check |
|---|---|
| Industrial Robots | The orange arm has covered joints, a flanged base and an open fork. Three units fit in a pickup and 38 in a lorry. |
| Agri-Forestry Robots | The olive chassis carries a camera and a yellow picker holding a red apple. One fits in a pickup and 12 in a lorry. |
| Agricultural Equipment | The icon pairs the tractor with a yellow hopper. The world model is the tractor alone. |
| Military Vehicles | The tracked silhouette sits behind a utility truck carrying a canvas load. The world model is the truck alone. |
| Pickup Truck | The icon keeps the illustration’s double cab and open bed with the playable pickup’s metallic blue paint. The regular and destroyed models are unchanged. |

Both robots were checked at all four load levels. The other three goods were checked from three angles as standalone vehicles.

## Aircraft, ship and car

The [vehicle builders](../../tools/goods_icons/goods/fleet.py) supply the inventory and parked models. All three fit the width of the icon with 1.52 px of space on each side at 60 px. Their wide silhouettes exceed the standard vertical margin target. The [freight test](../../tests/freight_crate_test.gd) checks scale, ground contact and exclusion from truck loads.

| Reference | Comparison at 60 px and in Godot |
|---|---|
| [Flying Vehicles](../../art_source/goods_icons/ai/flying_vehicles.png) | The cream wing clears the dark cabin. The red cowling, stripe, landing struts and cream spinner follow the illustration. The 10.1 m span model rests on its main wheels and tailwheel. |
| [Ship](../../art_source/goods_icons/ai/ship.png) | The bow points left and the view is directly broadside. Three separated container bays sit above the navy hull and red waterline. The 62 m model adds ribbed boxes, bridge glazing, mooring posts and a striped funnel. |
| [Car](../../art_source/goods_icons/ai/car.png) | Rounded roof shoulders, wider reflections, quarter windows and a curved front bumper bring the red saloon closer to the reference. The icon is slightly taller than the 4.42 m parked model. |

## Industrial wheelbarrow and berries

The [approved illustrations](reviews/wheelbarrow-and-berries.md) were compared with the Blender renders at large size and 60 px. The wheelbarrow has 1.76 px horizontal and 1.52 px vertical margins. Berries has 1.52 px on all four sides.

- The [wheelbarrow](../../tools/goods_icons/goods/fleet.py) has an open galvanised tub, a rolled rim, twin black grips, a red tubular frame and one treaded tyre. The inventory pose raises the handles for clarity. The parked and pushed versions share [one model](../../assets/goods/props/loose_wheelbarrow.glb) with separate axle and leg pivots. The in-game capture shows a settler at the grips with six units of wood.
- The [berry icon](../../tools/goods_icons/goods/foraging.py) groups a seeded strawberry, a raspberry with individual lobes and a blueberry with a five-pointed calyx. The mockup’s three fruits remain one inventory good. Ground crates, pickup crates and lorry containers use the same label. Both vehicles were checked at four load levels.

## Blender coverage

The [Blender kit](../../art_source/goods_icons/kit) contains a 2048 px export and icon metrics for all 270 active goods. The [hardware builder](../../tools/goods_icons/goods/hardware.py) uses the [loose models](../../art_source/goods_icons/kit/loose) to compose separate inventory views for Fastener, Frame, Insulator, Moving Parts, Sheet, Tool, Vessel and Wire. The ground models, load layouts and transport rules are unchanged.

The eight icons were compared with the saved mockups and checked at 60 px. Fastener retains the later crosshead screw revision. Moving Parts uses a darker impeller recess, Vessel has a two-tone steel shell and Wire shows seven distinct strands.

## Rifle and camp goods

The builder reviewed the six icons against the artwork below, checked each at 60 px and captured the ground models in Godot. The icon and cargo sources share geometry where noted.

| Good | Reference and decision |
|---|---|
| Ranged Weapons | The approved rifle sets the angle, stock shape and blued scope. The [builder](../../tools/goods_icons/goods/workstock.py) also exports the loose model. Equipped characters carry it diagonally on their back. |
| Metal Scrap | The original spanner, bent bar and copper wires retain their fitted camera and corrosion masks from [Metal Scrap](../../art_source/goods_icons/kit/metal_scrap/metal_scrap.blend). |
| Broken Glass | The [source pile](../../art_source/goods_icons/kit/loose/broken_glass.blend) sets the shard layout. Only the icon copy gets closed facets and outlines grouped by fragment. |
| Small Containers | The [bottle and tub concept](../../art_source/goods_icons/ai/small_containers.png) sets the camera and framing of the loose meshes. The red lid partly overlaps the teal bottle. |
| Leather | The [hide concept](../../art_source/goods_icons/ai/leather.png) sets the scalloped outline and long folds. The cargo remains a stack of skins. |
| Medicine | The previous installed icon supplies the amber bottle, two capsules and scored tablet. The new icon is also the shipping label. |

The [camp builders](../../tools/goods_icons/goods/camp.py) use the normal render and export scripts. The installed inventory and combat render tests passed. The latter checks that switching to a melee weapon removes the rifle.

## Icons outside the catalogue

The following 20 PNGs have no separate good ID. One is active grade artwork.

| Icon stems | Disposition |
|---|---|
| blunt_weapons, weapons, plastic | Merged into Melee Weapons and Salvaged Plastic. The current heap is `loose_salvaged_plastic.glb`. |
| basic_tools, beeswax, car_engine, concrete, dairy_products, frozen_raw_food, fuels, iron_parts, parts, pig_iron, steel_parts, wild_game | Retired goods. The [old-save importer](../../scripts/data/goods_migration.gd) needs their ID strings, which work independently of the PNGs. |
| broken_car, broken_electronics, e_waste, mixed_scrap | Spare artwork checked explicitly by the [installed icon test](../../tests/goods_icons_installed_render_test.gd). No current catalogue or gameplay icon lookup found. Update the test if archiving these. |
| stale_diesel | Used on G1 diesel tank placards. G1 cargo uses `loose_stale_diesel.glb`. G2 uses the clean icon and can. |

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
