extends SceneTree
var viewport: SubViewport
var app
const OUT="res://../review/water-system/"
func _init() -> void: run.call_deferred()
func capture(label: String) -> void:
	app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
	for i in range(4): await process_frame
	RenderingServer.force_draw()
	viewport.get_texture().get_image().save_png(OUT+label+".png")
	print("CAPTURED ",label)
func run() -> void:
	root.mode=Window.MODE_WINDOWED; root.size=Vector2i(1500,1000)
	viewport=SubViewport.new(); viewport.size=Vector2i(1500,1000); viewport.own_world_3d=true; viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS; root.add_child(viewport)
	app=load("res://scenes/main.tscn").instantiate(); viewport.add_child(app)
	app.speed=0; app.set_process(false); app.set_physics_process(false)
	var w:WorldState=app.simulation._world; w.needs_enabled=false; w.research.cheat_unlock_all=true
	for r in w.resources:
		if Rect2i(25,30,14,16).has_point(r.cell): r.quantity=0; r.exhausted=true
	w.rebuild_navigation()
	w.surface_water.advance(15,100)
	w.GameWater.sync_wet(w)
	var error:=w.placement_error("water_wheel",Vector2i(28,35),0,-1,true)
	if not error.is_empty(): push_error(error); quit(1); return
	var wheel=w.place_building("water_wheel",Vector2i(28,35),0,true)
	w.industry.tick(w)
	w.elapsed=9*3600
	if not wheel.stats.get("power_running",false): push_error("wheel not operating: "+wheel.status); quit(1); return
	# Use the live building/operating-state mapping, not a painted visual plume.
	for i in range(150): w.GameWater.advance(w,120)
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_lighting(2)
	app.camera_controller.input_blocked=true; app.camera_controller.height_sampler=Callable(); app.ui.hide(); app.view.selection.hide()
	app.camera_target=wheel.world_position()+Vector3(-1,0.5,0); app.distance=22; app.yaw=-2.3; app.tilt=0.65; app._update_camera()
	await capture("11-game-wheel")
	app.camera_target=Vector3(51,0,92); app.distance=65; app.yaw=-1.1; app.tilt=0.8; app._update_camera()
	await capture("12-game-river")
	app.ui.show()
	app.water_panel=preload("res://scripts/water/game_water_panel.gd").new(); app.water_panel.game=app; app.ui.add_child(app.water_panel)
	app.water_panel._process(1)
	await capture("13-game-controls")
	var q=w.surface_water.quality
	print("GAME_CAPTURE: running water wheel; water budget ",w.surface_water.balance_error(),"; sediment budget ",q.balance_error())
	app.free(); quit()
