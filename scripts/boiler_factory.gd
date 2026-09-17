extends RefCounted
## Visual only: keeps the existing hot-water recipe and worker/access contracts.
const MODEL=preload("res://assets/buildings/boiler/coal_boiler.glb")
static func create() -> Node3D:
	var model:Node3D=MODEL.instantiate(); model.name="DetailedCoalBoiler"
	preload("res://scripts/power_factory.gd").configure(model,"power")
	for mesh in model.find_children("*","MeshInstance3D",true,false):
		for i in range(mesh.mesh.get_surface_count()):
			var material:StandardMaterial3D=mesh.get_active_material(i)
			if material.resource_name=="Boiler_Shell":
				material.albedo_color=Color(.35,.38,.40)
				material.albedo_texture=preload("res://assets/buildings/steelworks/ventilation/ventilation_salvaged_Pilot_Steelworks_Iron_color.png")
				material.normal_enabled=true; material.normal_scale=.14
				material.normal_texture=preload("res://assets/buildings/steelworks/ventilation/ventilation_salvaged_Pilot_Steelworks_Iron_normal.png")
				material.roughness_texture=preload("res://assets/buildings/steelworks/ventilation/ventilation_salvaged_Pilot_Steelworks_Iron_roughness.png")
	return model
