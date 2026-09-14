extends SceneTree
var failures:=0
func expect(ok: bool,label: String) -> void:
	if not ok:
		failures+=1
		push_error(label)
func _init() -> void: run.call_deferred()
func capture(name: String) -> void:
	await process_frame
	RenderingServer.force_draw(false)
	expect(root.get_texture().get_image().save_png("res://test-results/"+name+".png")==OK,"Capture saved")
func run() -> void:
	var app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	await process_frame
	var w: WorldState=app.simulation._world
	w.needs_enabled=false
	var workshop:=w.place_building("workshop",Vector2i(54,42),0)
	var tent:=w.place_building("tent",Vector2i(54,49),0)
	expect(workshop!=null and tent!=null,"QA buildings placed")
	if workshop==null or tent==null:
		quit(1)
		return
	for i in range(4): w.assign(w.settlers[i],"Work",workshop.id)
	w.advance(1200)
	var sleeper:=w.settlers[4]
	w.Needs.interrupt(w,sleeper,"sleep")
	sleeper.position=Definitions.tile_center(sleeper.need_target)
	sleeper.path.clear()
	w.Needs.service(w,sleeper)
	app.simulation.publish()
	app._sync_snapshot()
	app.view.refresh_buildings()
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	expect(not app.view.people_nodes[sleeper.id].visible,"Sleeping settler disappears inside tent")
	for child in app.view.people_nodes[sleeper.id].get_children():
		if child is StaticBody3D: expect(child.collision_layer==0,"Sleeping settler cannot be picked in world")
	app.camera_target=workshop.world_position()+Vector3(0,0,6)
	app.distance=32
	app._update_camera()
	await capture("20-work-slots-and-tent")
	var scout:=w.settlers[1]
	w.assign(scout,"Idle")
	scout.position=Definitions.tile_center(Vector2i(5,2))
	app.camera_target=Definitions.tile_center(Vector2i(2,2))
	app.distance=24
	app._update_camera()
	w.Access.discover(w)
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	expect(app.view.seen_caches.has("northwest_tools"),"Discovery creates the light-flash effect")
	expect(w.ground_goods.size()>0,"Discovered tools are visible physical goods")
	await capture("21-exploration-cache-flash")
	print("SITE_ACCESS_RENDER_TESTS: %d failures"%failures)
	quit(1 if failures else 0)
