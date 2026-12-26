extends RefCounted
## Water quality presentation. High draws the river as a transparent water volume
## over the real riverbed (shaders/river_hq.gdshader), with refraction, screen-space
## reflections, spray and mist. Medium keeps its look as a translucent layer without
## copying the screen (shaders/river_mid.gdshader). Standard keeps the original opaque
## river shader. Presentation only: reads lighting, never simulation state.
const QUALITIES:=["standard","medium","high"]
const LABELS:=["Standard","Medium","High"]
const DEFAULT_QUALITY:="high"
const HIGH:=preload("res://shaders/river_hq.gdshader")
const MEDIUM:=preload("res://shaders/river_mid.gdshader")
const STANDARD:=preload("res://shaders/river.gdshader")
## Loaded only when High is in use, so Standard carries no extra texture memory.
const TEXTURES:={
	"water_normal":"res://assets/water/water_normal.png",
	"water_foam":"res://assets/water/water_foam.png",
	"water_caustics":"res://assets/water/water_caustics.png",
}
## Optical parameter sets for High. Temperate is the shader default.
const PRESETS:={
	"temperate":{"absorption":Vector3(0.42,0.13,0.18),"scattering":Vector3(0.22,0.24,0.23),"scatter_albedo":Vector3(0.085,0.152,0.138),"foam_color":Vector3(0.60,0.65,0.63),"foam_strength":1.0,"streak_strength":0.0},
	"clear":{"absorption":Vector3(0.36,0.10,0.11),"scattering":Vector3(0.16,0.18,0.18),"scatter_albedo":Vector3(0.07,0.15,0.16),"foam_color":Vector3(0.60,0.65,0.63),"foam_strength":1.0,"streak_strength":0.0},
	# Dusty grey-beige silt with plumes streaked along the current, not flat brown.
	"silty":{"absorption":Vector3(0.26,0.24,0.31),"scattering":Vector3(1.05,1.02,0.95),"scatter_albedo":Vector3(0.150,0.158,0.140),"streak_albedo":Vector3(0.330,0.312,0.268),"foam_color":Vector3(0.58,0.56,0.50),"foam_strength":0.8,"streak_strength":0.9},
	"polluted":{"absorption":Vector3(0.30,0.55,0.95),"scattering":Vector3(1.6,1.3,0.9),"scatter_albedo":Vector3(0.17,0.115,0.05),"foam_color":Vector3(0.55,0.52,0.42),"foam_strength":1.4,"streak_strength":0.0},
}

static func validated_quality(id:String) -> String:
	return id if id in QUALITIES else DEFAULT_QUALITY

static func is_high(material:ShaderMaterial) -> bool:
	return material!=null and material.shader==HIGH

## Every water quality draws its own sky reflection from the lighting (Standard only on
## Forward+, where the engine's sky radiance would turn it cyan).
static func follows_sky(material:ShaderMaterial) -> bool:
	return material!=null and material.shader in [HIGH,MEDIUM,STANDARD]

static func set_quality(view,quality:String) -> void:
	var terrain=view.map_layer.get_node("Terrain")
	var material:ShaderMaterial=terrain.water_material
	var level:=validated_quality(quality)
	var high:=level=="high"
	var shader:Shader={"high":HIGH,"medium":MEDIUM,"standard":STANDARD}[level]
	if material.shader!=shader: material.shader=shader
	if terrain.horizon!=null: terrain.horizon.sea.set_shader_parameter("local_reflections",high)
	# Ground, hills and outcrops share one material; the bed shows through High and Medium.
	terrain.get_node("Ground").material_override.set_shader_parameter("riverbed_detail",level!="standard")
	# Spray and mist belong to High; Standard keeps the original water's cost.
	for effect in ["RiverSpray","RiverMist"]:
		var node:Node3D=terrain.get_node_or_null(effect)
		if node!=null: node.visible=high
	if level!="standard": bind(material,view.lighting)
	else: sync_lighting(material,view.lighting)
	if high: sync_mist(terrain,view.lighting)

static func bind(material:ShaderMaterial,lighting) -> void:
	for id in TEXTURES: material.set_shader_parameter(id,load(TEXTURES[id]))
	sync_lighting(material,lighting)

static func apply_preset(material:ShaderMaterial,id:String) -> void:
	for key in PRESETS[id]: material.set_shader_parameter(key,PRESETS[id][key])

## Mist on the water follows the hour: thick at dawn, faint at night (river_mist.gd).
static func sync_mist(terrain,lighting) -> void:
	var mist=terrain.get_node_or_null("RiverMist")
	if mist==null: return
	mist.material_override.set_shader_parameter("mist_amount",mist.amount_at(lighting.last_hour))

static func sync_lighting(material:ShaderMaterial,lighting) -> void:
	# Reflections follow the procedural sky the environment already uses.
	var sky:ProceduralSkyMaterial=lighting.sky_material
	material.set_shader_parameter("sky_zenith",sky.sky_top_color)
	material.set_shader_parameter("sky_horizon",sky.sky_horizon_color)
	material.set_shader_parameter("sky_energy",sky.sky_energy_multiplier)
	material.set_shader_parameter("sun_visibility",lighting.daylight)
