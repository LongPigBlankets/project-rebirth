extends SceneTree
const OUT="/private/tmp/rebirth-condenser-game/"
var app
func _init() -> void: run.call_deferred()
func capture(label:String) -> void:
	for i in range(12): await process_frame
	RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png(OUT+label+".png")
func run() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed=0; app.set_process(false); app.set_physics_process(false)
	root.content_scale_size=Vector2i(1920,1080); root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	var w:WorldState=app.simulation._world; w.needs_enabled=false; w.research.cheat_unlock_all=true
	var region:=Rect2i(36,25,20,18)
	for r in w.resources:
		if region.has_point(r.cell): r.quantity=0; r.exhausted=true
	for y in range(region.position.y,region.end.y):
		for x in range(region.position.x,region.end.x): w.terrain_heights.erase(Vector2i(x,y))
	w.rebuild_navigation()
	var b:=w.place_building("retort",Vector2i(40,30),0,true)
	if b==null: push_error("Retort placement fixture failed"); quit(1); return
	var condenser:=w.place_building("condenser",Vector2i(44,30),0,true)
	var valve:=w.place_building("coolant_valve",Vector2i(44,33),0,true)
	if condenser==null or valve==null: push_error("Cooling module fixture failed"); quit(1); return
	w.industry.tick(w); w.elapsed=9*3600
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_lighting(1)
	app.shadow_settings.lighting_look="balanced"; app.shadow_settings.apply_to(app.view,30)
	app.camera_controller.input_blocked=true; app.camera_controller.height_sampler=Callable(); app.ui.hide(); app.view.selection.hide()
	for node in app.view.resource_nodes.values(): node.hide()
	for node in app.view.people_nodes.values(): node.hide()
	app.camera_target=b.world_position()+Vector3(4,1.9,2); app.distance=30; app.yaw=-2.60; app.tilt=.52; app._update_camera()
	if app.view.building_nodes[b.id].find_child("CopperRetort",true,false)==null: push_error("Missing in-game retort"); quit(1); return
	await capture("mixed-metal-compound-in-game")
	app.ui.show(); app._select("building",condenser.id); app._refresh_live_details()
	if not app.live_details.text.contains("processing not configured"): push_error("Missing prototype feedback"); quit(1); return
	await capture("steel-condenser-inspector")
	print("CONDENSER_GAME_RENDER_TEST: completed"); quit()
