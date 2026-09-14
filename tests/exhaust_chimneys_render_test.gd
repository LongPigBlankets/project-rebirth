extends SceneTree
const OUT="/private/tmp/rebirth-chimneys/"
var app
var failures:=0
func _init() -> void: run.call_deferred()
func capture(label:String) -> void:
	for i in range(12): await process_frame
	RenderingServer.force_draw(false)
	if root.get_texture().get_image().save_png(OUT+label+".png")!=OK: failures+=1
func run() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed=0; app.set_process(false); app.set_physics_process(false)
	root.content_scale_size=Vector2i(1920,1080); root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	var w:WorldState=app.simulation._world; w.needs_enabled=false; w.research.cheat_unlock_all=true
	var region:=Rect2i(34,23,30,29)
	for r in w.resources:
		if region.has_point(r.cell): r.quantity=0; r.exhausted=true
	for y in range(region.position.y,region.end.y):
		for x in range(region.position.x,region.end.x): w.terrain_heights.erase(Vector2i(x,y))
	w.rebuild_navigation()
	var old:BuildingData=w.place_building("exhaust_tower",Vector2i(40,28),0,true)
	var modern:BuildingData=w.place_building("exhaust_chimneys",Vector2i(45,28),0,true)
	var vent:BuildingData=w.place_building("rudimentary_ventilation",Vector2i(45,31),0,true)
	if old==null or modern==null or vent==null: push_error("Unable to stage exhausts"); quit(1); return
	w.industry.rebuild(w)
	if w.industry.connected(w,vent,"exhaust")!=modern: failures+=1
	w.industry.tick(w) # Publish normal per-tick status and connection feedback.
	w.elapsed=9*3600; app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_lighting(1)
	app.shadow_settings.lighting_look="balanced"; app.shadow_settings.apply_to(app.view,30)
	app.camera_controller.input_blocked=true; app.camera_controller.height_sampler=Callable(); app.ui.hide(); app.view.selection.hide()
	for node in app.view.resource_nodes.values(): node.hide()
	for node in app.view.people_nodes.values(): node.hide()
	for node in app.view.ground_good_nodes.values(): node.hide()
	app.view.show_access_markers(-1)
	app.camera_target=(old.world_position()+modern.world_position())*.5+Vector3(0,4.4,0)
	app.distance=32; app.yaw=-.38; app.tilt=.30; app._update_camera()
	await capture("comparison")
	app.camera_target=modern.world_position()+Vector3(0,4.7,0); app.distance=24; app.yaw=-.65; app.tilt=.28; app._update_camera()
	await capture("chimneys-close")
	app.camera_target=modern.world_position()+Vector3(0,2.4,1); app.distance=15; app.yaw=.65; app.tilt=.3; app._update_camera()
	await capture("chimneys-inlet")
	app.camera_target=modern.world_position()+Vector3(0,4.0,0); app.distance=64; app.yaw=-.6; app.tilt=.5; app._update_camera()
	await capture("chimneys-medium")
	app.distance=110; app._update_camera(); await capture("chimneys-far")
	app.distance=28; app._update_camera(); app.ui.show(); app._select("building",modern.id); app._refresh_live_details()
	if not app.live_details.text.contains("This building doesn't need workers"): failures+=1
	if not app.live_details.text.contains(vent.display_name): failures+=1
	await capture("chimneys-inspector")
	print("EXHAUST_CHIMNEYS_RENDER_TEST: %d failures"%failures); quit(1 if failures else 0)
