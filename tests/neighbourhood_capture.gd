extends SceneTree
## Run with a renderer and -- --neighbourhood. Only hide UI for review.
const SHOTS=[
	["plan",Vector3(-130,0,370),290.,Vector3(.001,1.,.02),330.],
	["panorama",Vector3(-130,2,377),231.,Vector3(-.27,1.14,1),218.],
	["shopping",Vector3(-214,2,333),61.,Vector3(-.34,.92,1),54.],
	["boulevard",Vector3(-153,1,358),53.,Vector3(.45,.89,1),46.],
	["residential",Vector3(-212,2,392),46.,Vector3(.36,.77,1),41.],
	["freight",Vector3(-56,2,345),63.,Vector3(.36,.81,1),61.],
	["junction",Vector3(-91,2,381),84.,Vector3(-.55,1.,1),73.],
	["approach",Vector3(-109,2,233),215.,Vector3(.17,1.3,1),202.],
	["wrecks",Vector3(-202,1,351),21.,Vector3(-.46,.86,1),26.],
	["works",Vector3(-62,2,365),30.,Vector3(-.35,.77,1),30.],
	["gardens",Vector3(-217,1,378),22.,Vector3(.52,1.35,-1),23.],
	["allotment",Vector3(-164,1,377),18.,Vector3(.55,1.45,-1),21.],
	["fronts",Vector3(-141,1,393),40.,Vector3(-.42,.84,1),39.],
	["avenue",Vector3(-95,2,357),59.,Vector3(-1.25,.91,.56),57.],
	["lights",Vector3(-209,1,359),35.,Vector3(.6,.62,1),35.],
	["southern",Vector3(-124,4,462),120.,Vector3(.28,1.,1),114.],
]
func _init(): run.call_deferred()

func run():
	assert("--neighbourhood" in OS.get_cmdline_user_args())
	var app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	app.set_process(false)
	app.set_physics_process(false)
	root.content_scale_size=Vector2i(2100,1400)
	root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	var world=app.simulation._world
	world.elapsed=10.25*Definitions.SECONDS_PER_HOUR
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	app.view.update_lighting(1)
	for i in 8: await process_frame
	await capture("playing")
	app.ui.hide()
	app.view.selection.hide()
	for label in app.view.find_children("*","Label3D",true,false): label.hide()
	var camera:=Camera3D.new()
	root.add_child(camera)
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.current=true
	for shot in SHOTS:
		camera.size=shot[2]
		camera.position=shot[1]+shot[3].normalized()*shot[4]
		camera.look_at(shot[1])
		await capture(shot[0])
	app.queue_free()
	for i in 5: await process_frame
	quit()

func capture(label:String):
	for i in 6: await process_frame
	RenderingServer.force_draw(false)
	var file:="res://test-results/%s.jpg"%label
	print(file," ",root.get_texture().get_image().save_jpg(file,.97))
