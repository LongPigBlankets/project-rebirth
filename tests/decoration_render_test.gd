extends SceneTree
var app
var failures:=0
func _init() -> void: run.call_deferred()
func capture(label:String) -> void:
	for i in range(4): await process_frame
	RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png("res://test-results/decorations/"+label+".png")
func sample(label:String) -> void:
	for i in range(45):
		await process_frame
		RenderingServer.force_draw(false)
	var intervals:Array[float]=[]
	var previous:=Time.get_ticks_usec()
	for i in range(180):
		await process_frame
		# Force actual rendering even if macOS makes the test window unfocused.
		RenderingServer.force_draw(false)
		var now:=Time.get_ticks_usec()
		intervals.append((now-previous)/1000.0)
		previous=now
	var total:=0.0
	for ms in intervals: total+=ms
	intervals.sort()
	print("DECORATION_PERF ",label," mean_ms=",total/intervals.size()," p95_ms=",intervals[171]," viewport=",root.get_texture().get_size()," captured_pixels=",root.get_texture().get_image().get_size()," draws=",Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)," primitives=",Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
func run() -> void:
	DirAccess.make_dir_recursive_absolute("res://test-results/decorations")
	app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	app.simulation._world.elapsed=9*3600
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_lighting(1)
	for key in app.shadow_settings.values: app.shadow_settings.values[key]=true
	app.shadow_settings.apply_to(app.view,50)
	app.ui.hide()
	var prefix: String="baseline" if "--baseline" in OS.get_cmdline_user_args() else "new"
	for spec in [["close",Vector3(85,0,116),18.0,0.7],["play",Vector3(100,0,99),70.0,0.7],["far",Vector3(100,0,100),180.0,0.7],["low-angle",Vector3(105,0,107),70.0,0.4],["steep-angle",Vector3(105,0,107),70.0,1.25]]:
		app.camera_target=spec[1]
		app.distance=spec[2]
		app.yaw=0.3
		app.tilt=spec[3]
		app._update_camera()
		await capture(prefix+"-"+spec[0])
		await sample(prefix+"-"+spec[0])
		var terrain=app.view.map_layer.get_node("Terrain")
		if terrain.get("detail_batches")!=null:
			for batch in terrain.detail_batches: print("DECORATION_BATCH ",spec[0]," ",batch.name," ",batch.stats())
	if prefix=="new":
		var terrain=app.view.map_layer.get_node("Terrain")
		app.tilt=0.7
		var cull_times:Array[float]=[]
		for i in range(120):
			app.camera_target=Vector3(100+sin(i*0.025)*25,0,99)
			app.distance=70
			app.yaw=i*0.025
			app._update_camera()
			terrain.update_detail_culling(app.camera_controller.camera,true)
			cull_times.append(terrain.last_cull_usec/1000.0)
			await process_frame
		cull_times.sort()
		print("DECORATION_CULL_CPU median_ms=",cull_times[60]," p95_ms=",cull_times[114])
		app.camera_target=Vector3(85,0,116)
		app.distance=18
		app.yaw=0.3
		app._update_camera()
		var grass=terrain.get_node("MeadowTufts")
		grass.material_override.set_shader_parameter("motion_time",0.0)
		terrain.water_material.set_shader_parameter("motion_time",0.0)
		await capture("wind-a")
		var first:Image=root.get_texture().get_image()
		grass.material_override.set_shader_parameter("motion_time",1.4)
		await capture("wind-b")
		var second:Image=root.get_texture().get_image()
		var changed:=0
		var samples:=0
		for y in range(first.get_height()*3/10,first.get_height()*7/10,6):
			for x in range(first.get_width()/4,first.get_width()*3/4,6):
				var a:=first.get_pixel(x,y)
				var b:=second.get_pixel(x,y)
				if absf(a.r-b.r)+absf(a.g-b.g)+absf(a.b-b.b)>0.025: changed+=1
				samples+=1
		if changed<samples*0.01: failures+=1; push_error("Wind must change rendered grass pixels")
		print("GRASS_WIND ",changed," / ",samples," pixels changed")
		grass.material_override.set_shader_parameter("motion_time",-1.0)
		# Exercise shader clearing with real construction and rendering updates.
		var w:WorldState=app.simulation._world
		var tent:=w.place_building("tent",Vector2i(40,56),0)
		if tent==null:
			failures+=1; push_error("Decoration construction fixture rejected")
		else:
			app.simulation.publish()
			app._sync_snapshot()
			app.view.refresh_buildings()
			app.camera_target=tent.world_position()
			app.distance=26
			app._update_camera()
			await capture("construction-clearance")
		# Check the annex and shore with normal (non-optimized) shadow preferences too.
		for option in app.ShadowSettings.OPTIONS: app.shadow_settings.values[option[0]]=false
		app.shadow_settings.apply_to(app.view,30)
		app.camera_target=Vector3(-62,0,154)
		app.distance=35
		app._update_camera()
		await capture("annex-full-shadows")
		app.camera_target=Vector3(48,0,94)
		app.distance=26
		app._update_camera()
		await capture("shore-full-shadows")
	DebugLog.flush_engine_errors()
	for entry in DebugLog.recent:
		if entry.begins_with("ERROR"): failures+=1
	print("DECORATION_RENDER_TEST: ",failures," failures")
	quit(failures)
