class_name DataSchema
extends RefCounted
const RecipeSource = preload("res://scripts/data/recipe_def.gd")
## JSON-compatible records. Null/missing fields become safe defaults at the boundary.
## A placeholder is explicit and never grants production or research for free.

const VERSION := 7
const DEFAULTS := {
	"good": {"id": "", "name": "Unknown good", "asset": "", "icon": "", "category": "", "unit": "piece", "display_unit": "", "base_value": 0.0, "density": 0.0, "perishable": false, "decay_rate": 0.0, "hazard": {"flammable": false, "toxic": false, "corrosive": false, "radioactive": false}, "stack_size": 1, "weight": 1.0, "tags": [], "transport_class": "", "allowed_transport": [], "sink_behaviour": {"pollution_field": "", "half_life": 0.0, "spread_rate": 0.0}},
	"good_grade": {"good_id": "", "level": 1, "name": "Standard", "value_mult": 1.0, "icon_modifier": ""},
	"recipe": {"production": {}, "id": "", "name": "Unconfigured recipe", "display_name": "", "product_family": "", "produces": [], "consumes": [], "emits": [], "energy": 0.0, "energy_channels": {}, "capital": [], "duration": 0.0, "duration_ticks": 0, "building_type": "", "research": "", "module_process": "", "route_inputs": {}, "required_modules": [], "requires": [], "labour": [], "footprint_hint": [1, 1], "knowledge_domain": "", "knowledge_cost": {}, "remembered": false, "remembered_yield": 1.0, "learning_runs": 0, "practice_yield": {}, "adjacent_recipes": [], "sample_discount": 0.5, "tooling_min_grade": 1, "labour_profile": {}, "era": 0, "tags": [], "research_yield": {}, "efficiency_curve": []},
	"input": {"good": "", "min_grade": 1, "max_grade": 0, "qty": 0.0, "optional": false, "optional_penalty": 0.5},
	"output": {"good": "", "grade": 1, "qty": 0.0},
	"capital": {"good": "", "min_grade": 1, "qty": 0.0, "depreciation_per_run": 0.0, "runs_per_unit": 1000.0},
	"emission": {"good": "", "qty": 0.0, "field": "solid_store", "must_be_captured": false},
	"capability": {"capability": "", "min_level": 1, "lining": ""},
	"labour": {"role": "labourer", "count": 1, "domain": "", "min_skill": 0},
	"efficiency_point": {"runs": 0, "multiplier": 1.0},
	"building_type": {"grade": 1, "tech_level": 0, "exhaust_profile": {}, "exhaust_accepts": [], "exhaust_capacity": 0.0, "module": false, "inherits": "", "research": "", "worker_slots": 0, "engine_equivalent_workers": 6, "manual_worker_cap": 6, "id": "", "name": "Unknown building", "asset": "", "footprint": [1, 1], "allowed_recipes": [], "half_speed": [], "capabilities": {}, "ports": [], "port_areas": [], "kind": "module", "mount": {}, "sockets": [], "slot_form": "", "motion": "static", "moving_groups": [], "animation": {}, "placeable": true, "utility_hookups": [], "max_hp": 100.0, "base_maintenance": {}, "construction_recipe": "", "construction_cost": {}, "construction_hours": 48, "sleep_capacity": 0, "visitor_slots": 0, "hit_height": 0.0, "storage_capacity": 0.0},
	"port": {"id": "", "process_adapter": false, "carries": [], "offset": [0, 0], "direction": "north", "kind": "in", "transport_class": "", "height": -1.0, "lateral_m": 0.0, "inset_m": 0.0, "storage_capacity": 0.0},
	"utility_hookup": {"kind": "", "offset": [0, 0], "capacity": 0.0},
	"building_instance": {"id": 0, "building_type": "", "position": [0, 0], "rotation": 0, "current_recipe": "", "mode": "production", "hp": 100.0, "condition": 1.0, "staff_assigned": [], "inventory_buffers": {}, "stats": {}},
	"settler": {"id": 0, "name": "Settler", "skills": {}, "remembered_recipes": [], "loyalty": 0.0, "stability": 0.0, "health": 6.0, "home_cell": [0, 0], "health_components": {"food": 1.0, "warmth": 1.0, "water": 1.0, "sleep": 1.0, "pollution": 1.0, "disease": 1.0}, "starving": false, "last_eaten_day": -1, "needs_day": -1, "warmth_seconds": 0.0, "eating_until": 0.0, "resting_building_id": -1},
	"deposit": {"id": 0, "good": "", "cell": [0, 0], "quantity": 0.0, "capacity": 0.0, "site_type": "", "renewable": false, "regen_rate": 0.0, "grade": 1, "depletion_state": "depleted", "exhausted":false},
	"cell": {"position": [0, 0], "terrain": "land", "elevation": 0.0, "pollution_fields": {}, "wind_neighbours": [], "water_neighbours": [], "deposits": [], "buildings": [], "ground_goods": []},
	"transport_class": {"id": "", "name": "", "vehicles": [], "roads": []},
	"knowledge_domain": {"id": "", "name": "", "aggregate_level": 0.0},
	"cache": {"id": "", "contents": [], "location": [0, 0], "discovery_condition": {}, "discovered": false},
	"event": {"id": "", "contents": [], "location": [0, 0], "discovery_condition": {}, "triggered": false},
	"ground_good": {"grade": 1, "id": 0, "good": "", "cell": [0, 0], "quantity": 0.0, "cheat_spawned":false}
}
const CHILDREN := {
	"recipe": {"consumes": "input", "produces": "output", "emits": "emission", "capital": "capital", "requires": "capability", "labour": "labour", "efficiency_curve": "efficiency_point"},
	"building_type": {"ports": "port", "utility_hookups": "utility_hookup"},
	"cache": {"contents": "output"}, "event": {"contents": "output"}
}
const UNITS := {"mass": "kg", "volume": "L", "energy": "MWh", "count": "piece"}

static func number(value: Variant, fallback: float = 0.0) -> float:
	if value is int or value is float:
		return float(value) if is_finite(float(value)) else fallback
	return fallback

static func dictionary(value: Variant) -> Dictionary:
	return value if value is Dictionary else {}

static func array(value: Variant) -> Array:
	return value if value is Array else []

static func string_value(value: Variant, fallback: String = "") -> String:
	return str(value) if (value is String or value is StringName) and not str(value).is_empty() else fallback

static func vector2i_value(value: Variant, fallback := Vector2i.ZERO) -> Vector2i:
	if value is Vector2i: return value
	var values := array(value)
	if values.size() != 2: return fallback
	return Vector2i(int(number(values[0], fallback.x)), int(number(values[1], fallback.y)))

static func _merge(defaults: Dictionary, source: Dictionary) -> Dictionary:
	var result := defaults.duplicate(true)
	for key in defaults:
		var value: Variant = source.get(key)
		var fallback: Variant = defaults[key]
		if value == null: continue
		if fallback is Dictionary:
			result[key] = _merge(fallback, dictionary(value)) if not fallback.is_empty() else _clean_map(dictionary(value))
		elif fallback is Array:
			result[key] = _clean_array(array(value))
		elif fallback is bool:
			result[key] = value if value is bool else fallback
		elif fallback is String:
			result[key] = string_value(value, fallback)
		elif fallback is int:
			result[key] = int(number(value, fallback))
		else:
			result[key] = number(value, fallback)
	return result

static func _clean_map(source: Dictionary) -> Dictionary:
	var result := {}
	for key in source:
		var value: Variant = source[key]
		if value == null: continue
		if value is Dictionary: value = _clean_map(value)
		elif value is Array: value = _clean_array(value)
		elif value is float and not is_finite(value): continue
		result[key] = value
	return result

static func _clean_array(source: Array) -> Array:
	var result := []
	for item in source:
		if item == null: continue
		if item is Dictionary: item = _clean_map(item)
		elif item is Array: item = _clean_array(item)
		elif item is float and not is_finite(item): continue
		result.append(item)
	return result

static func normalize(kind: String, source: Variant = null) -> Dictionary:
	if not DEFAULTS.has(kind): return {}
	if kind == "recipe" and source is RecipeSource: source = source.to_runtime("", 60.0)
	if kind == "recipe" and source is Dictionary and (source.get("energy") is Dictionary or (source.has("duration_ticks") and not source.has("duration"))):
		source = RecipeSource.from_dict(source).to_runtime(string_value(source.get("building_type")), 60.0)
	if kind in ["input", "output", "emission", "capital"] and source is Dictionary and source.has("good_id"):
		source = source.duplicate(true)
		source.good = string_value(source.good_id)
	var result := _merge(DEFAULTS[kind], dictionary(source))
	result["placeholder"] = dictionary(source).get("placeholder", false) == true or (result.has("id") and result.id is String and result.id.is_empty())
	for field in CHILDREN.get(kind, {}):
		var entries := []
		for entry in result[field]:
			if entry is Dictionary: entries.append(normalize(CHILDREN[kind][field], entry))
		result[field] = entries
	for field in ["position", "cell", "home_cell", "location", "offset", "footprint"]:
		if result.has(field):
			var point := vector2i_value(dictionary(source).get(field, result[field]), Vector2i.ONE if field == "footprint" else Vector2i.ZERO)
			if field == "footprint": point = point.max(Vector2i.ONE)
			result[field] = [point.x, point.y]
	for field in ["qty", "quantity", "capacity", "duration", "density", "decay_rate", "energy", "regen_rate", "storage_capacity", "depreciation_per_run", "value_mult", "multiplier", "runs", "max_hp", "hp"]:
		if result.has(field): result[field] = maxf(0.0, result[field])
	for field in ["grade", "min_grade", "level", "stack_size"]:
		if result.has(field): result[field] = maxi(1, int(result[field]))
	if result.has("tooling_min_grade"): result.tooling_min_grade = maxi(0, int(result.tooling_min_grade))
	if result.has("optional_penalty"): result.optional_penalty = clampf(result.optional_penalty, 0, 1)
	if result.has("condition"): result.condition = clampf(result.condition, 0.0, 1.0)
	if kind == "settler":
		for field in result.health_components: result.health_components[field] = clampf(result.health_components[field], 0, 1)
		result.warmth_seconds = clampf(result.warmth_seconds, 0, Definitions.DAY_SECONDS)
		result.eating_until = maxf(0, result.eating_until)
	if kind == "good":
		if result.weight <= 0.0: result.weight = 1.0
		result.unit = UNITS.get(result.category, result.unit if result.unit in UNITS.values() else "piece")
		if result.display_unit.is_empty(): result.display_unit = result.unit
		result.sink_behaviour.half_life = maxf(0, result.sink_behaviour.half_life)
		result.sink_behaviour.spread_rate = maxf(0, result.sink_behaviour.spread_rate)
	if kind == "port":
		# Two-way ports carry a flow either way; "shaft" is the original name for the same kind.
		if result.kind == "shaft": result.kind = "two_way"
		if result.kind not in ["in", "out", "two_way", "utility"]: result.kind = "in"
		if result.direction not in ["north", "east", "south", "west"]: result.direction = "north"
	for field in ["tags", "allowed_recipes", "remembered_recipes", "vehicles", "roads"]:
		if result.has(field): result[field] = result[field].filter(func(item: Variant) -> bool: return item is String and not item.is_empty())
	for field in ["knowledge_cost", "labour_profile", "research_yield", "skills", "pollution_fields", "base_maintenance", "construction_cost"]:
		if result.has(field):
			for key in result[field]: result[field][key] = maxf(0, number(result[field][key]))
	if kind == "deposit": result.depletion_state = "depleted" if result.quantity <= 0 else "available"
	return result

static func placeholder(kind: String) -> Dictionary:
	var result := normalize(kind)
	result["placeholder"] = true
	return result

static func grades_at_least(grades: Array, good_id: String, minimum: int = 1) -> Array:
	var result := []
	for entry in grades:
		var grade := normalize("good_grade", entry)
		if grade.good_id == good_id and not good_id.is_empty() and grade.level >= minimum: result.append(grade)
	result.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.level < b.level)
	return result

static func efficiency(recipe: Dictionary, runs: int) -> float:
	var points: Array = normalize("recipe", recipe).efficiency_curve
	if points.is_empty(): return 1.0
	points.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.runs < b.runs)
	var previous: Dictionary = points[0]
	if runs <= previous.runs: return previous.multiplier
	for point in points.slice(1):
		if runs <= point.runs:
			return lerpf(previous.multiplier, point.multiplier, float(runs - previous.runs) / maxf(1, point.runs - previous.runs))
		previous = point
	return previous.multiplier
