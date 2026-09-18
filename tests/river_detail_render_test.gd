extends SceneTree
var app
var failures:=0
func _init() -> void: run.call_deferred()
func capture(label:String) -> Image:
	for i in range(4): await process_frame
	RenderingServer.force_draw(false)
	var frame:=root.get_texture().get_image()
	frame.save_png("res://test-results/water-detail/"+label+".png")
	return frame
func sample(label:String) -> void:
	for i in range(30): await process_frame; RenderingServer.force_draw(false)
	var start:=Time.get_ticks_usec()
	for i in range(120): await process_frame; RenderingServer.force_draw(false)
	print("WATER_DETAIL_PERF ",label," ms=",(Time.get_ticks_usec()-start)/120000.0," pixels=",root.get_texture().get_image().get_size()," draws=",Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
func run() -> void:
	DirAccess.make_dir_recursive_absolute("res://test-results/water-detail")
	app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	app.ui.hide()
	app.simulation._world.elapsed=10*3600
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_lighting(1)
	for key in app.shadow_settings.values: app.shadow_settings.values[key]=true
	app.shadow_settings.apply_to(app.view,30)
	var terrain=app.view.map_layer.get_node("Terrain")
	var detail=terrain.river_details
	app.camera_target=Vector3(detail.center_at(69),0,69)
	app.distance=23
	app.yaw=0.5
	app.tilt=0.7
	app._update_camera()
	terrain.water_material.set_shader_parameter("motion_time",0.0)
	var first:=await capture("01-boulders-a")
	terrain.water_material.set_shader_parameter("motion_time",1.5)
	var second:=await capture("02-boulders-b")
	var changed:=0
	var samples:=0
	for y in range(first.get_height()/4,first.get_height()*3/4,5):
		for x in range(first.get_width()/4,first.get_width()*3/4,5):
			var a:=first.get_pixel(x,y)
			if a.b<a.r*1.08: continue
			var b:=second.get_pixel(x,y)
			if absf(a.r-b.r)+absf(a.g-b.g)+absf(a.b-b.b)>0.015: changed+=1
			samples+=1
	if samples<100 or changed<samples*0.05: failures+=1; push_error("Water must visibly animate around the obstacle group")
	print("WATER_DETAIL_MOTION ",changed," / ",samples)
	terrain.water_material.set_shader_parameter("motion_time",3599.75)
	await capture("07-one-hour-advection")
	terrain.water_material.set_shader_parameter("motion_time",-1.0)
	await sample("interaction-on")
	terrain.water_material.set_shader_parameter("interaction_strength",0.0)
	await capture("03-interactions-off")
	await sample("interaction-off")
	terrain.water_material.set_shader_parameter("interaction_strength",1.0)
	app.camera_target=Vector3(detail.center_at(102),0,102)
	app.distance=42
	app._update_camera()
	await capture("04-bridge-shores")
	app.camera_target=Vector3(146,0,134)
	app.distance=52
	app._update_camera()
	await capture("05-pond")
	app.camera_target=Vector3(50,0,105)
	app.distance=180
	app._update_camera()
	await capture("06-overview")
	DebugLog.flush_engine_errors()
	for entry in DebugLog.recent:
		if entry.begins_with("ERROR"): failures+=1
	print("RIVER_DETAIL_RENDER_TEST: ",failures," failures")
	quit(failures)
