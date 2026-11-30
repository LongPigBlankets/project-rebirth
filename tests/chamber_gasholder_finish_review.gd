extends SceneTree
const Finish=preload("res://scripts/building_finish.gd")
var vp:SubViewport
var stage:Node3D
var camera:Camera3D
var out:String
var checks:=0
var failures:Array[String]=[]
var costs:Dictionary={}
func expect(ok:bool,label:String)->void:
	checks+=1
	if not ok:failures.append(label);push_error(label)
func _init()->void:run.call_deferred()
func bounds(root:Node3D)->AABB:
	var result:=AABB();var first:=true
	for mesh in root.find_children("*","MeshInstance3D",true,false):
		if not mesh.is_visible_in_tree():continue
		var box:AABB=mesh.global_transform*mesh.get_aabb();result=box if first else result.merge(box);first=false
	return result
func frame(model:Node3D,direction:Vector3=Vector3(-1,.9,1.3))->void:
	var box:=bounds(model);var top:=box.end;box.position.y=maxf(0,box.position.y);box.size=top-box.position;var target:=box.get_center();camera.position=target+direction.normalized()*30;camera.look_at(target)
	var view:=camera.global_transform.affine_inverse();var low:=Vector2(INF,INF);var high:=-low
	for i in 8:
		var v:Vector3=view*box.get_endpoint(i);low=low.min(Vector2(v.x,v.y));high=high.max(Vector2(v.x,v.y))
	camera.size=maxf(high.y-low.y,(high.x-low.x)*vp.size.y/float(vp.size.x))*1.18
func capture(name:String)->void:
	for i in 10:await process_frame
	RenderingServer.force_draw();expect(vp.get_texture().get_image().save_png(out+"/"+name+".png")==OK,"Capture "+name)
func box_mesh(size:Vector3,color:Color)->MeshInstance3D:
	var node:=MeshInstance3D.new();var shape:=BoxMesh.new();shape.size=size;node.mesh=shape;var mat:=StandardMaterial3D.new();mat.albedo_color=color;mat.roughness=.65;node.material_override=mat;return node
func load_model(path:String,lod:String,industry:String)->Node3D:
	var doc:=GLTFDocument.new();var state:=GLTFState.new()
	if doc.append_from_file(path,state)!=OK:return null
	var model:=doc.generate_scene(state) as Node3D
	for mesh in model.find_children("*","MeshInstance3D",true,false):
		mesh.visibility_range_begin=0;mesh.visibility_range_end=0;mesh.visible=str(mesh.name).ends_with("_"+lod)
		for i in mesh.mesh.get_surface_count():
			var mat:=mesh.mesh.surface_get_material(i) as StandardMaterial3D
			Finish.paint_accent(mat,industry)
			mat.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	# Rest-pose review: do not display the inactive chamber's molten bath.
	var hot:=model.find_child("ChamberHot",true,false) as Node3D
	if hot:hot.visible=false
	return model
func marker_map(model:Node3D)->Dictionary:
	var result:Dictionary={}
	for node in model.find_children("*","Node3D",true,false):
		if node is MeshInstance3D:continue
		result[str(node.name)]=node.global_transform
	return result
func run()->void:
	var args:=OS.get_cmdline_user_args();var base:String=args[0];out=args[1];DirAccess.make_dir_recursive_absolute(out)
	var plan:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(base+"/selection.json"))
	vp=SubViewport.new();vp.size=Vector2i(1400,1200);vp.own_world_3d=true;vp.msaa_3d=Viewport.MSAA_4X;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
	stage=Node3D.new();vp.add_child(stage)
	var world:=WorldEnvironment.new();world.environment=Environment.new();stage.add_child(world)
	var sun:=DirectionalLight3D.new();sun.shadow_enabled=true;stage.add_child(sun)
	var lighting=preload("res://scripts/lighting_controller.gd").new();lighting.configure(world.environment,sun);lighting.update(12,1)
	var ground:=box_mesh(Vector3(150,.08,150),Color(.25,.31,.27));ground.position.y=-.05;stage.add_child(ground)
	camera=Camera3D.new();camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.current=true;stage.add_child(camera)
	for row in plan.assets:
		var previous:=999999
		for lod in ["near","medium","far"]:
			var model:=load_model(row.glb,lod,row.industry);var original:=load_model(row.baseline,lod,row.industry);expect(model!=null and original!=null,"Load "+row.id);stage.add_child(model);stage.add_child(original)
			expect(marker_map(model)==marker_map(original),"All markers and moving-group pivots preserved "+row.id)
			for turn in 4:
				model.rotation.y=turn*PI/2;original.rotation.y=turn*PI/2
				expect(marker_map(model)==marker_map(original),"Markers align in rotated placement")
			model.rotation.y=0;original.free();var tris:=0;var surfaces:=0
			for mesh in model.find_children("*","MeshInstance3D",true,false):
				if not mesh.visible:continue
				surfaces+=mesh.mesh.get_surface_count()
				for i in mesh.mesh.get_surface_count():
					var arrays:Array=mesh.mesh.surface_get_arrays(i);tris+=arrays[Mesh.ARRAY_INDEX].size()/3
					expect(arrays[Mesh.ARRAY_TEX_UV]!=null,"UV present")
					var mat:=mesh.mesh.surface_get_material(i) as StandardMaterial3D
					if mat.resource_name.contains("ForgedIron") or mat.resource_name.contains("SatinSteel") or mat.resource_name.contains("FineConcrete"):
						expect(mat.albedo_texture!=null and mat.normal_texture!=null and mat.roughness_texture!=null,"Shared finish maps")
			expect(tris<previous,"Decreasing LOD "+row.id);previous=tris
			if row.id.begins_with("gas_"):expect(surfaces<=24,"Production surface ceiling "+row.id)
			frame(model,Vector3(-1,.8,1.3));await capture(row.id+"-"+lod)
			if lod=="near":frame(model,Vector3(1,.6,-1.4));await capture(row.id+"-reverse")
			costs[row.id+"/"+lod]={"triangles":tris,"surfaces":surfaces};model.free()
		var pair:=Node3D.new();stage.add_child(pair)
		var before:=load_model(row.baseline,"near",row.industry);var after:=load_model(row.glb,"near",row.industry);pair.add_child(before);pair.add_child(after);before.position.x=-7.5;after.position.x=7.5
		vp.size=Vector2i(2200,1200);frame(pair,Vector3(-.2,.75,1.6));await capture(row.id+"-comparison");pair.free();vp.size=Vector2i(1400,1200)
	var ladder:=Node3D.new();stage.add_child(ladder);var n:=0
	for row in plan.assets:
		if not row.id.begins_with("gas_"):continue
		var model:=load_model(row.glb,"near",row.industry);ladder.add_child(model);model.position.x=(n-1)*14;n+=1
	vp.size=Vector2i(2600,1400);frame(ladder,Vector3(-.12,.7,1.7));await capture("gasholder-ladder");ladder.free()
	var f:=FileAccess.open(out+"/runtime-checks.json",FileAccess.WRITE);f.store_string(JSON.stringify({"checks":checks,"failures":failures,"costs":costs,"godot_version":Engine.get_version_info()},"  "))
	print("CHAMBER_GASHOLDER_REVIEW ",checks," checks; ",failures.size()," failures");quit(0 if failures.is_empty() else 1)
