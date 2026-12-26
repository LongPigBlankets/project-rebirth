extends SceneTree

func _init() -> void:
	capture.call_deferred()

func capture() -> void:
	var world:=WorldState.new()
	world.create_map(505)
	world.elapsed=11.75*Definitions.SECONDS_PER_HOUR
	var yard:=world.place_building("marine_g1",Vector2i(-113,-65),1,true)
	if yard==null:
		push_error(world.placement_error("marine_g1",Vector2i(-113,-65),1,-1,true))
		quit(1)
		return
	if DisplayServer.get_name()=="headless":
		quit()
		return
	root.content_scale_size=Vector2i.ZERO
	root.size=Vector2i(1540,1000)
	var view:=WorldView.new()
	root.add_child(view)
	view.build(WorldSnapshot.new(world))
	view.update_lighting(1)
	var terrain=view.map_layer.get_node("Terrain")
	for x in range(-111,-74,5):
		for z in range(-62,46,5):
			if absf(terrain.surface_height(x*2.,z*2.))>.2:
				push_error("Shipworks bank diverges from navigation at "+str(Vector2i(x,z)))
				quit(1)
				return
	for label in view.find_children("*","Label3D",true,false):label.visible=false
	var camera:=Camera3D.new()
	root.add_child(camera)
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.keep_aspect=Camera3D.KEEP_WIDTH
	camera.current=true
	camera.size=282
	var target:=yard.world_position()+Vector3.UP*17
	camera.position=target+Vector3(175,146,212)
	camera.look_at(target)
	for j in 12:await process_frame
	RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png("res://art_source/production_pass/marine/marine_g1_river.png")
	view.free()
	quit()
