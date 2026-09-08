class_name WorldState
extends RefCounted
## Pure simulation model: no camera, meshes or Control nodes.

var settlers: Array[SettlerData] = []
var buildings: Array[BuildingData] = []
var resources: Array[Dictionary] = []
var water_tiles: Dictionary = {}
var stock: Dictionary = {"wood": 12, "coal": 6, "scrap": 10, "glass": 0, "clay": 8, "berries": 50, "mushrooms": 0, "fish": 0, "hides": 0, "brick": 0, "parts": 0, "water": 20, "hot_water": 0}
var navigation := AStarGrid2D.new()
var elapsed: float = 0.0
var tick_remainder: float = 0.0
var next_id: int = 1
var needs_enabled: bool = true
var depot: Vector2i = Vector2i(49, 53)

func _init() -> void:
	navigation.region = Rect2i(0, 0, Definitions.MAP_SIZE, Definitions.MAP_SIZE)
	navigation.cell_size = Vector2.ONE * Definitions.TILE_SIZE
	navigation.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	navigation.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	navigation.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	navigation.update()

func create_map() -> void:
	for y in range(100):
		var river_x: int = 23 + roundi(sin(y * 0.075) * 5)
		for x in range(river_x, river_x + 4):
			water_tiles[Vector2i(x, y)] = true
	for y in range(58, 76):
		for x in range(64, 83):
			if Vector2(x - 73, y - 67).length() < 8:
				water_tiles[Vector2i(x, y)] = true
	var rng := RandomNumberGenerator.new()
	rng.seed = 24062026
	for index in range(90):
		var tile := Vector2i(rng.randi_range(31, 91), rng.randi_range(10, 89))
		if Rect2i(38, 37, 25, 22).has_point(tile) or water_tiles.has(tile):
			continue
		_add_resource("wood", tile, rng.randi_range(12, 25))
	for record in [["coal", 38, 29, 250], ["scrap", 65, 44, 180], ["glass", 62, 35, 120], ["clay", 34, 48, 300], ["berries", 41, 61, 80], ["berries", 58, 59, 80], ["mushrooms", 58, 30, 70], ["fish", 63, 67, 200], ["hides", 79, 40, 30]]:
		_add_resource(str(record[0]), Vector2i(record[1], record[2]), int(record[3]))
	rebuild_navigation()
	var names := ["Ada", "Rowan", "Mira", "Jonah", "Iris", "Finn", "Nadia", "Ash", "Leila", "Theo", "Ruth", "Eli", "Freya", "Omar", "Cora", "Leon", "Sana", "Hugo", "Mae", "Ezra"]
	for i in range(20):
		var settler := SettlerData.new()
		settler.id = next_id
		next_id += 1
		settler.display_name = names[i]
		settler.position = Definitions.tile_center(Vector2i(47 + i % 5, 48 + i / 5))
		settlers.append(settler)
	DebugLog.write("INFO", "world_created", {"settlers": settlers.size(), "resources": resources.size(), "seed": 24062026}, elapsed)

func _add_resource(kind: String, tile: Vector2i, amount: int) -> void:
	for r in resources:
		if r.tile == tile:
			return
	resources.append({"id": resources.size(), "kind": kind, "tile": tile, "amount": amount})

func rebuild_navigation() -> void:
	navigation.update()
	# update() does not clear points unless dirty; explicitly clear occupied cells.
	navigation.fill_solid_region(navigation.region, false)
	for tile in water_tiles:
		navigation.set_point_solid(tile, true)
	for r in resources:
		if int(r.amount) > 0:
			navigation.set_point_solid(r.tile, true)
	for building in buildings:
		navigation.fill_solid_region(Rect2i(building.tile, building.footprint()), true)

func walkable(tile: Vector2i) -> bool:
	return navigation.is_in_boundsv(tile) and not navigation.is_point_solid(tile)

func get_building(id: int) -> BuildingData:
	for b in buildings:
		if b.id == id:
			return b
	return null

func placement_error(kind: String, tile: Vector2i, rotation: int, ignore_id: int = -1) -> String:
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
			if water_tiles.has(cell):
				return "Build on dry land."
			for r in resources:
				if r.tile == cell and int(r.amount) > 0:
					return "Clear resources before building here."
	for b in buildings:
		if b.id != ignore_id:
			if rect.intersects(Rect2i(b.tile, b.footprint())) or rect.has_point(b.entrance_tile()):
				return "A building or its entrance occupies this space."
	for s in settlers:
		if rect.has_point(Definitions.world_tile(s.position)):
			return "A settler is standing in the footprint."
	var entrance := candidate.entrance_tile()
	if not navigation.is_in_boundsv(entrance) or water_tiles.has(entrance):
		return "The entrance needs a clear land tile."
	for r in resources:
		if r.tile == entrance and int(r.amount) > 0:
			return "A resource blocks the entrance."
	for b in buildings:
		if b.id != ignore_id and Rect2i(b.tile, b.footprint()).has_point(entrance):
			return "A building blocks the entrance."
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
		if s.workplace_id == b.id:
			command_move(s, b.entrance_tile(), false)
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
		s.job = "Idle"
		s.workplace_id = -1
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
	if not walkable(Definitions.world_tile(position)):
		return false
	s.position = Vector3(position.x, 0, position.z)
	s.path.clear()
	s.workplace_id = -1
	s.job = "Idle"
	s.returning = false
	s.activity = "Resting"
	s.preferred_resource_id = -1
	DebugLog.write("INFO", "settler_teleported", {"settler": s.id, "position": str(s.position)}, elapsed)
	return true

func assign(s: SettlerData, job: String, workplace_id: int = -1) -> bool:
	var b := get_building(workplace_id)
	if workplace_id >= 0:
		if b == null or int(Definitions.BUILDINGS[b.kind].workers) == 0:
			return false
		var count: int = 0
		for person in settlers:
			if person != s and person.workplace_id == workplace_id:
				count += 1
		if count >= int(Definitions.BUILDINGS[b.kind].workers):
			return false
		if not command_move(s, b.entrance_tile(), false):
			return false
	else:
		s.path.clear()
	s.job = job
	s.workplace_id = workplace_id
	s.resource_id = -1
	s.returning = false
	s.task_progress = 0
	s.preferred_resource_id = -1
	DebugLog.write("INFO", "job_assigned", {"settler": s.id, "job": job, "workplace": workplace_id}, elapsed)
	return true

func assign_resource(s: SettlerData, id: int) -> bool:
	if id < 0 or id >= resources.size() or int(resources[id].amount) <= 0:
		return false
	var r: Dictionary = resources[id]
	# Validate before changing the old job, so rejected commands are non-destructive.
	var reachable: bool = false
	for offset in [Vector2i.DOWN, Vector2i.RIGHT, Vector2i.UP, Vector2i.LEFT]:
		var target: Vector2i = r.tile + offset
		if walkable(target) and not navigation.get_id_path(Definitions.world_tile(s.position), target).is_empty():
			reachable = true
			break
	if not reachable: return false
	assign(s, r.kind)
	s.preferred_resource_id = id
	DebugLog.write("INFO", "resource_assigned", {"settler": s.id, "resource": id, "good": r.kind}, elapsed)
	return true

func nearby_work_target(point: Vector3, radius: float = 2.0) -> Dictionary:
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
		if int(r.amount) <= 0: continue
		var center := Definitions.tile_center(r.tile)
		var rect := Rect2(Vector2(center.x - 1, center.z - 1), Vector2(2, 2))
		var distance := p.distance_to(p.clamp(rect.position, rect.end))
		if distance < best_distance:
			best_distance = distance
			best = {"kind": "resource", "id": r.id}
	return best

func advance(delta: float) -> void:
	# Movement runs in small steps; the economy independently commits every 0.5s.
	var remaining := delta
	while remaining > 0.000001:
		var step := minf(remaining, Definitions.TICK - tick_remainder)
		for s in settlers:
			s.move_for(step)
		elapsed += step
		tick_remainder += step
		remaining -= step
		if tick_remainder >= Definitions.TICK - 0.000001:
			tick_remainder = 0
			_tick()

func _tick() -> void:
	for s in settlers:
		while not s.work_history.is_empty() and float(s.work_history[0][1]) < elapsed - 10080.0:
			s.work_history.pop_front()
		if s.job != "Idle":
			s.record_work(elapsed - Definitions.TICK, elapsed)
		if s.workplace_id < 0:
			_gather_tick(s)
	for b in buildings:
		var previous_status := b.status
		_production_tick(b)
		if b.status != previous_status:
			DebugLog.write("INFO", "building_status", {"building": b.id, "previous": previous_status, "status": b.status}, elapsed)
	if needs_enabled:
		_needs_tick()

func _gather_tick(s: SettlerData) -> void:
	if not s.path.is_empty():
		return
	if s.job == "Idle":
		s.activity = "Resting"
		return
	if not Definitions.RESOURCE_TYPES.has(s.job):
		return
	if s.carried_amount > 0:
		if s.position.distance_to(Definitions.tile_center(depot)) < 0.1:
			DebugLog.write("INFO", "delivery", {"settler": s.id, "good": s.carried_good, "amount": s.carried_amount}, elapsed)
			stock[s.carried_good] = int(stock.get(s.carried_good, 0)) + s.carried_amount
			s.carried_amount = 0
			s.returning = false
			s.resource_id = -1
		else:
			s.activity = "Returning to stockpile"
			if not command_move(s, depot, false):
				s.activity = "Stockpile unreachable"
			return
	if s.resource_id < 0 or int(resources[s.resource_id].amount) <= 0 or s.position.distance_to(Definitions.tile_center(resources[s.resource_id].tile)) > 2.1:
		var options: Array[Dictionary] = []
		for r in resources:
			if r.kind == s.job and int(r.amount) > 0:
				options.append(r)
		options.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return s.position.distance_squared_to(Definitions.tile_center(a.tile)) < s.position.distance_squared_to(Definitions.tile_center(b.tile)))
		if s.preferred_resource_id >= 0:
			var preferred: Dictionary = resources[s.preferred_resource_id]
			if int(preferred.amount) > 0 and preferred.kind == s.job:
				options.erase(preferred)
				options.push_front(preferred)
			else:
				s.preferred_resource_id = -1
		for r in options:
			for offset in [Vector2i.DOWN, Vector2i.RIGHT, Vector2i.UP, Vector2i.LEFT]:
				if command_move(s, r.tile + offset, false):
					s.resource_id = int(r.id)
					return
		s.activity = "No reachable resource"
		return
	s.activity = "Gathering " + s.job
	s.task_progress += Definitions.TICK
	if s.task_progress >= 6.0:
		var r: Dictionary = resources[s.resource_id]
		var amount: int = mini(3, int(r.amount))
		r.amount = int(r.amount) - amount
		s.carried_good = s.job
		s.carried_amount = amount
		s.task_progress = 0
		DebugLog.write("INFO", "resource_gathered", {"settler": s.id, "resource": r.id, "good": s.job, "amount": amount, "remaining": r.amount}, elapsed)
		if int(r.amount) == 0:
			rebuild_navigation()

func _production_tick(b: BuildingData) -> void:
	var definition: Dictionary = Definitions.BUILDINGS[b.kind]
	if b.kind == "tent":
		b.status = "20 sleeping places" if b.enabled and b.condition > 0 else "Unavailable"
		return
	if not b.enabled or b.condition <= 0:
		b.status = "Disabled" if not b.enabled else "Needs repair"
		return
	var workers: int = 0
	for s in settlers:
		if s.workplace_id == b.id and s.path.is_empty() and s.position.distance_to(Definitions.tile_center(b.entrance_tile())) < 0.2:
			workers += 1
			s.activity = "Working at " + b.display_name
	if workers == 0:
		b.status = "Waiting for workers"
		return
	for good in definition.inputs:
		if int(stock.get(good, 0)) < int(definition.inputs[good]):
			b.status = "Needs " + good
			return
	b.progress += Definitions.TICK * workers * b.condition / 100.0
	b.status = "Producing · %d worker%s" % [workers, "s" if workers > 1 else ""]
	if b.progress >= float(definition.seconds):
		b.progress -= float(definition.seconds)
		for good in definition.inputs:
			stock[good] -= int(definition.inputs[good])
		for good in definition.outputs:
			stock[good] = int(stock.get(good, 0)) + int(definition.outputs[good])
		b.batches += 1
		DebugLog.write("INFO", "production_batch", {"building": b.id, "kind": b.kind, "inputs": definition.inputs, "outputs": definition.outputs, "batches": b.batches}, elapsed)

func _needs_tick() -> void:
	# Consume actual stock each game hour, rotating service order for fairness.
	if roundi(elapsed * 2) % 120 == 0:
		var start: int = (int(elapsed / 60) * 7) % maxi(1, settlers.size())
		for i in range(settlers.size()):
			var s := settlers[(start + i) % settlers.size()]
			s.food_access = 0
			for good in ["berries", "mushrooms", "fish"]:
				if int(stock.get(good, 0)) > 0:
					stock[good] -= 1
					s.food_access = 1
					break
			s.hot_water_access = 0
			if int(stock.hot_water) > 0:
				stock.hot_water -= 1
				s.hot_water_access = 1
	for s in settlers:
		var observed_days: float = clampf(elapsed / 1440.0, 1.0 / 24.0, 7.0)
		var daily_work: float = s.work_hours(elapsed) / observed_days
		var overwork: float = clampf((daily_work - 8) / 8, 0, 2)
		var happy_target: float = clampf(-6 + 8 * s.food_access + 3 * s.hot_water_access + 5 * s.entertainment_access - 5 * overwork, -10, 10)
		var health_target: float = clampf(-8 + 15 * s.food_access + 2 * s.hot_water_access - 4 * overwork, -10, 10)
		s.happiness = move_toward(s.happiness, happy_target, 0.006 * Definitions.TICK)
		s.health = move_toward(s.health, health_target, 0.002 * Definitions.TICK)

func save_to(path: String) -> Error:
	var people: Array = []
	var structures: Array = []
	var deposits: Array = []
	for s in settlers:
		people.append(s.to_dict())
	for b in buildings:
		structures.append(b.to_dict())
	for r in resources:
		deposits.append({"id": r.id, "kind": r.kind, "tile": [r.tile.x, r.tile.y], "amount": r.amount})
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		DebugLog.write("ERROR", "save_failed", {"path": path, "error": FileAccess.get_open_error()}, elapsed)
		return FileAccess.get_open_error()
	file.store_string(JSON.stringify({"version": 1, "settlers": people, "buildings": structures, "resources": deposits, "stock": stock, "elapsed": elapsed, "tick_remainder": tick_remainder, "next_id": next_id, "needs_enabled": needs_enabled}, "\t"))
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
	if d.get("version", 0) != 1 or not d.has_all(["settlers", "buildings", "resources", "stock", "elapsed", "next_id"]):
		return null
	var state := WorldState.new()
	state.create_map()
	state.settlers.clear()
	state.buildings.clear()
	state.resources.clear()
	for entry in d.settlers:
		state.settlers.append(SettlerData.from_dict(entry))
	for entry in d.buildings:
		if not Definitions.BUILDINGS.has(str(entry.kind)):
			return null
		state.buildings.append(BuildingData.from_dict(entry))
	for entry in d.resources:
		state.resources.append({"id": int(entry.id), "kind": str(entry.kind), "tile": Vector2i(int(entry.tile[0]), int(entry.tile[1])), "amount": int(entry.amount)})
	for good in state.stock:
		state.stock[good] = maxi(0, int(d.stock.get(good, 0)))
	state.elapsed = float(d.elapsed)
	state.tick_remainder = clampf(float(d.get("tick_remainder", 0)), 0, Definitions.TICK - 0.000001)
	state.next_id = int(d.next_id)
	state.needs_enabled = bool(d.get("needs_enabled", true))
	state.rebuild_navigation()
	for s in state.settlers:
		if s.preferred_resource_id >= state.resources.size(): s.preferred_resource_id = -1
		if s.workplace_id >= 0:
			var b := state.get_building(s.workplace_id)
			if b != null:
				state.command_move(s, b.entrance_tile(), false)
	DebugLog.write("INFO", "load_completed", {"path": path}, state.elapsed)
	return state
