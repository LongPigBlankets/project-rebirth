extends SceneTree
var app
var failures := 0
func expect(ok: bool, label: String) -> void:
	if not ok: failures += 1; push_error(label)
func _init() -> void: run.call_deferred()
func capture(label: String) -> void:
	for i in range(10): await process_frame
	RenderingServer.force_draw(false)
	expect(root.get_texture().get_image().save_png("/private/tmp/rebirth-storage-" + label + ".png") == OK, "Capture saved")
func verify_lods() -> void:
	var storage := preload("res://scripts/storage_factory.gd").create()
	var camera := Camera3D.new()
	root.add_child(storage); root.add_child(camera); camera.current = true
	# Hysteresis traversed in both directions. Compatibility counts material surfaces.
	var distances := [20, 39, 40, 41, 43, 65, 100, 101, 104, 145, 101, 98, 96, 41, 38, 36]
	var expected := [4, 4, 4, 4, 4, 4, 4, 4, 2, 2, 2, 2, 4, 4, 4, 4]
	for index in range(distances.size()):
		camera.position = Vector3(0, 0, distances[index]); camera.look_at(Vector3.ZERO)
		for i in range(4): await process_frame
		RenderingServer.force_draw(false)
		var objects := root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_OBJECTS_IN_FRAME)
		print("STORAGE_RENDER_LOD distance=", distances[index], " surfaces=", objects)
		expect(objects == expected[index], "Exactly one LOD renders at " + str(distances[index]))
	storage.queue_free(); camera.queue_free(); await process_frame
func run() -> void:
	await verify_lods()
	app = load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed = 0; app.set_process(false); app.set_physics_process(false)
	var w: WorldState = app.simulation._world; w.needs_enabled = false
	var b := w.place_building("storage", Vector2i(54,49), 0, true)
	expect(b != null, "Existing storage footprint remains placeable")
	if b == null: quit(1); return
	w.elapsed = 9 * 3600
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_lighting(1)
	var visual: Node3D = app.view.building_nodes[b.id].get_child(0)
	expect(visual.get_child_count() == 1 and visual.get_child(0).name == "DetailedStorage", "Model replaces primitives and solid foundation")
	app.camera_target = b.world_position(); app.yaw = 0.65; app.tilt = 0.55; app.distance = 16
	app.ui.hide(); app._update_camera(); await capture("close")
	app.distance = 10; app.yaw = 0.18; app.tilt = 0.30; app._update_camera(); await capture("entry")
	app.distance = 65; app.tilt = 0.65; app._update_camera(); await capture("medium")
	app.distance = 145; app._update_camera(); await capture("far")
	app.distance = 16; app.yaw = 0.65; app.tilt = 0.55
	for turn in range(4):
		b.quarter_turns = turn
		app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
		visual = app.view.building_nodes[b.id].get_child(0)
		expect(is_equal_approx(visual.rotation.y, -turn * PI * 0.5), "Model rotates with entrance")
		app.yaw = -turn * PI * 0.5 + 0.65; app._update_camera()
		if turn == 1: await capture("rotated")
	# Existing paid construction workflow must still show scaffolding until completion.
	b.under_construction = true
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
	expect(app.view.building_nodes[b.id].find_child("DetailedStorage", true, false) == null, "No completed model during construction")
	b.under_construction = false
	app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
	expect(app.view.building_nodes[b.id].find_child("DetailedStorage", true, false) != null, "Completion swaps scaffolding for Blender model")
	app._select("building", b.id)
	expect(app.view.building_nodes[b.id].get_node("AccessMarkers").visible, "Selection exposes unchanged access area")
	print("STORAGE_RENDER_TEST: %d failures" % failures)
	app.queue_free(); await process_frame; quit(1 if failures else 0)
