extends RefCounted
## A reversible tint, not a texture edit. Copies are shared across buildings/LODs.
const TINTS = {
	"Storage_Weathered_Timber": Color(0.76,0.735,0.70),
	"Tent_Plastic": Color(0.95,0.95,0.95),
	"Tent_Reinforcement": Color(0.97,0.97,0.97),
	"Tent_Poles": Color(0.94,0.94,0.94),
}
static var materials: Dictionary = {}

static func apply(mesh: MeshInstance3D) -> void:
	for surface in range(mesh.mesh.get_surface_count()):
		var source := mesh.mesh.surface_get_material(surface) as StandardMaterial3D
		if source == null or not TINTS.has(source.resource_name): continue
		var key := source.get_instance_id()
		if not materials.has(key):
			var copy := source.duplicate() as StandardMaterial3D
			copy.albedo_color = source.albedo_color * TINTS[source.resource_name]
			materials[key] = copy
		mesh.set_surface_override_material(surface, materials[key])
