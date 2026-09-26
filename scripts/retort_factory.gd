extends RefCounted
## Retort and cooling-module assets. Distinct material families, shared LOD policy.
const SUPPORTED=["retort", "brick_retort", "alloy_retort", "condenser", "coolant_valve"]
const RETORTS=["retort", "brick_retort", "alloy_retort"]
const MAPS={"Retort_Brick":"steelworks/octagonal/heat_source_octagonal_Pilot_Kiln_Brick","Retort_Stone":"steelworks/chamber/process_chamber_industrial_Pilot_Chamber_Refractory","Retort_Fittings":"steelworks/ventilation/ventilation_salvaged_Pilot_Steelworks_Iron"}
static var materials:Dictionary={}
static func create(kind:String="retort") -> Node3D:
	var routed:bool=kind not in SUPPORTED and preload("res://scripts/module_routes.gd").factory(kind)=="retort"
	if kind not in SUPPORTED and not routed: return null
	var asset:String="copper_retort" if kind=="retort" else kind
	var path:String=preload("res://scripts/module_routes.gd").asset(kind) if routed else "res://assets/buildings/retort/"+asset+".glb"
	if not ResourceLoader.exists(path): return null
	var model:Node3D=load(path).instantiate()
	model.name="CopperRetort" if kind=="retort" else kind.to_pascal_case()
	configure(model,preload("res://scripts/building_finish.gd").industry(kind))
	preload("res://scripts/module_pose_model.gd").bind(model,preload("res://scripts/module_routes.gd").row(kind))
	return model
static func configure(node:Node,paint_industry:String="chemistry") -> void:
	if node is MeshInstance3D:
		for index in range(node.mesh.get_surface_count()):
			var original:StandardMaterial3D=node.mesh.surface_get_material(index)
			var id:String=original.resource_name
			var key:String=id+"|"+paint_industry
			if not materials.has(key):
				var material:StandardMaterial3D=original.duplicate()
				material.vertex_color_use_as_albedo=true
				material.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
				if MAPS.has(id):
					var prefix:String="res://assets/buildings/"+MAPS[id]
					material.albedo_texture=load(prefix+"_color.png")
					material.normal_texture=load(prefix+"_normal.png"); material.normal_enabled=true; material.normal_scale=.16
					material.roughness_texture=load(prefix+"_roughness.png")
				if id=="Retort_Stone": material.albedo_color=Color(.55,.53,.5)
				if id=="Retort_Brick": material.albedo_color=Color(.7,.66,.6)
				preload("res://scripts/building_finish.gd").polish_metal(material)
				preload("res://scripts/building_finish.gd").paint_accent(material,paint_industry)
				materials[key]=material
			node.set_surface_override_material(index,materials[key])
		if str(node.name).ends_with("_near"): node.visibility_range_end=40
		if str(node.name).ends_with("_medium"): node.visibility_range_begin=40; node.visibility_range_end=100
		if str(node.name).ends_with("_far"): node.visibility_range_begin=100
		node.visibility_range_begin_margin=2 if node.visibility_range_begin>0 else 0
		node.visibility_range_end_margin=2 if node.visibility_range_end>0 else 0
	for child in node.get_children(): configure(child,paint_industry)
