extends RefCounted
const SUPPORTED=["coking_furnace","water_wheel","piston_chamber","shaft_corner","shaft_tee","shaft_cross","electric_turbine"]
const MAPS={"Power_Iron":"steelworks/ventilation/ventilation_salvaged_Pilot_Steelworks_Iron","Power_Brick":"steelworks/octagonal/heat_source_octagonal_Pilot_Kiln_Brick","Power_Stone":"steelworks/chamber/process_chamber_industrial_Pilot_Chamber_Refractory","Power_Blue":"steelworks/chamber/process_chamber_industrial_Pilot_Chamber_BlueShell","Power_Timber":"storage/timber_storage_Storage_Timber"}
static var materials:Dictionary={}
static func create(kind:String) -> Node3D:
	if kind not in SUPPORTED: return null
	var model:Node3D=load("res://assets/buildings/power/"+kind+".glb").instantiate()
	model.name="DetailedPower_"+kind
	model.set_script(preload("res://scripts/power_model.gd"))
	configure(model)
	return model
static func configure(node:Node) -> void:
	if node is MeshInstance3D:
		for index in range(node.mesh.get_surface_count()):
			var original:StandardMaterial3D=node.mesh.surface_get_material(index)
			var id:String=original.resource_name
			if not materials.has(id):
				var material:StandardMaterial3D=original.duplicate()
				material.vertex_color_use_as_albedo=true
				material.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
				material.normal_scale=.16
				if id=="Power_Timber": material.albedo_color=Color(.40,.32,.23)
				if id=="Power_Stone": material.albedo_color=Color(.52,.53,.51)
				if id=="Power_Brick": material.albedo_color=Color(.75,.70,.65)
				if MAPS.has(id):
					var prefix:String="res://assets/buildings/"+MAPS[id]
					var timber:bool=id=="Power_Timber"
					material.albedo_texture=load(prefix+("_Color.png" if timber else "_color.png"))
					material.normal_enabled=true
					material.normal_texture=load(prefix+("_Normal.png" if timber else "_normal.png"))
					material.roughness_texture=load(prefix+("_Roughness.png" if timber else "_roughness.png"))
				materials[id]=material
			node.set_surface_override_material(index,materials[id])
		var label:String=node.name
		if label.ends_with("_near"): node.visibility_range_end=40
		if label.ends_with("_medium"): node.visibility_range_begin=40; node.visibility_range_end=100
		if label.ends_with("_far"): node.visibility_range_begin=100
		node.visibility_range_fade_mode=GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
	for child in node.get_children(): configure(child)
