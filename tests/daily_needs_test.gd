extends SceneTree

var checks := 0
var failures := 0

func expect(value: bool, description: String) -> void:
	checks += 1
	if not value:
		failures += 1
		push_error("DAILY NEEDS FAIL: " + description)

func _init() -> void:
	DirAccess.make_dir_recursive_absolute("res://test-results")
	DebugLog.start("res://test-results/needs-logs")
	_test_clock()
	_test_regeneration()
	_test_meals()
	_test_work()
	_test_carrying()
	_test_warmth()
	_test_persistence()
	expect(DebugLog.sink.pending.is_empty(), "No engine errors in needs tests")
	DebugLog.close()
	print("DAILY_NEEDS_TESTS: %d checks, %d failures" % [checks, failures])
	quit(1 if failures > 0 else 0)

func person(world: WorldState, position := Vector3(21, 0, 21)) -> SettlerData:
	var settler := SettlerData.new()
	settler.id = world.settlers.size() + 1
	settler.position = position
	world.settlers.append(settler)
	return settler

func _test_clock() -> void:
	var world := WorldState.new()
	world.advance_real_seconds(6, 1)
	expect(is_equal_approx(world.hour_of_day(), 1), "1x advances one hour per six seconds")
	world = WorldState.new()
	world.advance_real_seconds(1.2, 5)
	expect(is_equal_approx(world.hour_of_day(), 1), "5x advances an hour in 1.2 seconds")
	world.advance_real_seconds(27.6, 100)
	expect(world.day_index() == 1 and absf(world.hour_of_day()) < 0.0001, "Speed caps at 5x; a day takes 28.8 seconds")
	expect(Definitions.SPEED_LEVELS == [1.0, 2.0, 5.0] and Definitions.DEFAULT_SPEED == 1.0 and Definitions.MAX_SPEED == 5.0, "Speed levels are 1x, 2x and 5x with 1x the default")
	world = WorldState.new()
	world.advance_real_seconds(72, 2)
	expect(world.day_index() == 1, "2x completes a day in 72 seconds")
	world.advance_real_seconds(10, 0)
	expect(world.day_index() == 1, "Pause freezes the clock")
	var coarse := WorldState.new()
	var fine := WorldState.new()
	person(coarse)
	person(fine)
	coarse.advance_real_seconds(28.8, 5)
	for i in range(120): fine.advance_real_seconds(28.8 / 120, 5)
	expect(coarse.day_index() == fine.day_index() and coarse.stock.berries == fine.stock.berries, "Frame subdivision preserves clock and daily food")
	expect(is_equal_approx(coarse.settlers[0].health, fine.settlers[0].health), "Health progression is independent of frame subdivision")
	var walker := SettlerData.new()
	walker.path = PackedVector3Array([Vector3(5000, 0, 0)])
	world = WorldState.new()
	world.needs_enabled = false
	world.settlers.append(walker)
	world.advance_real_seconds(0.6, 1)
	expect(is_equal_approx(walker.position.x, 21.6), "0.06 metres per game-second covers 21.6 m in six game minutes")
	walker.position = Vector3.ZERO
	walker.animation_distance = 0
	world.elapsed = 0
	world.tick_remainder = 0
	world.advance_real_seconds(0.6, 2)
	expect(is_equal_approx(walker.position.x, 43.2), "Movement distance scales with the selected game speed")

func _test_regeneration() -> void:
	var world := WorldState.new()
	var goods := ["fish", "meat", "berries", "mushrooms", "wood", "coal", "scrap", "glass", "clay"]
	var rates := [1.0, 0.5, 2.0, 3.0, 0.0, 0.0, 0.0, 0.0, 0.0]
	for i in range(goods.size()): world._add_resource(goods[i], Vector2i(10 + i, 10), 10)
	world.advance(Definitions.DAY_SECONDS)
	for i in range(goods.size()): expect(is_equal_approx(world.resources[i].quantity, 10+rates[i]), goods[i] + " replenishes while not exhausted at the requested daily rate")
	world.save_to("res://test-results/regeneration.json")
	world = WorldState.load_from("res://test-results/regeneration.json")
	world.advance(Definitions.DAY_SECONDS)
	expect(is_equal_approx(world.resources[1].quantity, 11.0), "Half-unit daily wildlife growth survives save/reload")

func _test_meals() -> void:
	var world:=WorldState.new()
	world.stock.berries=2
	var s:=person(world,Definitions.tile_center(world.depot))
	s.manual_wait=true
	world.advance(Definitions.TICK)
	expect(world.stock.berries==2,"A full meter does not consume a meal at midnight")
	s.food_seconds=0
	world.advance(Definitions.TICK)
	expect(world.stock.berries==1 and s.eating and s.eating_until==3600,"00:02 arrival starts a 58 minute meal")
	world.advance(3540-world.elapsed)
	expect(s.food_seconds==0 and s.eating,"No early credit before the deadline")
	world.advance(60)
	expect(s.food_seconds==86400 and not s.starving and not s.eating,"Meal restores the daily allowance on completion")
	world.advance(3600)
	expect(world.stock.berries==1 and s.food_seconds==82800,"Two half hours drain one hour of food")
	s.food_seconds=0
	world.advance(3600)
	expect(world.stock.berries==0 and s.food_seconds==86400,"Next depleted meter consumes one meal")
	s.food_seconds=0
	world.advance(Definitions.TICK)
	expect(s.starving and s.health_components.food==0,"Missing meal causes starvation")
	expect(is_equal_approx(s.walking_speed(),0.03),"Starvation halves empty movement")
	s.carried_amount=1
	expect(is_equal_approx(s.walking_speed(),0.02),"Starvation halves loaded movement")
	world.stock.fish=1
	world.advance(3600-Definitions.TICK)
	expect(not s.starving and world.stock.fish==0,"Finishing new food clears starvation")
	var tags:Array=Definitions.GOODS.moving_parts.tags
	Definitions.GOODS.moving_parts.tags=["food"]
	world.stock.moving_parts=1
	s.food_seconds=0
	world.advance(3600)
	expect(world.stock.moving_parts==0 and s.food_seconds==86400,"Any food-tagged good satisfies a meal")
	Definitions.GOODS.moving_parts.tags=tags
	var second:=person(world,s.position+Vector3(1.1,0,0))
	second.food_seconds=0
	s.food_seconds=0
	world.stock.berries=1
	world.advance(3600)
	expect(world.stock.berries==0 and s.starving!=second.starving,"Two settlers cannot consume the same final food")

func _test_work() -> void:
	var world := WorldState.new()
	world.needs_enabled = false
	var b := world.place_building("kiln", Vector2i(10, 10), 0, true)
	var s := person(world, Definitions.tile_center(b.work_tiles()[0]))
	world.assign(s, "Work", b.id)
	world.stock.clay = 24
	b.inventory_buffers.heat = 2.
	s.starving = true
	expect(s.working_speed == 0.5, "Starvation halves baseline work speed")
	world.advance(Definitions.RECIPES.kiln.duration)
	expect(world.stock.brick == 0 and is_equal_approx(b.progress, Definitions.RECIPES.kiln.duration * 0.5), "A starving worker produces at half rate")
	expect(s.working and s.work_animation_time > 0, "Actual production drives the working animation state")
	world.advance(Definitions.RECIPES.kiln.duration)
	expect(world.stock.brick == 12, "A starving worker takes twice as long for a batch")
	world = WorldState.new()
	world.needs_enabled = false
	b = world.place_building("kiln", Vector2i(10, 10), 0, true)
	s = person(world, Definitions.tile_center(b.work_tiles()[0]))
	world.assign(s, "Work", b.id)
	world.stock.clay = 24
	b.inventory_buffers.heat = 2.
	world.advance_real_seconds(6, 1)
	expect(world.stock.brick == 12 and b.batches == 1, "A game hour of baseline work completes exactly one recipe cycle")
	s.health = -10
	var poor_health_speed := s.working_speed
	s.health = 10
	expect(s.working_speed > poor_health_speed and poor_health_speed > 0, "Work speed responds to health and stays positive")
	world = WorldState.new()
	world.needs_enabled = false
	world._add_resource("wood", Vector2i(11, 10), 30)
	s = person(world)
	s.job = "wood"
	s.resource_id = 0
	s.work_tile=world.Access.resource_tiles(Vector2i(11,10))[0]
	s.position=Definitions.tile_center(s.work_tile)
	s.starving = true
	world.advance(Definitions.GATHER_CYCLE_SECONDS)
	expect(s.carried_amount == 0 and is_equal_approx(s.task_progress, Definitions.GATHER_CYCLE_SECONDS * 0.5), "Gathering also respects half work speed")
	expect(s.working, "Actual gathering uses the working pose")
	s.health_components = {"food": 1.0, "warmth": 1.0, "water": 1.0, "sleep": 1.0, "pollution": 1.0, "disease": 1.0}
	var healthy_target := s.health_target()
	for field in s.health_components:
		s.health_components[field] = 0.0
		expect(s.health_target() < healthy_target, field + " contributes to overall health")
		s.health_components[field] = 1.0

func _test_carrying() -> void:
	var s := SettlerData.new()
	expect(s.carry_capacity("wood") == 2 and s.carry_capacity("water") == 2, "Wood and water capacity is two")
	expect(s.carry_capacity("berries") == 2 and s.carry_capacity("fish") == 2, "Every food-tagged good has capacity two")
	expect(s.carry_capacity("coal") == 0 and s.carry_capacity("heat") == 0 and s.carry_capacity("moving_parts") == 2, "Moving parts are packaged haulable goods")
	var invalid := SettlerData.from_dict({"good": "heat", "amount": 3})
	expect(invalid.carried_amount == 0, "Unsupported carried goods are removed at the load boundary")
	var clamped := SettlerData.from_dict({"good": "water", "amount": 99})
	expect(clamped.carried_amount == 2, "Loaded carrying amount clamps to capacity")
	var world := WorldState.new()
	world.needs_enabled = false
	world._add_resource("coal", Vector2i(11, 10), 10)
	s = person(world)
	expect(not world.assign_resource(s, 0), "An unsupported deposit cannot be assigned")
	world = WorldState.new()
	world.needs_enabled = false
	var tent := world.place_building("tent", Vector2i(20, 20), 0, true)
	world._add_resource("wood", Vector2i(26, 22), 2)
	world.rebuild_navigation()
	s = person(world, Definitions.tile_center(Vector2i(26, 23)))
	expect(world.assign_resource(s, 0), "Wood gathering can be assigned")
	world.advance(Definitions.GATHER_CYCLE_SECONDS + 600)
	expect(s.carried_amount == 0 and world.ground_goods.size() == 2, "Felling a tree leaves waste and drops the full hand load")
	expect(world.ground_goods.any(func(p): return p.good=="forestry_waste" and p.quantity==5), "Felling leaves five forestry waste")
	expect(world.ground_goods.any(func(p): return p.good=="wood" and p.quantity==2 and p.cell==tent.entrance_tile()), "Dropped wood is placed next to the tent")
	expect(world.stock.wood == 12, "Tent-side drops do not enter communal stock")
	world = WorldState.new()
	world.needs_enabled = false
	var storage := world.place_building("storage", Vector2i(20, 20), 0, true)
	world._add_resource("berries", Vector2i(25, 22), 2)
	world.rebuild_navigation()
	s = person(world, Definitions.tile_center(Vector2i(25, 23)))
	expect(storage != null and world.assign_resource(s, 0), "Food gathering can target a storage building")
	world.advance(Definitions.GATHER_CYCLE_SECONDS + 600)
	expect(world.stock.berries == 52 and world.ground_goods.is_empty(), "A full food load enters storage")
	expect(s.carried_amount == 0 and world.resources[0].quantity==0 and world.resources[0].exhausted, "Gatherer returns with two units; exhausted deposits stop replenishing")
	var hunt:=WorldState.new()
	hunt.needs_enabled=false
	hunt._add_resource("meat",Vector2i(25,22),2)
	hunt.rebuild_navigation()
	var hunter:=person(hunt,Definitions.tile_center(Vector2i(25,23)))
	expect(hunt.assign_resource(hunter,0) and hunt.Skills.gathering_domain(hunter.job)=="hunting","Wild game trains Hunting")
	hunt.advance(Definitions.GATHER_CYCLE_SECONDS+600)
	expect(hunt.ground_goods.any(func(p): return p.good=="meat" and p.quantity==2),"Hunting yields Meat directly")
	expect(hunt.ground_goods.any(func(p): return p.good=="hides" and p.quantity==2),"Hides stay at the kill site")
	world.drop_goods("water", 3, Vector2i(10, 10))
	expect(world.ground_goods[0].good == "water", "Water can form a ground pile")
	world.drop_goods("heat", 3, Vector2i(10, 10))
	expect(world.ground_goods.size() == 1, "Unsupported goods cannot form carried drop piles")

func _test_warmth() -> void:
	var world := WorldState.new()
	var fire := world.place_building("campfire", Vector2i(10, 10), 0, true)
	expect(fire != null and Definitions.worker_slots("campfire") == 0, "Campfire is placeable without production worker slots")
	var s := person(world, fire.world_position() + Vector3(5, 0, 0))
	s.job = "Hold" # Remain stationary, without automatic rest-seeking.
	s.food_seconds=1000000
	s.water_seconds=1000000
	s.sleep_seconds=1000000
	expect(world.is_warm(s), "Campfire includes exactly five metres")
	s.position.x += 0.01
	expect(not world.is_warm(s), "Campfire excludes positions beyond five metres")
	s.position.x -= 0.01
	fire.enabled = false
	expect(not world.is_warm(s), "Disabled campfire does not provide warmth")
	fire.enabled = true
	fire.hp = 0
	expect(not world.is_warm(s), "Destroyed campfire does not provide warmth")
	fire.hp = 100
	world.advance(Definitions.DAY_SECONDS * 0.5 - Definitions.TICK)
	expect(s.health_components.warmth == 0, "Less than half a day of protection is insufficient")
	world.advance(Definitions.TICK)
	expect(s.health_components.warmth == 1 and is_equal_approx(s.warmth_seconds, Definitions.DAY_SECONDS * 0.5), "Exactly half a day provides warmth")
	s.position += Vector3(10, 0, 0)
	world.advance(Definitions.DAY_SECONDS * 0.5 + Definitions.TICK)
	expect(s.health_components.warmth == 1 and s.warmth_seconds < Definitions.TICK * 2, "Completed warmth carries into the next day while its counter resets")
	world.advance(Definitions.DAY_SECONDS)
	expect(s.health_components.warmth == 0, "A full day without protection loses warmth")
	var tent := world.place_building("tent", Vector2i(30, 30), 0, true)
	s.position = Definitions.tile_center(tent.entrance_tile())
	s.job = "Idle"
	expect(not world.is_warm(s), "Standing beside a tent does not count as being indoors")
	expect(world.assign_rest(s, tent), "A settler can be assigned to rest in a tent")
	s.path.clear()
	expect(world.is_warm(s), "Resting at the reached tent counts as indoors")
	s.path.append(s.position + Vector3(2, 0, 0))
	expect(not world.is_warm(s), "Travelling to a building is not indoor time")
	s.path.clear()
	var kiln := world.place_building("kiln", Vector2i(40, 40), 0, true)
	s.position = Definitions.tile_center(kiln.work_tiles()[0])
	world.assign(s, "Work", kiln.id)
	s.path.clear()
	expect(world.is_warm(s), "Reached workplace counts as working or resting indoors")
	kiln.enabled = false
	expect(not world.is_warm(s), "Unavailable workplace does not provide indoor warmth")
	s.job = "Idle"
	s.workplace_id = -1
	s.resting_building_id = -1
	s.position = Definitions.tile_center(tent.entrance_tile())
	s.last_eaten_day = world.day_index()
	s.eating_until = 0
	world.elapsed = floorf(world.elapsed / 86400.0) * 86400.0 + 12 * Definitions.SECONDS_PER_HOUR
	world.advance(Definitions.TICK)
	expect(s.job == "Idle" and s.auto_task in ["fire","tent"], "Idle settlers automatically choose warmth or tent priority")
	world = WorldState.new()
	fire = world.place_building("campfire", Vector2i(10, 10), 0, true)
	tent = world.place_building("tent", Vector2i(30, 30), 0, true)
	s = person(world, fire.world_position() + Vector3(5, 0, 0))
	s.job = "Hold"
	s.water_seconds=1000000
	world.elapsed = 6 * Definitions.SECONDS_PER_HOUR
	world.advance(6 * Definitions.SECONDS_PER_HOUR)
	s.position = Definitions.tile_center(tent.entrance_tile())
	world.assign_rest(s, tent)
	s.path.clear()
	world.advance(6 * Definitions.SECONDS_PER_HOUR)
	expect(is_equal_approx(s.warmth_seconds, 12 * Definitions.SECONDS_PER_HOUR) and s.health_components.warmth == 1, "Campfire and indoor time combine toward the same daily threshold")

func _test_persistence() -> void:
	var world := WorldState.new()
	var s := person(world)
	world.advance(Definitions.TICK)
	s.warmth_seconds = 3.5 * Definitions.SECONDS_PER_HOUR
	s.health_components.disease = 0.4
	world.drop_goods("water", 3, Vector2i(12, 13))
	expect(world.save_to("res://test-results/daily-needs.json") == OK, "Daily state saves")
	var restored := WorldState.load_from("res://test-results/daily-needs.json")
	expect(restored != null, "Daily state loads")
	if restored == null: return
	var saved := restored.settlers[0]
	expect(saved.food_seconds==s.food_seconds and saved.warmth_seconds == 3.5 * Definitions.SECONDS_PER_HOUR, "Food timer and warmth accumulation survive reload")
	expect(saved.health_components.disease == 0.4, "All health components persist")
	expect(restored.ground_goods.size() == 1 and restored.ground_goods[0].good == "water" and restored.ground_goods[0].cell == Vector2i(12, 13), "Ground goods persist")
	expect(restored.get_cell(Vector2i(12, 13)).ground_goods == [0], "Cell lookup derives its ground piles")
	var food_before: float = restored.stock.berries
	restored.advance(Definitions.EAT_DURATION + Definitions.TICK)
	expect(restored.stock.berries == food_before and not saved.eating, "Reload cannot duplicate the daily meal")
	var legacy := {"version": 2, "elapsed": 1500, "settlers": [{"work_history": [[1440, 1500]]}]}
	var file := FileAccess.open("res://test-results/legacy-clock.json", FileAccess.WRITE)
	file.store_string(JSON.stringify(legacy))
	file.close()
	var migrated := WorldState.load_from("res://test-results/legacy-clock.json")
	expect(migrated.day_index() == 1 and is_equal_approx(migrated.hour_of_day(), 1), "Old saves retain their calendar day and hour")
	expect(is_equal_approx(migrated.settlers[0].work_hours(migrated.elapsed), 1), "Old work history migrates to the new calendar")
	var compressed := {"version": 3, "elapsed": 12, "settlers": [{"warmth_seconds": 6, "eating_until": 0.25, "work_history": [[0, 0.5]]}], "buildings": [{"id": 1, "kind": "kiln", "tile": [10, 10], "progress": 10}]}
	file = FileAccess.open("res://test-results/v3-clock.json", FileAccess.WRITE)
	file.store_string(JSON.stringify(compressed))
	file.close()
	migrated = WorldState.load_from("res://test-results/v3-clock.json")
	expect(migrated.day_index() == 1 and migrated.settlers[0].warmth_seconds == 12 * Definitions.SECONDS_PER_HOUR, "V3 compressed time and warmth migrate to game seconds")
	expect(migrated.settlers[0].work_hours(migrated.elapsed) == 1 and migrated.settlers[0].eating_until == 0.5 * Definitions.SECONDS_PER_HOUR, "V3 work and Eat task times migrate")
	expect(migrated.buildings[0].progress == Definitions.WORK_CYCLE_SECONDS * 0.5, "V3 recipe progress retains its completion fraction")
