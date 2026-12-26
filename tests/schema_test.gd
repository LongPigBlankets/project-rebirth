extends SceneTree
## Run whenever a placeholder field starts participating in simulation.

var checks := 0
var failures := 0

func expect(value: bool, description: String) -> void:
	checks += 1
	if not value:
		failures += 1
		push_error("SCHEMA FAIL: " + description)

func _init() -> void:
	DirAccess.make_dir_recursive_absolute("res://test-results")
	DebugLog.start("res://test-results/schema-logs")
	_test_defaults()
	_test_grades_and_units()
	_test_production()
	_test_persistence()
	var errors := DebugLog.sink.pending.size()
	expect(errors == 0, "No runtime errors during schema checks")
	DebugLog.close()
	print("SCHEMA_TESTS: %d checks, %d failures" % [checks, failures])
	quit(1 if failures > 0 else 0)

func contains_null(value: Variant) -> bool:
	if value == null: return true
	if value is Dictionary:
		for child in value.values():
			if contains_null(child): return true
	if value is Array:
		for child in value:
			if contains_null(child): return true
	return false

func _test_defaults() -> void:
	for kind in DataSchema.DEFAULTS:
		var nulls := {}
		for field in DataSchema.DEFAULTS[kind]: nulls[field] = null
		for source in [null, {}, nulls, "invalid"]:
			var record := DataSchema.normalize(kind, source)
			expect(not contains_null(record), kind + " has usable defaults for null/empty input")
			expect(DataSchema.normalize(kind, record) == record, kind + " normalization is stable")
		var placeholder := DataSchema.placeholder(kind)
		expect(placeholder.placeholder, kind + " supports explicit placeholder checks")
		# Every known field may also be omitted or carry the wrong JSON shape.
		for field in DataSchema.DEFAULTS[kind]:
			for bad in [null, {}, [], ""]:
				expect(not contains_null(DataSchema.normalize(kind, {field: bad})), kind + "." + field + " tolerates unfinished data")
	var recipe := DataSchema.normalize("recipe", {"consumes": [null, {"good": "clay", "qty": null, "min_grade": null}], "labour_profile": {"general": null}, "efficiency_curve": [null, {"runs": null, "multiplier": null}]})
	expect(recipe.consumes.size() == 1 and recipe.consumes[0].qty == 0, "Nested null input quantity is inert")
	expect(recipe.labour_profile.is_empty() and DataSchema.efficiency(recipe, 10) == 1, "Empty labour and learning have safe defaults")
	var instance := DataSchema.normalize("building_instance", {"inventory_buffers": {"in": [null, {"qty": null, "nested": [null]}]}, "condition": 4})
	expect(not contains_null(instance) and instance.condition == 1, "Nested buffers clean recursively and condition clamps")
	var port := DataSchema.normalize("port", {"offset": [null, 3], "kind": "bad"})
	expect(port.offset == [0, 3] and port.kind == "in", "Partial coordinates keep their axes and port enums normalize")
	var a := DataSchema.placeholder("good")
	a.hazard.toxic = true
	expect(not DataSchema.placeholder("good").hazard.toxic, "Placeholder instances do not share mutable nested defaults")
	expect(SettlerData.from_dict(null).display_name == "Settler", "Null settler record loads safely")
	expect(BuildingData.from_dict(null).condition == 1, "Null building record loads safely")
	var settler_nulls := {}
	for field in SettlerData.new().to_dict(): settler_nulls[field] = null
	var settler := SettlerData.from_dict(settler_nulls)
	settler.move_for(1)
	expect(settler.work_hours(10) == 0 and settler.walking_speed() > 0, "All-null settler runs movement and work queries")
	var building_nulls := {}
	for field in BuildingData.new().to_dict(): building_nulls[field] = null
	var building := BuildingData.from_dict(building_nulls)
	expect(building.footprint().x > 0 and building.hp > 0, "All-null building has usable geometry and health")

func _test_grades_and_units() -> void:
	var grades := [{"good_id": "water", "level": 3}, null, {"good_id": "water", "level": 1}, {"good_id": "water", "level": 2}, {"good_id": "wood", "level": 3}]
	var selected := DataSchema.grades_at_least(grades, "water", 2)
	expect(selected.size() == 2 and selected[0].level == 2 and selected[1].level == 3, "Minimum-grade queries select only the requested good")
	var water := DataSchema.normalize("good", {"category": "volume", "unit": "kg", "display_unit": "m³"})
	expect(water.unit == "L" and water.display_unit == "m³", "Canonical unit is independent of presentation")
	expect(DataSchema.normalize("good", {"density": null}).density == 0, "Unknown density uses the documented sentinel")
	var recipe := {"efficiency_curve": [{"runs": 10, "multiplier": 2}, {"runs": 0, "multiplier": 1}]}
	expect(DataSchema.efficiency(recipe, 5) == 1.5 and DataSchema.efficiency(recipe, 20) == 2, "Learning interpolates and caps at final point")
	for good in Definitions.GOODS:
		var levels:=DataSchema.grades_at_least(Definitions.GOOD_GRADES,good,1)
		expect(not levels.is_empty() and levels[0].level==1,"Every good has a G1 record: "+good)
	for id in ["bulk","liquid","gas","palletized","fragile","hazardous","oversize","heat","carbon"]:
		expect(Definitions.TRANSPORT_CLASSES.has(id), "Transport class exists: "+id)

func _test_production() -> void:
	var world := WorldState.new()
	world.needs_enabled = false
	var building := world.place_building("kiln", Vector2i(10, 10), 0, true)
	var worker := SettlerData.new()
	worker.position = Definitions.tile_center(building.work_tiles()[0])
	world.settlers.append(worker)
	world.assign(worker, "Work", building.id)
	world.stock.clay = 60
	building.inventory_buffers.heat = 4.
	var original: Dictionary = Definitions.RECIPES.kiln.duplicate(true)
	Definitions.RECIPES.kiln = {"id": "kiln", "building_type": "kiln", "duration": null, "produces": null}
	world.advance(Definitions.TICK)
	expect(world.stock.brick == 0 and building.status == "Unconfigured recipe", "Incomplete recipe cannot manufacture free outputs")
	Definitions.RECIPES.kiln = original.duplicate(true)
	Definitions.RECIPES.kiln.consumes[0].min_grade = 2
	world.advance(Definitions.TICK)
	expect(world.stock.brick == 0 and building.status.begins_with("Needs "), "G1 communal stock cannot satisfy G2 inputs")
	Definitions.RECIPES.kiln = original.duplicate(true)
	building.hp = 0
	world.advance(Definitions.TICK)
	expect(world.stock.brick == 0 and building.condition == 1, "HP damage stops production independently of condition")
	building.hp = 100
	building.condition = 0.5
	world.advance(original.duration)
	expect(world.stock.brick == 0, "Half condition halves throughput")
	world.advance(original.duration)
	expect(world.stock.brick == 12, "Half-condition building completes after twice the time")
	building.condition = 1
	Definitions.RECIPES.kiln.efficiency_curve = [{"runs": 0, "multiplier": 1.25}]
	world.advance(original.duration)
	expect(world.stock.brick == 27, "Learning preserves fractional canonical quantities")
	Definitions.RECIPES.kiln = original

func write_save(data: Dictionary) -> WorldState:
	var file := FileAccess.open("res://test-results/schema-input.json", FileAccess.WRITE)
	file.store_string(JSON.stringify(data))
	file.close()
	return WorldState.load_from("res://test-results/schema-input.json")

func _test_persistence() -> void:
	var empty := write_save({"version": 2, "settlers": null, "buildings": null, "resources": null, "stock": null, "cells": null, "events": null, "caches": null, "elapsed": null})
	expect(empty != null, "A save with null collections loads")
	empty.advance(60)
	expect(empty.settlers.is_empty() and empty.stock.water == 0, "Empty loaded world can simulate")
	var legacy := write_save({"version": 1, "buildings": [{"id": 1, "kind": "kiln", "tile": [10, 10], "condition": 62}], "resources": [{"id": 0, "kind": "clay", "tile": [20, 20], "amount": 9}]})
	expect(legacy.buildings[0].condition == 0.62 and legacy.buildings[0].hp == 100, "V1 percentage condition migrates without becoming HP")
	expect(legacy.resources[0].good == "clay" and legacy.resources[0].quantity == 9, "V1 deposits migrate to canonical fields")
	var world := WorldState.new()
	world.create_map()
	var person := world.settlers[0]
	person.skills = {"chemistry": 3}
	person.remembered_recipes = ["kiln"]
	person.loyalty = 0.7
	person.stability = 0.8
	person.home_cell = Vector2i(50, 50)
	world.resources[0].renewable = true
	world.resources[0].regen_rate = 0.25
	world.resources[0].grade = 3
	var building := world.place_building("kiln", Vector2i(53, 40), 0, true)
	building.hp = 42
	building.condition = 0.6
	building.mode = "research"
	building.inventory_buffers = {"in": [{"good": "clay", "grade": 2, "qty": 0.5}]}
	building.stats = {"accidents": 2}
	world.cells[Vector2i(53, 40)] = DataSchema.normalize("cell", {"position": [53, 40], "pollution_fields": {"soil": 2}, "elevation": 3})
	world.caches.append(DataSchema.normalize("cache", {"id": "cache1", "contents": [{"good": "moving_parts", "qty": 3}], "discovery_condition": {"research": "chemistry"}}))
	world.events.append(DataSchema.normalize("event", {"id": "arrival", "location": [12, 13]}))
	expect(world.save_to("res://test-results/schema-roundtrip.json") == OK, "Expanded world saves")
	var loaded := WorldState.load_from("res://test-results/schema-roundtrip.json")
	expect(loaded != null, "Expanded world loads")
	if loaded == null: return
	expect(loaded.settlers[0].skills.chemistry == 3 and loaded.settlers[0].home_cell == Vector2i(50, 50), "Settler knowledge and home persist")
	expect(loaded.settlers[0].remembered_recipes == ["kiln"] and loaded.settlers[0].loyalty == 0.7 and loaded.settlers[0].stability == 0.8, "Memory, loyalty and stability persist")
	expect(loaded.knowledge_domain("chemistry").aggregate_level == 3, "Knowledge aggregate derives from people")
	expect(loaded.resources[0].grade == 3 and not loaded.resources[0].renewable and loaded.resources[0].regen_rate == 0.0, "Deposit grade persists and legacy tree regeneration is disabled by current resource rules")
	var restored := loaded.get_building(building.id)
	expect(restored.hp == 42 and restored.condition == 0.6 and restored.mode == "research" and restored.current_recipe == "kiln", "Instance state persists")
	expect(restored.inventory_buffers["in"][0].qty == 0.5 and restored.stats.accidents == 2, "Inventory buffers and stats persist")
	expect(loaded.get_cell(restored.pollution_cell()).pollution_fields.soil == 2, "Pollution cell derives from position and retains fields")
	expect(loaded.get_cell(restored.tile).buildings == [restored.id], "Cell building membership is derived")
	expect(loaded.caches[-1].contents[0].qty == 3 and loaded.caches.size()==world.caches.size() and loaded.events[0].location == [12, 13], "Caches and events persist without duplicating the NW cache")
