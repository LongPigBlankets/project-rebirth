extends RefCounted
## Static Blender asset: one shared texture set, three mutually exclusive distance meshes.
const MODEL = preload("res://assets/buildings/tent/communal_tent.glb")
const RANGES = {"Tent_near":Vector2(0,45), "Tent_medium":Vector2(45,110), "Tent_far":Vector2(110,0)}

static func create() -> Node3D:
	var tent: Node3D = MODEL.instantiate()
	tent.name = "DetailedTent"
	configure(tent)
	return tent

static func configure(node: Node) -> void:
	if node is MeshInstance3D:
		preload("res://scripts/building_finish.gd").apply(node)
		var limits: Vector2 = RANGES.get(str(node.name), Vector2.ZERO)
		node.visibility_range_begin = limits.x
		node.visibility_range_end = limits.y
		# Hysteresis prevents threshold flicker without transparent cross-fade overdraw.
		node.visibility_range_begin_margin = 2.0 if limits.x > 0 else 0.0
		node.visibility_range_end_margin = 2.0 if limits.y > 0 else 0.0
		node.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	for child in node.get_children(): configure(child)
