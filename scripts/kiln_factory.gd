extends RefCounted
const MODEL=preload("res://assets/buildings/kiln/rudimentary_kiln.glb")
const RANGES={"Kiln_near":Vector2(0,40),"Kiln_medium":Vector2(40,100),"Kiln_far":Vector2(100,0)}
static var masonry:StandardMaterial3D
static func brick_material() -> StandardMaterial3D:
	if masonry!=null: return masonry
	masonry=StandardMaterial3D.new(); masonry.resource_name="Kiln_Brick"
	masonry.albedo_texture=preload("res://assets/buildings/oven/brick_oven_Oven_Clay_Color.png")
	masonry.albedo_color=Color(.86,.83,.80); masonry.roughness=.98
	masonry.normal_enabled=true; masonry.normal_scale=.30
	masonry.normal_texture=preload("res://assets/buildings/oven/brick_oven_Oven_Clay_Normal.png")
	masonry.roughness_texture=preload("res://assets/buildings/oven/brick_oven_Oven_Clay_Roughness.png")
	masonry.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
	masonry.vertex_color_use_as_albedo=true; masonry.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return masonry
static func create() -> Node3D:
	var kiln:Node3D=MODEL.instantiate(); kiln.name="DetailedRudimentaryKiln"; configure(kiln); return kiln
static func configure(node:Node) -> void:
	if node is MeshInstance3D:
		for i in range(node.mesh.get_surface_count()):
			if node.mesh.surface_get_material(i).resource_name=="Kiln_Brick": node.set_surface_override_material(i,brick_material())
		var limits:Vector2=RANGES[str(node.name)]
		node.visibility_range_begin=limits.x; node.visibility_range_end=limits.y
		node.visibility_range_begin_margin=2 if limits.x>0 else 0
		node.visibility_range_end_margin=2 if limits.y>0 else 0
		node.visibility_range_fade_mode=GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
	for child in node.get_children(): configure(child)
