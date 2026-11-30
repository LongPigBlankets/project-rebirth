extends SceneTree
const Visual=preload("res://scripts/pipes/pipe_visual.gd")
const Underground=preload("res://scripts/pipes/underground_pipe.gd")
var base:="res://../review/water-system/pipes-g1/"
var build:="build-v15"
var viewport:SubViewport
var stage:Node3D
var camera:Camera3D
var model:Node3D
var metrics:Array=[]
var lod_review:=false
func _init() -> void:run.call_deferred()
func bounds(node:Node3D) -> AABB:
	var box:=AABB();var first:=true
	for mesh in node.find_children("*","MeshInstance3D",true,false):
		if not mesh.is_visible_in_tree():continue
		var b:AABB=mesh.global_transform*mesh.get_aabb()
		box=b if first else box.merge(b);first=false
	return box
func show_model(kind:String) -> bool:
	if model!=null:model.free()
	model=Visual.load_candidate(ProjectSettings.globalize_path(base+build+"/"+kind+".glb"))
	if model==null:push_error("Failed to load "+kind);quit(1);return false
	stage.add_child(model)
	return true
func capture(name:String,scale:float=0,reverse:bool=false) -> void:
	var b:=bounds(model);var center:=b.get_center()
	camera.size=scale if scale>0 else maxf(2.7,maxf(b.size.x,b.size.z)*1.05+b.size.y*.6)
	camera.position=center+Vector3(9,7,-11) if reverse else center+Vector3(-9,7,11)
	camera.look_at(center)
	for i in 14:await process_frame
	RenderingServer.force_draw()
	var image:=viewport.get_texture().get_image()
	assert(image.save_png(ProjectSettings.globalize_path(base+name+".png"))==OK)
	var triangles:=0;var surfaces:=0
	for mesh in model.find_children("*","MeshInstance3D",true,false):
		if not mesh.is_visible_in_tree():continue
		surfaces+=mesh.mesh.get_surface_count()
		for s in mesh.mesh.get_surface_count():
			var a:Array=mesh.mesh.surface_get_arrays(s)
			triangles+=int(a[Mesh.ARRAY_INDEX].size()/3) if a[Mesh.ARRAY_INDEX]!=null and a[Mesh.ARRAY_INDEX].size()>0 else int(a[Mesh.ARRAY_VERTEX].size()/3)
	metrics.append({"name":name,"triangles":triangles,"surfaces":surfaces,"bounds":str(b),"draw_calls_including_ground":viewport.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)})
	print("PIPE_CAPTURE ",name)
func run() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg=="--lod-review":lod_review=true
		if arg.begins_with("--base="):base=arg.trim_prefix("--base=").trim_suffix("/")+"/"
		if arg.begins_with("--build="):build=arg.trim_prefix("--build=")
	root.size=Vector2i(1400,1000)
	viewport=SubViewport.new();viewport.size=Vector2i(1400,1000);viewport.own_world_3d=true;viewport.msaa_3d=Viewport.MSAA_4X;viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(viewport)
	stage=Node3D.new();viewport.add_child(stage)
	var world:=WorldEnvironment.new();var env:=Environment.new();world.environment=env;stage.add_child(world)
	env.background_mode=Environment.BG_COLOR;env.background_color=Color("343D3E")
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR;env.ambient_light_color=Color("DAE4ED");env.ambient_light_energy=.3
	var sky:=Sky.new();var sky_mat:=ProceduralSkyMaterial.new();sky.sky_material=sky_mat;env.sky=sky;env.reflected_light_source=Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode=Environment.TONE_MAPPER_FILMIC
	var sun:=DirectionalLight3D.new();sun.rotation_degrees=Vector3(-48,-35,0);sun.light_energy=.85;sun.light_color=Color("FFF0DC");sun.shadow_enabled=true;sun.directional_shadow_max_distance=45;stage.add_child(sun)
	var fill:=DirectionalLight3D.new();fill.rotation_degrees=Vector3(-35,145,0);fill.light_energy=.15;stage.add_child(fill)
	var ground:=MeshInstance3D.new();var plane:=PlaneMesh.new();plane.size=Vector2(100,100);ground.mesh=plane;ground.position.y=-.005
	var gm:=StandardMaterial3D.new();gm.albedo_color=Color("626B65").srgb_to_linear();gm.roughness=1;ground.material_override=gm;stage.add_child(ground)
	camera=Camera3D.new();camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.current=true;stage.add_child(camera)
	var names:=["review_straight_200","review_corner","review_tee","review_cross","review_branching_network","review_isolated_crossing","review_upward_feed","review_connector_bank","valve","endcap","adapter_upper","clear_span_5m","joint_tl2","joint_tl3","joint_tl5","grade_g1_clay_lead","grade_g2_copper"]
	for name in names:
		if not show_model(name):return
		await capture(name,3.5 if name.begins_with("joint_") else 1.8 if name.begins_with("grade_") else 0)
		if name in ["review_upward_feed","review_connector_bank","review_tee"]:await capture(name+"-reverse",0,true)
	for h in range(1,6):
		var name:="review_pillars_"+str(h)
		if not show_model(name):return
		await capture(name,8.0)
	model.free();model=Node3D.new();stage.add_child(model)
	model.add_child(Underground.create([Vector3(-3,-1,0),Vector3(3,-1,0)],"water"))
	model.add_child(Underground.create([Vector3(0,-1,0),Vector3(0,-1,3),Vector3(2,-1,3)],"water"))
	model.add_child(Underground.create([Vector3(-3,-1.5,1.5),Vector3(3,-1.5,1.5)],"oxygen"))
	ground.position.y=-1.8
	await capture("underground_network",7)
	model.free();model=Underground.create([Vector3(-1,-1,0),Vector3(1,-1,0)],"oxygen");stage.add_child(model)
	await capture("underground_gas_detail",2.8)
	ground.position.y=-.005
	viewport.size=Vector2i(480,320)
	for good in Visual.contract().indicators:
		if not show_model("straight_200"):return
		assert(Visual.set_contents(model,good))
		await capture("contents-"+good,2.8)
	if lod_review:
		for lod in ["near","medium","far"]:
			if not show_model("tee"):return
			Visual.set_lod(model,lod)
			await capture("lod-"+lod,3.0 if lod=="near" else 6.0 if lod=="medium" else 12.0)
	var f:=FileAccess.open(base+"capture-metrics.json",FileAccess.WRITE);f.store_string(JSON.stringify(metrics,"  "));f.close()
	print("PIPE_VISUAL_CAPTURE: ",metrics.size()," captures")
	quit()
