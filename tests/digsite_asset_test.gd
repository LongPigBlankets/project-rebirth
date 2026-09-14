extends SceneTree
const Factory=preload("res://scripts/digsite_factory.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	var station:=Factory.create(); var other:=Factory.create(); var previous:=100000
	for level in ["near","medium","far"]:
		var mesh:=station.find_child("Digsite_"+level,true,false) as MeshInstance3D
		expect(mesh!=null,"Named LOD exists")
		if mesh==null: continue
		var copy:=other.find_child(str(mesh.name),true,false) as MeshInstance3D
		expect(mesh.mesh==copy.mesh,"Instances share geometry")
		var triangles:=mesh.mesh.get_faces().size()/3
		print("DIGSITE_LOD ",level," triangles=",triangles," surfaces=",mesh.mesh.get_surface_count())
		expect(triangles<previous and triangles< {"near":10000,"medium":3000,"far":1500}[level],"Decreasing bounded LODs")
		previous=triangles
		expect(mesh.mesh.get_surface_count()==3,"Three surfaces")
		var bounds:AABB=mesh.transform*mesh.get_aabb()
		expect(bounds.position.x>=-2 and bounds.end.x<=2 and bounds.position.z>=-2 and bounds.end.z<=2,"Fits 4m footprint")
		expect(bounds.position.y>=-.001 and bounds.end.y<=4,"Grounded and inside selection collider")
		expect(mesh.visibility_range_begin==Factory.RANGES[str(mesh.name)].x and mesh.visibility_range_end==Factory.RANGES[str(mesh.name)].y,"Engine managed LOD ranges")
		for i in range(mesh.mesh.get_surface_count()):
			var mat:=mesh.get_active_material(i) as StandardMaterial3D
			expect(mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"Opaque material")
			if mat.resource_name!="Workshop_Timber": continue
			expect(mat==preload("res://scripts/workshop_factory.gd").wood_material(),"Timber material shared with workshop")
			expect(mat.vertex_color_use_as_albedo,"Timber weathering exported")
			for texture in [mat.albedo_texture,mat.normal_texture,mat.roughness_texture]:
				expect(texture!=null and texture.get_image().has_mipmaps(),"PBR texture and mipmaps")
	expect(station.find_children("*","Light3D",true,false).is_empty(),"No extra lights")
	station.free(); other.free()
	print("DIGSITE_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
