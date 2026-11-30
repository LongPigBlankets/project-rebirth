extends SceneTree
const Finish=preload("res://scripts/building_finish.gd")
const Factory=preload("res://scripts/steel_factory.gd")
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
	Factory.configure(model)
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
			for port in manifest.markers:
				var coordinates:Array=manifest.markers[port]
				var expected:=Vector3(coordinates[0],coordinates[1],coordinates[2])
				var marker:=model.find_child(port,true,false) as Node3D
				expect(marker!=null,"Marker exists "+row.id+port)
				for turn in 4:
					model.rotation.y=turn*PI/2;expect(marker.global_position.distance_to(expected.rotated(Vector3.UP,turn*PI/2))<.001,"Rotated marker "+row.id+port)
			model.rotation.y=0
			var total:=0;var surfaces:=0
			for mesh in model.find_children("*","MeshInstance3D",true,false):
				if not str(mesh.name).ends_with("_"+lod):continue
				var box:AABB=mesh.global_transform*mesh.get_aabb()
				expect(box.position.x>=-float(manifest.footprint_m[0])/2-.001 and box.end.x<=float(manifest.footprint_m[0])/2+.001 and box.position.z>=-float(manifest.footprint_m[1])/2-.001 and box.end.z<=float(manifest.footprint_m[1])/2+.001 and box.position.y>=-.001 and box.end.y<=float(manifest.height_max)+.001,"Assembly footprint "+str(mesh.name))
				total+=mesh.mesh.get_faces().size()/3;surfaces+=mesh.mesh.get_surface_count()
				for i in mesh.mesh.get_surface_count():
					var mat:=mesh.mesh.surface_get_material(i) as StandardMaterial3D
					expect(mat!=null and mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"Opaque PBR")
					if mat.resource_name=="Chimney_RimSoot":
						expect(is_equal_approx(mat.roughness,1.0) and mat.roughness_texture!=null,"Factory preserves authored soot roughness map")
					if mat.resource_name in ["Power_ForgedIron","Power_WorkingSteel","Power_FineConcrete","Power_SatinSteel","Power_DarkAlloy","Power_PolishedMetal","Power_SheetGrey","Power_CleanEnamel","Power_CoatedCabinet","Power_InsulationLagging"]:
						expect(mat.albedo_texture!=null and mat.roughness_texture!=null and mat.normal_texture!=null,"Shared finish maps")
			expect(surfaces==int(manifest.metrics[lod].surfaces),"Surface parity "+row.id+lod)
			expect(total==int(manifest.metrics[lod].triangles),"Export triangle parity "+row.id+lod)
			expect(total<previous,"Decreasing LOD "+row.id+lod);previous=total
			expect(surfaces<=int(row.surface_cap),"Surface cap "+row.id+lod)
			frame(model);await capture(row.id+"-"+lod)
			if lod=="near":
				frame(model,Vector3(1,.8,-1.3));await capture(row.id+"-reverse")
				frame(model,Vector3(.01,1,.01));await capture(row.id+"-top")
			costs[row.id+"/"+lod]={"triangles":total,"surfaces":surfaces};model.free()
	var ladder:=Node3D.new();stage.add_child(ladder);var n:=0
	for row in plan.assets:
		var model:=load_model(row.glb,"near","metallurgy");ladder.add_child(model);model.position=Vector3(.792624,0,.609711)*(n-(plan.assets.size()-1)*.5)*16.0;n+=1
	vp.size=Vector2i(1350*plan.assets.size(),1500);frame(ladder,Vector3(-1,.9,1.3));await capture("furnace-ladder");ladder.free()
	var ventilation_plan:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(base+"/../ventilation-ladder/selection.json"))
	for row in plan.assets:
		var assembly:=Node3D.new();stage.add_child(assembly)
		var vent:=load_model(ventilation_plan.assets[int(row.get("ventilation_grade",row.grade))-1].glb,"near","metallurgy");var furnace:=load_model(row.glb,"near","metallurgy")
		assembly.add_child(vent);assembly.add_child(furnace)
		# Keep the approved ventilation building fixed across the grade upgrade.
		vent.position.x=8;furnace.position.x=float(row.get("centre_x",0 if int(row.grade)==1 else -1))
		for turn in 4:
			assembly.rotation.y=turn*PI/2
			var inlet:=furnace.find_child("Port_air",true,false) as Node3D;var outlet:=vent.find_child("Port_air",true,false) as Node3D
			expect(inlet.global_position.distance_to(outlet.global_position)<.001,"Furnace/ventilation docking "+row.id+" rotation "+str(turn))
		assembly.rotation.y=0;vp.size=Vector2i(1800,1500);frame(assembly);await capture(row.id+"-connected");assembly.free()
	var f:=FileAccess.open(out+"/runtime-checks.json",FileAccess.WRITE);f.store_string(JSON.stringify({"checks":checks,"failures":failures,"costs":costs,"godot_version":Engine.get_version_info()},"  "))
	print("FURNACE_FINISH_REVIEW ",checks," checks; ",failures.size()," failures");quit(0 if failures.is_empty() else 1)
