extends SceneTree
## In-game views of a saddle, steep road cuts, passing bays and high woodland.
const Trails=preload("res://scripts/mountain_trails.gd")

func _init() -> void:
	run.call_deferred()

func capture(app,label:String,point:Vector2,yaw:float,tilt:float,distance:float) -> void:
	app.camera_controller.survey(point,yaw,tilt,distance)
	for frame in 5:
		await process_frame
		RenderingServer.force_draw(false)
	var path:=OS.get_cmdline_user_args()[0].path_join(label+".png")
	print("Survey ",label," ",point)
	if root.get_texture().get_image().save_png(path)!=OK: quit(1)

func run() -> void:
	var app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	for child in app.get_children():
		if child is CanvasLayer: child.visible=false
	app.simulation._world.elapsed=60.*3600.
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_lighting(1)
	var event:=InputEventKey.new()
	event.physical_keycode=KEY_Y
	event.shift_pressed=true
	event.pressed=true
	app._unhandled_input(event)
	if app.next_wall!=1:
		push_error("Wall survey shortcut failed")
		quit(1)
		return
	var examples:={}
	for patch in Trails.ROADS.get_meta("walls").values():
		for wall in patch:
			if not examples.has(wall.road): examples[wall.road]=wall.rows
	for road in [0,1,5,12,13,19,21,26,-201]:
		var points:PackedFloat32Array=examples[road]
		var i:=(points.size()/7/2)*7
		var p:=Vector2(points[i],points[i+2])
		var aim:=atan2(-points[i+4],-points[i+5])
		await capture(app,"wall%d"%road,p,aim+.92,.54,39.)
		await capture(app,"approach%d"%road,p,aim-1.14,.92,108.)
	for view in [["woods",Definitions.Extent.placed(Vector2(-363,7472)),.25],["summit",Definitions.Extent.placed(Vector2(1605,3597)),1.2],["fir",Definitions.Extent.placed(Vector2(-1114,4161)),-.56],
			["conifers",Definitions.Extent.placed(Vector2(-1625,2037)),1.75],["upland",Definitions.Extent.placed(Vector2(-746,3636)),-1.2],
			["peak",Definitions.Extent.placed(Vector2(-3804,-4117)),1.92],["slope",Definitions.Extent.placed(Vector2(-2181,1646)),2.95]]:
		await capture(app,view[0],view[1],view[2],.86,245.)
		await capture(app,view[0]+"-wide",view[1],view[2]+.18,.79,545.)
	await capture(app,"detail",Definitions.Extent.placed(Vector2(-373.,-3884.)),-.47,.52,24.)
	await capture(app,"saddle",Definitions.Extent.placed(Vector2(-630.,-3710.)),.45,.96,154.)
	app.queue_free()
	await process_frame
	quit()
