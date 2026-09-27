extends RefCounted
## Temperature bands are distinct goods, never interchangeable inventory quality grades.
const GOODS := ["low_heat", "medium_heat", "high_heat", "ultra_high_heat"]
const METHODS := ["building_connection", "heat_pipe"]
const HEAT_PIPE_BUILDABLE := false

static func is_heat(good: String) -> bool:
	return good in GOODS

static func at_temperature(celsius: float) -> String:
	if not is_finite(celsius): return ""
	if celsius < 100: return "low_heat"
	if celsius < 800: return "medium_heat"
	if celsius <= 1800: return "high_heat"
	return "ultra_high_heat"

static func recipe_errors(entries: Array) -> Array[String]:
	var errors: Array[String] = []
	var count := 0
	for e in entries:
		if e == null: continue
		var good: String = str(e.get("good", "")) if e is Dictionary else str(e.good_id)
		if not is_heat(good): continue
		count += 1
		if not is_finite(float(e.qty)) or float(e.qty) <= 0: errors.append("Heat demand must be positive")
		var optional: bool = e.get("optional", false) if e is Dictionary else e.optional
		if optional: errors.append("Process heat cannot be optional")
	if count > 1: errors.append("Use one heat input per process; cascading is internal")
	return errors

static func migrate_inventory(source: Dictionary) -> Dictionary:
	# Legacy generic heat fed the steel chamber, so it becomes High Heat.
	var result := source.duplicate(true)
	for token in source:
		if str(token).get_slice("@",0) != "heat": continue
		var replacement: String = "high_heat" + str(token).trim_prefix("heat")
		result[replacement] = float(result.get(replacement,0)) + float(source[token])
		result.erase(token)
	return result

static func migrate_building(record: Dictionary) -> void:
	record.inventory_buffers = migrate_inventory(DataSchema.dictionary(record.get("inventory_buffers")))
	var stats := DataSchema.dictionary(record.get("stats")).duplicate(true)
	var batch := DataSchema.dictionary(stats.get("industrial_batch"))
	if not batch.is_empty():
		batch.inputs = migrate_inventory(DataSchema.dictionary(batch.get("inputs")))
		var routes := DataSchema.dictionary(batch.get("routes")).duplicate(true)
		for token in routes.keys():
			if str(token).get_slice("@",0) == "heat":
				routes["high_heat" + str(token).trim_prefix("heat")] = routes[token]
				routes.erase(token)
		batch.routes = routes
		stats.industrial_batch = batch
	record.stats = stats
