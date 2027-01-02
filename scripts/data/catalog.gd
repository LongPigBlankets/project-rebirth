extends RefCounted
## Runtime catalogues are authored JSON. No game state or renderer dependencies.
# Local bay keys before rotating the site. WS and ES return melts. ES also receives molten iron.
const METAL_BAYS := {"WS":"smelting","ES":"steelmaking","WN":"wet_refining","EN":"electrolysis"}
static var cache: Dictionary = {}
static var indexes: Dictionary = {}
# Lines whose members do not share an ID with a _g2 style suffix.
const LINES := {"workshop":["workshop","advanced_workshop","modern_workshop","advanced_workshop_g4"],
	"kitchen":["improvised_kitchen","kitchen","food_hall"]}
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
					document("buildings") # Works out how fast each grade makes a recipe.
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
								var told:=str(building.get("description",""))
								if (building.get("prototype",false) and (told in ["",building.name+"."] or told.contains("not configured"))) or host in ["retort","brick_retort","alloy_retort","condenser"] or host.begins_with("burner_g") or host.begins_with("process_chamber_g"):
									building.description=building.name+" · Select a production recipe and assign a worker."
								building.prototype=false
							# Default to the centre's full service radius, never a finite robot salvage order.
							if recipe.production.get("retort","") in ["produce","condense"] or recipe.product_family=="compute" or (recipe.product_family=="maintenance" and recipe.produces[0].grade==building.grade):
								building.allowed_recipes.push_front(recipe.id)
							else:
								building.allowed_recipes.append(recipe.id)
					_lend_recipes(buildings,production.recipes)
					_bench_recipes(buildings,production.recipes)
					_grade_paces(buildings,production.recipes)
					# Only manufacturing shares the entire catalogue. Metal orders name their bay explicitly.
					for id in ["machining_fabrication","mechanical_assembly","forming_drawing","power_electrics","electronics_assembly","robotics_automation"]:
						buildings[id].allowed_recipes=buildings.manufacturing_core_g1.allowed_recipes.duplicate()
						buildings[id].half_speed=buildings.manufacturing_core_g1.get("half_speed",[]).duplicate()
		cache[section] = decoded
	return cache[section]
## The next grade down in the same line of buildings, or nothing.
static func _lower(buildings:Dictionary) -> Dictionary:
	var lines := {}
	for ladder in document("ladders").ladders:
		for rung in ladder.rungs:
			lines[rung.building]=[ladder.id,int(rung.grade)]
	for line in LINES:
		for i in LINES[line].size(): lines[LINES[line][i]]=[line,i+1]
	var suffix := RegEx.create_from_string("^(.+)_g(\\d)$")
	for id in buildings:
		if lines.has(id): continue
		var found := suffix.search(id)
		lines[id]=[found.get_string(1),int(found.get_string(2))] if found!=null else [id,1]
	var rungs := {}
	for id in lines:
		if buildings.has(id): rungs["%s/%d"%lines[id]]=id
	var result := {}
	for id in buildings:
		result[id]=rungs.get("%s/%d"%[lines[id][0],lines[id][1]-1],"")
	return result

## Goods of G2 and above can also be made one building grade lower, at half
## speed. G1 goods and field work keep their listed buildings.
static func _lend_recipes(buildings:Dictionary,recipes:Array) -> void:
	var lower := _lower(buildings)
	for recipe in recipes:
		if recipe.consumes.is_empty() or recipe.produces.is_empty() or recipe.production.get("field",false): continue
		if int(recipe.produces[0].grade)<2: continue
		# Maintenance cover lasts one cycle at full speed. Half speed would leave gaps.
		if recipe.product_family=="maintenance": continue
		for host in recipe.hosts:
			# The grade below has not the equipment for it. `equipment_of` names the one line of buildings that this is about.
			if recipe.production.has("equipment") and host.begins_with(recipe.production.get("equipment_of","")): continue
			var id:String=lower[host]
			if id.is_empty() or id in recipe.hosts: continue
			# The first Mixer is an open pan: no acid, paint or other liquid goods.
			# The first Machine Tool saws wood, and no more than a few plain goods.
			if id=="machine_tool_g1": continue
			if id=="mixer_g1" and recipe.production.get("station")!="Concrete mixer": continue
			var building:Dictionary=buildings[id]
			# Buildings without production orders of their own stay as they are.
			if not building.get("capabilities",{}).has("production_orders"): continue
			if not building.has("half_speed"): building.half_speed=[]
			if recipe.id in building.half_speed: continue
			building.half_speed.append(recipe.id)
			building.allowed_recipes.append(recipe.id)
## Owner, 27 December 2026: each grade makes twice as much as the one below. A recipe's own amounts are those of the lowest
## grade that makes it at full speed; every grade above doubles them. Fields grow by their area, maintenance cover lasts
## one cycle and a generator gives what its shaft brings, so none of those goes faster.
static func _grade_paces(buildings:Dictionary,recipes:Array) -> void:
	var lower := _lower(buildings)
	for recipe in recipes:
		if recipe.production.get("field",false) or recipe.product_family=="maintenance": continue
		if recipe.hosts.any(func(host:String): return ["garden","industrial_farm","generator"].has(host.get_slice("_g",0))): continue
		recipe.production.paces=_paces(recipe.hosts,lower)
		for edge in recipe.production.get("line",[]): edge.paces=_paces(edge.kinds,lower)
## {building: times the lowest grade's speed}, for those that come in more than one grade here.
static func _paces(kinds:Array,lower:Dictionary) -> Dictionary:
	var result := {}
	for kind in kinds:
		var speed := 1.; var below:String=lower[kind]
		while below in kinds:
			speed*=2.; result[below]=result.get(below,1.); below=lower[below]
		if speed>1.: result[kind]=speed
	return result
## Machines whose work a Workshop can also do by hand. Melting, firing, chemistry, cooking, medicine and
## weapons keep their own buildings.
const BENCH_WORK := ["press","machine_tool","joining","assembly","drawing_extrusion","rolling_mill","additive_works","mixer",
	"surface_treatment","textiles","leather","insulation","paper","crusher","garage"]
## Owner, 26 December 2026: a Workshop does any recipe at half speed. It makes goods up to its own grade.
static func _bench_recipes(buildings:Dictionary,recipes:Array) -> void:
	for i in LINES.workshop.size():
		var shop:Dictionary=buildings[LINES.workshop[i]]
		if not shop.has("half_speed"): shop.half_speed=[]
		for recipe in recipes:
			if recipe.consumes.is_empty() or recipe.produces.is_empty() or int(recipe.produces[0].grade)>i+1: continue
			# Orders that run through a second, joined machine stay there.
			if recipe.production.get("bench",true)==false: continue # The Workshop has an older recipe of its own.
			if recipe.production.get("field",false) or recipe.production.has("line") or recipe.id in shop.allowed_recipes: continue
			if not recipe.hosts.any(func(host:String):return host.get_slice("_g",0) in BENCH_WORK): continue
			shop.half_speed.append(recipe.id)
			shop.allowed_recipes.append(recipe.id)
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
