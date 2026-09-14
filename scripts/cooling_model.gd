extends Node3D
## Snapshot-driven presentation: no wall-clock animation or fluid simulation.
const INLET=Vector3(0,.92,-2.1)
const OUTLET=Vector3(0,.92,2.1)
const SprayShader=preload("res://shaders/cooling_spray.gdshader")
var parts:Dictionary={}
var bar_material:StandardMaterial3D
var spray_material:ShaderMaterial
var spraying:=false

func _cache() -> void:
	if not parts.is_empty(): return
	for id in ["CoolingCrank","PumpCrank","PumpLink","PumpPiston","CoolingBar","IncomingBar","CoolingSpray"]:
		var part:=find_child(id,true,false) as Node3D
		if part!=null: parts[id]=part
	if parts.size()!=7: return
	bar_material=StandardMaterial3D.new()
	bar_material.roughness=.8; bar_material.metallic=.35
	bar_material.emission_enabled=true
	bar_material.normal_enabled=true
	bar_material.normal_texture=load("res://assets/buildings/steelworks/ventilation/ventilation_salvaged_Pilot_Steelworks_Iron_normal.png")
	bar_material.normal_scale=.18
	bar_material.albedo_texture=load("res://assets/buildings/steelworks/ventilation/ventilation_salvaged_Pilot_Steelworks_Iron_color.png")
	bar_material.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	for mesh in parts.CoolingBar.get_children():
		if mesh is MeshInstance3D: mesh.material_override=bar_material
	spray_material=ShaderMaterial.new(); spray_material.shader=SprayShader
	for mesh in parts.CoolingSpray.get_children():
		if mesh is MeshInstance3D:
			mesh.material_override=spray_material
			mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mesh.visibility_range_begin=0; mesh.visibility_range_end=32
	parts.IncomingBar.hide() # Casting already displays the queued hot billet.

static func bar_position(progress:Variant) -> Vector3:
	var p:=clampf(DataSchema.number(progress),0,1)
	if p<.2: return INLET.lerp(Vector3(0,.92,0),smoothstep(0,.2,p))
	return Vector3(0,.92,0).lerp(OUTLET,smoothstep(.7,1,p))

func sync_cooling(progress:Variant,batches:Variant,active:bool,has_batch:bool,water_ready:bool,usable:bool=true) -> void:
	_cache()
	if parts.size()!=7: return
	var p:=clampf(DataSchema.number(progress),0,1)
	parts.CoolingBar.visible=usable and has_batch
	parts.CoolingBar.position=bar_position(p)
	var heat:=1.0-smoothstep(.18,.88,p)
	bar_material.albedo_color=Color(.8,.85,.85).lerp(Color(.85,.34,.10),heat)
	bar_material.emission=Color(1,.18,.015)
	bar_material.emission_energy_multiplier=.8*pow(heat,2.5)
	spraying=usable and active and has_batch and water_ready and p>=.18 and p<.78
	parts.CoolingSpray.visible=spraying
	spray_material.set_shader_parameter("phase",p*100)
	# Inactive snapshots retain their saved mechanical pose. No local timer.
	var angle:float=p*TAU*8 if has_batch else 0.0
	parts.CoolingCrank.rotation.x=angle
	parts.PumpCrank.rotation.x=angle
	var pin:=Vector3(1.25,.47-.10*sin(angle),.25+.10*cos(angle))
	var piston:=Vector3(1.25,.47,pin.z+sqrt(.25-pow(pin.y-.47,2)))
	parts.PumpPiston.position=piston
	var direction:=piston-pin
	parts.PumpLink.position=pin
	parts.PumpLink.basis=Basis(Quaternion(Vector3.UP,direction.normalized())).scaled(Vector3(1,direction.length(),1))
	parts.IncomingBar.hide()
