extends SceneTree
const Factory=preload("res://scripts/steel_factory.gd")
func _init()->void:run.call_deferred()
func run()->void:
	var args:=OS.get_cmdline_user_args();var out:=args[0];DirAccess.make_dir_recursive_absolute(out)
	var vp:=SubViewport.new();vp.size=Vector2i(1200,1000);vp.own_world_3d=true;vp.msaa_3d=Viewport.MSAA_4X;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
	var world:=Node3D.new();vp.add_child(world)
	var env:=WorldEnvironment.new();env.environment=Environment.new();world.add_child(env)
	var sun:=DirectionalLight3D.new();sun.shadow_enabled=true;world.add_child(sun)
	var lighting=preload("res://scripts/lighting_controller.gd").new();lighting.configure(env.environment,sun);lighting.update(12,1)
	var floor:=MeshInstance3D.new();var plane:=PlaneMesh.new();plane.size=Vector2(200,200);floor.mesh=plane;var mat:=StandardMaterial3D.new();mat.albedo_color=Color(.32,.39,.34);mat.roughness=1;floor.material_override=mat;world.add_child(floor)
	var camera:=Camera3D.new();world.add_child(camera);camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.size=7.6;camera.position=Vector3(-9,8.4,9);camera.look_at(Vector3(.35,.8,0));camera.current=true
	var model:=Factory.create("cooling");world.add_child(model);model.sync_cooling(.42,0,true,true,true,true)
	for i in range(8):await process_frame
	RenderingServer.force_draw(false);vp.get_texture().get_image().save_png(out+"/iso.png")
	var poses:={}
	for key in model.parts:
		var node:Node3D=model.parts[key];var t:Transform3D=node.transform
		poses[key]={"matrix":[[t.basis.x.x,t.basis.y.x,t.basis.z.x,t.origin.x],[t.basis.x.y,t.basis.y.y,t.basis.z.y,t.origin.y],[t.basis.x.z,t.basis.y.z,t.basis.z.z,t.origin.z],[0,0,0,1]],"visible":node.visible}
	var f:=FileAccess.open(out+"/pose.json",FileAccess.WRITE);f.store_string(JSON.stringify(poses));f.close()
	for label in ["dry","cooled"]:
		model.sync_cooling(.42 if label=="dry" else 1.0,0,label!="dry",true,true,true);await process_frame;RenderingServer.force_draw(false);vp.get_texture().get_image().save_png(out+"/"+label+".png")
	var draws:=0
	for i in range(240):
		model.sync_cooling(float(i)/239,0,true,true,true,true);await process_frame;RenderingServer.force_draw(false)
		draws=maxi(draws,vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME));vp.get_texture().get_image().save_png(out+"/frame-%04d.png"%i)
	f=FileAccess.open(out+"/metrics.json",FileAccess.WRITE);f.store_string(JSON.stringify({"frames":240,"fps":24,"glb_sha256":FileAccess.get_sha256("res://assets/buildings/steelworks/cooling/cooling_spray.glb"),"max_draws":draws,"scope":"Actual existing cooling poses and spray shader; illustrative ten-second playback, unchanged recipes and gameplay."},"\t"));f.close()
	model.queue_free();await process_frame
	var document:=GLTFDocument.new();var state:=GLTFState.new();assert(document.append_from_file(args[1],state)==OK)
	var before:=document.generate_scene(state);before.set_script(load("res://scripts/cooling_model.gd"));Factory.configure(before);world.add_child(before);before.sync_cooling(.42,0,true,true,true,true)
	for i in range(8):await process_frame
	RenderingServer.force_draw(false);vp.get_texture().get_image().save_png(out+"/before.png")
	print("COOLING_FINISH_CAPTURE: 240 frames and matched before/after");quit()
