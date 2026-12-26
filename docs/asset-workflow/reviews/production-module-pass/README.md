# Project Rebirth production buildings

[Open the gallery](index.html) · [Five process modules](process/index.html) · [Order assignments](orders.tsv) · [Dimensions and mesh counts](models.tsv) · [Luna review follow-ups](reviews.md)

The current game has 295 building records, including 269 direct GLB references. The other records include assembled models such as pipe and workshop components. This pass uses the production catalogue’s temporary hosts as the gap list and adds dedicated kitchens in place of repeated hearths.

The Industrial Farm adds 55 grade-specific schedules outside the original audit. Of 1,049 production orders, 95 currently use temporary hosts. The 20 proposed families cover 89 of these. The remaining 6 fit existing equipment. The briefs also include 136 existing routes to show how equipment can be shared. Each production order counts once. The six base kitchen actions in recipes.json are additional.

## Building footprints

Each grade of a new production module needs at least 80 m² of usable site area. A 10 × 8 m plot takes five by four tiles. Other aspect ratios are welcome. Site area includes dedicated outdoor work and access space. Existing gameplay footprints stay in use until the corresponding models are installed.

## Installed workshops

The [textile works](07-textiles.md), [tannery](08-leather.md), [timber and paper](09-paper.md), [insulation works](10-insulation.md) and [liquid valves](18-valve.md) are playable. Use the Godot view to check the game models and the window and roof views to inspect the Blender geometry. [Timber and paper](09-paper.md) is playable in both grades under Manufacturing. Its production line view shows the log carriage at G1 and the paper reel at G2.

## Farm or garden?

The [Industrial Farm](21-industrial_farm.md) is playable at TL4 and TL5+. Both grades fit in the new meadow southeast of camp. Each yields 25% more per planted square metre than a G2 garden on the same schedule. Pick a crop to fill the entire field. The Blender models show multiple examples together and the Godot views show individual crops.

The smaller [field farm](03-fields.md) remains a concept. Gardens retain their 40 crop orders, including hops and oil crops. The workshop still handles mushrooms.

## How to read the grades

The 21 concept sheets lead to 55 Blender scenes. Grades inherit earlier operations except for the two separate Industrial Farm schedules. The totals combine all grades within a family. The rail and waterfront configurations share eight orders across one heavy assembly family. Ships use the shore layout and the rail installation keeps the other six. Neither layout replaces the other.

The minimum across families is 4 distinct orders. The two-grade mill has three new orders at TL2 and three more at TL4. Both [wellheads](15-oil.md) are installed under Extraction. G2 extracts methane and ethane directly and drains wastewater separately. Both [water treatment facilities](16-water.md) are installed under Extraction. G2 adds biological and nutrient-assisted treatment. Both [waste treatment plants](17-waste.md) are in Extraction. G2 adds a separate oil line. The three [O&M centres](19-maintenance.md) are in Manufacturing with 20, 40 and 80 m coverage. The [Data Centre G1](20-data.md) in Manufacturing requires 100 G3+ Servers at construction. It is the exclusive host for Compute. Server commissioning is optional and the independent assembly routes remain available. The O&M centre offers additional repair bays while workshop skill rules continue to apply.

| Brief | Orders | ImageGen | Blender scenes and orders first available |
|---|---:|---|---|
| [Grain and feed mill](01-mill.md) | 6 | [Concept](01-mill.png) | [G1 · TL2](../../../../art_source/production_pass/mill/mill_g1.blend) ([render](../../../../art_source/production_pass/mill/mill_g1.png), 3 new) · [G2 · TL4](../../../../art_source/production_pass/mill/mill_g2.blend) ([render](../../../../art_source/production_pass/mill/mill_g2.png), 3 new) |
| [Community kitchen](02-kitchen.md) | 35 | [Concept](02-kitchen.png) | [G1 · TL1](../../../../art_source/production_pass/kitchen/kitchen_g1.blend) ([render](../../../../art_source/production_pass/kitchen/kitchen_g1.png), 21 new) · [G2 · TL3](../../../../art_source/production_pass/kitchen/kitchen_g2.blend) ([render](../../../../art_source/production_pass/kitchen/kitchen_g2.png), 10 new) · [G3 · TL4](../../../../art_source/production_pass/kitchen/kitchen_g3.blend) ([render](../../../../art_source/production_pass/kitchen/kitchen_g3.png), 4 new) |
| [Field farm](03-fields.md) | 41 | [Concept](03-fields.png) | [G1 · TL2](../../../../art_source/production_pass/fields/fields_g1.blend) ([render](../../../../art_source/production_pass/fields/fields_g1.png), 19 new) · [G2 · TL3](../../../../art_source/production_pass/fields/fields_g2.blend) ([render](../../../../art_source/production_pass/fields/fields_g2.png), 12 new) · [G3 · TL5](../../../../art_source/production_pass/fields/fields_g3.blend) ([render](../../../../art_source/production_pass/fields/fields_g3.png), 10 new) |
| [Livestock and dairy farm](04-farm.md) | 8 | [Concept](04-farm.png) | [G1 · TL2](../../../../art_source/production_pass/farm/farm_g1.blend) ([render](../../../../art_source/production_pass/farm/farm_g1.png), 3 new) · [G2 · TL4](../../../../art_source/production_pass/farm/farm_g2.blend) ([render](../../../../art_source/production_pass/farm/farm_g2.png), 5 new) |
| [Sugar and fermentation works](05-fermentation.md) | 11 | [Concept](05-fermentation.png) | [G1 · TL2](../../../../art_source/production_pass/fermentation/fermentation_g1.blend) ([render](../../../../art_source/production_pass/fermentation/fermentation_g1.png), 5 new) · [G2 · TL4](../../../../art_source/production_pass/fermentation/fermentation_g2.blend) ([render](../../../../art_source/production_pass/fermentation/fermentation_g2.png), 6 new) |
| [Preserving house and cannery](06-preserves.md) | 23 | [Concept](06-preserves.png) | [G1 · TL2](../../../../art_source/production_pass/preserves/preserves_g1.blend) ([render](../../../../art_source/production_pass/preserves/preserves_g1.png), 12 new) · [G2 · TL4](../../../../art_source/production_pass/preserves/preserves_g2.blend) ([render](../../../../art_source/production_pass/preserves/preserves_g2.png), 11 new) |
| [Textile and garment works](07-textiles.md) | 16 | [Concept](07-textiles.png) | [G1 · TL2](../../../../art_source/production_pass/textiles/textiles_g1.blend) ([render](../../../../art_source/production_pass/textiles/textiles_g1.png), 3 new) · [G2 · TL3](../../../../art_source/production_pass/textiles/textiles_g2.blend) ([render](../../../../art_source/production_pass/textiles/textiles_g2.png), 6 new) · [G3 · TL5](../../../../art_source/production_pass/textiles/textiles_g3.blend) ([render](../../../../art_source/production_pass/textiles/textiles_g3.png), 7 new) |
| [Tannery and leatherworks](08-leather.md) | 5 | [Concept](08-leather.png) | [G1 · TL2](../../../../art_source/production_pass/leather/leather_g1.blend) ([render](../../../../art_source/production_pass/leather/leather_g1.png), 2 new) · [G2 · TL4](../../../../art_source/production_pass/leather/leather_g2.blend) ([render](../../../../art_source/production_pass/leather/leather_g2.png), 3 new) |
| [Timber, pulp and packaging works](09-paper.md) | 11 | [Concept](09-paper.png) | [G1 · TL2](../../../../art_source/production_pass/paper/paper_g1.blend) ([render](../../../../art_source/production_pass/paper/paper_g1.png), 5 new) · [G2 · TL4](../../../../art_source/production_pass/paper/paper_g2.blend) ([render](../../../../art_source/production_pass/paper/paper_g2.png), 6 new) |
| [Insulation works](10-insulation.md) | 4 | [Concept](10-insulation.png) | [G1 · TL2](../../../../art_source/production_pass/insulation/insulation_g1.blend) ([render](../../../../art_source/production_pass/insulation/insulation_g1.png), 1 new) · [G2 · TL5](../../../../art_source/production_pass/insulation/insulation_g2.blend) ([render](../../../../art_source/production_pass/insulation/insulation_g2.png), 3 new) |
| [Vehicle assembly garage](11-garage.md) | 17 | [Concept](11-garage.png) | [G1 · TL3](../../../../art_source/production_pass/garage/garage_g1.blend) ([render](../../../../art_source/production_pass/garage/garage_g1.png), 8 new) · [G2 · TL4](../../../../art_source/production_pass/garage/garage_g2.blend) ([render](../../../../art_source/production_pass/garage/garage_g2.png), 5 new) · [G3 · TL5](../../../../art_source/production_pass/garage/garage_g3.blend) ([render](../../../../art_source/production_pass/garage/garage_g3.png), 4 new) |
| [Rail and heavy assembly works](12-rail.md) | 6 | [Concept](12-rail.png) | [G1 · TL3](../../../../art_source/production_pass/rail/rail_g1.blend) ([render](../../../../art_source/production_pass/rail/rail_g1.png), 2 new) · [G2 · TL5](../../../../art_source/production_pass/rail/rail_g2.blend) ([render](../../../../art_source/production_pass/rail/rail_g2.png), 4 new) |
| [Shipworks and waterfront fit-out](13-marine.md) | 2 | [Concept](13-marine.png) | [G1 · TL4](../../../../art_source/production_pass/marine/marine_g1.blend) ([render](../../../../art_source/production_pass/marine/marine_g1.png), 2 new) |
| [Aviation and drone hangar](14-hangar.md) | 5 | [Concept](14-hangar.png) | [G1 · TL3](../../../../art_source/production_pass/hangar/hangar_g1.blend) ([render](../../../../art_source/production_pass/hangar/hangar_g1.png), 1 new) · [G2 · TL5](../../../../art_source/production_pass/hangar/hangar_g2.blend) ([render](../../../../art_source/production_pass/hangar/hangar_g2.png), 4 new) |
| [Oil and gas wellhead](15-oil.md) | 6 | [Concept](15-oil.png) | [G1 · TL3](../../../../art_source/production_pass/oil/oil_g1.blend) ([render](../../../../art_source/production_pass/oil/oil_g1.png), 4 new) · [G2 · TL4](../../../../art_source/production_pass/oil/oil_g2.blend) ([render](../../../../art_source/production_pass/oil/oil_g2.png), 2 new) |
| [Water treatment facility](16-water.md) | 7 | [Concept](16-water.png) | [G1 · TL3](../../../../art_source/production_pass/water/water_g1.blend) ([render](../../../../art_source/production_pass/water/water_g1.png), 5 new) · [G2 · TL4](../../../../art_source/production_pass/water/water_g2.blend) ([render](../../../../art_source/production_pass/water/water_g2.png), 2 new) |
| [Waste treatment plant](17-waste.md) | 6 | [Concept](17-waste.png) | [G1 · TL3](../../../../art_source/production_pass/waste/waste_g1.blend) ([render](../../../../art_source/production_pass/waste/waste_g1.png), 5 new) · [G2 · TL5+](../../../../art_source/production_pass/waste/waste_g2.blend) ([render](../../../../art_source/production_pass/waste/waste_g2.png), 1 new) |
| [Liquid valve](18-valve.md) | 6 | [Concept](18-valve.png) | [G1 · TL2](../../../../art_source/production_pass/valve/valve_g1.blend) ([render](../../../../art_source/production_pass/valve/valve_g1.png), 6 new) · [G2 · TL5](../../../../art_source/production_pass/valve/valve_g2.blend) ([render](../../../../art_source/production_pass/valve/valve_g2.png), 0 new) |
| [Operations and maintenance centre](19-maintenance.md) | 6 | [Concept](19-maintenance.png) | [G1 · TL3](../../../../art_source/production_pass/maintenance/maintenance_g1.blend) ([render](../../../../art_source/production_pass/maintenance/maintenance_g1.png), 1 new) · [G2 · TL4](../../../../art_source/production_pass/maintenance/maintenance_g2.blend) ([render](../../../../art_source/production_pass/maintenance/maintenance_g2.png), 3 new) · [G3 · TL5](../../../../art_source/production_pass/maintenance/maintenance_g3.blend) ([render](../../../../art_source/production_pass/maintenance/maintenance_g3.png), 2 new) |
| [Data centre](20-data.md) | 4 | [Concept](20-data.png) | [G1 · TL5](../../../../art_source/production_pass/data/data_g1.blend) ([render](../../../../art_source/production_pass/data/data_g1.png), 4 new) |
| [Industrial Farm](21-industrial_farm.md) | 55 | [Concept](21-industrial_farm.png) | [G1 · TL4](../../../../art_source/production_pass/industrial_farm/industrial_farm_g1.blend) ([render](../../../../art_source/production_pass/industrial_farm/industrial_farm_g1.png), 24 new) · [G2 · TL5+](../../../../art_source/production_pass/industrial_farm/industrial_farm_g2.blend) ([render](../../../../art_source/production_pass/industrial_farm/industrial_farm_g2.png), 31 new) |

## Reuse existing modules

- Field Supplies G1 · Packing — existing medical station packing bench
- Field Supplies G2 · Pack a comprehensive medical kit — existing medical station packing bench
- Field Supplies G2 · Packing — existing medical station packing bench
- Field Supplies G3 · Packing — existing medical station packing bench
- Field Supplies G3 · Stock a surgical kit — existing medical station packing bench
- Small Containers · Food-grade moulding — existing forming press with clean food tooling

## Review scope

These are editable source models. The studio collection contains review helpers and the shoreline preview where applicable. Named mechanisms have local pivots. Counts are before bevel modifiers. Full-resolution source geometry needs optimisation for settlement-scale use.

Both Insulation Works grades are in Manufacturing. G1 runs the fibre mat order. G2 also handles glass fibre, thermoset panels and silica insulation. Liquid Valve G1 and G2 replace the pump for six discharge orders. Each cycle consumes one unit in 60 or 15 game minutes respectively. The [garage](11-garage.md) handles chassis manufacture and vehicle assembly. Its three grades cover 8, 13 and 17 orders. The [rail works](12-rail.md) handle two orders at G1 and six at G2. The [installed Shipworks](13-marine.md) reserves a 180 × 30 m container ship slot in a 240 × 80 m waterfront site. Both [aviation hangars](14-hangar.md) include a 100 m unmarked airstrip across the front. G1 builds the first aircraft. G2 adds two aircraft grades, drone assembly and fleet refits.

## Rebuild

Run these commands from the game root. Replace mill with any layout ID from models.tsv. The builder accepts a comma-separated list of layouts, or one layout and an optional single grade number. Rebuilding the briefs preserves the original ImageGen sheets and prompt files.

    python3 tools/blender/production_pass/briefs.py
    blender -b --factory-startup --python-exit-code 1 --python tools/blender/production_pass/build.py -- mill
    blender -b --factory-startup --python-exit-code 1 --python tools/blender/production_pass/verify.py
    blender -b --factory-startup --python-exit-code 1 --python tools/blender/production_pass/craft_export.py
    blender -b --factory-startup --python-exit-code 1 --python tools/blender/production_pass/unit_ops.py -- both
    python3 tools/blender/production_pass/gallery.py
