extends SceneTree
const Factory=preload("res://scripts/steel_factory.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	# The octagonal Heat Source, which the brick fire tunnel replaced on 24 December 2026. It is still in the project.
	var model:Node3D=load("res://assets/buildings/steelworks/octagonal/heat_source_octagonal.glb").instantiate(); Factory.configure(model)
	for level in ["near","medium","far"]:
		var mesh:MeshInstance3D=model.find_child("Steel_"+level,true,false)
		var soot_vertices:=0
		var exposed_brick:=false
		var dark_neutral:=true
		for surface in range(mesh.mesh.get_surface_count()):
			var material:StandardMaterial3D=mesh.get_active_material(surface)
			var arrays:Array=mesh.mesh.surface_get_arrays(surface)
			var vertices:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
			var colors:PackedColorArray=arrays[Mesh.ARRAY_COLOR]
			for i in range(vertices.size()):
				var point:Vector3=mesh.transform*vertices[i]
				if absf(point.y-3.08)>.0001: continue
				if material.resource_name!="Vault_Charcoal": exposed_brick=true; continue
				soot_vertices+=1
				# StandardMaterial stores its base color in sRGB; vertex attributes
				# and our authored reflectance limits are linear.
				var color:Color=material.albedo_color.srgb_to_linear()*colors[i]
				if soot_vertices==1: print(level," base=",material.albedo_color," vertex=",colors[i]," linear_product=",color)
				if maxf(color.r,maxf(color.g,color.b))>.012: dark_neutral=false
				if maxf(color.r,maxf(color.g,color.b))-minf(color.r,minf(color.g,color.b))>.002: dark_neutral=false
				expect(material.albedo_texture==null and material.roughness>=.99,"Matte unpatterned soot "+level)
		expect(soot_vertices>=8,"Entire octagonal roof covered "+level)
		expect(not exposed_brick,"No coplanar exposed brick "+level)
		expect(dark_neutral,"Neutral black soot albedo "+level)
		expect(mesh.mesh.get_surface_count()==5,"No added material draw calls "+level)
	model.free()
	print("SOOT_ROOF_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
