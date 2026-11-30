extends SceneTree
const Factory=preload("res://scripts/workshop_factory.gd")
const Assembly=preload("res://scripts/module_assembly.gd")
const Covers=preload("res://scripts/workshop_attachment_visual.gd")
var checks:=0
var failures:Array[String]=[]
var vp:SubViewport
var world:Node3D
var camera:Camera3D
var out:String
func expect(ok:bool,label:String)->void:
	checks+=1
	if not ok:failures.append(label);push_error(label)
func _init()->void:run.call_deferred()
func load_model(path:String,industry:String="metallurgy")->Node3D:
	var doc:=GLTFDocument.new();var state:=GLTFState.new();assert(doc.append_from_file(path,state)==OK)
	var model:=doc.generate_scene(state);Factory.configure(model,industry);return model
func snap(label:String,p:Vector3,size:float,target:Vector3)->void:
	camera.position=p;camera.size=size;camera.look_at(target)
	for i in range(10):await process_frame
	RenderingServer.force_draw(false);expect(vp.get_texture().get_image().save_png(out+"/"+label+".png")==OK,"Capture "+label)
func run()->void:
	var args:=OS.get_cmdline_user_args();out=args[1];DirAccess.make_dir_recursive_absolute(out)
	var catalog:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://data/catalog/workshop_attachment_contracts.json"))
	var part_spec:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://docs/asset-workflow/reviews/forge-g3/scoped-contract.json"))
	var model:=load_model(args[0])
	var prior_spec:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://docs/asset-workflow/reviews/forge-g1/scoped-contract.json"))
	expect(part_spec.mount==prior_spec.mount,"G1 mount contract unchanged")
	expect(part_spec.footprint_metres==prior_spec.footprint_metres and part_spec.floor_height==prior_spec.floor_height,"G1 plot and floor unchanged")
	expect(model.find_child("PressRam",true,false)!=null,"Separate press ram group")
	expect(model.find_child("FurnaceDoor",true,false)!=null,"Separate furnace door group")
	check_no_brick(model)
	# All declared sockets and chassis rotations, actual exported meshes and markers.
	for pair in [["advanced_workshop",args[2]],["modern_workshop",args[3]],["advanced_workshop_g4",args[4]]]:
		var host:=load_model(pair[1],"manufacturing");var spec:Dictionary=catalog.hosts[pair[0]]
		for socket in spec.sockets:
			for turn in range(4):
				host.rotation.y=turn*PI/2
				expect(Assembly.validate(host,spec,model,part_spec,socket.id).is_empty(),"Fits "+pair[0]+"/"+socket.id+" rotation "+str(turn))
		var no_extension:=spec.duplicate(true)
		for socket in no_extension.sockets:socket.erase("component_clearances")
		expect(not Assembly.validate(host,no_extension,model,part_spec,"west_south").is_empty(),"Tall stack requires explicit allowance")
		var wrong:=part_spec.duplicate(true);wrong.id="unapproved_room"
		expect(not Assembly.validate(host,spec,model,wrong,"west_south").is_empty(),"Another room cannot borrow Forge allowance")
		host.free()
	vp=SubViewport.new();vp.size=Vector2i(1200,1100);vp.own_world_3d=true;vp.msaa_3d=Viewport.MSAA_4X;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
	world=Node3D.new();vp.add_child(world)
	var env:=WorldEnvironment.new();env.environment=Environment.new();world.add_child(env)
	var sun:=DirectionalLight3D.new();sun.shadow_enabled=true;world.add_child(sun)
	var lighting=preload("res://scripts/lighting_controller.gd").new();lighting.configure(env.environment,sun);lighting.update(12,1)
	var floor:=MeshInstance3D.new();var plane:=PlaneMesh.new();plane.size=Vector2(200,200);floor.mesh=plane
	var mat:=StandardMaterial3D.new();mat.albedo_color=Color(.32,.39,.34);mat.roughness=1;floor.material_override=mat;world.add_child(floor)
	camera=Camera3D.new();world.add_child(camera);camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.current=true;world.add_child(model)
	await snap("standalone",Vector3(9,8,14),10.2,Vector3(0,3.6,2))
	await snap("rear",Vector3(-9,7,-11),10.2,Vector3(0,3.6,2))
	await snap("chimney",Vector3(5,9,11),5.0,Vector3(-1.35,6.35,3.25))
	await snap("roof-ducts",Vector3(7,8,11),6.5,Vector3(0,4.2,2.8))
	await snap("roof-ducts-rear",Vector3(-6,7,-8),6.5,Vector3(0,4.2,2.8))
	await snap("skylight",Vector3(6,8,-7),5.8,Vector3(0,3.4,1.25))
	var roof:=model.find_child("Roof",true,false) as Node3D;roof.hide()
	await snap("cutaway",Vector3(8,7,13),6.1,Vector3(0,1.65,2))
	await snap("hearth",Vector3(2.9,2.8,5.5),3.7,Vector3(-.85,1.25,2.1))
	await snap("blower",Vector3(-3,3,-1),4.5,Vector3(-.6,1.3,1.8))
	await snap("furnace",Vector3(2,5,.7),3.5,Vector3(-1.1,1.80,2.15))
	await snap("press",Vector3(5,4,7),4.3,Vector3(1.12,1.65,2.0))
	roof.show()
	await snap("standalone",Vector3(9,8,14),10.2,Vector3(0,3.6,2))
	var samples:Array[float]=[];var last:=Time.get_ticks_usec()
	for i in range(60):
		await process_frame
		var now:=Time.get_ticks_usec();samples.append((now-last)/1000.0);last=now
	samples.sort();RenderingServer.force_draw(false)
	var visible:=vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)
	var global_visible:=RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
	model.hide()
	for i in range(10):await process_frame
	RenderingServer.force_draw(false)
	var hidden:=vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)
	var global_hidden:=RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
	var cost:={"visible_draw_call_delta":(visible-hidden if visible>hidden else (global_visible-global_hidden if global_visible>global_hidden else null)),"viewport_draw_calls":[visible,hidden],"global_draw_calls":[global_visible,global_hidden],"scene_frame_p50_ms":samples[30],"scene_frame_p95_ms":samples[57],"scope":"Static Compatibility scene, includes scene/vsync; not isolated GPU cost"}
	model.show();world.remove_child(model)
	for pair in [["advanced_workshop",args[2],"mounted-g2"],["modern_workshop",args[3],"mounted-g3"],["advanced_workshop_g4",args[4],"mounted-g4"]]:
		var host:=load_model(pair[1],"manufacturing");world.add_child(host);var spec:Dictionary=catalog.hosts[pair[0]]
		var part:=model.duplicate() as Node3D
		expect(Assembly.mount(host,spec,part,part_spec,"west_south").is_empty(),"Mount "+pair[0])
		expect(Covers.set_open(host,spec,"west_south",true),"Remove bay cover")
		var collar:=Covers.add_collar(host,spec,"west_south");expect(collar!=null,"Setback collar created")
		expect(part.find_child("Mount",true,false).global_position.is_equal_approx(Vector3(-4,.3,2)),"Mount floor aligned")
		expect(not Assembly.validate(host,spec,model,part_spec,"west_south").is_empty(),"Occupied socket rejects second room")
		await snap(pair[2],Vector3(-16,13,17),17.2,Vector3(-1.8,2.8,0))
		if pair[0]=="advanced_workshop":
			part.find_child("Roof",true,false).hide()
			await snap("mounted-cutaway",Vector3(-16,11,16),14.8,Vector3(-2,2.3,.5))
			await snap("door-collar",Vector3(-6,3.4,7),4.7,Vector3(-4.2,1.4,2))
		host.queue_free();await process_frame
	model.free()
	var prior:=load_model(args[5]);world.add_child(prior)
	await snap("g1",Vector3(9,8,14),10.2,Vector3(0,3.6,2))
	prior.find_child("Roof",true,false).hide()
	await snap("g1-cutaway",Vector3(8,7,13),6.1,Vector3(0,1.65,2))
	prior.queue_free();await process_frame
	var previous:=load_model(args[6]);world.add_child(previous)
	await snap("g2",Vector3(9,8,14),10.2,Vector3(0,3.6,2))
	previous.find_child("Roof",true,false).hide()
	await snap("g2-cutaway",Vector3(8,7,13),6.1,Vector3(0,1.65,2))
	previous.queue_free();await process_frame
	var f:=FileAccess.open(out+"/review-checks.json",FileAccess.WRITE);f.store_string(JSON.stringify({"passed":failures.is_empty(),"checks":checks,"failures":failures,"runtime":cost},"\t"));f.close()
	print("FORGE_G3_REVIEW: %d checks, %d failures"%[checks,failures.size()]);quit(1 if not failures.is_empty() else 0)

func check_no_brick(node:Node)->void:
	if node is MeshInstance3D:
		for i in range(node.mesh.get_surface_count()):
			var mat:Material=node.mesh.surface_get_material(i)
			expect(not "brick" in mat.resource_name.to_lower(),"No brick surface in "+str(node.name))
	for child in node.get_children():check_no_brick(child)
