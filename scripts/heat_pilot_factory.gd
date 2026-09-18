extends RefCounted
## Isolated visual experiment. Default SteelFactory and saved games are unchanged.
const PATH="res://assets/buildings/steelworks/pilot/heat_source_pilot.glb"
const BASE=preload("res://scripts/steel_factory.gd")
static func create() -> Node3D:
	var model:Node3D=(load(PATH) as PackedScene).instantiate()
	model.name="DetailedSteel_heat_source_pilot"
	BASE.configure(model)
	for mesh in model.find_children("*","MeshInstance3D",true,false):
		for i in range(mesh.mesh.get_surface_count()):
			var mat:StandardMaterial3D=mesh.mesh.surface_get_material(i)
			mat.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
			mat.vertex_color_use_as_albedo=true
			# Bakes carry physical microrelief; keep it below the aliasing threshold.
			mat.normal_scale=.14
	return model
