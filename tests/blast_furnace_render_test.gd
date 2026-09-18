extends SceneTree
const OUT="/private/tmp/rebirth-blast-furnace/"
var app
var failures:=0
func _init() -> void: run.call_deferred()
func capture(label:String) -> void:
	for i in range(10): await process_frame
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
	var furnace:BuildingData=w.place_building("furnace",Vector2i(40,30),0,true)
	var vent:BuildingData=w.place_building("rudimentary_ventilation",Vector2i(46,30),0,true)
	if furnace==null or vent==null: push_error("Fixture placement failed"); quit(1); return
	vent.inventory_buffers.car_engine=1; w.industry.rebuild(w); w.industry.tick(w)
	w.elapsed=9*3600; app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_lighting(1)
	app.shadow_settings.lighting_look="balanced"; app.shadow_settings.apply_to(app.view,30)
	app.camera_controller.input_blocked=true; app.camera_controller.height_sampler=Callable(); app.ui.hide(); app.view.selection.hide()
	for node in app.view.resource_nodes.values(): node.hide()
	for node in app.view.people_nodes.values(): node.hide()
	for node in app.view.ground_good_nodes.values(): node.hide()
	app.view.show_access_markers(-1)
	app.camera_target=furnace.world_position()+Vector3(1.2,3.8,0); app.distance=28; app.yaw=-.68; app.tilt=.34; app._update_camera()
	await capture("furnace-front")
	app.camera_target=furnace.world_position()+Vector3(1.0,3.8,0); app.distance=28; app.yaw=2.3; app.tilt=.34; app._update_camera()
	await capture("furnace-rear")
	app.camera_target=furnace.world_position()+Vector3(0,4.0,.25); app.distance=25; app.yaw=-.45; app.tilt=.30; app._update_camera()
	await capture("furnace-enclosed-lift")
	app.camera_target=furnace.world_position()+Vector3(1.4,7.2,.3); app.distance=12; app.yaw=-.85; app.tilt=.45; app._update_camera()
	await capture("furnace-top-feed")
	app.camera_target=furnace.world_position()+Vector3(5.3,3.5,0); app.distance=21; app.yaw=.7; app.tilt=.35; app._update_camera()
	await capture("furnace-connection")
	app.camera_target=furnace.world_position()+Vector3(1.3,2.8,0); app.distance=60; app.yaw=-.68; app.tilt=.5; app._update_camera()
	await capture("furnace-medium")
	app.distance=110; app._update_camera(); await capture("furnace-far")
	app.distance=25; app._update_camera(); app.ui.show(); app._select("building",furnace.id); app._refresh_live_details()
	if not app.live_details.text.contains("Airflow: 6.0"): failures+=1
	if not app.live_details.text.contains(vent.display_name): failures+=1
	await capture("furnace-inspector")
	print("BLAST_FURNACE_RENDER_TEST: %d failures"%failures); quit(1 if failures else 0)
