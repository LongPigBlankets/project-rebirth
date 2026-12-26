extends SceneTree
const Farm=preload("res://scripts/industrial_farm_view.gd")
func _init(): go.call_deferred()
func go():
	var camera=Camera3D.new()
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.keep_aspect=Camera3D.KEEP_WIDTH
	camera.size=121
	root.add_child(camera)
	camera.position=Vector3(13,63,58)
	camera.look_at(Vector3(0,1,0))
	var sky=WorldEnvironment.new()
	sky.environment=Environment.new()
	sky.environment.background_mode=Environment.BG_COLOR
	sky.environment.background_color=Color("c2c5bd")
	sky.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	sky.environment.ambient_light_color=Color("dddfe4")
	sky.environment.ambient_light_energy=.65
	root.add_child(sky)
	var sun=DirectionalLight3D.new()
	sun.rotation=Vector3(-.94,-.68,0)
	sun.light_energy=1.76
	sun.shadow_enabled=true
	sun.directional_shadow_max_distance=186
	root.add_child(sun)
	var w=WorldState.new()
	for kind in Definitions.INDUSTRIAL_FARMS:
		var b=BuildingData.new()
		b.kind=kind
		b.current_recipe=kind+("_grains_base" if kind.ends_with("1") else "_corn_base")
		var n=Node3D.new()
		root.add_child(n)
		Farm.build(n,b)
		b.progress=920
		Farm.sync(n,b,w,.01)
		await process_frame
		for i in 3:RenderingServer.force_draw(false)
		print("Capturing ",kind)
		root.get_texture().get_image().save_png("res://art_source/production_pass/industrial_farm/"+kind+"_godot.png")
		n.queue_free()
		await process_frame
	quit()
