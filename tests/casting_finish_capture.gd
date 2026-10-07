extends SceneTree
## Sample the real casting model, without advancing gameplay or inventing animation.
const Factory=preload("res://scripts/steel_factory.gd")
var output:="/tmp/casting-finish-motion"
func _init()->void:run.call_deferred()
func run()->void:
	var args:=OS.get_cmdline_user_args()
	if not args.is_empty():output=args[0]
	DirAccess.make_dir_recursive_absolute(output)
	var viewport:=SubViewport.new();viewport.size=Vector2i(1200,1000);viewport.own_world_3d=true;viewport.msaa_3d=Viewport.MSAA_4X
	viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(viewport)
	var world:=Node3D.new();viewport.add_child(world)
	var environment:=WorldEnvironment.new();environment.environment=Environment.new();world.add_child(environment)
	var sun:=DirectionalLight3D.new();world.add_child(sun);sun.shadow_enabled=true
	var lighting=preload("res://scripts/lighting_controller.gd").new();lighting.configure(environment.environment,sun);lighting.update(12,1)
	var floor:=MeshInstance3D.new();var plane:=PlaneMesh.new();plane.size=Vector2(200,200);floor.mesh=plane
	var mat:=StandardMaterial3D.new();mat.albedo_color=Color(.32,.39,.34);mat.roughness=1;floor.material_override=mat;world.add_child(floor)
	var asset_path:="res://assets/buildings/steelworks/casting/casting_press.glb"
	var model:Node3D
	if args.size()>1:
		asset_path=args[1]
		var document:=GLTFDocument.new();var state:=GLTFState.new()
		assert(document.append_from_file(asset_path,state)==OK)
		model=document.generate_scene(state)
		model.set_script(load("res://scripts/casting_model.gd"))
		Factory.configure(model)
	else:model=Factory.create("casting_mould")
	world.add_child(model)
	var camera:=Camera3D.new();world.add_child(camera);camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.size=8.5
	camera.position=Vector3(-9,10.4,9);camera.look_at(Vector3(0,1.4,0));camera.current=true
	model.sync_cycle(model.phase_progress(2,.64),1,true,true,0,true,false)
	for i in range(8):await process_frame
	RenderingServer.force_draw(false)
	viewport.get_texture().get_image().save_png(output+"/pour.png")
	var poses:={}
	for key in model.parts:
		var node:Node3D=model.parts[key];var t:Transform3D=node.transform
		poses[key]={"matrix":[[t.basis.x.x,t.basis.y.x,t.basis.z.x,t.origin.x],[t.basis.x.y,t.basis.y.y,t.basis.z.y,t.origin.y],[t.basis.x.z,t.basis.y.z,t.basis.z.z,t.origin.z],[0,0,0,1]],"visible":node.visible}
	var f:=FileAccess.open(output+"/pour-pose.json",FileAccess.WRITE);f.store_string(JSON.stringify(poses,"\t"));f.close()
	var phases:={"press":model.phase_progress(5,.5),"transfer":model.phase_progress(7,.68),"release":model.phase_progress(8,.76)}
	for name in phases:
		model.sync_cycle(phases[name],1,true,true,0,true,false);await process_frame;RenderingServer.force_draw(false)
		viewport.get_texture().get_image().save_png(output+"/"+name+".png")
	var draws_max:=0
	var frames:=0 if "--stills" in args else 288
	for frame in range(frames):
		var slot:=frame/96;var progress:=float(frame%96)/95.0
		model.sync_cycle(progress,slot,true,true,0,true,false)
		await process_frame;RenderingServer.force_draw(false)
		draws_max=maxi(draws_max,viewport.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME))
		viewport.get_texture().get_image().save_png(output+"/frame-%04d.png"%frame)
	f=FileAccess.open(output+"/metrics.json",FileAccess.WRITE)
	f.store_string(JSON.stringify({"frames":frames,"fps":24,"glb":FileAccess.get_sha256(asset_path),"isolated_scene_max_draws":draws_max,"scope":"Real factory model, three slots sampled from production poses. Cooling disconnected, so hot bar remains on output rollers. No gameplay simulation advanced."},"\t"));f.close()
	print("CASTING_FINISH_CAPTURE: %d frames, real model poses"%frames)
	quit()
