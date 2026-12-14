extends SceneTree

func _init() -> void: run.call_deferred()

func run() -> void:
	var w := WorldState.new()
	w.create_map(505)
	var area := Rect2i(29,23,33,32)
	for r in w.resources:
		if area.has_point(r.cell):
			r.quantity=0
			r.exhausted=true
	for y in range(area.position.y,area.end.y):
		for x in range(area.position.x,area.end.x):
			w.terrain_heights.erase(Vector2i(x,y))
	var pit := w.place_building("trap",Vector2i(37,36),0,true)
	var field := w.place_building("trap_g2",Vector2i(47,35),0,true)
	if pit==null or field==null:
		push_error("Trap review scene failed to place")
		quit(1)
		return
	w.elapsed=10.8*Definitions.SECONDS_PER_HOUR
	var view:=WorldView.new()
	root.add_child(view)
	view.build(WorldSnapshot.new(w))
	view.update_people()
	view.update_lighting(1)
	for label in view.find_children("*","Label3D",true,false): label.visible=false
	var camera:=Camera3D.new()
	root.add_child(camera)
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.current=true
	root.content_scale_size=Vector2i.ZERO
	root.size=Vector2i(1240,930)
	DirAccess.make_dir_recursive_absolute("res://test-results")
	for entry in [[pit,"g1",5.0,12.0],[field,"g2",14.0,23.0],[pit,"g1_medium",6.0,64.0],[field,"g2_far",17.0,135.0],[field,"night",14.0,23.0]]:
		var b=entry[0]
		var target:Vector3=b.world_position()+Vector3.UP*(-.24 if b==pit else .15)
		camera.size=entry[2]
		camera.position=target+(Vector3(.92,1.32,1) if b==pit else Vector3(.24,1.05,1)).normalized()*float(entry[3])
		camera.look_at(target)
		if entry[1]=="night":
			w.elapsed=22*Definitions.SECONDS_PER_HOUR
			view.state=WorldSnapshot.new(w)
			view.update_lighting(1)
		for i in 12: await process_frame
		RenderingServer.force_draw(false)
		var output:="res://test-results/trap_%s.jpg"%entry[1]
		print(output," ",root.get_texture().get_image().save_jpg(output,.97))
	var lights:Node3D=view.building_nodes[field.id].get_child(0).get_meta("field_lights")
	var active:bool = lights.visible and lights.get_child(-1).multimesh.instance_count==5
	field.stats.sprung=true
	view.state=WorldSnapshot.new(w)
	view.update_people()
	var off := not lights.visible
	pit.hp=0
	view.state=WorldSnapshot.new(w)
	view.update_people()
	var ground:ShaderMaterial=view.map_layer.get_node("Terrain/Ground").material_override
	var restored := not bool(ground.get_shader_parameter("has_pits"))
	print("Five lights ",active,", off when spent ",off,", ground restored ",restored)
	await process_frame
	view.free()
	quit(0 if active and off and restored else 1)
