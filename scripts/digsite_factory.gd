extends RefCounted
## Static opaque LODs; terrain excavation remains owned by FrontierView.
const MODEL=preload("res://assets/buildings/digsite/rudimentary_digsite.glb")
const RANGES={"Digsite_near":Vector2(0,35),"Digsite_medium":Vector2(35,85),"Digsite_far":Vector2(85,0)}
static func create() -> Node3D:
	var station:Node3D=MODEL.instantiate(); station.name="DetailedDigsite"; configure(station); return station
static func configure(node:Node) -> void:
	if node is MeshInstance3D:
		for i in range(node.mesh.get_surface_count()):
			if node.mesh.surface_get_material(i).resource_name=="Digsite_Timber":
				node.set_surface_override_material(i,preload("res://scripts/workshop_factory.gd").wood_material())
		var limits:Vector2=RANGES[str(node.name)]
		node.visibility_range_begin=limits.x; node.visibility_range_end=limits.y
		node.visibility_range_begin_margin=2 if limits.x>0 else 0
		node.visibility_range_end_margin=2 if limits.y>0 else 0
		node.visibility_range_fade_mode=GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
	for child in node.get_children(): configure(child)
