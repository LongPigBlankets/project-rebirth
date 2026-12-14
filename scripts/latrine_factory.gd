extends RefCounted
## One shared imported mesh per detail level. G1 keeps the original node name for old captures.
const RANGES := {"near": Vector2(0,45), "medium": Vector2(45,110), "far": Vector2(110,0)}

static func create(kind: String = "latrine") -> Node3D:
	var scene: PackedScene = load(Definitions.BUILDING_TYPES[kind].asset)
	var model := scene.instantiate() as Node3D
	model.name = "DarkTimberLatrine" if kind == "latrine" else kind
	for mesh in model.find_children("*", "MeshInstance3D", true, false):
		var limits: Vector2 = RANGES[str(mesh.name).get_slice("_", 1)]
		mesh.visibility_range_begin = limits.x
		mesh.visibility_range_end = limits.y
		mesh.visibility_range_begin_margin = 2 if limits.x > 0 else 0
		mesh.visibility_range_end_margin = 2 if limits.y > 0 else 0
		if kind != "latrine": continue
		for surface in mesh.mesh.get_surface_count():
			var mat := mesh.mesh.surface_get_material(surface) as StandardMaterial3D
			if mat != null and mat.resource_name == "Sanitation_wood":
				mat.normal_enabled = true
				mat.normal_texture = preload("res://assets/buildings/storage/timber_storage_Storage_Timber_Normal.png")
				mat.normal_scale = 0.4
				mat.roughness_texture = preload("res://assets/buildings/storage/timber_storage_Storage_Timber_Roughness.png")
	return model
