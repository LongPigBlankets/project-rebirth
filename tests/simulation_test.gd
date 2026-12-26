extends SceneTree

var failures: int = 0
var checks: int = 0

func expect(condition: bool, description: String) -> void:
	checks += 1
	if not condition:
		failures += 1
		push_error("FAIL: " + description)

func _init() -> void:
	_test_movement()
	_test_placement()
	_test_pathfinding()
	_test_economy()
	_test_gathering()
	_test_wellbeing()
	_test_persistence()
	_test_context_assignments()
	_test_logging()
	print("SIMULATION_TESTS: %d checks, %d failures" % [checks, failures])
	quit(1 if failures > 0 else 0)

# Test completed sites here. The construction suite covers costs and build time.
func empty_world() -> WorldState:
	var world := WorldState.new()
	world.needs_enabled = false
	return world

func _test_movement() -> void:
	var s := SettlerData.new()
	s.path = PackedVector3Array([Vector3(10, 0, 0)])
	s.move_for(10)
	expect(is_equal_approx(s.position.x, 0.6), "Unencumbered walks 0.6 metres in 10 seconds")
	s.position = Vector3.ZERO
	s.carried_amount = 1
	s.move_for(10)
	expect(is_equal_approx(s.position.x, 0.4), "Carrying walks 0.4 metres in 10 seconds")
	s.position = Vector3.ZERO
	s.carried_amount = 3
	s.move_for(10)
	expect(is_equal_approx(s.position.x, 0.4), "Every non-empty load uses carrying speed")
	s.position = Vector3.ZERO
	s.carried_amount = 0
	s.path = PackedVector3Array([Vector3(0.1, 0, 0), Vector3(0.1, 0, 0.1), Vector3(3, 0, 0.1)])
	s.move_for(5)
	expect(s.position.is_equal_approx(Vector3(0.2, 0, 0.1)), "Movement preserves distance budget through multiple waypoints")
	s.move_for(1000)
	expect(s.position.is_equal_approx(Vector3(3, 0, 0.1)) and s.path.is_empty(), "Movement stops at destination without overshoot")
	var coarse := empty_world()
	var fine := empty_world()
	var a := SettlerData.new()
	var b := SettlerData.new()
	a.path = PackedVector3Array([Vector3(20, 0, 0)])
	b.path = a.path.duplicate()
	coarse.settlers.append(a)
	fine.settlers.append(b)
	coarse.advance(60)
	for i in range(3600): fine.advance(1.0 / 60.0)
	expect(a.position.distance_to(b.position) < 0.0001, "Movement is independent of frame subdivision")
	expect(absf(fine.elapsed - 60.0) < 0.0001, "Simulation clock preserves elapsed time")

func _test_placement() -> void:
	var w := empty_world()
	var b := w.place_building("tent", Vector2i(10, 10), 0, true)
	expect(b != null, "Clear land accepts a building")
	expect(b.footprint() == Vector2i(6, 4), "Tent footprint matches definition")
	expect(b.world_position() == Vector3(26, 0, 24), "World position derives from anchor plus half footprint")
	expect(not w.placement_error("kiln", Vector2i(12, 12), 0, -1, true).is_empty(), "Overlapping building rejected")
	expect(not w.placement_error("tent", w.navigation.region.end-Vector2i.ONE, 0, -1, true).is_empty(), "Out of map placement rejected")
	expect(not w.placement_error("kiln", b.entrance_tile(), 0, -1, true).is_empty(), "Existing entrance cannot be obstructed")
	expect(not w.placement_error("kiln", Vector2i(48, 52), 0, -1, true).is_empty(), "Stockpile footprint protected")
	w.water_tiles[Vector2i(30, 30)] = true
	w.rebuild_navigation()
	expect(not w.placement_error("kiln", Vector2i(30, 30), 0, -1, true).is_empty(), "Water footprint rejected")
	expect(not w.placement_error("pump", Vector2i(70, 70), 0, -1, true).is_empty(), "Pump far from water rejected")
	expect(w.placement_error("pump", Vector2i(31, 31), 0, -1, true).is_empty(), "Pump beside water accepted")
	var s := SettlerData.new()
	s.position = Definitions.tile_center(Vector2i(40, 40))
	w.settlers.append(s)
	expect(not w.placement_error("kiln", Vector2i(40, 40), 0, -1, true).is_empty(), "Building cannot be placed over a settler")
	expect(w.relocate_building(b, Vector2i(10, 10), 1).is_empty(), "Building can rotate at existing anchor")
	expect(b.footprint() == Vector2i(4, 6), "Rotation swaps non-square footprint")
	expect(b.world_position() == Vector3(24, 0, 26), "Rotation updates derived world position")
	expect(w.walkable(Vector2i(15, 10)), "Relocation releases old occupied cells")
	expect(not w.walkable(Vector2i(10, 15)), "Relocation blocks newly occupied cells")

func _test_pathfinding() -> void:
	var w := empty_world()
	var s := SettlerData.new()
	s.position = Definitions.tile_center(Vector2i(5, 8))
	w.settlers.append(s)
	expect(w.command_move(s, Vector2i(18, 8)), "Move command accepts reachable tile")
	var b := w.place_building("workshop", Vector2i(10, 7), 0, true)
	expect(b != null, "Building can interrupt an existing route")
	for point in s.path:
		expect(not Rect2i(b.tile, b.footprint()).has_point(Definitions.world_tile(point)), "Replanned route avoids new footprint")
	w.advance(900)
	expect(s.position.distance_to(Definitions.tile_center(Vector2i(18, 8))) < 0.001, "Settler reaches target around obstruction")
	expect(not w.command_move(s, b.tile), "Move into building rejected")
	expect(not w.teleport(s, Vector3(-1, 0, 0)), "Debug teleport outside map rejected")
	expect(not w.teleport(s, b.world_position()), "Debug teleport into building rejected")
	expect(w.teleport(s, Vector3(85.2, 0, 85.8)), "Debug teleport accepts walkable continuous position")
	# A full-height barrier leaves no route; previous routes must not survive.
	var blocked := empty_world()
	var traveller := SettlerData.new()
	traveller.position = Definitions.tile_center(Vector2i(5, 5))
	blocked.settlers.append(traveller)
	blocked.command_move(traveller, Vector2i(15, 5))
	for y in range(blocked.navigation.region.position.y,blocked.navigation.region.end.y): blocked.water_tiles[Vector2i(10, y)] = true
	blocked.rebuild_navigation()
	blocked._replan_paths()
	expect(traveller.path.is_empty(), "Unreachable reroute clears stale walking path")

func _test_economy() -> void:
	var w := empty_world()
	var b := w.place_building("kiln", Vector2i(10, 10), 0, true)
	var worker := SettlerData.new()
	worker.position = Definitions.tile_center(b.work_tiles()[0])
	w.settlers.append(worker)
	expect(w.assign(worker, "Work", b.id), "Worker assigned to kiln")
	w.stock.clay = 48; b.inventory_buffers.heat = 4.
	w.advance(Definitions.RECIPES.kiln.duration)
	expect(int(w.stock.brick) == 12 and int(w.stock.clay) == 36 and b.inventory_buffers.heat == 3, "Production consumes correct inputs and yields output")
	b.enabled = false
	w.advance(Definitions.RECIPES.kiln.duration * 2)
	expect(int(w.stock.brick) == 12, "Disabled building stops producing")
	b.enabled = true
	b.condition = 0
	w.advance(Definitions.RECIPES.kiln.duration * 2)
	expect(int(w.stock.brick) == 12, "Zero-condition building stops producing")
	b.condition = 1
	w.stock.clay = 0
	w.advance(Definitions.RECIPES.kiln.duration * 2)
	expect(int(w.stock.brick) == 12 and b.status == "Needs clay G1", "Missing inputs halt output without negative stock")
	var second := SettlerData.new()
	second.position = worker.position
	w.settlers.append(second)
	var third := SettlerData.new()
	third.position = worker.position
	w.settlers.append(third)
	expect(w.assign(second, "Work", b.id), "Second worker fills kiln capacity")
	expect(not w.assign(third, "Work", b.id), "Staffing capacity enforced")

func _test_gathering() -> void:
	var w := empty_world()
	w.depot = Vector2i(10, 10)
	var storage := w.place_building("storage", Vector2i(5, 5), 0, true)
	expect(storage != null, "Storage can be placed for gathered deliveries")
	w._add_resource("wood", Vector2i(11, 12), 3)
	w.rebuild_navigation()
	var s := SettlerData.new()
	s.position = Definitions.tile_center(w.depot)
	w.settlers.append(s)
	w.assign(s, "wood")
	# Two trips for three units at two per hand load.
	w.advance(2 * Definitions.GATHER_CYCLE_SECONDS + 1500)
	expect(int(w.stock.wood) == 15, "Gatherer physically returns exactly 3 wood to Storage")
	expect(int(w.resources[0].quantity) == 0, "Gathering depletes deposit")
	expect(w.walkable(Vector2i(11, 12)), "Depleted deposit releases tile")
	expect(s.carried_amount == 0, "Delivery empties carried inventory")

func _test_wellbeing() -> void:
	var s := SettlerData.new()
	s.record_work(0, 2 * Definitions.SECONDS_PER_HOUR)
	s.record_work(2 * Definitions.SECONDS_PER_HOUR, 3 * Definitions.SECONDS_PER_HOUR)
	expect(s.work_history.size() == 1, "Adjacent work intervals merge")
	expect(is_equal_approx(s.work_hours(3 * Definitions.SECONDS_PER_HOUR), 3), "Work time converts into game hours")
	expect(is_equal_approx(s.work_hours(7 * Definitions.DAY_SECONDS + Definitions.SECONDS_PER_HOUR), 2), "Rolling week clips partial oldest interval")
	expect(is_zero_approx(s.work_hours(8 * Definitions.DAY_SECONDS)), "Work older than a week expires")
	var w := empty_world()
	w.needs_enabled = true
	w.stock.berries = 1
	w.stock.hot_water = 1
	w.settlers.append(s)
	w.advance(Definitions.TICK)
	s.position=Definitions.tile_center(w.depot)
	s.food_seconds=0
	w.advance(Definitions.TICK)
	expect(w.stock.berries == 0 and w.stock.hot_water == 1, "A depleted meter consumes food without consuming unrelated stock")
	expect(s.eating and s.food_seconds==0,"Food restoration waits until mealtime ends")
	w.advance(s.eating_until-w.elapsed)
	expect(s.food_access == 1 and not s.starving, "A meal updates food access")
	w.advance(Definitions.DAY_SECONDS)
	expect(s.food_access == 0 and s.starving, "Missing next day's meal causes starvation")
	expect(s.happiness >= -10 and s.happiness <= 10 and s.health >= -10 and s.health <= 10, "Wellbeing remains within requested range")

func _test_persistence() -> void:
	var w := WorldState.new()
	w.create_map()
	w.needs_enabled = false
	expect(w.settlers.size() == 20, "New game has exactly 20 settlers")
	var b := w.place_building("workshop", Vector2i(53, 40), 1, true)
	expect(b != null, "Persistence fixture places workshop")
	var s := w.settlers[0]
	s.display_name = "Test founder"
	s.happiness = -4.5
	s.health = 2.3
	s.carried_amount = 2
	s.carried_good = "water"
	w.assign(s, "Work", b.id)
	w.advance(1.5)
	b.condition = 0.62
	b.enabled = false
	DirAccess.make_dir_recursive_absolute("res://test-results")
	var path := "res://test-results/roundtrip.json"
	expect(w.save_to(path) == OK, "Save succeeds")
	var loaded := WorldState.load_from(path)
	expect(loaded != null, "Saved settlement loads")
	if loaded != null:
		expect(loaded.settlers[0].display_name == "Test founder", "Name persists")
		expect(loaded.settlers[0].position.is_equal_approx(s.position), "Continuous position persists")
		expect(loaded.settlers[0].carried_amount == 2 and loaded.settlers[0].walking_speed() == 0.04, "Allowed carried inventory and game-second speed persist")
		expect(loaded.settlers[0].workplace_id == b.id, "Workplace assignment persists")
		var restored := loaded.get_building(b.id)
		expect(restored.quarter_turns == 1 and restored.condition == 0.62 and not restored.enabled, "Building edits persist")
		expect(loaded.stock == w.stock, "Inventory survives roundtrip")
		expect(is_equal_approx(loaded.elapsed, w.elapsed), "Simulation time persists")
		expect(loaded.next_id == w.next_id, "ID allocator persists")
	expect(WorldState.load_from("res://test-results/missing.json") == null, "Missing save is handled")

func _test_context_assignments() -> void:
	var w := empty_world()
	w.depot = Vector2i(10, 10)
	w._add_resource("wood", Vector2i(11, 12), 12)
	w._add_resource("wood", Vector2i(14, 12), 12)
	w.rebuild_navigation()
	var s := SettlerData.new()
	s.position = Definitions.tile_center(w.depot)
	w.settlers.append(s)
	expect(w.assign_resource(s, 1), "Explicit deposit assignment succeeds")
	w.advance(Definitions.TICK)
	expect(s.resource_id == 1, "Explicit assignment overrides a nearer resource")
	w.advance(Definitions.GATHER_CYCLE_SECONDS + 600)
	expect(int(w.resources[0].quantity) == 12 and int(w.resources[1].quantity) < 12, "Gatherer returns to assigned resource after delivery")
	var legacy := s.to_dict()
	legacy.erase("preferred_resource_id")
	expect(SettlerData.from_dict(legacy).preferred_resource_id == -1, "Old saves default to automatic resource choice")
	expect(SettlerData.from_dict(s.to_dict()).preferred_resource_id == 1, "Preferred deposit persists in new saves")
	expect(not w.assign_resource(s, 999), "Invalid deposit assignment rejected")
	var target := w.nearby_work_target(Definitions.tile_center(Vector2i(11, 12)) + Vector3(2.5, 0, 0))
	expect(target.get("kind", "") == "resource", "Near-resource ground click finds a work target")
	expect(w.nearby_work_target(Vector3(190, 0, 190)).is_empty(), "Empty ground leaves move command available")
	var b := w.place_building("kiln", Vector2i(20, 20), 0, true)
	target = w.nearby_work_target(Definitions.tile_center(b.work_tiles()[0]))
	expect(target.get("kind", "") == "building" and target.id == b.id, "Building entrance resolves to workplace")
	for tile in w.Access.resource_tiles(w.resources[0].cell):
		w.water_tiles[tile] = true
	w.rebuild_navigation()
	expect(not w.assign_resource(s, 0) and s.preferred_resource_id == 1, "Unreachable assignment preserves previous job")

func _test_logging() -> void:
	expect(DebugLog.start("res://test-results/logs") == OK, "Structured logger starts")
	var log_path := DebugLog.path
	var w := empty_world()
	var b := w.place_building("kiln", Vector2i(10, 10), 0, true)
	var s := SettlerData.new()
	s.position = Definitions.tile_center(b.work_tiles()[0])
	w.settlers.append(s)
	w.assign(s, "Work", b.id)
	w.stock.clay = 12; b.inventory_buffers.heat = 1.
	w.advance(Definitions.WORK_CYCLE_SECONDS)
	DebugLog.sink._log_error("fixture", "fixture.gd", 42, "diagnostic fixture", "test capture", false, 0, [])
	DebugLog.flush_engine_errors()
	var text := FileAccess.get_file_as_string(log_path)
	expect(text.contains("building_placed") and text.contains("job_assigned") and text.contains("production_batch"), "Commands and economy events are flushed before close")
	expect(text.contains("engine_error") and text.contains("fixture.gd"), "Engine error capture includes source context")
	for line in text.strip_edges().split("\n"):
		var entry: Variant = JSON.parse_string(line)
		expect(entry is Dictionary and entry.has_all(["sequence", "time", "sim_seconds", "event", "details", "level"]), "Each log line is structured JSON with time and context")
	for index in range(180): DebugLog.write("DEBUG", "bounded_history", {"index": index})
	expect(DebugLog.recent.size() == DebugLog.MAX_RECENT, "In-game log history remains bounded")
	DebugLog.close()
	expect(FileAccess.get_file_as_string(log_path).contains("session_closed"), "Session close is flushed")
	expect(int(w.stock.brick) == 12, "Logging leaves production quantities unchanged")
