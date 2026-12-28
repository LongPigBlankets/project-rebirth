class_name Definitions
extends RefCounted
const RecipeSource = preload("res://scripts/data/recipe_def.gd")
const Catalog = preload("res://scripts/data/catalog.gd")

# Built fortifications have no entry apron. The original save ID is the G1 rampart.
const FORTIFICATION_HEIGHTS := {
	"fortification": 1.0, "fortification_g2": 4.2, "fortification_g2_long": 5.03,
	"fortification_g3": 4.45, "fortification_g3_tower": 4.66,
	"fortification_g4": 3.09, "fortification_g4_tower": 5.98,
}

# The original Armoury retains its building ID and 3 × 2 footprint.
const ARMOURY_HEIGHTS := {"armoury": 3.4, "armoury_g2": 5.6, "armoury_g3": 8.0, "armoury_g4": 10.6}

const LEATHER_WORKS := ["leather_g1","leather_g2"]
const TEXTILE_WORKS := ["textiles_g1","textiles_g2","textiles_g3"]
const PAPER_WORKS := ["paper_g1","paper_g2"]
const INSULATION_WORKS := ["insulation_g1","insulation_g2"]
const LIQUID_VALVES := ["valve_g1","valve_g2"]
const GARAGES := ["garage_g1","garage_g2","garage_g3"]
const RAIL_WORKS := ["rail_g1","rail_g2"]
const SHIPWORKS := ["marine_g1"]
const HANGARS := ["hangar_g1","hangar_g2"]
const WELLHEADS := ["oil_g1","oil_g2"]
const WATER_TREATMENT := ["water_g1","water_g2"]
const WASTE_TREATMENT := ["waste_g1","waste_g2"]
const MAINTENANCE_CENTRES := ["maintenance_g1","maintenance_g2","maintenance_g3"]
const PROCESS_G2 := ["heat_exchanger_g2","settling_tank_g2","granulator_g2"]
## The wheel pan mixes concrete only. The other two work in lines with the process equipment (docs/mixer.md).
const MACHINE_TOOLS := ["machine_tool_g1","machine_tool_g2","machine_tool_g3","machine_tool_g4","machine_tool_g5"]
const ASSEMBLIES := ["assembly_g1","assembly_g2","assembly_g3","assembly_g4"]
const PROCESS_TOWERS := ["process_column_g1","process_column_g2","process_column_g3","process_column_g4"]
const REFORMERS := ["flow_heater_g1","flow_heater_g2","flow_heater_g3"]
const GAS_REACTORS := ["gas_reactor_g1","gas_reactor_g2","gas_reactor_g3"]
const COKERS := ["coker_g1","coker_g2","coker_g3"]
const LIQUID_REACTORS := ["liquid_reactor_g1","liquid_reactor_g2","liquid_reactor_g3","liquid_reactor_g4"]
const MIXERS := ["mixer_g1","mixer_g2","mixer_g3"]
const PROCESS_G1 := ["heat_exchanger_g1","settling_tank_g1","granulator_g1"]
const PROCESS_EQUIPMENT := PROCESS_G1 + PROCESS_G2
const DATA_CENTRES := ["data_centre_g1"]
const METAL_REFINERIES := ["metal_refinery_g1","metal_refinery_g2"]
const POLYMER_WORKS := ["polymer_works_g1","polymer_works_g2"]
const PETROLEUM_REFINERIES := ["petroleum_refinery_g1","petroleum_refinery_g2"]
const PETROCHEMICAL_PLANTS := ["petrochemical_plant_g1","petrochemical_plant_g2"]
const CHEMICAL_PLANTS := ["chemical_plant_g1","chemical_plant_g2"]
const MANUFACTURING_CORES := ["manufacturing_core_g1","manufacturing_core_g2"]
const MACHINING := "machining_fabrication"
const MECHANICAL_ASSEMBLY := "mechanical_assembly"
const FORMING_DRAWING := "forming_drawing"
const POWER_ELECTRICS := "power_electrics"
const ELECTRONICS_ASSEMBLY := "electronics_assembly"
const ROBOTICS_AUTOMATION := "robotics_automation"
const FACTORY_ATTACHMENTS := [MACHINING,MECHANICAL_ASSEMBLY,FORMING_DRAWING,POWER_ELECTRICS,ELECTRONICS_ASSEMBLY,ROBOTICS_AUTOMATION]
const MANUFACTURING_SITES := MANUFACTURING_CORES + FACTORY_ATTACHMENTS
const TURBINE_BLOCK := "gas_turbine_block"
const GAS_POWER_PLANTS := ["gas_power_plant_g1","gas_power_plant_g2"]
const METAL_ATTACHMENTS := ["smelting","steelmaking","wet_refining","electrolysis"]
const OIL_CORES := PETROLEUM_REFINERIES + PETROCHEMICAL_PLANTS
const FRACTIONATING_TRAY := "advanced_fractionating_tray"
const SINGLE_JOB_BAYS := [FRACTIONATING_TRAY]
const REFINERY_LINES := ["cracking_coking","distillation","fuel_finishing_recovery"]
const REFINERY_ATTACHMENTS := REFINERY_LINES + SINGLE_JOB_BAYS
const PETROCHEMICAL_ATTACHMENTS := ["steam_cracker","reformer","gas_treatment","synthesis_finishing"]
const OIL_ATTACHMENTS := REFINERY_ATTACHMENTS + PETROCHEMICAL_ATTACHMENTS
const EXTRUSION := "extrusion_granulation"
const POLYMER_HEAT := "polymer_heat_recovery"
const BLENDING_FORMULATION := "blending_formulation"
const RUBBER_CURING := "rubber_curing"
const POLYMER_LINES := ["solvent_recovery", EXTRUSION, RUBBER_CURING]
const POLYMER_SERVICES := [POLYMER_HEAT]
const POLYMER_ATTACHMENTS := POLYMER_LINES + POLYMER_SERVICES
const CATALYST_PREPARATION := "catalyst_preparation"
const SALTS_ALKALIS := "salts_alkalis"
const REACTION_RECOVERY := "reaction_recovery"
const CHEMICAL_ATTACHMENTS := [BLENDING_FORMULATION,CATALYST_PREPARATION,SALTS_ALKALIS,REACTION_RECOVERY]
const PROCESS_CORES := OIL_CORES + POLYMER_WORKS + CHEMICAL_PLANTS
const PROCESS_ATTACHMENTS := OIL_ATTACHMENTS + POLYMER_ATTACHMENTS + CHEMICAL_ATTACHMENTS
const JOB_CORES := MANUFACTURING_CORES + METAL_REFINERIES + PROCESS_CORES
const JOB_ATTACHMENTS := FACTORY_ATTACHMENTS + METAL_ATTACHMENTS + PROCESS_ATTACHMENTS
const DUAL_JOB_SITES := JOB_CORES + FACTORY_ATTACHMENTS + METAL_ATTACHMENTS + REFINERY_LINES + PETROCHEMICAL_ATTACHMENTS + POLYMER_LINES + CHEMICAL_ATTACHMENTS
const CORE_JOB_SITES := DUAL_JOB_SITES + SINGLE_JOB_BAYS
const INDUSTRIAL_CORES := GAS_POWER_PLANTS + MANUFACTURING_CORES + METAL_REFINERIES + PETROLEUM_REFINERIES + PETROCHEMICAL_PLANTS + CHEMICAL_PLANTS + POLYMER_WORKS
const CONDITIONER := "fuel_conditioner"
const HEAT_RECOVERY := "heat_recovery"
const STEAM_BLOCK := "steam_turbine_block"
const SCRUBBER := "exhaust_scrubber"
const EXHAUST_TREATMENT := "exhaust_treatment"
const POWER_ATTACHMENTS := [TURBINE_BLOCK, CONDITIONER, HEAT_RECOVERY, STEAM_BLOCK, EXHAUST_TREATMENT]
const STANDALONE_SCRUBBERS := [SCRUBBER]
const CRAFT_WORKS := JOB_ATTACHMENTS + STANDALONE_SCRUBBERS + POWER_ATTACHMENTS + INDUSTRIAL_CORES + DATA_CENTRES + PROCESS_EQUIPMENT + WASTE_TREATMENT + MAINTENANCE_CENTRES + WATER_TREATMENT + WELLHEADS + HANGARS + SHIPWORKS + RAIL_WORKS + GARAGES + LIQUID_VALVES + TEXTILE_WORKS + LEATHER_WORKS + PAPER_WORKS + INSULATION_WORKS
const INDUSTRIAL_FARMS := ["industrial_farm_g1","industrial_farm_g2"]
const GARDENS := ["garden_g1","garden_g2","garden_g3","garden_g4"]
const IRRIGATED_SITES := GARDENS + INDUSTRIAL_FARMS

const HOT_WATER_PIPES := ["hot_water_pipe","hot_water_pipe_elbow"]
const COLD_WATER_PIPES := ["water_pipe","water_pipe_elbow"]
const STEAM_PIPES := ["steam_pipe","steam_pipe_elbow"]
const THERMAL_PIPES := STEAM_PIPES + HOT_WATER_PIPES
const WATER_PIPES := COLD_WATER_PIPES + THERMAL_PIPES
const KITCHENS := ["improvised_kitchen", "kitchen", "food_hall"]
const PREPARED_FOODS := ["preserved_meat","preserved_fish","preserved_vegetables","preserved_fruit","tinned_goods","cooked_mushrooms", "cooked_meat", "cooked_fish", "bread", "cooked_food", "cooked_rice"]
const WATCHTOWERS := ["watchtower", "watchtower_g2", "watchtower_g3", "watchtower_g4"]
const MEDICAL_STATIONS := ["medical_station", "medical_station_g2", "medical_station_g3"]

const TILE_SIZE: float = 2.0
const MAP_SIZE: int = 100
const TICK: float = 60.0 # One simulation minute.
const SIMULATION_STEP:=60.0
const COMBAT_STEP:=20.0
const JOB_INTERVAL:=900
const NEED_INTERVAL:=1800
const SECONDS_PER_HOUR: float = 3600.0
const DAY_SECONDS: float = 24.0 * SECONDS_PER_HOUR
# One game hour per six real seconds at 1x: a 144-second day. This is the rate that used to be called 0.5x,
# so 2x is the old 1x and the 5x cap is two and a half times the old 1x.
const GAME_SECONDS_PER_REAL_SECOND: float = SECONDS_PER_HOUR / 6.0
const SPEED_LEVELS: Array = [1.0, 2.0, 5.0]
const DEFAULT_SPEED: float = 1.0
const MAX_SPEED: float = 5.0
# Speeds at which the day/night cycle is drawn; faster speeds hold steady noon light.
const DAY_NIGHT_SPEEDS: Array = [1.0, 2.0]
const DEPOSIT_REGEN_PER_DAY: Dictionary = {"fish": 1.0, "meat": 0.5, "berries": 2.0, "mushrooms": 3.0, "vegetables": 1.0}
const WORK_CYCLE_SECONDS: float = 8.0 * SECONDS_PER_HOUR
const GATHER_CYCLE_SECONDS: float = 1.0 * SECONDS_PER_HOUR
const EAT_DURATION: float = 0.5 * SECONDS_PER_HOUR
const CAMPFIRE_RADIUS: float = 5.0
const SETTLER_COLORS: Array[Color] = [Color("a18b4c"), Color("526f8a"), Color("a16d7e"), Color("59775d"), Color("b4b4ac")]
static var RECIPES: Dictionary = _recipes()
static var RECIPE_DEFS: Dictionary = _recipe_defs()
static var BUILDING_TYPES: Dictionary = _building_types()
# Presentation adapter for the existing renderer; production reads RECIPES.
static var BUILDINGS: Dictionary = _building_views()
static var GOODS: Dictionary = _goods()
static var GOOD_GRADES: Array = _grades()
static var TRANSPORT_CLASSES: Dictionary = _transport_classes()
static var KNOWLEDGE_DOMAINS: Dictionary = preload("res://scripts/skill_domains.gd").definitions()
const RESOURCE_TYPES: Dictionary = {
	"wood": {"name": "Trees", "color": Color("42664b")},
	"coal": {"name": "Raw Coal", "color": Color("4a4844")},
	"scrap": {"name": "Metal Scrap", "color": Color("9a6550")},
	"broken_glass": {"name": "Broken glass", "color": Color("96c1bf")},
	"clay": {"name": "Clay bank", "color": Color("b99165")},
	"berries": {"name": "Wild berries", "color": Color("a56379")},
	"mushrooms": {"name": "Mushrooms", "color": Color("d5cbb0")},
	"fish": {"name": "Pond fishing", "color": Color("669aa0")},
	"vegetables": {"name": "Vegetable garden", "color": Color("7f963c")},
	"meat": {"name": "Wild Game", "color": Color("9d825f")}
}

# Local cells 0..9 by 22..24 form a 20 × 6 m vehicle apron, open on two sides.
static func farm_tile(b, local:Vector2i) -> Vector2i:
	return b.tile+preload("res://scripts/industrial_modules.gd").rotate(local,b.quarter_turns,BUILDINGS[b.kind].size)

static func farm_yard(b) -> Rect2i:
	var a:=farm_tile(b,Vector2i(0,22))
	var c:=farm_tile(b,Vector2i(9,24))
	return Rect2i(Vector2i(mini(a.x,c.x),mini(a.y,c.y)),(a-c).abs()+Vector2i.ONE)

static func kitchen_hearths(kind: String) -> Array[float]:
	var offsets: Array[float] = []
	var count := int(BUILDING_TYPES[kind].grade)
	for i in count: offsets.append((i - (count-1)*0.5)*4.0)
	return offsets

static func visitor_slots(kind: String) -> int:
	return int(BUILDING_TYPES.get(kind, {}).get("visitor_slots", 0))

## Settlers a clinic can treat in a day. Its beds turn over five times.
static func care_limit(kind: String) -> int:
	if kind not in MEDICAL_STATIONS: return 0
	for station in preload("res://scripts/data/catalog.gd").document("production").rules.healthcare.stations:
		if int(station.grade)==int(BUILDING_TYPES[kind].grade): return int(station.daily)
	return 0

static func care_beds(kind: String) -> int:
	return ceili(care_limit(kind)/5.0)

const TRAPS := ["trap", "trap_g2"]

# One-tile traps in older saves keep their original reservation.
static func trap_width(b) -> float:
	if b.kind == "trap_g2": return 10.0
	return 1.8 if b.stats.get("compact_pit",false) else 3.0

static func is_field_defence(kind: String) -> bool:
	return kind in TRAPS or FORTIFICATION_HEIGHTS.has(kind)

static func tile_center(tile: Vector2i) -> Vector3:
	return Vector3((tile.x + 0.5) * TILE_SIZE, 0, (tile.y + 0.5) * TILE_SIZE)

static func world_tile(point: Vector3) -> Vector2i:
	return Vector2i(floori(point.x / TILE_SIZE), floori(point.z / TILE_SIZE))

static func _recipes() -> Dictionary:
	var result := {}
	for row in Catalog.rows("recipes"): result[row.id] = DataSchema.normalize("recipe",row)
	return result

static func _recipe_defs() -> Dictionary:
	var result := {}
	for id in RECIPES: result[id] = RecipeSource.from_dict(RECIPES[id],TICK)
	return result

static func _building_types() -> Dictionary:
	var result := {}
	for row in Catalog.rows("buildings"): result[row.id] = DataSchema.normalize("building_type",row)
	return result

static func _building_views() -> Dictionary:
	var result := {}
	for row in Catalog.rows("buildings"):
		result[row.id] = {"name":row.name,"size":DataSchema.vector2i_value(row.get("footprint"),Vector2i.ONE),"color":Color(row.get("color","786253")),"workers":int(row.get("worker_slots",0)),"description":row.get("description","")}
	return result

# The catalog is already normalized. Keep a separate source copy to detect
# live recipe edits, including edits to individual grade requirements.
static var _recipe_cache: Dictionary={}
static var _missing_recipe: Dictionary={}

static func recipe_for(type_id: String, recipe_id: String = "") -> Dictionary:
	return cached_recipe(type_id,recipe_id).duplicate(true)

static func cached_recipe(type_id: String, recipe_id: String = "") -> Dictionary:
	if _missing_recipe.is_empty(): _missing_recipe=DataSchema.placeholder("recipe")
	var type: Dictionary=BUILDING_TYPES.get(type_id,{})
	if type.is_empty(): return _missing_recipe
	var selected := recipe_id
	if selected.is_empty() and not type.allowed_recipes.is_empty(): selected = str(type.allowed_recipes[0])
	if selected not in type.allowed_recipes: return _missing_recipe
	var source: Variant=RECIPES.get(selected)
	if not _recipe_cache.has(selected) or _recipe_cache[selected].source!=source:
		var copy: Variant=source.duplicate(true) if source is Dictionary or source is Array else source
		_recipe_cache[selected]={"source":copy,"recipe":DataSchema.normalize("recipe",source)}
	var recipe: Dictionary=_recipe_cache[selected].recipe
	# The six streams share their order IDs. Cache a separate cycle for the pumped outlet.
	if type_id=="valve_g2" and recipe.production.get("action")=="discharge":
		if not _recipe_cache[selected].has("pumped"):
			var pumped:=recipe.duplicate(true)
			pumped.duration=recipe.duration/4.0
			_recipe_cache[selected].pumped=pumped
		return _recipe_cache[selected].pumped
	return recipe if recipe.building_type in [type_id,type.get("inherits","")] or not recipe.production.is_empty() else _missing_recipe

# Both grades use the same order IDs and process port roles.
static func process_base(kind:String) -> String:
	return kind.trim_suffix("_g2")+"_g1" if kind in PROCESS_G2 else kind

static func worker_slots(type_id: String, _recipe_id: String = "") -> int:
	return int(Catalog.index("buildings").get(type_id,{}).get("worker_slots",0))

## Stores work without anyone, but this many people may look after one (scripts/store_keepers.gd). Provisional.
const KEPT_STORES:=["storage","mixed_store_g1","mixed_store_g2","loose_store_g1","loose_store_g2","loose_store_g3","loose_store_g4","pallet_store_g1",
	"liquid_storage_g1","liquid_storage_g2","liquid_storage_g3","liquid_storage_g4","coolant_tank_g1","coolant_tank_g2","coolant_tank_g3","coolant_tank_g4"]
static func keeper_slots(kind: String) -> int: return 2 if kind in KEPT_STORES else 0

## Storage and the Mixed Storages: whatever a settler or a vehicle brings may be set down there, and drinking water fetched.
const GENERAL_STORES:=["storage","mixed_store_g1","mixed_store_g2"]
static func general_store(kind: String) -> bool: return kind in GENERAL_STORES

static func building_only(good: String) -> bool:
	return "building_only" in DataSchema.array(GOODS.get(good,{}).get("tags"))

static func grade_name(good: String, grade: int) -> String:
	for row in GOOD_GRADES:
		if row.good_id==good and row.level==grade: return row.name
	return "G%d"%grade

## Transport weight per inventory unit, shared by all grades of a good.
static func unit_weight(good: String) -> float:
	return float(GOODS.get(good,{}).get("weight",1.0))

static func format_weight(value: float) -> String:
	return str(value).trim_suffix(".0")

static func units_that_fit(good: String, free_weight: float) -> int:
	return floori(maxf(0.0,free_weight)/unit_weight(good))

static func can_transport(good: String,method: String) -> bool:
	if not GOODS.has(good): return false
	if method=="molten_channel": return good.begins_with("molten_")
	if "pipe_only" in GOODS[good].get("tags",[]) and method!="pipe" and not (good=="steam" and method=="building_connection"): return false
	if building_only(good) and method in ["settler","cart","lorry","pickup","car","wheelbarrow"]: return false
	var allowed:Array=GOODS[good].get("allowed_transport",[])
	if not allowed.is_empty():
		if method in ["wheelbarrow","pickup","lorry","car"]: return method in allowed or "cart" in allowed
		return method in allowed
	if good=="carbon": return method in ["building_connection","settler","cart","conveyor","wheelbarrow","pickup","lorry","car"]
	if good=="hot_water": return method=="pipe"
	if good=="steam": return method in ["building_connection","pipe"]
	return GOODS.has(good) and (not building_only(good) or method=="building_connection")

static func _goods() -> Dictionary:
	var result := {}
	for row in Catalog.rows("goods"):
		var good:=DataSchema.normalize("good",row)
		if good.id in ["molten_hematite","molten_steel","hot_cast_steel","molten_glass"] and "building_only" not in good.tags:
			good.tags.append("building_only")
		if "preserved_food" in good.tags and "food" not in good.tags: good.tags.append("food")
		result[row.id] = good
	return result

static func _grades() -> Array:
	var result := []
	for row in Catalog.rows("grades"): result.append(DataSchema.normalize("good_grade",row))
	return result

static func _transport_classes() -> Dictionary:
	var result := {}
	for id in ["bulk","liquid","gas","palletized","fragile","hazardous","oversize","heat","carbon","air","exhaust","mechanical","electricity","steam","hot_water"]:
		result[id] = DataSchema.normalize("transport_class",{"id":id,"name":id.capitalize()})
	return result

const SOUTHEAST_GAP := Rect2i(0,100,125,160)
const NORTHWEST_GAP := Rect2i(-130,-75,130,125)

const Extent=preload("res://scripts/world_extent.gd")
static func map_region() -> Rect2i:
	return Extent.REGION

static func valley_region() -> Rect2i:
	return Extent.CORE

static func in_valley(tile:Vector2i) -> bool:
	return Extent.CORE.has_point(tile) and not NORTHWEST_GAP.has_point(tile) and not SOUTHEAST_GAP.has_point(tile)

static func on_map(tile: Vector2i) -> bool:
	return Extent.REGION.has_point(tile)
