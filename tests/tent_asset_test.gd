extends SceneTree
const Factory = preload("res://scripts/tent_factory.gd")
var checks := 0
var failures := 0
func expect(ok: bool, label: String) -> void:
	checks += 1
	if not ok: failures += 1; push_error(label)
func _init() -> void:
	var tent := Factory.create()
	var fabric: Material
	var previous := 100000
	for label in ["near", "medium", "far"]:
		var mesh := tent.find_child("Tent_" + label, true, false) as MeshInstance3D
		expect(mesh != null, "Named LOD exists: " + label)
		if mesh == null: continue
		var triangles := 0
		for surface in range(mesh.mesh.get_surface_count()):
			var arrays := mesh.mesh.surface_get_arrays(surface)
			triangles += (arrays[Mesh.ARRAY_INDEX].size() if arrays[Mesh.ARRAY_INDEX] != null else arrays[Mesh.ARRAY_VERTEX].size()) / 3
			var mat := mesh.mesh.surface_get_material(surface) as StandardMaterial3D
			expect(mat != null, "Standard PBR material")
			if mat == null or mat.resource_name != "Tent_Plastic": continue
			if fabric == null: fabric = mat
			expect(mat == fabric, "All LODs share the same fabric resource")
			expect(mat.albedo_texture != null and mat.normal_enabled and mat.normal_texture != null and mat.roughness_texture != null, "Baked colour, normal and roughness survive import")
			for texture in [mat.albedo_texture, mat.normal_texture, mat.roughness_texture]:
				if texture != null: expect(texture.get_image().has_mipmaps(), "Texture keeps mipmaps")
		print("TENT_LOD ", label, " triangles=", triangles, " surfaces=", mesh.mesh.get_surface_count())
		expect(triangles < previous, "LOD triangle count decreases")
		previous = triangles
		expect(triangles <= {"near":24000, "medium":5000, "far":2300}[label], "Within LOD budget")
		var bounds := mesh.transform * mesh.get_aabb()
		expect(bounds.position.x >= -6 and bounds.end.x <= 6 and bounds.position.z >= -4 and bounds.end.z <= 4, "Pegs and ropes fit the existing 12m by 8m footprint")
		expect(bounds.position.y >= 0 and bounds.end.y <= 4.3, "Asset grounded and covered by selection collider")
		var limits: Vector2 = Factory.RANGES[str(mesh.name)]
		expect(mesh.visibility_range_begin == limits.x and mesh.visibility_range_end == limits.y, "Engine-managed LOD ranges")
		expect(mesh.visibility_range_fade_mode == GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED, "No transparent LOD fade cost")
	expect(fabric != null, "Fabric found")
	tent.free()
	var housing: Array = preload("res://scripts/build_catalog.gd").grouped_buildings().housing
	for kind in ["housing_g2","housing_g3","housing_g4","housing_g5","dense_housing_g1","dense_housing_g2","dense_housing_g3"]:
		expect(housing.has(kind),kind+" is in the Housing menu")
		var building := Factory.create(kind)
		var prefix := ("DenseHousingG" if str(kind).begins_with("dense_") else "HousingG")+str(kind).right(1)+"_"
		for lod in ["near","medium","far"]:
			var mesh := building.find_child(prefix+lod,true,false) as MeshInstance3D
			var limits: Vector2 = Factory.RANGES["Tent_"+lod]
			expect(mesh != null and mesh.visibility_range_begin==limits.x and mesh.visibility_range_end==limits.y,kind+" "+lod+" draw distance")
			if kind=="dense_housing_g3" and lod=="near" and mesh!=null:
				var textured: Dictionary={}
				for surface in mesh.mesh.get_surface_count():
					var finish:=mesh.mesh.surface_get_material(surface) as StandardMaterial3D
					if finish!=null and finish.albedo_texture!=null:
						textured[finish.resource_name]=true
				for finish_name in ["Jura_limestone_panels","Thermally_modified_oak","Smoked_walnut","Courtyard_travertine","Oatmeal_linen","Flax_boucle"]:
					expect(textured.has(finish_name),"Installed G3 texture on "+finish_name)
		building.free()
	print("TENT_ASSET_TEST: %d checks, %d failures" % [checks, failures])
	quit(1 if failures else 0)
