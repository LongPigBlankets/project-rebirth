# Goods icons and props: the 3D pipeline

This records how a good gets its inventory icon and its in-world prop from one 3D build, the
standard every such good shares, and the decisions taken on the first good built this way, Coal Gas
(30 November 2026).

![Coal gas icon beside the AI icons it was built from](asset-workflow/reviews/goods-icons-2026-11-29/coal-gas-icon-proof.png)

## Why

The AI-generated goods icons look good one at a time but drift as a set. A review of all of them on
29 November found four rendering styles (thick navy ink print, flat cel shading, airbrushed metal,
thin-line illustration) that mostly follow category lines, with no shared palette, line weight or
camera ([the same detail in four of them](asset-workflow/reviews/goods-icons-2026-11-29/rendering-detail-comparison.png)).
Building goods in 3D and rendering them through one fixed standard makes the set consistent
by construction. The same build also gives the small 3D model the game needs when goods sit on a
truck, in a warehouse or on the ground.

The AI icons remain the design reference: a good is modelled on its AI icon (shape, lighting,
marks), then rendered by the standard.

## Where things are

| Path | What |
| --- | --- |
| `tools/goods_icons/rebirth_standard.py` | The standard: camera views, light, canvas, line weights, ink, palette, reflections, stipple, style |
| `tools/goods_icons/parts/rebirth_parts.py` | Rig, materials and shared shapes (the gas bottle, its collar, printed marks) |
| `tools/goods_icons/parts/chemical_containers.py` | Shared shapes for chemicals: tube rack, sample bottle, beaker, plastic canister, steel drum, ISO frame tank |
| `tools/goods_icons/parts/tall_cylinders.py` | The tall gas cylinder, and the table of goods in it (`goods/tall_cylinders.py` builds them) |
| `tools/goods_icons/parts/metal_stock.py` | The alloys: metal stock, the rainbow sheen and the purpose symbols (`goods/alloys.py` builds them) |
| `tools/goods_icons/parts/ingots.py` | The plain metals: ingots, slabs and bars, and Lead's and Aluminium's other pieces (`goods/metals.py` builds them) |
| `tools/goods_icons/parts/silverware.py`, `gold_watch.py` | Silver's spoon and necklace, and Gold's watch |
| `tools/goods_icons/parts/rocks.py`, `scrap.py`, `metal_pieces.py`, `carbide.py`, `crucible.py`, `trace_rock.py` | The other metals so far: traced rocks and Slag, Alloy Scrap, Molybdenum, Tantalum and Cobalt, Calcium Carbide with its lamp, Platinum Group Metals' crucible, and Lithium's billets |
| `tools/goods_icons/parts/jerrycan.py` | The jerry can (Diesel); `parts/safety_can.py`, the safety can (Kerosene); `parts/tin_can.py`, the tin (Solvent); `parts/tar_bucket.py`, the bucket (Tar); `parts/saucepan.py`, the saucepan (Vacuum Residue); `parts/drain_pan.py`, the drain pan (Oil Waste); `parts/oil_can.py`, the pump oiler (Lubricant); `parts/milk_bottle.py`, the milk bottle and tumbler (Milk); `parts/vinegar_bottles.py`, the shared labelled glass bottle (`rb_label_bottle`) and the two vinegar bottles (Vinegar), with their label prints traced into `parts/prints_vinegar.json`; `parts/oil_bottle.py`, the bottle of vegetable oil (Vegetable Oil), its sunflower in `parts/prints_vegetable_oil.json`; `parts/soda.py`, the two soda bottles and the drinks can (Carbonated Beverage); `parts/beer.py`, the green can and the mug of beer (Beer); `parts/wine.py`, the wine bottle and the glass of red (Wine); `parts/droplets.py`, the three droplets (Water), their glints traced into `parts/prints_water.json`; `parts/water_bottle.py`, the water-cooler bottle (Bottled Water); `parts/wash_bottle.py`, the laboratory wash bottle (Ultrapure Water); `parts/radiator.py`, the column radiator (Hot Water), its heat line traced into `parts/prints_hot_water.json`; `goods/liquids.py` builds the liquids |
| `tools/goods_icons/parts/symbol_flame.json` | The flame mark, traced from the AI coal gas icon |
| `tools/goods_icons/goods/` | Builders: `bottled_gases.py` (every good in the shared bottle), `olefins.py`, `glassware.py` (racks, sample bottles and beakers), `chemical_containers.py` (canisters, drums, Methane) |
| `tools/goods_icons/render.py`, `export.py` | Icon: 3D passes, then stipple and ink in 2D |
| `tools/goods_icons/game_export.py` | Prop: light meshes at three levels of detail |
| `tools/goods_icons/loads.py` | How each shape is loaded on the pickup, with a check that nothing overlaps or stands on a wheel arch |
| `tools/goods_icons/preview_loads.py` | Proportion check: the prop loaded on the pickup |
| `tools/goods_icons/tools/` | `trace_symbol.py` (trace a mark from a 2D icon), `draw_corrosive_symbol.py` (the GHS05 symbol), `collect_ai_icons.py` (bring the AI set into the repo) |
| `tools/goods_icons/kit/` | The Carbon and Capital goods-icon kit, copied unchanged except one line (ink colour is read from the render contract) |
| `assets/goods/<good>.png` | The 512 px icon |
| `assets/goods/props/<good>_lod{0,1,2}.glb` | The prop (the bottled gases; Olefins has none) |
| `art_source/goods_icons/kit/<good>/` | 2048 px master in the flat style (Coal Gas also has the stepped one), build metrics |
| `art_source/goods_icons/ai/` | The AI icons, latest version of each, with `manifest.json`, the prompt record and the style references |

The game uses `scripts/good_icons.gd` to load and cache installed icons. Missing icons use
vector silhouettes. In the world, `scripts/cargo_visual.gd` selects the same model for settlers,
dropped piles and vehicle beds. Metal Scrap, Wood, Small Containers, Blunt Weapons, Leather and Plastic
travel loose. Clothing, Medicine, Electrical Components, Battery, the four preserved foods,
Bread, Cooked Food, Cooked Rice, Vegetables and Fruit use the timber freight crate with each good’s icon
printed on the sides and lid by `scripts/freight_crate.gd`. Thread travels in an open box. Lorries use a single shipping container for each of these goods.

The Metal Scrap prop uses the approved v3 spanner, torn bar and copper wires from the
`tripo-studio-mcp-setup-a9c1ff` checkout. The packed scene and palette live in
`art_source/goods_icons/kit/metal_scrap/`. To refresh the game export, run the background
command in `tools/goods_icons/export_metal_scrap.py`. The exporter retains the paint
masks, reduces wire geometry and leaves lighting to the game. Alloy Scrap has a separate bin.

### Loose goods

The exported `assets/goods/props/loose_*.glb` models are ready to use without the source checkout.
To rebuild them, use the command in `tools/goods_icons/export_loose.py`. The original scene files
and builders from `tripo-studio-mcp-setup-a9c1ff` are in `art_source/goods_icons/kit/loose/`. The exporter reads
the packed scenes, the part builders and the existing bottle kit. It removes the camera offsets
used by the icon renderer and gives each movable piece a single lit surface with vertex colours.

| Goods | Source and presentation |
| --- | --- |
| Small Containers (`bottles`) | A faceted blue-green bottle beside an ivory tub with an orange snap lid. The original ID keeps saved inventories and water recipes compatible. |
| Blunt Weapons | A bound club with a steel head crossed with a curved crowbar |
| Leather | Five curled sheets traced from the installed hide silhouette |
| Broken Glass, Plastic, Salvaged Plastic | The glass scene supplies the loose fragments. Both plastics share a lower pile with the colours of the plastic icon and keep separate inventory IDs. |
| Hematite, Sulfur | The matching ore scenes. Other ore names without catalogue entries remain unmapped. |
| Slag | A pickup carrying only slag uses the four existing heap sizes. Smaller loads and mixed cargo use a scaled heap per occupied slot. |
| Wire, Fastener, Frame, Sheet, Moving Parts, Insulator, Vessel, Tool, Piping | Eight saved part builders and the v2 piping builder from the part review |
| Diesel | The stale can for grade 1 and the clean can for higher grades |
| Solvent, Kerosene, Bottled Water, Ultrapure Water, Milk, Vinegar, Vegetable Oil, Carbonated Beverage, Beer, Wine | The existing liquid container builders |

Small Containers export at 70% of the usual cargo size. Settlers hold the upright pair. On the
ground and in vehicles, the bottle and tub turn independently and some bottles rest on their
sides. Each slot holds two pairs and keeps its arrangement when more cargo arrives.
A single dropped unit shows one pair.

Leather sheets measure about 72 × 68 cm unfolded, twice their original area at the same
thickness. Trucks carry stacks one across in a pickup and three across in a lorry.
Mixed loads in carts and wheelbarrows show folded hides to leave room for other goods.

The editable scenes for Small Containers and Blunt Weapons are `small_containers.blend` and
`blunt_weapons.blend` in the loose kit. The first command regenerates both sources,
overwriting manual edits. Run only the second command to export edits made in Blender.

```sh
blender -b --factory-startup --python-exit-code 1 --python tools/goods_icons/build_camp_props.py
blender -b --factory-startup --python-exit-code 1 --python tools/goods_icons/export_loose.py -- bottles blunt_weapons
```

The 61 metre-scale cargo exports registered in `scripts/goods_loads.gd` retain the pickup
layouts from `tools/goods_icons/loads.py`. Each quarter fills the appropriate rows, or
changes the mesh for Alloy Scrap, Amine and Aromatics. Cylinder valves turn diagonally
to clear the pickup rails. Lorries use the full-size models in rows sized to the deck.
Handheld loads, piles, carts and wheelbarrows use smaller versions of the same models.
Air Gas follows the catalogue grades, with neon, krypton and xenon sharing grade 3.

The 16 restored Blender icons include twelve from `festive-swartz-0a66da` (Alkali,
Cleaning Products, Explosive, Fertiliser, Flux, Industrial Salt, Lime, Limestone, Lithium Salt,
Mineral Salts, Pigment and Toiletries) and four from `tripo-studio-mcp-setup-a9c1ff`
(Hematite, Meat, Piping v2 and Sulfur). The 2048 px masters and render metrics are
stored alongside the other goods in the kit.

### Electrical goods

The eight electrical goods use the approved illustrations in `art_source/goods_icons/ai/`.
The builders in `tools/goods_icons/goods/electrical.py` supply both the icons and the loose
models. The editable Blender scenes, 2048 px masters and metrics live in
`art_source/goods_icons/kit/<good>/`.

The `ELECTRICAL` table in `export_loose.py` sets the longest horizontal dimension in
metres before scattering. Each processor is roughly 7–8 cm across. The pair occupies
14.5 cm in its handheld pose. A board is 26.5 cm long, a motor is 74 cm long and
the desktop set spans 70 cm. The motor uses deep green fins and solid steel-grey end plates.
The motors run lengthwise in both beds, perpendicular to the larger teal compressor.
The exporter preserves the electrical midtones, limits
the brightest enamel and uses a lighter green solder mask for daylight and shadow.

`scripts/electrical_loads.gd` places the individual pieces by their rotated bounds.
The vehicle ID or ground cell seeds the arrangement. A fuller load adds pieces in
new spaces without moving the earlier ones. The four fill steps represent the share
of capacity in use, so the number of visible pieces depends on the size of the good.
Transformers keep their original 1.65 × 0.982 m footprint. One fits lengthwise
in a pickup. The 11.64 m lorry deck holds two across in seven rows, with 8 mm
between rows. The two columns stay centred 0.56 m either side of the
trailer centreline at every detail level.
Electrical components and batteries use the
shared closed timber crate and its printed posters at all three detail levels.
Each board is a separate instance with small offsets between layers.
A pickup holds 120 circuit boards in four rows of three stacks, ten boards high.
A lorry holds 2,000 boards in twenty rows of five stacks, twenty boards high.
Hands and small vehicles scale down eligible bulky items to fit.
Keep each movable piece's base at its pivot and check clearance against the
pickup wheel arches when changing dimensions.

To rebuild the batch from the repository root, choose an output folder for the icons.
The last command updates the game models in `assets/goods/props/`.

```sh
out="$(mktemp -d)"
set -- electrical_components printed_circuit_board transformer battery chips computers motor lighting
for good in "$@"; do
    blender -b --factory-startup --python-exit-code 1 --python tools/goods_icons/render.py -- "$out" "$good"
    python3 tools/goods_icons/export.py "$out/${good}_raw.png" "$out/$good.png"
done
blender -b --factory-startup --python-exit-code 1 --python tools/goods_icons/export_loose.py -- "$@"
```

Install each 512 px PNG in `assets/goods/`. Copy the scene, `_super.png` and `_metrics.json`
to the kit folder as `<good>.blend`, `<good>_2048.png` and `<good>_icon_metrics.json`.
Run `godot --headless --import`, then run the freight crate and installed icon tests.

### Textiles and boxed lorry loads

The Blender builders live in `tools/goods_icons/goods/textiles.py`. Rebuild all four icons
using the electrical steps above with `set -- clothing fabric thread wool`. Omit clothing
from the loose export command because it uses the shared closed freight crate. Thread
has a dedicated open box and spool. The first spool in the GLB sets the position and
spacing of a 3 × 2 arrangement. Partial boxes show the number of spools loaded.

| Good | Packing assumption | Pickup | Lorry |
| --- | --- | --- | --- |
| Clothing | 6 sets per crate | 10 crates | 1,000 sets |
| Fabric | 10 kg per 1.04 m bolt | 6 bolts | 77 bolts |
| Thread | 6 spools of 1 kg per box | 10 boxes | 1,000 kg |
| Wool | 1 kg per 24.5 cm yarn ball | 44 balls | 2,000 balls |

The pickup uses rows of 3, 2, 2 and 3 boxes to clear the wheel arches.
The lorry holds seven bolts across in eleven rows. Each ball of wool costs 0.5 transport weight units.
The pickup holds one layer. The lorry holds four staggered layers below its rails,
reaching the 1,000-unit weight limit at 2,000 balls. `scripts/textile_loads.gd`
varies rotation, position and top-layer height with a fixed seed. Loading and
unloading change how many balls are visible in one MultiMesh per truck.
Inventory and salvage quantities retain their catalogue units.

The lorry displays one 11.48 m corrugated shipping container for any nonempty load of a
good in `CargoVisual.BOXED`. Its payload limit stays at 1,000 weight units. A shared
poster on the roof and each long side identifies the contents. Other pallets and loose
goods keep their individual layouts. Rebuild the container with
`blender -b --factory-startup --python tools/blender/freight_container.py -- OUTPUT_DIR`.
Install the scene under `art_source/goods_icons/kit/loose/` and the GLB in
`assets/goods/props/`, then run the headless import and freight tests above.

Loose lorry loads use 0.88 m steel drop sides and a tailgate from the first unit.
The gates come off for empty beds, containers, pallets, bins, tanks and heavy machinery.
They leave the full deck clear and do not change payload limits.
Rebuild with `blender -b --factory-startup --python tools/blender/lorry_sides.py -- art_source/goods_icons/kit/loose`.
Move `lorry_sides.glb` into `assets/vehicles/trailer_trucks/` beside the flatbed
albedo it references, then import and test as above.

### Flour, grains, rice and sugar

Rebuild with the electrical render and loose export steps above using
`set -- flour grains rice sugar`. The builders are in `tools/goods_icons/goods/staples.py`.
Keep the shared `burlap.png` beside both sack GLBs. The flour sack has a blue wheat
stamp. The flatter sugar sack has three white cubes on a red patch.

`scripts/staple_loads.gd` uses 10 kg sacks. Each partial sack occupies a full slot.
A pickup fits rows of 5, 3, 3 and 5 lengthwise sacks around the wheel arches.
The lorry takes 36 rows of five crosswise sacks. The table shows the layouts
checked against all three truck detail levels, including the lorry gates.

| Good | Full-size sack | Pickup fit | Lorry fit |
| --- | --- | --- | --- |
| Flour | 47 × 31 × 15 cm | 3 layers of 16 | 5 layers of 180 |
| Sugar | 47 × 31 × 11.5 cm | 4 layers of 16 | 7 layers of 180 |

Each loose grain or rice model represents 8 kg in a 44 cm wide heap.
The volume of one centred heap tracks the load in kilograms. On trucks it
spreads 1.5 times as far lengthwise with a corresponding reduction in height.
The grain and rice heaps reach the pickup wheel arches above 116 and 115 kg
respectively. Both reach the lorry sides above 1,377 kg. These figures apply
to one heap of the authored shape. Ground displays stop growing at 60 kg.

All four goods retain a transport weight of one per kg. The pickup reaches its
payload at 60 kg and the lorry at 1,000 kg, equivalent to 6 and 100 sacks.
Sacks load in pairs starting at the cab on pickups and near the centre on lorries.

### Preserved and prepared foods

`tools/goods_icons/goods/preserves.py` builds the peach and jam jars, pickles and cabbage,
cured meat platter and open sardine tin. Use the icon render and export commands above with
`set -- preserved_fruit preserved_vegetables preserved_meat preserved_fish`.
For the scored loaf, pasta with soup and skewers, and steaming rice bowl, use
`set -- bread cooked_food cooked_rice`. Their builders are in
`tools/goods_icons/goods/prepared_food.py`.

Install the icons, masters, metrics and Blender scenes. Skip the loose model export.
Each food uses the shared printed crate in hands, on the ground and on pickups.
A pickup shows two, four, six or eight crates as the payload grows. A lorry uses
one labelled container from the first unit to the full 1,000-unit load.

### Garden harvests

Use the icon render and export steps with `set -- vegetables fruit starch_roots`.
`tools/goods_icons/goods/produce.py` models the three reference posters in
`art_source/goods_icons/ai/`. The kit directories contain the editable scenes,
2048 px masters and mesh checks. Vegetables and Fruit share the printed crate and
long shipping container. Starch Roots use loose potatoes and red sweet potatoes
like those grown in the garden.

Rebuild the root piles with
`./tools/asset-build starch_roots_freight --output .asset-image/builds/roots-review --execute`
in a fresh directory. Use `dirt_freight` for soil. Each produces an editable
scene, one small pile and four pickup and four hopper fills. The root pile uses
rounder tubers at hand scale. Dirt uses a continuous surface with colour
variation and small grains. The vehicle mounds represent payload fractions.

The installed goods render test captures Vegetables and Starch Roots in
`harvest-vegetables.png`, then Dirt and Fruit in `harvest-dirt.png`.

### Wood, solid biofuel and residues

The existing Wood good uses three bark-on logs with end grain. Its portable mesh
comes from the icon builder in `tools/goods_icons/goods/biomass.py`. Ground piles
stack a third bundle across two others. Vehicles keep the logs lengthwise, varying
their cuts within the existing cargo slots. Sawn Lumber uses its own plank model.

The Solid Biofuel icon and portable mesh show three pressed slabs with wood
chips, straw and leaf fragments. The four vehicle meshes per truck show stacks
on timber bearers with tie-downs. Pickups add a layer of 15 slabs at each
quarter. Lorries add two 125-slab bundles at a time on the flatbed. A full
bundle is five slabs wide, five deep and five high.

Agricultural Waste, Forestry Waste, Lignin and Perished Food use loose pickup
loads and open lorry hoppers. Perished Food mixes bruised tomatoes, mouldy
bread and blackened bananas. Biowaste uses a pail for hand loads, ground
piles and small carts, labelled crates for pickups and one labelled lorry
container. Its portable model and both waste icons come from `goods/waste.py`
in the icon kit.

```sh
out="$(mktemp -d)"
set -- solid_biofuel agricultural_waste forestry_waste lignin perished_food
for good in wood biowaste "$@"; do
    blender -b --factory-startup --python-exit-code 1 --python tools/goods_icons/render.py -- "$out" "$good"
    python3 tools/goods_icons/export.py "$out/${good}_raw.png" "$out/$good.png"
done
blender -b --factory-startup --python-exit-code 1 --python tools/goods_icons/export_loose.py -- wood biowaste
for good in "$@"; do
    ./tools/asset-build "${good}_freight" --output ".asset-image/builds/${good}-freight" --execute
done
```

Install the icons as above. Copy bulk GLBs to `assets/goods/props/` and the freight
scenes to `art_source/goods_icons/kit/loose/`. Run the headless Godot import,
then `tests/freight_crate_test.gd` and `tests/goods_icons_installed_render_test.gd`.

### Cement and rebar

The existing posters in `art_source/goods_icons/ai/` guide the sack, powder spill
and ribbed bar shapes. Run the icon steps with `set -- cement rebar`.
The editable scenes, masters and metrics live in their kit directories.
Regenerate the four cargo models from `goods/construction.py` with
`blender -b --factory-startup --python-exit-code 1 --python tools/goods_icons/export_loose.py -- cement rebar rebar_pickup rebar_lorry`.

| Good | Ground and hand | Full pickup | Full lorry |
| --- | --- | --- | --- |
| Cement | Sealed kraft sack with red bands and a masonry stamp | Six 10 kg sacks | 100 sacks in two layers |
| Rebar | 0.47 m offcuts, switching to 1.9 m stock above 2 kg on the ground | Four 1.9 m bundles | Ten 9.5 m bundles |

Each partial pack takes a full slot. Bundle counts visualise the existing
payload limits. The game does not track individual steel lengths or change
inventory during a transfer. The pickup bundles fit between the wheel arches.
The lorry carries the banded stock on timber bearers on the open deck.

In the installed render test, `construction-cement.png` and
`construction-rebar.png` are named for the pickup cargo. Review both
vehicles in daylight. The ribs are staggered across bars and the paper
is darker than the icon to keep the print visible in direct sun.

### Concrete blocks and roof tiles

Use the icon steps with `set -- concrete_block roof_tiles`. Rebuild the cargo
from `goods/masonry.py` with
`blender -b --factory-startup --python-exit-code 1 --python tools/goods_icons/export_loose.py -- concrete_block masonry_pallet roof_tiles roof_shingles roof_slate`.

The three-block ground pile matches the icon, with the third block spanning
the lower pair. Each block has two open cores. The roof icon uses twelve
interlocking clay tiles in three courses over a half-round gutter. The G2
cargo model uses the same double wave profile, with two stacks of four tiles
held together by steel bands. G1 retains the timber shingles and G3 and G4
share the previous grey bundle. The gutter appears only in the icon.

| Good | Display unit | Full pickup | Full lorry |
| --- | --- | --- | --- |
| Concrete block | 15 kg per 390 × 190 × 190 mm block | 4 blocks | 67 blocks on 3 pallets |
| Roof tiles | 10 kg per banded bundle | 6 bundles | 100 bundles on 5 pallets |

Round up the last partial display unit. The 60 kg and 1,000 kg payloads
and inventory totals are unchanged. Mixed roof grades share the visible
bundles proportionally, showing each material when enough bundles fit.
Ground stacks stop at one pallet's worth of material. In the render test,
`construction-concrete_block.png` shows a pickup of blocks and a lorry of
clay tiles. `construction-roof_tiles.png` and `construction-roof_tiles@2.png`
show timber shingles and clay bundles respectively on the pickup.

### Window frames and sawn lumber

Run the icon steps with `set -- window_frame sawn_lumber`. The editable
scenes are in the corresponding kit directories. Rebuild the cargo from
`goods/joinery.py` with
`blender -b --factory-startup --python-exit-code 1 --python tools/goods_icons/export_loose.py -- window_frame window_rack sawn_lumber lumber_plank`.

The window icon shows a mitred corner with open extrusion chambers,
drainage slots and a lock recess. All grades share a 1.20 × 1.10 m
unglazed frame. A single dropped frame lies flat. A ground pile shows up to
eight frames on a steel rack, four against each inclined face. The pickup
fits one 0.96 × 1.36 m rack. The lorry fits two racks across and eight rows
along the deck. The deck limits are 8 and 128 pieces respectively. Existing
saves keep any excess inventory until unloaded.

The lumber icon uses three staggered sample cuts. A ground pile shows a
banded bundle per 10 kg, up to three layers of six. The hand and small-cart
models use compact scaling.

Trucks display individual 1.90 m planks. A full pickup shows 6 across and
7 high between the wheel arches. The lorry carries five stacks, each 14
across and 25 high. These are visual counts. Inventory still uses kilograms
and the payload limits remain 60 kg and 1,000 kg. Stacks fill from the
centre of the trailer outwards. Two bearers support each stack, and two
straps follow its top course down to the deck. Each stack shares a plank
mesh and batches the fittings separately.

Review `construction-window_frame.png` and `construction-sawn_lumber.png`
from the installed render test. The filename identifies the pickup load.

### Insulation, glazing, hardware, copper plates, sand and gypsum

Use the icon steps with
`set -- insulation window_glazing window_hardware copper_plates sand gypsum`.
The builders are in `tools/goods_icons/goods/building_supplies.py`.
Only three need new loose exports. Run
`blender -b --factory-startup --python-exit-code 1 --python tools/goods_icons/export_loose.py -- insulation window_glazing copper_plates`.

| Good | Display unit | Full pickup | Full lorry |
| --- | --- | --- | --- |
| Insulation | 5 kg banded pack with foam facings | 12 packs, 2 by 2 by 3 high | 200 packs on 20 pallets, two abreast |
| Window glazing | 1.04 m pane with corner protectors | 8 panes on one rack | 128 panes on 16 racks |
| Window hardware | Labelled crate or container | 8 crates | 1 shipping container at any fill |
| Copper plates | 5 plates per banded pack | 12 packs | 200 packs on 9 pallets |
| Sand and gypsum | Existing loose heap | Filled bed | Open hopper |

Round up partial packs for display only. Glazing uses the same physical
rack limits as frames. One pane on the ground lies flat, and multiple panes
stand on the rack. Frame and glazing loads stay separate. All grades of
each new good share their respective art. Sand and gypsum have new icons
and retain their existing heap models.

The installed render test captures both vehicles under
`construction-insulation.png`, `construction-window_glazing.png`,
`construction-window_hardware.png` and `construction-copper_plates.png`.

### Industrial machinery

Use the electrical rebuild steps above with `set -- compressor engine hydraulic_equipment`.
The kit in `tools/goods_icons/goods/machinery.py` shares castings between icon and cargo.
Only the icon includes the hand bellows. For transport the hydraulic ram sits on stands
beside the pump with enough clearance for the pickup wheel arches.

The compressor and engine follow the ruined machine shop's scale. The hydraulic set
uses an assumed 1.20 m overall length. Dimensions below are the exported models before
rotation, measured in metres. Ground units and truck cargo retain this scale.

| Good | Width × depth × height | Pickup | Lorry |
| --- | --- | --- | --- |
| Motor | 0.469 × 0.740 × 0.536 | 2 × 3 | 5 × 17 |
| Compressor | 1.162 × 0.718 × 0.976 | 2 | 2 × 16 |
| Engine | 1.120 × 0.958 × 1.028 | 2 | 2 × 12 |
| Hydraulic equipment | 0.699 × 1.200 × 0.402 | 3 transverse | 2 × 16 transverse |

`scripts/machinery_loads.gd` defines the single-layer slots used for both bed limits and
rendering. Motor shafts are 75 mm wide. Facing rows offset the shafts by 90 mm on the
pickup and 84 mm on the lorry so the shafts can overlap lengthwise while remaining clear.
Each machine occupies one slot across all grades. Older loads keep any excess
in inventory until unloaded. Handheld and small cart models use the compact representation.
Run `godot --headless --script res://tests/freight_crate_test.gd` to check dimensions,
deck edges, spacing, counts and unloading after changing an export or layout.

### Cargo capacity

Standard loose loads fill pickups (2 × 4), flatbed lorries (4 × 22) and carts (2 × 2) from the cab back.
Capacity is measured in weight units. Each good has a positive `weight` per
inventory unit, defaulting to 1 in the goods schema. Circuit boards weigh 0.5 each and
transformers weigh 50 each. Motors, hydraulic equipment and compressors weigh 10 per unit.
Engines weigh 20.
A pickup has 60 weight units of capacity and can carry one transformer. A lorry
has 1,000 and runs out of deck space at 14 transformers (700 weight units).
Both accept one good per load across grades. Motorised
carts hold 20 weight units, wheelbarrows hold 6 and settlers hold 2. Inventory,
salvage and repair bills still count items. Existing overweight vehicles can unload
their cargo and cannot add to it while overweight.
For standard loads the visible share rounds to the nearest quarter of the live cargo capacity, with a minimum of one
quarter for a nonempty supported load. Grades share a model except for Diesel and Air Gas. The display leaves item counts and
vehicle capacities unchanged.

### Starting goods artwork

| Game good | Existing artwork |
| --- | --- |
| Metal Scrap (`scrap`) | `assets/goods/scrap.png` |
| Small Containers (`bottles`) | `art_source/goods_icons/ai/small_containers.png` |
| Blunt Weapons | `art_source/goods_icons/ai/melee_weapons.png` |
| Leather | `art_source/goods_icons/ai/leather.png` |
| Plastic | `art_source/goods_icons/ai/salvaged_plastic.png` |
| Medicine | `art_source/goods_icons/ai/antibiotics.png` |

The five source illustrations are copied unchanged to `assets/goods/<good>.png` under their starting
goods IDs. Shared artwork does not merge inventories, recipes or grades.

## Running it

From the repository root, with Blender 5.2 and Python 3 with Pillow, NumPy and SciPy:

```sh
blender -b --factory-startup --python-exit-code 1 --python tools/goods_icons/render.py -- <out> coal_gas
python3 tools/goods_icons/export.py <out>/coal_gas_raw.png <out>/coal_gas.png
blender -b --factory-startup --python-exit-code 1 --python tools/goods_icons/game_export.py -- <out> coal_gas
blender -b --factory-startup --python tools/goods_icons/preview_loads.py -- <out> <pickup_regular.glb> <previews> coal_gas=bottle
```

`export.py` writes `coal_gas.png` (512 px, the game file) and `coal_gas_super.png` (2048 px, the one
to look at when judging linework). `RB_STYLE=stepped` in the environment switches style. An icon
takes about 8 seconds.

## The standard

Every value below is in `rebirth_standard.py` and applies to every good. Builders do not tune them.

- **Fill the frame** (owner, 1 December; tightened 4 December). An icon comes within 2 px of all four edges
  of its frame at 60 × 60 px, and within 5 px at 110 × 110 px (`RB_FILL`); it was 5 px at 60 until 4
  December. The padding (`RB_MARGIN` 0.025) takes 1.5 px at 60, so a composition has to be nearly square
  (within about 1.5%). The owner also said not to stretch icons, and then that rearranging is fine. So fill the frame by
  moving or turning whole objects, resizing them evenly, or turning the view. **Never stretch or reshape
  an object.** The icon's own proportions may differ from its 2D icon's. `export.py` prints the gaps and
  says when one is too big. The 13 metals built in December were rebuilt to the 2 px rule and saved (sheet:
  `frame-2px-sheet.png`); they needed no rearranging. The 44 icons approved before the first rule all miss it on at least one pair of
  sides and have not been changed
  ([how far off each one is](asset-workflow/reviews/metals-2026-12-01/fill-approved.png)). Review small sizes in
  exact 60 × 60 px frames: extra space round them makes icons look smaller than they are.
- **Canvas.** 512 × 512 RGBA with 8% padding. The render is 2048 px and the 2D pass works at four
  times the final size and reduces once at the end. The kit draws ink from yes/no masks, so drawing
  it at the final size put pixel steps into every curve
  ([before and after](asset-workflow/reviews/goods-icons-2026-11-29/edge-smoothing-before-after.png)).
- **Camera.** Orthographic, in named views. `front` is head on, 10° above level, for most goods.
  `three_quarter` (35° round, 18° up) is for vehicles and other long objects; it renders but its
  reflections are not tuned yet. Rebirth does not use Carbon and Capital's isometric camera.
- **Light and reflections.** Fixed to the camera, so every view is lit the same way on screen.
  Glossy materials carry reflections of a few bar-shaped lights, each defined as a range of
  directions the surface faces. A bar therefore runs straight down a wall and curves in over a dome
  on any round object. The four bars and the relief line were measured on the AI butane canister.
- **Ink.** One navy, two weights: 4.5 px outer and 2.5 px interior on the 512 canvas. Thinner than
  Carbon and Capital's because Rebirth icons show at about 60 px on dark panels, where a heavy navy
  outline adds nothing.
- **Stipple.** Dots grow from nothing as a surface turns from the light, so they fade in. A second
  set between the first doubles the density in deep shade. Dots are ink on light materials and pale
  on dark ones. The inside of a hollow part is in shadow and carries dots.
- **Palette.** One named ramp per material.
- **Style.** `flat` gives one tone per material with every reflection in the paper cream.
  `stepped` adds a shade tone and a lighter relief tone. The owner leans to flat and wants to compare
  both on a more colourful good before settling; the committed game icon is flat.

## The gas bottle and Coal Gas

`rb_gas_bottle` is the shared squat gas bottle, measured on the AI butane canister: two deep domes
with a short wall between, a raised ring on each seam, a broad foot ring with two slots, a one-piece
collar and a valve with a ridged cap. The other goods that use it are in the next section.

Decisions the owner made while Coal Gas was built, in the order they came:

1. Head on, about 10° up; not the isometric view.
2. Reflective body, reflections in the paper cream; dots that fade in, in two densities.
3. The butane canister's form and its straight bar lighting, not the taller form of the AI coal gas
   icon.
4. Collar built as on a real cylinder: one piece, continuous round the back, a gap at the front,
   tilted outward, its upper part standing out on the outside, with three identical hand holes cut
   through it (two at the sides, one at the back).
5. Collar, rings and foot in dark grey; body and crown in black; valve in light steel; rings raised,
   with relief.
6. Icons are judged at 2048 px; the 512 px file is the game asset.

## The gas containers

![The gas containers in both styles, with their props](asset-workflow/reviews/goods-icons-2026-11-29/gas-containers-proof.png)

Eight goods share the bottle. Their colours and marks are one table, `RB_BOTTLED_GASES` in
`parts/rebirth_parts.py`, which the icon and the prop both read.

| Good | Body | Mark |
| --- | --- | --- |
| Coal Gas | black | cream flame |
| Fuel Gas (grade 1 is LPG: butane and propane) | yellow, with silver rings and a yellow foot | navy flame |
| Acetylene | brown | C₂H₂ |
| Ammonia | green | NH₃ |
| Ethane | blue | C₂H₆ |
| Chlorine | lime | Cl₂ |
| Fluorine | lavender | F₂ |
| Phosgene | orange | COCl₂ |

Every body is one solid colour and every collar is the same dark grey. The rings and foot are dark
grey too, except on Fuel Gas. At 60 px only the body colour and the mark separate the goods: fuels
carry a flame and chemicals a formula on a cream label. The flames run from ring to ring: they are
drawn taller than the gap and cut off level at each ring, so each end meets its ring with a wide edge.

The owner chose these (30 November), including the solid Chlorine and Phosgene bodies, which
replaced a grey body with a coloured shoulder, and the navy Fuel Gas flame, which replaced a white
one with a blue outline. The exact lime and Ethane's blue were proposed and have not been changed.
Coal Gas keeps its cream flame, since navy would not show on black.

Chlorine is in the bottle because it ships as a liquefied gas in steel (100 and 150 lb cylinders and
one-ton containers), not in plastic. Fluorine also ships in metal cylinders, not in the
plastic jug of its AI icon; the owner moved it to the bottle and chose lavender.

**Olefins** is a storage sphere on six short legs (`rb_storage_sphere`), with a girdle, a flanged
outlet and one pipe. Its mark is an R on a single bond to a double bond, drawn as a chemist would:
R is hydrogen in ethylene and methyl in propylene. The owner chose it over C=C, which
`OLEFINS_MARK = 'cc'` still gives. The
sphere is plant-sized, so it has no prop; Olefins travel in bottles (see How gases travel).

Nitrogen, oxygen, hydrogen, carbon monoxide and carbon dioxide were out of scope for these icons
(owner), and now have tall cylinders (see The tall cylinder). Methane and Air & Noble Gases have their own icons, but Methane travels in this bottle too. The catalogue tags all of these gases `pipe_only`,
but no script reads that tag. See How gases travel for what stops them being hauled.

## The chemical containers

![The chemical containers: AI icons above, kit-built icons below](asset-workflow/reviews/goods-icons-2026-11-29/chemical-containers-proof.png)

| Shape | Goods | Notes |
| --- | --- | --- |
| Rack of three tubes | Amine (straw, –NH₂), Aromatics (plum, ring) | For families of chemicals |
| Beaker | Ethanol (pale aqua), Methanol (lavender), Black Water (near black, sediment) | Measuring marks on the two alcohols |
| Sample bottle | Naphtha, Light Oil, Medium Oil Fraction, Heavy Oil Fraction | Told apart by colour, pale to dark |
| Plastic canister | Acid (ivory, red cap, corrosive diamond), Ammonia Liquor (sage, NH₄OH), Formaldehyde (amber, CH₂O) | Harsh water-based chemicals |
| Steel drum with a lid | Crude Oil (red, cream label, dark brown droplet), Sour Water (slate with rust, navy label, white droplet) | A puddle to one side in the droplet's colour: dark brown crude, milky white sour water |
| ISO frame tank | Methane (wine red, CH₄) | Turned, to show its length and one end |

The owner chose the shapes and which good goes in which, NH₄OH for Ammonia Liquor (it shared NH₃ with
Ammonia), amber for Formaldehyde, and the drums' lids, puddles and Sour Water's navy label with a
white droplet (30 November). An earlier version had open drums and a green droplet.

**More detail (30 November).** The owner found the first versions low on detail beside the AI icons.
The canisters and drums were redone first, then the sample bottles, the tube racks and Methane.
What changed on the canisters and drums:

- **Three tones per material** (`rb_toon(..., tones=3)`): shade, mid and lit, with hard edges, in
  either style. These five therefore differ from the one-tone flat style of the other icons.
- **Canister from Carbon and Capital.** `rb_can` uses the shape of its approved sodium hydroxide can
  (chemical_cans v19, in the Codex `blender-good-icons` worktree): one moulded body with a real tunnel
  for the handle, a sloped shoulder and a tilted cap. Changed here: a swollen foot and shoulder, seams, a fluted cap with a sealing ring, and wrapped labels. The body is rebuilt as an
  even mesh, because long thin triangles made the edges between tones ragged.
- **Corrosive sign.** Acid carries the industry's own sign, GHS05: black on white with a red border,
  two test tubes dripping onto a metal bar and a hand (owner). An earlier version copied the AI
  icon's, which has one tube and no hand. The only official copy to hand is 186 x 173 px, too small
  to trace, so `draw_corrosive_symbol.py` redraws it from positions read off that copy and reports
  the match (overlap 0.83, ink area 0.93, correlation 0.95). The symbol is centred and sized to fill
  the diamond. At 60 px the red diamond reads but the symbol's parts do not.
- **Drum details**: recessed lid with a pressed ring and two bungs, a shadow under most hoops and
  rims, and rust on Sour Water.
- **Views**: canisters use `turned` (16 degrees round) to show their side; drums use `raised` (18
  degrees up) so that the lid and puddle show.
- **Owner's corrections to these five**: canisters 20% taller for their width (the wall only, which
  brings it back to about the original can's height); no lines printed along the label edges; the
  puddle on one side of the drum only.
- **Dots** can be kept in ink on darker colours per good (`dots_dark_below`): pale dots look chalky
  on red.

**Sample bottles, second version (30 November).** The owner asked for clearer ridges, and for liquid
clear enough to show the back and bottom of the bottle.

- **Cap**: 16 raised ribs with gaps in the ink colour, so about six show as separate bands at 60 px.
  Each rib has one flat tone, set by where it faces, with a lighter left edge. Plain bands run above
  and below the ribs, and the top is dished.
- **Clear liquid** is a drawing method, not real transparency (the kit draws only solid colours).
  Each thing behind the liquid is drawn in the colour it takes through it (`rb_blend`) and slid in
  front (`rb_toward`). In order from the back: the liquid, reflections on the back wall, the floor
  with its raised middle, the surface, and the reflections on the front glass. Heavy Oil uses the
  same mix and is still the darkest.
- **Glass**: a bright line inside both sides, reflections on the shoulders and neck rings, and cream
  and slate patches in the thick base. The glass has one tone so that the cream shows against it;
  the cap and the liquid have three.
- **View**: `raised`, so that the top of the cap and the surface of the liquid show. The cap's
  height and the bottle's width were set close to the AI bottle's.

**Beakers (30 November).** After the approved AI Ethanol, Methanol and Black Water icons
(`rb_beaker`).

![Beakers: AI icons above, kit-built icons below](asset-workflow/reviews/goods-icons-2026-11-29/beakers-proof.png)

- **Shape**: a flared wall, a rolled rim and a pouring spout (`rb_spout`, `rb_spouted`). The open top
  shows the far wall, with its reflections.
- **Liquid**: the sample bottle's clear liquid, now a shared part (`rb_clear_liquid`). Black Water is
  murky instead (`clear=False`), with two banks of settled fines, and is filled higher.
- **View**: `front` (10 degrees up), close to the AI beakers. The bottles use `raised`.
- **No lettering.** The first version had C₂H₅OH and CH₃OH on the glass; the owner had both removed
  (30 November). Colour tells the three apart.

**Tube racks, second version (30 November).** Amine and Aromatics, rebuilt after the AI Amine icon.

![Tube racks: the AI icon, the new racks and the previous one](asset-workflow/reviews/goods-icons-2026-11-29/tube-racks-proof.png)

- **Rack**: each tube stands in a whole ring. The rail now runs behind the tubes; before, it passed
  through them. The label is lower, in a teal frame, so the clear glass shows above it. The base has
  a darker top with a shadow under each tube. The base's front and the posts have light and shade.
- **Clear liquid**: the far side of each ring shows through it, in the colour it takes through the
  liquid. The highlights follow the round bottom. The surface is now a part shared by the tubes,
  bottles and beakers (`rb_liquid_surface`).
- **Glass and cork**: bright rims, broken highlights, and speckled corks with paler tops.
- **Label**: kept deeper than the AI's, so that the mark reads at 60 px. The rim of each tube shares
  the holder's part label, because all seven part labels are in use and the two never touch.

- **Medium Oil Fraction** became a good on 30 November at the owner's request
  (`medium_oil_fraction`, between Light Oil and Heavy Oil Fraction). It is in the table in
  `tools/seed_design_goods.py` and in the catalogue data. No recipe makes or uses it yet.
- **Methane, second version (30 November), approved.** The owner found the first one short, not
  touching its frame, and was not convinced by its purple.
  - **Shape**: a twenty-foot tank container (6.058 x 2.438 x 2.591 m) instead of a ten-foot one. The
    new `container` view (turned 37 degrees, 18 up) shows its length and one end. Side on, a tank
    this long would fill only about half of a square icon.
  - **How it is held**: a collar round each end is fixed to the end frame and its corner plates. Two
    saddles stand on the bottom rails, with a strap over the tank at each. It follows the "full frame
    collar tank" of a real methane tank; the collars, plates and saddles are our own design, because
    no drawing of them was found. The hatch stays below the frame's top, so tanks can stack.
  - **Colour**: wine red (`enamel_wine`), chosen from grey-purple (the AI icon's), white, wine red and
    dusty rose. The owner pointed out that nothing else industrial uses it, so keep it for Methane.
  - **Bulk prop**: the same tank, `methane_iso_tank` (`iso_tank` in `game_export.py`), at real size
    with the label on both long sides: 1174, 454 and 152 triangles. It does not fit the pickup.
  - **Pickup prop**: wine red gas bottles marked CH₄, ten to a pickup (`methane_lod0.glb` and so on).
    The owner confirmed small bottles for the pickup. The bottle is the one the other gases share, and its colours and mark are in `RB_SHIPPING_BOTTLES`. The closest
    other colour is Acetylene's brown, and they can be told apart even at the far level. In life,
    methane is carried as a compressed gas in taller, thicker cylinders or as a very cold liquid in
    insulated tanks; like Coal Gas, the squat bottle is a simplification.

![Methane colour options](asset-workflow/reviews/goods-icons-2026-11-29/methane-colour-options.png)

![Methane bulk prop beside the pickup](asset-workflow/reviews/goods-icons-2026-11-29/methane-prop.png)

![Methane bottles beside the closest colours](asset-workflow/reviews/goods-icons-2026-11-29/methane-bottles.png)

### How gases travel

Owner's rules, 30 November:

- **By truck or train, every gas travels in an ISO tank.** Only Methane's is built
  (`methane_iso_tank`); the others wait until the game has those vehicles.
- **The pickup is the only vehicle for now, so gases travel in the small bottles**, ten to a
  load. The five tall-cylinder gases and Air & Noble Gases travel in small tall cylinders instead,
  51 to a load.
- **Olefins**: a good that is a gas at room temperature and 1 atm goes in bottles, otherwise in
  barrels. Ethylene, propylene and butadiene are all gases, so Olefins travel in aqua bottles with the
  R mark of the sphere icon. Both draw the mark from `RB_OLEFIN_MARK`.

![All ten gas bottles](asset-workflow/reviews/goods-icons-2026-11-29/all-gas-bottles.png)

**None of these goods can be hauled yet, gases or liquids.** Nothing in `scripts/` reads the
`pipe_only` tag. What stops them is `carry_capacity()` in `scripts/data/settler_data.gd`: without the
`haulable` tag (or `food`, or a place in its short list of goods) it returns 0, so settlers cannot pick
them up, and carts are loaded from what settlers carry. This covers every good with a prop here.
Adding the tag would let a settler carry the good by hand in the usual amounts, not a whole bottle,
barrel or cube, so how containers are loaded needs its own rule.

Ten gases have a bottle: Coal Gas, Fuel Gas, Methane, Ethane, Acetylene, Olefins, Ammonia, Chlorine,
Fluorine and Phosgene. Five have a tall cylinder: Oxygen, Nitrogen, Hydrogen, Carbon Monoxide and
Carbon Dioxide. Air & Noble Gases travels in the same
cylinder, one colour for each gas. No gas is left without a container. Semiconductor
Gases is in this catalogue but not in the newer one. Steam is for pipes only.

### The tall cylinder

![The five tall cylinders beside the AI Oxygen and Nitrogen](asset-workflow/reviews/goods-icons-2026-11-29/tall-cylinders-proof.png)

The owner chose tall cylinders over molecules for all five (30 November). The shape
(`rb_tall_cylinder`) follows the AI Oxygen and Nitrogen icons: a foot ring with slots, a brass valve,
a handwheel, a pressure gauge and a label all the way round. It uses three tones and the `front` view.

| Good | Body | Mark |
| --- | --- | --- |
| Oxygen | red | O₂ |
| Nitrogen | royal blue | N₂ |
| Hydrogen | white | H₂ |
| Carbon Monoxide | light grey below, darker grey above | CO |
| Carbon Dioxide | mid grey | CO₂ |

- **Colours** are the owner's choice, not real cylinder codes (in Europe oxygen is white, hydrogen
  red and nitrogen black). CO's two greys meet behind its label.
- **Height**: the owner asked for 20% more than the first version. It all went into the straight
  wall. This was read as the icon; the prop was already taller for its width than that.
- **Shoulder**: a superellipse, so the edges between tones do not turn sharply where it meets the
  wall. The lettering sits slightly left, away from most of the dots; on the prop it is centred.
- **Prop**: a 20 litre cylinder, 0.204 m across and 0.80 m to the top of its shell, as suppliers
  list them. With the valve it is 0.932 m, and 0.226 m across the foot. Only its wall is longer than
  the icon's. Hydrogen's label has navy edges, because cream hardly shows on white. Triangles:
  about 740, 256 and 66 (Hydrogen 795, 296 and 90).
- **Load**: 51, standing, in rows of 7, 7, 7, 4, 4, 4, 4, 7, 7; a quarter load is two rows (14), see
  [Weights](#weights). The top is at 1.76 m, below the cab roof (1.90 m). Suppliers list about 23 to 30 kg
  empty, so 51 would weigh about 1.3 to 2.3 tonnes with their gas; the load drawn is a share of the payload, not a count. Draw a full load
  as instances: it is about 38,000 triangles at the close level and 13,000 at the medium.

![Tall cylinder props, and their load](asset-workflow/reviews/goods-icons-2026-11-29/tall-cylinder-props.png)

### Air & Noble Gases

![Air & Noble Gases: the AI icon and the new one](asset-workflow/reviews/goods-icons-2026-11-29/air-gas-proof.png)

One group icon (`rb_air_group`). The owner asked for a diamond, then for seven cylinders, so that no
cylinder stands for several gases (30 November).

| Gas | Grade | Colour | Mark |
| --- | --- | --- | --- |
| Compressed air | G1 | sky blue | wind |
| Argon | G2 | teal | Ar |
| Neon | G3 | magenta | Ne |
| Krypton | G3 | emerald | Kr |
| Xenon | G3 | violet | Xe |
| Helium | G4 | gold | He |
| Radon | none | olive | Rn |

- **Radon** is the seventh: compressed air and the six noble gases make seven. The catalogue has no
  radon grade, so it is only in the icon. The owner approved it.
- **Layout**: rows of two, three and two. Seven cannot make a four-pointed diamond (four or nine
  can). The rows are just far enough apart for every mark to clear the shoulders in front,
  and the marks are narrow enough to show between the handwheels. The `group` view is 20 degrees up.
- **Shape**: the approved full-height cylinder with its valve and handwheel, but without the gauge,
  which would cover its neighbours' marks. The label is just under the shoulder. An earlier version
  had short bodies and ribbed caps, as in the AI icon; the owner found they looked like drinks
  bottles. The colours read at 60 px; the marks do not.
- **Colours**: four follow the AI icon. Its blue argon and red neon are now too close to Nitrogen
  and Oxygen, so argon is teal and neon magenta.
- **Part labels**: each row uses two of the kit's seven. Cylinders in one row never overlap, so they
  share them.
- **Props**: one for each gas in the catalogue, `air_gas_<gas>_lod0.glb` and so on, in the full-size
  cylinder with its valve and gauge. Each `<prop>_game.json` gives the good, grade and gas under
  `of`. Grade 3 holds three gases, so its load can mix neon, krypton and xenon. How the game splits
  them is not decided.

![Air & Noble Gases props, and their loads](asset-workflow/reviews/goods-icons-2026-11-29/air-gas-props.png)

- **Glass.** The kit draws only solid surfaces. Glass is a solid shell in one pale tone; the liquid
  is a real solid slid straight toward the camera (`rb_toward`) until it is drawn in front of the
  shell. The camera has no perspective, so it does not move in the picture.

All the chemical icons now use three tones. The gas bottles and Olefins are still one-tone.
The owner approved Ammonia Liquor, Formaldehyde, Crude Oil, Sour Water,
the three beakers with their barrels, the second tube racks, the caged cubes with their fill levels, and
the second Methane icon, the second sample bottles, the fraction barrels, the Olefins bottle, the
five tall cylinders, Air & Noble Gases and Acid's new sign (30 November).
Ziegler-Natta could reuse the ISO tank when the
catalysts move. Diesel, Kerosene, Solvent, Lubricant, Tar, Oil Waste and Vacuum Residue keep their
own shapes.

### Canisters and drums in the world

![Canister and drum props, and their loads](asset-workflow/reviews/goods-icons-2026-11-29/chemical-props.png)

Acid, Ammonia Liquor, Formaldehyde, Crude Oil and Sour Water travel in the containers their icons
show; drums travel without the puddle. Drums are at real size; so is the
canister, a 5 litre can. Both stand in one layer.

**Naphtha and the oil fractions travel in barrels** (owner, 30 November): each in its own colour,
with a cream label and a droplet in that colour. Naphtha's droplet is pale, so it has a navy outline
and is slightly smaller to clear the hoop. They are `RB_SHIPPING_BARRELS` in
`goods/chemical_containers.py`. The sample bottle is still each good's game icon. `render.py` also
draws each barrel as an icon (`<good>_barrel`), kept as source artwork only.

**Ethanol, Methanol and Black Water travel in barrels like Sour Water's** (owner, 30 November): rusty
slate with a white droplet and a wraparound strip in light blue, pink-purple or black. They are in
the same table. Ethanol's droplet has the navy outline, because white is hard to see on light blue.

![Barrels for the beaker goods](asset-workflow/reviews/goods-icons-2026-11-29/beaker-barrels.png)

**Amine and Aromatics travel in caged plastic cubes**, one to a pickup (owner, 30 November). These
are 1000 litre IBC totes with a white top, a metal cage and the liquid's colour showing through the
sides: pale yellow for Amine, purple for Aromatics. Their liquids are in `RB_SHIPPING_CUBES` and the
shape is `caged_cube` in `game_export.py`. There is no cube icon; the icons are still the tube racks.
The colours are painted on; the plastic is not transparent.

![Caged cubes for Amine and Aromatics](asset-workflow/reviews/goods-icons-2026-11-29/caged-cubes.png)

**A part-full cube shows how full it is** (owner, 30 November), in five steps of its 1000 litres:

| Litres in the cube | Drawn | Prop |
| --- | --- | --- |
| 900 to 1000 | 95% | `<good>_lod0.glb` |
| 700 up to 900 | 80% | `<good>_fill80_lod0.glb` |
| 500 up to 700 | 60% | `<good>_fill60_lod0.glb` |
| 300 up to 500 | 40% | `<good>_fill40_lod0.glb` |
| more than 0, up to 300 | 20% | `<good>_fill20_lod0.glb` |

Each prop has all three levels of detail. The owner gave the 40% step as "30-70", read here as 30 to
50 because 50 to 70 is the 60% step. An amount on a boundary takes the fuller look (900 litres is
drawn 95% full), and an empty cube has no prop. Both are choices made here. 100% is the tank's
shoulder. The cage's tubes are spaced so that none is level with a liquid line.

The rule is `CUBE_FILLS` and `cube_look()` in `loads.py`, and the export writes it to each good's
`<good>_game.json` under `fill`. **The game does not use it yet**: no code places props, so whatever
does must pick the prop from the litres in the cube.

![The five fill levels](asset-workflow/reviews/goods-icons-2026-11-29/cube-fill-levels.png)

![Fraction bottles and barrels](asset-workflow/reviews/goods-icons-2026-11-29/fraction-bottles-and-barrels.png)

| Prop | Size | Real one | Triangles (close, medium, far) | Full load |
| --- | --- | --- | --- | --- |
| Canister | 0.206 x 0.131 x 0.294 m, holds about 5 litres | 5 litre can: from about 0.175 x 0.125 x 0.285 m to 0.186 x 0.137 x 0.285 m | about 820 to 970, 284 to 294, 84 to 88 | 93, in 15 rows: five of 7, six of 5, four of 7 |
| Drum | 0.585 m across, 0.876 m tall | 200 litre drum: 0.584 m at the rims, 0.597 m at the hoops, 0.876 m tall | about 620 to 720, 150 to 170, 42 | 6, in two staggered columns of three |
| Caged cube | 1.00 x 1.20 x 1.16 m with its pallet | 1000 litre IBC tote: the same | 934, 286, 100 | 1, behind the cab, valve toward the tailgate |

- **Canister size: 5 litres** (owner, 30 November, after comparing 3 and 5). Earlier versions were
  0.31 m wide (84 in two layers, too big), 0.155 m (366, too small) and 0.275 m (50 in one layer,
  about 12 litres). Outside, the canister measures 13.1 litres at 0.275 m wide; the 5 litre size
  allows 5.5 litres outside, 10% for the plastic and headroom.
- **Load: 93 in one full layer.** The owner had earlier asked for two layers, and then for about 50 to
  a pickup. 50 of these would be a 5 x 5 block two high by the cab, and two full layers would hold
  186, about 10 cm above the sides of the bed. One full layer was recommended with the 5 litre
  size; the owner chose the size but did not mention the load. A quarter load is three rows (21),
  see [Weights](#weights).
- Canister exports used to differ slightly each time (a few triangles at the close and medium levels):
  `dissolve_limit` merged nearly flat faces but broke ties differently on each run. Since 10 December the
  canister skips that step and exports the same way every time, with a few more triangles.
- The canister keeps the icon's shape, which is slimmer front to back than most real cans.
- A full load of 93 is about 80,000 triangles at the close level, 24,000 at the medium and 8,000 at
  the far. Draw it as instances.
- The drum icon is squatter than life to fill a square. The prop is stretched to a real drum's height;
  the hoops and rims keep their size. Two drums do not fit side by side between the wheel arches
  (1.17 m into 1.10 m), so the columns are staggered.
- The canisters stay below the sides of the bed (1.13 m against about 1.32 m); the drums stay below
  the cab roof (1.71 m against 1.90 m). They were checked for space; how many are drawn is in
  [Weights](#weights).
- The cube's 1.0 m side is across the bed, which clears the wheel arches by 5 cm on each side. Its
  top is at 1.99 m, 9 cm above the cab roof. Full, it weighs about a tonne, at or above what most
  pickups carry. Its faces are added facing outward (`Builder.wound`), because the automatic pass
  can turn thin strips such as the cage the wrong way.
- Each good's `<good>_game.json` in `art_source/goods_icons/kit/` records every position.

## The alloys

Five alloys and Magnetic Core, after their AI icons. Each good has one picture for all its grades.
All six icons and their props are approved and installed.

![The six icons, with 60 and 26 px previews](asset-workflow/reviews/alloys-2026-11-30/alloy-set.png)

![Lightweight Alloy: the AI icon and the new one](asset-workflow/reviews/alloys-2026-11-30/lightweight-alloy-proof.png)

![Durable Alloy: the AI icon and the new one](asset-workflow/reviews/alloys-2026-11-30/durable-alloy-proof.png)

![Conductive Alloy: the AI icon and the new one](asset-workflow/reviews/alloys-2026-11-30/conductive-alloy-proof.png)

![Magnetic Core: the AI icon and the new one](asset-workflow/reviews/alloys-2026-11-30/magnetic-core-proof.png)

![Flexible Alloy: the AI icon and the new one](asset-workflow/reviews/alloys-2026-11-30/flexible-alloy-proof.png)

![Flexible Alloy: joint bars, copper bellows or ball joint](asset-workflow/reviews/alloys-2026-11-30/flexible-alloy-options.png)

![High-Temperature Alloy: the AI icon and the new one](asset-workflow/reviews/alloys-2026-11-30/high-temperature-alloy-proof.png)

![High-Temperature Alloy: the valve face on, a clearer valve or an engine duct](asset-workflow/reviews/alloys-2026-11-30/high-temperature-alloy-options.png)

- **Symbol** (owner, 30 November): one gold purpose symbol over the bottom right corner. Every symbol
  fits the same slot, whose area is one sixth of the whole composition area, drawn on or not. That
  area is read as the canvas inside its 8% margins (430 x 430 px of 512), so the slot is 176 px
  square. The symbol, with its border, is scaled to fit the slot and centred in it
  (`rb_purpose_symbol`). The slot's corner is the bottom right corner of the metal's rectangle.
  Earlier versions sized each symbol to cover one sixth of the drawn pixels, which made thin ones
  such as the bolt far too tall. The symbols are traced from the AI icons.
- **Metal** (owner): its rectangle should be about 80% of the same area. The metal fills the full
  width, so its height decides: Lightweight 74%, Durable 86%, Conductive 93%, Magnetic Core 83%,
  Flexible 81%. High-Temperature is tall, so it fills the full height instead: 81%.

![The standard symbol slot on the first three alloys, before and after](asset-workflow/reviews/alloys-2026-11-30/symbol-slot.png)

- **Sheen** (owner, 30 November): thin flat bands that run on over the edge between two faces. Each
  icon's follows its own AI icon.
  - **Lightweight Alloy** (`rb_sheen`): 13 bands, from straw through rose, teal and blue to purple.
    They are rings round a point near the far top corner, so that corner is purple.
  - **Durable Alloy** (`rb_wavy_sheen`): the owner asked for it to be bimodal, as in the AI icon, and
    to carry over the right side. Both meanings were measured on the AI icon and copied: its edge has
    two humps, and its colour goes warm, blue, warm (red minus blue, from the left corner to the
    right: +30, -36, +81). So its right corner is orange, not purple. The 19 bands run between curves
    placed by hand on the top and the right face, unfolded about their shared edge. The right face's
    dots are drawn over the sheen. In the AI icon the sheen is on the top only.
  - **Conductive Alloy** (`rb_wavy_sheen`): one sweep, as in its AI icon, along the grey bar's top and
    side: straw, orange, rose, purple, blue, then back to grey.
  - **Magnetic Core** (`rb_wavy_sheen`): straw, orange, rose, purple, blue, teal, then a faint second
    yellow, as in its AI icon. There it is on the cut core's top right corner. Here that core lies
    down, so it is on the closed core's: across the top, round the curve, down the side, and over the
    front's outer three wraps. Both layers start from the same raised edge (`round_outside(s, -0.004)`),
    or a line of bare metal shows between them.
  - **Flexible Alloy** (`rb_wavy_sheen`): on the strip's loose end, as in its AI icon: straw, orange,
    rose, purple, blue, teal, then maroon where the strip turns out of sight. It stops where the strip
    does, because a sheen that goes on past there makes a bump in the outline.
  - **High-Temperature Alloy** (`rb_wavy_sheen`): straw, orange, rose, purple, blue, then back to grey,
    slanting across the vane below its tip. Its two edges were placed from where each colour lies on
    the AI icon. Every layer on the vane comes down to meet the tip's edge, for the same reason as on
    Magnetic Core. The AI icon's sheen fades out to the left; these bands are flat, so they narrow
    there instead.
- **Light**: the AI icons' direction is kept, so tops and faces that look at the camera are lit and
  faces that look right are not. Long cream highlights go only on lit faces.
- **Dots on flat faces**: light is even across a flat face, so its dots cannot fade. `rb_shaded`
  sets how lit each point counts as.
- **Third dot level**: the settings for the ore icons' nearly solid dots (`RB_STIPPLE_UNLIT`) are
  copied from that work, which was uncommitted at the time; `export.py` draws them here. Only goods
  that set `unlit_below` use it. It shows inside Lightweight Alloy's tube, and on the walls inside
  Magnetic Core that face right. No ordinary dot may be centred in an unlit face: they used to spill
  over its edge, which made edges look jagged. Fixing that also removed a few half dots in the tube.
- **Greys**: Lightweight Alloy's light grey (`alloy_grey`) is lighter than its AI icon's. Durable
  Alloy's steel was lighter than its AI icon's too, until the owner asked for a darker grey
  (30 November). It (`alloy_dark`) is now close to the AI icon's neutral grey: the lit top is 128 131
  140, against 138 138 144, and the left face is 80 83 94, against 71 74 83. The carbide insert
  (`alloy_carbide`) is a step lighter, so that it stands out from the block.
- **Durable Alloy's insert** was placed by working back from the AI icon through the camera: an
  equilateral triangle with one side along the block. It has smooth corners, one flat cut at its front
  point, a chamfer, straight sides with a darker band below, and a hole right through. The first
  version had extra facets (owner): coarse corners, a grey sliver on the chamfer and an angled
  undercut.
- **Conductive Alloy's** camera, bars and spools were worked back from its AI icon: the copper bar is
  1 x 2.45 x 0.285 and lies on the grey one. The gold spool's axis runs across the bars and the
  copper one's along them. The bolt hole is cut right through. The AI icon's dots on the copper bar's
  top are left off, because that face is lit. The bolt's
  border has round corners (`rb_grow_round`), because a plain offset goes thin at sharp points.
- **Magnetic Core's arrangement** differs from its AI icon on purpose. There the cut core, on its side,
  reads as a 3 and the closed core beside it as a 0 or a D. Standing with its legs up, the cut core
  read as a W. Now it lies flat with its legs toward us, so that its cut ends show as three striped
  blocks, and the closed core stands behind it. It keeps the AI icon's build: three wraps round two
  inner Us, with the small dark gap where those meet. The wraps also show on the cut ends.
- **Flexible Alloy** has a coil of strip with its loose end pulled out, a copper part and a cable. The
  coil is one strip wound from the inside out (`RB_FLEXIBLE['strip']`). A dark floor inside it fills
  what would be see-through gaps. The cable is simplified to seven wires, which show at its cut end,
  and three of them along its side. It bends, so that its cut end faces us.
- **Flexible Alloy's copper part** (owner, 30 November) is a bent bellows. The AI icon's two joint bars
  were built first, but the owner doubted them and asked for something meant to be really flexible:
  the bars do not bend, only their pin turns. A ball joint was tried too, but its parts are rigid.
  `asset-workflow/promotion-rules.md` lists bellows, hoses and seals for this alloy, and its grade 2 is
  beryllium-copper. Each rib is its own part, with labels that alternate, so that the ink also follows
  a rib that hides the next groove.
- **The spring** (`rb_spring_strands`) is drawn as wire, not as one outline, so that its gaps stay
  open. Each turn is a front strand over a back one, each with its own border. It has three turns, not
  the AI icon's four: at 26 px four turns became a solid block.
- **High-Temperature Alloy** has its AI icon's turbine vane on its block, and a second engine part. The
  vane is slices with an aerofoil's shape between two edges traced from the AI icon (`RB_HOT['left']`
  and `['right']`), thin at the left and round at the right. Its broad face looks toward us, so it is
  lit, and only the block's right side is in shade. The thermometer's tube is shorter than the AI
  icon's (by 360 of its pixels), so in the same slot it is 80 px wide, not 60, and reads better at
  60 px and below.
- **High-Temperature Alloy's second part** (owner, 30 November) is a straight jet exhaust duct, with
  flaps round its mouth and a bolted flange. The AI icon's engine valve, seen face on, looked like a
  pin to the owner, who asked for an engine valve or an engine duct. A valve seen from its stem's side
  was tried too. The duct is clearer at 60 px, because of its dark mouth. It is straight because
  Piping already has a flanged elbow in this alloy.
- **Names are shared.** `render.py` runs the kit, every part file and every builder in one namespace,
  so a helper with the same name as an older one replaces it without warning. A new helper here
  briefly broke the barrels' puddles that way. Check for clashes, and rebuild every icon with the old
  renders deleted, so that a failed build cannot be compared as a match.

### Alloys on pallets

![The six alloy pallets, and three of each on the pickup](asset-workflow/reviews/alloys-2026-11-30/alloy-pallets.png)

**Each alloy travels on pallets as one part from its icon** (owner, 30 November): the vane, the copper
sandwich with its hole to the front, the closed core ("the 0"), the triangle and the bellows. The owner
did not name a part for Lightweight Alloy, so its hollow section was chosen here. **Grades come later**
(owner): each good has one prop for all its grades. The owner approved the six pallets on 30 November.

| Good | On the pallet | Each | Weighed as | Pallet, loaded | Three pallets | Triangles (close, medium, far) |
| --- | --- | --- | --- | --- | --- | --- |
| Lightweight Alloy | 15 hollow square sections, open ends to the front | 5.8 kg | aluminium | 96 kg | 289 kg | 2,310, 140, 82 |
| Durable Alloy | 6 triangular inserts in two stacks | 14.8 kg | steel | 98 kg | 295 kg | 648, 278, 36 |
| Conductive Alloy | 2 sandwiches: a copper bar, its hole to the front, on a grey bar | 44.3 kg | copper and aluminium | 98 kg | 294 kg | 618, 176, 58 |
| Magnetic Core | 6 closed cores, standing | 14.7 kg | silicon steel | 98 kg | 293 kg | 3,258, 660, 226 |
| Flexible Alloy | 9 straight bellows lying in two rows, on chocks | 4.5 kg | beryllium-copper, 2 mm walls | 50 kg | 151 kg | 6,418, 1,472, 226 |
| High-Temperature Alloy | 6 turbine vanes standing on their blocks | 14.7 kg | nickel alloy, blades 40% solid (they are hollow for cooling) | 97 kg | 292 kg | 1,154, 408, 130 |

- **Pallet**: a half-size Euro pallet (EUR 6, 0.80 x 0.60 x 0.144 m, taken as 9.5 kg), the same for all
  six (`wooden_pallet` in `game_export.py`). The stacks are `ALLOY_PALLETS`.
- **Load**: three pallets stand in a line between the wheel arches, 0.8 m across the bed (`pallets()`
  in `loads.py`).
- **Weight** decides how much metal a pallet holds. The mine haulage work (PRs #21 and #22, not merged)
  let a pickup carry 300 kg and a lorry 1,000 kg. So no loaded pallet may be over 100 kg, and the
  export stops if one is. Three were a pickup's limit and ten a lorry's; whether ten fit on the lorry
  has not been checked. The pickup now carries 1,000 kg and the lorry 5,000, and three pallets stand for a full payload ([Weights](#weights)); the pallets keep their stacks. Dense metals make small stacks. Flexible Alloy fills its pallet first.
- **Weights are estimates** from each part's size and its metal's density. Most use an early grade's
  metal. Magnetic Core is weighed as grade 2 silicon steel, Flexible Alloy as grade 2
  beryllium-copper and High-Temperature Alloy as nickel alloy (grades 3 and 4). Durable Alloy is
  weighed as steel (grade 1); grade 2, tungsten carbide, is nearly twice as heavy. The bellows' 2 mm
  walls and the vanes' 40% solid blades are assumptions. They go in each `<good>_game.json` under
  `weight`, and need another look when the grades are sorted out.
- **Shapes** use the icons' own measurements, so they match. Real sizes vary too much to copy: real
  inserts are only a few centimetres across, for example. Each part is scaled to suit its pallet.
  The vane's surface is shared with its icon (`rb_vane_surface`). The bellows are straight, and the
  grey bars are the copper bars' size.
- **Sheen** is vertex colour, where the icon's part has it: the sections, grey bars, cores and vanes.
  At the far level only the vanes keep it. There is no purpose symbol.
- No prop's triangle count is limited, but three close-up pallets of bellows (about 19,000) are far
  fewer than a full load of canisters (about 80,000).
- All 18 models load in Godot, headless, as one surface with vertex colour. No code in the game places
  them yet.

## The plain metals

The first eight are the ones the icon list describes as ingots. Copper, Zinc,
Titanium, Lead, Tin, Aluminium, Silver and Gold are approved and installed. So are their
pallet props.

![The eight icons, with 60 and 26 px previews](asset-workflow/reviews/metals-2026-11-30/metal-set.png)

![The eight references](asset-workflow/reviews/metals-2026-11-30/references.png)

![Copper: the AI icon and the new one](asset-workflow/reviews/metals-2026-11-30/copper-proof.png)

![Zinc: the AI icon and the new one](asset-workflow/reviews/metals-2026-11-30/zinc-proof.png)

![Zinc's top: streak, shine bands or sunken panel](asset-workflow/reviews/metals-2026-11-30/zinc-top-options.png)

![Titanium: the AI icon and the new one](asset-workflow/reviews/metals-2026-11-30/titanium-proof.png)

![Lead: the AI icon, the first version, and the second with and without its pipe](asset-workflow/reviews/metals-2026-11-30/lead-proof.png)

![Tin: the early draft and the new icon, with the approved metals](asset-workflow/reviews/metals-2026-11-30/tin-proof.png)

![Aluminium: the early draft and the new icon, with the other metals](asset-workflow/reviews/metals-2026-11-30/aluminium-proof.png)

![Silver: the early draft, the bead necklace (chosen) and the chain, with the approved metals](asset-workflow/reviews/metals-2026-11-30/silver-proof.png)

![Gold: the early draft and the new icon, with all eight metals](asset-workflow/reviews/metals-2026-11-30/gold-proof.png)

| Shape | Metals |
| --- | --- |
| Sloped ingot: three in a pyramid | Copper (approved reference), Tin (draft) |
| Sloped ingot: three across three, with a leaning billet | Aluminium (draft changed by the owner) |
| Sloped ingot: one long bar, with a spoon and a necklace | Silver (draft changed by the owner) |
| Sloped ingot: one long bar, with a wristwatch | Gold (draft changed by the owner) |
| Two wide slabs, each with a half-round notch | Zinc (approved reference) |
| Three narrow ingots with square notches | Titanium (approved reference) |
| Straight slab, a thin uneven plate and a pipe bend | Lead (reference changed by the owner) |

- **Telling them apart**: the grey metals (Tin, Aluminium, Silver, Zinc, Titanium and Lead) each have
  their own outline. Copper and Tin share one, so only their colour separates them. Tin is as
  dark as its draft (owner), so it is close to Titanium and Lead in tone, but not in shape.
- **One shared ingot** (`rb_ingot` in `parts/ingots.py`, goods in `goods/metals.py`). Its slopes, the
  camera (`ingots`: turned 28 degrees, 17 up) and the stack were worked back from the corners of the 2D
  Copper icon. They match to about 1.6% of its width, because the drawing has some perspective and
  this camera has none. `RB_INGOT` can be changed for the longer bars.
- **Rounded edges** (owner, 30 November: "round the corners slightly"): every edge of the ingot has a
  small radius (`RB_INGOT['round']`, 5% of its width), so it applies to every metal that uses this
  ingot. Each piece of a rounded edge takes the tone of the flat face it is nearest to. Highlights and
  dots are drawn on the flat face, so that straight lines stay straight, then wrapped onto the metal
  (`rb_drape`). They need a fine mesh, or specks of metal show through at the corners.
- **Copper's upper ingot** stands 0.12 of an ingot's width further back than the lower two, so that it
  rests squarely on both. The closest match to the drawing has it at 0.46. The gap between the lower
  two is filled with a dark wedge, as in the AI icon, or it would be see-through.
- **Shading**: the top is lit, the near end is the middle tone and the right side is in shade, with a
  lighter part toward its far bottom corner. The colours come from the AI icon, in flat tones. Dots
  grow toward a corner (`rb_past_line`). There is no rainbow sheen and no symbol.
- **Highlights** (`RB_INGOT_SHINE`) are read off the AI icon as shares of each face. Layers sit very
  close to the metal, or they make steps in the outline. Where two highlights meet on an edge, both go
  just past it, or a hairline of bare metal shows.
- **Zinc** (`rb_zinc_slabs`) is two slabs made with `rb_ingot`, the upper one narrower. Its AI icon
  fits no real camera well: its near edges are almost level, but its sides climb steeply. The closest
  match needed very long slabs, with the upper one set far back. The `slabs` view (turned 16.5
  degrees, 11.5 up) is a compromise, so its near edges slope a little more.
- **Zinc's lower slab is longer** (owner, 30 November), so that the whole of the upper one rests on its
  flat top. In the AI icon, and in the first version here, the upper one hung over the back.
- **Zinc's top** (owner, 30 November) has two slanted bands of light (`RB_ZINC_BANDS`), in a paler zinc
  rather than cream. The AI icon's pale angular reflections were copied first, but in flat colours it
  was not clear what they were, above all on the lower slab. Plain tops looked unfinished. A streak
  like Copper's and a sunken panel were tried too. The lower slab has a slim tapered highlight along
  each strip of its top that shows. Short shapes there did not read.
- **Notches** (`rb_cut_shape`) are really cut out. The cut uses Blender's `MANIFOLD` solver: `EXACT`
  left holes in the mesh, because the notch's axis lies on the plane of the foot. A thin dark floor
  (`rb_notch_floor`) keeps the outline straight across each notch. The AI icon breaks its outline
  there. Keep dots clear of a notch, or `rb_drape` wraps them into it.
- **Titanium** (`rb_titanium_ingots`) is three ingots side by side. Each has a narrow top, a steep lip,
  then sides that slope out to the foot. The camera and all the sizes were worked back from the 2D
  icon's corners, to within 1% of its width, with the three in line. `rb_cast_solid` builds it and the
  other ingots.
- **Titanium's notches** go right across each ingot, with one more into its near end, deep enough that
  we look through it to the ground. So the outline goes in and out round them, as in the AI icon.
  The walls that show are dark. Dots and sheen are left out where they would fall in a notch, and a
  cream rim covers the cut edge of both. The rim is wider where the outline covers part of it.
- **Titanium's sheen** is on the front ingot only, as in the AI icon. It is the one plain metal so far
  whose reference has a sheen. It is in two parts, with colours based on the AI icon's: one curves
  round on the side (straw, orange, rose, purple), and one crosses onto the top (straw, green, blue,
  purple, rose). It is weaker than the alloys' (0.40, not 0.58) and fades out as well as in
  (`rb_wavy_sheen`'s `strength_` and `fade_out`). Each side is one flat tone, so that the sheen fades
  into it. At full strength it looked like a painted rainbow.
- **Lead** (`rb_lead_pieces`) is a straight slab with a thin, uneven plate beside it (owner, 1
  December). The first version had the 2D icon's plain block. The plate shows that lead is soft, and
  the slab beside it makes its bends easier to see. The `pipe` view (turned 54 degrees, 30 up) is
  higher than the 2D icon's, which would hide most of a thin plate's top.
- **Lead's pipe bend** stays (owner, 1 December, who chose it over a version without). It is 15%
  smaller than in the first version, and further forward so that the plate shows. It is one hollow
  wall of real thickness, resting on the ground, and shows what lead was used for. It is not a game
  good of its own.
- **Lead's plate** (`rb_plate_shape`) is one thickness throughout, with its lowest points on the
  ground. One end bends up along a crease, a ridge gets higher toward us, its edges wander and it has
  three shallow dents. Softer, taller folds looked like cloth, and bending up the near corner spoiled
  the outline. Keep the plate close to the slab, or the background shows between them.
- **The plate's tones** change with how much its top turns toward the light. `rb_stepped` finds their
  edges for each pixel, so they stay smooth on a curved surface. The dents are dark at the upper left
  and lit at the lower right, as we see them. The other way round, they looked like bumps.
- **Lead's light**: lead is dull, so its highlights are the 2D icon's pale grey-lavender, not cream. The
  slab's top has two faint bands that lean as Zinc's do, but the 2D icon has none. The pipe's lit,
  middle and shaded strips follow the bend (`rb_pipe_frame`), because ordinary shading made a kink
  where the straight part meets it. The light inside each mouth is judged at that mouth, so that its
  edge runs straight in.
- **Tin** is Copper's pyramid (`rb_ingot_pyramid`) in its early draft's dark blue-greys (owner, 1
  December). Real tin is pale, so the first version was a pale silver, but the owner wanted it as dark
  as the draft. The lighter part of its side goes further toward the middle tone (0.62, not 0.38), as
  in the draft.
- **Aluminium** (`rb_aluminium_stack`) has three ingots front to back, three side to side across them,
  and a round billet leaning on the stack (owner, 1 December). Its colours are based on the early
  draft's, which had a pile of five, with the middle tone a little darker so that the tops stand out.
  The lower three are spaced out so that all of each upper ingot rests on their flat tops. The gaps
  between the lower three are filled in dark.
- **Aluminium's view** (`crossed`: turned 36 degrees, 22 up) shows both layers' directions. Each top has
  two slanted bands of light, in a paler aluminium rather than cream. Each lower ingot's near end has
  a soft light, as in the draft. `cap` puts a small cream dot over the corner of each upper ingot where
  three highlights meet, because bare metal showed there.
- **The billet** (`rb_billet`) slides toward the stack until it just touches the top edge of the front
  ingot, and its lower rim is on the ground. Keep its middle below where it touches, or it would
  tip over. It leans on the left, so that the stack's crossed layers stay in view, its foot shows and
  its cut end faces us. Further back, its foot was hidden and it seemed to float. The cut end has two
  pale wedges, as light falls on turned metal, and a cream rim.
- **Silver** (`rb_metal_bar`) is one long bar, as in its early draft. The camera (`bar`: turned 50
  degrees, 25.7 up) and the bar were worked back from the draft's corners, to within 0.9% of its
  width. Gold uses the same part and camera in its own colours (`glow` is the colour of the light).
- **Silver's light** is the draft's soft glow drawn as strong flat bands. They cross the top, then carry
  on down the side from the same points on the edge between them, as reflections do on polished metal.
  They move a little over the rounded edge (`over_edge`), or they kink there. The brightest band and
  the edges are a warm white, as in the draft, not cream, which looked like a yellow stripe. The side's
  shade is a little lighter than the draft's darkest grey. `shade_wins` gives more of the rounded
  edges the side's shade, which removes a pale speck beside the corner.
- **Silver's spoon and necklace** (owner, 1 December; `parts/silverware.py`, put together by
  `rb_silver_set`) lie on the ground in front of the bar, and do not cover it. The bar, camera and
  colours have not changed, but the bar is about 10% smaller in the icon. If the bar is 30 cm long, the
  spoon is about 22 cm. The necklace is thicker than a real one, so that it shows at 60 px.
- **The spoon** is hollowed out. Its top and underside are joined by a round edge of even thickness. The
  first version was built from cross-sections, which pinched to nothing at its ends and made the
  outline wobble. The bowl's highlight is on its far side, because the rim hides the near side.
- **The necklace** is beads (owner, 1 December). A chain was tried too, but it looked busy at 60 px and
  more like hardware. The beads get bigger toward the pendant, a round drop that hangs from a middle
  bead. A smaller loop looked like a bracelet, and a small ring for the drop did not read. These pieces
  have no dots, because only one or two fit on each bead and they looked like dirt.
- **Gold** is Silver's bar with a gold watch (owner, 1 December; `parts/gold_watch.py`, put together by
  `rb_gold_set`). The outlines of the two drafts overlap by 99%. The colours are based on Gold's
  draft, with the top a little brighter than the near end, so that the light comes from the upper
  left. The bands would turn pale if they all went toward cream, so `rb_metal_bar` takes other colours
  for them (`bands`): pale yellow on the top and near end, and amber on the side. The brightest band
  and the edges are cream, as in the draft.
- **The watch** is a wristwatch with its metal bracelet closed, lying on its side. It rests on the edge
  of its case and the back of its bracelet. The bracelet is narrower than the case, which tips the face
  up toward us. `rb_watch` works out how far, with the rounded edges included. Its crown points up. It
  is to the scale of a 1 kg gold bar, about 11 cm long. It covers part of the bar's long side in the
  view, but does not touch the bar.
- **The watch's face** has plain marks, with no numbers or lettering. The hands say
  27 minutes past 8 (owner), read with the crown at 3 o'clock. The hour hand is nearly halfway from 8
  to 9. The watch lies on its side, so in the picture they look like about 5:13. Two pale bands cross the glass.
  The case's flat and sloping rims have pointed highlights and shade, because ordinary shading left
  blocky steps. Each rounded edge on the bracelet takes the tone of its nearest flat face. The watch
  has no dots. The first lugs were too long, and looked like antennae.

### Plain metals on pallets

![The eight metal pallets, and three of each on the pickup](asset-workflow/reviews/metals-2026-11-30/metal-pallets.png)

The owner approved the eight pallets on 1 December. `goods.json` lists all eight as palletized. They use
the alloys' pallet, its 100 kg limit and its place on the pickup. Each carries the ingots, slabs or bars of its icon,
built from the icon's measurements. The objects beside them stay on the icons: Lead's plate and pipe,
Aluminium's billet, Silver's spoon and necklace, and Gold's watch. A locked crate for silver and gold
was offered, and the owner did not ask for one.

| Good | On the pallet | Each | Pallet, loaded | Three pallets | Triangles (close, medium, far) |
| --- | --- | --- | --- | --- | --- |
| Copper | 12 ingots in four pyramids of three | 7.3 kg | 97 kg | 291 kg | 622, 156, 130 |
| Tin | 12 ingots in four pyramids of three | 7.3 kg | 97 kg | 290 kg | 622, 156, 130 |
| Zinc | 4 slabs in two stepped pairs | 14.3 or 28.5 kg | 95 kg | 286 kg | 394, 112, 50 |
| Titanium | 3 notched ingots side by side | 29.0 kg | 97 kg | 290 kg | 476, 162, 64 |
| Lead | 4 straight slabs | 21.6 kg | 96 kg | 288 kg | 346, 76, 50 |
| Aluminium | 3 ingots, with 3 more across them | 14.5 or 14.9 kg | 98 kg | 293 kg | 405, 108, 70 |
| Silver | 3 bars side by side | 28.9 kg | 96 kg | 289 kg | 366, 102, 40 |
| Gold | 3 bars, with 2 more across them | 17.1 kg | 95 kg | 285 kg | 478, 146, 60 |

- **Code**: `METAL_PALLETS`, `metal_stack` and `metal_pallet` in `game_export.py`. Building the props twice gave
  identical files.
- **Size**: each metal is scaled so that its pallet comes close to 100 kg. A heavy metal makes a small load: gold's
  is about 4.4 litres. So sizes cannot be compared between metals. Silver's bars are 34 cm
  long and 29 kg, near a real 1,000 ounce bar. Gold's are 23 cm and 17 kg, against 12.4 kg for a real large bar.
  Weights come from each shape and its metal's density, less Titanium's notches. They leave out
  rounded edges and Zinc's notches, so they are slightly high.
- **Colours** are darker than the icons': the icon's middle tone on top, and halfway to its shade on the
  sides. With its lighter tones, Zinc, Aluminium and Silver looked washed out and alike, and Tin was too
  light. The previews' light is not the game's.
- **Near to**, edges are cut off at an angle and the upper ones are light. Highlights are plain shapes just above
  the metal, and Copper's and Tin's are simpler than their icons'. The notches are painted on. Faces
  are shaded flat (`sharp_deg`): smooth shading blurred Titanium's shoulder.
- **Straps** are pulled tight over each stack (`strap_path`), and keep clear of Titanium's sheen, which is on one
  ingot, as on its icon. Only the nearest level has straps.
- **Support**: Gold's and Aluminium's upper layers rest fully on the bars below. Copper's and Tin's
  upper ingots reach about 1.5 cm past the tops below them at each end, because they are the same
  length, as on the icons.
- All 24 models load headless, as one surface with vertex colour. They have not been seen in the game,
  and no code in the game places them yet.
- **Shared code**: all 174 saved prop models (24 of them the metals') were exported again, and 165 match
  their saved files exactly. The other nine are the canister's three levels for Acid, Ammonia Liquor and Formaldehyde.
  **The canister does not export the same way twice**, and did not before the metals either: builds
  from the code as it was then differ too (Acid has 918 to 926 triangles up close). It is harmless. The size is the
  same, and the total area and the area of each colour are within 0.004%. The saved files have not
  changed, and the cause has not been looked for.

## The other metals

The icon list has 16 more metals. All sixteen are approved and installed: Slag (version 3), Alloy Scrap (version 6:
version 2 with its holes lined up and open, and a wide break between two teeth), Molybdenum, Tantalum,
Calcium Carbide, Nickel, Platinum Group Metals (version 3: its lid leaning back on the crucible) and Lithium
(version 3, from a new approved mockup), Cobalt (version 3), Magnesium, Ferromanganese (version 2) and
Ferrochrome (version 2, traced) and Silicon (version 2, the rock alone). All thirteen were rebuilt and saved
at the 2 px frame rule on 4 December. Sodium Metal (version 2: an irregular cut block in its jar) was approved
and installed on 5 December. Rare Earths (version 3) and Tungsten (the electrode fan) were approved and installed the same day. Tungsten
Ore (the crystal bars with specks of colour) was approved and saved in `kit/tungsten_ore/` only, as it is not
a catalog good. The props have not been started.

![The 16 references, grouped by shape](asset-workflow/reviews/metals-2026-12-01/references.png)

![The three metals recommended for a change, with rough sketches](asset-workflow/reviews/metals-2026-12-01/other-forms.png)

![Version 2 of all five, which fill their frames, beside version 1](asset-workflow/reviews/metals-2026-12-01/fill-v2.png)

![Slag: the 2D icon, version 2 with its stretched lump, and version 3 without](asset-workflow/reviews/metals-2026-12-01/slag-v3-proof.png)

![Slag: the 2D icon, version 3 (chosen), and version 4 with a second spongy rock](asset-workflow/reviews/metals-2026-12-01/slag-v4-proof.png)

![Alloy Scrap: the 2D icon, version 2 (preferred by the owner), and version 3 with its original shapes](asset-workflow/reviews/metals-2026-12-01/alloy-scrap-v3-proof.png)

![Alloy Scrap: the 2D icon, version 2, and version 4 with its holes lined up](asset-workflow/reviews/metals-2026-12-01/alloy-scrap-v4-proof.png)

![Alloy Scrap: the 2D icon, version 4, and version 5 with open holes and a broken tooth](asset-workflow/reviews/metals-2026-12-01/alloy-scrap-v5-proof.png)

![Alloy Scrap: version 5, and version 6 with the break between two teeth, 60% wider](asset-workflow/reviews/metals-2026-12-01/alloy-scrap-v6-proof.png)

![Nickel: the 2D icon and the new one](asset-workflow/reviews/metals-2026-12-01/nickel-proof.png)

![Platinum Group Metals: the 2D icon and version 1](asset-workflow/reviews/metals-2026-12-01/platinum-group-metals-proof.png)

![Platinum Group Metals: the 2D icon, version 1 and version 2](asset-workflow/reviews/metals-2026-12-01/platinum-group-metals-v2-proof.png)

![Platinum Group Metals: the 2D icon, version 2 and version 3](asset-workflow/reviews/metals-2026-12-01/platinum-group-metals-v3-proof.png)

![Lithium: the approved mockup and version 1](asset-workflow/reviews/metals-2026-12-01/lithium-proof.png)

![Lithium: the approved mockup, version 1 and version 2](asset-workflow/reviews/metals-2026-12-01/lithium-v2-proof.png)

![Lithium: the approved mockup, version 2 and version 3](asset-workflow/reviews/metals-2026-12-01/lithium-v3-proof.png)

![Cobalt: the 2D icon and version 1](asset-workflow/reviews/metals-2026-12-01/cobalt-proof.png)

![Cobalt: the 2D icon, version 1 and version 2](asset-workflow/reviews/metals-2026-12-01/cobalt-v2-proof.png)

![Cobalt: the 2D icon, version 2 and version 3](asset-workflow/reviews/metals-2026-12-01/cobalt-v3-proof.png)

![Magnesium: the 2D icon and version 1](asset-workflow/reviews/metals-2026-12-01/magnesium-proof.png)

![Ferromanganese: the 2D icon and version 1](asset-workflow/reviews/metals-2026-12-01/ferromanganese-proof.png)

![Ferromanganese: the 2D icon, version 1 and version 2](asset-workflow/reviews/metals-2026-12-01/ferromanganese-v2-proof.png)

![Ferrochrome: the 2D icon and version 1](asset-workflow/reviews/metals-2026-12-01/ferrochrome-proof.png)

![Ferrochrome: the 2D icon, version 1 and version 2](asset-workflow/reviews/metals-2026-12-01/ferrochrome-v2-proof.png)

![Silicon: the 2D icon and version 1](asset-workflow/reviews/metals-2026-12-01/silicon-proof.png)

![Silicon: the 2D icon, version 1 and version 2](asset-workflow/reviews/metals-2026-12-01/silicon-v2-proof.png)

![Sodium Metal: the 2D icon and version 1](asset-workflow/reviews/metals-2026-12-01/sodium-metal-proof.png)

![Sodium Metal: the 2D icon, version 1 and version 2](asset-workflow/reviews/metals-2026-12-01/sodium-metal-v2-proof.png)

![Rare Earths: the 2D icon and version 1](asset-workflow/reviews/metals-2026-12-01/rare-earths-proof.png)

![Rare Earths: the 2D icon, version 1 and version 2](asset-workflow/reviews/metals-2026-12-01/rare-earths-v2-proof.png)

![Rare Earths: the 2D icon, version 2 and version 3](asset-workflow/reviews/metals-2026-12-01/rare-earths-v3-proof.png)

![Tungsten: the set's look-alikes](asset-workflow/reviews/metals-2026-12-01/tungsten-lookalikes.png)

![Tungsten: the 2D icon and two options](asset-workflow/reviews/metals-2026-12-01/tungsten-options.png)

![Tungsten Ore version 1, beside the banded bars and installed Tungsten](asset-workflow/reviews/metals-2026-12-01/tungsten-ore-proof.png)

### How the other metals travel

Agreed with the owner on 5 December (`goods.json` lists Slag as bulk, Calcium Carbide and Sodium Metal as
hazardous, and the rest as palletized):

- **On pallets** (the same half-size Euro pallet, 100 kg at most, three to a pickup): Molybdenum, Nickel,
  Platinum Group Metals, Lithium, Cobalt, Magnesium and Rare Earths carry their icons' main pieces;
  Ferromanganese, Ferrochrome and Silicon go in an open-topped bulk bag on a pallet, with new 3D lumps (the
  traced rocks only look right from their icon's view); Tantalum and Tungsten go as boxed goods in the shared
  freight crate with the icon printed on it.
- **Alloy Scrap**: one bin the size of the pickup's whole bay, with the scrap piled at random inside it
  (owner). It was filled to the pickup's old 300 kg payload, bin included, and stays at that (`SCRAP_FILL_KG`).
- **Calcium Carbide and Sodium Metal**: square steel drums with rounded corners, not round ones (owner).
- **Slag**: bulk, a loose heap. No prop for a bulk solid exists yet.

![Metal pallets, batch 1](asset-workflow/reviews/metals-2026-12-01/metal-pallets-batch1.png)

**Batch 1** (approved by the owner on 5 December and saved to `assets/goods/props/`, with each good's `_game.json` in its kit folder): `METAL_PALLETS_2`, `metal_pallet_2`, `round_piece` and
`flat_piece` in `game_export.py`, which now also reads `parts/metal_pieces.py` and `parts/crucible.py` for the
icons' measurements; Platinum Group Metals is a `METAL_PALLETS` pyramid. The older props rebuild
byte-identical (checked on Copper, Gold, Zinc, Lightweight and Flexible Alloy and Coal Gas).

| Good | On the pallet | Each | Pallet, loaded | Three pallets |
| --- | --- | --- | --- | --- |
| Molybdenum | 10 round bars in a strapped pyramid | 8.8 kg | 97.0 kg | 291 kg |
| Nickel | 24 rounds in 6 touching columns of 4 | 3.0 kg | 80.8 kg | 242 kg |
| Platinum Group Metals | 6 ingots in 2 pyramids, weighed as platinum | 13.9 kg | 92.8 kg | 278 kg |
| Lithium | 40 pink billets standing in 2 layers; it is light, so the pallet is full before it is heavy | 1.2 kg | 55.8 kg | 167 kg |
| Cobalt | 4 cut-corner plates in 2 stepped stacks, the icon's thickness | 20.5 kg | 91.6 kg | 275 kg |
| Magnesium | 12 of the icon's sloped bars in 2 layers | 6.8 kg | 91.3 kg | 274 kg |

![Metal pallets, batch 2](asset-workflow/reviews/metals-2026-12-01/metal-pallets-batch2.png)

**Batch 2** (approved by the owner on 5 December and saved like batch 1): `square_drum_pallet` (`SQUARE_DRUM`, `SQUARE_DRUMS`) and
`rare_earths_pallet` (`RARE_EARTHS_PALLET`, with `prism_piece` and `sack`) in `game_export.py`. The drums are on
pallets too, two to a pallet, so the 100 kg pallet and three-to-a-pickup layout hold for them as well. Both goods
react with water, so each drum carries the blue "dangerous when wet" diamond (UN class 4.3, flame and "4") under
a cream label with the formula. The older props and batch 1 rebuild byte-identical.

| Good | On the pallet | Each | Pallet, loaded | Three pallets |
| --- | --- | --- | --- | --- |
| Calcium Carbide | 2 square drums (0.38 m square, 0.50 m tall, rounded corners), slate steel with the lamp's brass lids, `CaC2` | 40 kg net, 45 kg filled | 99.5 kg | 299 kg |
| Sodium Metal | the same drums in the teal of its jar's cap, steel lids, `Na` | 40 kg net, 45 kg filled | 99.5 kg | 299 kg |
| Rare Earths | the icon's cube, sloped block and slab (0.28 m to an icon unit), each with its bolt, weighed as neodymium; its pink and ivory powders in 20 kg sacks of their own colour. No strap: over blocks of three heights it ran through the air | 4.1 to 20 kg | 85.1 kg | 255 kg |

![Metal pallets, batch 3](asset-workflow/reviews/metals-2026-12-01/metal-pallets-batch3.png)

**Batch 3** (approved by the owner and saved): `bulk_bag_pallet` (`BULK_BAG`, `BULK_LUMPS`, with `lump_shape` and
`ribbon`) in `game_export.py`. New 3D lumps are poured into an open woven bag on the pallet, with a hem and four
corner lifting loops. Each lump is dropped at the lowest of several places tried, leaning a little toward the
middle, and rests on whatever is under it (a resting-height map on a 1 cm grid), so nothing floats. Lumps are
added until the next would pass 85 kg. The bag's sides reach 80% of the pile's height, at least 0.10 m, so the
lumps show above them. At the farthest LOD the pile is one surface. The lumps are the same in every LOD.

| Good | Lumps | Lumps' weight | Pallet, loaded | Three pallets |
| --- | --- | --- | --- | --- |
| Ferromanganese | 42 rounded, slightly bent lumps like the icon's (rounded boxes, about 13 cm long) | 84.4 kg | 95.4 kg | 286 kg |
| Ferrochrome | 73 pale blue-grey broken lumps (convex hulls of random points), some facets pale | 83.7 kg | 94.7 kg | 284 kg |
| Silicon | 135 dark navy broken lumps with silver facets; silicon is light, so its pile is 0.37 m deep and its bag tall | 84.4 kg | 95.4 kg | 286 kg |

The first loops twisted through themselves on their tight bend; their webbing now lies across the bend. Blender's
sphere maker returns its faces in a different order on each run, so `lump_shape` sorts each lump's faces by
position, and every build comes out byte for byte the same.

![Metals, batch 4](asset-workflow/reviews/metals-2026-12-01/metal-loads-batch4.png)

**Batch 4** (approved by the owner and saved): the two loads that fill the whole bay, as one prop each at the bay's
middle (a new `bay` layout in `loads.py`, with the arches' measured profile `ARCH_PROFILE`, `arch_height` and the
bay's walls `BAY_WALLS`). In `game_export.py`: `scrap_bin` (`SCRAP_BIN`, `SCRAP_PIECES`) and `slag_heap` (`SLAG_HEAP`),
sharing `drop_pieces`, `tri_raster`, `lay_pieces` and `pile_surface`. Each piece is dropped onto a resting map on a
2 cm grid. Every cell under the piece and every corner it has count, so it comes down until its underside meets
what is already there and nothing floats or passes into anything else. Each prop is checked against the pickup's
own mesh: no triangle meets the pickup's at any LOD. The pickup was measured again by casting rays. Its sides stand
0.827 m from the middle, with pressed ribs every 0.1 m that reach in to 0.804 m. The arches' flanks start rising at
0.50 m out and their tops are 0.142 m high, from 1.00 to 1.85 m along the bay.

| Good | The load | Weight | On the pickup |
| --- | --- | --- | --- |
| Alloy Scrap | One olive steel bin (1.5 mm sheet, 75.5 kg) that fills the bay: 1.56 by 2.06 m, sides 0.32 m high with a lip and ribs, and a boxed hump over each wheel arch, open below. Inside, 57 pieces made again from the icon's three, at random: 35 bent, torn sheets with punched holes (3 mm), 13 cut bars with corners cut off, 9 broken pieces of gear. They fall about the middle into a heap 0.55 m high | 216.5 kg of scrap | 292.1 kg; drawn for a full payload |
| Slag | Loose, straight on the bay's floor: 91 chunky grey lumps (air-cooled slag, 2400 kg/m3), about a third with the icon's glassy teal crust and its rusty broken edge, settling over the arches too. A heap 0.37 m high | 289.2 kg | 289.2 kg; drawn for a full payload |

At the far LOD each pile is one surface that passes over everything under it. Two runs build byte-identical props,
and the older props still rebuild byte-identical.

**Tantalum and Tungsten** travel as boxed goods in the shared freight crate with their icons printed on it, as
agreed. Tantalum and Tungsten still need to be added to `CargoVisual.BOXED` to display their own labels.

The sheets below show version 1, before the owner's rule about filling the frame.

![Slag: the 2D icon and the new one](asset-workflow/reviews/metals-2026-12-01/slag-proof.png)

![Alloy Scrap: the 2D icon and the new one](asset-workflow/reviews/metals-2026-12-01/alloy-scrap-proof.png)

![Molybdenum: the draft, leaning or level](asset-workflow/reviews/metals-2026-12-01/molybdenum-proof.png)

![Tantalum: the draft and the new one](asset-workflow/reviews/metals-2026-12-01/tantalum-proof.png)

![Calcium Carbide: the 2D icon and the new one, with a lamp](asset-workflow/reviews/metals-2026-12-01/calcium-carbide-proof.png)

- **Which forms to show**: before building, each metal's real forms were looked up and compared with the
  other goods at 60 and 26 px. Thirteen were recommended to stay as they are. Molybdenum's draft looked like
  Rebar, Calcium Carbide looked like Coke, and Tantalum's draft did not show what it is for. Rebar is to become
  a mesh or bent bars later (owner). That has not been started.
- **Platinum Group Metals** is approved in the owner's icon list. Its picture changed after the AI icons were
  collected, so the copy here and its draft status are out of date.
- **Rocks** (`rb_rock` in `parts/rocks.py`) are traced from the 2D icon. Every corner also gets a depth, so each
  rock is a closed solid that stands on the ground. Tone edges are mesh edges, so they stay sharp. Dots
  stop just short of the next face. In version 1, Slag's outline overlapped its 2D icon's by 98%.
  `rb_refit` (a rock's `fit`) resizes and moves the traced points before the rock is built, so pits stay real
  hollows and the lines keep their width.
- **Slag version 3** (chosen by the owner) has nothing stretched. Its lump is turned 24 degrees at its original
  shape, and the chips are evenly bigger. In the picture, the lump looks propped on the right-hand chip,
  which is 2.5 times its size and hides the gap below the raised side. They do not touch: the lump's foot is
  on the ground further back, and runs back as it rises in the picture (`recedes`). `fit` has one size
  for both directions, so it cannot stretch a rock. Version 4, with a second spongy rock and the lump
  turned 14 degrees, was tried at the owner's request. Its code has been removed.
- **Alloy Scrap keeps version 2's shapes and view** (owner). The taller end on its sheet and its shorter
  bar are an exception to the rule against reshaping. Version 3 had the original shapes with the view
  turned. Its code has been removed. **In version 4 the two holes are side by side**, as the owner asked. In
  the 2D icon, the line through them is parallel to the sheet's front edge (19.0 degrees against 19.9). Their
  middles are half that edge's length apart, 45% of the way from it to the bend. The left one passed
  the edge of the dark patch under the sheet, and the background showed through, so the patch is bigger.
- **Alloy Scrap version 5** (owner, 3 December): you see what is under the sheet through its holes, as in the
  2D icon. Here that is the background. Each hole is projected along the view onto the ground and cut out of the
  dark patch (`rb_cut_shape`). The gear has a fracture that shows at 60 px (owner). A crack drawn on its
  surface was a 1 px line at that size, so the front tooth is broken right through. The break opens at the tip,
  and its walls are dark. A crack then runs on across the gear's top, down the hub's step and across its ring
  to the hole, with a pale edge on its lower right. At 60 px the tooth shows as two prongs, and a dark line
  runs up the gear. The tooth's cream edge stops each side of the break, so it does not bridge it.
- **Alloy Scrap version 6** (owner, 3 December; approved and installed): the break is between the two teeth that face us, not through
  a tooth, and 60% wider (0.31 across where it opens, from 0.20). It runs from the rim almost to the hub, so
  the crack on the gear's top is only a short piece, as wide as the break where they meet. A wider crack that
  started beyond the break's point stuck out sideways as a dark spike. The break's dark walls are found as the
  faces that lie on its outline. The dots on the gear's top stop either side of it, so none float over the gap.
- **Nickel** (`rb_nickel`, with the same round piece as Molybdenum's bars) is four equal rounds: two
  stacked at the back, one in front, and one leaning from the front one up onto the stack. `rb_nickel`
  works out its tilt, 23 degrees, from where it touches both, rounded edges included. The wavy light and
  cream rim on each top are the 2D icon's.
- **Platinum Group Metals** (`parts/crucible.py`, the owner's newer approved 2D icon) is a crucible, its lid
  and a small sloped bar. The crucible is turned from a profile, hollow, with a cream rim, a flat dark
  inside and two cream streaks on its lit side. The lid is the round piece from Nickel. It is slid toward
  the crucible until it touches it, its rounded edge included. The bar is the shared sloped ingot, slid
  back along its length until it clears the lid if it would cross it. The view, `crucible` (50 degrees
  round, 22 up), shows the bar's end on the left as the 2D icon does.
  - Version 1 stood the lid nearly upright in front of the crucible (turned 60 degrees to our left, leaning
    back 14 degrees), with a thin wall. The owner: the lid did not lean against the cup, and a crucible
    would be thicker.
  - Version 2 set the lid's face from how it looks in the 2D icon, so its face looked left and a little
    down and its top tipped toward the crucible; the wall went from 0.06 to 0.13, the floor to 0.16, and
    the rim got wider. The owner: in the mockup the lid leans against the crucible with one face angled
    toward the ground, aiming left, so it had to turn about 90 to 120 degrees.
  - Version 3 leans the lid like a plate on a wall. Its back is to the crucible and looks down and to the
    left, and its top rests on the crucible's rim. Its outer face is turned 65 degrees to our right and
    leans back 27 degrees. Turned further, that face goes into shadow and the lid turns dark, which the
    mockup's lit lid does not. The contact search also samples the rim's own corners, because the lid
    touches the rim where it is widest; without them the lid cut 0.001 into it. To fill the frame, the
    crucible is 1.09 times as tall as in the 2D icon, and the camera is a little higher. Approved and installed.
- **Lithium** (`parts/crucible.py`) has a new picture. Its 2D icon (an upright billet with a slice leaning
  on it) was dropped: the owner asked for a new image that shows lithium better and cannot be mistaken for
  another good.
  - A first Sunburst mockup (a tarnished bar with a bright cut end and a curl peeling off it) was turned down.
    The owner then sent a photo of three lithium billets and asked for that, in pink: unrealistic, but a
    gameplay cue, because every lithium good in the game is pink. The second mockup was approved, with three
    fixes: a stronger pink, fewer and straighter skin marks so they do not read as bark (Sawn Lumber is a
    good), and filling the frame. Briefs, the owner's photo and both mockup sheets are in
    `docs/asset-workflow/reviews/metals-2026-12-01/` (`lithium-brief*.md`, `lithium-owner-photo.png`,
    `lithium-mockup-v1.png`, `lithium-mockup-v2.png`); the mockups themselves are in `.asset-image/lithium/`.
  - Version 1: a tall billet stands in the middle. A big one lies on its side with its cut end toward us and
    turned 30 degrees to our left, and a small one lies in front; each is slid in until it touches the
    others (`rb_round_points`, `rb_in_round`). They are rounds from `rb_round_bar`. `metal_lithium` is pink,
    between the mockup and Lithium Salt. Its own view, `billets` (50 degrees round, 23 up), fills the frame.
    Its soft skin was one wavy edge between the lit and middle tones; the owner: the markings were not
    quite the same as the mockup's.
  - Version 2 copies the mockup's markings: on each billet, long flame-shaped marks with notched edges run
    along it, darker ones (the middle tone) on its lit side and lighter ones (the lit tone) on its middle
    side, some with a cream core, their notched edges set by a fixed seed. The cut ends and the upright's top carry two faint, wide diagonal bands, a
    little lighter than the end, as in the mockup.
  - The owner: use more angular, straight lines, almost lightning, or wedges at an angle. Version 3 draws
    every mark from straight lines (`marks` in `RB_LITHIUM`): zigzag bolts with a few sharp turns, pointed
    at both ends and slanting along the billet, and slanting wedges from a broad end to a point. The bolts'
    turns step only a little aside, so they read as almost lightning and not as the lightning-bolt
    symbol on Conductive Alloy. Approved and installed.
- **Cobalt** (`parts/metal_pieces.py`, `rb_cobalt`) is three thin cathode plates, each with one corner cut
  off, after its 2D icon: blue-grey tops, deep navy sides, and a cream line inside each top's front and
  left edges.
  - Version 1 made each lower plate bigger, so every plate rested fully on the one below (the Zinc rule).
    The owner: the plates should all be the same length and width, whatever the 2D icon shows.
  - Version 2: all three are 1 wide and 1.5 deep. Each steps back and to the left of the one below, as in
    the 2D icon (by 0.08 across and 0.17 back), so it overhangs it a little with its middle well over it.
    The 2D icon is wide (12.4 px gaps at 60 px); to fill the frame the plates are turned 64 degrees (their
    depth runs more steeply up the picture than the 2D icon's 45 degrees) and seen from 40 degrees up
    (`plates` view).
  - The owner: move each plate a little further to the top left of the one below. Version 3 steps each
    plate 0.23 left and 0.20 back of the one below (about three times as far left as before), turns them
    62 degrees, and sees them from 45 degrees up, to fill the frame. Approved and installed.
- **Magnesium** (`parts/metal_pieces.py`, `rb_magnesium`) is a long, slim sloped ingot (1 wide, 4.4 long)
  with two wavy cream grain lines on its top, and four clippings beside its visible long side, after the
  2D icon. Its clippings replaced a ribbon coil earlier, after a photo, so they stay clippings and not
  coils (a corkscrew version looked like Flexible Alloy's spring): `rb_curl` bends a strip about its
  lowest point so it lies flat, three of them gently and one rolled into a tube, bigger and a little
  curlier than the 2D icon's. Each one slides away from whatever it would cut into until it is clear.
  The 2D icon is wide (15.5 px gaps at 60 px), so its own view, `turnings` (28 degrees round, 34 up),
  turns the bar's near end toward us and it runs up the picture. Approved and installed.
- **Ferromanganese** (`parts/metal_pieces.py`, `rb_ferromanganese`, `rb_lump`) is three rounded, slab-like
  lumps, two on the ground and one lowered onto both, after the 2D icon. Each lump is a rounded box (a
  superellipsoid) made uneven by a fixed pattern, on a coarse grid so it has a few broad facets; each facet
  takes one of three greys, or bronze where the light is strongest, from a light value stored on the facet
  (`rb_stepped`, as Lead's plate). A fine grid with tones per face gave stair-stepped edges between tones,
  and a fine grid with smooth tones looked like pebbles. The 2D icon is wide (14.3 px gaps at 60 px), so the
  lumps are turned 66 degrees, running up the picture, seen from 44 degrees up (`lumps` view). The lower
  two sit left and a little back, and right and a little forward, of the top one's middle, so it rests on
  both.
  - The owner on version 1: the texture on the tops could not be seen; it needs undulations with a few kinks
    or crooked turns that catch the light, visible at least at 110 px. Version 2 raises three crooked ridges
    along each top (`ridges`): straight runs between five kinks that wander across it, fading out at its
    ends, on a finer grid. Its tones now go by the light at each point (`rb_stepped`): a flat top is a pale
    middle tone, slopes turned toward the light are lit and slopes turned away a step darker, so each ridge
    shows as a broken line of light beside a darker one, with bronze on the brightest bits. The top lump
    rests on the left one (0.006 apart) and is 0.02 above the right one. Approved and installed.
- **Ferrochrome** (`parts/metal_pieces.py`, `rb_ferrochrome`) is broken lumps in the 2D icon's pale
  blue-grey.
  - Version 1 built each lump as the convex hull of a fixed pattern of points, with flat-toned facets. The
    owner: they have none of the detail or texture of the mockup.
  - Version 2 is traced from the 2D icon with `rb_rock`, as Slag and Calcium Carbide, but automatically:
    `tools/goods_icons/trace_rock.py` splits the icon into its rocks by the ink between them, grows each a
    little into that ink (never into another rock), and splits each rock into flat regions of four tones
    (shade, middle, lit, bright) after a median filter, plus the dark lines inside it. The outlines are
    simplified (Douglas-Peucker) and stored as `RB_FERROCHROME_TRACE`. Each rock is a closed solid that
    looks like the icon from the `group` view: every ledge, notch and bright ridge of the picture is kept,
    with dots on its middle and shaded faces for grain. The big crag and its slab trace as one rock. To fill
    the frame (8.8 px gaps in the 2D icon), all rocks turn 13 degrees together and grow 1.1 times
    (`fit`); the left rock then slides back until it is clear of the front one. Approved and installed.
- **Silicon** (`parts/metal_pieces.py`, `rb_silicon`) is a broken lump traced from its 2D icon like
  Ferrochrome (both now go through `rb_traced_rocks`), and a polished wafer leaning against it. The tracer
  now takes five tones (`[62,85,140,195]`: deep, shade, middle, lit, bright), because this rock's shaded
  side has two darks; its colours are read off the icon's facets, and only its middle faces carry dots, so
  the dark facets stay flat. The wafer is a real thin disc (`rb_round_bar`): the ellipse it makes in the 2D
  icon (fitted from the traced wafer: its middle, axes and turn) gives its size and which way its face
  looks, so from the `group` view it lands where the picture has it. It is lifted so its rim clears the
  ground, then slid back along the ground, with its prints, until it rests on the rock; that moves it a
  little up the picture. The whole is turned 0.2 degrees to fill the frame.
  - The owner on version 1: maybe without the round plate, and more centred on the rock so it looks larger.
    Version 2 is the rock alone. `trace_rock.py ... hull` keeps only the biggest piece and fills it where
    the others hid it, out to its own convex outline, so the new lower-left edge is straight and its tones
    come from the facets beside it (here a broad dark underside). Its ground points must also lie within
    60 px of its lowest point (`foot`'s third number), or that new edge's upper end was taken for ground
    and pulled into a spike. The wafer's code is gone. Turned -2 degrees to fill the frame. Approved and
    installed.
- **Sodium Metal** (`parts/metal_pieces.py`, `rb_sodium_jar`) keeps its 2D icon's jar (owner): a
  wide-mouthed glass jar of pale blue oil (`oil_sodium`), a block of sodium on its floor, a cream band round
  the neck with "Na", and a teal ribbed cap (`cap_teal`, the kit's `rb_ribbed_cap`). Glass, oil and
  reflections are the kit's (`rb_clear_liquid`, `rb_strip`); the block is a solid on the floor in the tones it
  takes through the oil, slid toward the camera between the floor and the surface, as the kit draws
  things behind glass. The oil's far edge rises behind the narrow neck, so the band, lettering and cap are
  slid further forward. A lone upright jar is taller than it is wide: it is 5.5 px from the sides at 60 px
  (10.1 at 110), and the owner said not to worry about it; the 2D icon is 8.9.
  - Version 2 (owner: more irregular, angles and a few cuts): the block is a box with seven corners and
    edges sliced off by flat cuts at seeded angles (`cuts`). Its facets take tones by which way they look,
    as in the 2D icon: the top near white, cuts that face up pale, the end toward the left mid grey, and the
    front, right and underside dark.
- **Rare Earths** (`parts/metal_pieces.py`, `rb_rare_earths`) keeps its 2D icon's five samples: a green cube, a
  grey wedge (a tall block with a sloping top) and a blue slab as real solids (`rb_re_solid`: a cross-section
  drawn out along its length, rounded edges, a flat tone on each face by which way it looks, pale edges where
  they face us, dots growing toward each dotted face's right, and a cream shine), and an ivory and a pink
  powder heap traced from it like Ferrochrome. The ivory heap is traced with `trace_rock.py ... hull=2`, which
  fills that piece (not only the biggest) where the pink heap hid it; the filled edges are straight, so
  `rb_rough_ring` makes the long ones that face up ragged, moving points only outward. The tracer's dark rim
  along each heap's outline is only the ink and is dropped. The solids stand where the 2D icon puts them on the
  ground (`rb_ground_px`, in the frame `rb_rock` builds in). `rb_traced_rocks` now takes one tone set and one
  fit for each rock (a list), so the two heaps move on their own; Ferrochrome and Silicon rebuild
  pixel-identical. The 2D icon is wide (11.8 px gaps at 60), so the group is closer together: the pink heap
  further forward, the ivory heap and the cube further right, the slab tucked in, and a higher view
  (`samples`, 34 degrees). The heaps are shallow behind (`half` 0.10), and the ivory heap's hidden back still
  runs 0.055 into the wedge: powder piled against it.
  - Version 2 (owner: closer together, the silver wedge less sharp, and check the light on the metal pieces):
    the 2D icon's tones did not follow the kit's light (upper left, in front). The cube's left face gets light
    (0.46 of full) but was its darkest green, and its shaded right face (-0.31) lighter; the slab's front side
    (0.51) was paler than its lit top (0.83), and its top had dots. Each face now takes lit, mid or dark by how
    much light it gets (above 0.70, above 0.20, else), and only faces under 0.60 carry dots, denser the less
    light. A rounded edge is pale only on its lighter half, and only where a lit top meets a side we see that
    faces the light (the cube's and slab's front-left top edges, the wedge's front crease), never at the
    outline or at a corner; the edge's two faces are found from how its normal turns between them. The shines
    are drawn on each top as we see it, so all three run the same way. The wedge's edges are rounded at 0.045
    in four steps (the others 0.010) and its top slopes less (0.50 to 0.78 high). The cube and slab moved in
    against the wedge. The ivory heap's hidden back runs 0.063 into the wedge.
  - Version 3 (owner: the top less acute): the wedge's top slopes 23 degrees, not 35 (0.57 to 0.74 high), so
    the corner where it meets the back is less sharp. Approved and installed.
- **Tungsten** (`parts/metal_pieces.py`, `rb_tungsten`). The 2D icon (a long rough crystal bar with a rainbow
  band and a long coiled filament) was researched before building (owner): its rainbow tint is already on
  Durable Alloy and High Temperature Alloy, its coil reads like Wire's and Lighting's, and as a thin shallow
  diagonal it is weak at 26 px. Tungsten is sold as sintered bars, rods, wire, TIG welding electrodes
  (colour-coded tips; green is pure tungsten), crystal bars (the owner's photo) and dense cubes. The owner
  asked for two options, chosen by `RB_TUNGSTEN['form']` (each with its own view), then took both: the fan
  is Tungsten (approved and installed), and the bars, with specks of colour on the crystals in place of the
  band, are Tungsten Ore (`tungsten_ore`, `'options': {'form': 'bars'}`):
  - `electrodes` (view `rod`, 55 degrees): four TIG electrodes fanned out from their ground points at the
    lower left, green-painted ends at the upper right; thin (about 20 to 1), a cream glint so they read as
    polished metal rather than pencils.
  - `bars` (view `crystal_bars`, 45 degrees): two rough crystal bars after the photo, shorter and thicker
    (about 4 to 1): pitted, boxy bodies with angular crystal clusters fused on (MANIFOLD boolean union), never
    on their undersides, which are flattened a hair to lie on; one bright, one with the heat tint and darker
    past it. The front bar slides sideways until clear of the other's crystals.
  - Tungsten Ore version 1: no band; 45% of the crystals carry one heat-tint hue (orange, purple or blue) on 40%
    of their facets. Each crystal's facets keep their material through the fuse (`material_mode`
    'TRANSFER'), and degenerate slivers the fuse leaves are dissolved. One body is pewter, one steel; turned 74
    degrees to fill the frame. `tungsten_ore` is not a good in `data/catalog/goods.json`, and the ore session
    has a different Tungsten Ore picked (wolframite and quartz crystals, in its own worktree), not installed.
    Approved; saved in `art_source/goods_icons/kit/tungsten_ore/` (512, 2048, metrics), not in `assets/goods`.
- **The round piece folded back on itself** when it is thin: its straight part started at a sixteenth of
  its length, inside the rounded edge. The lid sank 0.006 into the ground. `rb_round_bar` has a `between`
  option that keeps the straight part between the rounded edges, and the lid uses it. Fixing it for all
  would change the approved Nickel icon (16% of its pixels), so Nickel and Molybdenum keep the old shape.
- **Faces must point outward.** Blender's normal fix turned a whole round inward, so its top took the dim
  tone. `rb_round_bar` now checks. The traced rocks also faced inward. This did not show in the icons, but
  could make props look inside out, so `rb_rock` now checks too. The approved icons did not change.
- **Version 2 fills the frame**, so its proportions are square and not those of the 2D icons: they were 1.56
  times as wide as high for Slag, 1.27 for Alloy Scrap and Tantalum, 1.51 for Molybdenum and 1.55 for
  Calcium Carbide. Slag's lump is 1.5 times taller, and its chips are bigger and further
  forward. Calcium Carbide's lumps are closer together, and the big one is 1.46 times larger, so all
  three show beside the lamp. Alloy Scrap has a taller flap, a shorter bar, and a camera turned 8
  degrees and raised to 44. Tantalum's camera and Molybdenum's bars are turned a few degrees. The
  largest gap is 4.98 px, on the 2048 px masters. Compare gaps before rounding: 5.04 px shows as 5.0.
- **Slag's pits** are real round hollows. A point in one is lit if a line from it toward the light leaves
  through the opening. Shallow hollows gave a straight edge between light and dark, so each pit looked
  like a cut disc. Deeper ones (1.45 times their radius) give a curved shadow.
- **Alloy Scrap** (`parts/scrap.py`) has three real objects, placed from the 2D icon's corners. Its three
  pieces fit no single camera, so the `scrap` view is a compromise. The gear has to be broken where
  the bar is. The sheet is bent along its length and lowered until it rests on the gear's hub and the
  bar. Its two holes were apart at first, because side by side they looked like eyes, but the owner wants them
  as in the 2D icon. The flat
  navy patch under it is only for the icon, so leave it out of the prop.
- **Molybdenum** (`parts/metal_pieces.py`) has two bars from top left to bottom right, and a third leaning
  on both (owner). A straight bar on two equally thick ones lies level, so the back bar is thicker. The
  third bar rises 25 degrees and has one end on the ground. The owner chose this over equal bars
  with the third one level. That version has been removed, and the result did not change.
- **Tantalum** is its draft's block with two tantalum capacitors on top (the owner asked to try this).
  The draft is seen from 34 degrees round and 15 up. The `block_low` view is 29 round, to fill the frame, and 27 up, so that the top and
  all four legs show. Each capacitor rests on its body and the tips of its legs.
- **Calcium Carbide** (`parts/carbide.py`) is its three lumps and a miner's carbide lamp (owner). The lamp
  is smaller than the pile. It has no dots, because they looked like dirt. The reflector must stay
  clear of the grip ring, which poked through it at first. The ring shares the left lump's part
  label, because only seven are allowed and the two are far apart.
- **Checking contact**: the mesh checks do not find pieces that cut into each other, or that float.
  Check the saved scenes for crossing faces, gaps and the lowest points. This found the sheet
  0.001 units into the hub, the leaning bar 0.01 off the ground, and two lumps that met out of sight.
- **Older icons**: after version 1, all 44 saved icons were built again and matched their files pixel for
  pixel. After version 2 and the exporter's gap check, all 44 were exported again from those renders, and
  four were fully rebuilt. They all matched. After the check's rounding was fixed, Copper was exported
  once more and matched. After Slag version 3 and Nickel, all 44 were fully rebuilt and matched again, and
  so did the other four approved icons from this group. After Slag version 4 and Alloy Scrap version 3, whose
  only change to the standard is Alloy Scrap's own view, eight saved icons were rebuilt and matched. Those two
  versions were then dropped, and the restored code gave Slag version 3 and the saved Alloy Scrap version 2
  pixel for pixel. The headless import had no errors with Nickel and Slag version 3. No names clash. The headless import finished with no errors and imported all
  five new icons. The props have not been exported again yet.
- **Ink blobs** in the middle of a part mean that another part shows through a gap. Look for it in
  `<good>_raw_id.png`.

## The liquids

The 16 catalogue liquids, built from their approved AI icons in families (plan:
[liquids-2026-12-05/plan.md](asset-workflow/reviews/liquids-2026-12-05/plan.md)). The owner asked for physically
real shapes in the WPA look, without copying a reference's bad angles or illogical placements (5 December). Builders
are in `goods/liquids.py` (`RB_LIQUID_GOODS`).

![Diesel: the AI icon, version 1 and the approved version 2](asset-workflow/reviews/liquids-2026-12-05/diesel-v2.png)

**Diesel** (approved 5 December, `diesel_v2`): one yellow jerry can (`parts/jerrycan.py`, `RB_JERRYCAN`, view
`jerrycan`, 26 degrees round and 16 up). It is 165 mm deep for 345 mm wide, so 0.478 of its width.

- **Shape:** well-rounded corners seen head on, and rounded edges round the broad sides. The top front corner is
  cut off at 45 degrees, and an ivory ribbed screw cap stands square to that face on a short neck. One thick handle
  runs along the top at the back end. A weld seam runs down the narrow end.
- **Pressing:** an X whose arms start well in from the corners and meet a pressed square in the middle. A raised
  island inside the square gives it its own walls. Thin ink lines follow the pressing's rim, and the light catches
  its upper-left walls.
- **Version 1** was a real 20 L steel can with three handles and a cam-lever cap, two to the icon so that it filled
  the square frame. The owner chose the AI icon's design instead: one can, one handle, a smaller X with a square in
  the middle, rounder corners, and an angled corner for the cap.
- **Frame:** a single upright can is about 1.4 times as tall as it is wide, so it leaves 9.6 px at each side at
  60 px. That breaks the 2 px rule, and the owner accepted it in exchange for a single can.

![Kerosene: the AI icon, version 2 and the approved version 3](asset-workflow/reviews/liquids-2026-12-05/kerosene-v3.png)

**Kerosene** (approved 6 December, `kerosene_v3`): a round steel safety can (`parts/safety_can.py`,
`RB_SAFETY_CAN`, view `raised`), the Type I can whose spout has a spring lid.

- **Body:** a wall 0.85 of the can's width, a domed top, and rolled beads at the foot and at the seam.
- **Colour:** cobalt blue (`enamel_cobalt`, measured off the AI icon), the usual colour for kerosene cans.
- **Handle:** one flat strap over the top, each foot bent out into a tab riveted to the dome.
- **Lid clamp:** the real mechanism, as the AI draws it. A yellow lever pivots on a pin between two bracket ears
  beside the spout, with the pin's cream head on the front ear. Its short front end is joined to the middle of the
  lid by a stem, so pressing its long end, under the thumb of the hand on the handle, lifts the lid.
- **Label:** a cream panel with an inked edge and the fuel-gas flame, filling the label's height.
- **Earlier versions:** the owner rejected version 1 on its colour (royal blue), its round-tube handle with no
  visible fixing, and its lever, which rested on the lid without a clamp. Version 2 fixed those; version 3 enlarged
  the flame.
- **Frame:** about 10 px at each side at 60 px, as a single upright can.

![Solvent: the AI icon, version 1 and the approved version 2](asset-workflow/reviews/liquids-2026-12-05/solvent-v2.png)

**Solvent** (approved 6 December, `solvent_v2`): a rectangular tinplate can of the F-style kind paint thinner comes
in, the 1 gallon size (6.5 x 4.25 x 9.75 in; `parts/tin_can.py`, `RB_TIN`, view `tin`, 14 degrees round and 15 up).

- **Colours** (all measured off the AI icon): a dark teal painted body (`tin_teal`), gold lacquered double seams at
  the top and bottom and a gold screw cap (`tin_gold`), and a top of bare tinplate (`tin_plate`). The owner asked for
  the top's colour in version 1, which had left it teal.
- **Details:** rounded upright edges; the top sits a little below its seam; the cap stands on a short spout near the
  front left corner, with dark grip grooves.
- **Label:** a cream panel with an inked edge, a large drop with a cream shine on its lit side, and a heavy brush
  stroke with two dashes under it.
- **Frame:** about 11 px at each side at 60 px, as a single upright tin.

![The fuel cans' barrels on the pickup](asset-workflow/reviews/liquids-2026-12-05/fuel-barrels.png)

**How the fuel cans travel** (approved 6 December, saved): in barrels, not their own cans. `FUEL_BARRELS` in
`game_export.py` gives each one `steel_drum`, which now also takes a `top` colour (the lid and the inside of the top
rim) and `band=None` for a plain wall. The other barrel goods rebuild byte-identical. They load six to a pickup like
the other barrel goods. Six full 200 litre drums are about a tonne; see [Weights](#weights).

| Good | Barrel |
| --- | --- |
| Diesel | yellow, a plain steel top, a navy droplet, no label (following the owner's scheme for the other two) |
| Kerosene | cobalt blue, a yellow top and a yellow droplet (`drop_yellow`) on its middle, no label (owner) |
| Solvent | its tin's teal and a brassy top like the tin's (owner), and a cream band with a navy droplet like its label |

![Tar: the AI icon and the approved version 1](asset-workflow/reviews/liquids-2026-12-05/tar-v1.png)

**Tar** (approved 6 December, `tar_v1`): a galvanised steel bucket full of tar (`parts/tar_bucket.py`,
`RB_TAR_BUCKET`, view `bucket`, head on and 28 degrees up), the 10 litre size: about 30 cm across the top, 22 cm
across the foot and 26 cm tall.

- **Bucket:** a rolled rim and two pressed beads, their crests inked; greys measured off the AI icon (`galvanised`).
- **Tar:** to 3 cm under the rim, glossy black (`tar_black`, measured), with two cream crescent reflections. The tar
  carries no dots, like the AI's; dots on the black came out pale.
- **Drip:** over the rolled rim and down the outside wall to a drop, its sections turning from facing up on the tar
  to facing out on the wall.
- **Handle:** a wire bail on riveted ears at the sides. The build swings it down until it meets the tapered wall, so
  it rests where gravity leaves it.
- **Blob:** a small flat blob of tar on the ground beside it.
- **Frame:** the bucket and blob together fill the square, at 1.5 px to the sides and 2.0 px to the top and bottom.

![Vacuum Residue: the AI icon, version 1 and the approved version 2](asset-workflow/reviews/liquids-2026-12-05/vacuum-residue-v2.png)

**Vacuum Residue** (approved 6 December, `vacuum_residue_v2`): a dark steel saucepan, about 16 cm across and 6.5 cm
deep, full to the brim of the thick residue left at the bottom of the vacuum column (`parts/saucepan.py`,
`RB_SAUCEPAN`, view `pan`, 38 degrees up). Colours measured off the AI icon: `pan_steel`, `residue_brown`.

- **Spill:** one smooth, thick sheet of residue laid over what it flowed across. It rises out of the surface with no
  ridge, curves over the rolled lip and lies flat down the outside wall, with a straight side and a round foot. It is
  a closed solid (top, an underside on the surfaces it covers, and thin edge walls), because the kit checks that every
  part is. A thin cream crescent marks where it turns over the lip's edge.
- **Residue:** one flat brown, as in the AI icon, with no dots.
- **Edge light:** a cream band round the top of the rolled lip; on the handle, a cream band along its lit edge and
  round its fully rounded end, a thin light line along the far edge, and an inked rim round the real hang hole.
- **Version 1** was rejected: its spill was a lumpy tube and the rim and handle had no edge light. The lesson: compare
  close crops of the reference's key features before sending a version.
- **Frame:** the handle is turned to 130 degrees round from screen right so the pan and handle fill the square
  (1.5 px and 1.9 px).

![Oil Waste: the AI icon and the approved version 1](asset-workflow/reviews/liquids-2026-12-05/oil-waste-v1.png)

**Oil Waste** (approved 6 December, `oil_waste_v1`): a pressed steel oil drain pan of used oil (`parts/drain_pan.py`,
`RB_DRAIN_PAN`, view `tray`, turned 14 degrees and 40 up), about 40 x 30 x 10 cm.

- **Pan:** cut-off corners, walls sloping out to a flat turned-out rim, one flat blue (`tray_blue`, measured off the
  AI icon) with no dots, as in the AI. A cream band runs round the rim's inner edge.
- **Notch:** a V pouring notch in the middle of the front rim. The oil stands 1.2 cm under its bottom: any higher and
  it would run out.
- **Slots:** pressed slots stiffen the long walls, drawn as inked arches with their ends turning down: two on the
  outer front wall, one on the inner back wall above the oil.
- **Oil:** dark and flat (`oil_used`), with an amber sheen (`oil_sheen`) swirling in from the back wall to a tail, and
  a cream highlight at the back left.
- **Frame:** about 11 px above and below at 60 px. A shallow tray cannot fill a square without a near top-down view;
  turned 38 degrees and seen from 60 degrees up it still missed by 6 px and no longer looked like the AI icon.

![Lubricant: the AI icon, version 1 and the approved version 2](asset-workflow/reviews/liquids-2026-12-05/lubricant-v2.png)

**Lubricant** (approved 6 December, `lubricant_v1`): a green steel pump oiler (`parts/oil_can.py`, `RB_OIL_CAN`, view
`raised`), tipped 32 degrees to pour, as it is held in use.

- **Can:** a domed shoulder, one green (`oiler_green`) in three tones, with a loop handle on the side away from the
  spout. A wide rolled ring runs round the foot and a raised ring where the wall meets the shoulder, each its own
  inked part with a cream light line; a broad cream band lights the shoulder and cream glints run down the lit wall.
- **Pump:** a brass (`oiler_brass`) knurled collar, pump head, plunger and mushroom button.
- **Spout:** long and tapered, leaving the pump head's side, its opening inked at the tip.
- **Stream:** a thin stream of oil (`oil_stream`) leaves the tip along the spout and falls away in a gravity curve.
- **Version 1** had no rings at the foot and shoulder and no light on the shoulder; the owner asked for the AI's.
- **Frame:** about 10 px above and below at 60 px: a tipped can with a long spout is wider than it is tall.

![The heavy oils' props, close and on the pickup](asset-workflow/reviews/liquids-2026-12-05/heavy-oils-props.png)

**How the heavy oils travel** (approved 6 December, saved): `HEAVY_OIL_BARRELS` and `OIL_CANS` in `game_export.py`.
The canister now takes `mark={'drop': (fill, highlight)}`: a cream label band with a droplet on it in place of a
formula. Two drum colours are new in the palette, `drum_brown` and `drum_black`. The drums load six to a pickup and
the cans 93, like the other drum and canister goods.

| Good | Prop |
| --- | --- |
| Tar | a black drum and lid, a dark droplet edged in cream (mine: the owner named the other three) |
| Vacuum Residue | a plain brown drum, a steel top, a dark droplet (owner: brown drums) |
| Oil Waste | the same brown drum with a cream band and rust (owner: brown; the band and rust, mine, tell it apart) |
| Lubricant | a green plastic canister like the sodium hydroxide one (owner), a brass cap and an amber droplet on its label |

The canister's export differs slightly from run to run (a few vertices), as it did before this change, so the saved
Lubricant files are the reviewed ones, not a rebuild. The drums rebuild byte-identical.

![Milk: the AI icon and the approved version 1](asset-workflow/reviews/liquids-2026-12-05/milk-v1.png)

**Milk** (approved 6 December, `milk_v1`): a glass milk bottle and a tumbler of milk (`parts/milk_bottle.py`,
`RB_MILK_BOTTLE`, view `front`).

- **Bottle:** squat, a third of a pint, its outline read off the AI icon: straight body, long shoulder, neck. Glass in
  `glass_bottle`, cream light on the neck and foot.
- **Cap:** a blue (`cap_milk`) crimped crown cap with 21 pleats, inked folds along its lower edge and a cream glint.
- **Milk:** into the shoulder, three tones (`milk`) with its top in `milk_top` and cream streaks down the left. It is
  drawn in front of the glass shell, as the other glass goods' liquids are.
- **Tumbler:** tapered, three-quarters full, with a thick base and its inner rim inked all round. It stands 0.66 D in
  front of the bottle so the two do not pass through each other, then is slid toward the camera past the bottle's
  milk so it draws in front; the camera is orthographic, so it does not move in the picture.
- **No dots,** as in the AI icon. **Frame:** about 10 px at each side at 60 px; the AI icon is as narrow.

![Vinegar: the AI icon and the approved version 1](asset-workflow/reviews/liquids-2026-12-05/vinegar-v1.png)

**Vinegar** (approved 7 December, `vinegar_v1`): a bottle of red wine vinegar with a bottle of cider vinegar in front
of it (`parts/vinegar_bottles.py`, `RB_VINEGAR`, view `front`).

- **Bottles:** the outlines are read off the AI icon. The red one is tall, with a long tapering shoulder, a bead
  under a wine-red (`cap_wine`) screw cap. The amber one is a round-shouldered Boston round, 1.15 times as wide, with
  a gold (`cap_gold`) cap. The glass is clear (`glass_clear`, grey as in the AI icon) and shows only above the
  liquid; below that the vinegar reaches the outline.
- **Vinegar:** filled into the neck (`vinegar_red`) and into the shoulder (`vinegar_amber`). Each has a flat top
  (`*_top`), a shade-coloured line at its front edge (`*_edge`) and light strips down the left (`*_glint`; cream
  above the amber's label).
- **Labels:** cream paper bands (`label_paper`) on the bottle's own part label, so no ink line is drawn round them.
  The grapes, apple, stems and leaves are traced off the AI icon (`parts/prints_vinegar.json`, label coordinates) and
  printed flat.
- **Shade:** one flat band down the right of each liquid, label and cap, in the material's shade tone, starting where
  the AI icon's starts (22 to 44 degrees right of centre).
- **Placement:** the amber bottle stands 0.42 D in front, not the AI icon's 0.25, so the bottles do not pass through
  each other. Everything of it is then slid 6.0 toward the camera, as Milk's tumbler is.
- **No dots,** as in the AI icon. **Frame:** 12 px at each side at 60 px (AI icon: 14).

![Vegetable Oil: the AI icon and the approved version 1](asset-workflow/reviews/liquids-2026-12-05/vegetable-oil-v1.png)

**Vegetable Oil** (approved 7 December, `vegetable_oil_v1`): a clear glass bottle of golden oil
(`parts/oil_bottle.py`, `RB_OIL_BOTTLE`, view `front`), built with Vinegar's bottle. That bottle is now a shared
function, `rb_label_bottle` in `parts/vinegar_bottles.py`, and Vinegar still builds byte-identical.

- **Bottle:** the outline is read off the AI icon: a straight body, a round shoulder and a short neck under a
  knurled olive cap (`cap_olive`). The cap has 28 dark ribs (`cap_olive_rib`; those facing the camera are drawn) and a
  pale glint on its top.
- **Oil:** `oil_veg`, filled to where the shoulder meets the neck. Down the right it has a half-shade band
  (`oil_veg_deep`) from 28 degrees and the shade from 47. The same half-shade runs down the left edge and across the
  foot. A cream wedge sits on the lit shoulder.
- **Base:** the raised bottom (punt) shows through the oil as a pale oval (`oil_veg_base`). It lies inside the oil,
  so it is slid toward the camera past the oil's front.
- **Label:** `label_paper`, the same paper as Vinegar's. The sunflower (`sunflower_petal`, `sunflower_centre`) is
  traced off the AI icon into `parts/prints_vegetable_oil.json`.
- **No dots,** as in the AI icon. **Frame:** 17 px at each side at 60 px (AI icon: 19); it is one upright bottle.

![Carbonated Beverage: the AI icon and the approved version 1](asset-workflow/reviews/liquids-2026-12-05/carbonated-beverage-v1.png)

**Carbonated Beverage** (approved 7 December, `carbonated_beverage_v1`): two crown-capped glass bottles of soda and a
red drinks can (`parts/soda.py`, `RB_SODA`, view `front`).

- **Placement:** read off where the three stand in the AI icon (bottle widths D, the orange bottle's being 1): the
  clear bottle 0.31 D behind the orange, the can 1.03 D in front. Nothing intersects.
- **Orange bottle:** a stubby, slightly waisted bottle (outline read off the AI icon) filled into the shoulder with
  `soda_orange`; two cream-lit pieces down its left, a shade band from 38 degrees and a darker foot band. Cream crown
  cap (`cap_cream`).
- **Clear bottle:** taller, with a long sloping shoulder, filled with `soda_clear`. It has the AI icon's three
  bubbles (a disc with a cream glint crescent and a dark shadow on its lower right), a dark back-edge line at the
  surface and the thick glass foot showing through. Pale teal crown cap (`cap_soda_teal`; `cap_teal` was already
  Sodium Metal's).
- **Glass:** the bottles are flat `soda_glass` with the liquid lathe slid 1.2 toward the camera, as in Milk; the
  shade, rim and light strips sit on the liquid's front, the neck strips on the glass.
- **Caps:** Milk's crown cap (`rb_crown_cap`): 21 ink folds round a flat skirt, a cream glint arc on the top.
- **Can:** a mini can 1.5 D tall (`can_red`, flat lit with shade, rim, light and flare strips), a cream band whose
  path is traced off the AI icon (lit before 34 degrees, shaded after), a bare aluminium bottom, a seamed lid
  (`can_rim`, `can_lid`, `can_lid_dark`) and a ring pull printed on the lid. The AI icon draws the can from about
  23 degrees; here it shares the 10-degree camera, so its lid is a thin ellipse.
- **No dots,** as in the AI icon. **Frame:** 11 px at each side at 60 px (AI icon: 14).

![Beer: the AI icon and the approved version 2](asset-workflow/reviews/liquids-2026-12-05/beer-v2.png)

**Beer** (approved 8 December, `beer_v2`): an opened green drinks can behind a panelled glass mug of beer with a head
of foam (`parts/beer.py`, `RB_BEER`, view `front`).

- **Can:** Carbonated Beverage's can (`rb_soda_can`, now with a paint, extra strips, an optional band and an opened
  mouth printed on the lid), painted `can_green` with pale glints. Version 1 kept the AI icon's tall can; the owner
  asked for it 25% shorter, so it is 1.8 can widths tall (the bottom, neck and lid unchanged).
- **Mug:** a glass cup lathe (`beer_glass`) with the beer lathe slid 1.2 toward the camera, eight panels with dark
  ridges, a thick base with a pale light, a top band, a lip strip and side glints. The handle is a sweep along a D
  path with a cream streak on its camera-facing side.
- **Placement:** the mug stands in front of the can with its foot 0.026 can widths clear of it. To fill the frame
  after the can was shortened, the mug moved left (overlapping more of the can on screen) and turned 30 degrees, so
  the handle points back to the right. Nothing was stretched.
- **Foam:** a squashed cake over the rim and five lathe caps cut at the rim (the left one runs down over the glass as
  a drip). Two-step `rb_foam_soft`, with the lit tone only on the front-left lobe; the foam is slid 2.5 so it draws
  over the can. It mounds lower than in the AI icon, so it sits on the beer rather than floating.
- **No dots,** as in the AI icon. **Frame:** 1.5 px at the sides and 1.9 at top and bottom at 60 px.

![Wine: the AI icon and the approved version 1](asset-workflow/reviews/liquids-2026-12-05/wine-v1.png)

**Wine** (approved 8 December, `wine_v1`): a green wine bottle with a red foil capsule and a plain cream label, and a
stemmed glass of red wine in front of it to the right (`parts/wine.py`, `RB_WINE`, view `front`).

- **Placement:** the glass stands 0.82 bottle widths in front of the bottle, read off how much lower its foot stands
  in the AI icon; its bowl clears the bottle by 0.07 D.
- **Bottle:** opaque olive glass (`wine_bottle`), a navy shade band (`wine_bottle_shade`) from about 19 degrees with
  a lit rim beyond it, and a light down the left: pale (`wine_bottle_glint`) below the label, cream above, widening
  over the shoulder as in the AI icon. Only the shoulder of the profile is smoothed: run through the long straight
  body, the Catmull-Rom curve overshoots and leaves a seam across the strips.
- **Capsule:** a foil sleeve over the neck and a wider top over the lip (`capsule_red`), a pink glint, its shade,
  and a thin shadow under the top's overhang. Its own part, so it is outlined.
- **Label:** plain cream paper wrapped 52 degrees round each side of the front, its own part so it is outlined, with
  its shade from 15 degrees. Its right end is hidden by the glass.
- **Glass:** a thin shell (`wine_glass`) with the wine lathe slid 1.2 toward the camera, 0.018 D short of the wall so
  the glass shows at its edges. The wine has a flat lighter surface, a shade whose edge curves round the bowl and a
  red glint. The glass's broad left glint is cream above the wine's far edge and pink (`wine_top_glint`) where the
  wine's surface shows through it, as in the AI icon. The far side, the lip, the thick bottom of the bowl, the stem
  and the foot carry cream or pale light.
- **No dots,** as in the AI icon. **Frame:** 14.8 px at each side at 60 px (AI icon: about 13.5); it is one tall
  bottle.

![Water: the approved mockup and the approved version 1](asset-workflow/reviews/liquids-2026-12-05/water-v1.png)

**Water** (approved 8 December, `water_v1`): three water droplets, a big one in front and two smaller ones behind it
to either side (`parts/droplets.py`, `RB_DROPLETS`, view `front`). Built from an approved Sunburst mockup
([water-mockup-v2.png](asset-workflow/reviews/liquids-2026-12-05/water-mockup-v2.png)): Water has no AI icon.

- **Shape:** upright solids of revolution at the mockup's sizes (0.69 and 0.62 of the front one) and places, the two
  behind 0.8 D further back, so nothing passes through anything; moved 0.012 D further out than in the mockup to fill
  the frame's width. The outline is a curve fitted to the mockup's (a half ellipse below the widest point, then
  r = 0.5 cos(90 deg x s) ** 1.33 to the point): the measured points' small bumps rippled the tone edges.
- **Tones:** three flat tones by the cosine between the surface normal and the set's light, worked out in the
  material (`rb_droplet_toon`), not from the renderer's lighting, whose ambient term is noisy enough to break up a
  toon edge on a smooth round surface. Edges at cosines 0.23 and 0.62 on the front droplet (0.74 behind), where the
  mockup's fall; the two behind are a shade darker (`water_back_*`).
- **Glints:** the mockup's cream highlights, traced into `parts/prints_water.json` in each droplet's screen
  coordinates and laid flat just in front of it.
- **No dots;** the set's line weights, thinner than the mockup's. **Frame:** 1.9 px at the sides and 1.5 at top and
  bottom at 60 px.

![Bottled Water: the approved mockup and the approved version 2](asset-workflow/reviews/liquids-2026-12-05/bottled-water-v2.png)

**Bottled Water** (approved 8 December, `bottled_water_v2`): a big water-cooler bottle of clear pale blue plastic, three
moulded rings round its body, full of water into the shoulder, under a blue ribbed cap (`parts/water_bottle.py`,
`RB_WATER_BOTTLE`, view `front`). Built from the approved Sunburst mockup
([water-mockup-v1.png](asset-workflow/reviews/liquids-2026-12-05/water-mockup-v1.png)), first drawn for Water; the
owner gave it to Bottled Water, which until now had only the game's code-drawn silhouette.

- **Shape:** one lathe, its profile read off the mockup's outline, with the rings as bumps on it; the rings are evenly
  spaced (the mockup's are not). The owner asked for a thinner bottle than the mockup's (version 2): the body is made
  0.33 D taller between the bottom ring and the shoulder (`'taller'`, `rb_water_bottle_taller`), the rings spread
  over it, and the shoulder, neck, collar and cap kept as they were; width to height 0.52 to 0.46.
- **Plastic and water:** the plastic is flat in the colour of the air behind it; the water is a lathe a wall's
  thickness inside it, drawn in front of it, with a pale top, a darker meniscus along its front edge and round the
  back of its surface. Every band on the plastic (the light down the left, the cream stripe, the shade and lit rim
  down the right, the rings' lines, lit tops and faces) is drawn in front of the water. The bottom ring and the water
  below it are darker, as in the mockup.
- **Rings seen through:** the back of each ring shows through the bottle as a darker band arching over the front one
  (on the front, raised by twice the 10 degree sag); the mockup draws it under the lower two rings only.
- **Cap:** its own part, so it is outlined; a light band on its left, its shade from 10 degrees right, a pale rim
  along its top edge, and its ribs as grooves narrowing to a point.
- **No dots;** the set's line weights. **Frame:** 17 px at each side at 60 px; it is one tall bottle, like Wine.

![Ultrapure Water: the approved mockup and the approved version 1](asset-workflow/reviews/liquids-2026-12-05/ultrapure-water-v1.png)

**Ultrapure Water** (approved 8 December, `ultrapure_water_v1`): a laboratory wash bottle of frosted white plastic,
a little over half full of clear water, under a ribbed blue screw cap, with a dip tube inside and a bent spout
(`parts/wash_bottle.py`, `RB_WASH_BOTTLE`, view `front`). Built from an approved Sunburst mockup
([ultrapure-water-mockup-v1.png](asset-workflow/reviews/liquids-2026-12-05/ultrapure-water-mockup-v1.png)):
Ultrapure Water has no AI icon.

- **Shape:** one lathe, its shoulder and neck read off the mockup's outline, with a rounded foot. The dip tube runs
  on the bottle's axis from inside the cap to just above the floor. The spout rises from a small raised fitting in
  the middle of the cap, bends over and runs down and to the right. Its path is set where the mockup draws it on the
  screen, and it turns 45 degrees toward the camera as it reaches out, so the bore of its cut tip shows (the mockup
  shows it; a spout square to the camera would hide it).
- **Drawing order:** the plastic is flat in its frosted colour. The water is a lathe a wall's thickness inside it.
  The tones on the plastic in the water are drawn over the water; the water's top is drawn over them, as the mockup
  shows it, a shade darker to the right, with a pale line along its front edge. The floor shows through the water
  as a pale ellipse. The dip tube is drawn over all of these. It turns from its dry to its wet colours at the
  middle of the water's top, where it really enters the water. The light down the left (white in the water, cream
  above it) and the band along the foot are drawn over everything.
- **Spout:** shaded from its own surface, as the droplets are: shade, middle tone and light by the cosine between
  its surface and the set's light, and a pale rim where it turns away from the camera (`rb_wash_toon`). The light
  starts at a higher cosine on its run down, which faces the light more, so it stays a narrow line there as in the
  mockup (a per-point `light_step` attribute).
- **Cap:** its own part, outlined; grooves every 19.8 degrees, darker in its shade, a pale top edge with a cream
  glint on the left.
- **No dots;** the set's line weights. **Frame:** 14.7 px at each side at 60 px; it is one tall bottle.


![Hot Water: the approved mockup and the approved version 2](asset-workflow/reviews/liquids-2026-12-05/hot-water-v2.png)

**Hot Water** (approved 10 December, `hot_water_v2`): a cream cast-iron column radiator of seven sections on two
legs, a brass angle valve with a red handwheel at its lower left, and three orange heat lines rising over it
(`parts/radiator.py`, `RB_RADIATOR`, view `front`). Built from an approved Sunburst mockup
([hot-water-mockup-v2.png](asset-workflow/reviews/liquids-2026-12-05/hot-water-mockup-v2.png)): Hot Water has no
AI icon. Version 1 ([hot-water-v1.png](asset-workflow/reviews/liquids-2026-12-05/hot-water-v1.png)) followed the
mockup's proportions; the owner asked for larger, thicker and taller heat lines.

- **Sections:** seven identical columns with domed ends (oval in section, wider than deep), evenly spaced; the
  mockup draws its end ones wider. The two end sections are cast with their legs: a flared pad, a narrow ankle,
  widening into the column. The plug at the top of the left end and the boss the valve screws into at its bottom
  are in that section's label, so they read as part of the casting, like the mockup's curl at the top.
- **Necks:** short oval necks between the sections at the top and the bottom, flatter front to back than tall, so
  each meets its rounded column along a near-upright line; round ones met it along a pointed curve.
- **Valve:** an upright angle valve: a union nut out of the boss into its brass body, a bonnet and stem up to a red
  handwheel (a ring on four spokes round a hub) with a brass cap. The wheel stands clear of the column (the mockup
  overlaps them); seen from 10 degrees it shows as a thin ellipse.
- **Shading:** each part is shaded from its own surface (`rb_rad_toon`): shade and middle tone by the cosine to the
  set's light, a rim tone where it turns from the camera, and the light where the surface reflects the light into
  the camera (the cosine to the half-way direction), so the cream stripe down each column falls where the enamel
  really catches it. The columns carry rings every 0.25 up their straight part, or the stripe tapers.
- **Heat lines:** the mockup's middle one traced (its orange grown to the ink's centre), printed flat three times,
  1.45 times the mockup's size, evenly over the middle of the radiator, with their light line traced too.
- **Proportions:** the larger heat lines made the picture taller, so the radiator is a lower one than the mockup's
  (its columns about 17% shorter), which fills the frame without stretching anything.
- **No dots;** the set's line weights. **Frame:** 1.88 px at each side and 1.52 at the top and bottom at 60 px.

## Weights

Agreed with the owner on 10 December: the pickup carries **1,000 kg** and the lorry **5,000 kg**
(`loads.PAYLOAD_KG`). They were 300 and 1,000 kg, from the mine haulage work in PRs #21 and #22, whose
game code still says so.

**A load is drawn as a share of the payload, not counted** (owner, 11 December). Each container is one
size for every good, and a full bay stands for a full payload whatever the good weighs. A load is drawn at
the nearest quarter of the vehicle's payload (`loads.fill_step`), never less than a quarter:

| On the pickup | On the lorry | Drawn as |
| --- | --- | --- |
| up to 375 kg | up to 1,875 kg | a quarter |
| up to 625 kg | up to 3,125 kg | a half |
| up to 875 kg | up to 4,375 kg | three quarters |
| more | more | a full bay |

A tie takes the fuller step. Each `_game.json` load record lists its `steps`: the share, the kilograms on
each vehicle, and either how many of its `positions_m` to fill from the cab back (`count`) or which prop to
show (`prop`). Only the pickup has a layout so far; the steps are shares, so they serve the lorry unchanged
once it has one.

| Load | Room for | Quarter | Half | Three quarters | Full |
| --- | --- | --- | --- | --- | --- |
| Gas bottles | 10 | 3 | 5 | 7 | 10 |
| Drums | 6 | 2 | 3 | 5 | 6 |
| Canisters | 93 | 21 | 45 | 72 | 93 |
| Tall cylinders | 51 | 14 | 25 | 37 | 51 |
| Pallets | 3 | 1 | 2 | 2 | 3 |
| Cube | 1 | the 20% look | the 60% look | the 80% look | the fullest look |
| Alloy Scrap, Slag | the bay | a quarter of the heap | a half | three quarters | the full heap |

Bottles, canisters and tall cylinders fill whole rows, the nearest to the share (`loads.step_count`);
drums and pallets the nearest number. With three pallets a half and three quarters both show two. The
smaller scrap and slag heaps (`<good>_fill25`, `_fill50`, `_fill75`) are the first pieces of the full
one, from the same seed. The full heaps are the approved ones: the bin and scrap together 295 kg
(`SCRAP_FILL_KG`), the slag 290 kg.

**What one container weighs** is still recorded in each `_game.json` (`weight`, with `estimated_as`), for
reference; the load drawn does not depend on it. Pallet goods weigh their own pieces from their size and
density (100 kg a pallet at most). Container goods are weighed in `loads.py`: the container empty
(`CONTAINERS`) plus what it holds (`CONTENTS`, kg per litre). Liquids fill the container. Gases are
filled as a real cylinder of that kind is at 15 °C: 200 bar for the compressed gases, by filling ratio
for the liquefied ones. The gas bottle, sized to the bay, holds about 70 litres of water; its steel
depends on what it must stand (`GAS_BOTTLE_TARE`), and an acetylene bottle includes its porous mass and
acetone. Methane's ISO tank has no pickup load.

`preview_loads.py` draws each step on the pickup.

![Each step of eight loads on the pickup](asset-workflow/reviews/goods-loads-2026-12-11/load-steps.png)

Not done: the game's pickup and lorry (PR #21, `cart_logistics.gd`, and the text in `industrial_view.gd`)
still say 300 and 1,000 kg, and the game does not yet pick a step.

## The prop

![Coal gas prop on the pickup](asset-workflow/reviews/goods-icons-2026-11-29/coal-gas-game-prop.png)

`game_export.py` builds the prop from the same dimensions and palette as the icon, but light: one
merged mesh per level of detail, coloured by vertex colour (no texture, one material, one draw
call), origin on the ground.

| Level | Triangles | What it keeps |
| --- | --- | --- |
| 0 | 774 to 827 | Every part; hand holes, foot slots and the mark painted on |
| 1 | 210 | Fewer sides, flush rings, plain collar, one cylinder for the valve |
| 2 | 54 | A six-sided silhouette |

All three load in Godot 4.6.2 as one surface with vertex colour as the base colour.

**Size and load (owner, 30 November).** The canister is sized to fit the pickup, not to real life:
0.53 m across the rings and 0.66 m tall (a real bottle of this form is about 0.30 to 0.38 m across).
The pickup's bay is 1.60 m wide and 2.05 m long inside, with 1.10 m between the wheel arches, so
three canisters touch across the clear floor and two between the arches. A full load is **ten, in
one layer**, in rows of 3, 2, 2, 3 from the cab, every canister touching its neighbours and facing
the same way. A quarter load is three ([Weights](#weights)). The block is centred along the bay (`loads.py`): pushed up
against the cab, as first laid out, its last row stood about 1 cm into the wheel arches. Two layers fit physically (20) but stand above the cab roof
and were rejected.

The bay was measured on `assets/vehicles/pickups/pickup_regular.glb`, which is on the
`machine-tool-g4-direct` line of work and not yet on `main`; `preview_loads.py` takes its path as an
argument. The previews are rendered outside the game with plain lighting. They check proportion,
not the game's look.

## The AI icons

![The AI icons, latest version of each](asset-workflow/reviews/goods-icons-2026-11-29/ai-icons-latest.png)

`art_source/goods_icons/ai/` holds one image per good for all 212 goods in the icon spec, collected
on 30 November: 194 generated icons at their current version (157 approved, 37 draft) and 18 goods
still standing on an older design or a style reference. `manifest.json` lists each good's source
file, version and status; `imagegen_prompts.json` is the prompt and reference record for
reproducing them. Superseded versions were not collected. To refresh after more icons are revised:

```sh
python3 tools/goods_icons/tools/collect_ai_icons.py "<Icons folder>" art_source/goods_icons/ai
```

## Adding a good

1. Pick its AI icon as the reference and measure it (proportions, where the highlights fall).
2. Reuse a shared part if one fits; otherwise add the shape to `rebirth_parts.py` with its
   dimensions in a table, in units of the object's own width.
3. Write `goods/<good_id>.py`: call `rb_setup(view)`, build, return `rb_contract(...)`.
   A good in the shared bottle needs only a row in `RB_BOTTLED_GASES`; skip step 4 too.
4. Add the good to `GOODS` in `game_export.py` with its width and how it loads.
5. Render, export, look at the 2048 px file beside the AI icon and at 60 px on a dark panel.

Tripo is not part of this for goods built from simple shapes. It may be useful for goods whose
shape is tedious to model (vehicles, engines): feed it a plain 3D-looking image, keep only the
geometry, and render that through the same standard.

## Not done

- No in-game capture: the prop has not been placed in a scene with the game's lighting.
- The game does not load `assets/goods/` yet, and no vehicle or building places props.
- The style choice (flat or stepped) is open. The gas containers now show both on colourful goods.
- Built so far: the nine gas goods, the fifteen chemical goods and the five tall-cylinder goods above,
  and Air & Noble Gases. The tall cylinders have props, with one for each gas of Air & Noble Gases
  except radon. The canisters and
  drums have props, and so do Naphtha, the three oil fractions and the three beaker goods (as barrels), and
  Amine and Aromatics (as caged cubes). Methane has two: bottles and the ISO tank. Olefins has bottles.
  The six alloy goods and the first eight plain metals have icons and pallet props. Of the other 16
  metals, all sixteen have approved, installed icons (at the 2 px frame rule); Tungsten Ore is
  approved and saved in its kit folder only (not a catalog good), and none of
  the 16 has a prop.
- The Carbon and Capital kit's review loop (an adversarial reviewer before the owner sees an icon)
  was not run on any of them. The owner reviewed the first version
  of each; the changes made after that have not been reviewed.
