extends SceneTree
## Look-setup captures: applies a day setup and a night setup (environment values + colour LUTs), blended by
## the controller's night factor, to the same 24-module scene with lit hearths, a campfire and active lines.
## See docs/asset-roadmap/10-look-setups.md. Run with --rendering-method gl_compatibility or forward_plus.
## REBIRTH_LOOK_OUT = output dir; REBIRTH_LOOK_PASS = "first" (five setups), "second" (default) or "cycle" (the shipped
## controller with the chosen look across dawn, day, dusk and night).
const KINDS=["process_chamber","alloy_retort","brick_retort","retort","condenser","coolant_valve","heat_source","carbon_feeder","rudimentary_ventilation","casting_mould","cooling","exhaust_tower","exhaust_chimneys","coking_furnace","electric_turbine","piston_chamber","shaft_tee","shaft_cross","boiler","kiln","improvised_kitchen","furnace","advanced_workshop","storage"]
# Day setups: multipliers on the hour's baseline from lighting_controller.gd. glow = [intensity, strength, bloom, threshold]; ssao = [radius, intensity, power, detail].
const DAY={
	"clean":     {"lut":"clean","sun":1.00,"sun_color":"","ambient":1.05,"ambient_color":"","fog_density":0.0004,"fog_color":"","exposure":1.05,"white":6.0,"glow":[0.8,0.6,0.05,0.95],"ssao":[0.7,1.15,1.25,0.25],"saturation":1.00,"hearth":1.0},
	"overgrown": {"lut":"overgrown","sun":0.90,"sun_color":"ffe2bd","ambient":1.25,"ambient_color":"c3d5da","fog_density":0.0009,"fog_color":"9fb3a8","exposure":1.00,"white":6.0,"glow":[1.0,0.9,0.08,0.80],"ssao":[1.2,1.7,1.4,0.4],"saturation":0.92,"hearth":1.2},
	"bleached":  {"lut":"bleached","sun":1.15,"sun_color":"fff7ea","ambient":0.85,"ambient_color":"d9d2c4","fog_density":0.0007,"fog_color":"c9bfae","exposure":1.10,"white":5.0,"glow":[0.7,0.5,0.03,0.95],"ssao":[0.8,1.3,1.25,0.3],"saturation":0.75,"hearth":1.0},
	"hearth":    {"lut":"hearth","sun":0.95,"sun_color":"","ambient":1.00,"ambient_color":"","fog_density":0.0005,"fog_color":"","exposure":1.00,"white":6.0,"glow":[1.1,1.2,0.10,0.70],"ssao":[0.7,1.15,1.25,0.25],"saturation":0.95,"hearth":1.8},
	"reclaimed": {"lut":"reclaimed","sun":0.92,"sun_color":"ffe2bd","ambient":1.12,"ambient_color":"c3d5da","fog_density":0.0007,"fog_color":"9fb3a8","exposure":1.00,"white":6.0,"glow":[1.0,1.0,0.08,0.78],"ssao":[1.0,1.45,1.3,0.3],"saturation":0.94,"hearth":1.3},
}
# Night setups: multipliers on the night baseline, weighted by the night factor. "previous" is the first-pass hearth night.
const NIGHT={
	"previous":  {"lut":"hearth","exposure":1.6,"ambient":1.0,"ambient_color":"","moon":1.0,"moon_color":"","fog_density":0.0005,"fog_color":"","background":"","glow":[1.1,1.2,0.10,0.70],"glow_screen":false,"hearth":1.8,"hearth_range":1.0,"emissive":1.0,"saturation":0.95},
	"moonlight_soft": {"lut":"moonlight","exposure":0.92,"ambient":0.62,"ambient_color":"3f5f9e","moon":1.4,"moon_color":"9fbcff","fog_density":0.0008,"fog_color":"1c2c4a","background":"101a2e","glow":[1.4,1.35,0.16,0.55],"glow_screen":true,"hearth":2.6,"hearth_range":1.8,"emissive":2.4,"saturation":0.84},
	"moonlight": {"lut":"moonlight","exposure":0.78,"ambient":0.45,"ambient_color":"3f5f9e","moon":1.5,"moon_color":"9fbcff","fog_density":0.0009,"fog_color":"1c2c4a","background":"101a2e","glow":[1.5,1.4,0.18,0.50],"glow_screen":true,"hearth":3.0,"hearth_range":2.0,"emissive":2.6,"saturation":0.80},
}
var app
var out:String
var luts:Dictionary={}
var hearth_lights:Dictionary={} # building id -> [light, base energy, base range]
var emissive_base:Dictionary={} # material instance id -> [material, base multiplier]
var fire_lights:Array=[] # other building lights (campfire): [light, base range]; energy stays with the flame animation
var failures:=0
func _init() -> void: run.call_deferred()
func expect(ok:bool,label:String) -> void:
	if not ok: failures+=1; push_error(label)
func lut(name:String) -> Texture3D:
	if not luts.has(name):
		var tex=load("res://assets/looks/lut_"+name+".png")
		expect(tex is Texture3D,"LUT "+name+" imported as Texture3D")
		luts[name]=tex
	return luts[name]
func set_hour(hour:float) -> void:
	app.simulation._world.elapsed=hour*3600
	app.simulation.publish(); app._sync_snapshot()
	app.view.lighting.last_hour=-1.0 # force a baseline recompute so setup multipliers never compound
	app.view.update_lighting(1)
func terrain_saturation(value:float) -> void:
	var terrain=app.view.map_layer.get_node("Terrain")
	terrain.get_node("Ground").material_override.set_shader_parameter("look_saturation",value)
	terrain.get_node("MeadowTufts").material_override.set_shader_parameter("look_saturation",value)
func tint(base:Color,target:String,weight:float) -> Color:
	return base if target=="" else base.lerp(Color(target),weight)
func apply(day:Dictionary,night:Dictionary,hour:float,saturation_override:float=-1.0,hearth_override:float=-1.0) -> void:
	set_hour(hour)
	var n:float=app.view.lighting.night_weight
	var nd:float=smoothstep(0.3,1.0,n) # darkening lags the colour shift so dusk keeps its sky glow
	var env:Environment=app.view.environment_settings
	var sun:DirectionalLight3D=app.view.sunlight
	var moon:DirectionalLight3D=app.view.lighting.moon
	sun.light_energy*=float(day.sun); sun.light_color=tint(sun.light_color,day.sun_color,0.6)
	moon.light_energy*=lerpf(1.0,float(night.moon),n); moon.light_color=tint(moon.light_color,night.moon_color,0.8*n)
	env.ambient_light_energy*=lerpf(float(day.ambient),float(night.ambient),nd)
	env.ambient_light_color=tint(tint(env.ambient_light_color,day.ambient_color,0.6*(1.0-n)),night.ambient_color,0.7*n)
	env.fog_density=lerpf(float(day.fog_density),float(night.fog_density),nd)
	env.fog_light_color=tint(tint(env.fog_light_color,day.fog_color,0.7*(1.0-n)),night.fog_color,0.8*n)
	env.background_color=tint(env.background_color,night.background,0.8*nd)
	env.tonemap_mode=Environment.TONE_MAPPER_AGX
	env.tonemap_exposure*=lerpf(float(day.exposure),float(night.exposure),nd); env.tonemap_white=float(day.white)
	var glow:Array=[]
	for i in range(4): glow.append(lerpf(float(day.glow[i]),float(night.glow[i]),n))
	env.glow_enabled=true; env.glow_intensity=glow[0]; env.glow_strength=glow[1]; env.glow_bloom=glow[2]; env.glow_hdr_threshold=glow[3]
	env.glow_blend_mode=Environment.GLOW_BLEND_MODE_SCREEN if (night.glow_screen and n>0.5) else Environment.GLOW_BLEND_MODE_SOFTLIGHT
	env.ssao_enabled=true; env.ssao_radius=float(day.ssao[0]); env.ssao_intensity=float(day.ssao[1]); env.ssao_power=float(day.ssao[2]); env.ssao_detail=float(day.ssao[3])
	# One colour cube at a time: step day -> dusk 25/50/75 -> night so the change never pops.
	var cube:String=day.lut
	if n>=0.875: cube=night.lut
	elif n>=0.125 and night.lut=="moonlight" and day.lut in ["reclaimed","overgrown"]: cube="dusk_%s_%d"%[day.lut,25 if n<0.375 else (50 if n<0.625 else 75)]
	elif n>=0.5: cube=night.lut
	env.adjustment_enabled=true; env.adjustment_saturation=1.0; env.adjustment_color_correction=lut(cube)
	terrain_saturation(lerpf(float(day.saturation),float(night.saturation),n) if saturation_override<0 else saturation_override)
	var hearth:float=lerpf(float(day.hearth),float(night.hearth),n) if hearth_override<0 else hearth_override
	for id in hearth_lights:
		var entry:Array=hearth_lights[id]
		entry[0].light_energy=entry[1]*hearth
		entry[0].omni_range=entry[2]*lerpf(1.0,float(night.hearth_range),n)
	for entry in fire_lights: entry[0].omni_range=entry[1]*lerpf(1.0,float(night.hearth_range),n)
	var boost:float=lerpf(1.0,float(night.emissive),n)
	for key in emissive_base: emissive_base[key][0].emission_energy_multiplier=emissive_base[key][1]*boost
func collect_emissives(node:Node) -> void:
	if node is MeshInstance3D and node.mesh!=null:
		for i in range(node.mesh.get_surface_count()):
			var material=node.get_active_material(i)
			if material is BaseMaterial3D and material.emission_enabled and not emissive_base.has(material.get_instance_id()):
				emissive_base[material.get_instance_id()]=[material,material.emission_energy_multiplier]
	for child in node.get_children(): collect_emissives(child)
func shot(label:String,distance:float,target:Vector3) -> void:
	app.camera_target=target; app.distance=distance; app.tilt=0.85; app.yaw=0.3; app._update_camera()
	for i in range(10): await process_frame
	RenderingServer.force_draw(false)
	var path:=out+"/look-"+RenderingServer.get_current_rendering_method()+"-"+label+".png"
	expect(root.get_texture().get_image().save_png(path)==OK,"Saved "+path)
func run() -> void:
	out=OS.get_environment("REBIRTH_LOOK_OUT"); if out.is_empty(): out="/private/tmp/rebirth-look-setups"
	var which:String=OS.get_environment("REBIRTH_LOOK_PASS"); if which.is_empty(): which="second"
	DirAccess.make_dir_recursive_absolute(out)
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed=0; app.set_process(false); app.set_physics_process(false)
	root.mode=Window.MODE_WINDOWED; root.size=Vector2i(1920,1080)
	root.content_scale_size=Vector2i(1920,1080); root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	var w:WorldState=app.simulation._world; w.needs_enabled=false; w.research.cheat_unlock_all=true
	var region:=Rect2i(34,24,48,28)
	for r in w.resources:
		if region.has_point(r.cell): r.quantity=0; r.exhausted=true
	for y in range(region.position.y,region.end.y):
		for x in range(region.position.x,region.end.x): w.terrain_heights.erase(Vector2i(x,y))
	w.rebuild_navigation()
	var by_kind:Dictionary={}
	for i in range(KINDS.size()):
		var b:BuildingData=w.place_building(KINDS[i],Vector2i(36+(i%6)*7,26+(i/6)*6),0,true)
		expect(b!=null,"Placed "+KINDS[i])
		if b!=null: by_kind[KINDS[i]]=b
	var fire:BuildingData=null
	for tile in [Vector2i(47,49),Vector2i(54,50),Vector2i(61,50),Vector2i(40,50),Vector2i(68,50)]:
		var reason:String=w.placement_error("campfire",tile,0,-1,true)
		if reason.is_empty():
			fire=w.place_building("campfire",tile,0,true); break
		print("LOOK_SETUPS campfire refused at ",tile,": ",reason)
	expect(fire!=null,"Placed campfire")
	# Make the heart of the settlement live: hearths lit, chamber hot, casting and cooling active.
	for kind in ["kiln","improvised_kitchen","furnace","coking_furnace","heat_source"]:
		if by_kind.has(kind): by_kind[kind].status="Producing · 1 worker"
	if by_kind.has("process_chamber"): by_kind.process_chamber.status="Processing"
	if by_kind.has("casting_mould"): by_kind.casting_mould.status="Casting"; by_kind.casting_mould.progress=0.45*28800.0
	if by_kind.has("cooling"): by_kind.cooling.status="Cooling steel"; by_kind.cooling.progress=0.4*3600.0
	w.elapsed=9*3600; w.industry.rebuild(w)
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
	app.shadow_settings.lighting_look="baseline"; app.shadow_settings.apply_to(app.view,30)
	app.view.update_people()
	for id in app.view.building_nodes:
		var node=app.view.building_nodes[id]
		if node.has_meta("hearth"):
			var light:OmniLight3D=node.get_meta("hearth")
			hearth_lights[id]=[light,maxf(light.light_energy,0.85),light.omni_range]
		collect_emissives(node)
		for light in node.find_children("*","OmniLight3D",true,false):
			if not node.has_meta("hearth") or light!=node.get_meta("hearth"): fire_lights.append([light,light.omni_range])
	print("LOOK_SETUPS hearth lights=",hearth_lights.size()," emissive materials=",emissive_base.size())
	app.ui.hide(); app.camera_controller.input_blocked=true; app.view.selection.hide()
	app.view.map_layer.get_node("Terrain/MeadowTufts").material_override.set_shader_parameter("motion_time",5.)
	var centre:=Vector3(2*(36+21.0),0,2*(26+12.0))
	var hearths:=Vector3(103,0,90)
	if which=="first":
		set_hour(9); terrain_saturation(1.0); app.view.environment_settings.adjustment_enabled=false
		await shot("baseline-day-strategy",90,centre)
		for name in ["clean","overgrown","bleached","hearth"]:
			apply(DAY[name],NIGHT.previous,9); await shot(name+"-day-strategy",90,centre)
			apply(DAY[name],NIGHT.previous,9); await shot(name+"-day-near",35,hearths)
			apply(DAY[name],NIGHT.previous,17); await shot(name+"-golden-strategy",90,centre)
			apply(DAY[name],NIGHT.previous,22); await shot(name+"-night-near",30,hearths)
		var tufts=app.view.map_layer.get_node("Terrain/MeadowTufts")
		apply(DAY.bleached,NIGHT.previous,9,0.5,0.0); tufts.visible=false; await shot("vitality-barren-strategy",90,centre)
		apply(DAY.bleached,NIGHT.previous,9,0.5,0.0); await shot("vitality-barren-near",35,hearths)
		tufts.visible=true
		apply(DAY.clean,NIGHT.previous,9,1.0,1.3); await shot("vitality-thriving-strategy",90,centre)
		apply(DAY.clean,NIGHT.previous,9,1.0,1.3); await shot("vitality-thriving-near",35,hearths)
	elif which=="cycle":
		# The shipped controller with the chosen look and no capture-script multipliers: dawn, day, dusk and night.
		app.shadow_settings.lighting_look="overgrown"; app.shadow_settings.apply_to(app.view,30)
		for hour in [4.5,5.25,5.5,5.75,6.0,9.0,12.0,17.5,18.25,18.5,18.75,19.0,22.0]:
			set_hour(hour); app.view.update_people()
			await shot("cycle-%05.2f-strategy"%hour,90,centre)
		for hour in [5.5,12.0,18.5,22.0]:
			set_hour(hour); app.view.update_people()
			await shot("cycle-%05.2f-near"%hour,30,hearths)
	else:
		# Second pass (owner feedback): overgrown and hearth by day plus their blend; a darker, bluer moonlit night.
		for name in ["overgrown","hearth","reclaimed"]:
			apply(DAY[name],NIGHT.moonlight,9); await shot("p2-"+name+"-day-strategy",90,centre)
			apply(DAY[name],NIGHT.moonlight,9); await shot("p2-"+name+"-day-near",35,hearths)
			apply(DAY[name],NIGHT.moonlight,17); await shot("p2-"+name+"-golden-strategy",90,centre)
		apply(DAY.hearth,NIGHT.previous,22); await shot("p2-previous-night-near",30,hearths)
		apply(DAY.reclaimed,NIGHT.moonlight,22); await shot("p2-moonlight-night-near",30,hearths)
		apply(DAY.reclaimed,NIGHT.moonlight,22); await shot("p2-moonlight-night-strategy",90,centre)
		apply(DAY.reclaimed,NIGHT.moonlight_soft,22); await shot("p2-moonlightsoft-night-near",30,hearths)
		apply(DAY.reclaimed,NIGHT.moonlight_soft,22); await shot("p2-moonlightsoft-night-strategy",90,centre)
		apply(DAY.reclaimed,NIGHT.moonlight,18.5); await shot("p2-moonlight-dusk-near",30,hearths)
		apply(DAY.reclaimed,NIGHT.moonlight,18.5); await shot("p2-moonlight-dusk-strategy",90,centre)
		apply(DAY.reclaimed,NIGHT.moonlight,5.5); await shot("p2-moonlight-predawn-strategy",90,centre)
	print("LOOK_SETUPS_DONE ",RenderingServer.get_current_rendering_method()," pass=",which," failures=",failures)
	app.queue_free(); await process_frame; quit(1 if failures else 0)
