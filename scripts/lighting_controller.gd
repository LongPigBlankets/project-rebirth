extends RefCounted
## Presentation only: sky fill, highlight response and short-range contact shade.
var environment:Environment
var sun:DirectionalLight3D
var moon:DirectionalLight3D
var sky_material:ProceduralSkyMaterial
var daylight:=1.0
var last_hour:float=-1.0
const Looks = preload("res://scripts/lighting_looks.gd")
var look_id: String = "baseline"
## Increments whenever update() recomputes, so dependants re-sync only on change.
var revision: int = 0

func set_look(id: String) -> void:
	id = Looks.validated(id)
	if id == look_id: return
	look_id = id
	var hour := last_hour if last_hour >= 0 else 12.0
	last_hour = -1.0
	# Applying a look while paused must update immediately at the frozen time.
	update(hour, 1)

func configure(settings:Environment,light:DirectionalLight3D) -> void:
	environment=settings
	sun=light
	moon=DirectionalLight3D.new()
	moon.name="Moonlight"
	moon.light_color=Color("b7ccef")
	moon.shadow_enabled=false # Readable relief without another shadow-map pass.
	moon.light_specular=0.25
	sun.get_parent().add_child(moon)
	sky_material=ProceduralSkyMaterial.new()
	var sky:=Sky.new()
	sky.sky_material=sky_material
	settings.sky=sky
	settings.background_mode=Environment.BG_COLOR
	settings.reflected_light_source=Environment.REFLECTION_SOURCE_SKY
	settings.ambient_light_source=Environment.AMBIENT_SOURCE_SKY
	settings.ambient_light_sky_contribution=0.75
	settings.tonemap_mode=Environment.TONE_MAPPER_ACES
	settings.tonemap_exposure=1.0
	settings.tonemap_white=6.0
	settings.ssao_enabled=true
	settings.ssao_radius=0.7
	settings.ssao_intensity=1.15
	settings.ssao_power=1.25
	settings.ssao_detail=0.25
	settings.ssao_sharpness=0.85
	settings.ssao_light_affect=0.0
	settings.fog_enabled=true
	settings.fog_density=0.0004
	settings.fog_sky_affect=0.15
	# Back-face shadow rendering removes roof self-shadow striping. Bias keeps
	# grazing cascades stable; SSAO supplies short-range contact at the ground.
	sun.shadow_bias=0.5
	sun.shadow_normal_bias=2.0
	sun.shadow_reverse_cull_face=true
	update(12,1)
func update(hour:float,speed:float) -> float:
	if speed==0: return daylight
	if speed not in [0.5,1.0,2.0]: hour=12.0
	if hour==last_hour: return daylight
	last_hour=hour
	revision+=1
	var angle:float=(hour-6.0)*PI/12.0
	daylight=maxf(0,sin(angle)) if hour>6 and hour<18 else 0.0
	var sky_day:=smoothstep(-0.18,0.45,sin(angle))
	var golden:=1.0-smoothstep(0.08,0.60,daylight)
	sun.rotation_degrees=Vector3(-rad_to_deg(angle),-90,0)
	sun.light_energy=0.95*pow(daylight,0.7)
	var night:=1.0-smoothstep(-0.12,0.18,sin(angle))
	moon.rotation_degrees=Vector3(-42,35,0)
	moon.light_energy=0.55*night
	moon.visible=night>0.001
	environment.tonemap_exposure=lerpf(1.0,1.35,night)
	environment.ambient_light_sky_contribution=lerpf(0.3,0.75,sky_day)
	# Grazing sunlight needs extra depth bias, particularly with the 2048px map.
	sun.shadow_bias=lerpf(1.5,0.5,smoothstep(0.1,0.65,daylight))
	sun.light_color=Color("fff3dd").lerp(Color("ffbc82"),golden)
	environment.ambient_light_energy=lerpf(1.05,0.58,sky_day)
	environment.ambient_light_color=Color("8e9fba").lerp(Color("d2dfe5"),sky_day)
	environment.background_color=Color("263449").lerp(Color("99adb6"),sky_day)
	environment.fog_light_color=Color("354259").lerp(Color("a6b6bc"),sky_day)
	environment.fog_light_energy=lerpf(0.35,0.4,sky_day)
	sky_material.sky_top_color=Color("566b89").lerp(Color("789caf"),sky_day)
	sky_material.sky_horizon_color=Color("78879d").lerp(Color("ced7d7"),sky_day)
	if daylight>0:
		sky_material.sky_horizon_color=sky_material.sky_horizon_color.lerp(Color("e7b58e"),golden*0.35)
	sky_material.ground_bottom_color=Color("292f34").lerp(Color("3b403a"),sky_day)
	sky_material.ground_horizon_color=Color("485262").lerp(Color("b3b9b4"),sky_day)
	sky_material.sky_energy_multiplier=lerpf(0.95,1.1,sky_day)
	sky_material.ground_energy_multiplier=lerpf(0.85,1.0,sky_day)
	var look: Dictionary = Looks.PRESETS[look_id]
	environment.tonemap_mode = Environment.TONE_MAPPER_AGX if look.agx else Environment.TONE_MAPPER_ACES
	# Leave nighttime fill/exposure multipliers unchanged; the chosen colour curve still applies.
	sun.light_energy *= float(look.sun)
	environment.ambient_light_energy *= lerpf(1.0, float(look.fill), sky_day)
	environment.tonemap_exposure *= lerpf(1.0, float(look.exposure), sky_day)
	return daylight
