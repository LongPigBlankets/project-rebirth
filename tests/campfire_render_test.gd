extends SceneTree
const Fire=preload("res://scripts/campfire_model.gd")
var app
var checks:=0
var failures:=0
const OUT="/private/tmp/rebirth-campfire/"
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func capture(label:String) -> void:
	for node in app.view.people_nodes.values(): node.hide()
	app.view.selection.hide(); app.view.show_access_markers(-1)
	for node in app.view.building_nodes.values():
		for i in range(1,node.get_child_count()):
			if node.get_child(i) is Node3D: node.get_child(i).hide()
	for i in range(8): await process_frame
	RenderingServer.force_draw(false)
	expect(root.get_texture().get_image().save_png(OUT+label+".png")==OK,"Capture saved")
func run() -> void:
	var fire:=Fire.new(); var camera:=Camera3D.new()
	root.add_child(fire); root.add_child(camera); camera.current=true
	for distance in [10,29,30,31,33,50,74,75,76,78,110,76,72,31,27]:
		camera.position=Vector3(0,1,distance); camera.look_at(Vector3(0,.5,0))
		for i in range(4): await process_frame
		RenderingServer.force_draw(false)
		expect(root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_OBJECTS_IN_FRAME)==4,"One base LOD plus one flame frame")
	# Actual real-time _process reaches more than one authored frame.
	var seen:Dictionary={}
	var until:int=Time.get_ticks_msec()+700
	while Time.get_ticks_msec()<until:
		await process_frame; seen[fire.frame_index]=true
	expect(seen.size()==5,"Live real-time loop visits all five frames")
	camera.position=Vector3(0,1,10); camera.look_at(Vector3(0,1,100))
	for i in range(6): await process_frame
	expect(not fire.is_processing(),"Off-screen fire stops animation callbacks")
	fire.queue_free(); camera.queue_free(); await process_frame
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed=0; app.set_process(false); app.set_physics_process(false)
	root.content_scale_size=Vector2i(1920,1080); root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	var w:WorldState=app.simulation._world; w.needs_enabled=false
	var b:=w.place_building("campfire",Vector2i(54,49),0,true)
	expect(b!=null,"Campfire fixture placed")
	if b==null: quit(1); return
	w.elapsed=9*3600; app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_lighting(1)
	app.shadow_settings.lighting_look="balanced"; app.shadow_settings.apply_to(app.view,20)
	app.ui.hide(); app.camera_controller.input_blocked=true
	for node in app.view.resource_nodes.values(): node.hide()
	for node in app.view.ground_good_nodes.values(): node.hide()
	app.view.map_layer.get_node("Terrain/MeadowTufts").material_override.set_shader_parameter("motion_time",5.)
	var visual:Node3D=app.view.building_nodes[b.id].get_child(0)
	fire=visual.get_node("DetailedCampfire")
	app.camera_target=b.world_position()+Vector3(0,.5,0); app.distance=5; app.yaw=.55; app.tilt=.46; app._update_camera()
	for i in range(6): await process_frame
	fire.set_process(false)
	for i in range(5): fire.show_frame(i); await capture("frame-%d"%i)
	await capture("campfire-day")
	w.elapsed=23*3600; app.simulation.publish(); app._sync_snapshot(); app.view.update_lighting(1)
	await capture("campfire-night")
	b.enabled=false; app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
	expect(not fire.flame.visible and not fire.is_processing(),"Disabled fire extinguishes flame and light")
	await capture("campfire-off")
	b.enabled=true; app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
	expect(fire.flame.visible,"Re-enable restores flame")
	b.under_construction=true; app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
	expect(app.view.building_nodes[b.id].find_child("DetailedCampfire",true,false)==null,"Construction uses scaffold with no fire")
	b.under_construction=false; app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
	expect(app.view.building_nodes[b.id].find_child("DetailedCampfire",true,false)!=null,"Completion reveals animated campfire")
	print("CAMPFIRE_RENDER_TEST: %d checks, %d failures"%[checks,failures])
	app.queue_free(); await process_frame; quit(1 if failures else 0)
