extends SceneTree
## Render the same forests at two distances, from upper slopes to sea.
const VIEWS:=[
	["foothills",-1190,6820,-.98,580.],
	["valley",-240,-3120,.55,360.],
	["lower",-1370,2640,-.12,220.],
	["hillside",-1040,-1190,.68,380.],
	["middle",-1660,7920,1.2,210.],
	["pine",-1220,-1160,.62,175.],
	["high",-1550,3490,1.55,250.],
	["snow",-1625,2037,1.75,360.],
	["bands",-1270,-4050,1.1,610.],
	["ridge",-1114,4161,-.56,505.],
	["river",1990,-560,1.3,315.],
	["bank",4060,350,.3,236.],
	["bend",2820,4780,-1.1,515.],
	["hill",-160,2130,-1.3,475.],
	["plateau",4010,-1090,.2,420.],
	["coast",570,-9250,.16,495.],
	["estuary",-3330,-8420,-.62,600.],
	["plain",2240,-2730,.25,550.],
	["mixed",-1370,2640,1.8,82.],
	["needles",-1220,-1160,1.36,79.],
	["water",4060,350,.58,104.],
	["pass",3853,-3139,.76,285.],
]

func _init() -> void:
	run.call_deferred()

func run() -> void:
	var app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	for child in app.get_children():
		if child is CanvasLayer: child.visible=false
	app.simulation._world.elapsed=12.*3600.
	app.view.lighting.rain_override=0.
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_lighting(1)
	var args:=OS.get_cmdline_user_args()
	for view in VIEWS:
		if args.size()>1 and not args.has(view[0]): continue
		var point:=Definitions.Extent.placed(Vector2(view[1],view[2]))
		app.camera_controller.survey(point,view[3],.86 if view[4]>160. else .57,view[4])
		for frame in 5:
			await process_frame
			RenderingServer.force_draw(false)
		print("Woodland ",view[0]," ",point)
		if root.get_texture().get_image().save_png(args[0].path_join(view[0]+".png"))!=OK:
			quit(1)
			return
	app.queue_free()
	await process_frame
	quit()
