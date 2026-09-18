extends SceneTree
const Factory=preload("res://scripts/oven_factory.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	var oven:=Factory.create(); var other:=Factory.create(); var previous:=100000; var brick:Material
	for level in ["near","medium","far"]:
		var mesh:=oven.find_child("Oven_"+level,true,false) as MeshInstance3D
		expect(mesh!=null,"Named LOD exists")
		if mesh==null: continue
		var copy:=other.find_child(str(mesh.name),true,false) as MeshInstance3D
		expect(mesh.mesh==copy.mesh,"Instances share geometry")
		var triangles:=mesh.mesh.get_faces().size()/3
		print("OVEN_LOD ",level," triangles=",triangles," surfaces=",mesh.mesh.get_surface_count())
		expect(triangles<previous and triangles< {"near":20000,"medium":6000,"far":2000}[level],"Decreasing bounded LODs")
		previous=triangles
		expect(mesh.mesh.get_surface_count()<=4,"Four surfaces maximum")
		var bounds:AABB=mesh.transform*mesh.get_aabb()
		expect(bounds.position.x>=-2 and bounds.end.x<=2 and bounds.position.z>=-2 and bounds.end.z<=2,"Fits 4m footprint")
		expect(bounds.position.y>=-.001 and bounds.end.y<=4,"Grounded and collider covers chimney")
		expect(mesh.visibility_range_begin==Factory.RANGES[str(mesh.name)].x and mesh.visibility_range_end==Factory.RANGES[str(mesh.name)].y,"Engine managed LOD ranges")
		for i in range(mesh.mesh.get_surface_count()):
			var mat:=mesh.get_active_material(i) as StandardMaterial3D
			expect(mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"Opaque material")
			if mat.resource_name!="Oven_Fired_Brick": continue
			if brick==null: brick=mat
			expect(mat==brick,"Shared brick across all LODs")
			expect(mat.vertex_color_use_as_albedo,"Brick variation exported")
			for texture in [mat.albedo_texture,mat.normal_texture,mat.roughness_texture]:
				expect(texture!=null and texture.get_image().has_mipmaps(),"PBR texture and mipmaps")
	# Flue exists above low roof, only in the improved Workshop, at all LODs.
	var wf=preload("res://scripts/workshop_factory.gd")
	for kind in ["workshop","advanced_workshop"]:
		var model:Node3D=wf.create(kind)
		for node in model.find_children("*","MeshInstance3D",true,false):
			var flue:=false
			for i in range(node.mesh.get_surface_count()):
				for v in node.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]:
					var point:Vector3=node.transform*v
					if point.x< -2.2 and point.z>.35 and point.z<1.3 and point.y>3.5: flue=true
			expect(flue==(kind=="advanced_workshop"),"Only Workshop has raised flue")
		model.free()
	oven.free(); other.free()
	print("OVEN_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
