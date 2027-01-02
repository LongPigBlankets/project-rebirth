extends RefCounted
## A reversible tint, not a texture edit. Copies are shared across buildings/LODs.
const TINTS = {
	"Storage_Weathered_Timber": Color(0.76,0.735,0.70),
	"Tent_Plastic": Color(0.95,0.95,0.95),
	"Tent_Reinforcement": Color(0.97,0.97,0.97),
	"Tent_Poles": Color(0.94,0.94,0.94),
}
static var materials: Dictionary = {}
const Tokens = preload("res://scripts/style_tokens.gd")
const Catalog = preload("res://scripts/data/catalog.gd")

## Industry of a building kind: the catalog entry's "industry", else the token default (metallurgy).
static func industry(kind: String) -> String:
	var row: Variant = Catalog.index("buildings").get(kind, {})
	var value := str(row.get("industry", "")) if row is Dictionary else ""
	return value if Tokens.has_industry(value) else Tokens.default_industry()

## Painted accent colour by industry, from data/catalog/style_tokens.json. Only the paintable shell
## material takes it; silver, black iron, brick and timber keep their own materials. The shell's colour map
## is neutral grey, so the tint from the tokens shows the industry's paint_color as written.
static func paint_accent(material: BaseMaterial3D, industry_name: String) -> void:
	if material == null: return
	# Older per-asset shells are not in the tokens; they keep the naming rule they were built under.
	var known := not Tokens.token_for(material.resource_name).is_empty()
	if not (Tokens.paintable(material.resource_name) if known else material.resource_name.contains("Blue")): return
	material.albedo_color = Tokens.paint(industry_name)

## The salvage and advanced kits, and the modules with pictures of their own, draw their finish themselves, colour, polish and wear, so the game adds nothing to it:
## polishing their steel a second time made it paler and glassier than the model. tests/finish_carried_over_test.gd compares them.
const FINISHED := ["Salvage", "Advanced", "Machine", "Press", "Drawing", "Saltworks", "Plant", "Electrolyser", "Granulator", "Settling", "Contactor"]
static func finished_in_blender(material_name: String) -> bool:
	return material_name.get_slice("_", 0) in FINISHED

## Metallic building surfaces otherwise import at roughness 1.0 and read as matte grey paint.
## Token materials say whether they are metal; older per-asset materials fall back to their metallic value.
static func polish_metal(material: BaseMaterial3D) -> void:
	if material == null or finished_in_blender(material.resource_name): return
	var known := not Tokens.token_for(material.resource_name).is_empty()
	if not (Tokens.is_metal(material.resource_name) if known else material.metallic >= 0.5): return
	var polish := Tokens.section("metal_polish")
	material.roughness = minf(material.roughness, float(polish.get("roughness_max", 0.32)))
	material.metallic_specular = float(polish.get("metallic_specular", 0.9))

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
