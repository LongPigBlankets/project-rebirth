extends SceneTree
const Factory=preload("res://scripts/power_factory.gd")
const Pose=preload("res://scripts/module_pose_model.gd")
func _init()->void:run.call_deferred()
func run()->void:
	var args:=OS.get_cmdline_user_args();var out:=args[0]
	var spec:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(args[1]))[0]
	DirAccess.make_dir_recursive_absolute(out)
	var vp:=SubViewport.new();vp.size=Vector2i(1200,1200);vp.own_world_3d=true;vp.msaa_3d=Viewport.MSAA_4X;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
	var world:=Node3D.new();vp.add_child(world)
	var env:=WorldEnvironment.new();env.environment=Environment.new();world.add_child(env)
	var sun:=DirectionalLight3D.new();sun.shadow_enabled=true;world.add_child(sun)
	var light=preload("res://scripts/lighting_controller.gd").new();light.configure(env.environment,sun);light.update(12,1)
	var floor:=MeshInstance3D.new();var plane:=PlaneMesh.new();plane.size=Vector2(200,200);floor.mesh=plane
	var mat:=StandardMaterial3D.new();mat.albedo_color=Color(.32,.39,.34);mat.roughness=1;floor.material_override=mat;world.add_child(floor)
	var model:=Factory.create_from("cooling_g2",str(spec.glb));world.add_child(model)
	var driver=model.get_node_or_null("ModulePose")
	if driver==null:driver=Pose.bind(model,spec)
	var camera:=Camera3D.new();world.add_child(camera);camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.size=12.0;camera.position=Vector3(-10,11,10);camera.look_at(Vector3(0,2.2,0));camera.current=true
	driver.sync(.17,"active")
	for i in range(8):await process_frame
	RenderingServer.force_draw(false);vp.get_texture().get_image().save_png(out+"/iso.png")
	var poses:={}
	for key in driver.groups:
		var node:Node3D=driver.groups[key];var t:Transform3D=node.transform
		poses[key]={"matrix":[[t.basis.x.x,t.basis.y.x,t.basis.z.x,t.origin.x],[t.basis.x.y,t.basis.y.y,t.basis.z.y,t.origin.y],[t.basis.x.z,t.basis.y.z,t.basis.z.z,t.origin.z],[0,0,0,1]],"visible":node.visible}
	var f:=FileAccess.open(out+"/pose.json",FileAccess.WRITE);f.store_string(JSON.stringify(poses));f.close()
	for phase in {"pickup":0.0,"lift":.08,"immersion":.31,"rack":.70,"outlet":.96}:
		driver.sync({"pickup":0.0,"lift":.08,"immersion":.31,"rack":.70,"outlet":.96}[phase],"active")
		await process_frame;RenderingServer.force_draw(false);vp.get_texture().get_image().save_png(out+"/"+phase+".png")
	driver.sync(.70,"active")
	camera.size=3.8;camera.position=Vector3(-4.5,6.7,7);camera.look_at(Vector3(1.25,1.7,1.25))
	await process_frame;RenderingServer.force_draw(false);vp.get_texture().get_image().save_png(out+"/rack-detail.png")
	driver.sync(.70,"blocked")
	await process_frame;RenderingServer.force_draw(false);vp.get_texture().get_image().save_png(out+"/rack-stopped.png")
	camera.size=12.0;camera.position=Vector3(-10,11,10);camera.look_at(Vector3(0,2.2,0))
	var draws:=0
	for i in range(480):
		driver.sync(float(i)/479,"active")
		await process_frame;RenderingServer.force_draw(false)
		draws=maxi(draws,vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME))
		vp.get_texture().get_image().save_png(out+"/frame-%04d.png"%i)
	f=FileAccess.open(out+"/metrics.json",FileAccess.WRITE);f.store_string(JSON.stringify({"glb_sha256":FileAccess.get_sha256(str(spec.glb)),"frames":480,"fps":24,"max_draws":draws,"scope":"Oil-bath handling path: pickup, immersion, rack spray wash, drainage, outlet. Full-size basket. Polymer path, thermal physics, vapour and game utility/recipe integration are not simulated."},"\t"));f.close()
	model.queue_free();await process_frame
	if args.size()>2:
		var document:=GLTFDocument.new();var state:=GLTFState.new()
		assert(document.append_from_file(args[2],state)==OK)
		var g1=document.generate_scene(state);g1.set_script(load("res://scripts/cooling_model.gd"))
		preload("res://scripts/steel_factory.gd").configure(g1);world.add_child(g1)
		g1.sync_cooling(.42,0,true,true,true,true)
		for i in range(8):await process_frame
		RenderingServer.force_draw(false);vp.get_texture().get_image().save_png(out+"/g1-iso.png")
		g1.queue_free()
	print("COOLING_G2_CAPTURE: 480 frames, actual oil-path poses");quit()
