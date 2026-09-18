class_name Definitions
extends RefCounted
const RecipeSource = preload("res://scripts/data/recipe_def.gd")

const TILE_SIZE: float = 2.0
const MAP_SIZE: int = 100
const TICK: float = 60.0 # One simulation minute.
const SECONDS_PER_HOUR: float = 3600.0
const DAY_SECONDS: float = 24.0 * SECONDS_PER_HOUR
const GAME_SECONDS_PER_REAL_SECOND: float = SECONDS_PER_HOUR / 3.0
const MAX_SPEED: float = 10.0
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
	for row in [["kiln", WORK_CYCLE_SECONDS, 2, {"clay": 2, "wood": 1}, {"brick": 2}], ["workshop", WORK_CYCLE_SECONDS, 3, {"scrap": 2, "wood": 1}, {"parts": 1}], ["pump", WORK_CYCLE_SECONDS, 1, {}, {"water": 4}], ["boiler", WORK_CYCLE_SECONDS, 2, {"water": 2, "coal": 1}, {"hot_water": 2}]]:
		var inputs := []
		var outputs := []
		for good in row[3]: inputs.append({"good": good, "min_grade": 1, "qty": row[3][good]})
		for good in row[4]: outputs.append({"good": good, "grade": 1, "qty": row[4][good]})
		result[row[0]] = DataSchema.normalize("recipe", {"id": row[0], "name": row[0], "building_type": row[0], "duration": row[1], "labour_profile": {"general": row[2]}, "consumes": inputs, "produces": outputs, "remembered": true})
	for pair in [["mushrooms", "cooked_mushrooms"], ["wild_game", "cooked_meat"], ["fish", "cooked_fish"]]:
		var source := RecipeSource.from_dict({"id": "cook_" + pair[0], "display_name": pair[1].capitalize(), "product_family": pair[1], "tags": ["food", "cooking"], "consumes": [{"good_id": pair[0], "qty": 3}, {"good_id": "wood", "qty": 1}], "produces": [{"good_id": pair[1], "qty": 3}], "duration_ticks": 480, "requires": [{"capability": "heat", "min_level": 1}], "labour": [{"role": "labourer", "count": 1}], "remembered": false})
		result[str(source.id)] = DataSchema.normalize("recipe", source.to_runtime("oven", TICK))
	for row in [["repair_tools","workshop",{"broken_tools":3},{"basic_tools":1}], ["melt_glass","kiln",{"broken_glass":3},{"glass":1}], ["smelt_scrap","kiln",{"scrap":3},{"iron":1,"waste_metal":1}], ["make_tools","workshop",{"iron":1,"wood":1},{"basic_tools":1}], ["make_bottles","workshop",{"glass":3},{"bottles":1}], ["bottle_water","workshop",{"bottles":1,"water":1},{"bottled_water":1}]]:
		var inputs:=[]
		var outputs:=[]
		for good in row[2]: inputs.append({"good":good,"qty":row[2][good]})
		for good in row[3]: outputs.append({"good":good,"qty":row[3][good]})
		result[row[0]]=DataSchema.normalize("recipe",{"id":row[0],"name":str(row[0]).capitalize(),"building_type":row[1],"duration":WORK_CYCLE_SECONDS,"labour_profile":{"general":1},"consumes":inputs,"produces":outputs})
	return result

static func _recipe_defs() -> Dictionary:
	var result := {}
	for id in RECIPES: result[id] = RecipeSource.from_dict(RECIPES[id], TICK)
	return result

static func _building_types() -> Dictionary:
	var result := {}
	for row in [["tent", "Communal tent", [6, 4]], ["kiln", "Rudimentary kiln", [3, 3]], ["workshop", "Rudimentary workshop", [4, 4]], ["pump", "Water pump", [2, 2]], ["boiler", "Boiler", [3, 2]], ["campfire", "Campfire", [1, 1]], ["storage", "Storage", [3, 3]], ["bridge", "Wooden bridge", [6, 2]], ["oven", "Oven", [2, 2]]]:
		var allowed := [row[0]] if row[0] not in ["tent", "campfire", "storage", "bridge"] else []
		if row[0] == "oven": allowed = ["cook_mushrooms", "cook_wild_game", "cook_fish"]
		if row[0]=="workshop": allowed=["workshop","repair_tools","make_tools","make_bottles","bottle_water"]
		if row[0]=="kiln": allowed=["kiln","melt_glass","smelt_scrap"]
		result[row[0]] = DataSchema.normalize("building_type", {"id": row[0], "name": row[1], "footprint": row[2], "allowed_recipes": allowed, "capabilities": {"heat": 1} if row[0] == "oven" else {}, "storage_capacity": 9999 if row[0] == "storage" else 0})
	return result

static func _building_views() -> Dictionary:
	var result := {}
	var colors := {"tent": "827d68", "kiln": "765247", "workshop": "64685d", "pump": "496b6e", "boiler": "59666e", "campfire": "cd793d", "storage": "786348", "bridge": "8c6c49", "oven": "a97b59"}
	var descriptions := {"tent": "Shared shelter for 20. Rest here to stay warm.", "kiln": "2 clay + 1 wood → 2 bricks after 8 work-hours.", "workshop": "2 scrap + 1 wood → 1 part after 8 work-hours.", "pump": "Produces 4 water after 8 work-hours. Must stand within 3 tiles of water.", "boiler": "2 water + 1 coal → 2 hot water after 8 work-hours.", "campfire": "Warms settlers within 5 metres. Accumulate 12 warm hours each day. No fuel required yet.", "storage": "Receives carried wood, food and water. No capacity limit yet."}
	descriptions.bridge = "Cross the river. Both ends must rest on dry banks; R rotates the bridge."
	descriptions.oven = "3 mushrooms, wild game or fish + 1 wood → 3 cooked food after 8 work-hours. Choose its recipe in the inspector. Unlock: dig 10 clay."
	for id in BUILDING_TYPES:
		var type: Dictionary = BUILDING_TYPES[id]
		result[id] = {"name": type.name, "size": DataSchema.vector2i_value(type.footprint, Vector2i.ONE), "color": Color(colors[id]), "workers": worker_slots(id), "description": descriptions[id]}
	return result

static func recipe_for(type_id: String, recipe_id: String = "") -> Dictionary:
	var type := DataSchema.normalize("building_type", BUILDING_TYPES.get(type_id))
	var selected := recipe_id
	if selected.is_empty() and not type.allowed_recipes.is_empty(): selected = DataSchema.string_value(type.allowed_recipes[0])
	if selected not in type.allowed_recipes: return DataSchema.placeholder("recipe")
	var recipe := DataSchema.normalize("recipe", RECIPES.get(selected))
	return recipe if recipe.building_type == type_id else DataSchema.placeholder("recipe")

static func worker_slots(type_id: String, recipe_id: String = "") -> int:
	if type_id=="workshop": return 4
	if type_id in ["kiln","pump","oven","boiler"]: return 2
	var count := 0
	for amount in recipe_for(type_id, recipe_id).labour_profile.values(): count += maxi(0, int(DataSchema.number(amount)))
	return count

static func _goods() -> Dictionary:
	var result := {}
	for id in ["wood", "coal", "scrap", "broken_glass", "glass", "iron", "waste_metal", "broken_tools", "basic_tools", "bottles", "bottled_water", "clay", "berries", "mushrooms", "fish", "wild_game", "cooked_mushrooms", "cooked_meat", "cooked_fish", "hides", "brick", "parts", "water", "hot_water"]:
		var category := "volume" if id in ["water", "hot_water"] else ("count" if id in ["brick", "parts", "hides", "broken_tools", "basic_tools", "bottles", "bottled_water"] else "mass")
		var tags := ["food"] if id in ["berries", "mushrooms", "fish", "cooked_mushrooms", "cooked_meat", "cooked_fish"] else (["raw_food"] if id == "wild_game" else [])
		result[id] = DataSchema.normalize("good", {"id": id, "name": id.capitalize(), "category": category, "tags": tags})
	return result

static func _grades() -> Array:
	var result := []
	for id in GOODS: result.append(DataSchema.normalize("good_grade", {"good_id": id, "level": 1}))
	return result

static func _transport_classes() -> Dictionary:
	var result := {}
	for id in ["bulk", "liquid", "gas", "palletized", "fragile", "hazardous", "oversize"]:
		result[id] = DataSchema.normalize("transport_class", {"id": id, "name": id.capitalize()})
	return result
