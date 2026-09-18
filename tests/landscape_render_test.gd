extends SceneTree
## Reproducible actual-renderer evidence for the landscape review gauntlet.
var app: Node3D
var failures := 0
var water_frame: Image

func _init() -> void:
	_run.call_deferred()

func capture(label: String, target: Vector3, distance: float, yaw: float, tilt: float) -> void:
	app.camera_target = target
	app.distance = distance
	app.yaw = yaw
	app.tilt = tilt
	app._update_camera()
	await process_frame
	await process_frame
	RenderingServer.force_draw(false)
	var frame := root.get_texture().get_image()
	if frame.save_png("res://test-results/landscape/"+label+".png") != OK:
		failures += 1
		push_error("Could not save landscape frame: "+label)
	if label == "04-water-a": water_frame = frame
	if label == "05-water-b":
		var samples := 0
		var changed := 0
		for y in range(frame.get_height()/2-100,frame.get_height()/2+100,4):
			for x in range(frame.get_width()/2-200,frame.get_width()/2+200,4):
				var a := water_frame.get_pixel(x,y)
				if a.b <= a.r*1.1: continue
				samples += 1
				var b := frame.get_pixel(x,y)
				if absf(a.r-b.r)+absf(a.g-b.g)+absf(a.b-b.b)>0.012: changed += 1
		if samples<100 or changed<float(samples)*0.05:
			failures += 1
			push_error("Water time must change the rendered river pixels")
		print("WATER_MOTION: ",changed," / ",samples," water samples changed")
	print("LANDSCAPE_CAPTURE: ",label)

func _run() -> void:
	DirAccess.make_dir_recursive_absolute("res://test-results/landscape")
	app = load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed = 0
	await process_frame
	await physics_frame
	var start := Time.get_ticks_msec()
	for frame in range(60): await process_frame
	print("LANDSCAPE_PERFORMANCE: 60 frames in ",Time.get_ticks_msec()-start," ms; draw calls=",Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	await capture("01-play",Vector3(100,0,99),90,0.3,0.85)
	app.ui.visible = false
	var tree: Dictionary = app.simulation._world.resources[0]
	await capture("02-tree",Definitions.tile_center(tree.cell)+Vector3(0,3,0),24,0.8,0.50)
	await capture("03-bridge",Vector3(44,0,102),30,0.45,0.68)
	var terrain = app.view.map_layer.get_node("Terrain")
	terrain.water_material.set_shader_parameter("motion_time",0.0)
	await capture("04-water-a",Vector3(48,0,94),26,-0.45,0.55)
	terrain.water_material.set_shader_parameter("motion_time",0.8)
	await capture("05-water-b",Vector3(48,0,94),26,-0.45,0.55)
	await capture("06-terrain",Vector3(74,0,116),125,0.7,0.40)
	await capture("07-pond",Vector3(146,0,134),55,0.7,0.6)
	await capture("10-grass-max-zoom",Vector3(85,0,116),14,0.3,0.58)
	await capture("11-shore-max-zoom",Vector3(48,0,94),14,-0.45,0.55)
	await capture("12-grass-mid-zoom",Vector3(85,0,116),55,0.3,0.58)
	await capture("13-hill-relief",Vector3(112,4,-20),70,0.65,0.48)
	await capture("14-valley-overview",Vector3(100,0,100),235,0.2,0.8)
	app.simulation._world.elapsed = 0
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_lighting(1.0)
	app.ui.visible = true
	await capture("08-night",Vector3(100,0,99),90,0.3,0.85)
	app.simulation._world.place_building("tent",Vector2i(43,43),0)
	var campfire: BuildingData
	for z in range(56,60):
		for x in range(48,58):
			if app.simulation._world.placement_error("campfire",Vector2i(x,z),0).is_empty():
				campfire = app.simulation._world.place_building("campfire",Vector2i(x,z),0)
				break
		if campfire != null: break
	if campfire == null:
		push_error("Night review campfire could not be placed")
		quit(1)
		return
	app.simulation._world.settlers[0].position = campfire.world_position()+Vector3(-2,0,0)
	app.simulation._world.settlers[1].position = campfire.world_position()+Vector3(1.5,0,1)
	app.simulation.publish()
	app._sync_snapshot()
	app.view.refresh_buildings()
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	await capture("09-night-camp",campfire.world_position()+Vector3(0,0,-2),30,0.3,0.65)
	print("LANDSCAPE_RENDER_DONE")
	if not DebugLog.sink.pending.is_empty() or DebugLog.tail().contains("engine_error"):
		failures+=1
		push_error("Landscape renderer reported engine errors")
	quit(1 if failures else 0)
