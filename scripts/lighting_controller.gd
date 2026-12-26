extends RefCounted
## Presentation only: sky fill, highlight response and short-range contact shade.
var environment:Environment
var sun:DirectionalLight3D
var moon:DirectionalLight3D
var sky_material:ProceduralSkyMaterial
var daylight:=1.0
var last_hour:float=-1.0
const Looks = preload("res://scripts/lighting_looks.gd")
const Weather = preload("res://scripts/weather.gd")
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
## Extra saturation as a photographic sun sinks (golden light, not grey).
var golden_saturation:=1.0
## The Pristine look's sky (shaders/pristine_sky.gdshader). sky_material stays the source
## other systems read (water reflections copy its colours), kept in step with it.
var sky:Sky
var pristine_sky:ShaderMaterial
## The Pristine sun crosses an inclined arc, as at about 50° north in late spring: rising
## in the east-north-east at 05:00, about 52° high in the south at noon, setting in the
## west-north-west at 19:00. East is +x, south is +z.
const LATITUDE:=50.0
const DECLINATION:=12.25
## Photographic day: the sky's fill as a multiple of its own colours, the sine of the
## sun's elevation over which its light turns gold, extra saturation by day and as the
## sun sinks. (Variables, so review captures can try others: GRASS_LOOK_LIGHT.)
var fill:=1.5
var gold_band:=Vector2(0.2,0.55)
var day_saturation:=1.12
var golden_saturation_peak:=1.18
## How saturated the day sky looks, as a multiple of its designed colours; the light it
## gives keeps them (pristine_sky.gdshader seen_saturation).
var sky_saturation:=1.5
## And how far its hue turns toward blue, as seen (radians).
var sky_hue:=0.09
## How much bluer, and less pale toward the horizon, the sky is drawn on a clear day (0 to
## 1, pristine_sky.gdshader horizon_blue); cloud greys it as before.
var horizon_blue:=1.0
## And how much more again as the last cloud clears. The sky between scattered clouds is
## the same blue, but clouds hide the palest band at the horizon and their white makes the
## blue read deeper; a cloudless sky shows the whole pale fade, so it is drawn deeper to
## read the same.
var clear_blue:=0.6
## The weather (weather.gd; the Pristine look's clouds and rain): the share of the sky the
## clouds cover on each day of the cycle (one value for the same every day), and the game's
## seed, which picks the days and hours of rain (world_view.gd sets it).
var weather:Array=Weather.CYCLE.duplicate()
var weather_seed:=0
## Captures: 0 or more forces that much rain, with full cloud and wet ground at the same
## strength; 0 keeps every day dry (only the cycle's cloud). Below 0 the weather rules.
var rain_override:=-1.0
## The weather now: how hard it rains and how wet the ground is (0 to 1).
var rain_amount:=0.0
var wetness:=0.0

## How hard rain falls on screen: only the Pristine look's sky has the weather.
func rain_shown() -> float:
	return rain_amount if _clouds_look else 0.0
## Fair-weather clouds (clouds.gdshaderinc): the share of the sky they cover now (from the
## weather), how much of the sun a cloud holds back from the ground under it, the layer's
## altitude, metres per repeat of its noise (clouds are about a tenth of it across), and
## how far the wind carries them in a game hour. At 1x a game hour plays in six seconds,
## so real winds aloft would race the shadows across the valley: these drift a cloud's
## shadow across it in about half a minute. They drift with the grass's prevailing wind.
var cloud_cover:=0.0
var cloud_shadow:=0.75
## On a cloudy day the clouds are thicker: greyer, and holding back this much of the sun;
## a day of full cloud is a grey deck that lets through only a little of it.
var cloud_shadow_thick:=0.85
var cloud_shadow_full:=0.93
var cloud_altitude:=1100.0
var cloud_scale:=6000.0
var cloud_drift:=50.0
const CLOUD_WIND:=Vector2(0.88,0.47)
## Game hours since the start (world_view.gd sets it before each update): the clouds' clock.
var game_hours:=12.0
var cloud_noise:ImageTexture
var cloud_histogram:=PackedInt32Array()
## How many samples of the noise reach each density or more, densest first (index i holds
## density 255 - i), for cloud_threshold().
var cloud_reach:=PackedInt32Array()
## The threshold last worked out, and the cover it was for.
var _threshold:=1.0
var _threshold_cover:=-1.0
## The sky's radiance in reflections at a graze (linear), for the grass's sheen.
var reflected_sky:=Vector3.ZERO
## What the shaders were last given: how far the wind has carried the clouds, the cloud
## layer and the grass's sheen.
var cloud_offset:=Vector2.ZERO
var cloud_layer:=Vector4.ZERO
var sky_sheen:=Vector3.ZERO
var cloud_fill:=0.2
## The lighting sky's mean luminance over the upper half under a clear sky (linear), for
## cloud_fill.
var sky_fill:=0.0
## The light as last worked out, for the clouds (_publish_clouds()): whether the look has
## them, the day's weight, and the sun's luminance on a face turned to it.
var _clouds_look:=false
var _clouds_day:=0.0
var _sun_luminance:=0.0
## The sky a blade mirrors, as a share of the sun's light, under a clear sky.
var _clear_sheen:=Vector3.ZERO
## The look's fog colour and sun scatter before the weather greys and dims them.
var _fog_colour:=Color.WHITE
var _fog_scatter:=0.0

func set_look(id: String) -> void:
	id = Looks.validated(id)
	if id == look_id: return
	look_id = id
	# Photographic looks take the sun's soft shadows at high quality: at the default
	# (low) sampling, leaves in each other's penumbra show a stipple of noise.
	var photographic:bool=Looks.PRESETS[look_id].get("photographic",false)
	RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_HIGH if photographic else RenderingServer.SHADOW_QUALITY_SOFT_LOW)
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
	sky=Sky.new()
	sky.sky_material=sky_material
	pristine_sky=ShaderMaterial.new()
	pristine_sky.shader=preload("res://shaders/pristine_sky.gdshader")
	# Tiled 3D detail for the sky volume. The seeded 2D field below still
	# controls weather, positions, shadows and reflected cloud coverage.
	var detail:=NoiseTexture3D.new()
	detail.width=64
	detail.height=64
	detail.depth=64
	detail.seamless=true
	var generator:=FastNoiseLite.new()
	generator.seed=72941
	generator.frequency=0.075
	generator.fractal_octaves=4
	detail.noise=generator
	pristine_sky.set_shader_parameter("erosion",detail)
	settings.sky=sky
	_make_cloud_noise()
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
	# The wind moves the clouds and the weather changes with game time, also at speeds that
	# hold the light steady.
	var drift:=-CLOUD_WIND.normalized()*cloud_drift*game_hours
	cloud_offset=Vector2(fposmod(drift.x,cloud_scale),fposmod(drift.y,cloud_scale))
	RenderingServer.global_shader_parameter_set("cloud_offset",cloud_offset)
	var cover:=Weather.cover(game_hours,weather_seed,weather) if rain_override<0.0 else maxf(Weather.cycle_cover(game_hours,weather),rain_override)
	var rain:=Weather.rain(game_hours,weather_seed) if rain_override<0.0 else rain_override
	var wet:=Weather.wetness(game_hours,weather_seed) if rain_override<0.0 else rain_override
	if cover!=cloud_cover or rain!=rain_amount or wet!=wetness:
		cloud_cover=cover
		rain_amount=rain
		wetness=wet
		_publish_clouds()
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
	# Godot resets fog density whenever the fog mode is set, so the mode comes first and
	# only changes when the look does.
	var depth_fog:bool=Looks.PRESETS[look_id].get("photographic",false) and forward_renderer
	var fog_mode:=Environment.FOG_MODE_DEPTH if depth_fog else Environment.FOG_MODE_EXPONENTIAL
	if environment.fog_mode!=fog_mode: environment.fog_mode=fog_mode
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
	var photographic:bool=look.get("photographic",false) and forward_renderer
	golden_saturation=1.0
	sky.sky_material=pristine_sky if photographic else sky_material
	environment.background_mode=Environment.BG_SKY if photographic else Environment.BG_COLOR
	environment.ssil_enabled=photographic
	environment.fog_aerial_perspective=0.0
	environment.fog_sun_scatter=0.0
	sun.light_angular_distance=0.0
	sun.shadow_normal_bias=2.0
	if photographic: _apply_photographic(hour,day,night,dawn,dusk)
	_match_renderer(night,photographic)
	_publish_sky(photographic,day)
	return daylight

## The cloud layer's noise (clouds.gdshaderinc), seamless: red, cumulus a few hundred
## metres across; green, the fields and clear spells that gather them, kilometres wide.
## Also the histogram of the density they make, so a share of cloud cover gives the density
## threshold.
func _make_cloud_noise() -> void:
	var cumulus:=FastNoiseLite.new()
	cumulus.seed=31337
	cumulus.noise_type=FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	cumulus.frequency=0.0146
	cumulus.fractal_type=FastNoiseLite.FRACTAL_FBM
	cumulus.fractal_octaves=4
	var fields:=FastNoiseLite.new()
	fields.seed=7121
	fields.noise_type=FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	fields.frequency=0.0045
	fields.fractal_type=FastNoiseLite.FRACTAL_FBM
	fields.fractal_octaves=2
	var r:=cumulus.get_seamless_image(512,512,false,false,0.1,true)
	var g:=fields.get_seamless_image(512,512,false,false,0.1,true)
	r.convert(Image.FORMAT_L8)
	g.convert(Image.FORMAT_L8)
	var rd:=r.get_data()
	var gd:=g.get_data()
	var data:=PackedByteArray()
	data.resize(rd.size()*2)
	cloud_histogram.resize(256)
	cloud_histogram.fill(0)
	for i in range(rd.size()):
		data[i*2]=rd[i]
		data[i*2+1]=gd[i]
		if i%3==0: cloud_histogram[clampi(int(float(rd[i])*(0.7+0.6*float(gd[i])/255.0)),0,255)]+=1
	cloud_reach.resize(256)
	var reached:=0
	for v in range(255,-1,-1):
		reached+=cloud_histogram[v]
		cloud_reach[255-v]=reached
	var image:=Image.create_from_data(512,512,false,Image.FORMAT_RG8,data)
	image.generate_mipmaps()
	cloud_noise=ImageTexture.create_from_image(image)
	RenderingServer.global_shader_parameter_set("cloud_noise",cloud_noise)

## The cloud density above which the sky is cloud, for a share of it covered.
func cloud_threshold(cover:float) -> float:
	if cloud_reach.is_empty() or cover<=0.0: return 1.0
	# The densest density whose samples, with all denser ones, make up the share.
	var i:=cloud_reach.bsearch(ceili(cover*cloud_reach[255]),true)
	return float(255-mini(i,255))/255.0

## What the land's shaders read from the sky (shader globals): the cloud layer and the
## sun it shades, and the sky's reflection for the grass's sheen as a share of the sun's
## light (sunlight.gdshaderinc). Clouds and their shadows come with the Pristine look only
## (its sky draws them).
func _publish_sky(photographic:bool,day:float) -> void:
	var toward:=sun.basis.z.normalized()
	RenderingServer.global_shader_parameter_set("cloud_sun",toward)
	var sky:=reflected_sky
	if not photographic:
		var h:=sky_material.sky_horizon_color.srgb_to_linear()*sky_material.sky_energy_multiplier
		sky=Vector3(h.r,h.g,h.b)
	var s:=sun.light_color.srgb_to_linear()*sun.light_energy*PI
	_clear_sheen=Vector3.ZERO
	if sun.light_energy>0.001: _clear_sheen=Vector3(sky.x/maxf(s.r,1e-3),sky.y/maxf(s.g,1e-3),sky.z/maxf(s.b,1e-3))*day
	_clouds_look=photographic
	_clouds_day=day
	_sun_luminance=(s.r*0.2126+s.g*0.7152+s.b*0.0722)/PI
	_publish_clouds()

## The cloud layer for the shaders (clouds.gdshaderinc), at the cover the weather gives, and
## the sky's fill for the cloud shadows of standard materials (cloud_shade.gdshader).
func _publish_clouds() -> void:
	var clouds:=_clouds_look and cloud_cover>0.0
	if cloud_cover!=_threshold_cover:
		_threshold_cover=cloud_cover
		_threshold=cloud_threshold(cloud_cover)
	# Scattered fair-weather cloud below a third of the sky, a cloudy day's thick cloud
	# from three quarters, and a grey deck of full cloud from four fifths.
	var overcast:=smoothstep(0.3,0.75,cloud_cover)
	var deck:=smoothstep(0.8,1.0,cloud_cover)
	if pristine_sky!=null:
		pristine_sky.set_shader_parameter("overcast",overcast)
		pristine_sky.set_shader_parameter("deck",deck)
		pristine_sky.set_shader_parameter("rain",rain_amount)
		pristine_sky.set_shader_parameter("horizon_blue",horizon_blue*(1.0+clear_blue*(1.0-smoothstep(0.0,0.3,cloud_cover)))*(1.0-deck)*_clouds_day)
	var shadow:=lerpf(lerpf(cloud_shadow,cloud_shadow_thick,overcast),cloud_shadow_full,deck)
	cloud_layer=Vector4(cloud_altitude,cloud_scale,_threshold if clouds else 1.0,shadow*_clouds_day if clouds else 0.0)
	RenderingServer.global_shader_parameter_set("cloud_layer",cloud_layer)
	# Under cloud a blade mirrors the clouds' grey, darker in rain.
	var grey_sheen:=_clear_sheen.dot(Vector3(0.2126,0.7152,0.0722))
	sky_sheen=_clear_sheen.lerp(Vector3(grey_sheen,grey_sheen,grey_sheen),minf(cloud_cover*1.25,1.0) if _clouds_look else 0.0)*(1.0-0.38*rain_amount if _clouds_look else 1.0)
	RenderingServer.global_shader_parameter_set("sky_sheen",sky_sheen)
	# Rain wets the land (its shaders darken and gloss it) and only falls with the clouds.
	RenderingServer.global_shader_parameter_set("rain_wetness",wetness if _clouds_look else 0.0)
	RenderingServer.global_shader_parameter_set("rain_amount",rain_amount if _clouds_look else 0.0)
	if _clouds_look:
		# Rain thickens the air: the far hills fade into grey within about a kilometre.
		# Under a deck of cloud the sun no longer brightens the haze.
		var haze:=maxf(0.3*deck,rain_amount)
		environment.fog_depth_begin=lerpf(300.0,150.0,haze)
		environment.fog_depth_end=lerpf(2500.0,1100.0,haze)
		var grey:=_fog_colour.get_luminance()
		environment.fog_light_color=_fog_colour.lerp(Color(grey,grey,grey),maxf(deck*0.6,rain_amount*0.8))
		environment.fog_sun_scatter=_fog_scatter*(1.0-deck)
	# The fill on a face as a share of the sun's light on a face turned to it: the lighting
	# sky, its clouds about twice as bright as the clear sky they hide.
	if _clouds_look and _sun_luminance>1e-3: cloud_fill=sky_fill*(1.0+cloud_cover)/_sun_luminance
	RenderingServer.global_shader_parameter_set("cloud_fill",cloud_fill)

## Solar elevation and azimuth (radians; azimuth from south, positive west) at an hour.
static func sun_path(hour:float) -> Vector2:
	var phi:=deg_to_rad(LATITUDE)
	var delta:=deg_to_rad(DECLINATION)
	# Sunrise at 05:00 and sunset at 19:00 put the hour angle at ±105° there.
	var h:=(hour-12.0)/7.0*deg_to_rad(105.0)
	var elevation:=asin(sin(phi)*sin(delta)+cos(phi)*cos(delta)*cos(h))
	var azimuth:=atan2(sin(h),cos(h)*sin(phi)-tan(delta)*cos(phi))
	return Vector2(elevation,azimuth)

## Photographic daylight: a strong sun against a blue sky's fill, bounce light (SSIL),
## a soft-edged sun (PCSS), haze that deepens toward the mountains and blooms only on
## real highlights (glints on water, wet stone, polished metal). Night is the look's
## moonlit grade, which _apply_day_night has already set.
func _apply_photographic(hour:float,day:float,night:float,dawn:float,dusk:float) -> void:
	var path:=sun_path(clampf(hour,DAWN_START-0.5,DUSK_END+0.5))
	var e:=path.x
	var toward:=Vector3(-cos(e)*sin(path.y),sin(e),cos(e)*cos(path.y))
	sun.basis=Basis.looking_at(-toward,Vector3.UP if absf(toward.y)<0.99 else Vector3.BACK)
	var high:=smoothstep(-0.03,0.45,sin(e))
	var low:=1.0-smoothstep(0.08,0.5,sin(e))
	# A low sun lights the ground at a graze: the eye (and a photographer) opens up as it
	# sinks. dim: 0 once the sun is a third of the way up, 1 at the horizon.
	var dim:=(1.0-smoothstep(0.05,0.55,sin(e)))*day
	sun.light_energy=lerpf(0.0,2.3,high)*day
	# About 5,500 K high, 3,000 K once the sun is a dozen degrees up; only the last few
	# degrees above the horizon redden.
	var red:=1.0-smoothstep(0.0,0.12,sin(e))
	var gold:=1.0-smoothstep(gold_band.x,gold_band.y,sin(e))
	var warm:=Color("fff6ea").lerp(Color("ffcf99"),low).lerp(Color("ffc27a"),gold)
	sun.light_color=warm.lerp(Color("ffc39a"),dawn*0.6).lerp(Color("ff9a62"),red*maxf(dusk,dawn))
	# A sun disc's true size (0.53 degrees) blurs shadows more than it should at the
	# shadow map's resolution: a little smaller keeps leaf flecks crisp.
	sun.light_angular_distance=0.3
	# A grazing sun needs more normal bias, or distant slopes band with shadow acne.
	sun.shadow_normal_bias=lerpf(2.0,4.0,low)
	daylight=day*lerpf(0.35,1.0,high)
	# The sky: blue overhead and still blue low down, pale only in the last few degrees,
	# warm around the sun at dawn and dusk; a deep navy by night.
	var zenith:=Color("2a5aa8").lerp(Color("2d60b2"),high).lerp(Color("4a5a92"),dusk*0.5).lerp(Color("1a2c55"),night)
	var horizon:=Color("9dbad8").lerp(Color("a6c2de"),high).lerp(Color("f0c49a"),(dawn+dusk)*0.7).lerp(Color("3a4e70"),night)
	pristine_sky.set_shader_parameter("seen_saturation",lerpf(1.0,sky_saturation,day))
	pristine_sky.set_shader_parameter("seen_hue",sky_hue*day)
	pristine_sky.set_shader_parameter("zenith",zenith)
	pristine_sky.set_shader_parameter("horizon",horizon)
	pristine_sky.set_shader_parameter("glow_color",Color("ffb070").lerp(Color("ff7a4a"),dusk))
	pristine_sky.set_shader_parameter("glow_amount",clampf(low*0.6+dawn+dusk,0.0,1.0)*day)
	# Round a low sun (about 20 degrees up until it sets), as seen: its glare, rays through
	# gaps in the clouds, clouds lit from the side and below, and from a few degrees up the
	# earth's shadow and the Belt of Venus opposite it. The glow (bloom) blooms more round it.
	var setting:=(1.0-smoothstep(0.03,0.34,sin(e)))*smoothstep(-0.03,0.0,sin(e))
	pristine_sky.set_shader_parameter("sun_glare",setting)
	pristine_sky.set_shader_parameter("sun_rays",setting)
	pristine_sky.set_shader_parameter("cloud_sunset",(1.0-smoothstep(0.06,0.3,sin(e)))*smoothstep(-0.05,0.0,sin(e)))
	pristine_sky.set_shader_parameter("venus_belt",1.0-smoothstep(0.02,0.12,sin(e)))
	environment.glow_intensity=lerpf(environment.glow_intensity,0.55,setting*day)
	environment.glow_hdr_threshold=lerpf(environment.glow_hdr_threshold,1.0,setting*day)
	# Below the horizon the sky map is the sunlit meadow: its warm olive bounce lights the
	# undersides of crowns and the shaded side of trunks.
	pristine_sky.set_shader_parameter("ground_color",Color("7a7550").lerp(Color("141a18"),night))
	# AgX bleaches a bright sky: by day it is drawn at 0.7, lower still as exposure opens up
	# for a low sun, so the sky stays about eight to ten times the grass.
	var sky_energy:=lerpf(1.0,0.7,day)/lerpf(1.0,1.6,dim)
	pristine_sky.set_shader_parameter("energy",sky_energy)
	# Cream in the afternoon, orange only as the sun sets.
	pristine_sky.set_shader_parameter("cloud_lit",Color("fffaf2").lerp(Color("fff0d8"),gold*0.6).lerp(Color("ffb880"),red*0.8).lerp(Color("5a6a8a"),night))
	pristine_sky.set_shader_parameter("cloud_shade",Color("8f9cb0").lerp(Color("a07a78"),dusk*0.6).lerp(Color("141c2c"),night))
	pristine_sky.set_shader_parameter("stars",smoothstep(0.6,1.0,night))
	# Water reflections read the procedural sky's colours: keep them the same sky.
	sky_material.sky_top_color=zenith
	sky_material.sky_horizon_color=horizon
	# Fill from the sky: open shade two to three stops under the sun, not black (a clear
	# sky gives about a fifth of the light on open ground). By day all fill comes from the
	# sky (ambient_light_energy then has no effect), so it is set by drawing the sky's
	# lighting cubemap brighter than the sky looks: 1.5 times the sky's own colours.
	environment.ambient_light_source=Environment.AMBIENT_SOURCE_SKY
	environment.ambient_light_sky_contribution=lerpf(environment.ambient_light_sky_contribution,1.0,day)
	# At night the sky is drawn brighter than the light it gives (a navy sky over moonlit
	# ground), so the moonlit fill stays as the look set it.
	var light_boost:=lerpf(0.3,fill/sky_energy,day)
	pristine_sky.set_shader_parameter("light_boost",light_boost)
	# The sky a blade mirrors at a graze: the lighting sky just above the horizon (its haze
	# lifts it a fifth; its lighting pass keeps 70% of its colour).
	var h:=horizon.srgb_to_linear()
	var grey:=h.r*0.2126+h.g*0.7152+h.b*0.0722
	reflected_sky=Vector3(lerpf(grey,h.r,0.7),lerpf(grey,h.g,0.7),lerpf(grey,h.b,0.7))*1.19*sky_energy*light_boost
	# The fill a face gets: the lighting sky between its zenith and its hazy horizon.
	var z:=zenith.srgb_to_linear()
	sky_fill=(z.r*0.2126+z.g*0.7152+z.b*0.0722+grey*1.19)*0.5*sky_energy*light_boost
	# Water reflects and is lit by the procedural sky's colours at its energy (water_look.gd):
	# match the fill the land gets.
	sky_material.sky_energy_multiplier=lerpf(sky_material.sky_energy_multiplier,1.35,day)
	environment.ssil_radius=3.0
	environment.ssil_intensity=lerpf(0.4,0.8,day)
	environment.ssil_sharpness=0.9
	# Aerial perspective: clear air over the valley, the far hills and mountains fading
	# into the sky's colour from about 300 m; the haze glows toward the sun.
	environment.fog_depth_begin=300.0
	environment.fog_depth_end=2500.0
	environment.fog_depth_curve=1.3
	environment.fog_light_color=horizon
	_fog_colour=horizon
	environment.fog_light_energy=lerpf(environment.fog_light_energy,1.0,day)
	environment.fog_density=lerpf(environment.fog_density,0.4,day)
	environment.fog_aerial_perspective=0.8*day
	environment.fog_sun_scatter=lerpf(0.3,0.5,dim)*day
	_fog_scatter=environment.fog_sun_scatter
	environment.fog_sky_affect=0.15
	environment.tonemap_mode=Environment.TONE_MAPPER_AGX
	environment.tonemap_exposure*=lerpf(1.0,1.25,day)*lerpf(1.0,1.8,dim)
	golden_saturation=lerpf(1.0,golden_saturation_peak,dim)

## Applied last, on top of whichever look is active, so every look transfers to Forward+.
## The photographic look was made on Forward+ by day, so only its night is corrected.
func _match_renderer(night:float,photographic:bool=false) -> void:
	environment.adjustment_saturation=1.0
	environment.adjustment_contrast=1.0
	if not forward_renderer: return
	var fix:={}
	# AgX flattens colour; the photographic day restores some. Its contrast comes from the
	# colour cube's S-curve: this adjustment pivots on mid-grey and would clip the shade.
	var day_fix:={"ambient":1.0,"exposure":1.0,"saturation":day_saturation,"contrast":1.0,"sun":1.0,"sky":1.0,"fog_light":1.0}
	for key in FORWARD_DAY: fix[key]=lerpf(float(day_fix[key]) if photographic else float(FORWARD_DAY[key]),float(FORWARD_NIGHT[key]),night)
	environment.ambient_light_energy*=fix.ambient
	environment.tonemap_exposure*=fix.exposure
	environment.ambient_light_sky_contribution=clampf(environment.ambient_light_sky_contribution*fix.sky,0.0,1.0)
	sun.light_energy*=fix.sun
	environment.fog_light_energy*=fix.fog_light
	environment.adjustment_enabled=true
	environment.adjustment_saturation=fix.saturation*(golden_saturation if photographic else 1.0)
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
