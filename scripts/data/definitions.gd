class_name Definitions
extends RefCounted
const RecipeSource = preload("res://scripts/data/recipe_def.gd")
const Heat = preload("res://scripts/heat_contract.gd")
const Catalog = preload("res://scripts/data/catalog.gd")

const TILE_SIZE: float = 2.0
const MAP_SIZE: int = 100
const TICK: float = 60.0 # One simulation minute.
const SIMULATION_STEP: float = 20.0 # One step per frame at 2x/60 Hz (every other frame at 1x); movement still uses <=2-second swept substeps.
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
const DEPOSIT_REGEN_PER_DAY: Dictionary = {"fish": 1.0, "wild_game": 0.5, "berries": 2.0, "mushrooms": 3.0}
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
static var KNOWLEDGE_DOMAINS: Dictionary = {}
const RESOURCE_TYPES: Dictionary = {
	"wood": {"name": "Trees", "color": Color("42664b")},
	"coal": {"name": "Bog coal", "color": Color("4a4844")},
	"scrap": {"name": "Scrap iron", "color": Color("9a6550")},
	"broken_glass": {"name": "Broken glass", "color": Color("96c1bf")},
	"clay": {"name": "Clay bank", "color": Color("b99165")},
	"berries": {"name": "Wild berries", "color": Color("a56379")},
	"mushrooms": {"name": "Mushrooms", "color": Color("d5cbb0")},
	"fish": {"name": "Pond fishing", "color": Color("669aa0")},
	"wild_game": {"name": "Wild Game", "color": Color("9d825f")}
}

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

static func recipe_for(type_id: String, recipe_id: String = "") -> Dictionary:
	var type := DataSchema.normalize("building_type",BUILDING_TYPES.get(type_id))
	var selected := recipe_id
	if selected.is_empty() and not type.allowed_recipes.is_empty(): selected = str(type.allowed_recipes[0])
	if selected not in type.allowed_recipes: return DataSchema.placeholder("recipe")
	var recipe := DataSchema.normalize("recipe",RECIPES.get(selected))
	return recipe if recipe.building_type in [type_id,type.get("inherits","")] and Heat.recipe_errors(recipe.consumes).is_empty() else DataSchema.placeholder("recipe")

static func worker_slots(type_id: String, _recipe_id: String = "") -> int:
	return int(Catalog.index("buildings").get(type_id,{}).get("worker_slots",0))

static func building_only(good: String) -> bool:
	return "building_only" in DataSchema.array(GOODS.get(good,{}).get("tags"))

static func grade_name(good: String, grade: int) -> String:
	for row in GOOD_GRADES:
		if row.good_id==good and row.level==grade: return row.name
	return "G%d"%grade

static func can_transport(good: String,method: String) -> bool:
	if Heat.is_heat(good): return method in Heat.METHODS
	if good=="steam": return method in ["building_connection","pipe"]
	return GOODS.has(good) and (not building_only(good) or method=="building_connection")

static func _goods() -> Dictionary:
	var result := {}
	for row in Catalog.rows("goods"): result[row.id] = DataSchema.normalize("good",row)
	return result

static func _grades() -> Array:
	var result := []
	for row in Catalog.rows("grades"): result.append(DataSchema.normalize("good_grade",row))
	return result

static func _transport_classes() -> Dictionary:
	var result := {}
	for id in ["bulk","liquid","gas","palletized","fragile","hazardous","oversize","heat","carbon","air","exhaust","mechanical","electricity","steam","hot_water"]:
		result[id] = DataSchema.normalize("transport_class",{"id":id,"name":id.capitalize()})
	result.heat["allowed_transport"] = Heat.METHODS.duplicate()
	result.heat["infrastructure"] = {"heat_pipe":{"buildable":Heat.HEAT_PIPE_BUILDABLE}}
	return result

static func map_region() -> Rect2i:
	var a: Array = Catalog.document("map_features").get("bounds_tiles",[-50,-25,175,125])
	return Rect2i(int(a[0]),int(a[1]),int(a[2]),int(a[3]))

static func on_map(tile: Vector2i) -> bool:
	return map_region().has_point(tile) and not (tile.x < 0 and tile.y < 50)
