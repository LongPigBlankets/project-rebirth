class_name WorldState
extends RefCounted
const MapGenerator = preload("res://scripts/map_generator.gd")
const Research = preload("res://scripts/research.gd")
const BridgeLayout = preload("res://scripts/bridge_layout.gd")
const Priorities = preload("res://scripts/settler_priorities.gd")
const Movement = preload("res://scripts/settler_movement.gd")
const Needs = preload("res://scripts/settler_needs.gd")
const Water = preload("res://scripts/water_access.gd")
const Access = preload("res://scripts/site_access.gd")
var river_banks: Array[Vector2i]=[]
var research := Research.new()
## Pure simulation model: no camera, meshes or Control nodes.

var settlers: Array[SettlerData] = []
var buildings: Array[BuildingData] = []
var resources: Array[Dictionary] = []
var cells: Dictionary = {}
var caches: Array = []
var events: Array = []
var ground_goods: Array[Dictionary] = []
var water_tiles: Dictionary = {}
var stock: Dictionary = {"wood": 12, "coal": 6, "scrap": 10, "glass": 0, "clay": 8, "berries": 50, "mushrooms": 0, "fish": 0, "hides": 0, "brick": 0, "parts": 0, "water": 20, "hot_water": 0}
var navigation := AStarGrid2D.new()
var elapsed: float = 0.0
var tick_remainder: float = 0.0
var next_id: int = 1
var needs_enabled: bool = true
var depot: Vector2i = Vector2i(49, 53)

func _init() -> void:
	for good in Definitions.GOODS:
		if not stock.has(good): stock[good] = 0.0
	for good in stock: stock[good] = float(stock[good])
	navigation.region = Rect2i(0, 0, Definitions.MAP_SIZE, Definitions.MAP_SIZE)
	navigation.cell_size = Vector2.ONE * Definitions.TILE_SIZE
	navigation.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	navigation.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	navigation.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	navigation.update()

func create_map() -> void:
	MapGenerator.populate(self)
	rebuild_navigation()
	var names := ["Ada", "Rowan", "Mira", "Jonah", "Iris", "Finn", "Nadia", "Ash", "Leila", "Theo", "Ruth", "Eli", "Freya", "Omar", "Cora", "Leon", "Sana", "Hugo", "Mae", "Ezra"]
	for i in range(20):
		var settler := SettlerData.new()
		settler.id = next_id
		next_id += 1
		settler.display_name = names[i]
		if i==0: settler.skills.mechanical=1
		if i==1: settler.skills.exploration=1
		settler.position = Definitions.tile_center(Vector2i(47 + i % 5, 48 + i / 5))
		settler.home_cell = depot
		for recipe_id in Definitions.RECIPES:
			if DataSchema.normalize("recipe", Definitions.RECIPES[recipe_id]).remembered:
				settler.remembered_recipes.append(recipe_id)
		settlers.append(settler)
	place_building("bridge", Vector2i(19, 50), 0)
	DebugLog.write("INFO", "world_created", {"settlers": settlers.size(), "resources": resources.size(), "seed": 24062026}, elapsed)

func _add_resource(kind: String, tile: Vector2i, amount: int) -> void:
	for r in resources:
		if r.cell == tile:
			return
	var deposit := DataSchema.normalize("deposit", {"id": resources.size(), "good": kind, "cell": [tile.x, tile.y], "quantity": amount})
	deposit.cell = tile
	deposit.regen_rate = Definitions.DEPOSIT_REGEN_PER_DAY.get(kind, 0.0)
	deposit.renewable = deposit.regen_rate > 0
	deposit.capacity = 200.0 if kind=="fish" else 0.0
	if kind == "fish": deposit.site_type = "pond"
	resources.append(deposit)

func get_cell(tile: Vector2i) -> Dictionary:
	var cell := DataSchema.normalize("cell", cells.get(tile))
	cell.position = [tile.x, tile.y]
	cell.terrain = "water" if water_tiles.has(tile) else cell.terrain
	cell.deposits = []
	cell.buildings = []
	cell.ground_goods = []
	for deposit in resources:
		if deposit.cell == tile: cell.deposits.append(deposit.id)
	for building in buildings:
		if Rect2i(building.tile, building.footprint()).has_point(tile): cell.buildings.append(building.id)
	for pile in ground_goods:
		if pile.cell == tile: cell.ground_goods.append(pile.id)
	return cell

func knowledge_domain(id: String) -> Dictionary:
	var domain := DataSchema.normalize("knowledge_domain", Definitions.KNOWLEDGE_DOMAINS.get(id))
	domain.id = id
	domain.aggregate_level = 0.0
	for settler in settlers: domain.aggregate_level += maxf(0, DataSchema.number(settler.skills.get(id)))
	return domain

func rebuild_navigation() -> void:
	Water.rebuild_banks(self)
	navigation.update()
	# update() does not clear points unless dirty; explicitly clear occupied cells.
	navigation.fill_solid_region(navigation.region, false)
	for tile in water_tiles:
		navigation.set_point_solid(tile, true)
	for r in resources:
		if int(r.quantity) > 0 or r.renewable:
			navigation.set_point_solid(r.cell, true)
	for building in buildings:
		var open_bridge: bool = building.kind == "bridge" and usable_building(building)
		navigation.fill_solid_region(Rect2i(building.tile, building.footprint()), not open_bridge)
		if building.kind == "bridge": building.stats.navigation_open = open_bridge

func walkable(tile: Vector2i) -> bool:
	return navigation.is_in_boundsv(tile) and not navigation.is_point_solid(tile)

func walking_surface_height(position: Vector3) -> float:
	var tile := Definitions.world_tile(position)
	for building in buildings:
		if building.kind == "bridge" and usable_building(building) and Rect2i(building.tile, building.footprint()).has_point(tile): return 0.27
	return 0.0

func get_building(id: int) -> BuildingData:
	for b in buildings:
		if b.id == id:
			return b
	return null

func placement_error(kind: String, tile: Vector2i, rotation: int, ignore_id: int = -1) -> String:
	if not Definitions.BUILDING_TYPES.has(kind): return "Unknown building type."
	if kind == "oven" and not research.unlocked("oven"): return "Unlock Oven research by digging 10 clay."
	var candidate := BuildingData.new()
	candidate.kind = kind
	candidate.tile = tile
	candidate.quarter_turns = rotation
	var rect := Rect2i(tile, candidate.footprint())
	if not navigation.region.encloses(rect):
		return "Keep the footprint inside the map."
	if rect.has_point(depot):
		return "The communal stockpile must remain accessible."
	for y in range(rect.position.y, rect.end.y):
		for x in range(rect.position.x, rect.end.x):
			var cell := Vector2i(x, y)
			if water_tiles.has(cell) and kind != "bridge":
				return "Build on dry land."
			for r in resources:
				if r.cell == cell and (int(r.quantity) > 0 or r.renewable):
					return "Clear resources before building here."
	for b in buildings:
		if b.id != ignore_id:
			if rect.intersects(Rect2i(b.tile, b.footprint())) or rect.has_point(b.entrance_tile()):
				return "A building or its entrance occupies this space."
			if b.kind!="bridge":
				for access in b.entry_tiles()+b.work_tiles():
					if rect.has_point(access): return "Keep building entry areas and worker slots clear."
	for s in settlers:
		if rect.has_point(Definitions.world_tile(s.position)):
			return "A settler is standing in the footprint."
	var entrance := candidate.entrance_tile()
	if kind == "bridge":
		var error := BridgeLayout.placement_error(self, candidate)
		if not error.is_empty(): return error
	if not navigation.is_in_boundsv(entrance) or water_tiles.has(entrance):
		return "The entrance needs a clear land tile."
	for r in resources:
		if r.cell == entrance and (int(r.quantity) > 0 or r.renewable):
			return "A resource blocks the entrance."
	for b in buildings:
		if b.id != ignore_id and Rect2i(b.tile, b.footprint()).has_point(entrance):
			return "A building blocks the entrance."
	if kind!="bridge":
		for access in candidate.entry_tiles()+candidate.work_tiles():
			if not navigation.is_in_boundsv(access) or water_tiles.has(access): return "Entry areas and worker slots need clear land."
			for resource in resources:
				if resource.cell==access and (resource.quantity>0 or resource.renewable): return "Clear resources from the entry area and worker slots."
			for existing in buildings:
				if existing.id==ignore_id: continue
				if Rect2i(existing.tile,existing.footprint()).has_point(access): return "A building blocks the entry area or worker slots."
				if existing.kind!="bridge" and access in existing.entry_tiles()+existing.work_tiles(): return "Building access areas must not overlap."
	if kind == "pump":
		var near_water: bool = false
		for water in water_tiles:
			if rect.grow(3).has_point(water):
				near_water = true
				break
		if not near_water:
			return "Place the pump within 3 tiles of river or pond."
	return ""

func place_building(kind: String, tile: Vector2i, rotation: int) -> BuildingData:
	var error := placement_error(kind, tile, rotation)
	if not error.is_empty():
		DebugLog.write("WARN", "placement_rejected", {"kind": kind, "tile": str(tile), "reason": error}, elapsed)
		return null
	var b := BuildingData.new()
	b.id = next_id
	next_id += 1
	b.kind = kind
	b.current_recipe = Definitions.recipe_for(kind).id
	b.hp = DataSchema.normalize("building_type", Definitions.BUILDING_TYPES[kind]).max_hp
	b.display_name = Definitions.BUILDINGS[kind].name
	b.tile = tile
	b.quarter_turns = rotation
	buildings.append(b)
	rebuild_navigation()
	_replan_paths()
	DebugLog.write("INFO", "building_placed", b.to_dict(), elapsed)
	return b

func relocate_building(b: BuildingData, tile: Vector2i, rotation: int) -> String:
	var error := placement_error(b.kind, tile, rotation, b.id)
	if not error.is_empty():
		return error
	b.tile = tile
	b.quarter_turns = rotation
	rebuild_navigation()
	_replan_paths()
	for s in settlers:
		if s.workplace_id == b.id or s.resting_building_id == b.id:
			if s.inside_building==b.id: continue
			if s.workplace_id==b.id:
				var slot:=Access.available(self,s,b.work_tiles())
				if slot!=Vector2i(-1,-1):
					s.work_tile=slot
					command_move(s,slot,false)
			else: command_move(s,b.entrance_tile(),false)
	DebugLog.write("INFO", "building_relocated", b.to_dict(), elapsed)
	return ""

func _replan_paths() -> void:
	for s in settlers:
		if not s.path.is_empty():
			var destination := Definitions.world_tile(s.path[-1])
			s.path.clear()
			if not command_move(s, destination, false):
				s.activity = "Route blocked"
				DebugLog.write("WARN", "route_blocked", {"settler": s.id, "destination": str(destination)}, elapsed)

func command_move(s: SettlerData, tile: Vector2i, clear_job: bool = true) -> bool:
	if s.inside_building>=0 and not Access.exit_tent(self,s): return false
	if not walkable(tile):
		if clear_job: DebugLog.write("WARN", "move_rejected", {"settler": s.id, "tile": str(tile), "reason": "blocked"}, elapsed)
		return false
	var from := Definitions.world_tile(s.position)
	if not walkable(from):
		return false
	var ids := navigation.get_id_path(from, tile)
	if ids.is_empty():
		if clear_job: DebugLog.write("WARN", "move_rejected", {"settler": s.id, "tile": str(tile), "reason": "unreachable"}, elapsed)
		return false
	if clear_job:
		s.work_tile=Vector2i(-1,-1)
		s.resource_id=-1
		s.hold_seconds=21600
		s.hold_arrived=false
		s.hold_target=tile
		s.need_task=""
		s.suspended_task={}
		s.eating=false
		s.manual_wait = false
		s.loose_target = -1
		s.auto_task = ""
		s.job = "Idle"
		s.workplace_id = -1
		s.resting_building_id = -1
		s.working = false
		s.returning = false
		s.task_progress = 0
		s.preferred_resource_id = -1
		DebugLog.write("INFO", "move_command", {"settler": s.id, "from": str(s.position), "tile": str(tile), "speed_m_s": s.walking_speed(), "waypoints": ids.size()}, elapsed)
	s.path.clear()
	# Return to the current tile centre before following a rerouted path. This
	# prevents cutting through a newly placed footprint from a fractional position.
	for cell in ids:
		s.path.append(Definitions.tile_center(cell))
	s.activity = "Walking"
	return true

func teleport(s: SettlerData, position: Vector3) -> bool:
	if not Movement.clear_position(self,s,position):
		return false
	s.position = Vector3(position.x, 0, position.z)
	s.inside_building=-1
	s.hold_seconds=0
	s.work_tile=Vector2i(-1,-1)
	s.need_task=""
	s.suspended_task={}
	s.eating=false
	s.manual_wait=false
	s.loose_target=-1
	s.auto_task=""
	s.path.clear()
	s.workplace_id = -1
	s.resting_building_id = -1
	s.working = false
	s.job = "Idle"
	s.returning = false
	s.activity = "Resting"
	s.preferred_resource_id = -1
	DebugLog.write("INFO", "settler_teleported", {"settler": s.id, "position": str(s.position)}, elapsed)
	return true

func assign(s: SettlerData, job: String, workplace_id: int = -1) -> bool:
	if s.inside_building>=0 and not Access.exit_tent(self,s): return false
	apply_research()
	if Definitions.RESOURCE_TYPES.has(job) and not s.can_carry(job): return false
	var b := get_building(workplace_id)
	if b!=null and b.kind=="storage" and s.carried_amount>0 and usable_building(b):
		if not command_move(s,b.entrance_tile(),false): return false
		s.job="Haul"
		s.work_tile=Vector2i(-1,-1)
		s.resource_id=-1
		s.hold_seconds=0
		s.need_task=""
		s.suspended_task={}
		s.eating=false
		s.workplace_id=b.id
		s.resting_building_id=-1
		s.loose_target=-1
		s.manual_wait=false
		s.auto_task=""
		s.working=false
		return true
	if job == "Rest" or (b != null and b.kind in ["tent", "campfire"]):
		return assign_rest(s, b)
	if workplace_id >= 0:
		if b == null or Definitions.worker_slots(b.kind, b.current_recipe) == 0:
			return false
		var count: int = 0
		for person in settlers:
			if person != s and person.workplace_id == workplace_id:
				count += 1
		if count >= Definitions.worker_slots(b.kind, b.current_recipe):
			return false
		var slot:=Access.available(self,s,b.work_tiles())
		if slot==Vector2i(-1,-1) or not command_move(s, slot, false):
			return false
		s.work_tile=slot
	else:
		s.path.clear()
	s.job = job
	s.hold_seconds=0
	if workplace_id<0: s.work_tile=Vector2i(-1,-1)
	s.need_task=""
	s.suspended_task={}
	s.eating=false
	s.manual_wait = false
	s.loose_target = -1
	s.auto_task = ""
	s.workplace_id = workplace_id
	s.resting_building_id = -1
	s.working = false
	s.resource_id = -1
	s.returning = false
	s.task_progress = 0
	s.preferred_resource_id = -1
	DebugLog.write("INFO", "job_assigned", {"settler": s.id, "job": job, "workplace": workplace_id}, elapsed)
	if job in ["scrap","broken_glass"] and not s.basic_tool:
		Needs.interrupt(self,s,"tool")
	elif job not in ["Idle","Rest"] and needs_enabled and s.bottle!="bottled_water" and (stock.bottled_water>=1 or (Water.total_stored(self)>=1 and (stock.bottles>=1 or s.bottle=="bottles"))):
		Needs.interrupt(self,s,"provision")
	return true

func assign_rest(s: SettlerData, building: BuildingData) -> bool:
	if building != null and building.kind == "bridge": return false
	if not usable_building(building): return false
	if not command_move(s, building.entrance_tile(), false): return false
	s.job = "Rest"
	s.hold_seconds=0
	s.work_tile=Vector2i(-1,-1)
	s.need_task=""
	s.suspended_task={}
	s.eating=false
	s.manual_wait = false
	s.loose_target = -1
	s.auto_task = ""
	s.resting_building_id = building.id
	s.workplace_id = -1
	s.working = false
	s.resource_id = -1
	s.preferred_resource_id = -1
	s.task_progress = 0
	return true

func usable_building(building: BuildingData) -> bool:
	return building != null and building.enabled and building.condition > 0 and building.hp > 0

func at_building(s: SettlerData, building: BuildingData) -> bool:
	if not usable_building(building): return false
	if s.inside_building==building.id: return true
	var tiles: Array[Vector2i]=building.work_tiles() if s.job=="Work" else building.entry_tiles()
	for tile in tiles:
		if s.path.is_empty() and s.position.distance_to(Definitions.tile_center(tile))<1.2: return true
	return false

func is_warm(s: SettlerData) -> bool:
	var indoor_id := s.workplace_id if s.job == "Work" else (s.resting_building_id if s.job == "Rest" or s.need_task=="sleep" else -1)
	var indoor := get_building(indoor_id)
	if indoor != null and indoor.kind != "campfire" and at_building(s, indoor): return true
	for building in buildings:
		if building.kind == "campfire" and usable_building(building):
			var offset := s.position - building.world_position()
			if Vector2(offset.x, offset.z).length() <= Definitions.CAMPFIRE_RADIUS: return true
	return false

func _find_rest(s: SettlerData) -> void:
	var options: Array[BuildingData] = []
	for building in buildings:
		if building.kind in ["tent", "campfire"] and usable_building(building): options.append(building)
	options.sort_custom(func(a: BuildingData, b: BuildingData) -> bool: return s.position.distance_squared_to(a.world_position()) < s.position.distance_squared_to(b.world_position()))
	for building in options:
		if assign_rest(s, building): return

func day_index() -> int:
	return floori((elapsed + 0.0000001) / Definitions.DAY_SECONDS)

func hour_of_day() -> float:
	return maxf(0, elapsed - day_index() * Definitions.DAY_SECONDS) / Definitions.SECONDS_PER_HOUR

func advance_real_seconds(delta: float, speed: float) -> void:
	advance(maxf(0, delta) * clampf(speed, 0, Definitions.MAX_SPEED) * Definitions.GAME_SECONDS_PER_REAL_SECOND)

func apply_research() -> void:
	var goods := research.goods()
	for person in settlers: person.recovery_goods = goods.duplicate()

func can_recover(good: String) -> bool:
	return SettlerData.new().can_carry(good) or good in research.goods()

func food_total() -> float:
	var total := 0.0
	for good in Definitions.GOODS:
		if "food" in Definitions.GOODS[good].tags: total += DataSchema.number(stock.get(good))
	return total

func set_recipe(building: BuildingData, recipe_id: String) -> bool:
	var recipe := Definitions.recipe_for(building.kind, recipe_id)
	if not recipe_unlocked(recipe_id): return false
	if recipe.placeholder or (building.kind == "oven" and not research.unlocked("oven")): return false
	if building.current_recipe != recipe_id:
		building.current_recipe = recipe_id
		building.progress = 0.0
	return true

func recipe_unlocked(id: String) -> bool:
	if id == "melt_glass": return research.unlocked("glass_melting")
	if id == "smelt_scrap": return research.unlocked("scrap_smelting")
	return true

func _begin_tick() -> void:
	apply_research()
	Access.discover(self)
	for bridge in buildings:
		if bridge.kind == "bridge" and bridge.stats.get("navigation_open") != usable_building(bridge):
			rebuild_navigation()
			_replan_paths()
			break
	var day := day_index()
	var start := (day * 7) % maxi(1, settlers.size())
	for i in range(settlers.size()):
		var s := settlers[(start + i) % settlers.size()]
		Needs.begin(self,s)
		if not needs_enabled: continue
		if s.needs_day != day:
			s.health_components.warmth = 1.0 if s.needs_day >= 0 and s.warmth_seconds >= Definitions.DAY_SECONDS * 0.5 - 0.000001 else 0.0
			s.warmth_seconds = 0
			s.needs_day = day
	for s in settlers:
		Priorities.update(self,s)

func assign_pickup(s: SettlerData, id: int, manual: bool = true) -> bool:
	apply_research()
	if id<0 or id>=ground_goods.size(): return false
	var pile := ground_goods[id]
	if pile.quantity<1 or not s.can_carry(pile.good): return false
	if s.carried_amount>0 and (s.carried_good!=pile.good or s.carried_amount>=s.carry_capacity(pile.good)): return false
	if not command_move(s,pile.cell,false): return false
	s.job="Pickup"
	s.workplace_id=-1
	s.resting_building_id=-1
	s.working=false
	s.task_progress=0
	s.loose_target=id
	s.need_task=""
	s.suspended_task={}
	s.eating=false
	s.manual_wait=manual
	s.hold_seconds=0
	s.work_tile=Vector2i(-1,-1)
	s.auto_task="" if manual else "haul"
	return true

func _loose_tick(s: SettlerData) -> void:
	if not s.path.is_empty(): return
	if s.job=="Pickup":
		if s.loose_target>=0 and s.loose_target<ground_goods.size():
			var pile := ground_goods[s.loose_target]
			if s.position.distance_to(Definitions.tile_center(pile.cell))>1.2:
				if command_move(s,pile.cell,false): return
			else:
				var amount := mini(int(pile.quantity),s.carry_capacity(pile.good)-s.carried_amount)
				if amount>0:
					s.carried_good=pile.good
					s.carried_amount+=amount
					pile.quantity-=amount
					for cache in caches:
						if DataSchema.vector2i_value(cache.location)==pile.cell:
							for entry in cache.contents:
								if entry.good==pile.good: entry.qty=pile.quantity
		s.loose_target=-1
		s.job="Idle" if s.manual_wait else "Haul"
		s.activity="Waiting for instructions" if s.manual_wait else "Taking goods to storage"
	if s.job=="Haul":
		var target := _delivery_target(s)
		var ordered_store := get_building(s.workplace_id)
		if usable_building(ordered_store) and ordered_store.kind=="storage": target={"mode":"storage","tile":ordered_store.entrance_tile(),"building":ordered_store.id}
		if target.get("mode")!="storage":
			s.job="Idle"
			s.workplace_id=-1
			s.auto_task=""
			return
		if s.position.distance_to(Definitions.tile_center(target.tile))<1.2:
			stock[s.carried_good]=DataSchema.number(stock.get(s.carried_good))+s.carried_amount
			if s.carried_good=="water":
				var store:=get_building(int(target.building))
				store.inventory_buffers.water=Water.stored(store)+s.carried_amount
			_empty_hands(s)
			s.job="Idle"
			s.workplace_id=-1
			s.auto_task=""
		elif not command_move(s,target.tile,false):
			s.job="Idle"
			s.workplace_id=-1
			s.auto_task=""

func assign_resource(s: SettlerData, id: int) -> bool:
	apply_research()
	if id < 0 or id >= resources.size() or int(resources[id].quantity) <= 0:
		return false
	var r: Dictionary = resources[id]
	var count:=0
	for person in settlers:
		if person!=s and (person.preferred_resource_id==id or person.resource_id==id or int(person.suspended_task.get("preferred",-1))==id): count+=1
	if count>=6: return false
	if not s.can_carry(r.good): return false
	# Validate before changing the old job, so rejected commands are non-destructive.
	var reachable: bool = false
	for target in Access.resource_tiles(r.cell):
		if walkable(target) and not navigation.get_id_path(Definitions.world_tile(s.position), target).is_empty():
			reachable = true
			break
	if not reachable: return false
	if not assign(s, r.good): return false
	s.preferred_resource_id = id
	if not s.need_task.is_empty(): s.suspended_task.preferred=id
	DebugLog.write("INFO", "resource_assigned", {"settler": s.id, "resource": id, "good": r.good}, elapsed)
	return true

func _delivery_target(s: SettlerData) -> Dictionary:
	var stores: Array[BuildingData] = []
	var tents: Array[BuildingData] = []
	for building in buildings:
		if not usable_building(building): continue
		if building.kind == "storage": stores.append(building)
		elif building.kind == "tent": tents.append(building)
	var nearer := func(a: BuildingData, b: BuildingData) -> bool:
		return s.position.distance_squared_to(a.world_position()) < s.position.distance_squared_to(b.world_position())
	stores.sort_custom(nearer)
	tents.sort_custom(nearer)
	var from := Definitions.world_tile(s.position)
	for building in stores:
		if walkable(from) and not navigation.get_id_path(from,building.entrance_tile()).is_empty(): return {"mode":"storage","tile":building.entrance_tile(),"building":building.id}
	for building in tents:
		if walkable(from) and not navigation.get_id_path(from,building.entrance_tile()).is_empty(): return {"mode":"drop","tile":building.entrance_tile(),"building":building.id}
	return {}

func drop_goods(good: String, amount: int, tile: Vector2i) -> void:
	if amount <= 0 or not (SettlerData.new().can_carry(good) or good in research.goods()): return
	for pile in ground_goods:
		if pile.good == good and pile.cell == tile:
			pile.quantity += amount
			return
	var pile := DataSchema.normalize("ground_good", {"id": ground_goods.size(), "good": good, "cell": [tile.x, tile.y], "quantity": amount})
	pile.cell = tile
	ground_goods.append(pile)

func _empty_hands(s: SettlerData) -> void:
	s.carried_amount = 0
	s.carried_good = "wood"
	s.returning = false
	s.resource_id = -1

func nearby_work_target(point: Vector3, radius: float = 2.0) -> Dictionary:
	for pile in ground_goods:
		if pile.quantity>0 and point.distance_to(Definitions.tile_center(pile.cell))<1.1:
			return {"kind":"ground_good","id":pile.id}
	var best: Dictionary = {}
	var best_distance: float = radius + 0.001
	var p := Vector2(point.x, point.z)
	for b in buildings:
		var rect := Rect2(Vector2(b.tile) * 2, Vector2(b.footprint()) * 2)
		var closest := p.clamp(rect.position, rect.end)
		var distance := p.distance_to(closest)
		if distance < best_distance:
			best_distance = distance
			best = {"kind": "building", "id": b.id}
	for r in resources:
		if int(r.quantity) <= 0: continue
		var center := Definitions.tile_center(r.cell)
		var rect := Rect2(Vector2(center.x - 1, center.z - 1), Vector2(2, 2))
		var distance := p.distance_to(p.clamp(rect.position, rect.end))
		if distance < best_distance:
			best_distance = distance
			best = {"kind": "resource", "id": r.id}
	return best

func advance(delta: float) -> void:
	# A fixed tick keeps daily tasks and production stable across speed/frame changes.
	var remaining := delta
	while remaining > 0.000001:
		if tick_remainder < 0.000001: _begin_tick()
		var step := minf(remaining, Definitions.TICK - tick_remainder)
		for deposit in resources:
			if deposit.renewable:
				deposit.quantity += deposit.regen_rate * step / Definitions.DAY_SECONDS
				if deposit.capacity>0: deposit.quantity=minf(deposit.quantity,deposit.capacity)
				deposit.depletion_state = "available" if deposit.quantity >= 1.0 else "depleted"
		Movement.advance(self,step)
		for s in settlers:
			Needs.advance(self,s,step)
			if s.working: s.work_animation_time+=step*s.working_speed
			if needs_enabled and is_warm(s):
				s.warmth_seconds += step
				if s.warmth_seconds >= Definitions.DAY_SECONDS * 0.5 - 0.000001: s.health_components.warmth = 1.0
		elapsed += step
		tick_remainder += step
		remaining -= step
		if tick_remainder >= Definitions.TICK - 0.000001:
			tick_remainder = 0
			_tick()

func _tick() -> void:
	for s in settlers:
		s.working = false
		if not s.need_task.is_empty():
			Needs.service(self,s)
			continue
		while not s.work_history.is_empty() and float(s.work_history[0][1]) < elapsed - 7 * Definitions.DAY_SECONDS:
			s.work_history.pop_front()
		if s.eating: continue
		if s.job in ["Pickup","Haul"]:
			_loose_tick(s)
			continue
		if s.job not in ["Idle", "Rest"]:
			s.record_work(elapsed - Definitions.TICK, elapsed)
		if s.workplace_id < 0:
			_gather_tick(s)
		elif s.path.is_empty():
			s.activity = "Resting at workplace"
	for b in buildings:
		var previous_status := b.status
		_production_tick(b)
		if b.status != previous_status:
			DebugLog.write("INFO", "building_status", {"building": b.id, "previous": previous_status, "status": b.status}, elapsed)
	if needs_enabled:
		_needs_tick()

func _gather_tick(s: SettlerData) -> void:
	if Access.hold(self,s): return
	if s.job in ["scrap","broken_glass"] and not s.basic_tool:
		Needs.interrupt(self,s,"tool")
		return
	if not s.path.is_empty():
		return
	if s.job == "Idle":
		s.activity = "Waiting for instructions" if s.manual_wait else ("Staying by the "+s.auto_task if s.auto_task in ["fire","tent"] else "Resting")
		return
	if s.job == "Rest":
		var shelter := get_building(s.resting_building_id)
		if at_building(s,shelter) and shelter.kind=="tent":
			Needs.interrupt(self,s,"sleep")
			return
		s.activity = "Resting at " + shelter.display_name if at_building(s, shelter) else "Shelter unavailable"
		return
	if not Definitions.RESOURCE_TYPES.has(s.job):
		return
	if not s.can_carry(s.job):
		s.activity = "Cannot carry " + s.job
		return
	if s.carried_amount > 0:
		var target := _delivery_target(s)
		if target.is_empty():
			drop_goods(s.carried_good, s.carried_amount, Definitions.world_tile(s.position))
			DebugLog.write("INFO", "goods_dropped", {"settler": s.id, "good": s.carried_good, "amount": s.carried_amount, "reason": "no storage or tent"}, elapsed)
			_empty_hands(s)
		elif s.position.distance_to(Definitions.tile_center(target.tile)) < 1.2:
			if target.mode == "storage":
				stock[s.carried_good] = DataSchema.number(stock.get(s.carried_good)) + s.carried_amount
				if s.carried_good=="water":
					var store:=get_building(int(target.building))
					store.inventory_buffers.water=Water.stored(store)+s.carried_amount
				DebugLog.write("INFO", "delivery", {"settler": s.id, "good": s.carried_good, "amount": s.carried_amount, "storage": target.building}, elapsed)
			else:
				drop_goods(s.carried_good, s.carried_amount, target.tile)
				DebugLog.write("INFO", "goods_dropped", {"settler": s.id, "good": s.carried_good, "amount": s.carried_amount, "tent": target.building}, elapsed)
			_empty_hands(s)
		else:
			s.activity = "Returning to storage" if target.mode == "storage" else "Returning to tent drop"
			if not command_move(s, target.tile, false):
				drop_goods(s.carried_good, s.carried_amount, Definitions.world_tile(s.position))
				_empty_hands(s)
				s.activity = "Dropped goods: destination unreachable"
			return
	if s.resource_id < 0 or int(resources[s.resource_id].quantity) <= 0 or s.work_tile==Vector2i(-1,-1) or s.position.distance_to(Definitions.tile_center(s.work_tile)) > 1.2:
		var options: Array[Dictionary] = []
		for r in resources:
			if r.good == s.job and int(r.quantity) > 0:
				options.append(r)
		options.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return s.position.distance_squared_to(Definitions.tile_center(a.cell)) < s.position.distance_squared_to(Definitions.tile_center(b.cell)))
		if s.preferred_resource_id >= 0:
			var preferred: Dictionary = resources[s.preferred_resource_id]
			if int(preferred.quantity) > 0 and preferred.good == s.job:
				options.erase(preferred)
				options.push_front(preferred)
			else:
				s.preferred_resource_id = -1
		for r in options:
			var count:=0
			for person in settlers:
				if person!=s and (person.resource_id==int(r.id) or person.preferred_resource_id==int(r.id)): count+=1
			if count>=6: continue
			var slot:=Access.available(self,s,Access.resource_tiles(r.cell))
			if slot!=Vector2i(-1,-1) and command_move(s,slot,false):
				s.work_tile=slot
				s.resource_id=int(r.id)
				return
		s.activity = "No reachable resource"
		return
	s.activity = "Gathering " + s.job
	s.working = true
	s.task_progress += Definitions.TICK * s.working_speed
	if s.task_progress >= Definitions.GATHER_CYCLE_SECONDS:
		var r: Dictionary = resources[s.resource_id]
		var amount: int = mini(s.carry_capacity(s.job), int(r.quantity))
		r.quantity = float(r.quantity) - amount
		research.record(s.job, amount)
		apply_research()
		r.depletion_state = "depleted" if r.quantity <= 0 else "available"
		s.carried_good = s.job
		s.carried_amount = amount
		s.task_progress = 0
		DebugLog.write("INFO", "resource_gathered", {"settler": s.id, "resource": r.id, "good": s.job, "amount": amount, "remaining": r.quantity}, elapsed)
		if int(r.quantity) == 0:
			rebuild_navigation()

func _production_tick(b: BuildingData) -> void:
	var recipe := Definitions.recipe_for(b.kind, b.current_recipe)
	if not recipe_unlocked(b.current_recipe):
		b.status="Requires research"
		return
	b.staff_assigned.clear()
	for person in settlers:
		if person.workplace_id == b.id: b.staff_assigned.append(person.id)
	if b.kind == "tent":
		b.status = "20 sleeping places" if b.enabled and b.condition > 0 and b.hp > 0 else "Unavailable"
		return
	if b.kind == "campfire":
		b.status = "Warming settlers · 5 m radius" if usable_building(b) else "Extinguished"
		return
	if b.kind == "storage":
		b.status = "Receiving carried goods" if usable_building(b) else "Unavailable"
		return
	if b.kind == "bridge":
		b.status = "River crossing open" if usable_building(b) else "River crossing closed"
		return
	if b.kind == "oven" and not research.unlocked("oven"):
		b.status = "Requires Oven research"
		return
	if not b.enabled or b.condition <= 0 or b.hp <= 0:
		b.status = "Disabled" if not b.enabled else "Needs repair"
		return
	if recipe.placeholder or recipe.duration <= 0 or recipe.produces.is_empty():
		b.status = "Unconfigured recipe"
		return
	if b.mode != "production":
		b.status = "Research mode pending"
		return
	# The current communal stock is G1. Future systems must opt in explicitly.
	if recipe.tooling_min_grade > 1 or not recipe.capital.is_empty() or recipe.energy > 0:
		b.status = "Requires tooling, capital or utilities"
		return
	var capabilities: Dictionary = Definitions.BUILDING_TYPES[b.kind].capabilities
	for requirement in recipe.requires:
		if DataSchema.number(capabilities.get(requirement.capability)) < requirement.min_level or not requirement.lining.is_empty():
			b.status = "Requires capability: " + requirement.capability
			return
	for need in recipe.labour:
		if need.role != "labourer" or need.min_skill > 0:
			b.status = "Requires skilled labour"
			return
	for emission in recipe.emits:
		if emission.must_be_captured:
			b.status = "Requires captured emission sink"
			return
	var inputs := {}
	var outputs := {}
	for entry in recipe.consumes + recipe.produces:
		if not Definitions.GOODS.has(entry.good) or entry.get("min_grade", entry.get("grade", 1)) > 1:
			b.status = "Unsupported good or grade"
			return
	var output_multiplier := 1.0
	for entry in recipe.consumes:
		if entry.optional: continue
		inputs[entry.good] = DataSchema.number(inputs.get(entry.good)) + entry.qty
	for entry in recipe.consumes:
		if not entry.optional: continue
		if DataSchema.number(stock.get(entry.good)) >= DataSchema.number(inputs.get(entry.good)) + entry.qty:
			inputs[entry.good] = DataSchema.number(inputs.get(entry.good)) + entry.qty
		else: output_multiplier *= entry.optional_penalty
	var run_counts := DataSchema.dictionary(b.stats.get("recipe_runs"))
	var completed: int = int(DataSchema.number(run_counts.get(recipe.id)))
	output_multiplier *= DataSchema.efficiency(recipe, completed)
	if recipe.remembered and recipe.learning_runs > 0:
		output_multiplier *= lerpf(clampf(recipe.remembered_yield, 0, 1), 1.0, clampf(float(completed) / recipe.learning_runs, 0, 1))
	for entry in recipe.produces: outputs[entry.good] = DataSchema.number(outputs.get(entry.good)) + entry.qty * output_multiplier
	var workers: int = 0
	var workforce := 0.0
	for s in settlers:
		if s.workplace_id == b.id and not s.eating and at_building(s, b):
			if recipe.id == "repair_tools" and DataSchema.number(s.skills.get("mechanical",s.skills.get("Mechanical")))<1: continue
			workers += 1
			workforce += s.working_speed
	if workers == 0:
		b.status = "Waiting for workers"
		return
	for good in inputs:
		if DataSchema.number(stock.get(good)) < inputs[good]:
			b.status = "Needs " + good
			return
	for s in settlers:
		if s.workplace_id == b.id and not s.eating and at_building(s, b):
			if recipe.id == "repair_tools" and DataSchema.number(s.skills.get("mechanical",s.skills.get("Mechanical")))<1: continue
			s.working = true
			s.activity = "Working at " + b.display_name
	b.progress += Definitions.TICK * workforce * clampf(b.condition, 0, 1)
	if b.kind == "kiln": research.record("kiln_seconds",int(Definitions.TICK))
	b.status = "Producing · %d worker%s" % [workers, "s" if workers > 1 else ""]
	if b.progress >= recipe.duration - 0.000001:
		b.progress -= recipe.duration
		for good in inputs:
			if good=="water": Water.consume_stock(self,inputs[good])
			else: stock[good] = DataSchema.number(stock.get(good)) - inputs[good]
		for good in outputs:
			if b.kind=="pump" and good=="water": drop_goods("water",int(outputs[good]),b.entrance_tile())
			else: stock[good] = DataSchema.number(stock.get(good)) + outputs[good]
			if good == "basic_tools": research.record("tools_produced",int(outputs[good]))
		b.batches += 1
		run_counts[recipe.id] = completed + 1
		b.stats.recipe_runs = run_counts
		if not recipe.emits.is_empty():
			var cell := get_cell(b.pollution_cell())
			for emission in recipe.emits:
				cell.pollution_fields[emission.field] = DataSchema.number(cell.pollution_fields.get(emission.field)) + emission.qty
			cells[b.pollution_cell()] = cell
		DebugLog.write("INFO", "production_batch", {"building": b.id, "kind": b.kind, "inputs": inputs, "outputs": outputs, "batches": b.batches}, elapsed)

func _needs_tick() -> void:
	for s in settlers:
		var observed_days := clampf(elapsed / Definitions.DAY_SECONDS, 1.0 / 24.0, 7.0)
		var daily_work := s.work_hours(elapsed) / observed_days
		var overwork := clampf((daily_work - 8) / 8, 0, 2)
		var happy_target := clampf(-6 + 8 * s.food_access + 3 * s.hot_water_access + 5 * s.entertainment_access - 5 * overwork, -10, 10)
		s.happiness = move_toward(s.happiness, happy_target, 2.0 * Definitions.TICK / Definitions.DAY_SECONDS)
		s.health = move_toward(s.health, s.health_target(), 2.0 * Definitions.TICK / Definitions.DAY_SECONDS)

func save_to(path: String) -> Error:
	var people: Array = []
	var structures: Array = []
	var deposits: Array = []
	var dropped: Array = []
	for s in settlers:
		people.append(s.to_dict())
	for b in buildings:
		b.staff_assigned.clear()
		for person in settlers:
			if person.workplace_id == b.id: b.staff_assigned.append(person.id)
		structures.append(b.to_dict())
	for r in resources:
		var record := r.duplicate(true)
		record.cell = [r.cell.x, r.cell.y]
		deposits.append(record)
	for pile in ground_goods:
		var record := pile.duplicate(true)
		record.cell = [pile.cell.x, pile.cell.y]
		dropped.append(record)
	var cell_records := []
	for tile in cells: cell_records.append(get_cell(tile))
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		DebugLog.write("ERROR", "save_failed", {"path": path, "error": FileAccess.get_open_error()}, elapsed)
		return FileAccess.get_open_error()
	file.store_string(JSON.stringify({"version": DataSchema.VERSION, "research_extracted": research.extracted, "settlers": people, "buildings": structures, "resources": deposits, "ground_goods": dropped, "cells": cell_records, "caches": caches, "events": events, "stock": stock, "elapsed": elapsed, "tick_remainder": tick_remainder, "next_id": next_id, "needs_enabled": needs_enabled}, "\t"))
	file.close()
	DebugLog.write("INFO", "save_completed", {"path": path}, elapsed)
	return OK

static func load_from(path: String) -> WorldState:
	if not FileAccess.file_exists(path):
		return null
	var decoded: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not decoded is Dictionary:
		return null
	var d: Dictionary = decoded
	if int(DataSchema.number(d.get("version"))) not in [1, 2, 3, 4, DataSchema.VERSION]:
		return null
	var state := WorldState.new()
	state.research.restore(d.get("research_extracted"))
	state.create_map()
	state.settlers.clear()
	state.buildings.clear()
	state.resources.clear()
	state.ground_goods.clear()
	state.caches.clear()
	for entry in DataSchema.array(d.get("settlers")):
		if not entry is Dictionary: continue
		var person := SettlerData.from_dict(entry)
		person.recovery_goods = state.research.goods()
		person.carried_amount = clampi(int(DataSchema.number(entry.get("amount"))), 0, person.carry_capacity(person.carried_good))
		state.settlers.append(person)
	for entry in DataSchema.array(d.get("buildings")):
		if not entry is Dictionary: continue
		entry = entry.duplicate(true)
		entry.schema_version = d.version
		var building := BuildingData.from_dict(entry)
		if state.navigation.region.encloses(Rect2i(building.tile, building.footprint())): state.buildings.append(building)
	for entry in DataSchema.array(d.get("resources")):
		if not entry is Dictionary: continue
		var source: Dictionary = entry.duplicate(true)
		if d.version == 1:
			source.good = entry.get("kind")
			source.cell = entry.get("tile")
			source.quantity = entry.get("amount")
		var deposit := DataSchema.normalize("deposit", source)
		if deposit.good == "hides": deposit.good = "wild_game"
		if int(d.version)<5 and deposit.good=="glass": deposit.good="broken_glass"
		deposit.cell = DataSchema.vector2i_value(deposit.cell)
		if not Definitions.RESOURCE_TYPES.has(deposit.good) or not state.navigation.region.has_point(deposit.cell): continue
		deposit.id = state.resources.size()
		deposit.regen_rate = Definitions.DEPOSIT_REGEN_PER_DAY.get(deposit.good, 0.0)
		if deposit.good=="fish":
			deposit.regen_rate=2.0 if deposit.site_type=="river" else 1.0
			deposit.capacity=300.0 if deposit.site_type=="river" else 200.0
		deposit.renewable = deposit.regen_rate > 0
		state.resources.append(deposit)
	for entry in DataSchema.array(d.get("ground_goods")):
		if not entry is Dictionary: continue
		var pile := DataSchema.normalize("ground_good", entry)
		pile.cell = DataSchema.vector2i_value(pile.cell)
		if (SettlerData.new().can_carry(pile.good) or pile.good in state.research.goods()) and pile.quantity >= 0 and state.navigation.region.has_point(pile.cell):
			pile.id = state.ground_goods.size()
			state.ground_goods.append(pile)
	for entry in DataSchema.array(d.get("cells")):
		var cell := DataSchema.normalize("cell", entry)
		state.cells[DataSchema.vector2i_value(cell.position)] = cell
	for entry in DataSchema.array(d.get("caches")):
		if entry is Dictionary: state.caches.append(DataSchema.normalize("cache", entry))
	for entry in DataSchema.array(d.get("events")):
		if entry is Dictionary: state.events.append(DataSchema.normalize("event", entry))
	for good in state.stock:
		state.stock[good] = maxf(0, DataSchema.number(DataSchema.dictionary(d.get("stock")).get(good)))
	var calendar_scale := 1.0
	if int(d.version) < 3: calendar_scale = Definitions.SECONDS_PER_HOUR / 60.0
	elif int(d.version) == 3: calendar_scale = 2.0 * Definitions.SECONDS_PER_HOUR
	state.elapsed = maxf(0, DataSchema.number(d.get("elapsed"))) * calendar_scale
	state.tick_remainder = clampf(DataSchema.number(d.get("tick_remainder")), 0, Definitions.TICK - 0.000001)
	state.next_id = maxi(1, int(DataSchema.number(d.get("next_id"), 1)))
	for person in state.settlers: state.next_id = maxi(state.next_id, person.id + 1)
	for building in state.buildings: state.next_id = maxi(state.next_id, building.id + 1)
	state.needs_enabled = d.get("needs_enabled") != false
	if int(d.version) < 4:
		state.tick_remainder = 0
		for s in state.settlers:
			s.warmth_seconds *= calendar_scale
			s.eating_until *= calendar_scale
			for interval in s.work_history:
				interval[0] *= calendar_scale
				interval[1] *= calendar_scale
		var old_durations := {"kiln": 20.0, "workshop": 30.0, "pump": 10.0, "boiler": 20.0}
		for building in state.buildings:
			if old_durations.has(building.kind): building.progress = building.progress / old_durations[building.kind] * Definitions.WORK_CYCLE_SECONDS
	if int(d.version)<5:
		state.stock.broken_glass+=state.stock.glass
		state.stock.glass=0
		if not state.settlers.is_empty(): state.settlers[0].skills.mechanical=1
		for person in state.settlers:
			if person.job=="glass": person.job="broken_glass"
		state.drop_goods("broken_tools",20,Vector2i(2,2))
		state.caches.append(DataSchema.normalize("cache",{"id":"northwest_tools","location":[2,2],"discovered":true,"contents":[{"good":"broken_tools","qty":20}]}))
	state.rebuild_navigation()
	if int(d.version)<6 and state.settlers.size()>1: state.settlers[1].skills.exploration=1
	for s in state.settlers:
		if s.inside_building>=0:
			s.need_task="sleep"
			s.eating=true
			s.activity="Sleeping"
			s.path.clear()
			continue
		if s.hold_seconds>0:
			if not s.hold_arrived: state.command_move(s,s.hold_target,false)
			continue
		s.eating = s.need_task=="sleep" and s.activity=="Sleeping"
		if not s.need_task.is_empty(): state.command_move(s,s.need_target,false)
		if s.preferred_resource_id >= state.resources.size(): s.preferred_resource_id = -1
		if s.workplace_id >= 0:
			var b := state.get_building(s.workplace_id)
			if b != null:
				var slot:=Access.available(state,s,b.work_tiles())
				if slot!=Vector2i(-1,-1):
					s.work_tile=slot
					state.command_move(s,slot,false)
		if s.resting_building_id >= 0:
			var shelter := state.get_building(s.resting_building_id)
			if shelter != null: state.command_move(s, shelter.entrance_tile(), false)
	DebugLog.write("INFO", "load_completed", {"path": path}, state.elapsed)
	return state
