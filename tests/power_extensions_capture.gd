extends SceneTree
const Works=preload("res://scripts/craft_works_view.gd")
const DIR="res://art_source/industrial_cores/large/power/extensions/"

func _init() -> void:
	show_plant.call_deferred()

func show_plant() -> void:
	var camera:=Camera3D.new()
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.keep_aspect=Camera3D.KEEP_WIDTH
	root.add_child(camera)
	var sky:=WorldEnvironment.new()
	sky.environment=Environment.new()
	sky.environment.background_mode=Environment.BG_COLOR
	sky.environment.background_color=Color("d8d6d3")
	sky.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	sky.environment.ambient_light_color=Color("dddfe4")
	sky.environment.ambient_light_energy=.77
	root.add_child(sky)
	var sun:=DirectionalLight3D.new()
	sun.rotation=Vector3(-1.,-.51,0)
	sun.light_energy=1.81
	sun.shadow_enabled=true
	sun.directional_shadow_max_distance=370
	root.add_child(sun)
	var upgraded:="g2" in OS.get_cmdline_user_args()
	var dir:="res://art_source/industrial_cores/large/power_g2/" if upgraded else DIR
	for key in ["core","ES","WS","EN","WN"]:
		var b:=BuildingData.new()
		b.kind={"core":("gas_power_plant_g2" if upgraded else "gas_power_plant_g1"),"WS":Definitions.STEAM_BLOCK,"ES":Definitions.HEAT_RECOVERY,"EN":Definitions.EXHAUST_TREATMENT,"WN":Definitions.CONDITIONER}[key]
		var base:=Node3D.new()
		root.add_child(base)
		if key=="core": b.stats.stack_generator=not upgraded
		else:
			b.stats.bay=key
			b.stats.divert_exhaust=true
			base.position=Vector3(-40 if key[0]=="W" else 40,0,-30 if key[1]=="N" else 30)
			if key[0]=="W": base.rotation.y=PI
		Works.build(base,b)
		b.operation_working=true
		Works.sync(base,b,.25)
		if upgraded and key=="core":
			await capture(camera,dir+"godot.png",Vector3(0,23,0),Vector3(1.16,.58,1),158.)
			await capture(camera,dir+"godot-grid.png",Vector3(-2.5,22.5,-54.5),Vector3(-.479,.357,-1),96.)
			b.stats.stack_generator=true
			Works.sync(base,b,.0)
	for shot in [["generator",Vector3(12.6,5,-1.3),Vector3(.34,1.27,1),26.],["full",Vector3(0,12,0),Vector3(.58,1.36,1),282.],["rear",Vector3(31,15,-17),Vector3(.85,.73,-1),168.],["scrubber",Vector3(41,19,-29),Vector3(.65,.74,.96),140.]]:
		await capture(camera,dir+shot[0]+".png",shot[1],shot[2],shot[3])
	quit()

func capture(camera:Camera3D,path:String,focus:Vector3,direction:Vector3,width:float) -> void:
	camera.size=width
	camera.position=focus+direction*135
	camera.look_at(focus)
	await process_frame
	for i in 3: RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png(path)
