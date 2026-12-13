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
	for mesh in model.find_children("*","MeshInstance3D",true,false):
		if not mesh.is_visible_in_tree():continue
		for i in 8:
			var p:Vector3=mesh.global_transform*mesh.get_aabb().get_endpoint(i)
			var v:Vector3=view*p;low=low.min(Vector2(v.x,v.y));high=high.max(Vector2(v.x,v.y))
	var center:Vector2=(low+high)*.5
	camera.position+=camera.global_basis*Vector3(center.x,center.y,0)
	camera.size=maxf(high.y-low.y,(high.x-low.x)*vp.size.y/float(vp.size.x))*1.15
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
	var hot:=model.find_child("MountedEngine",true,false) as Node3D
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
		var manifest:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(row.manifest));var previous:=999999
		for lod in ["near","medium","far"]:
			var model:=load_model(row.glb,lod,"metallurgy");expect(model!=null,"Import "+row.id);stage.add_child(model)
			for port in {"Port_air":Vector3(-3,1.05,0),"Port_exhaust":Vector3(0,3.2,-3)}:
				var expected:Vector3={"Port_air":Vector3(-3,1.05,0),"Port_exhaust":Vector3(0,3.2,-3)}[port]
				var marker:=model.find_child(port,true,false) as Node3D
				expect(marker!=null,"Port exists "+row.id+port)
				for turn in 4:
					model.rotation.y=turn*PI/2;expect(marker.global_position.distance_to(expected.rotated(Vector3.UP,turn*PI/2))<.001,"Rotated port "+row.id+port)
			model.rotation.y=0
			var total:=0;var surfaces:=0
			for mesh in model.find_children("*","MeshInstance3D",true,false):
				if not str(mesh.name).ends_with("_"+lod):continue
				var box:AABB=mesh.global_transform*mesh.get_aabb()
				expect(box.position.x>=-3.001 and box.end.x<=3.001 and box.position.z>=-3.001 and box.end.z<=3.001 and box.position.y>=-.001 and box.end.y<=float(manifest.height_max)+.001,"Assembly footprint "+str(mesh.name))
				total+=mesh.mesh.get_faces().size()/3;surfaces+=mesh.mesh.get_surface_count()
				for i in mesh.mesh.get_surface_count():
					var mat:=mesh.mesh.surface_get_material(i) as StandardMaterial3D
					expect(mat!=null and mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"Opaque PBR")
					if mat.resource_name.contains("SatinSteel") or mat.resource_name.contains("ForgedIron") or mat.resource_name.contains("FineConcrete"):
						expect(mat.albedo_texture!=null and mat.roughness_texture!=null and mat.normal_texture!=null,"Shared finish maps")
			expect(total==int(manifest.metrics[lod].triangles),"Export triangle parity "+row.id+lod)
			expect(total<previous,"Decreasing LOD "+row.id+lod);previous=total
			expect(surfaces<=int(row.surface_cap),"Surface cap "+row.id+lod)
			for name in manifest.pivots:
				var pivot:=model.find_child(name,true,false) as Node3D;var p:Array=manifest.pivots[name]
				expect(pivot!=null and pivot.position.distance_to(Vector3(p[0],p[1],p[2]))<.001,"Articulation pivot "+name)
			frame(model);await capture(row.id+"-"+lod)
			if lod=="near":
				frame(model,Vector3(1,.8,-1.3));await capture(row.id+"-reverse")
				frame(model,Vector3(.01,1,.01));await capture(row.id+"-top")
				if row.id=="ventilation_g1":
					model.find_child("MountedEngine",true,false).visible=true;frame(model);await capture(row.id+"-engine")
			costs[row.id+"/"+lod]={"triangles":total,"surfaces":surfaces};model.free()
		if row.id=="ventilation_g1":
			var pair:=Node3D.new();stage.add_child(pair);var before:=load_model(row.baseline,"near","metallurgy");var after:=load_model(row.glb,"near","metallurgy");pair.add_child(before);pair.add_child(after);before.position.x=-4;after.position.x=4
			# Markers and moving pivots are a strict upgrade contract on the existing grade.
			before.position.x=0;after.position.x=0;expect(marker_map(before)==marker_map(after),"All G1 markers unchanged");before.position.x=-4;after.position.x=4
			vp.size=Vector2i(2200,1200);frame(pair,Vector3(-.15,.8,1.5));await capture("ventilation_g1-comparison");pair.free();vp.size=Vector2i(1400,1200)
	var ladder:=Node3D.new();stage.add_child(ladder);var n:=0
	for row in plan.assets:
		var model:=load_model(row.glb,"near","metallurgy");ladder.add_child(model);model.position=Vector3(.792624,0,.609711)*(n-1)*9.2;n+=1
	vp.size=Vector2i(2700,1500);frame(ladder,Vector3(-1,.9,1.3));await capture("ventilation-ladder");ladder.free()
	var f:=FileAccess.open(out+"/runtime-checks.json",FileAccess.WRITE);f.store_string(JSON.stringify({"checks":checks,"failures":failures,"costs":costs,"godot_version":Engine.get_version_info()},"  "))
	print("VENTILATION_LADDER_REVIEW ",checks," checks; ",failures.size()," failures");quit(0 if failures.is_empty() else 1)
