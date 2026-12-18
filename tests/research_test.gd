extends SceneTree
var failures := 0
var checks := 0

func expect(value: bool, text: String) -> void:
	checks += 1
	if not value:
		failures += 1
		push_error(text)

func _init() -> void:
	var world := WorldState.new()
	expect(Definitions.GOODS.coal.name=="Metallurgical Coal" and Definitions.RESOURCE_TYPES.coal.name==Definitions.GOODS.coal.name, "Deposit and inventory agree on Metallurgical Coal")
	expect(Definitions.GOODS.fuel_coal.name=="Fuel Coal", "Fuel Coal stays separate")
	world.needs_enabled = false
	var limit := world.Carts.capacity({"vehicle_kind":"cart"})
	expect(preload("res://scripts/research.gd").TOPICS.motorised_cart.effect.contains("%d units" % limit), "Cart research shows the live carrying capacity")
	var person := SettlerData.new()
	person.position = Definitions.tile_center(Vector2i(20, 21))
	world.settlers.append(person)
	world._add_resource("wood", Vector2i(20, 20), 20)
	world._add_resource("coal", Vector2i(22, 20), 10)
	world._add_resource("clay", Vector2i(24, 20), 10)
	world.rebuild_navigation()
	world.place_building("storage", Vector2i(10, 10), 0)
	expect(not world.assign_resource(person, 1), "Coal is unavailable before research")
	expect(not world.research.unlocked("coal_mining"), "Starting stock does not count as chopped wood")
	world.research.record("wood", 19)
	expect(not world.research.unlocked("coal_mining"), "Nineteen wood is below threshold")
	world.research.restore(null)
	expect(world.assign_resource(person, 0), "Wood gathering starts")
	world.advance(12 * Definitions.SECONDS_PER_HOUR)
	expect(world.research.progress("wood") == 20 and world.research.unlocked("coal_mining"), "Chopping twenty wood unlocks Metallurgical Coal Mining")
	expect(person.can_carry("coal") and not person.can_carry("clay"), "Only coal recovery is enabled at first milestone")
	expect(world.assign_resource(person, 1), "Unlocked coal deposit can be assigned")
	world.advance(8 * Definitions.SECONDS_PER_HOUR)
	expect(world.research.progress("coal") == 10 and world.research.unlocked("clay_digging"), "Mining ten coal unlocks Clay Digging")
	expect(person.can_carry("clay") and not person.can_carry("scrap"), "Second milestone enables clay, not unrelated resources")
	expect(world.assign_resource(person, 2), "Clay deposit can be assigned after milestone")
	world.advance(8 * Definitions.SECONDS_PER_HOUR)
	expect(world.research.unlocked("kitchen") and world.research.progress("clay") == 10, "Digging ten clay unlocks Improvised Kitchen through the full gameplay chain")
	person.carried_good = "coal"
	person.carried_amount = 3
	world.drop_goods("clay", 3, Vector2i(12, 15))
	DirAccess.make_dir_recursive_absolute("res://test-results")
	expect(world.save_to("res://test-results/research.json") == OK, "Research save succeeds")
	var restored := WorldState.load_from("res://test-results/research.json")
	expect(restored.research.unlocked("clay_digging") and restored.research.progress("wood") == 20, "Research progress survives reload")
	expect(restored.settlers[0].carried_amount == 2 and restored.settlers[0].can_carry("coal"), "Researched carried material survives reload")
	expect(restored.ground_goods.any(func(pile): return pile.good=="coal" and pile.cell==Definitions.world_tile(person.position) and pile.quantity==1), "Legacy overflow stays beside the carrier")
	expect(restored.ground_goods.any(func(pile): return pile.good == "clay" and pile.cell == Vector2i(12, 15) and pile.quantity == 3), "Researched ground goods survive reload")
	print("RESEARCH_TESTS: %d checks, %d failures" % [checks, failures])
	quit(1 if failures else 0)
