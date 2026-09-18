extends SceneTree
const Elevation=preload("res://scripts/terrain_elevation.gd")
var app
var checks:=0
var failures:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)
func _init() -> void: run.call_deferred()
func capture(label: String) -> void:
	for i in range(4): await process_frame
	RenderingServer.force_draw(false)
	expect(root.get_texture().get_image().save_png("/private/tmp/rebirth-hills-"+label+".png")==OK,"Screenshot saved")
func run() -> void:
	app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	var w: WorldState=app.simulation._world
	w.needs_enabled=false
	w.elapsed=9*3600
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_lighting(1)
	app.ui.hide()
	var terrain=app.view.map_layer.get_node("Terrain")
	expect(terrain.get_node("Ground").cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF,"Dense terrain remains excluded from shadow passes")
	expect(terrain.get_node("PlayableHillShadows").mesh.get_faces().size()/3<6000,"Hill-only shadow mesh is cheap")
	for hill in Elevation.HILLS:
		app.camera_target=Definitions.tile_center(Vector2i(hill.center))
		app.distance=95 if hill.height>=4 else 65
		app.tilt=0.5
		app.yaw=0.7
		app._update_camera()
		expect(is_equal_approx(app.camera_controller.target.y,hill.height),"Camera target follows hill height")
		await capture(hill.name.to_lower().replace(" ","-"))
		var terrain_point: Vector3=Definitions.tile_center(Vector2i(hill.center))+Vector3.UP*hill.height
		var projected: Vector2=app.camera.unproject_position(terrain_point)
		var picked: Variant=app._ground_point(projected)
		expect(picked!=null and picked.distance_to(terrain_point)<0.01,"Mouse terrain picking matches rendered hill")
	for deposit in w.resources:
		var node: Node3D=app.view.resource_nodes[deposit.id]
		expect(absf(node.position.y-Elevation.level(w.terrain_heights,deposit.cell))<0.001,"Trees and deposits sit on terrain")
	var tile:=Vector2i(-25,73)
	var fire:=w.place_building("campfire",tile,0)
	expect(fire!=null,"Building can occupy a flat hilltop")
	var s: SettlerData=w.settlers[0]
	s.position=Definitions.tile_center(tile+Vector2i(2,0))
	s.path.clear()
	w.drop_goods("hematite",3,tile+Vector2i(0,2))
	var cart: Dictionary=w.Carts.create(w,tile+Vector2i(2,2))
	app.simulation.publish()
	app._sync_snapshot()
	app.view.refresh_buildings()
	app.view.update_people()
	expect(absf(app.view.building_nodes[fire.id].position.y-6)<0.001,"Building foundation sits at hilltop level")
	for marker in app.view.building_nodes[fire.id].get_node("AccessMarkers").get_children():
		expect(marker.global_position.y>6,"Entry markers sit on the elevated pad")
	expect(absf(app.view.people_nodes[s.id].position.y-6)<0.001,"Settler feet follow hilltop")
	expect(absf(app.view.ground_good_nodes[0].position.y-6.05)<0.001,"Loose goods are not buried below hills")
	expect(absf(app.view.frontier_view.cart_nodes[cart.id].position.y-6)<0.001,"Cart sits on elevated terrain")
	app.camera_target=Definitions.tile_center(tile)
	app.distance=35
	app.tilt=0.6
	app._update_camera()
	await capture("hilltop-entities")
	app.distance=14
	app.tilt=0.4
	app._update_camera()
	expect(app.camera.position.y>=w.walking_surface_height(app.camera.position)+1.99,"Close camera never clips below hillside")
	print("HILLS_RENDER_TEST: %d checks, %d failures"%[checks,failures])
	app.queue_free()
	await process_frame
	quit(1 if failures else 0)
