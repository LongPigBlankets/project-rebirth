class_name RecipeDef
extends Resource
## Typed recipe contract supplied by the user, with null-safe JSON and legacy adapters.
## Tick duration is supplied at the adapter boundary; the resource stores no run state.

class IOEntry:
	extends Resource
	@export var good_id: StringName = &""
	@export var qty: float = 1.0
	@export var min_grade: int = 1
	@export var max_grade: int = 0 # Zero means any grade at or above the minimum.
	@export var grade: int = 1
	@export var optional: bool = false
	@export var optional_penalty: float = 0.5

class EmitEntry:
	extends Resource
	@export var good_id: StringName = &""
	@export var qty: float = 0.0
	@export_enum("air", "surface_water", "groundwater", "soil", "solid_store") var field: String = "solid_store"
	@export var must_be_captured: bool = false

class CapitalEntry:
	extends Resource
	@export var good_id: StringName = &""
	@export var qty: float = 1.0
	@export var min_grade: int = 1
	@export var runs_per_unit: float = 1000.0

class LabourNeed:
	extends Resource
	@export_enum("labourer", "technician", "engineer") var role: String = "labourer"
	@export var count: int = 1
	@export var domain: StringName = &""
	@export var min_skill: int = 0

class CapabilityReq:
	extends Resource
	@export var capability: StringName = &""
	@export var min_level: int = 1
	@export var lining: StringName = &""

@export var id: StringName = &""
@export var display_name: String = "Unconfigured recipe"
@export var product_family: StringName = &""
@export var tags: Array[StringName] = []
@export var era: int = 0
@export var produces: Array[IOEntry] = []
@export var consumes: Array[IOEntry] = []
@export var emits: Array[EmitEntry] = []
@export var capital: Array[CapitalEntry] = []
@export var energy: Dictionary[StringName, float] = {}
@export var duration_ticks: int = 10
@export var requires: Array[CapabilityReq] = []
@export var tooling_min_grade: int = 0
@export var labour: Array[LabourNeed] = []
@export var footprint_hint := Vector2i.ONE
@export var knowledge_cost: Dictionary[StringName, float] = {}
@export var remembered: bool = false
@export var remembered_yield: float = 0.6
@export var learning_runs: int = 200
@export var research_yield: Dictionary[StringName, float] = {}
@export var practice_yield: Dictionary[StringName, float] = {}
@export var adjacent_recipes: Array[StringName] = []
@export var sample_discount: float = 0.5

func primary_output() -> IOEntry:
	for entry in produces:
		if entry != null: return entry
	return null

func total_energy() -> float:
	var total := 0.0
	for value in energy.values(): total += _number(value)
	return total

func yield_multiplier(runs_completed: int, remembered_only: bool) -> float:
	if not remembered_only or learning_runs <= 0: return 1.0
	return lerpf(clampf(remembered_yield, 0, 1), 1.0, clampf(float(runs_completed) / learning_runs, 0, 1))

func validate(goods: Dictionary) -> Array[String]:
	var errors: Array[String] = []
	if id == &"": errors.append("Recipe has no id")
	if primary_output() == null: errors.append("%s: no outputs" % id)
	for entry in produces + consumes + emits + capital:
		if entry == null:
			errors.append("%s: null flow entry" % id)
			continue
		if not goods.has(entry.good_id): errors.append("%s: unknown good %s" % [id, entry.good_id])
		if not is_finite(entry.qty) or entry.qty < 0: errors.append("%s: invalid quantity" % id)
	for entry in capital:
		if entry != null and entry.runs_per_unit <= 0: errors.append("%s: capital must last at least one run" % id)
	errors.append_array(preload("res://scripts/heat_contract.gd").recipe_errors(consumes))
	if requires.is_empty(): errors.append("%s: no capability requirements (runs anywhere?)" % id)
	for entry in requires:
		if entry == null or entry.capability == &"": errors.append("%s: missing capability" % id)
	if duration_ticks <= 0: errors.append("%s: duration must be positive" % id)
	return errors

static func _number(value: Variant, fallback: float = 0.0) -> float:
	return maxf(0, float(value)) if (value is float or value is int) and is_finite(float(value)) else fallback

static func _array(value: Variant) -> Array:
	return value if value is Array else []

static func _text(value: Variant, fallback: String = "") -> String:
	return str(value) if value is String or value is StringName else fallback

static func _numbers(value: Variant) -> Dictionary[StringName, float]:
	var result: Dictionary[StringName, float] = {}
	if value is Dictionary:
		for key in value: result[StringName(str(key))] = _number(value[key])
	return result

static func _entry(type, source: Dictionary) -> Resource:
	var result: Resource = type.new()
	for property in result.get_property_list():
		if not (property.usage & PROPERTY_USAGE_SCRIPT_VARIABLE): continue
		var key: String = property.name
		var value: Variant = source.get(key, source.get("good") if key == "good_id" else null)
		if value == null: continue
		match property.type:
			TYPE_STRING: result.set(key, _text(value, result.get(key)))
			TYPE_STRING_NAME: result.set(key, StringName(_text(value, str(result.get(key)))))
			TYPE_FLOAT: result.set(key, _number(value, result.get(key)))
			TYPE_INT: result.set(key, int(_number(value, result.get(key))))
			TYPE_BOOL: result.set(key, value == true)
	if result is IOEntry:
		result.min_grade = maxi(1, result.min_grade)
		result.grade = maxi(1, result.grade)
		result.optional_penalty = clampf(result.optional_penalty, 0, 1)
	if result is EmitEntry and result.field not in ["air", "surface_water", "groundwater", "soil", "solid_store"]: result.field = "solid_store"
	if result is CapabilityReq: result.min_level = maxi(1, result.min_level)
	if result is CapitalEntry: result.min_grade = maxi(1, result.min_grade)
	return result

static func from_dict(value: Variant, seconds_per_tick: float = 60.0) -> RecipeDef:
	var result := RecipeDef.new()
	var source: Dictionary = value if value is Dictionary else {}
	result.id = StringName(_text(source.get("id")))
	result.display_name = _text(source.get("display_name", source.get("name")), "Unconfigured recipe")
	result.product_family = StringName(_text(source.get("product_family")))
	for field in ["tags", "adjacent_recipes"]:
		for item in _array(source.get(field)):
			if item is String and not item.is_empty(): result.get(field).append(StringName(item))
	result.era = int(_number(source.get("era")))
	for pair in [["produces", IOEntry], ["consumes", IOEntry], ["emits", EmitEntry], ["capital", CapitalEntry], ["labour", LabourNeed], ["requires", CapabilityReq]]:
		for item in _array(source.get(pair[0])):
			if item is Dictionary: result.get(pair[0]).append(_entry(pair[1], item))
	for field in ["energy", "knowledge_cost", "research_yield", "practice_yield"]: result.set(field, _numbers(source.get(field)))
	if source.get("energy") is float or source.get("energy") is int: result.energy[&"electricity"] = _number(source.energy)
	if source.get("energy_channels") is Dictionary: result.energy = _numbers(source.energy_channels)
	result.duration_ticks = maxi(1, int(_number(source.get("duration_ticks"), ceil(_number(source.get("duration"), 600) / maxf(0.001, seconds_per_tick)))))
	if _number(source.get("duration_ticks")) <= 0 and source.has("duration"):
		result.duration_ticks = maxi(1, ceili(_number(source.duration) / maxf(0.001, seconds_per_tick)))
	result.tooling_min_grade = int(_number(source.get("tooling_min_grade")))
	if result.labour.is_empty() and source.get("labour_profile") is Dictionary:
		for role in source.labour_profile:
			result.labour.append(_entry(LabourNeed, {"role": "labourer" if role == "general" else role, "count": source.labour_profile[role]}))
	var hint: Variant = source.get("footprint_hint")
	if hint is Vector2i: result.footprint_hint = hint.max(Vector2i.ONE)
	elif hint is Array and hint.size() == 2: result.footprint_hint = Vector2i(maxi(1, int(_number(hint[0]))), maxi(1, int(_number(hint[1]))))
	result.remembered = source.get("remembered") == true
	result.remembered_yield = clampf(_number(source.get("remembered_yield"), 0.6), 0, 1)
	result.learning_runs = int(_number(source.get("learning_runs"), 200))
	result.sample_discount = clampf(_number(source.get("sample_discount"), 0.5), 0, 1)
	return result

static func _serialize_entry(entry: Resource) -> Dictionary:
	var result := {}
	for property in entry.get_property_list():
		if property.usage & PROPERTY_USAGE_SCRIPT_VARIABLE: result[property.name] = entry.get(property.name)
	return result

func to_dict() -> Dictionary:
	var result := {}
	for property in get_property_list():
		if not (property.usage & PROPERTY_USAGE_SCRIPT_VARIABLE): continue
		var value: Variant = get(property.name)
		if value is Array:
			var entries := []
			for item in value:
				if item != null: entries.append(_serialize_entry(item) if item is Resource else str(item))
			value = entries
		elif value is Vector2i: value = [value.x, value.y]
		result[property.name] = value
	return result

func to_runtime(building_type: String, seconds_per_tick: float = 60.0) -> Dictionary:
	var result := to_dict()
	result.name = display_name
	result.building_type = building_type
	result.duration = duration_ticks * maxf(0.001, seconds_per_tick)
	result.energy_channels = result.energy
	result.energy = total_energy()
	result.labour_profile = {}
	for entry in labour:
		if entry != null: result.labour_profile[entry.role] = result.labour_profile.get(entry.role, 0) + entry.count
	for field in ["produces", "consumes", "emits", "capital"]:
		for entry in result[field]:
			entry.good = str(entry.good_id)
			if field == "capital": entry.depreciation_per_run = entry.qty / maxf(1, entry.runs_per_unit)
	return result

static func load_json(path: String) -> Array[RecipeDef]:
	var result: Array[RecipeDef] = []
	if not FileAccess.file_exists(path): return result
	var decoded: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	for item in _array(decoded):
		if item is Dictionary: result.append(from_dict(item))
	return result
