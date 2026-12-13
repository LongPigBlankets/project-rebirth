extends SceneTree
const Factory=preload("res://scripts/pump_factory.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func meshes(node:Node,level:String) -> Array[MeshInstance3D]:
	var found:Array[MeshInstance3D]=[]
	if node is MeshInstance3D and str(node.name).ends_with("_"+level): found.append(node)
	for child in node.get_children(): found.append_array(meshes(child,level))
	return found
func local_transform(node:Node3D,model:Node3D) -> Transform3D:
	var result:=node.transform
	var parent:=node.get_parent()
	while parent!=model:
		result=parent.transform*result; parent=parent.get_parent()
	return result
func _init() -> void:
	var pump:=Factory.create(); var other:=Factory.create(); var previous:=100000
	expect(pump.name=="DetailedWaterPump","Existing world-view model identity retained")
	for group in ["LeverAssembly","Piston"]: expect(pump.find_child(group,true,false)!=null,"Editable articulation group "+group)
	for level in ["near","medium","far"]:
		var parts:=meshes(pump,level); var triangles:=0; var surfaces:=0; var bounds:=AABB(); var first:=true
		expect(parts.size()==3,"Three assembly meshes at "+level)
		for mesh in parts:
			var copy:=other.get_node(pump.get_path_to(mesh)) as MeshInstance3D
			expect(mesh.mesh==copy.mesh,"Instances share geometry")
			triangles+=mesh.mesh.get_faces().size()/3; surfaces+=mesh.mesh.get_surface_count()
			var box:=local_transform(mesh,pump)*mesh.get_aabb()
			bounds=box if first else bounds.merge(box); first=false
			var ranges:Vector2={"near":Vector2(0,40),"medium":Vector2(40,100),"far":Vector2(100,0)}[level]
			expect(mesh.visibility_range_begin==ranges.x and mesh.visibility_range_end==ranges.y,"Shared retort LOD policy")
			expect(mesh.visibility_range_begin_margin==0 and mesh.visibility_range_end_margin==0,"No LOD hysteresis gap")
			for i in range(mesh.mesh.get_surface_count()):
				var mat:=mesh.get_active_material(i) as StandardMaterial3D
				expect(mat!=null and mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"Opaque PBR material")
				expect(mat.resource_name in ["Retort_PalePumpTimber","Retort_Water","Retort_PipeClay","Retort_PipeWaterCloth"],"Approved timber and pipeworks palette")
				expect(mat==copy.get_active_material(i),"Shared material across instances")
				for texture in [mat.albedo_texture,mat.normal_texture,mat.roughness_texture]:
					if texture!=null: expect(texture.get_image().has_mipmaps(),"Mapped surface has mipmaps")
		print("PUMP_LOD ",level," triangles=",triangles," surfaces=",surfaces)
		expect(triangles<previous and triangles<={"near":20000,"medium":12000,"far":7000}[level],"Approved decreasing tower LOD budgets")
		previous=triangles
		expect(surfaces<=8,"Approved surface budget")
		expect(bounds.position.x>=-2.001 and bounds.end.x<=2.001 and bounds.position.z>=-2.001 and bounds.end.z<=2.001,"4m footprint")
		expect(bounds.position.y>=-.001 and bounds.end.y>=10 and bounds.end.y<=10.8,"Approved grounded 10m-plus tower")
	pump.free(); other.free()
	print("PUMP_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
