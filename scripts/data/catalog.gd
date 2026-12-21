extends RefCounted
## Runtime catalogues are authored JSON. No game state or renderer dependencies.
static var cache: Dictionary = {}
static var indexes: Dictionary = {}
static func document(section: String) -> Variant:
	if not cache.has(section):
		var path := "res://data/catalog/" + section + ".json"
		var decoded: Variant = JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else null
		if not (decoded is Array or decoded is Dictionary):
			push_error("Invalid catalogue: " + path)
			decoded = []
		if section in ["goods", "grades"]:
			var production:Dictionary = document("production")
			match section:
				"goods":
					for row in decoded:
						if production.names.has(row.id): row.name = production.names[row.id]
					decoded.append_array(production.goods)
				"grades":
					decoded = production.grades
		cache[section] = decoded
	return cache[section]
static func rows(section: String) -> Array:
	var value: Variant = document(section)
	return value if value is Array else []
static func index(section: String) -> Dictionary:
	if indexes.has(section): return indexes[section]
	var result := {}
	for row in rows(section):
		if row is Dictionary and not str(row.get("id","")).is_empty(): result[str(row.id)] = row
	indexes[section] = result
	return result
