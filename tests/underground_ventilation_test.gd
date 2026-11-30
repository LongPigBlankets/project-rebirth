extends "res://tests/pit_sorter_connection_test.gd"

const Vent := "underground_ventilation_g1"
const Shaft := "shaft_development_g1"

func run() -> void:
	var menu = preload("res://scripts/build_catalog.gd").grouped_buildings()
	check(Vent in menu.extraction, "Blower is available in Extraction")
	var model = Factory.create(Vent)
	check(model != null, "Installed blower loads through its factory")
	if model == null:
		quit(1)
		return
	root.add_child(model)
	check(model.find_children("Port_*", "", true, false).is_empty(), "Runtime model has no port markers")
	var pose = model.get_node("ModulePose")
	for turn in range(4):
		var world := WorldState.new()
		var b = world.place_building(Vent, Vector2i(40,40), turn, true)
		check(b != null, "Isolated blower places on the grid")
		if b == null: continue
		world.advance(Definitions.TICK)
		check(Industry.ports(b).is_empty() and b.stats.connections.is_empty(), "No logical ports or connections")
		check(b.stats.ventilation_face_capacity == 1 and b.stats.power_phase > 0, "Runs without a shaft, crew or supply")
		var phase: float = b.stats.power_phase
		pose.sync(phase / TAU, "active", phase / TAU)
		check(is_equal_approx(model.get_node("Impeller").rotation.z, 2.0 * phase), "Impeller turns about its spindle")
		check(is_equal_approx(model.get_node("Flywheel").rotation.z, 3.0 * phase), "Drive turns at its belt ratio")
		check(world.place_building(Shaft, Vector2i(43,40), turn, true) != null, "Adjacent shaft places")
		world.advance(Definitions.TICK)
		check(b.stats.connections.is_empty() and b.stats.ventilation_face_capacity == 1, "Shaft proximity creates no link")
		b.enabled = false
		phase = b.stats.power_phase
		world.advance(Definitions.TICK)
		check(b.stats.ventilation_face_capacity == 0 and b.stats.power_phase == phase, "Disabled blower stops")
		b.enabled = true
		world.advance(Definitions.TICK)
		check(b.stats.ventilation_face_capacity == 1 and b.stats.power_phase > phase, "Restart resumes the drive")
	model.free()
	print("Underground Ventilation G1, isolated and beside shaft, four rotations. Failures: ", failures)
	quit(1 if failures else 0)
