extends SceneTree
const RecipeSource = preload("res://scripts/data/recipe_def.gd")
var failures := 0
var checks := 0

func expect(value: bool, description: String) -> void:
	checks += 1
	if not value:
		failures += 1
		push_error(description)

func _init() -> void:
	_test_recipe_source()
	_test_bridge()
	_test_cooking()
	print("COOKING_BRIDGE_RECIPE_TESTS: %d checks, %d failures" % [checks, failures])
	quit(1 if failures else 0)

func _test_recipe_source() -> void:
	var definitions := RecipeSource.load_json("res://data/examples/recipes_example.json")
	expect(definitions.size() == 3, "All supplied JSON examples load")
	var electrolysis = definitions[0]
	expect(electrolysis.produces.size() == 3 and electrolysis.primary_output().grade == 2, "Typed multiple outputs and grades are preserved")
	expect(electrolysis.total_energy() == 2.5 and electrolysis.energy[&"electricity"] == 2.5, "Energy is retained by utility type")
	expect(electrolysis.emits[1].field == "surface_water" and electrolysis.capital[0].runs_per_unit == 5000, "Emission routing and capital lifetime are preserved")
	expect(electrolysis.labour[0].domain == &"chemistry" and electrolysis.labour[0].min_skill == 2, "Skilled labour requirements are preserved")
	expect(electrolysis.requires[0].lining == &"inert" and electrolysis.requires[0].min_level == 2, "Capability and lining requirements are preserved")
	var bloomery = definitions[2]
	expect(bloomery.consumes[2].optional and bloomery.consumes[2].optional_penalty == 0.7, "Optional input penalty is preserved")
	var runtime := DataSchema.normalize("recipe", bloomery.to_runtime("test", Definitions.TICK))
	expect(runtime.consumes[2].optional and runtime.emits[1].field == "air" and runtime.duration == 1800, "Runtime adapter preserves new fields and tick units")
	var restored := RecipeSource.from_dict(JSON.parse_string(JSON.stringify(electrolysis.to_dict())))
	expect(restored.total_energy() == 2.5 and restored.adjacent_recipes.size() == 2 and restored.produces.size() == 3, "Typed recipe survives JSON roundtrip")
	var charcoal = definitions[1]
	expect(is_equal_approx(charcoal.yield_multiplier(0, true), 0.7) and charcoal.yield_multiplier(30, true) == 1, "Practical learning interpolates remembered yield")
	charcoal.learning_runs = 0
	expect(charcoal.yield_multiplier(0, true) == 1, "Zero learning runs never divide by zero")
	var blank := RecipeSource.from_dict({"energy": null, "produces": [null], "consumes": null, "learning_runs": null})
	expect(blank.primary_output() == null and blank.total_energy() == 0 and not blank.validate({}).is_empty(), "Null recipe values are safe and validate as incomplete")
	blank.produces.append(null)
	expect(blank.primary_output() == null and not blank.validate({}).is_empty(), "Null typed resource entries are safe")
	expect(Definitions.RECIPE_DEFS.make_charcoal.duration_ticks == 480, "Legacy eight-hour recipes retain duration in the typed adapter")
	for id in ["cook_mushrooms", "cook_meat", "cook_fish"]:
		expect(Definitions.RECIPE_DEFS[id].validate(Definitions.GOODS).is_empty(), "Cooking recipe validates: " + id)

func _test_bridge() -> void:
	var world := WorldState.new()
	world.create_map()
	world.needs_enabled = false
	var bridge: BuildingData
	for building in world.buildings:
		if building.kind == "bridge_g2": bridge = building
	expect(bridge != null, "Starting map contains a river bridge")
	var person := world.settlers[0]
	var deck := Rect2i(bridge.tile, bridge.footprint())
	var along := Vector2i.RIGHT if deck.size.x > deck.size.y else Vector2i.DOWN
	var middle := deck.position + deck.size / 2
	var ends: Array[Vector2i] = []
	for way in [-along, along]:
		var tile: Vector2i = middle
		while deck.has_point(tile) or not world.walkable(tile): tile += way
		ends.append(tile)
	expect(world.walkable(middle) and world.water_tiles.has(middle), "Bridge deck makes covered water walkable")
	expect(world.teleport(person, Definitions.tile_center(ends[0])) and world.command_move(person, ends[1]), "Settler can route from one bank to the other")
	world.advance(2400)
	expect(person.path.is_empty() and Definitions.world_tile(person.position) == ends[1], "Settler crosses bridge to the far bank")
	bridge.enabled = false
	world.advance(Definitions.TICK)
	expect(not world.walkable(middle), "Disabled bridge closes its water crossing")
	expect(not world.placement_error("bridge", world.depot + Vector2i(4, 4), 0).is_empty(), "Bridge cannot be placed entirely on land")
	var rotated := WorldState.new()
	for y in range(11, 13):
		for x in range(10, 12): rotated.water_tiles[Vector2i(x, y)] = true
	rotated.rebuild_navigation()
	expect(rotated.place_building("bridge", Vector2i(10, 10), 1, true) != null and rotated.walkable(Vector2i(10, 12)), "Rotated bridge connects north/south banks")
	DirAccess.make_dir_recursive_absolute("res://test-results")
	bridge.enabled = true
	world.save_to("res://test-results/bridge.json")
	var loaded := WorldState.load_from("res://test-results/bridge.json")
	expect(loaded.walkable(Vector2i(21, 50)), "Bridge crossing is restored from save")

func _test_cooking() -> void:
	var world := WorldState.new()
	world.needs_enabled = false
	expect(world.place_building("improvised_kitchen", Vector2i(10, 10), 0) == null, "Improvised Kitchen construction is gated by research")
	world.research.record("wood",20)
	world.research.record("coal",10)
	world.research.record("clay", 9)
	expect(not world.research.unlocked("kitchen"), "Nine clay does not unlock Improvised Kitchen")
	world.research.record("clay", 1)
	expect(world.research.unlocked("kitchen"), "Ten clay unlocks Improvised Kitchen")
	var oven := world.place_building("improvised_kitchen", Vector2i(10, 10), 0, true)
	var person := SettlerData.new()
	person.health = 6
	person.position = Definitions.tile_center(oven.work_tiles()[0])
	world.settlers.append(person)
	world.assign(person, "Work", oven.id)
	person.position = Definitions.tile_center(person.work_tile)
	person.path.clear()
	for pair in [["mushrooms", "cooked_mushrooms"], ["meat", "cooked_meat"], ["fish", "cooked_fish"]]:
		world.stock[pair[0]] = 3.0
		world.stock.wood = 1.0
		expect(world.set_recipe(oven, "cook_" + pair[0]), "Improvised Kitchen accepts recipe for " + pair[0])
		world.advance(Definitions.WORK_CYCLE_SECONDS)
		expect(world.stock[pair[0]] == 0 and world.stock[pair[1]] == 3 and world.stock.wood == 0, "Cooking transforms raw food into its distinct cooked good")
		var eater_world := WorldState.new()
		for good in eater_world.stock: eater_world.stock[good] = 0.0
		eater_world.stock[pair[1]] = 1.0
		expect(eater_world.food_total() == 1, "Cooked food contributes to the food total")
		var eater := SettlerData.new()
		eater.food_seconds=0
		eater.position=Definitions.tile_center(eater_world.depot)
		eater_world.settlers.append(eater)
		eater_world.advance(Definitions.TICK)
		# Arrival at 00:01 consumes the serving. The first half-hour mark
		# at least 30 minutes later is 01:00, when the daily credit applies.
		expect(eater_world.stock[pair[1]] == 0 and eater.eating and eater.eating_until == Definitions.SECONDS_PER_HOUR, "Cooked serving consumed on arrival")
		eater_world.advance(Definitions.SECONDS_PER_HOUR - eater_world.elapsed - Definitions.TICK)
		expect(eater.eating and eater.last_eaten_day == -1 and eater.food_seconds == 0, "No early credit for cooked food")
		eater_world.advance(Definitions.TICK)
		expect(eater.last_eaten_day == 0 and not eater.starving and not eater.eating and eater.food_seconds == Definitions.DAY_SECONDS and eater_world.stock[pair[1]] == 0, "Cooked food satisfies the daily meal")
	expect(world.stock.hides == 0 and not ("food" in Definitions.GOODS.hides.tags), "Hides are not treated as wild game or food")
	world.save_to("res://test-results/cooking.json")
	var loaded := WorldState.load_from("res://test-results/cooking.json")
	expect(loaded.research.unlocked("kitchen") and loaded.stock.cooked_meat == 3 and loaded.buildings[0].current_recipe == "cook_fish", "Improvised Kitchen research, cooked goods and selected recipe survive reload")
