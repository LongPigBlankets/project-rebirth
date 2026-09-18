extends SceneTree
const Factory = preload("res://scripts/storage_factory.gd")
var checks := 0
var failures := 0
func expect(ok: bool, label: String) -> void:
	checks += 1
	if not ok: failures += 1; push_error(label)
func _init() -> void:
	var storage := Factory.create()
	var wood: Material
	var previous := 100000
	for label in ["near", "medium", "far"]:
		var mesh := storage.find_child("Storage_" + label, true, false) as MeshInstance3D
		expect(mesh != null, "Named LOD exists: " + label)
		if mesh == null: continue
		var triangles := 0
		for surface in range(mesh.mesh.get_surface_count()):
			var arrays := mesh.mesh.surface_get_arrays(surface)
			triangles += (arrays[Mesh.ARRAY_INDEX].size() if arrays[Mesh.ARRAY_INDEX] != null else arrays[Mesh.ARRAY_VERTEX].size()) / 3
			var mat := mesh.mesh.surface_get_material(surface) as StandardMaterial3D
			expect(mat != null, "Standard PBR material")
			if mat == null: continue
			expect(mat.transparency == BaseMaterial3D.TRANSPARENCY_DISABLED, "No alpha blending cost")
			if mat.resource_name != "Storage_Weathered_Timber": continue
			if wood == null: wood = mat
			expect(mat == wood, "Shared timber material across LODs")
			expect(mat.albedo_texture != null and mat.normal_enabled and mat.normal_texture != null and mat.roughness_texture != null, "PBR maps survive import")
			expect(mat.vertex_color_use_as_albedo, "Per-board weathering survives import")
			for texture in [mat.albedo_texture, mat.normal_texture, mat.roughness_texture]:
				if texture != null: expect(texture.get_image().has_mipmaps(), "Textures retain mipmaps")
		print("STORAGE_LOD ", label, " triangles=", triangles, " surfaces=", mesh.mesh.get_surface_count())
		expect(triangles < previous, "LOD triangle count decreases")
		previous = triangles
		expect(triangles <= {"near":30000, "medium":7000, "far":3500}[label], "Within triangle budget")
		expect(mesh.mesh.get_surface_count() <= 4, "At most four surfaces")
		var bounds := mesh.transform * mesh.get_aabb()
		expect(bounds.position.x >= -3 and bounds.end.x <= 3 and bounds.position.z >= -3 and bounds.end.z <= 3, "Fits existing 6m x 6m footprint")
		expect(bounds.position.y >= -0.001 and bounds.end.y <= 4.0, "Grounded and covered by collider")
		var limits: Vector2 = Factory.RANGES[str(mesh.name)]
		expect(mesh.visibility_range_begin == limits.x and mesh.visibility_range_end == limits.y, "Engine-managed LOD ranges")
		expect(mesh.visibility_range_fade_mode == GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED, "No transparent LOD fade")
	expect(wood != null, "Timber found")
	storage.free()
	print("STORAGE_ASSET_TEST: %d checks, %d failures" % [checks, failures])
	quit(1 if failures else 0)
