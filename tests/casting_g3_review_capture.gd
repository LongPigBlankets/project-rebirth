extends SceneTree
const Factory=preload("res://scripts/power_factory.gd")
const Pose=preload("res://scripts/module_pose_model.gd")
# A downstream transport fixture makes the visual ownership handoff observable.
# It is review context, not part of the module footprint or installed game transport.
func receiver(world:Node3D,model:Node3D)->Dictionary:
	var fixture:=Node3D.new();fixture.name="ReviewReceivingRollers";world.add_child(fixture)
	var steel:=StandardMaterial3D.new();steel.albedo_color=Color(.36,.39,.40);steel.metallic=.7;steel.roughness=.3
	var frame:=StandardMaterial3D.new();frame.albedo_color=Color(.13,.17,.19);frame.metallic=.7;frame.roughness=.5
	for i in range(47):
		var roller:=MeshInstance3D.new();var cylinder:=CylinderMesh.new();cylinder.top_radius=.07;cylinder.bottom_radius=.07;cylinder.height=.79;cylinder.radial_segments=16;roller.mesh=cylinder;roller.material_override=steel;roller.rotation.z=PI/2;roller.position=Vector3(0,.73,3.13+i*.22);fixture.add_child(roller)
	for x in [-.44,.44]:
		var rail:=MeshInstance3D.new();var box:=BoxMesh.new();box.size=Vector3(.11,.18,10.4);rail.mesh=box;rail.material_override=frame;rail.position=Vector3(x,.67,8.2);fixture.add_child(rail)
		for z in [3.3,5.3,7.3,9.3,11.3,13.1]:
			var leg:=MeshInstance3D.new();var shape:=BoxMesh.new();shape.size=Vector3(.09,.58,.09);leg.mesh=shape;leg.material_override=frame;leg.position=Vector3(x,.29,z);fixture.add_child(leg)
	var payload:=model.find_child("HotCasting",true,false).duplicate() as Node3D
	world.add_child(payload);payload.visible=false;fixture.visible=false
	return {"fixture":fixture,"payload":payload}
func show_receiver(context:Dictionary,driver:Node,phase:float,seconds:float)->void:
	context.fixture.visible=true
	var event:=-1.0
	for key in driver.spec.animation.output_handoff.phases:
		if phase>=float(key):event=float(key)
	context.payload.visible=event>=0
	if event<0:return
	# Same transform at handoff, then constant transport speed on supported rollers.
	driver.sync(event,"active")
	context.payload.global_transform=driver.groups.HotCasting.global_transform
	context.payload.position.z+=maxf(0,seconds-event*20)*1.25
	driver.sync(phase,"active")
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
	var model:=Factory.create_from("casting_mould_g3",str(spec.glb));world.add_child(model)
	var driver=model.get_node_or_null("ModulePose")
	if driver==null:driver=Pose.bind(model,spec)
	var camera:=Camera3D.new();world.add_child(camera);camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.size=12.0;camera.position=Vector3(-10,11,10);camera.look_at(Vector3(0,2.2,0));camera.current=true
	driver.sync(.26/2,"active")
	for i in range(8):await process_frame
	RenderingServer.force_draw(false);vp.get_texture().get_image().save_png(out+"/iso.png")
	var poses:={}
	for key in driver.groups:
		var node:Node3D=driver.groups[key];var t:Transform3D=node.transform
		poses[key]={"matrix":[[t.basis.x.x,t.basis.y.x,t.basis.z.x,t.origin.x],[t.basis.x.y,t.basis.y.y,t.basis.z.y,t.origin.y],[t.basis.x.z,t.basis.y.z,t.basis.z.z,t.origin.z],[0,0,0,1]],"visible":node.visible}
	var f:=FileAccess.open(out+"/pose.json",FileAccess.WRITE);f.store_string(JSON.stringify(poses));f.close()
	for phase in {"pickup":.16/2,"lift":.26/2,"transfer":.40/2,"lower":.52/2,"right_pickup":.58}:
		driver.sync({"pickup":.16/2,"lift":.26/2,"transfer":.40/2,"lower":.52/2,"right_pickup":.58}[phase],"active")
		await process_frame;RenderingServer.force_draw(false);vp.get_texture().get_image().save_png(out+"/"+phase+".png")
	var transport:=receiver(world,model)
	var draws:=0
	for i in range(576):
		var seconds:=float(i)/24
		var phase:=minf(seconds/20,1.0)
		driver.sync(phase,"active")
		show_receiver(transport,driver,phase,seconds)
		await process_frame;RenderingServer.force_draw(false)
		draws=maxi(draws,vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME))
		vp.get_texture().get_image().save_png(out+"/frame-%04d.png"%i)
		if i==211:vp.get_texture().get_image().save_png(out+"/handoff.png")
	f=FileAccess.open(out+"/metrics.json",FileAccess.WRITE);f.store_string(JSON.stringify({"glb_sha256":FileAccess.get_sha256(str(spec.glb)),"frames":576,"fps":24,"receiver_fixture":true,"max_draws":draws,"scope":"Both independent stations sampled across the actual recipe-progress pose contract. Illustrative playback with a receiving roller fixture and a full-size visual handoff; no inventory or recipe integration."},"\t"));f.close()
	model.queue_free();await process_frame
	if args.size()>2:
		var document:=GLTFDocument.new();var state:=GLTFState.new()
		assert(document.append_from_file(args[2],state)==OK)
		var g1=document.generate_scene(state);g1.set_script(load("res://scripts/casting_model.gd"))
		preload("res://scripts/steel_factory.gd").configure(g1);world.add_child(g1)
		g1.sync_cycle(g1.phase_progress(2,.64),1,true,true,0,true,false)
		for i in range(8):await process_frame
		RenderingServer.force_draw(false);vp.get_texture().get_image().save_png(out+"/g1-iso.png")
		g1.queue_free()
	print("CASTING_G3_CAPTURE: 576 frames, actual pose contract");quit()
