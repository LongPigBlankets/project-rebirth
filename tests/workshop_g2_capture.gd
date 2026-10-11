extends SceneTree
const Factory=preload("res://scripts/workshop_factory.gd")
var vp:SubViewport
var world:Node3D
var camera:Camera3D
var out:String
func _init()->void: run.call_deferred()
func capture(model:Node3D,label:String,position:Vector3,size:float,target:Vector3)->void:
	camera.position=position;camera.size=size;camera.look_at(target)
	for i in range(8):await process_frame
	RenderingServer.force_draw(false)
	assert(vp.get_texture().get_image().save_png(out+"/"+label+".png")==OK)
func run()->void:
	var args:=OS.get_cmdline_user_args();out=args[0];DirAccess.make_dir_recursive_absolute(out)
	vp=SubViewport.new();vp.size=Vector2i(1200,1000);vp.own_world_3d=true;vp.msaa_3d=Viewport.MSAA_4X;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
	world=Node3D.new();vp.add_child(world)
	var env:=WorldEnvironment.new();env.environment=Environment.new();world.add_child(env)
	var sun:=DirectionalLight3D.new();sun.shadow_enabled=true;world.add_child(sun)
	var lighting=preload("res://scripts/lighting_controller.gd").new();lighting.configure(env.environment,sun);lighting.update(12,1)
	var floor:=MeshInstance3D.new();var plane:=PlaneMesh.new();plane.size=Vector2(200,200);floor.mesh=plane
	var mat:=StandardMaterial3D.new();mat.albedo_color=Color(.32,.39,.34);mat.roughness=1;floor.material_override=mat;world.add_child(floor)
	camera=Camera3D.new();world.add_child(camera);camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.current=true
	var model:=Factory.create("advanced_workshop");world.add_child(model)
	await capture(model,"iso",Vector3(-10,8,12),10.7,Vector3(0,1.2,0))
	await capture(model,"entry",Vector3(7,4.3,12),9.5,Vector3(0,1.3,0))
	await capture(model,"rear",Vector3(10,7,-12),10.7,Vector3(0,1.2,0))
	await capture(model,"detail",Vector3(7,3.8,7),6.5,Vector3(3.1,1.4,1.6))
	await capture(model,"strategy",Vector3(-10,12,12),19,Vector3(0,1.2,0))
	var spec:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://data/catalog/workshop_attachment_contracts.json")).hosts.advanced_workshop
	for socket in spec.sockets:preload("res://scripts/workshop_attachment_visual.gd").set_open(model,spec,socket.id,true)
	await capture(model,"open-bays",Vector3(7,4.3,12),9.5,Vector3(0,1.3,0))
	await capture(model,"open-west",Vector3(-10,8,12),10.7,Vector3(0,1.2,0))
	var guides:=Node3D.new();world.add_child(guides)
	for socket in spec.sockets:
		var t:=preload("res://scripts/asset_contract.gd").transform(socket)
		for x in [-1.97,1.97]:
			var line:=MeshInstance3D.new();var box:=BoxMesh.new();box.size=Vector3(.04,.04,3.94);line.mesh=box;line.position=t*Vector3(x,-.255,2);line.basis=t.basis;guides.add_child(line)
		for z in [.03,3.97]:
			var line:=MeshInstance3D.new();var box:=BoxMesh.new();box.size=Vector3(3.94,.04,.04);line.mesh=box;line.position=t*Vector3(0,-.255,z);line.basis=t.basis;guides.add_child(line)
	await capture(model,"room-footprints",Vector3(-14,16,18),20,Vector3(0,1,0))
	guides.queue_free();await process_frame
	for socket in spec.sockets:preload("res://scripts/workshop_attachment_visual.gd").set_open(model,spec,socket.id,false)
	var samples:Array[float]=[];var last:=Time.get_ticks_usec()
	for i in range(60):
		await process_frame
		var now:=Time.get_ticks_usec();samples.append((now-last)/1000.0);last=now
	samples.sort()
	var visible:=vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)
	model.hide()
	for i in range(8):await process_frame
	var hidden:=vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)
	var f:=FileAccess.open(out+"/runtime.json",FileAccess.WRITE);f.store_string(JSON.stringify({"visible_draw_call_delta":visible-hidden,"scene_frame_p50_ms":samples[30],"scene_frame_p95_ms":samples[57],"scope":"Static isolated review scene; frame timing includes vsync/scene, not per-asset GPU cost"},"\t"));f.close()
	model.queue_free();await process_frame
	var document:=GLTFDocument.new();var state:=GLTFState.new();assert(document.append_from_file(args[1],state)==OK)
	var before:=document.generate_scene(state);Factory.configure(before);world.add_child(before)
	await capture(before,"before",Vector3(-10,8,12),10.7,Vector3(0,1.2,0))
	await capture(before,"before-entry",Vector3(7,4.3,12),9.5,Vector3(0,1.3,0))
	before.queue_free();await process_frame
	var g1:=Factory.create("workshop");world.add_child(g1)
	await capture(g1,"g1-iso",Vector3(-10,8,12),10.7,Vector3(0,1.2,0))
	print("WORKSHOP_G2_CAPTURE: matched before/after, entry, reverse, detail and strategy views");quit()
