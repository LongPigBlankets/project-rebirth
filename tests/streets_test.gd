extends SceneTree
const Plan=preload("res://scripts/street_plan.gd")
const View=preload("res://scripts/street_view.gd")
const SAMPLES=[Vector4i(37,3,36,1),Vector4i(37,9,36,2),Vector4i(37,17,36,4),Vector4i(37,29,36,6)]

func _init():
	run.call_deferred()

func run():
	var parts:=Plan.pieces()
	var coverage:={}
	for part in parts:
		var r:Rect2i=part.area
		for y in range(r.position.y,r.end.y):
			for x in range(r.position.x,r.end.x):
				var tile:=Vector2i(x,y)
				assert(not coverage.has(tile),str(tile))
				coverage[tile]=true
	for area in Plan.regions():
		for y in range(area.position.y,area.end.y):
			for x in range(area.position.x,area.end.x): assert(coverage.has(Vector2i(x,y)))
	for i in Plan.LANES.size():
		var spec:=preload("res://scripts/bridge_layout.gd").spec(["bridge","bridge_g2","bridge_g3","bridge_g4"][i])
		assert(spec.lanes*4==Plan.area(SAMPLES[i]).size.y*2)
	var roads:=View.new()
	roads.build(SAMPLES)
	assert(roads.lamps==2 and roads.drains>=26)
	print("Street mesh ",roads.get_node("StreetFurniture").mesh.get_faces().size()/3," triangles, ",coverage.size()," road tiles")
	if DisplayServer.get_name()=="headless":
		roads.free()
		quit()
		return
	var app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	app.set_process(false)
	app.ui.hide()
	var world=app.simulation._world
	world.elapsed=10.25*Definitions.SECONDS_PER_HOUR
	world.terrain_heights.clear()
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_lighting(1)
	app.view.frontier_view.hide()
	for node in app.view.resource_nodes.values(): node.hide()
	for label in app.view.find_children("*","Label3D",true,false): label.hide()
	var terrain=app.view.map_layer.get_node("Terrain")
	terrain.street_regions=Plan.regions(SAMPLES)
	if terrain.has_method("update_terrain"): terrain.update_terrain(app.state)
	terrain.update_clearings(app.state)
	terrain.add_child(roads)
	var camera:=Camera3D.new()
	root.add_child(camera)
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.current=true
	root.content_scale_size=Vector2i(1800,1200)
	root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	for frame in [["roads",Vector3(110,0,44),78.,Vector3(-.13,1.53,1.)],["lights",Vector3(111,1,70),25.,Vector3(.44,.78,1.)]]:
		camera.size=frame[2]
		camera.position=frame[1]+frame[3].normalized()*64.
		camera.look_at(frame[1])
		for i in 8: await process_frame
		RenderingServer.force_draw(false)
		var file:="res://test-results/%s.jpg"%frame[0]
		print(file," ",root.get_texture().get_image().save_jpg(file,.97))
	quit()
