extends SceneTree
const OUT="/private/tmp/rebirth-water-wheel/"
var app
func _init() -> void: run.call_deferred()
func capture(name:String) -> void:
	for i in range(8): await process_frame
	RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png(OUT+name+".png")
func run() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	root.size=Vector2i(1920,1080); root.content_scale_size=Vector2i(1920,1080)
	root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed=0; app.set_process(false); app.set_physics_process(false)
	var w:WorldState=app.simulation._world; w.needs_enabled=false; w.research.cheat_unlock_all=true
	var region:=Rect2i(25,30,22,20)
	for resource in w.resources:
		if region.has_point(resource.cell): resource.quantity=0; resource.exhausted=true
	for y in range(region.position.y,region.end.y):
		for x in range(region.position.x,region.end.x): w.terrain_heights.erase(Vector2i(x,y))
	w.rebuild_navigation()
	var placed:Array=[]
	for record in [["water_wheel",Vector2i(28,35)],["electric_turbine",Vector2i(31,35)]]:
		var error:=w.placement_error(record[0],record[1],0,-1,true)
		if not error.is_empty(): push_error(str(record)+error); quit(1); return
		placed.append(w.place_building(record[0],record[1],0,true))
	w.industry.tick(w); w.elapsed=9*3600
	var wheel:BuildingData=placed[0]
	var failures:=0
	if not wheel.stats.power_running: failures+=1; push_error("Wheel not running: "+wheel.status)
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_lighting(1)
	app.shadow_settings.lighting_look="balanced"; app.shadow_settings.apply_to(app.view,30)
	app.camera_controller.input_blocked=true; app.camera_controller.height_sampler=Callable(); app.ui.hide(); app.view.selection.hide()
	app.camera_target=wheel.world_position()+Vector3(-1.5,.6,0); app.distance=15; app.yaw=-2.35; app.tilt=.42; app._update_camera()
	var model=app.view.building_nodes[wheel.id].find_child("DetailedPower_water_wheel",true,false)
	if model==null or model.find_child("WheelFroth",true,false)==null: failures+=1; push_error("Froth missing")
	# Twelve frames a fifth of a paddle pitch apart (enough for a looping preview), then the same wheel stopped.
	for frame in range(12):
		model.sync_power(.9+frame*.04,true)
		await capture("froth-frame-%d"%frame)
	model.sync_power(1.05,false)
	await capture("wheel-stopped")
	app.camera_target=wheel.world_position()+Vector3(0,1,0); app.distance=30; app.yaw=-.65; app.tilt=.45; app._update_camera()
	model.sync_power(1.1,true)
	await capture("wheel-strategy-view")
	print("WATER_WHEEL_RENDER_TEST: %d failures"%failures); quit(1 if failures else 0)
