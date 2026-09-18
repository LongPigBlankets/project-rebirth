extends RefCounted
## Reversible presentation-only presets. No asset edits or additional render passes.
const IDS = ["baseline", "agx", "balanced", "soft"]
const LABELS = ["Original (baseline)", "AgX only", "Balanced daylight", "Soft, muted daylight"]
const PRESETS = {
	"baseline": {"agx":false, "sun":1.0, "fill":1.0, "exposure":1.0, "saturation":1.0},
	"agx": {"agx":true, "sun":1.0, "fill":1.0, "exposure":1.0, "saturation":1.0},
	"balanced": {"agx":true, "sun":0.86, "fill":1.12, "exposure":1.10, "saturation":0.82},
	"soft": {"agx":true, "sun":0.72, "fill":1.22, "exposure":1.16, "saturation":0.68},
}

static func validated(id: String) -> String:
	return id if PRESETS.has(id) else "baseline"

static func terrain(view, id: String) -> void:
	var saturation: float = PRESETS[validated(id)].saturation
	var layer = view.map_layer.get_node("Terrain")
	# Ground/landscape/outcrop meshes share this one material. Grass chunks also
	# share their material, so changing two uniforms updates every spatial batch.
	layer.get_node("Ground").material_override.set_shader_parameter("look_saturation", saturation)
	layer.get_node("MeadowTufts").material_override.set_shader_parameter("look_saturation", saturation)
