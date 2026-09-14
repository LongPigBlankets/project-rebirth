extends RefCounted
const MODEL=preload("res://assets/buildings/oven/brick_oven.glb")
const RANGES={"Oven_near":Vector2(0,35),"Oven_medium":Vector2(35,85),"Oven_far":Vector2(85,0)}
static func create() -> Node3D:
	var oven:Node3D=MODEL.instantiate(); oven.name="DetailedOven"; configure(oven); return oven
static func configure(node:Node) -> void:
	if node is MeshInstance3D:
		var limits:Vector2=RANGES[str(node.name)]
		node.visibility_range_begin=limits.x; node.visibility_range_end=limits.y
		node.visibility_range_begin_margin=2 if limits.x>0 else 0
		node.visibility_range_end_margin=2 if limits.y>0 else 0
		node.visibility_range_fade_mode=GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
	for child in node.get_children(): configure(child)
