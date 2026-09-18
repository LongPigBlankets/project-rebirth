extends RefCounted
## A reversible tint, not a texture edit. Copies are shared across buildings/LODs.
const TINTS = {
	"Storage_Weathered_Timber": Color(0.76,0.735,0.70),
	"Tent_Plastic": Color(0.95,0.95,0.95),
	"Tent_Reinforcement": Color(0.97,0.97,0.97),
	"Tent_Poles": Color(0.94,0.94,0.94),
}
static var materials: Dictionary = {}
# Metallic building surfaces otherwise import at roughness 1.0 and read as matte grey paint.
const METAL_ROUGHNESS := 0.32
const METAL_SPECULAR := 0.9

# Painted accent colour by industry. Only the shared painted-shell materials (named *Blue*) take it;
# silver, black iron, brick and timber keep their own materials. Tints multiply the blue-shell texture,
# so values above 1 lift channels the texture lacks.
const PAINT := {
	"metallurgy": Color(0.65, 0.72, 0.84),
	"manufacturing": Color(2.00, 0.95, 0.30),
	"chemistry": Color(0.88, 0.61, 0.68),
	"power": Color(1.28, 0.28, 0.22),
}
const INDUSTRY := {
	"water_wheel": "power", "piston_chamber": "power", "shaft_corner": "power", "shaft_tee": "power",
	"shaft_cross": "power", "electric_turbine": "power", "boiler": "power",
	"retort": "chemistry", "brick_retort": "chemistry", "alloy_retort": "chemistry",
	"condenser": "chemistry", "coolant_valve": "chemistry",
	"workshop": "manufacturing", "advanced_workshop": "manufacturing",
	"burner_g1": "metallurgy", "burner_g2": "metallurgy", "burner_g3": "metallurgy", "burner_g4": "metallurgy",
	"process_chamber_g2": "metallurgy", "process_chamber_g3": "metallurgy", "process_chamber_g4": "metallurgy",
	"injection_lance": "metallurgy", "electric_injection_lance": "metallurgy",
}

static func industry(kind: String) -> String:
	return INDUSTRY.get(kind, "metallurgy")

static func paint_accent(material: BaseMaterial3D, industry_name: String) -> void:
	if material == null or not material.resource_name.contains("Blue"): return
	material.albedo_color = PAINT.get(industry_name, PAINT.metallurgy)

static func polish_metal(material: BaseMaterial3D) -> void:
	if material == null or material.metallic < 0.5: return
	material.roughness = minf(material.roughness, METAL_ROUGHNESS)
	material.metallic_specular = METAL_SPECULAR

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
