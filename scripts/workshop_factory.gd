extends RefCounted
## Shared opaque Blender meshes. Godot handles LOD culling; no per-frame scripts.
const MODELS={
	"workshop":preload("res://assets/buildings/workshops/rudimentary_workshop.glb"),
	"advanced_workshop":preload("res://assets/buildings/workshops/workshop.glb"),
}
const RANGES={"near":Vector2(0,45),"medium":Vector2(45,110),"far":Vector2(110,0)}
static var timber:StandardMaterial3D

static func wood_material() -> StandardMaterial3D:
	if timber!=null: return timber
	timber=StandardMaterial3D.new(); timber.resource_name="Workshop_Timber"
	timber.albedo_color=Color(0.76,0.735,0.70)
	timber.albedo_texture=preload("res://assets/buildings/storage/timber_storage_Storage_Timber_Color.png")
	timber.normal_enabled=true; timber.normal_scale=0.4
	timber.normal_texture=preload("res://assets/buildings/storage/timber_storage_Storage_Timber_Normal.png")
	timber.roughness_texture=preload("res://assets/buildings/storage/timber_storage_Storage_Timber_Roughness.png")
	timber.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
	timber.roughness=0.95; timber.vertex_color_use_as_albedo=true
	timber.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return timber

static func create(kind:String) -> Node3D:
	var routed:=preload("res://scripts/module_routes.gd").factory(kind)=="workshop"
	var path:=preload("res://scripts/module_routes.gd").asset(kind)
	if not MODELS.has(kind) and (not routed or not ResourceLoader.exists(path)): return null
	var node:Node3D=load(path).instantiate() if routed and ResourceLoader.exists(path) else MODELS[kind].instantiate()
	node.name="DetailedRudimentaryWorkshop" if kind=="workshop" else "DetailedWorkshop"
	configure(node,preload("res://scripts/building_finish.gd").industry(kind))
	preload("res://scripts/module_pose_model.gd").bind(node,preload("res://scripts/module_routes.gd").row(kind))
	if preload("res://scripts/module_routes.gd").row(kind).get("conveyor_visual",{}).get("family","")=="flat":
		preload("res://scripts/conveyors/flat_conveyor_visual.gd").bind(node)
	return node

static func configure(node:Node,_paint_industry:String="manufacturing") -> void:
	if node is MeshInstance3D:
		for i in range(node.mesh.get_surface_count()):
			var material:Material=node.mesh.surface_get_material(i)
			if material.resource_name=="Workshop_Timber": node.set_surface_override_material(i,wood_material())
			elif material is StandardMaterial3D:
				var tinted:StandardMaterial3D=material.duplicate()
				tinted.vertex_color_use_as_albedo=true
				tinted.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
				preload("res://scripts/building_finish.gd").polish_metal(tinted)
				preload("res://scripts/building_finish.gd").paint_accent(tinted,_paint_industry)
				node.set_surface_override_material(i,tinted)
		var level:String=str(node.name).get_slice("_",str(node.name).count("_"))
		var limits:Vector2=RANGES.get(level,Vector2.ZERO)
		node.visibility_range_begin=limits.x; node.visibility_range_end=limits.y
		# Separate LOD meshes must not have independent hysteresis dead zones.
		node.visibility_range_begin_margin=0
		node.visibility_range_end_margin=0
		node.visibility_range_fade_mode=GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
	for child in node.get_children(): configure(child,_paint_industry)
