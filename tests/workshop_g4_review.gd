extends SceneTree
const Factory=preload("res://scripts/workshop_factory.gd")
const Contract=preload("res://scripts/asset_contract.gd")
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
	if not ok: failures.append(label);push_error(label)
func _init()->void:run.call_deferred()
func load_model(path:String)->Node3D:
	var doc:=GLTFDocument.new();var state:=GLTFState.new();assert(doc.append_from_file(path,state)==OK)
	var model:=doc.generate_scene(state);Factory.configure(model,"manufacturing")
	return model
func snap(label:String,p:Vector3,size:float,target:Vector3)->void:
	camera.position=p;camera.size=size;camera.look_at(target)
	for i in range(10):await process_frame
	RenderingServer.force_draw(false);expect(vp.get_texture().get_image().save_png(out+"/"+label+".png")==OK,"Capture "+label)
func run()->void:
	var args:=OS.get_cmdline_user_args();out=args[1];DirAccess.make_dir_recursive_absolute(out)
	var contract:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://data/catalog/workshop_attachment_contracts.json"))
	var spec:Dictionary=contract.hosts.advanced_workshop_g4
	var model:=load_model(args[0])
	for prior in contract.hosts.modern_workshop.sockets:
		var found:=false
		for socket in spec.sockets:
			if socket.id==prior.id:
				found=true;expect(Contract.transform(socket).is_equal_approx(Contract.transform(prior)),"G3 dock transform preserved")
				expect(socket.opening_width==prior.opening_width and socket.opening_height==prior.opening_height,"G3 doorway preserved")
		expect(found,"Existing room bay retained")
	expect(spec.sockets.size()==6,"Six G4 sockets")
	var plots:Array[AABB]=[]
	for socket in spec.sockets:
		var marker:=model.find_child("Socket_"+str(socket.id),true,false) as Node3D
		var cover:=model.find_child(str(socket.cover_group),true,false) as Node3D
		expect(marker!=null and cover!=null,"Exported socket and cover")
		if marker==null or cover==null:continue
		expect(Assembly.relative_transform(marker,model).is_equal_approx(Contract.transform(socket)),"Exact socket position and orientation")
		for turns in range(4):
			model.rotation.y=turns*PI/2
			var expected:=Vector3(0,0,-1) if str(socket.id).begins_with("north") else Vector3(signf(float(socket.position[0])),0,0)
			expect((model.basis*marker.basis.z).dot(model.basis*expected)>.999,"Outward socket at every rotation")
		expect(cover.get_child_count()==3,"Three cover LODs")
		expect(Covers.set_open(model,spec,socket.id,true) and not cover.visible,"Cover can open")
		expect(Covers.set_open(model,spec,socket.id,false) and cover.visible,"Cover restores")
		var t:=Contract.transform(socket);var area:=AABB(t*Vector3(-2,0,0),Vector3.ZERO)
		for c in [Vector3(2,0,0),Vector3(-2,1,4),Vector3(2,1,4)]:area=area.expand(t*c)
		for prior in plots:
			var overlap:=area.intersection(prior).size;expect(not(overlap.x>.001 and overlap.z>.001),"Independent room plots do not overlap")
		plots.append(area)
	model.rotation=Vector3.ZERO
	for mesh in model.find_children("*","MeshInstance3D",true,false):
		var t:=Assembly.relative_transform(mesh,model);var fits:=true
		for v in mesh.mesh.get_faces():
			var p:Vector3=t*v
			if abs(p.x)>4.001 or abs(p.z)>4.001 or p.y<-.001 or p.y>7.4:fits=false
		expect(fits,"Exported bounds "+str(mesh.name))
	vp=SubViewport.new();vp.size=Vector2i(1200,1100);vp.own_world_3d=true;vp.msaa_3d=Viewport.MSAA_4X;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
	world=Node3D.new();vp.add_child(world)
	var env:=WorldEnvironment.new();env.environment=Environment.new();world.add_child(env)
	var sun:=DirectionalLight3D.new();sun.shadow_enabled=true;world.add_child(sun)
	var lighting=preload("res://scripts/lighting_controller.gd").new();lighting.configure(env.environment,sun);lighting.update(12,1)
	var floor:=MeshInstance3D.new();var plane:=PlaneMesh.new();plane.size=Vector2(200,200);floor.mesh=plane
	var mat:=StandardMaterial3D.new();mat.albedo_color=Color(.32,.39,.34);mat.roughness=1;floor.material_override=mat;world.add_child(floor)
	camera=Camera3D.new();world.add_child(camera);camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.current=true;world.add_child(model)
	await snap("iso",Vector3(-12,11,15),13.0,Vector3(0,2.5,0))
	await snap("entry",Vector3(7,6,14),12.2,Vector3(0,2.6,0))
	await snap("rear",Vector3(12,10,-15),13,Vector3(0,2.5,0))
	await snap("strategy",Vector3(-12,14,15),23,Vector3(0,2.5,0))
	for socket in spec.sockets:Covers.set_open(model,spec,socket.id,true)
	await snap("open-bays",Vector3(-12,11,15),13,Vector3(0,2.5,0))
	var roof:=model.find_child("Roof",true,false) as Node3D;roof.hide()
	var guard:=model.find_child("MachineGuard",true,false) as Node3D;guard.hide()
	var door:=model.find_child("GateLeaves",true,false) as Node3D;door.hide()
	await snap("cutaway",Vector3(-12,11,15),13,Vector3(0,2.5,0))
	await snap("gantry",Vector3(1.7,3.5,3.65),5.2,Vector3(0,3.8,.3))
	await snap("machining",Vector3(-.25,2.35,3.5),4.5,Vector3(-1.35,1.6,-.1))
	roof.show();guard.show();door.show()
	for socket in spec.sockets:Covers.set_open(model,spec,socket.id,false)
	await snap("iso",Vector3(-12,11,15),13,Vector3(0,2.5,0))
	var samples:Array[float]=[];var last:=Time.get_ticks_usec()
	for i in range(60):
		await process_frame
		var now:=Time.get_ticks_usec();samples.append((now-last)/1000.0);last=now
	samples.sort();var visible:=vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)
	model.hide()
	for i in range(10):await process_frame
	var hidden:=vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)
	var cost:={"visible_draw_call_delta":visible-hidden,"scene_frame_p50_ms":samples[30],"scene_frame_p95_ms":samples[57],"scope":"Static Compatibility scene, includes scene/vsync; not isolated GPU cost"}
	model.queue_free();await process_frame
	for pair in [["g1",args[2]],["g2",args[3]],["g3",args[4]]]:
		var previous:=load_model(pair[1]);world.add_child(previous)
		await snap(pair[0],Vector3(-12,11,15),13,Vector3(0,2.5,0));previous.queue_free();await process_frame
	var f:=FileAccess.open(out+"/review-checks.json",FileAccess.WRITE);f.store_string(JSON.stringify({"passed":failures.is_empty(),"checks":checks,"failures":failures,"runtime":cost},"\t"));f.close()
	print("WORKSHOP_G4_REVIEW: %d checks, %d failures"%[checks,failures.size()]);quit(1 if not failures.is_empty() else 0)
