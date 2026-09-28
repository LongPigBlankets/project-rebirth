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
## Forward+ lights the scene with the full sky radiance: shadows lift, foliage pales and
## nights turn bright compared with the Compatibility renderer the looks were approved on.
## Fitted against Compatibility captures of the baseline and overgrown looks at 10:00 and
## 21:30 (docs/renderer-look-match.md); blended by the night weight in between.
const FORWARD_DAY:={"ambient":0.45,"exposure":0.75,"saturation":1.26,"contrast":1.05,"sun":1.1,"sky":1.0,"fog_light":2.2}
const FORWARD_NIGHT:={"ambient":0.78,"exposure":0.40,"saturation":1.29,"contrast":1.05,"sun":1.0,"sky":0.52,"fog_light":1.0}
var forward_renderer:=RenderingServer.get_current_rendering_method()!="gl_compatibility"
## The sun rises across 05:00-06:00 and sets across 18:00-19:00. Each transition starts on the first
## hour and is complete one hour later. Dawn carries a little red; dusk carries more.
const DAWN_START:=5.0
const DAWN_END:=6.0
const DUSK_START:=18.0
const DUSK_END:=19.0
const DAWN_RED:=0.45
const DUSK_RED:=1.0
## Responses the environment cannot apply itself; the view reads them after update().
var night_weight:=0.0
var terrain_saturation:=1.0
var hearth_boost:=1.0
var hearth_range:=1.0
var emissive_boost:=1.0
var cubes:Dictionary={}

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
	settings.ssao_sharpness=0.85
	settings.ssao_light_affect=0.0
	settings.fog_enabled=true
	settings.fog_sky_affect=0.15
	# Back-face shadow rendering removes roof self-shadow striping. Bias keeps
	# grazing cascades stable; SSAO supplies short-range contact at the ground.
	sun.shadow_bias=0.5
	sun.shadow_normal_bias=2.0
	sun.shadow_reverse_cull_face=true
	update(12,1)

## 0 at night, 1 by day; each change takes exactly the dawn or dusk hour.
static func day_weight(hour:float) -> float:
	if hour<=DAWN_START or hour>=DUSK_END: return 0.0
	if hour<DAWN_END: return smoothstep(DAWN_START,DAWN_END,hour)
	if hour>DUSK_START: return 1.0-smoothstep(DUSK_START,DUSK_END,hour)
	return 1.0

static func bump(hour:float,start:float,peak:float,end:float) -> float:
	return smoothstep(start,peak,hour)*(1.0-smoothstep(peak,end,hour))

func update(hour:float,speed:float) -> float:
	if speed==0: return daylight
	if speed not in Definitions.DAY_NIGHT_SPEEDS: hour=12.0 # fast-forward holds steady noon light
	if hour==last_hour: return daylight
	last_hour=hour
	revision+=1
	var day:=day_weight(hour)
	var night:=1.0-day
	night_weight=night
	# The sun crosses the horizon at the start of dawn and the end of dusk; the arc peaks at noon.
	var angle:float=clampf((hour-DAWN_START)/(DUSK_END-DAWN_START),0.0,1.0)*PI
	var elevation:float=sin(angle)
	daylight=day*lerpf(0.55,1.0,pow(elevation,0.6))
	# Red at the horizon: a little at dawn, lingering briefly after it; more at dusk, building through golden hour.
	var dawn:=bump(hour,DAWN_START,5.6,6.7)*DAWN_RED
	var dusk:=bump(hour,17.2,18.45,DUSK_END)*DUSK_RED
	var golden:=(1.0-smoothstep(0.15,0.65,elevation))*day
	sun.rotation_degrees=Vector3(-rad_to_deg(angle),-90,0)
	sun.light_energy=0.95*daylight
	moon.rotation_degrees=Vector3(-42,35,0)
	moon.light_color=Color("b7ccef")
	moon.light_energy=0.55*night
	moon.visible=night>0.001
	environment.tonemap_exposure=lerpf(1.0,1.35,night)
	environment.tonemap_white=6.0
	environment.ambient_light_sky_contribution=lerpf(0.3,0.75,day)
	# Grazing sunlight needs extra depth bias, particularly with the 2048px map.
	sun.shadow_bias=lerpf(1.5,0.5,smoothstep(0.1,0.65,daylight))
	sun.light_color=Color("fff3dd").lerp(Color("ffbc82"),golden*0.6).lerp(Color("ffc9a0"),dawn).lerp(Color("ff8f5a"),dusk*0.9)
	environment.ambient_light_energy=lerpf(1.05,0.58,day)
	environment.ambient_light_color=Color("8e9fba").lerp(Color("d2dfe5"),day).lerp(Color("e3b7a4"),(dawn+dusk)*0.35)
	environment.background_color=Color("263449").lerp(Color("99adb6"),day).lerp(Color("b99c94"),dawn*0.45).lerp(Color("b8806f"),dusk*0.35)
	environment.fog_density=0.0004
	environment.fog_light_color=Color("354259").lerp(Color("a6b6bc"),day).lerp(Color("dcae98"),dawn*0.6).lerp(Color("d9927a"),dusk*0.5)
	environment.fog_light_energy=lerpf(0.35,0.4,day)
	sky_material.sky_top_color=Color("566b89").lerp(Color("789caf"),day).lerp(Color("7d86a6"),dawn*0.45).lerp(Color("6a5f8a"),dusk*0.35)
	sky_material.sky_horizon_color=Color("78879d").lerp(Color("ced7d7"),day).lerp(Color("e7b58e"),golden*0.35).lerp(Color("e9a27f"),dawn*0.8).lerp(Color("e5785a"),dusk*0.6)
	sky_material.ground_bottom_color=Color("292f34").lerp(Color("3b403a"),day)
	sky_material.ground_horizon_color=Color("485262").lerp(Color("b3b9b4"),day).lerp(Color("c9907a"),dusk*0.3)
	sky_material.sky_energy_multiplier=lerpf(0.95,1.1,day)
	sky_material.ground_energy_multiplier=lerpf(0.85,1.0,day)
	# Defaults a look may change; recomputed every time so switching looks is exactly reversible.
	environment.glow_enabled=false
	environment.adjustment_enabled=false
	environment.adjustment_color_correction=null
	environment.ssao_radius=0.7; environment.ssao_intensity=1.15; environment.ssao_power=1.25; environment.ssao_detail=0.25
	hearth_boost=1.0; hearth_range=1.0; emissive_boost=1.0
	var look: Dictionary = Looks.PRESETS[look_id]
	environment.tonemap_mode = Environment.TONE_MAPPER_AGX if look.agx else Environment.TONE_MAPPER_ACES
	# Leave nighttime fill/exposure multipliers unchanged; the chosen colour curve still applies.
	sun.light_energy *= float(look.sun)
	environment.ambient_light_energy *= lerpf(1.0, float(look.fill), day)
	environment.tonemap_exposure *= lerpf(1.0, float(look.exposure), day)
	terrain_saturation=float(look.saturation)
	if look.has("day") and look.has("night"): _apply_day_night(look.day,look.night,night,clampf(dawn+dusk,0.0,1.0))
	_match_renderer(night)
	return daylight

## Applied last, on top of whichever look is active, so every look transfers to Forward+.
func _match_renderer(night:float) -> void:
	environment.adjustment_saturation=1.0
	environment.adjustment_contrast=1.0
	if not forward_renderer: return
	var fix:={}
	for key in FORWARD_DAY: fix[key]=lerpf(float(FORWARD_DAY[key]),float(FORWARD_NIGHT[key]),night)
	environment.ambient_light_energy*=fix.ambient
	environment.tonemap_exposure*=fix.exposure
	environment.ambient_light_sky_contribution=clampf(environment.ambient_light_sky_contribution*fix.sky,0.0,1.0)
	sun.light_energy*=fix.sun
	environment.fog_light_energy*=fix.fog_light
	environment.adjustment_enabled=true
	environment.adjustment_saturation=fix.saturation
	environment.adjustment_contrast=fix.contrast

func _tint(base:Color,target:String,weight:float) -> Color:
	return base if target=="" else base.lerp(Color(target),weight)

func _cube(name:String) -> Texture:
	if not cubes.has(name): cubes[name]=load("res://assets/looks/lut_"+name+".png")
	return cubes[name]

## A look with separate day and night grades. Colour shifts follow the night weight; darkening lags it
## so dusk keeps its sky glow. The colour cube steps day -> 25 -> 50 -> 75 -> night so it never pops.
func _apply_day_night(d:Dictionary,nt:Dictionary,night:float,warm:float) -> void:
	var darken:=smoothstep(0.3,1.0,night)
	var keep:=1.0-0.6*warm # the red of dawn and dusk shows through the look's own tints
	sun.light_energy*=float(d.sun)
	sun.light_color=_tint(sun.light_color,d.sun_color,0.6*keep)
	moon.light_energy*=lerpf(1.0,float(nt.moon),night)
	moon.light_color=_tint(moon.light_color,nt.moon_color,0.8*night)
	environment.ambient_light_energy*=lerpf(float(d.ambient),float(nt.ambient),darken)
	environment.ambient_light_color=_tint(_tint(environment.ambient_light_color,d.ambient_color,0.6*(1.0-night)*keep),nt.ambient_color,0.7*night)
	environment.fog_density=lerpf(float(d.fog_density),float(nt.fog_density),darken)
	environment.fog_light_color=_tint(_tint(environment.fog_light_color,d.fog_color,0.7*(1.0-night)*keep),nt.fog_color,0.8*night)
	environment.background_color=_tint(environment.background_color,nt.background,0.8*darken)
	environment.tonemap_exposure*=lerpf(float(d.exposure),float(nt.exposure),darken)
	environment.glow_enabled=true
	environment.glow_intensity=lerpf(float(d.glow[0]),float(nt.glow[0]),night)
	environment.glow_strength=lerpf(float(d.glow[1]),float(nt.glow[1]),night)
	environment.glow_bloom=lerpf(float(d.glow[2]),float(nt.glow[2]),night)
	environment.glow_hdr_threshold=lerpf(float(d.glow[3]),float(nt.glow[3]),night)
	environment.glow_blend_mode=Environment.GLOW_BLEND_MODE_SCREEN if night>0.5 else Environment.GLOW_BLEND_MODE_SOFTLIGHT
	environment.ssao_radius=float(d.ssao[0]); environment.ssao_intensity=float(d.ssao[1]); environment.ssao_power=float(d.ssao[2]); environment.ssao_detail=float(d.ssao[3])
	var cube:String=d.lut
	if night>=0.875: cube=nt.lut
	elif night>=0.125: cube="dusk_%s_%d"%[d.lut,25 if night<0.375 else (50 if night<0.625 else 75)]
	environment.adjustment_enabled=true
	environment.adjustment_color_correction=_cube(cube)
	terrain_saturation=lerpf(float(d.saturation),float(nt.saturation),night)
	hearth_boost=lerpf(float(d.hearth),float(nt.hearth),night)
	hearth_range=lerpf(1.0,float(nt.hearth_range),night)
	emissive_boost=lerpf(1.0,float(nt.emissive),night)
