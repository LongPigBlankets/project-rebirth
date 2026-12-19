extends SceneTree
var app: Node3D
var failures:=0

func check(ok: bool, label: String) -> void:
	if not ok:
		failures+=1
		push_error(label)

func _init() -> void:
	_run.call_deferred()

func capture(label: String) -> void:
	await process_frame
	if DisplayServer.get_name()=="headless": return
	RenderingServer.force_draw(false)
	check(root.get_texture().get_image().save_png("res://test-results/"+label+".png")==OK,"Capture saved")

func _run() -> void:
	app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	app.simulation._world.needs_enabled=false
	await process_frame
	await physics_frame
	for deposit in app.simulation._world.resources:
		if deposit.get("site_type")=="river":
			app.simulation.publish()
			app._sync_snapshot()
			app._select("resource",deposit.id)
			app._focus_selected()
			app.distance=65
			app._update_camera()
			check(app.live_details.text.contains("Capacity  300") and app.live_details.text.contains("2.0 units / day"),"River inspector exposes capacity and recovery")
	await capture("16-river-fishing-and-forest")
	app.ui.visible=false
	app.camera_target=Vector3(23,0,110)
	app.distance=115
	app.yaw=-0.7
	app.tilt=0.7
	app._update_camera()
	await capture("17-west-bank-forest")
	app.ui.visible=true
	var s: SettlerData=app.simulation._world.settlers[0]
	check(app.simulation._world.teleport(s,Vector3(101,0,111)),"Stage pickup on clear ground")
	app.simulation._world._empty_hands(s)
	app.simulation._world.drop_goods("wood",2,Vector2i(52,55))
	var wood_pile_id: int=app.simulation._world.ground_goods[-1].id
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	app.simulation.publish()
	app._sync_snapshot()
	app._select("settler",s.id)
	app.camera_target=Vector3(105,0,111)
	app.distance=25
	app._update_camera()
	await physics_frame
	app.simulation.publish()
	app._sync_snapshot()
	app._context_order(app.camera.unproject_position(Vector3(105,0.4,111)))
	check(s.job=="Pickup" and s.manual_wait,"Actual secondary click orders ground pickup")
	app.simulation._world.advance(600)
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	app.simulation.publish()
	app._sync_snapshot()
	app._refresh_live_details()
	check(s.carried_amount==2 and s.manual_wait and s.path.is_empty(),"Picked-up goods held for instructions")
	check(not app.view.ground_good_nodes[wood_pile_id].visible,"Empty pile disappears")
	for body in app.view.ground_good_nodes[wood_pile_id].get_children():
		if body is StaticBody3D: check(body.collision_layer==0,"Empty pile cannot intercept clicks")
	await capture("18-manual-ground-pickup")
	for other in app.simulation._world.settlers:
		if other!=s: other.manual_wait=true
	var storage=app.simulation._world.place_building("storage",Vector2i(55,53),0,true)
	check(storage!=null,"Storage can be placed for delivery")
	app.simulation.publish()
	app._sync_snapshot()
	app.view.refresh_buildings()
	await physics_frame
	app.simulation.publish()
	app._sync_snapshot()
	app._context_order(app.camera.unproject_position(storage.world_position()+Vector3(0,1,0)))
	check(s.job=="Haul" and not s.manual_wait,"Secondary-click storage releases held goods for delivery")
	app.simulation._world.advance(1200)
	check(s.carried_amount==0 and app.simulation._world.stock.wood==2,"Explicit storage delivery preserves inventory")
	print("SETTLER_FEATURES_RENDER: %d failures; 3 captures"%failures)
	quit(1 if failures else 0)
