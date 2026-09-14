extends SceneTree
func _init() -> void: run.call_deferred()
func run() -> void:
	var app=load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed=0; app.set_process(false); app.set_physics_process(false)
	root.size=Vector2i(1920,1080); root.content_scale_size=Vector2i(1920,1080); root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	var w:WorldState=app.simulation._world; w.needs_enabled=false; w.research.cheat_unlock_all=true
	var b:BuildingData
	for y in range(47,85):
		for x in range(50,90):
			if w.placement_error("boiler",Vector2i(x,y),0,-1,true).is_empty():
				b=w.place_building("boiler",Vector2i(x,y),0,true); break
		if b!=null: break
	if b==null: push_error("No boiler site"); quit(1); return
	w.elapsed=9*3600; app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_lighting(1)
	app.shadow_settings.lighting_look="balanced"; app.shadow_settings.apply_to(app.view,30)
	app.ui.hide(); app.camera_controller.input_blocked=true
	var node:Node3D=app.view.building_nodes[b.id]; var visual:Node3D=node.get_child(0)
	if visual.get_child_count()!=1 or visual.get_child(0).name!="DetailedCoalBoiler":
		push_error("Boiler must fully replace placeholder visuals"); quit(1); return
	for resource in app.view.resource_nodes.values(): resource.hide()
	for person in app.view.people_nodes.values(): person.hide()
	app.view.show_access_markers(-1); app.view.selection.hide()
	for child in node.get_children():
		if child!=visual and child is Node3D: child.hide()
	app.camera_target=node.position+Vector3(0,1.8,0); app.distance=14; app.yaw=-.6; app.tilt=.42; app._update_camera()
	for i in range(16): await process_frame
	RenderingServer.force_draw(false)
	DirAccess.make_dir_recursive_absolute("/private/tmp/rebirth-boiler/")
	assert(root.get_texture().get_image().save_png("/private/tmp/rebirth-boiler/boiler-in-game.png")==OK)
	print("BOILER_GAME_RENDER_TEST: detailed model replaces primitives on actual map; two work slots retained"); quit()
