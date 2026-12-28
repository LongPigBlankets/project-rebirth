extends RefCounted
## The same cargo travels in settlers' hands, on the ground and in vehicle beds.
const PickupView := preload("res://scripts/pickup_view.gd")
const FreightCrate := preload("res://scripts/freight_crate.gd")
const TOWER_CRANE := preload("res://assets/buildings/construction/tower_crane.glb")
const CRANE_RANGES := {"near":Vector2(0,90), "medium":Vector2(90,190), "far":Vector2(190,0)}
const DROP_SIDES := preload("res://assets/vehicles/trailer_trucks/lorry_sides.glb")
const Masonry := preload("res://scripts/masonry_loads.gd")
const Joinery := preload("res://scripts/joinery_loads.gd")
const Staples := preload("res://scripts/staple_loads.gd")
const Textiles := preload("res://scripts/textile_loads.gd")
# Keep individual models for handlers and storage, pack cases on trucks.
const BOXED := ["mining_equipment","tinned_goods","dry_carbs","packaging","books","cardboard","paper","paint","integrated_electronics","welding_equipment","ceramics","diamond","biowaste","fastener","insulator","milk","beer","wine","bottled_water",
	"carbonated_beverage","vinegar","vegetable_oil","ultrapure_water",
	"window_hardware","thread","clothing","medicine","electrical_components","battery",
	"preserved_fruit","preserved_vegetables","preserved_meat","preserved_fish",
	"bread","cooked_food","cooked_rice","vegetables","fruit",
	"eggs","honey","frozen_fish","frozen_meat","frozen_vegetables","frozen_fruit","frozen_starches",
	"frozen_cooked_food","rations",
	"tea_and_coffee","yeast","hops","tallow",
	"leather_goods",
	"luxury_goods","cold_weather_clothing","industrial_protective_equipment","thermoplastic","thermoset_plastic",
	"bandage","antibiotics","antibacterials","painkillers","iodine",
	"anaesthetics","vaccines","iv_fluid","field_supplies",
	"filter_media","catalyst_alumina","catalyst_co_mo","catalyst_cu_zn","catalyst_fischer_tropsch",
	"catalyst_iron","catalyst_platinum","catalyst_vanadium","catalyst_zeolite",
	"munitions","optics","drill",
	"communications_equipment","silicon_wafer","personal_electronics",
	"meat","cleaning_products","toiletries",
	"alkali","wood_ash",
	"pigment","explosive",
	"berries","mushrooms","fish","cheese","butter",
	"cooked_fish","cooked_meat","cooked_mushrooms"]
# Only goods with an authored in-world model belong here. Never infer cargo from a UI texture.
# Vehicles and local process materials are world units. Keep them out of
# load_plan so a parked ship or train cannot appear on a pickup bed.
const STANDALONE := {
	"wagon": preload("res://assets/goods/props/loose_wagon.glb"),
	"hot_cast_steel": preload("res://assets/goods/props/loose_hot_cast_steel.glb"),
	"semiconductor_gases": preload("res://assets/goods/props/loose_semiconductor_gases.glb"),
	"molten_hematite": preload("res://assets/goods/props/loose_molten_hematite.glb"),
	"molten_steel": preload("res://assets/goods/props/loose_molten_steel.glb"),
	"car": preload("res://assets/goods/props/loose_car.glb"),
	"motorised_cart": preload("res://assets/vehicles/motorised_cart/motorised_cart_g1.glb"),
	"wheelbarrow": preload("res://assets/goods/props/loose_wheelbarrow.glb"),
	"pickup_truck": PickupView.REGULAR,
	"truck": preload("res://assets/vehicles/trailer_trucks/flatbed_regular.glb"),
	"flying_vehicles": preload("res://assets/goods/props/loose_flying_vehicles.glb"),
	"locomotive": preload("res://assets/goods/props/loose_locomotive.glb"),
	"ship": preload("res://assets/goods/props/loose_ship.glb"),
	"agricultural_equipment": preload("res://assets/goods/props/loose_agricultural_equipment.glb"),
	"construction_equipment": preload("res://assets/goods/props/loose_construction_equipment.glb"),
	"military_vehicles": preload("res://assets/goods/props/loose_military_vehicles.glb"),
}
const MODELS := {
	"vanadium_ore": preload("res://assets/goods/props/loose_tantalum_ore.glb"),
	"magnesium_ore": preload("res://assets/goods/props/loose_gypsum.glb"),
	"brine": preload("res://assets/goods/props/loose_water.glb"),
	"e_waste": preload("res://assets/goods/props/metal_scrap.glb"),
	"alumina": preload("res://assets/goods/props/loose_industrial_salt.glb"),
	"vanadium": preload("res://assets/goods/props/aluminium_lod0.glb"),
	"solid_rubbish": preload("res://assets/goods/props/loose_solid_rubbish.glb"),
	"wastewater": preload("res://assets/goods/props/loose_wastewater.glb"),
	"sludge": preload("res://assets/goods/props/loose_sludge.glb"),
	"toxic_waste": preload("res://assets/goods/props/loose_toxic_sludge.glb"),
	"toxic_sludge": preload("res://assets/goods/props/loose_toxic_sludge.glb"),
	"mining_equipment": preload("res://assets/goods/props/loose_mining_equipment.glb"),
	"red_mud": preload("res://assets/goods/props/loose_red_mud.glb"),
	"tinned_goods": preload("res://assets/goods/props/loose_tinned_goods.glb"),
	"dry_carbs": preload("res://assets/goods/props/loose_dry_carbs.glb"),
	"packaging": preload("res://assets/goods/props/loose_packaging.glb"),
	"books": preload("res://assets/goods/props/loose_books.glb"),
	"cardboard": preload("res://assets/goods/props/loose_cardboard.glb"),
	"paper": preload("res://assets/goods/props/loose_paper.glb"),
	"woodchips": preload("res://assets/goods/props/loose_woodchips.glb"),
	"paint": preload("res://assets/goods/props/loose_paint.glb"),
	"integrated_electronics": preload("res://assets/goods/props/loose_integrated_electronics.glb"),
	"welding_equipment": preload("res://assets/goods/props/loose_welding_equipment.glb"),
	"ceramics": preload("res://assets/goods/props/loose_ceramics.glb"),
	"platinum_group_ore": preload("res://assets/goods/props/loose_platinum_group_ore.glb"),
	"molybdenum_ore": preload("res://assets/goods/props/loose_molybdenum_ore.glb"),
	"nickel_ore": preload("res://assets/goods/props/loose_nickel_ore.glb"),
	"rare_earth_ore": preload("res://assets/goods/props/loose_rare_earth_ore.glb"),
	"silver_ore": preload("res://assets/goods/props/loose_silver_ore.glb"),
	"tantalum_ore": preload("res://assets/goods/props/loose_tantalum_ore.glb"),
	"zinc_ore": preload("res://assets/goods/props/loose_zinc_ore.glb"),
	"cassiterite": preload("res://assets/goods/props/loose_cassiterite.glb"),
	"galena": preload("res://assets/goods/props/loose_galena.glb"),
	"ilmenite": preload("res://assets/goods/props/loose_ilmenite.glb"),
	"lithium_ore": preload("res://assets/goods/props/loose_lithium_ore.glb"),
	"manganese_ore": preload("res://assets/goods/props/loose_manganese_ore.glb"),
	"gold_ore": preload("res://assets/goods/props/loose_gold_ore.glb"),
	"copper_ore": preload("res://assets/goods/props/loose_copper_ore.glb"),
	"cobalt_ore": preload("res://assets/goods/props/loose_cobalt_ore.glb"),
	"chromium_ore": preload("res://assets/goods/props/loose_chromium_ore.glb"),
	"bauxite": preload("res://assets/goods/props/loose_bauxite.glb"),
	"tyre": preload("res://assets/goods/props/loose_tyre.glb"),
	"window": Joinery.WINDOW,
	"carbon_fibre": preload("res://assets/goods/props/loose_carbon_fibre.glb"),
	"carbon": preload("res://assets/goods/props/loose_carbon.glb"),
	"tungsten_ore": preload("res://assets/goods/props/loose_tungsten_ore.glb"),
	"mixed_ore": preload("res://assets/goods/props/loose_mixed_ore.glb"),
	"wood_ash": preload("res://assets/goods/props/loose_wood_ash.glb"),
	"silicon_wafer": preload("res://assets/goods/props/loose_silicon_wafer.glb"),
	"furniture": preload("res://assets/goods/props/loose_furniture.glb"),
	"home_appliances": preload("res://assets/goods/props/loose_home_appliances.glb"),
	"personal_electronics": preload("res://assets/goods/props/loose_personal_electronics.glb"),
	"broken_weapons": preload("res://assets/goods/props/loose_broken_weapons.glb"),
	"ranged_weapons": preload("res://assets/goods/props/loose_ranged_weapons.glb"),
	"broken_tools": preload("res://assets/goods/props/loose_broken_tools.glb"),
	"armour": preload("res://assets/goods/props/loose_armour.glb"),
	"iron": preload("res://assets/goods/props/loose_iron.glb"),
	"steel": preload("res://assets/goods/props/loose_steel.glb"),
	"sponge_iron": preload("res://assets/goods/props/loose_sponge_iron.glb"),
	"brick": preload("res://assets/goods/props/loose_brick.glb"),
	"glass": preload("res://assets/goods/props/loose_glass.glb"),
	"copper_foil": preload("res://assets/goods/props/loose_copper_foil.glb"),
	"hides": preload("res://assets/goods/props/loose_hides.glb"),
	"tungsten": preload("res://assets/goods/props/loose_tungsten.glb"),
	"tantalum": preload("res://assets/goods/props/loose_tantalum.glb"),
	"mineral_salts": preload("res://assets/goods/props/loose_mineral_salts.glb"),
	"lithium_salt": preload("res://assets/goods/props/loose_lithium_salt.glb"),
	"fertiliser": preload("res://assets/goods/props/loose_fertiliser.glb"),
	"flux": preload("res://assets/goods/props/loose_flux.glb"),
	"industrial_salt": preload("res://assets/goods/props/loose_industrial_salt.glb"),
	"lime": preload("res://assets/goods/props/loose_lime.glb"),
	"water": preload("res://assets/goods/props/loose_water.glb"),
	"medical_imaging_equipment": preload("res://assets/goods/props/loose_medical_imaging_equipment.glb"),
	"agri_forestry_robots": preload("res://assets/goods/props/loose_agri_forestry_robots.glb"),
	"drones": preload("res://assets/goods/props/loose_drones.glb"),
	"industrial_robots": preload("res://assets/goods/props/loose_industrial_robots.glb"),
	"medical_robots": preload("res://assets/goods/props/loose_medical_robots.glb"),
	"melee_weapons": preload("res://assets/goods/props/loose_melee_weapons.glb"),
	"broken_ranged_weapons": preload("res://assets/goods/props/loose_broken_ranged_weapons.glb"),
	"large_munitions": preload("res://assets/goods/props/loose_large_munitions.glb"),
	"catalyst_ziegler_natta": preload("res://assets/goods/props/loose_catalyst_ziegler_natta.glb"),
	"medical_equipment": preload("res://assets/goods/props/loose_medical_equipment.glb"),
	"fibre_crops": preload("res://assets/goods/props/loose_fibre_crops.glb"),
	"silk": preload("res://assets/goods/props/loose_silk.glb"),
	"aramid": preload("res://assets/goods/props/loose_aramid.glb"),
	"rubber": preload("res://assets/goods/props/loose_rubber.glb"),
	"sugar_beets": preload("res://assets/goods/props/loose_sugar_beets.glb"),
	"grasses": preload("res://assets/goods/props/loose_grasses.glb"),
	"sugarcane": preload("res://assets/goods/props/loose_sugarcane.glb"),
	"legumes": preload("res://assets/goods/props/loose_legumes.glb"),
	"oilseed": preload("res://assets/goods/props/loose_oilseed.glb"),
	"animal_feed": preload("res://assets/goods/props/loose_animal_feed.glb"),
	"biowaste": preload("res://assets/goods/props/loose_biowaste.glb"),
	"perished_food": preload("res://assets/goods/props/loose_perished_food.glb"),
	"wood": preload("res://assets/goods/props/loose_wood.glb"),
	"solid_biofuel": preload("res://assets/goods/props/loose_solid_biofuel.glb"),
	"agricultural_waste": preload("res://assets/goods/props/loose_agricultural_waste.glb"),
	"forestry_waste": preload("res://assets/goods/props/loose_forestry_waste.glb"),
	"compost": preload("res://assets/goods/props/loose_lignin.glb"),
	"lignin": preload("res://assets/goods/props/loose_lignin.glb"),
	"window_frame": Joinery.FRAME,
	"window_glazing": Joinery.GLAZING,
	"insulation": preload("res://assets/goods/props/loose_insulation.glb"),
	"copper_plates": preload("res://assets/goods/props/loose_copper_plates.glb"),
	"sawn_lumber": Joinery.LUMBER,
	"roof_tiles": Masonry.CLAY,
	"concrete_block": preload("res://assets/goods/props/loose_concrete_block.glb"),
	"rebar": preload("res://assets/goods/props/loose_rebar.glb"),
	"cement": preload("res://assets/goods/props/loose_cement.glb"),
	"concrete": preload("res://assets/goods/props/loose_cement.glb"),
	"starch_roots": preload("res://assets/goods/props/loose_starch_roots.glb"),
	"waste_metal": preload("res://assets/goods/props/loose_waste_metal.glb"),
	"coke": preload("res://assets/goods/props/loose_coke.glb"),
	"charcoal": preload("res://assets/goods/props/loose_charcoal.glb"),
	"sand": preload("res://assets/goods/props/loose_sand.glb"),
	"gypsum": preload("res://assets/goods/props/loose_gypsum.glb"),
	"spoil": preload("res://assets/goods/props/loose_spoil.glb"),
	"clay": preload("res://assets/goods/props/loose_clay.glb"),
	"dirt": preload("res://assets/goods/props/loose_dirt.glb"),
	"bog_iron_oxide": preload("res://assets/goods/props/loose_bog_iron_oxide.glb"),
	"limestone": preload("res://assets/goods/props/loose_limestone.glb"),
	"fuel_coal": preload("res://assets/goods/props/loose_fuel_coal.glb"),
	"coal": preload("res://assets/goods/props/loose_coal.glb"),
	"sugar": preload("res://assets/goods/props/loose_sugar.glb"),
	"rice": preload("res://assets/goods/props/loose_rice.glb"),
	"grains": preload("res://assets/goods/props/loose_grains.glb"),
	"flour": preload("res://assets/goods/props/loose_flour.glb"),
	"wool": preload("res://assets/goods/props/loose_wool.glb"),
	"thread": preload("res://assets/goods/props/loose_thread.glb"),
	"fabric": preload("res://assets/goods/props/loose_fabric.glb"),
	"hydraulic_equipment": preload("res://assets/goods/props/loose_hydraulic_equipment.glb"),
	"engine": preload("res://assets/goods/props/loose_engine.glb"),
	"compressor": preload("res://assets/goods/props/loose_compressor.glb"),
	"printed_circuit_board": preload("res://assets/goods/props/loose_printed_circuit_board.glb"),
	"transformer": preload("res://assets/goods/props/loose_transformer.glb"),
	"chips": preload("res://assets/goods/props/loose_chips.glb"),
	"computers": preload("res://assets/goods/props/loose_computers.glb"),
	"motor": preload("res://assets/goods/props/loose_motor.glb"),
	"lighting": preload("res://assets/goods/props/loose_lighting.glb"),
	"acetylene": preload("res://assets/goods/props/acetylene_lod0.glb"),
	"acid": preload("res://assets/goods/props/acid_lod0.glb"),
	"air_gas": preload("res://assets/goods/props/air_gas_compressed_air_lod0.glb"),
	"alloy_scrap": preload("res://assets/goods/props/alloy_scrap_lod0.glb"),
	"aluminium": preload("res://assets/goods/props/aluminium_lod0.glb"),
	"amine": preload("res://assets/goods/props/amine_lod0.glb"),
	"ammonia": preload("res://assets/goods/props/ammonia_lod0.glb"),
	"ammonia_liquor": preload("res://assets/goods/props/ammonia_liquor_lod0.glb"),
	"aromatics": preload("res://assets/goods/props/aromatics_lod0.glb"),
	"black_water": preload("res://assets/goods/props/black_water_lod0.glb"),
	"calcium_carbide": preload("res://assets/goods/props/calcium_carbide_lod0.glb"),
	"carbon_dioxide": preload("res://assets/goods/props/carbon_dioxide_lod0.glb"),
	"carbon_monoxide": preload("res://assets/goods/props/carbon_monoxide_lod0.glb"),
	"chlorine": preload("res://assets/goods/props/chlorine_lod0.glb"),
	"coal_gas": preload("res://assets/goods/props/coal_gas_lod0.glb"),
	"cobalt": preload("res://assets/goods/props/cobalt_lod0.glb"),
	"conductive_alloy": preload("res://assets/goods/props/conductive_alloy_lod0.glb"),
	"copper": preload("res://assets/goods/props/copper_lod0.glb"),
	"crude_oil": preload("res://assets/goods/props/crude_oil_lod0.glb"),
	"durable_alloy": preload("res://assets/goods/props/durable_alloy_lod0.glb"),
	"ethane": preload("res://assets/goods/props/ethane_lod0.glb"),
	"ethanol": preload("res://assets/goods/props/ethanol_lod0.glb"),
	"ferrochrome": preload("res://assets/goods/props/ferrochrome_lod0.glb"),
	"ferromanganese": preload("res://assets/goods/props/ferromanganese_lod0.glb"),
	"flexible_alloy": preload("res://assets/goods/props/flexible_alloy_lod0.glb"),
	"fluorine": preload("res://assets/goods/props/fluorine_lod0.glb"),
	"formaldehyde": preload("res://assets/goods/props/formaldehyde_lod0.glb"),
	"fuel_gas": preload("res://assets/goods/props/fuel_gas_lod0.glb"),
	"gold": preload("res://assets/goods/props/gold_lod0.glb"),
	"heavy_oil_fraction": preload("res://assets/goods/props/heavy_oil_fraction_lod0.glb"),
	"high_temperature_alloy": preload("res://assets/goods/props/high_temperature_alloy_lod0.glb"),
	"hydrogen": preload("res://assets/goods/props/hydrogen_lod0.glb"),
	"lead": preload("res://assets/goods/props/lead_lod0.glb"),
	"light_oil": preload("res://assets/goods/props/light_oil_lod0.glb"),
	"lightweight_alloy": preload("res://assets/goods/props/lightweight_alloy_lod0.glb"),
	"lithium": preload("res://assets/goods/props/lithium_lod0.glb"),
	"lubricant": preload("res://assets/goods/props/lubricant_lod0.glb"),
	"magnesium": preload("res://assets/goods/props/magnesium_lod0.glb"),
	"magnetic_core": preload("res://assets/goods/props/magnetic_core_lod0.glb"),
	"medium_oil_fraction": preload("res://assets/goods/props/medium_oil_fraction_lod0.glb"),
	"methane": preload("res://assets/goods/props/methane_lod0.glb"),
	"methanol": preload("res://assets/goods/props/methanol_lod0.glb"),
	"molybdenum": preload("res://assets/goods/props/molybdenum_lod0.glb"),
	"naphtha": preload("res://assets/goods/props/naphtha_lod0.glb"),
	"nickel": preload("res://assets/goods/props/nickel_lod0.glb"),
	"nitrogen": preload("res://assets/goods/props/nitrogen_lod0.glb"),
	"oil_waste": preload("res://assets/goods/props/oil_waste_lod0.glb"),
	"olefins": preload("res://assets/goods/props/olefins_lod0.glb"),
	"oxygen": preload("res://assets/goods/props/oxygen_lod0.glb"),
	"phosgene": preload("res://assets/goods/props/phosgene_lod0.glb"),
	"platinum_group_metals": preload("res://assets/goods/props/platinum_group_metals_lod0.glb"),
	"rare_earths": preload("res://assets/goods/props/rare_earths_lod0.glb"),
	"silicon": preload("res://assets/goods/props/silicon_lod0.glb"),
	"silver": preload("res://assets/goods/props/silver_lod0.glb"),
	"sodium_metal": preload("res://assets/goods/props/sodium_metal_lod0.glb"),
	"sour_water": preload("res://assets/goods/props/sour_water_lod0.glb"),
	"tar": preload("res://assets/goods/props/tar_lod0.glb"),
	"tin": preload("res://assets/goods/props/tin_lod0.glb"),
	"titanium": preload("res://assets/goods/props/titanium_lod0.glb"),
	"vacuum_residue": preload("res://assets/goods/props/vacuum_residue_lod0.glb"),
	"zinc": preload("res://assets/goods/props/zinc_lod0.glb"),
	"bottles": preload("res://assets/goods/props/loose_bottles.glb"),
	"scrap": preload("res://assets/goods/props/metal_scrap.glb"),
	"salvaged_plastic": preload("res://assets/goods/props/loose_salvaged_plastic.glb"),
	"slag": preload("res://assets/goods/props/slag_lod0.glb"),
	"beer": preload("res://assets/goods/props/loose_beer.glb"),
	"bottled_water": preload("res://assets/goods/props/loose_bottled_water.glb"),
	"broken_glass": preload("res://assets/goods/props/loose_broken_glass.glb"),
	"carbonated_beverage": preload("res://assets/goods/props/loose_carbonated_beverage.glb"),
	"diesel": preload("res://assets/goods/props/loose_diesel.glb"),
	"fastener": preload("res://assets/goods/props/loose_fastener.glb"),
	"chassis": preload("res://assets/goods/props/loose_chassis.glb"),
	"frame": preload("res://assets/goods/props/loose_frame.glb"),
	"hematite": preload("res://assets/goods/props/loose_hematite.glb"),
	"insulator": preload("res://assets/goods/props/loose_insulator.glb"),
	"kerosene": preload("res://assets/goods/props/loose_kerosene.glb"),
	"leather": preload("res://assets/goods/props/loose_leather.glb"),
	"milk": preload("res://assets/goods/props/loose_milk.glb"),
	"moving_parts": preload("res://assets/goods/props/loose_moving_parts.glb"),
	"piping": preload("res://assets/goods/props/loose_piping.glb"),
	"sheet": preload("res://assets/goods/props/loose_sheet.glb"),
	"solvent": preload("res://assets/goods/props/loose_solvent.glb"),
	"sulfur": preload("res://assets/goods/props/loose_sulfur.glb"),
	"tool": preload("res://assets/goods/props/loose_tool.glb"),
	"ultrapure_water": preload("res://assets/goods/props/loose_ultrapure_water.glb"),
	"vegetable_oil": preload("res://assets/goods/props/loose_vegetable_oil.glb"),
	"vessel": preload("res://assets/goods/props/loose_vessel.glb"),
	"vinegar": preload("res://assets/goods/props/loose_vinegar.glb"),
	"wine": preload("res://assets/goods/props/loose_wine.glb"),
	"wire": preload("res://assets/goods/props/loose_wire.glb"),
}
# Same cross-section with different cut lengths. A partial bundle occupies one place.
const REBAR := {
	"pickup": preload("res://assets/goods/props/loose_rebar_pickup.glb"),
	"lorry": preload("res://assets/goods/props/loose_rebar_lorry.glb"),
}
const REBAR_KG := {"pickup":15,"lorry":100}
const STALE_DIESEL := preload("res://assets/goods/props/loose_stale_diesel.glb")
const Electrical := preload("res://scripts/electrical_loads.gd")
const Freight := preload("res://scripts/goods_loads.gd")
const Inventory := preload("res://scripts/graded_inventory.gd")
const Machinery := preload("res://scripts/machinery_loads.gd")
const Carts := preload("res://scripts/cart_logistics.gd")

# Rows start at the cab and run along local +Z. Measured after the vehicle
# rotations and the flatbed's fifth-wheel offset in FrontierView.
const BEDS := {
	"wheelbarrow": {"columns":2, "rows":2, "floor":0.62, "first":-0.19, "spacing":0.38},
	"pickup": {"columns":2, "rows":4, "floor":0.835, "first":0.63, "spacing":0.51},
	"lorry": {"columns":4, "rows":22, "floor":1.492, "first":-3.30, "spacing":0.52},
	"cart": {"columns":2, "rows":2, "floor":0.648, "first":0.394, "spacing":0.52},
}
# Smaller cases fit between the pickup wheel arches three abreast.
# Use standard slots for mixed cargo so bigger items keep their clearance.
const SMALL_CASE_BEDS := {
	"pickup": {"columns":3, "rows":6, "first":0.5575, "spacing":0.335},
	"cart": {"columns":3, "rows":3, "first":0.319, "spacing":0.335},
}
# Dedicated loose piles grow in volume instead of repeating slot-sized models.
const GROUND_HEAPS := ["vanadium_ore","magnesium_ore","alumina","e_waste","solid_rubbish","woodchips","platinum_group_ore","molybdenum_ore","nickel_ore","rare_earth_ore","silver_ore","tantalum_ore","zinc_ore",
	"cassiterite","galena","ilmenite","lithium_ore","manganese_ore",
	"gold_ore","copper_ore","cobalt_ore","chromium_ore","bauxite","carbon","tungsten_ore","mixed_ore","salvaged_plastic","sulfur","wood_ash","perished_food","silicon","coal","fuel_coal","limestone","bog_iron_oxide","dirt","clay",
	"spoil","sand","gypsum","charcoal","coke","waste_metal","starch_roots","sugar_beets",
	"solid_biofuel","agricultural_waste","forestry_waste","lignin","compost"]
## A pile on the ground shows one load for each of these many units, up to PILE_MAX.
const PILE_UNITS := 10
const PILE_MAX := 3

static func supports(good: String) -> bool:
	return good in MODELS or good in BOXED

static func create(good: String,grade: int = 1,compact: bool = true, amount:int = 1) -> Node3D:
	if good in BOXED and good not in MODELS: return FreightCrate.create(good)
	var item := Node3D.new()
	item.name = "LooseCargo"
	item.set_meta("good",good)
	if good in MODELS:
		var scene: PackedScene = STALE_DIESEL if good == "diesel" and grade == 1 else MODELS[good]
		if good=="roof_tiles": scene=Masonry.roof_model(grade)
		if good=="air_gas": scene=Freight.air(grade,0)
		var model := scene.instantiate() as Node3D
		# Keep the original small-vehicle and handheld models for hopper freight.
		if good=="chassis":
			var finish:=preload("res://scripts/industrial_surface.gd").for_mesh("Chassis",false,true)
			for shell:MeshInstance3D in model.find_children("*","MeshInstance3D",true,false):
				shell.material_override=finish
		elif good=="thread": Textiles.fill_thread_box(model,amount)
		elif good in ["slag","alloy_scrap"]: model.scale *= .225
		elif good in ["ferrochrome","ferromanganese"]: model.scale *= .64
		elif compact and (good in Textiles.BOLTS or good=="insulation"): model.scale *= .5
		elif compact and good=="tyre": model.scale *= .78
		elif compact and good=="mining_equipment": model.scale *= .30
		elif compact and good in Joinery.COMPACT: model.scale *= Joinery.COMPACT[good]
		elif compact and good in Machinery.COMPACT: model.scale *= Machinery.COMPACT[good]
		elif compact and good in Electrical.CARRY: model.scale *= Electrical.CARRY[good]
		elif good in Freight.SHAPES: model.scale *= Freight.CARRY_SCALE[Freight.SHAPES[good]]
		item.add_child(model)
	return item

# Each slot has two bands. Fit the pieces by their rotated extents and divide
# the spare room between the edges and the gap. Keep each slot stable on reload.
static func _pack_containers(item: Node3D,seed_value: int,extra: bool = true) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	var turn := rng.randi_range(0,3)
	var slot := Vector2(0.54,0.50) if turn%2==0 else Vector2(0.50,0.54)
	var rows := 2 if extra else 1
	var depth := slot.y/rows
	for row in rows:
		if row: item.add_child(MODELS.bottles.instantiate())
		var pair: Node3D = item.get_child(row)
		var bottle: MeshInstance3D = pair.get_node("Bottle")
		var tub: MeshInstance3D = pair.get_node("Tub")
		var side := -1.0 if rng.randf()<0.5 else 1.0
		var tipped := rng.randf()<0.45
		# A fallen bottle fits beside the short edge of a tub.
		if tipped:
			var wobble := 0.18 if slot.x>0.5 else 0.075
			bottle.rotation = Vector3(side*PI/2,PI/2+rng.randf_range(-wobble,wobble),0)
			tub.rotation.y = PI/2+rng.randf_range(-0.025,0.025)
		else:
			tub.rotation.y = rng.randf_range(-0.25,0.25)
		if rng.randf()<0.5: tub.rotation.y += PI
		var glass := Transform3D(bottle.basis,Vector3.ZERO)*bottle.get_aabb()
		var box := Transform3D(tub.basis,Vector3.ZERO)*tub.get_aabb()
		var room := slot.x-glass.size.x-box.size.x
		var gap := rng.randf_range(0.003,minf(room,0.027))
		var left := -slot.x/2+rng.randf_range(0,room-gap)
		bottle.position.x = left-glass.position.x
		tub.position.x = left+glass.size.x+gap-box.position.x
		bottle.position.y = -glass.position.y
		bottle.position.z = rng.randf_range(-depth/2-glass.position.z,depth/2-glass.end.z)
		tub.position.z = rng.randf_range(-depth/2-box.position.z,depth/2-box.end.z)
		pair.rotation.y = turn*PI/2
		pair.position = pair.basis*Vector3(0,0,depth*(row-(rows-1)*0.5))
		if rng.randf()<0.5: pair.rotation.y += PI

## Share the vehicle scene and pivot between parked goods and active vehicles.
static func build_vehicle(parent: Node3D, good: String) -> void:
	var model:=STANDALONE[good].instantiate() as Node3D
	model.rotation.y=PI
	if good=="wheelbarrow":
		model.name="WheelbarrowVisual"
	elif good=="truck":
		model.name="LorryVisual"
		# The flatbed's origin is at the fifth wheel.
		model.position.z=-4.35
	elif good=="car":
		model.name="CarVisual"
	else:
		model.name="MotorisedCartVisual"
	preload("res://scripts/detail_levels.gd").join(model)
	parent.add_child(model)

## Loose loads spread across the ground. Boards stack within each load.
static func pile(parent: Node3D,good: String,amount: int,grade: int = 1) -> void:
	if good in STANDALONE:
		if good=="construction_equipment" and grade==3:
			var tower := TOWER_CRANE.instantiate() as Node3D
			for part in tower.find_children("*","MeshInstance3D",true,false):
				var limits: Vector2 = CRANE_RANGES[part.name.get_slice("_",1)]
				part.visibility_range_begin = limits.x
				part.visibility_range_end = limits.y
				part.visibility_range_begin_margin = 0
				part.visibility_range_end_margin = 0
			preload("res://scripts/detail_levels.gd").join(tower)
			parent.add_child(tower)
		elif good=="pickup_truck": PickupView.build(parent,false)
		elif good in ["truck","motorised_cart","wheelbarrow"]: build_vehicle(parent,good)
		else:
			var parked:=STANDALONE[good].instantiate() as Node3D
			if good=="wagon": parked.rotation.y=-PI/2
			preload("res://scripts/detail_levels.gd").join(parked)
			parent.add_child(parked)
		return
	if good=="tyre":
		Carts.Tyres.ground(parent,MODELS.tyre,amount)
		return
	if good=="sawn_lumber":
		Joinery.ground_lumber(parent,amount)
		return
	if good in Joinery.WINDOWS:
		Joinery.ground_frames(parent,good,amount)
		return
	if good in Masonry.PACK_UNITS:
		var scene:PackedScene=Masonry.roof_model(grade) if good=="roof_tiles" else MODELS[good]
		Masonry.ground(parent,good,scene,amount)
		return
	if good=="rebar" and amount>2:
		# A full short cut fits the two-metre tile. Keep small offcuts portable.
		_place_rebar(parent,"pickup",mini(4,ceili(float(amount)/REBAR_KG.pickup)),0.,0.)
		return
	if good in GROUND_HEAPS:
		var pile_model:=create(good,grade)
		pile_model.scale*=pow(clampi(amount,1,27),1.0/3.0)
		parent.add_child(pile_model)
		return
	if good in Staples.BULK:
		var heap:=create(good,grade)
		heap.scale=Staples.heap_scale(mini(amount,60),false)
		parent.add_child(heap)
		return
	if good in Staples.SACKS:
		Staples.ground_sacks(parent,good,amount,MODELS[good])
		return
	var count := clampi(ceili(float(amount)/Textiles.PACK.get(good,PILE_UNITS)),1,PILE_MAX)
	if good=="wool":
		# Loose balls, with a small irregular gap between windings.
		var centres:=[Vector2.ZERO,Vector2(.29,-.07),Vector2(-.24,.17),Vector2(-.19,-.18),
			Vector2(.11,.245),Vector2(.055,-.32),Vector2(.39,.20),Vector2(-.47,-.08),Vector2(-.13,.425)]
		var turn:=fposmod(parent.position.x*1.31+parent.position.z,TAU)
		for i in mini(centres.size(),amount):
			var ball:=create(good,grade,false)
			var at:Vector2=centres[i].rotated(turn)
			ball.position=Vector3(at.x,0,at.y)
			ball.rotation.y=2.4*i+.71+turn
			parent.add_child(ball)
		return
	if good=="thread":
		for i in count:
			var box:=create(good,grade,false,amount-i*Textiles.PACK.thread)
			box.position.x=(i-(count-1)*.5)*.57
			parent.add_child(box)
		return
	if good in Textiles.BOLTS:
		for i in count:
			var bolt:=create(good,grade,false)
			bolt.position.z=(i-(count-1)*.5)*.395
			bolt.rotation.y=.05*sin(4.0*i+parent.position.x)
			parent.add_child(bolt)
		return
	var top := Vector3(0,FreightCrate.SIZE.y,0) if good in BOXED and good not in MODELS else Vector3(0,0,0.51)
	var spots := [Vector3(-0.29,0,0),Vector3(0.29,0,0),top]
	if good in FreightCrate.SMALL_GOODS:
		for i in spots.size():
			spots[i] *= FreightCrate.SMALL_SCALE
	if good=="diesel" and count>1:
		var spacing:=.365 if grade==1 else .332
		for i in count:
			spots[i]=Vector3((i-(count-1)*.5)*spacing,0,0)
	if good=="biowaste" and count>1:
		spots = [Vector3(-.208,0,-.125),Vector3(.215,0,-.15),Vector3(.061,0,.245)]
	if good=="wood" and count>1:
		# Interlock the third group between the two rows of roundwood.
		spots = [Vector3(-.224,0,-.026),Vector3(.224,0,.043),Vector3(0,.369,.009)]
	if good=="leather":
		var back := -0.35 if count==3 else 0.0
		spots = [Vector3(-0.37,0,back),Vector3(0.37,0,back),Vector3(0,0,0.35)]
	# Two large units fit on a two-metre ground tile.
	var electrical := good in Electrical.GROUND
	if good in ["chassis","mining_equipment","medical_imaging_equipment","agri_forestry_robots","home_appliances","furniture"]:
		parent.add_child(create(good,grade,false))
		return
	if good=="transformer" or (good in Machinery.PICKUP and not electrical):
		for i in mini(2,amount):
			var unit:=create(good,grade,false)
			var offset:=0.0 if amount==1 else (i-0.5)*0.995
			if good=="hydraulic_equipment": unit.position.x=offset
			else: unit.position.z=offset
			parent.add_child(unit)
		return
	if electrical:
		var step:float = Electrical.GROUND[good]
		var z := -step*0.45 if count==3 else 0.0
		spots = [Vector3(-step/2,0,z),Vector3(step/2,0,z),Vector3(0,0,step*0.55)]
	for i in range(count):
		var item := create(good,grade,not electrical)
		if electrical:
			var seed_value := hash([good,Vector3i(parent.position.floor()),i])
			Electrical.arrange(item.get_child(0),good,Vector2.ONE*Electrical.GROUND[good],seed_value)
			if good=="printed_circuit_board":
				Electrical.stack_boards(item.get_child(0),mini(PILE_UNITS,amount-i*PILE_UNITS))
		if count > 1: item.position = spots[i]
		if good=="biowaste": item.rotation.y = [.19,-.55,.81][i]
		if good=="wood":
			item.rotation.y = .039*cos(i*3.0)
			if i==1: item.rotation.y += PI
		if good == "scrap": item.rotation.y = -PI/4 + i*2.4
		if good == "bottles":
			var cell := Vector3i(parent.position.floor())
			_pack_containers(item,hash(Vector3i(cell.x,i,cell.z)),amount>1)
		parent.add_child(item)

## Match loads.fill_step, using the live vehicle capacity. A partial load
## rounds to the nearest quarter, with ties going to the fuller load.
static func load_plan(cargo: Dictionary,slots: int,capacity: int,truck: bool = false) -> Array[String]:
	var amounts := {}
	var total := 0.0
	for token in cargo:
		var good := Inventory.good(str(token))
		var amount := int(DataSchema.number(cargo[token]))
		if amount > 0 and supports(good):
			# G1 is stale diesel. All higher grades share the clean can.
			if good == "diesel" and Inventory.grade(str(token)) > 1: good = "diesel@2"
			if good=="roof_tiles": good=Inventory.key(good,mini(3,Inventory.grade(str(token))))
			if good=="air_gas": good=Inventory.key(good,Inventory.grade(str(token)))
			var weight := amount*Definitions.unit_weight(Inventory.good(good))
			amounts[good] = amounts.get(good,0.0)+weight
			total += weight
	var plan: Array[String] = []
	if total == 0 or capacity <= 0: return plan
	var quarters := clampi(roundi(4.0*total/capacity),1,4)
	var count := roundi(slots*quarters/4.0)
	# Use the same proportional allocator for exact pack counts and mixed roof grades.
	if truck:
		var first:=Inventory.good(amounts.keys()[0])
		if first=="mining_equipment" and amounts.size()==1:
			count=1 # One full-bed case or one sealed lorry container.
		if first in Masonry.PACK_UNITS and cargo.keys().all(func(id): return cargo[id]<=0 or Inventory.good(id)==first):
			count=Masonry.packs(first,mini(int(total),capacity))
	# Share the visible slots proportionally. Start with the largest loads
	# when there are more kinds than visible slots.
	var goods := amounts.keys()
	goods.sort_custom(func(a,b): return amounts[a] > amounts[b] or (amounts[a] == amounts[b] and a < b))
	var shown := {}
	for good in goods:
		if plan.size() == count: return plan
		plan.append(good)
		shown[good] = 1
	while plan.size() < count:
		var next: String = goods[0]
		for good in goods:
			if amounts[good]*count-shown[good]*total > amounts[next]*count-shown[next]*total:
				next = good
		plan.append(next)
		shown[next] += 1
	return plan

# Unfolded hides use one wide column in a pickup and three across a lorry.
# Stack them from the cab back, keeping the normal quarter-load increments.
static func _load_leather(parent: Node3D,kind: String,bed: Dictionary,count: int) -> void:
	var columns := 3 if kind=="lorry" else 1
	var layers := 3 if kind=="pickup" else (2 if kind=="lorry" else 4)
	var factor := 0.6 if kind=="wheelbarrow" else 1.0
	var start := float(bed.first)-float(bed.spacing)*0.5+0.34
	if kind in ["cart","wheelbarrow"]: start = bed.first+bed.spacing*0.5
	for i in count:
		var stack := floori(float(i)/layers)
		var item := create("leather")
		item.scale *= factor
		item.position = Vector3((stack%columns-(columns-1)*0.5)*0.73,
			bed.floor+(i%layers)*0.117*factor,start+floori(float(stack)/columns)*0.68)
		if i%2: item.rotation.y=PI
		parent.add_child(item)

static func _place_rebar(parent:Node3D,kind:String,bundles:int,floor_y:float,centre_z:float) -> void:
	# 158 mm timber bearers laid across each bundle. Centre the load between the arches.
	for i in bundles:
		var bundle:=REBAR[kind].instantiate() as Node3D
		bundle.position=Vector3((i-(bundles-1)*.5)*.162,floor_y,centre_z)
		parent.add_child(bundle)

# Stale cans include a projecting spill. Leave room for it in mixed loads too.
static func _load_diesel(parent: Node3D, plan: Array[String], floor_y: float, quarter: int) -> void:
	var stale:="diesel" in plan
	var pitch:=Vector2(.365,.224) if stale else Vector2(.332,.167)
	var rows:=9 if stale else 12
	var i:=0
	for row in roundi(rows*quarter/4.0):
		var z:=1.4+(row-(rows-1)*.5)*pitch.y
		var width:=3 if z+pitch.y*.5>1.04 and z-pitch.y*.5<1.82 else 4
		for col in width:
			var item:=create("diesel",Inventory.grade(plan[i%plan.size()]))
			item.position=Vector3((col-(width-1)*.5)*pitch.x,floor_y,z)
			parent.add_child(item)
			i+=1

static func _needs_sides(token: String) -> bool:
	var good := Inventory.good(token)
	if good in BOXED or good in Machinery.PICKUP or good in Masonry.PACK_UNITS or good in Joinery.COMPACT or good in ["transformer","rebar"]: return false
	return Freight.SHAPES.get(good,"") not in ["pallet","rods","tank","ore","slabs"]

# Keep the gates on the vehicle while the cargo underneath is re-packed.
static func _set_drop_sides(node: Node3D, raised: bool) -> void:
	var sides := node.get_node_or_null("DropSides") as Node3D
	if raised and sides == null:
		sides = DROP_SIDES.instantiate()
		sides.name = "DropSides"
		sides.position.y = BEDS.lorry.floor
		node.add_child(sides)
	elif not raised and sides != null:
		node.remove_child(sides)
		sides.queue_free()

# Each flatbed mesh includes the platform, headboard and underframe.
# Keep the wheel pivots and cab visible while the hopper supplies its own frame.
static func _set_flatbed(node: Node3D, shown: bool) -> void:
	var truck:=node.get_node_or_null("LorryVisual")
	if truck==null: return
	var pivot:=truck.find_child("Trailer_pivot",true,false)
	if pivot==null: return
	for part in pivot.get_children():
		if part is MeshInstance3D and part.name.begins_with("Trailer_"):
			part.visible=shown

# Animate the detachable body on the trailer. The cab, chassis and
# authoritative inventory never move with this presentation-only tween.
static func _swap_body(body:Node3D,install:bool) -> void:
	if body.has_meta("body_motion"):
		var previous:Tween=body.get_meta("body_motion")
		if previous.is_valid(): previous.kill()
	var motion:=body.create_tween()
	body.set_meta("body_motion",motion)
	if install:
		body.position.y=1.25
		motion.tween_property(body,"position:y",0.0,0.46).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	else:
		body.name="DepartingBody"
		motion.tween_property(body,"position:y",1.25,0.30).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		motion.tween_callback(body.queue_free)

## Heaps are modelled at each quarter of a load. While one is being poured it grows between them, so that it rises evenly.
static func raise_heap(node: Node3D,cart: Dictionary) -> void:
	var pile:=node.get_node_or_null("Cargo/BulkHeap") as Node3D
	if pile==null: return
	var share:=Carts.weight(cart)/Carts.capacity(cart)
	pile.scale.y=clampf(4.0*share/clampi(roundi(4.0*share),1,4),0.05,1.5)

static func update_vehicle(node: Node3D,cart: Dictionary) -> void:
	var kind: String = cart.get("vehicle_kind","cart")
	if not BEDS.has(kind): return
	var cargo: Dictionary = {} if cart.get("broken",false) else DataSchema.dictionary(cart.get("cargo"))
	var same_bed:bool = node.get_meta("cargo_kind","")==kind
	var body:String=cart.get("body_good","") if kind=="lorry" and not cart.get("broken",false) else ""
	if same_bed and node.get_meta("last_cargo",{})==cargo and node.get_meta("fitted_good","")==body: return
	node.set_meta("fitted_good",body)
	node.set_meta("cargo_kind",kind)
	node.set_meta("last_cargo",cargo.duplicate())
	var bed: Dictionary = BEDS[kind]
	var small_cases := kind in SMALL_CASE_BEDS and not cargo.is_empty() and cargo.keys().all(
		func(token): return Inventory.good(token) in FreightCrate.SMALL_GOODS)
	if small_cases:
		bed = bed.merged(SMALL_CASE_BEDS[kind],true)
	var plan := load_plan(cargo,bed.rows*bed.columns,Carts.capacity(cart),Carts.single_good(cart))
	if small_cases:
		plan.resize(clampi(Carts.count(cart),0,plan.size()))
	# Fit a tank when the job is accepted. A single visual token labels
	# the empty vessel, without inserting a unit into cargo or the ledger.
	var empty_body:=plan.is_empty() and not body.is_empty() and Carts.count(cart)==0
	if empty_body and Freight.needs_tank(Inventory.good(body)) and Carts.compatible(cart,Inventory.good(body)):
		plan.append(body)
	var first := Inventory.good(plan[0]) if not plan.is_empty() else ""
	var quarter:=roundi(4.0*plan.size()/(bed.rows*bed.columns))
	var tanks:=kind=="lorry" and Freight.needs_tank(first) and Carts.compatible(cart,first)
	var switching:bool=same_bed and kind=="lorry" and node.is_inside_tree() and node.get_meta("tanker",false)!=tanks
	node.set_meta("tanker",tanks)
	var container:=not tanks and kind=="lorry" and not plan.is_empty() and plan[0] in BOXED and Carts.compatible(cart,plan[0])
	if container: plan.resize(1)
	var boards:=int(Inventory.quantity(cargo,"printed_circuit_board"))
	# Individual machines and boards can change within a quarter-load step.
	var machinery:=not plan.is_empty() and plan[0] in Machinery.PICKUP
	var textile:=not container and not plan.is_empty() and plan[0] in Textiles.PACK
	var staple:=Carts.single_good(cart) and not plan.is_empty() and (plan[0] in Staples.SACKS or plan[0] in Staples.BULK)
	var rebar:=kind in REBAR and not plan.is_empty() and plan[0]=="rebar" and Carts.compatible(cart,"rebar")
	var tyres:=Carts.single_good(cart) and first=="tyre" and Carts.compatible(cart,first)
	var joinery:=Carts.single_good(cart) and first in Joinery.COMPACT and Carts.compatible(cart,first)
	var masonry:=Carts.single_good(cart) and first in Masonry.PACK_UNITS and Carts.compatible(cart,first)
	var exact_counts:=Vector2i(boards,Carts.count(cart) if machinery or textile or staple else int(Inventory.quantity(cargo,"transformer")))
	if tyres:
		exact_counts.y=mini(Carts.count(cart),Carts.Tyres.limit(kind))
	if joinery:
		if first=="sawn_lumber":
			exact_counts.y=Joinery.plank_count(kind,Carts.count(cart),Carts.capacity(cart))
		else:
			exact_counts.y=mini(Carts.count(cart),Carts.deck_limit(cart,first))
	if rebar:
		exact_counts.y=ceili(float(mini(Carts.count(cart),Carts.capacity(cart)))/REBAR_KG[kind])
	if staple and plan[0] in Staples.SACKS:
		exact_counts.y=ceili(float(exact_counts.y)/Staples.SACK_KG)
	if same_bed and node.get_meta("cargo_plan",[]) == plan and node.get_meta("exact_counts",Vector2i.ZERO)==exact_counts: return
	node.set_meta("exact_counts",exact_counts)
	node.set_meta("cargo_plan",plan)
	if kind == "lorry" or not same_bed:
		_set_drop_sides(node,kind == "lorry" and not tanks and plan.any(_needs_sides))
	var old := node.get_node_or_null("Cargo")
	if same_bed and old!=null and not plan.is_empty() and plan[0]=="wool" and Carts.compatible(cart,"wool"):
		var yarn:=old.get_node_or_null("Yarn") as MultiMeshInstance3D
		if yarn:
			yarn.multimesh.visible_instance_count=mini(Carts.count(cart),yarn.multimesh.instance_count)
			return
	if same_bed and old!=null and staple and plan[0] in Staples.BULK and old.get_meta("bulk","")==plan[0] and Carts.compatible(cart,plan[0]):
		old.get_node("Heap").scale=Staples.heap_scale(mini(Carts.count(cart),Carts.capacity(cart)),true)
		return
	if old != null:
		if old.has_node("OreHopper"): _set_flatbed(node,true)
		if switching and not tanks:
			_swap_body(old as Node3D,false)
		else:
			node.remove_child(old)
			old.queue_free()
	if plan.is_empty(): return
	var load_root := Node3D.new()
	load_root.name = "Cargo"
	node.add_child(load_root)
	if tyres:
		Carts.Tyres.load_deck(load_root,MODELS.tyre,kind,exact_counts.y,bed.floor)
		return
	if tanks:
		Freight.load_tanks(load_root,first,plan,bed.floor,quarter)
		if switching: _swap_body(load_root,true)
		return
	if kind=="pickup" and first=="mining_equipment":
		var kit:=FreightCrate.create(first)
		# Keep the case between the wheel wells and clear of the cab and tailgate.
		kit.scale=Vector3(1.06,0.86,1.86)/FreightCrate.SIZE
		kit.position=Vector3(0,bed.floor,bed.first+0.5*(bed.rows-1)*bed.spacing)
		load_root.add_child(kit)
		return
	if kind=="pickup" and first=="diesel" and Carts.compatible(cart,first):
		_load_diesel(load_root,plan,bed.floor,quarter)
		return
	if container:
		var box:=FreightCrate.container(plan[0])
		box.position=Vector3(0,bed.floor,2.2065)
		load_root.add_child(box)
		return
	if plan.all(func(id): return id=="leather"):
		_load_leather(load_root,kind,bed,plan.size())
		return
	if joinery:
		if first=="sawn_lumber":
			Joinery.load_lumber(load_root,kind,exact_counts.y,bed.floor)
		else:
			Joinery.load_frames(load_root,first,kind,exact_counts.y,bed.floor)
		return
	if masonry:
		var items:Array[PackedScene]=[]
		for token in plan:
			items.append(Masonry.roof_model(Inventory.grade(token)) if first=="roof_tiles" else MODELS[first])
		Masonry.load_truck(load_root,kind,first,items,bed.floor)
		return
	if rebar:
		_place_rebar(load_root,kind,exact_counts.y,bed.floor,1.4 if kind=="pickup" else 2.2065)
		return
	if staple and Carts.compatible(cart,first):
		if first in Staples.BULK:
			load_root.set_meta("bulk",first)
			Staples.load_heap(load_root,kind,mini(Carts.count(cart),Carts.capacity(cart)),bed.floor,MODELS[first])
		else:
			Staples.load_sacks(load_root,kind,first,Carts.count(cart),bed.floor,MODELS[first])
		return
	if (textile or machinery) and Carts.single_good(cart) and Carts.compatible(cart,first):
		var units:=mini(int(Inventory.quantity(cargo,first)),Carts.deck_limit(cart,first))
		if first=="wool":
			Textiles.load_wool(load_root,kind,bed.floor,units,MODELS.wool)
			return
		var pack:int=Textiles.PACK.get(first,1)
		for i in ceili(float(units)/pack):
			var slot:=Textiles.slot(first,kind,i) if textile else Machinery.slot(first,kind,i)
			var item:=create(first,1,false,units-i*pack)
			item.position=Vector3(slot.x,bed.floor,slot.y)
			item.rotation.y=slot.z
			load_root.add_child(item)
		return
	if kind in ["pickup","lorry"] and first in Freight.SHAPES and plan.all(func(id): return Inventory.good(id)==first):
		Freight.load_truck(load_root,kind,bed,first,MODELS[first],plan)
		if load_root.has_node("OreHopper"): _set_flatbed(node,false)
		return
	var vehicle_id:=int(cart.get("id",0))
	if kind in ["pickup","lorry"] and first in Electrical.LAYOUT and plan.all(func(id): return Inventory.good(id)==first):
		var units:=int(Inventory.quantity(cargo,first))
		var spaces:=Electrical.truck_spaces(first,kind,quarter,units)
		for i in spaces.size():
			var item:=create(first,1,false)
			var centre:=spaces[i].get_center()
			item.position=Vector3(centre.x,bed.floor,centre.y)
			Electrical.arrange(item.get_child(0),first,spaces[i].size,hash([first,vehicle_id,i]))
			if first=="printed_circuit_board":
				var limit:int=Electrical.BOARD_STACK[kind]
				Electrical.stack_boards(item.get_child(0),mini(limit,boards-i*limit))
			load_root.add_child(item)
		return
	var layers:=plan.count("printed_circuit_board")
	var columns: int = bed.columns
	for i in range(plan.size()):
		var token := plan[i]
		var good := Inventory.good(token)
		# Keep the small vehicle models even when pickups use cases.
		var item:Node3D
		if good.begins_with("frozen_"):
			item=FreightCrate.cooler(good)
		elif good in BOXED and kind=="pickup":
			item=FreightCrate.create(good)
		else:
			item=create(good,Inventory.grade(token))
		var x := (i%columns-(columns-1)*0.5)*0.55
		if small_cases:
			var row_count := mini(columns,plan.size()-i+i%columns)
			x = (i%columns-(row_count-1)*0.5)*0.35
		if kind=="wheelbarrow":
			if good not in FreightCrate.SMALL_GOODS:
				item.scale*=.6
			x*=.6
		item.position = Vector3(x,bed.floor,bed.first+floori(float(i)/columns)*bed.spacing)
		if good in Electrical.GROUND:
			var model:Node3D=item.get_child(0)
			Electrical.arrange(model,good,Vector2(0.54,0.50)/model.scale.x,hash([good,vehicle_id,i]))
			if good=="printed_circuit_board":
				var amount:=ceili(float(boards)/layers)
				Electrical.stack_boards(model,amount)
				boards-=amount
				layers-=1
		if good=="wood":
			# Vary the cuts within the slot, keeping the same layout on reload.
			var logs := item.get_child(0) as Node3D
			var rng := RandomNumberGenerator.new()
			rng.seed = hash(Vector2i(vehicle_id,i))
			logs.rotation.y = (PI if rng.randf()<.5 else 0.)+rng.randf_range(-.042,.042)
			var diameter := rng.randf_range(.93,1.10)
			logs.scale *= Vector3(diameter,diameter,rng.randf_range(.85,1.))
			logs.position.x = rng.randf_range(-.022,.022)
		if token == "leather":
			# Fold mixed-cart hides into half the area with twice the thickness.
			item.scale *= Vector3(1.0/sqrt(2),2,1.0/sqrt(2))
		if token == "bottles":
			_pack_containers(item,hash(Vector2i(int(cart.get("id",0)),i)))
		if token == "scrap":
			# Turn loose pieces without moving them outside their deck space.
			item.rotation.y = deg_to_rad(hash(i)%360)
		load_root.add_child(item)
