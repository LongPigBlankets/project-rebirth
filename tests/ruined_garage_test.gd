extends SceneTree
## Run headless for the regression test, or with a renderer for the before/after shots.
var failures := 0
var checks := 0
var camera: Camera3D
var view := WorldView.new()

func expect(ok: bool, message: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		push_error(message)

func _init() -> void:
	run.call_deferred()

func capture(tag: String, distance := 17.0) -> void:
	if not camera: return
	for label in view.find_children("*", "Label3D", true, false):
		label.visible = false
	var target := Definitions.tile_center(view.state.Frontier.RUIN)
	target.y = view.state.walking_surface_height(target) + 1.4
	camera.position = target + Vector3(.54,.8,1).normalized() * distance
	camera.look_at(target)
	for i in 12: await process_frame
	RenderingServer.force_draw(false)
	var path := "res://test-results/garage_" + tag + ".jpg"
	expect(root.get_texture().get_image().save_jpg(path, .97) == OK, "Saved " + tag)

func check_garage(recovered: bool) -> void:
	var garage := view.frontier_view.get_node("RuinedGarage")
	var supplies: Node3D = view.frontier_view.ruin_salvage[0]
	expect(supplies.is_visible_in_tree() == (not recovered), "Supplies follow recovery")
	expect(view.frontier_view.ruin_labels[0].text.ends_with("SALVAGED" if recovered else "SURVIVAL"), "Garage label")
	for level in ["near", "medium", "far"]:
		var shell: MeshInstance3D = garage.find_child("Shell_" + level, true, false)
		var loot: MeshInstance3D = supplies.get_node("Salvage_" + level)
		expect(shell.is_visible_in_tree(), "Garage remains at " + level)
		expect(loot.is_visible_in_tree() == (not recovered), "Engine and cans at " + level)
		expect(shell.visibility_range_begin == loot.visibility_range_begin and shell.visibility_range_end == loot.visibility_range_end, "Matching distances at " + level)
	var bodies := garage.find_children("*", "StaticBody3D", true, false)
	expect(bodies.size() == 1 and bodies[0].get_meta("category") == "ruin", "Garage retains selection")

func run() -> void:
	DirAccess.make_dir_recursive_absolute("res://test-results")
	var world := WorldState.new()
	world.create_map(505)
	world.needs_enabled = false
	world.elapsed = 10.75 * Definitions.SECONDS_PER_HOUR
	root.add_child(view)
	view.build(WorldSnapshot.new(world))
	view.update_people()
	if DisplayServer.get_name() != "headless":
		view.update_lighting(1)
		camera = Camera3D.new()
		root.add_child(camera)
		camera.projection = Camera3D.PROJECTION_ORTHOGONAL
		camera.size = 8.3
		camera.current = true
	var terrain := view.map_layer.get_node("Terrain")
	var pad: Vector3 = view.frontier_view.get_node("RuinedGarage").position
	for dx in [-3, 0, 3]:
		for dz in [-3, 0, 3]:
			expect(terrain.surface_height(pad.x + dx, pad.z + dz) < pad.y + .08, "Ground stays below floor")
	check_garage(false)
	await capture("intact")
	await capture("medium", 65)
	await capture("far", 125)
	var survivor := world.settlers[2]
	expect(world.frontier.recover_ruin(world, survivor), "Survival settler can reach the ruin")
	world.frontier.tick(world)
	view.state = WorldSnapshot.new(world)
	view.update_people()
	check_garage(false)
	var approach := world.Frontier.RUIN + Vector2i(0,2)
	survivor.position = Definitions.tile_center(approach)
	survivor.path.clear()
	world.frontier.tick(world)
	view.state = WorldSnapshot.new(world)
	view.update_people()
	expect(world.frontier.ruin_recovered, "Recovery completes on arrival")
	check_garage(true)
	expect(not world.frontier.recover_ruin(world, survivor), "No repeat recovery")
	var rewards := {}
	for pile in world.ground_goods:
		if pile.cell == approach:
			rewards[pile.good] = rewards.get(pile.good, 0) + pile.quantity
	expect(rewards == {"diesel": 10.0} and world.stock.car==1, "Haulable rewards outside")
	await capture("salvaged")
	await process_frame
	var path := "res://test-results/ruined_garage_save.json"
	expect(world.save_to(path) == OK, "Save recovered garage")
	var loaded := WorldState.load_from(path)
	expect(loaded != null and loaded.frontier.ruin_recovered, "Restore recovery")
	if loaded:
		view.state = WorldSnapshot.new(loaded)
		view.frontier_view.free()
		view.frontier_view = preload("res://scripts/frontier_view.gd").new()
		view.add_child(view.frontier_view)
		view.frontier_view.build(view)
		check_garage(true)
		expect(not loaded.frontier.recover_ruin(loaded, loaded.settlers[2]), "No repeat after loading")
	DirAccess.remove_absolute(path)
	await process_frame
	view.free()
	print("RUINED_GARAGE_TEST: %d checks, %d failures" % [checks, failures])
	quit(1 if failures else 0)
