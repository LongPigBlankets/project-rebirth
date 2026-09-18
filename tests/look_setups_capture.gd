extends SceneTree
## Look-setup captures: applies each first-attempt look (environment values + colour LUT) to the same
## 24-module scene and captures day/strategy, day/near, golden-hour/strategy and night/near, plus the
## barren-versus-thriving pair for the vitality setup. See docs/asset-roadmap/10-look-setups.md.
## Run with --rendering-method gl_compatibility or forward_plus; output dir from REBIRTH_LOOK_OUT.
const KINDS=["process_chamber","alloy_retort","brick_retort","retort","condenser","coolant_valve","heat_source","carbon_feeder","rudimentary_ventilation","casting_mould","cooling","exhaust_tower","exhaust_chimneys","coking_furnace","electric_turbine","piston_chamber","shaft_tee","shaft_cross","boiler","kiln","oven","furnace","advanced_workshop","storage"]
const SETUPS={
	"clean":     {"lut":"clean","sun":1.00,"sun_color":"","ambient":1.05,"ambient_color":"","fog_density":0.0004,"fog_color":"","agx":true,"exposure":1.05,"white":6.0,"glow":true,"glow_intensity":0.8,"glow_strength":0.6,"glow_bloom":0.05,"glow_threshold":0.95,"ssao":[0.7,1.15,1.25,0.25],"saturation":1.00,"hearth":1.0,"night_exposure":1.0},
	"overgrown": {"lut":"overgrown","sun":0.90,"sun_color":"ffe2bd","ambient":1.25,"ambient_color":"c3d5da","fog_density":0.0009,"fog_color":"9fb3a8","agx":true,"exposure":1.00,"white":6.0,"glow":true,"glow_intensity":1.0,"glow_strength":0.9,"glow_bloom":0.08,"glow_threshold":0.80,"ssao":[1.2,1.7,1.4,0.4],"saturation":0.92,"hearth":1.2,"night_exposure":1.1},
	"bleached":  {"lut":"bleached","sun":1.15,"sun_color":"fff7ea","ambient":0.85,"ambient_color":"d9d2c4","fog_density":0.0007,"fog_color":"c9bfae","agx":true,"exposure":1.10,"white":5.0,"glow":true,"glow_intensity":0.7,"glow_strength":0.5,"glow_bloom":0.03,"glow_threshold":0.95,"ssao":[0.8,1.3,1.25,0.3],"saturation":0.75,"hearth":1.0,"night_exposure":1.0},
	"hearth":    {"lut":"hearth","sun":0.95,"sun_color":"","ambient":1.00,"ambient_color":"","fog_density":0.0005,"fog_color":"","agx":true,"exposure":1.00,"white":6.0,"glow":true,"glow_intensity":1.1,"glow_strength":1.2,"glow_bloom":0.10,"glow_threshold":0.70,"ssao":[0.7,1.15,1.25,0.25],"saturation":0.95,"hearth":1.8,"night_exposure":1.6},
}
var app
var out:String
var luts:Dictionary={}
var hearth_base:Dictionary={}
var failures:=0
func _init() -> void: run.call_deferred()
func expect(ok:bool,label:String) -> void:
	if not ok: failures+=1; push_error(label)
func set_hour(hour:float) -> void:
	app.simulation._world.elapsed=hour*3600
	app.simulation.publish(); app._sync_snapshot()
	app.view.lighting.last_hour=-1.0 # force a baseline recompute so setup multipliers never compound
	app.view.update_lighting(1)
func terrain_saturation(value:float) -> void:
	var terrain=app.view.map_layer.get_node("Terrain")
	terrain.get_node("Ground").material_override.set_shader_parameter("look_saturation",value)
	terrain.get_node("MeadowTufts").material_override.set_shader_parameter("look_saturation",value)
func apply(setup:Dictionary,hour:float,saturation_override:float=-1.0,hearth_override:float=-1.0) -> void:
	set_hour(hour)
	var env:Environment=app.view.environment_settings
	var sun:DirectionalLight3D=app.view.sunlight
	sun.light_energy*=float(setup.sun)
	if setup.sun_color!="": sun.light_color=sun.light_color.lerp(Color(setup.sun_color),0.6)
	env.ambient_light_energy*=float(setup.ambient)
	if setup.ambient_color!="": env.ambient_light_color=env.ambient_light_color.lerp(Color(setup.ambient_color),0.6)
	env.fog_density=float(setup.fog_density)
	if setup.fog_color!="": env.fog_light_color=env.fog_light_color.lerp(Color(setup.fog_color),0.7)
	env.tonemap_mode=Environment.TONE_MAPPER_AGX if setup.agx else Environment.TONE_MAPPER_ACES
	var night:bool=hour>=19.0 or hour<5.0
	env.tonemap_exposure*=float(setup.exposure)*(float(setup.night_exposure) if night else 1.0)
	env.tonemap_white=float(setup.white)
	env.glow_enabled=bool(setup.glow); env.glow_intensity=float(setup.glow_intensity); env.glow_strength=float(setup.glow_strength)
	env.glow_bloom=float(setup.glow_bloom); env.glow_hdr_threshold=float(setup.glow_threshold); env.glow_blend_mode=Environment.GLOW_BLEND_MODE_SOFTLIGHT
	env.ssao_enabled=true; env.ssao_radius=float(setup.ssao[0]); env.ssao_intensity=float(setup.ssao[1]); env.ssao_power=float(setup.ssao[2]); env.ssao_detail=float(setup.ssao[3])
	env.adjustment_enabled=true; env.adjustment_saturation=1.0; env.adjustment_color_correction=luts[setup.lut]
	terrain_saturation(float(setup.saturation) if saturation_override<0 else saturation_override)
	var hearth:float=float(setup.hearth) if hearth_override<0 else hearth_override
	for id in hearth_base: app.view.building_nodes[id].get_meta("hearth").light_energy=hearth_base[id]*hearth
func shot(label:String,distance:float,target:Vector3) -> void:
	app.camera_target=target; app.distance=distance; app.tilt=0.85; app.yaw=0.3; app._update_camera()
	for i in range(10): await process_frame
	RenderingServer.force_draw(false)
	var path:=out+"/look-"+RenderingServer.get_current_rendering_method()+"-"+label+".png"
	expect(root.get_texture().get_image().save_png(path)==OK,"Saved "+path)
func run() -> void:
	out=OS.get_environment("REBIRTH_LOOK_OUT"); if out.is_empty(): out="/private/tmp/rebirth-look-setups"
	DirAccess.make_dir_recursive_absolute(out)
	for name in ["identity","clean","overgrown","bleached","hearth"]:
		var tex=load("res://assets/looks/lut_"+name+".png")
		expect(tex is Texture3D,"LUT "+name+" imported as Texture3D")
		luts[name]=tex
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
	# Make the heart of the settlement live: hearths lit, chamber hot, casting and cooling active.
	for kind in ["kiln","oven","furnace","coking_furnace","heat_source"]:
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
		if node.has_meta("hearth"): hearth_base[id]=maxf(node.get_meta("hearth").light_energy,0.85)
	app.ui.hide(); app.camera_controller.input_blocked=true; app.view.selection.hide()
	app.view.map_layer.get_node("Terrain/MeadowTufts").material_override.set_shader_parameter("motion_time",5.)
	var centre:=Vector3(2*(36+21.0),0,2*(26+12.0))
	var hearths:=Vector3(105,0,86)
	# Reference frame with no LUT and the shipped baseline look, for comparison.
	set_hour(9); terrain_saturation(1.0); app.view.environment_settings.adjustment_enabled=false
	await shot("baseline-day-strategy",90,centre)
	for name in SETUPS:
		var s:Dictionary=SETUPS[name]
		apply(s,9); await shot(name+"-day-strategy",90,centre)
		apply(s,9); await shot(name+"-day-near",35,hearths)
		apply(s,17); await shot(name+"-golden-strategy",90,centre)
		apply(s,22); await shot(name+"-night-near",30,hearths)
	# Vitality setup: the two ends the spatial mask would interpolate between.
	var tufts=app.view.map_layer.get_node("Terrain/MeadowTufts")
	apply(SETUPS.bleached,9,0.5,0.0); tufts.visible=false; await shot("vitality-barren-strategy",90,centre)
	apply(SETUPS.bleached,9,0.5,0.0); await shot("vitality-barren-near",35,hearths)
	tufts.visible=true
	apply(SETUPS.clean,9,1.0,1.3); await shot("vitality-thriving-strategy",90,centre)
	apply(SETUPS.clean,9,1.0,1.3); await shot("vitality-thriving-near",35,hearths)
	print("LOOK_SETUPS_DONE ",RenderingServer.get_current_rendering_method()," failures=",failures)
	app.queue_free(); await process_frame; quit(1 if failures else 0)
