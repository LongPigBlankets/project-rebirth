extends RefCounted
## Reversible presentation-only presets. No asset edits or additional render passes.
const IDS = ["baseline", "agx", "balanced", "soft", "overgrown", "pristine"]
const LABELS = ["Original (baseline)", "AgX only", "Balanced daylight", "Soft, muted daylight", "Overgrown day, moonlit night", "Pristine: photographic day, moonlit night"]
const PRESETS = {
	"baseline": {"agx":false, "sun":1.0, "fill":1.0, "exposure":1.0, "saturation":1.0},
	"agx": {"agx":true, "sun":1.0, "fill":1.0, "exposure":1.0, "saturation":1.0},
	"balanced": {"agx":true, "sun":0.86, "fill":1.12, "exposure":1.10, "saturation":0.82},
	"soft": {"agx":true, "sun":0.72, "fill":1.22, "exposure":1.16, "saturation":0.68},
	# Owner's choice after the look captures (docs/asset-roadmap/10-look-setups.md): the overgrown grade by day and
	# the soft moonlight grade by night, blended across dawn and dusk. "day" and "night" are multipliers on the
	# controller's baseline; glow = [intensity, strength, bloom, threshold]; ssao = [radius, intensity, power, detail];
	# colour cubes are assets/looks/lut_<name>.png with dusk_<day>_25/50/75 steps between them.
	"overgrown": {"agx":true, "sun":1.0, "fill":1.0, "exposure":1.0, "saturation":0.92,
		"day": {"lut":"overgrown","sun":0.90,"sun_color":"ffe2bd","ambient":1.25,"ambient_color":"c3d5da","fog_density":0.0009,"fog_color":"9fb3a8","exposure":1.00,"glow":[1.0,0.9,0.08,0.80],"ssao":[1.2,1.7,1.4,0.4],"saturation":0.92,"hearth":1.2},
		"night": {"lut":"moonlight","exposure":0.92,"ambient":0.62,"ambient_color":"3f5f9e","moon":1.4,"moon_color":"9fbcff","fog_density":0.0008,"fog_color":"1c2c4a","background":"101a2e","glow":[1.4,1.35,0.16,0.55],"hearth":2.6,"hearth_range":1.8,"emissive":2.4,"saturation":0.84}},
	# Photorealism pass (docs/lighting-looks.md): photographic daylight on Forward+ (a sun
	# on an inclined arc, a visible sky with clouds, bounce light, soft shadows, aerial
	# haze, bloom on glints; lighting_controller.gd _apply_photographic), the overgrown
	# look's moonlit night.
	"pristine": {"agx":true, "sun":1.0, "fill":1.0, "exposure":1.0, "saturation":1.0, "photographic":true,
		"day": {"lut":"pristine","sun":1.0,"sun_color":"","ambient":1.0,"ambient_color":"","fog_density":0.0014,"fog_color":"","exposure":1.0,"glow":[0.35,0.9,0.02,1.2],"ssao":[1.0,1.3,1.3,0.5],"saturation":1.0,"hearth":1.2},
		"night": {"lut":"moonlight","exposure":0.92,"ambient":0.62,"ambient_color":"3f5f9e","moon":1.4,"moon_color":"9fbcff","fog_density":0.0008,"fog_color":"1c2c4a","background":"101a2e","glow":[1.4,1.35,0.16,0.55],"hearth":2.6,"hearth_range":1.8,"emissive":2.4,"saturation":0.84}},
}

## The look a new or unknown preference gets. DEFAULT_VERSION counts changes of the
## default: preferences saved under an older one switch to the new default once.
const DEFAULT := "pristine"
const DEFAULT_VERSION := 2

static func validated(id: String) -> String:
	return id if PRESETS.has(id) else DEFAULT

static func terrain(view, id: String) -> void:
	var saturation: float = PRESETS[validated(id)].saturation
	var layer = view.map_layer.get_node("Terrain")
	# Ground/landscape/outcrop meshes share this one material. Grass chunks also
	# share their material, so changing two uniforms updates every spatial batch.
	layer.get_node("Ground").material_override.set_shader_parameter("look_saturation", saturation)
	layer.get_node("MeadowTufts").material_override.set_shader_parameter("look_saturation", saturation)
