#!/usr/bin/env python3
"""Add the goods and grade ladders of docs/design/goods-recipes-catalogue.md to data/catalog.

    python3 tools/seed_design_goods.py            # report what would be added
    python3 tools/seed_design_goods.py --write    # append to goods.json and grades.json

The table below is authoritative for every good tagged "catalogue": a rerun rebuilds those goods and their
grade rows, so removing or renaming a line here removes or renames it in the game data. Goods the game had
before are never rewritten. The game catalogue owns transport weights and gameplay tags such as "food"
and "raw_food". Rebuilding a ladder preserves those settings. Existing goods that the catalogue also describes (coal, carbon, glass, concrete blocks,
fabric, leather, fish, mushrooms, armour, ranged weapons) gain the grade rows they lack, and the grade names of
the levels listed under EXISTING follow the catalogue (they were placeholders such as "G1" and "Standard").
"""
import json
from pathlib import Path
import sys

PROJECT = Path(__file__).resolve().parent.parent
VALUE = [1, 1.5, 2.3, 3.5, 5, 7.5]
KINDS = {  # kind -> (category, unit, display_unit, transport_class, tags)
    'solid': ('mass', 'kg', 'kg', 'palletized', ['haulable']),
    'bulk': ('mass', 'kg', 'kg', 'bulk', ['haulable']),
    'liquid': ('volume', 'L', 'L', 'liquid', []),
    'gas': ('mass', 'kg', 'kg', 'gas', ['pipe_only']),
    'item': ('count', 'piece', 'piece', 'palletized', ['haulable']),
    'fragile': ('count', 'piece', 'piece', 'fragile', ['haulable']),
    'hazard': ('mass', 'kg', 'kg', 'hazardous', ['haulable']),
    'machine': ('count', 'piece', 'piece', 'oversize', []),
    'vehicle': ('count', 'piece', 'piece', 'oversize', ['vehicle']),
    'waste': ('mass', 'kg', 'kg', 'bulk', ['waste']),
    'haulable_waste': ('mass', 'kg', 'kg', 'bulk', ['haulable', 'waste']),
    'wasteliquid': ('volume', 'L', 'L', 'liquid', ['waste']),
}
G = lambda *names: list(names)
# (id, name, kind, section tag, grade names or None for an ungraded good)
GOODS = [
    # 1 Carbon & fuel
    ('fuel_coal', 'Fuel Coal', 'bulk', 'fuel', G('Lignite', 'Bituminous', 'Anthracite')),
    ('solid_biofuel', 'Solid Biofuel', 'bulk', 'fuel', G('Leaves, straw, grass', 'Agricultural and forestry waste', 'Compressed wood', 'Dense lignin matter')),
    ('coke', 'Petroleum Coke', 'bulk', 'fuel', G('Green petroleum coke', 'Calcined petroleum coke', 'Needle coke')),
    ('tar', 'Tar', 'liquid', 'fuel', G('Crude tar', 'Road tar', 'Pitch')),
    ('coal_gas', 'Coal Gas', 'gas', 'fuel', G('Raw foul gas', 'Scrubbed town gas', 'Purified gas')),
    ('ammonia_liquor', 'Ammonia Liquor', 'liquid', 'fuel', None),
    ('spoil', 'Spoil', 'waste', 'fuel', None),
    ('black_water', 'Black Water', 'wasteliquid', 'fuel', None),
    ('light_oil', 'Light Oil', 'liquid', 'fuel', None),
    # 2 Metals
    ('sponge_iron', 'Sponge Iron', 'solid', 'metal', None), ('slag', 'Slag', 'waste', 'metal', None),
    ('copper', 'Copper', 'solid', 'metal', G('Fire-refined', 'Remelted clean wire', 'Electrolytic', 'Oxygen-free / silver-bearing')),
    ('tin', 'Tin', 'solid', 'metal', None), ('lead', 'Lead', 'solid', 'metal', None), ('zinc', 'Zinc', 'solid', 'metal', None),
    ('aluminium', 'Aluminium', 'solid', 'metal', None), ('silver', 'Silver', 'solid', 'metal', None), ('gold', 'Gold', 'solid', 'metal', None),
    ('nickel', 'Nickel', 'solid', 'metal', None), ('ferromanganese', 'Ferromanganese', 'bulk', 'metal', None), ('silicon', 'Silicon', 'bulk', 'metal', None),
    ('ferrochrome', 'Ferrochrome', 'bulk', 'metal', None), ('magnesium', 'Magnesium', 'solid', 'metal', None), ('calcium_carbide', 'Calcium Carbide', 'hazard', 'metal', None),
    ('molybdenum', 'Molybdenum', 'solid', 'metal', None), ('tungsten', 'Tungsten', 'solid', 'metal', None), ('cobalt', 'Cobalt', 'solid', 'metal', None),
    ('titanium', 'Titanium', 'solid', 'metal', None), ('lithium', 'Lithium', 'solid', 'metal', None), ('rare_earths', 'Rare Earths', 'solid', 'metal', None),
    ('tantalum', 'Tantalum', 'solid', 'metal', None), ('platinum_group_metals', 'Platinum Group Metals', 'solid', 'metal', None), ('sodium_metal', 'Sodium Metal', 'hazard', 'metal', None),
    ('alloy_scrap', 'Alloy Scrap', 'bulk', 'metal', None),
    # 3 Chemicals
    ('acid', 'Acid', 'liquid', 'chemical', G('Weak acid · acetic', 'Sulfuric', 'Strong mineral', 'Hydrofluoric')),
    ('alkali', 'Alkali', 'solid', 'chemical', G('Wood-ash lye and lime', 'Soda ash', 'Caustic soda', 'Anhydrous / high purity')),
    ('chlorine', 'Chlorine', 'gas', 'chemical', None), ('fluorine', 'Fluorine', 'gas', 'chemical', None), ('oxygen', 'Oxygen', 'gas', 'chemical', None), ('nitrogen', 'Nitrogen', 'gas', 'chemical', None),
    ('air_gas', 'Air Gas', 'gas', 'chemical', G('Compressed air', 'Argon', 'Neon, krypton, xenon', 'Helium')),
    ('limestone', 'Limestone', 'bulk', 'chemical', None), ('lime', 'Lime', 'bulk', 'chemical', None),
    ('flux', 'Flux', 'bulk', 'chemical', G('Ground limestone', 'Fluorspar and borax', 'Cryolite', 'Synthetic slag conditioners')),
    ('industrial_salt', 'Industrial Salt', 'bulk', 'chemical', None),
    ('mineral_salts', 'Mineral Salts', 'bulk', 'chemical', G('Natural deposits', 'Refined', 'Synthesised')),
    ('lithium_salt', 'Lithium Salt', 'solid', 'chemical', G('Brine concentrate', 'Carbonate', 'Hydroxide')),
    ('fertiliser', 'Fertiliser', 'bulk', 'chemical', G('Compost and manure', 'Bone meal and potash', 'Superphosphate', 'NPK compound')),
    ('explosive', 'Explosive', 'hazard', 'chemical', G('Black powder', 'Dynamite', 'TNT and ANFO', 'Shaped and precision')),
    ('solvent', 'Solvent', 'liquid', 'chemical', G('Turpentine and ethanol', 'Acetone and naphtha', 'Chlorinated', 'Specialised')),
    ('pigment', 'Pigment', 'solid', 'chemical', G('Earth', 'Lead and zinc white', 'Titanium dioxide', 'Organic and phthalocyanine')),
    ('toiletries', 'Toiletries', 'item', 'chemical', G('Soap', 'Hard soap, tooth powder, shaving soap', 'Shampoo, toothpaste, deodorant', 'Cosmetics and personal care')),
    ('cleaning_products', 'Cleaning Products', 'item', 'chemical', G('Lye, sand scour, vinegar', 'Washing soda, bleach, scouring powder', 'Synthetic detergent', 'Enzymatic and specialised')),
    # 4-5 Plastics and rubbers
    ('thermoset_plastic', 'Thermoset Plastics', 'solid', 'polymer', G('Phenolic', 'Urea-formaldehyde / melamine', 'Unsaturated polyester', 'Epoxy')),
    ('thermoplastic', 'Thermoplastics', 'solid', 'polymer', G('PVC, polystyrene', 'Polyethylene, polypropylene', 'Acetal, polycarbonate, nylon, ABS', 'PTFE, polyimide')),
    ('salvaged_plastic', 'Salvaged Plastic', 'solid', 'polymer', None),
    ('rubber', 'Rubber', 'solid', 'polymer', G('Natural / reclaimed', 'SBR / butyl', 'Neoprene / nitrile', 'Silicone')),
    ('aramid', 'Aramid', 'solid', 'polymer', None),
    # 6 Consumables and media
    ('filter_media', 'Filter Media', 'solid', 'consumable', G("Clay / fuller's earth", 'Activated carbon', 'Ion exchange resin', 'Membrane')),
    ('bog_iron_oxide', 'Bog Iron Oxide', 'bulk', 'consumable', None), ('amine', 'Amine', 'liquid', 'consumable', None),
    ('catalyst_iron', 'Iron Catalyst', 'item', 'catalyst', G('Iron', 'Promoted iron')),
    ('catalyst_fischer_tropsch', 'Fischer-Tropsch Catalyst', 'item', 'catalyst', None), ('catalyst_cu_zn', 'Cu-Zn Catalyst', 'item', 'catalyst', None),
    ('catalyst_vanadium', 'Vanadium Catalyst', 'item', 'catalyst', None), ('catalyst_platinum', 'Platinum Catalyst', 'item', 'catalyst', None),
    ('catalyst_zeolite', 'Zeolite Catalyst', 'item', 'catalyst', None), ('catalyst_co_mo', 'Co-Mo Catalyst', 'item', 'catalyst', None),
    ('catalyst_alumina', 'Alumina Catalyst', 'item', 'catalyst', None), ('catalyst_ziegler_natta', 'Ziegler-Natta Catalyst', 'item', 'catalyst', None),
    # 7 Petrochemicals
    ('fuel_gas', 'Fuel Gas', 'gas', 'petrochemical', G('LPG', 'Syngas', 'Purified / hydrogen-rich')),
    ('methane', 'Methane', 'gas', 'petrochemical', None), ('ethane', 'Ethane', 'gas', 'petrochemical', None),
    ('olefins', 'Olefins', 'gas', 'petrochemical', G('Mixed', 'Polymer-grade light', 'Polymer-grade heavy')),
    ('acetylene', 'Acetylene', 'gas', 'petrochemical', None), ('hydrogen', 'Hydrogen', 'gas', 'petrochemical', None), ('carbon_monoxide', 'Carbon Monoxide', 'gas', 'petrochemical', None),
    ('carbon_dioxide', 'Carbon Dioxide', 'gas', 'petrochemical', None), ('ammonia', 'Ammonia', 'gas', 'petrochemical', None),
    ('phosgene', 'Phosgene', 'gas', 'petrochemical', None), ('formaldehyde', 'Formaldehyde', 'liquid', 'petrochemical', None),
    # Salvage is the G1 rung: stale fuel is Diesel G1 and Naphtha G1, recovered to G2.
    ('naphtha', 'Naphtha', 'liquid', 'petrochemical', G('Stale naphtha', 'Naphtha')), ('kerosene', 'Kerosene', 'liquid', 'petrochemical', None), ('diesel', 'Diesel', 'liquid', 'petrochemical', G('Stale diesel', 'Diesel')),
    ('medium_oil_fraction', 'Medium Oil Fraction', 'liquid', 'petrochemical', None),
    ('heavy_oil_fraction', 'Heavy Oil Fraction', 'liquid', 'petrochemical', None), ('vacuum_residue', 'Vacuum Residue', 'liquid', 'petrochemical', None),
    ('methanol', 'Methanol', 'liquid', 'petrochemical', None), ('ethanol', 'Ethanol', 'liquid', 'petrochemical', None),
    ('lubricant', 'Lubricant', 'liquid', 'petrochemical', G('Mineral oil and wax', 'Synthetic', 'Fire-resistant phosphate ester')),
    ('sour_water', 'Sour Water', 'wasteliquid', 'petrochemical', None), ('aromatics', 'Aromatics', 'liquid', 'petrochemical', None), ('sulfur', 'Sulfur', 'bulk', 'petrochemical', None),
    ('crude_oil', 'Crude Oil', 'liquid', 'petrochemical', G('Sour heavy', 'Sour medium', 'Medium sweet', 'Light sweet')),
    ('oil_waste', 'Oil Waste', 'wasteliquid', 'petrochemical', None),
    # 10 Minerals, glass, construction
    ('sand', 'Sand', 'bulk', 'construction', G('Pit / river sand', 'Washed or manufactured sand', 'Silica sand, low iron', 'High-purity quartz')),
    ('cement', 'Cement', 'bulk', 'construction', G('Lime mortar', 'Pozzolanic', 'Portland', 'Blended low-carbon')),
    ('concrete', 'Concrete', 'bulk', 'construction', G('Lime concrete', 'Slag concrete', 'Portland concrete')),
    ('rebar', 'Rebar', 'solid', 'construction', G('Mild steel', 'Galvanised or epoxy-coated', 'Stainless or glass-fibre bar')),
    ('concrete_block', 'Concrete Blocks', 'solid', 'construction', G('CMU', 'Precast panel', 'Prestressed')),
    ('roof_tiles', 'Roof Tiles', 'solid', 'construction', G('Thatch or timber shingle', 'Clay tile or slate', 'Concrete tile', 'Metal sheet or membrane')),
    ('insulation', 'Insulation', 'solid', 'construction', G('Straw, sawdust, EPS', 'Glass wool, rock wool', 'Polyurethane foam', 'Aerogel, multi-layer')),
    ('window_frame', 'Window Frame', 'item', 'construction', G('Timber or PVC', 'Aluminium with thermal break', 'Composite with PU break')),
    ('window_glazing', 'Window Glazing', 'fragile', 'construction', G('Single float', 'Double, low-E and argon', 'Triple / laminated and krypton')),
    ('window_hardware', 'Window Hardware', 'item', 'construction', G('Zamak', 'Brass and tool steel', 'Stainless and control unit')),
    ('sawn_lumber', 'Sawn Lumber', 'solid', 'construction', None), ('gypsum', 'Gypsum', 'bulk', 'construction', None),
    # 11 Equipment. The Compressor is the only module that is also a good; Generator, Pump, Conveyor and Vacuum Pump
    # are modules built from construction goods. Motor, Engine, Drill, Lighting and Hydraulic Equipment are components.
    ('compressor', 'Compressor', 'machine', 'equipment', G('Bellows, water-powered blower', 'Piston / reciprocating', 'Multistage centrifugal', 'Hyper / hermetic')),
    ('motor', 'Motor', 'machine', 'equipment', G('Salvaged', 'DC brushed', 'AC induction', 'PM servo', 'SynRM / wound-rotor')),
    ('engine', 'Engine', 'machine', 'equipment', G('Salvaged and reconditioned', 'Stationary single-cylinder', 'Multi-cylinder diesel', 'Turbocharged with ECU')),
    ('drill', 'Drill', 'item', 'equipment', G('Hand auger and pick', 'Pneumatic rock drill', 'Rotary rig', 'Deep and directional')),
    ('lighting', 'Lighting', 'item', 'equipment', G('Oil lamp', 'Gas mantle or carbon arc', 'Incandescent', 'LED')),
    ('hydraulic_equipment', 'Hydraulic Equipment', 'machine', 'equipment', G('Salvaged', 'Low pressure', 'High pressure', 'Servo')),
    ('battery', 'Battery', 'item', 'equipment', None),
    # Vehicles
    ('agricultural_equipment', 'Agricultural Equipment', 'vehicle', 'vehicle', G('Hand tools', 'Animal-drawn', 'Tractor and implements', 'Combine and precision')),
    ('truck', 'Lorry', 'vehicle', 'vehicle', G('Lorry')),
    ('car', 'Car', 'vehicle', 'vehicle', G('Salvaged car', 'Steam car', 'Diesel car', 'Modern car', 'Driverless car')),
    ('locomotive', 'Locomotive', 'vehicle', 'vehicle', G('Motorised cart on rails', 'Steam locomotive', 'Diesel', 'Electric', 'High-power electric')),
    ('ship', 'Ship', 'vehicle', 'vehicle', G('Small', 'Medium', 'Large')),
    ('construction_equipment', 'Construction Equipment', 'vehicle', 'vehicle', G('Hand tools, winch, scaffold, jackhammer', 'Excavator, loader, mixer, dump truck', 'Tower crane, hoist, concrete pump', 'Heavy lift, automated plant')),
    # 12 Alloys and parts
    ('durable_alloy', 'Durable Alloy', 'solid', 'alloy', G('Case-hardened steel', 'Tungsten carbide and cobalt', 'Silicon carbide / CBN', 'Synthetic diamond')),
    ('conductive_alloy', 'Conductive Alloy', 'solid', 'alloy', G('Iron wire, salvaged mixed copper', 'Electrolytic copper', 'Oxygen-free or silver-bearing copper', 'Superconductor, carbon fibre conductor')),
    ('magnetic_core', 'Magnetic Core', 'solid', 'alloy', G('Soft iron, plain laminations', 'Non-oriented silicon steel', 'GOES / ferrite', 'Amorphous / nanocrystalline')),
    ('flexible_alloy', 'Flexible Alloy', 'solid', 'alloy', G('Spring steel', 'Beryllium-copper', 'Maraging steel', 'Nitinol / shape memory')),
    ('lightweight_alloy', 'Lightweight Alloy', 'solid', 'alloy', G('Cast aluminium', 'Wrought aluminium', 'Magnesium alloy / Al-Li', 'Ti-6Al-4V / Al-Sc / Al-Be')),
    ('high_temperature_alloy', 'High-Temperature Alloy', 'solid', 'alloy', G('Stainless steel', 'Nichrome', 'Inconel', 'Single-crystal blade alloy')),
    ('fastener', 'Fastener', 'item', 'part', G('Forged nail and rivet', 'Cut thread, standard sizes', 'High-tensile alloy steel, plated', 'Stainless, titanium, Inconel')),
    ('insulator', 'Insulator', 'item', 'part', G('Fired ceramic and cork', 'Thermoset mouldings and rubber', 'Engineered polymer, silicone, mica', 'PTFE, polyimide, high-voltage porcelain')),
    ('frame', 'Frame', 'item', 'part', G('Timber and wrought iron', 'Rolled steel section', 'Alloy steel and aluminium extrusion', 'Titanium and composite')),
    ('sheet', 'Sheet', 'item', 'part', G('Hand-beaten plate', 'Hot-rolled', 'Cold-rolled, galvanised, coated', 'Foil, clad, precision-gauge')),
    ('vessel', 'Vessel', 'item', 'part', G('Clay or iron', 'Steel', 'Hard plastic and aluminium', 'Hardened and lined', 'Stainless, Monel, Inconel')),
    ('piping', 'Piping', 'item', 'part', G('Clay or lead', 'Steel or Thermoplastic G2+', 'Copper G3+', 'High-Temperature Alloy G2+')),
    ('wire', 'Wire', 'item', 'part', G('Iron', 'Copper', 'Insulated stranded cable', 'High voltage, fine filament')),
    ('tool', 'Tool', 'item', 'part', G('Hand tool', 'Steel hand tool', 'Powered hand tool', 'Bench tool', 'Machine tool', 'Precision / CNC')),
    ('moving_parts', 'Moving Parts', 'item', 'part', G('Cast iron and babbitt', 'Alloy steel, ball bearings', 'Hardened, ground, ceramic hybrid', 'Superalloy, single-crystal, magnetic bearings')),
    # 13 Electronics
    ('printed_circuit_board', 'Printed Circuit Board', 'fragile', 'electronics', G('Phenolic paper', 'FR-4', 'Multilayer', 'Flex / RF')),
    ('electrical_components', 'Electrical Components', 'item', 'electronics', G('Salvaged', 'Basic', 'Precision', 'Power / high-reliability')),
    ('chips', 'Chips', 'fragile', 'electronics', G('Salvaged die', 'Discrete and mature node', 'Integrated circuit', 'Leading edge')),
    ('computers', 'Computers', 'fragile', 'electronics', G('Salvaged / repaired', 'Control unit', 'General computer', 'High-performance')),
    ('transformer', 'Transformer', 'machine', 'electronics', G('Salvaged / rewound', 'Distribution', 'Power', 'Low-loss')),
    ('copper_foil', 'Copper Foil', 'solid', 'electronics', None), ('semiconductor_gases', 'Semiconductor Gases', 'gas', 'electronics', None), ('ultrapure_water', 'Ultrapure Water', 'liquid', 'electronics', None),
    # 14 Food and agriculture (none tagged "food": that tag makes settlers eat the good)
    ('grains', 'Grains', 'bulk', 'crop', G('Landrace', 'Selected', 'Improved and fertilised')), ('rice', 'Rice', 'bulk', 'crop', G('G1', 'G2', 'G3')),
    ('starch_roots', 'Starch Roots', 'bulk', 'crop', G('G1', 'G2', 'G3')), ('vegetables', 'Vegetables', 'solid', 'crop', G('G1', 'G2', 'G3')),
    ('fruit', 'Fruit', 'solid', 'crop', G('Wild / orchard', 'Cultivated', 'Intensive')), ('sugar_beets', 'Sugar Beets', 'bulk', 'crop', None), ('sugarcane', 'Sugarcane', 'bulk', 'crop', None),
    ('hops', 'Hops', 'solid', 'crop', None), ('grasses', 'Grasses', 'bulk', 'crop', G('Wild pasture', 'Sown ley', 'Silage')), ('legumes', 'Legumes', 'bulk', 'crop', G('G1', 'G2', 'G3')),
    ('oilseed', 'Oil Crops', 'bulk', 'crop', None), ('tea_and_coffee', 'Tea & Coffee', 'solid', 'crop', G('G1', 'G2', 'G3')),
    ('animal_feed', 'Animal Feed', 'bulk', 'livestock', G('Grass and waste', 'Compounded', 'Formulated')), ('meat', 'Meat', 'solid', 'livestock', G('G1', 'G2', 'G3')),
    ('eggs', 'Eggs', 'fragile', 'livestock', None), ('milk', 'Milk', 'liquid', 'livestock', None),
    ('cheese', 'Cheese', 'solid', 'livestock', None), ('butter', 'Butter', 'solid', 'livestock', None),
    ('honey', 'Honey', 'solid', 'livestock', None), ('tallow', 'Tallow', 'solid', 'livestock', None),
    ('preserved_meat', 'Preserved Meat', 'solid', 'preserved_food', None), ('preserved_vegetables', 'Preserved Vegetables', 'solid', 'preserved_food', None),
    ('preserved_fruit', 'Preserved Fruit', 'solid', 'preserved_food', None), ('preserved_fish', 'Preserved Fish', 'solid', 'preserved_food', None),
    ('sugar', 'Sugar', 'solid', 'processed_food', G('Raw sugar', 'Refined sugar', 'Syrup and glucose')), ('flour', 'Flour', 'bulk', 'processed_food', None), ('bread', 'Bread', 'solid', 'processed_food', None),
    ('cooked_rice', 'Cooked Rice', 'solid', 'processed_food', None), ('vinegar', 'Vinegar', 'liquid', 'processed_food', None), ('vegetable_oil', 'Vegetable Oil', 'liquid', 'processed_food', None),
    ('cooked_food', 'Cooked Food', 'solid', 'processed_food', G('Basic meal', 'Balanced meal', 'Prepared meal')),
    ('frozen_fish', 'Frozen Fish', 'solid', 'processed_food', None),
    ('frozen_meat', 'Frozen Meat', 'solid', 'processed_food', None),
    ('frozen_vegetables', 'Frozen Vegetables', 'solid', 'processed_food', None),
    ('frozen_fruit', 'Frozen Fruit', 'solid', 'processed_food', None),
    ('frozen_starches', 'Frozen Starches', 'solid', 'processed_food', None),
    ('frozen_cooked_food', 'Frozen Cooked Food', 'solid', 'processed_food', None), ('perished_food', 'Perished Food', 'haulable_waste', 'processed_food', None),
    ('carbonated_beverage', 'Carbonated Beverage', 'liquid', 'processed_food', None),
    ('yeast', 'Yeast / Ferments', 'solid', 'fermentation', G('Wild', 'Cultured', 'Selected strains')), ('beer', 'Beer', 'liquid', 'fermentation', G('G1', 'G2', 'G3')), ('wine', 'Wine', 'liquid', 'fermentation', G('G1', 'Aged', 'Fine')),
    ('agricultural_waste', 'Agricultural Waste', 'bulk', 'residue', None), ('forestry_waste', 'Forestry Waste', 'bulk', 'residue', None), ('lignin', 'Lignin', 'bulk', 'residue', None),
    # 15 Textiles and clothing
    ('fibre_crops', 'Fibre Crops', 'bulk', 'textile', None), ('wool', 'Wool', 'solid', 'textile', None),
    ('silk', 'Silk', 'solid', 'textile', G('Wild / tussah', 'Cultivated', 'Fine reeled')), ('thread', 'Thread', 'solid', 'textile', None),
    ('leather_goods', 'Leather Goods', 'item', 'textile', G('Belts, straps, harness, footwear', 'Bags, boots, gloves, upholstery', 'Fine goods')),
    ('clothing', 'Clothing', 'item', 'textile', G('Rough', 'Serviceable', 'Good')),
    ('cold_weather_clothing', 'Cold Weather Clothing', 'item', 'textile', G('Layered wool', 'Lined and windproof', 'Insulated technical')),
    ('industrial_protective_equipment', 'Industrial Protective Equipment', 'item', 'textile', G('Leather apron, gloves, goggles', 'Overalls, hard hat, boots, respirator', 'Flame-resistant, chemical suit, welding gear', 'Clean-room and full protective')),
    # 16 Medicine
    ('iodine', 'Iodine', 'solid', 'medical', None), ('antibacterials', 'Antibacterials', 'item', 'medical', G('Ethanol, vinegar, honey, boiled dressings', 'Iodine tincture, carbolic, hypochlorite', 'Modern antiseptics')),
    ('antibiotics', 'Antibiotics', 'item', 'medical', G('Sulfa drugs', 'Penicillin', 'Broad-spectrum', 'Modern synthetics')),
    ('painkillers', 'Painkillers', 'item', 'medical', G('Willow bark, opium poppy', 'Aspirin', 'Paracetamol, ibuprofen', 'Modern analgesics')),
    ('anaesthetics', 'Anaesthetics', 'item', 'medical', G('Ether', 'Chloroform / nitrous oxide', 'Modern inhaled and injectable', 'Precision anaesthesia with monitoring')),
    ('bandage', 'Bandage', 'item', 'medical', G('Boiled fabric strips', 'Sterile dressing', 'Adhesive, antiseptic, sutures, casts', 'Advanced wound care')),
    ('iv_fluid', 'IV Fluid', 'item', 'medical', None), ('vaccines', 'Vaccines', 'fragile', 'medical', G('Variolation and cowpox', 'Cultured', 'Modern', 'mRNA and engineered')),
    ('medical_equipment', 'Medical Equipment', 'item', 'medical', G('Hand instruments', 'Sterilisable and mechanical', 'Diagnostic and powered', 'Surgical suite')),
    ('medical_imaging_equipment', 'Medical Imaging Equipment', 'machine', 'medical', G('X-ray', 'Ultrasound, fluoroscopy', 'CT', 'MRI')),
    ('medical_robots', 'Medical Robots', 'machine', 'robot', G('Salvaged', 'Human-operated', 'Autonomous')), ('industrial_robots', 'Industrial Robots', 'machine', 'robot', G('Salvaged', 'Human-operated', 'Autonomous')),
    ('agri_forestry_robots', 'Agri-Forestry Robots', 'machine', 'robot', G('Salvaged', 'Human-operated', 'Autonomous')),
    # 17 Weapons, defence, optics
    # Broken Tools (already a game good) and Broken Ranged Weapons are separate goods, not G1 rungs.
    ('broken_ranged_weapons', 'Broken Ranged Weapons', 'item', 'defence', None),
    ('melee_weapons', 'Melee Weapons', 'item', 'defence', G('Salvaged and improvised', 'Forged', 'Alloy')), ('munitions', 'Munitions', 'hazard', 'defence', G('Ball and shot', 'Cartridge', 'Jacketed and steel-core', 'Specialised')),
    ('large_munitions', 'Large Munitions', 'hazard', 'defence', G('Cannonball, mortar bomb, blasting charge', 'Artillery shell', 'Rocket', 'Precision guided')),
    ('military_vehicles', 'Military Vehicles', 'vehicle', 'defence', G('Technical', 'Armoured car', 'Tank', 'Modern AFV')), ('flying_vehicles', 'Flying Vehicles', 'vehicle', 'defence', G('Balloon and airship', 'Propeller aircraft', 'Jet')),
    ('drones', 'Drones', 'fragile', 'defence', G('Salvaged', 'Reconnaissance', 'Armed and autonomous')), ('optics', 'Optics', 'fragile', 'defence', G('Ground glass', 'Coated optics', 'Precision', 'Lithographic')),
    ('communications_equipment', 'Communications Equipment', 'fragile', 'defence', G('Field radio', 'Field computer', 'Rugged laptop', 'Long-distance terminal')),
    ('rations', 'Rations', 'item', 'defence', G('Basic', 'Comprehensive', 'Flexible / Surplus')), ('field_supplies', 'Field Supplies', 'item', 'defence', G('Basic', 'Comprehensive', 'Flexible / Surplus')),
]
# Goods already in the game that the catalogue also describes: only the missing grade rows are added.
EXISTING = {
    'pickup_truck': G('Salvaged pickup', 'Reconditioned pickup'),
    'coal': G('Bog coal', 'Lignite', 'Bituminous', 'Washed bituminous'),
    'carbon': G('Powdered carbon', 'Hard carbon', 'Graphite', 'Synthetic graphite'),
    'glass': G('Bottle cullet', 'Flat-glass cullet', 'Low-iron / borosilicate cullet', 'Alkali-free / fused silica cullet'),
    'fabric': G('Coarse homespun', 'Woven cloth', 'Fine and finished', 'Technical'),
    'leather': G('Rawhide and bark-tanned', 'Chrome-tanned', 'Finished and dyed'),
    'fish': G('Wild caught', 'Stocked pond', 'Managed fishery'),
    'mushrooms': G('Foraged', 'Cultivated', 'Controlled substrate'),
    'armour': G('Salvaged', 'Metal-ceramic', 'Aramid and composite'),
    'ranged_weapons': G('Air-pump weapons', 'Black-powder firearms', 'Simple bolt rifles', 'Advanced modern rifles', 'Night-capable weapons'),
}


def main():
    write = '--write' in sys.argv
    goods_path = PROJECT / 'data/catalog/goods.json'
    grades_path = PROJECT / 'data/catalog/grades.json'
    goods = json.loads(goods_path.read_text())
    grades = json.loads(grades_path.read_text())
    catalogue = {row['id'] for row in goods if 'catalogue' in row.get('tags', [])}
    existing = {row['id']: row for row in goods}
    kept_goods = [row for row in goods if row['id'] not in catalogue]
    kept_grades = [row.copy() for row in grades if row['good_id'] not in catalogue]
    names = {row['name'].lower() for row in kept_goods}
    ids = {row['id'] for row in kept_goods}
    new_goods, new_grades, renamed = [], [], []
    for good_id, name, kind, section, ladder in GOODS:
        assert good_id not in ids, 'id collides with a game good: ' + good_id
        assert name.lower() not in names, 'name collides: ' + name
        ids.add(good_id)
        names.add(name.lower())
        category, unit, display, transport, tags = KINDS[kind]
        current = existing.get(good_id, {})
        gameplay = [tag for tag in current.get('tags', []) if tag in ('food', 'raw_food', 'haulable')]
        row = {'id': good_id, 'name': name, 'category': category, 'unit': unit, 'display_unit': display,
               'transport_class': transport, 'tags': list(dict.fromkeys(tags + ['catalogue', section] + gameplay))}
        if good_id == 'phosgene':
            row['tags'] = ['haulable', 'catalogue', section]
            row['hazard'] = {'toxic': True}
            row['allowed_transport'] = ['pickup', 'lorry', 'pipe']
        if 'weight' in current:
            row['weight'] = current['weight']
        new_goods.append(row)
        for level, grade_name in enumerate(ladder or ['Standard'], 1):
            new_grades.append({'good_id': good_id, 'level': level, 'name': grade_name, 'value_mult': VALUE[level - 1], 'icon_modifier': ''})
    by_level = {(row['good_id'], int(row['level'])): row for row in kept_grades}
    for good_id, ladder in EXISTING.items():
        assert good_id in ids, good_id
        for level, grade_name in enumerate(ladder, 1):
            row = by_level.get((good_id, level))
            if row is None:
                new_grades.append({'good_id': good_id, 'level': level, 'name': grade_name, 'value_mult': VALUE[level - 1], 'icon_modifier': ''})
            elif row['name'] != grade_name:
                renamed.append((good_id, level, row['name'], grade_name))
                row['name'] = grade_name
    removed = sorted(catalogue - {row['id'] for row in new_goods})
    after_goods = kept_goods + new_goods
    # Grade rows added for game goods on an earlier run are among the kept rows already; do not add them twice.
    extra_grades = [row for row in new_grades if (row['good_id'], row['level']) not in by_level]
    # Grades added to an existing good can appear after the generated section on the first run.
    def grade_key(row):
        return row['good_id'], row['level']
    changed = goods != after_goods or sorted(grades, key=grade_key) != sorted(kept_grades + extra_grades, key=grade_key)
    print('%d goods (%d from the catalogue), %d grade rows; %s' % (len(after_goods), len(new_goods), len(kept_grades) + len(extra_grades), 'changes pending' if changed else 'up to date'))
    for good_id, level, old, new in renamed:
        print('renamed %s G%d: %s -> %s' % (good_id, level, old, new))
    if removed:
        print('removed: ' + ', '.join(removed))
    if write and changed:
        goods_path.write_text(rewrite(goods_path.read_text(), lambda row: row['id'] in catalogue, new_goods, []))
        grades_path.write_text(rewrite(grades_path.read_text(), lambda row: row['good_id'] in catalogue, extra_grades, renamed))
        assert json.dumps(json.loads(goods_path.read_text()), sort_keys=True) == json.dumps(after_goods, sort_keys=True)
        assert sorted(json.dumps(r, sort_keys=True) for r in json.loads(grades_path.read_text())) == sorted(json.dumps(r, sort_keys=True) for r in kept_grades + extra_grades)
        print('written')


def rewrite(text, is_catalogue, new_rows, renamed):
    """Keep the game's hand-formatted rows byte for byte. Rows this script wrote sit one per line at the end of the
    file; those are replaced. A renamed placeholder grade is edited inside its own row only."""
    lines = text.rstrip().split('\n')
    assert lines[-1] == ']'
    is_row = lambda line: line.startswith('  {"') and line.rstrip(',').endswith('}') and '": ' in line
    first = next((i for i, line in enumerate(lines) if is_row(line)), len(lines) - 1)
    assert all(is_row(line) for line in lines[first:-1]), 'expected only one-line rows after the first one'
    tail = [json.loads(line.rstrip(',')) for line in lines[first:-1]]
    for good_id, level, old, new in renamed:
        for row in tail:
            if row.get('good_id') == good_id and int(row.get('level', 0)) == level:
                row['name'] = new
    head = '\n'.join(lines[:first]).rstrip().rstrip(',')
    for good_id, level, old, new in renamed:
        head = rename_in_head(head, good_id, level, old, new)
    rows = [row for row in tail if not is_catalogue(row)] + new_rows
    body = ',\n'.join('  ' + json.dumps(row, ensure_ascii=False) for row in rows)
    return head + (',\n' + body if rows else '') + '\n]\n'


def rename_in_head(head, good_id, level, old, new):
    depth, start = 0, None
    for index, char in enumerate(head):   # grade rows hold no braces or brackets inside strings
        if char in '{[':
            depth += 1
            if depth == 2 and char == '{':
                start = index
        elif char in '}]':
            if depth == 2 and char == '}':
                row = json.loads(head[start:index + 1])
                if row.get('good_id') == good_id and int(row.get('level', 0)) == level and row.get('name') == old:
                    span = head[start:index + 1]
                    fixed = span.replace(json.dumps(old), json.dumps(new, ensure_ascii=False), 1)
                    return head[:start] + fixed + head[index + 1:]
            depth -= 1
    return head


if __name__ == '__main__':
    main()
