extends SceneTree
const Factory=preload("res://scripts/pump_factory.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	var pump:=Factory.create(); var other:=Factory.create(); var previous:=100000
	for level in ["near","medium","far"]:
		var mesh:=pump.find_child("Pump_"+level,true,false) as MeshInstance3D
		expect(mesh!=null,"Named LOD exists")
		if mesh==null: continue
		var copy:=other.find_child(str(mesh.name),true,false) as MeshInstance3D
		expect(mesh.mesh==copy.mesh,"Instances share geometry")
		var triangles:=mesh.mesh.get_faces().size()/3
		print("PUMP_LOD ",level," triangles=",triangles," surfaces=",mesh.mesh.get_surface_count())
		expect(triangles<previous and triangles< {"near":5000,"medium":2000,"far":800}[level],"Decreasing bounded LODs")
		previous=triangles
		expect(mesh.mesh.get_surface_count()==3,"Three surfaces: timber, painted timber and residual water")
		var bounds:AABB=mesh.transform*mesh.get_aabb()
		expect(bounds.position.x>=-2 and bounds.end.x<=2 and bounds.position.z>=-2 and bounds.end.z<=2,"Fits 4m footprint")
		expect(bounds.position.y>=-.001 and bounds.end.y<1.65,"Grounded and shorter than an adult settler")
		expect(mesh.visibility_range_begin==Factory.RANGES[str(mesh.name)].x and mesh.visibility_range_end==Factory.RANGES[str(mesh.name)].y,"Engine managed LOD ranges")
		for i in range(mesh.mesh.get_surface_count()):
			var raw:Material=mesh.get_active_material(i)
			expect(raw.resource_name in ["Workshop_Timber","Pump_Painted_Timber","Pump_Residual_Water"],"No brick or metal materials remain")
			if raw is ShaderMaterial:
				expect(raw==Factory.paint_material(),"One shared painted-wood material")
				for parameter in ["timber_color","timber_normal","timber_roughness"]:
					var texture:Texture2D=raw.get_shader_parameter(parameter)
					expect(texture!=null and texture.get_image().has_mipmaps(),"Paint reuses mipmapped wood grain")
				continue
			var mat:=raw as StandardMaterial3D
			expect(mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"Opaque material")
			expect(is_zero_approx(mat.metallic),"No metallic wood or water")
			if mat.resource_name!="Workshop_Timber": continue
			var shared:Material=preload("res://scripts/workshop_factory.gd").wood_material()
			expect(mat==shared,"Shared material across buildings and LODs")
			expect(mat.vertex_color_use_as_albedo,"Timber variation exported")
			for texture in [mat.albedo_texture,mat.normal_texture,mat.roughness_texture]:
				expect(texture!=null and texture.get_image().has_mipmaps(),"PBR texture and mipmaps")
	pump.free(); other.free()
	print("PUMP_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
