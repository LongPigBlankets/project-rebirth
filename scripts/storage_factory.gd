extends RefCounted
## Shared opaque Blender asset; only one mesh LOD renders at a time.
const MODEL = preload("res://assets/buildings/storage/timber_storage.glb")
const RANGES = {
	"Storage_near": Vector2(0, 40),
	"Storage_medium": Vector2(40, 100),
	"Storage_far": Vector2(100, 0),
}

static func create() -> Node3D:
	var storage: Node3D = MODEL.instantiate()
	storage.name = "DetailedStorage"
	configure(storage)
	return storage

static func configure(node: Node) -> void:
	if node is MeshInstance3D:
		preload("res://scripts/building_finish.gd").apply(node)
		var limits: Vector2 = RANGES.get(str(node.name), Vector2.ZERO)
		node.visibility_range_begin = limits.x
		node.visibility_range_end = limits.y
		node.visibility_range_begin_margin = 2 if limits.x > 0 else 0
		node.visibility_range_end_margin = 2 if limits.y > 0 else 0
		node.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	for child in node.get_children(): configure(child)
