extends RefCounted
## Runtime catalogues are authored JSON. No game state or renderer dependencies.
# Local bay keys before rotating the site. WS and ES return melts. ES also receives molten iron.
const METAL_BAYS := {"WS":"smelting","ES":"steelmaking","WN":"wet_refining","EN":"electrolysis"}
static var cache: Dictionary = {}
static var indexes: Dictionary = {}
static func document(section: String) -> Variant:
	if not cache.has(section):
		var path := "res://data/catalog/" + section + ".json"
		var decoded: Variant = JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else null
		if not (decoded is Array or decoded is Dictionary):
			push_error("Invalid catalogue: " + path)
			decoded = []
		if section in ["goods", "grades", "recipes", "buildings"]:
			var production:Dictionary = document("production")
			match section:
				"goods":
					for row in decoded:
						if production.names.has(row.id): row.name = production.names[row.id]
					decoded.append_array(production.goods)
				"grades":
					decoded = production.grades
				"recipes":
					decoded.append_array(production.recipes)
					for row in decoded:
						row.knowledge_domain=preload("res://scripts/skill_domains.gd").recipe_skill(row)
				"buildings":
					var buildings := {}
					for row in decoded: buildings[row.id] = row
					for adapter in document("process_ports"):
						for port in adapter.ports: port.process_adapter=true
						for host in adapter.hosts:
							var site:Dictionary=buildings[host]
							if not site.has("ports"): site.ports=[]
							site.ports.append_array(adapter.ports)
					for recipe in production.recipes:
						for host in recipe.hosts:
							var building:Dictionary=buildings[host]
							if not building.has("capabilities"): building.capabilities={}
							if not building.capabilities.has("production_orders"):
								building.capabilities.production_orders=1
								if host!="garden_g4" and building.get("worker_slots",0)==0:
									building.worker_slots=2
								if building.get("prototype",false) or host in ["retort","brick_retort","alloy_retort","condenser"] or host.begins_with("burner_g") or host.begins_with("process_chamber_g"):
									building.description=building.name+" · Select a production recipe and assign a worker."
								building.prototype=false
							# Default to the centre's full service radius, never a finite robot salvage order.
							if recipe.production.get("retort","") in ["produce","condense"] or recipe.product_family=="compute" or (recipe.product_family=="maintenance" and recipe.produces[0].grade==building.grade):
								building.allowed_recipes.push_front(recipe.id)
							else:
								building.allowed_recipes.append(recipe.id)
					# Only manufacturing shares the entire catalogue. Metal orders name their bay explicitly.
					for id in ["machining_fabrication","mechanical_assembly","forming_drawing","power_electrics","electronics_assembly","robotics_automation"]:
						buildings[id].allowed_recipes=buildings.manufacturing_core_g1.allowed_recipes.duplicate()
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
