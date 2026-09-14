extends SceneTree
var app
var failures := 0
func expect(ok: bool, label: String) -> void:
	if not ok: failures += 1; push_error(label)
func _init() -> void: run.call_deferred()
func capture(label: String) -> void:
	for i in range(12): await process_frame
	RenderingServer.force_draw(false)
	expect(root.get_texture().get_image().save_png("/private/tmp/rebirth-tent-"+label+".png") == OK, "Capture saved")
func verify_lods() -> void:
	var tent := preload("res://scripts/tent_factory.gd").create()
	var camera := Camera3D.new()
	root.add_child(tent); root.add_child(camera)
	camera.current = true
	# Both directions through the hysteresis bands: no missing or double-drawn tent.
	var distances := [22,44,45,46,48,65,110,111,114,145,111,108,106,46,42,40]
	# Compatibility counts material surfaces as render objects, not MeshInstance nodes.
	var expected_surfaces := [8,8,8,8,7,7,7,7,6,6,6,6,7,7,8,8]
	for index in range(distances.size()):
		var distance: int = distances[index]
		camera.position = Vector3(0,2,distance); camera.look_at(Vector3(0,2,0))
		for i in range(4): await process_frame
		RenderingServer.force_draw(false)
		var objects := root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_OBJECTS_IN_FRAME)
		print("TENT_RENDER_LOD distance=",distance," objects=",objects," draws=",root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME))
		expect(objects == expected_surfaces[index], "Only the expected LOD's surfaces render at distance " + str(distance))
	tent.queue_free(); camera.queue_free(); await process_frame
func run() -> void:
	await verify_lods()
	app = load("res://scenes/main.tscn").instantiate()
	root.add_child(app); app.speed = 0
	var w: WorldState = app.simulation._world
	w.needs_enabled = false
	var tent := w.place_building("tent", Vector2i(54,49), 0)
	expect(tent != null, "Tent placement unchanged")
	if tent == null: quit(1); return
	w.elapsed = 9 * 3600
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
	app.view.update_lighting(1)
	var visual: Node3D = app.view.building_nodes[tent.id].get_child(0)
	expect(visual.get_child_count() == 1 and visual.get_child(0).name == "DetailedTent", "Detailed model replaces prism and solid foundation")
	app.camera_target = tent.world_position()
	app.yaw = 0.65; app.tilt = 0.55; app.distance = 22
	app.ui.hide(); app._update_camera()
	await capture("close")
	app.yaw = 0.22; app.tilt = 0.40; app.distance = 14; app._update_camera()
	await capture("entry")
	app.distance = 65; app.tilt = 0.85; app._update_camera()
	await capture("medium")
	app.distance = 145; app._update_camera()
	await capture("far")
	app.distance = 22; app.yaw = 0.65; app.tilt = 0.55; app._update_camera()
	w.elapsed = 0; app.simulation.publish(); app._sync_snapshot(); app.view.update_lighting(1)
	await capture("night")
	w.elapsed = 9*3600
	tent.quarter_turns = 1
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_lighting(1)
	app.yaw = -PI*0.5+0.65; app._update_camera()
	await capture("rotated")
	var sleeper := w.settlers[4]
	w.Needs.interrupt(w,sleeper,"sleep")
	sleeper.position = Definitions.tile_center(sleeper.need_target); sleeper.path.clear()
	w.Needs.service(w,sleeper)
	app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
	expect(not app.view.people_nodes[sleeper.id].visible, "Sleeping settler still disappears inside tent")
	app.ui.show(); app._select("building",tent.id)
	expect(app.view.building_nodes[tent.id].get_node("AccessMarkers").visible, "Selection still exposes access apron")
	await capture("selected")
	print("TENT_RENDER_TEST: %d failures" % failures)
	app.queue_free(); await process_frame; quit(1 if failures else 0)
