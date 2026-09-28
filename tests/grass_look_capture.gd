extends SceneTree
## Captures the meadow grass from fixed review cameras, and optionally times it, so
## grass changes can be compared like for like. Environment variables (all optional):
##   GRASS_LOOK_OUT      output folder under res://test-results/grass-look/ (default current)
##   GRASS_LOOK_VIEWS    comma-separated view names (default: all)
##   GRASS_LOOK_LIGHTING lighting look id from lighting_looks.gd (default baseline)
##   GRASS_LOOK_HOUR     hour of day (default 10)
##   GRASS_LOOK_TIMING   "1" times each view with the grass shown and hidden, alternating
##   GRASS_LOOK_ROUNDS   timing rounds per view (default 6)
##   GRASS_LOOK_FRAMES   frames per timing sample (default 30)
##   GRASS_LOOK_JSON     optional path for the timing results
##   GRASS_LOOK_SET      one JSON config (as below) applied before capturing
##   GRASS_LOOK_PLACE    "kind@x,y[,turns];..." finished buildings placed first (tiles)
##   GRASS_LOOK_RUN      game hours to simulate before capturing (settlers walk, paths wear)
##   GRASS_LOOK_CONFIGS  JSON list of grass_batch.gd settings to time against each other,
##                       e.g. [{"name":"base"},{"name":"no-shadow","cast_shadow":0}];
##                       arrays become Vector2/Vector3 (lod_bands: a list of pairs)
const VIEWS:={
	# A dry field east of the river at the closest zoom: oblique, low and steep.
	"meadow-close":{"target":Vector3(113,0,117),"distance":14.0,"yaw":0.28,"tilt":0.64},
	"meadow-low":{"target":Vector3(86,0,116),"distance":14.0,"yaw":0.9,"tilt":0.3},
	"meadow-top":{"target":Vector3(86,0,116),"distance":14.0,"yaw":0.3,"tilt":1.05},
	"meadow-mid":{"target":Vector3(100,0,110),"distance":35.0,"yaw":0.5,"tilt":0.7},
	# The game's opening camera, and wide views where grass is a few pixels tall.
	"strategy":{"target":Vector3(100,0,99),"distance":90.0,"yaw":0.3,"tilt":0.85},
	"overview":{"target":Vector3(50,0,105),"distance":180.0,"yaw":0.5,"tilt":0.7},
	"west-overview":{"target":Vector3(-60,0,150),"distance":110.0,"yaw":0.8,"tilt":0.75},
	# Turf at the water: the floodplain river, the exit cascade and the backswamp.
	"river-close":{"z":58.0,"distance":14.0,"yaw":0.9,"tilt":0.95},
	"west-cascade-low":{"target":Vector3(-87,0,196),"distance":18.0,"yaw":0.1,"tilt":0.2},
	"north-swamp":{"target":Vector3(120,0,-34),"distance":34.0,"yaw":0.45,"tilt":0.62},
	# Around buildings placed with GRASS_LOOK_PLACE="tent@54,49;storage@61,49;latrine@60,54".
	"camp-close":{"target":Vector3(116,0,104),"distance":16.0,"yaw":0.55,"tilt":0.62},
	"camp-mid":{"target":Vector3(116,0,104),"distance":40.0,"yaw":0.4,"tilt":0.85},
}
var app
var terrain
var probe_shaders:={}
func _init() -> void: run.call_deferred()
func env(key:String,fallback:String) -> String:
	var value:=OS.get_environment(key)
	return fallback if value.is_empty() else value
## Every clock that moves the picture is pinned, so two runs of the same code match.
func _freeze() -> void:
	terrain.water_material.set_shader_parameter("motion_time",12.0)
	terrain.get_node("MeadowTufts").material_override.set_shader_parameter("motion_time",5.0)
	var foliage:=load("res://shaders/foliage.gdshader")
	for child in app.view.find_children("*","MeshInstance3D",true,false):
		var mesh:Mesh=child.mesh
		if mesh==null: continue
		for i in range(mesh.get_surface_count()):
			var material:=mesh.surface_get_material(i)
			if material is ShaderMaterial and material.shader==foliage: material.set_shader_parameter("motion_time",5.0)
	for label in ["RiverReeds","LilyPads","LilyFlowers"]:
		var batch=terrain.get_node_or_null(label)
		if batch!=null: batch.material_override.set_shader_parameter("motion_time",5.0)
	var mist=terrain.get_node_or_null("RiverMist")
	if mist!=null: mist.material_override.set_shader_parameter("motion_time",40.0)
	var spray=terrain.get_node_or_null("RiverSpray")
	if spray!=null:
		for particles in spray.get_children():
			particles.speed_scale=0.0
			particles.restart()
func _aim(view_name:String) -> void:
	var v:Dictionary=VIEWS[view_name]
	app.camera_target=v.get("target",Vector3(terrain.river_details.center_at(v.get("z",100.0)),0,v.get("z",100.0)))
	app.distance=v.distance
	app.yaw=v.yaw
	app.tilt=v.tilt
	app._update_camera()
func _sample(frames:int) -> float:
	for i in range(4): await process_frame; RenderingServer.force_draw(false)
	var start:=Time.get_ticks_usec()
	for i in range(frames):
		await process_frame
		RenderingServer.force_draw(false)
	return (Time.get_ticks_usec()-start)/1000.0/frames
## A benchmark setting from JSON: pairs and triples become vectors.
func _setting(value:Variant) -> Variant:
	if value is Array and not value.is_empty() and value[0] is Array: return value.map(func(v): return _setting(v))
	if value is Array and value.size()==2: return Vector2(value[0],value[1])
	if value is Array and value.size()==3: return Vector3(value[0],value[1],value[2])
	if value is float and value==floorf(value): return int(value)
	return value
var defaults:={}
func _configure(grass,config:Dictionary) -> void:
	if defaults.is_empty() and grass.has_method("configure"):
		for key in ["lod_bands","vanish_band","widen","shadow_lod","cast_shadow"]: defaults[key]=grass.get(key)
	var settings:=defaults.duplicate()
	_view_state(config)
	# unlit swaps in a flat shader (fill cost probe); shader swaps in another file.
	var code_path:String=config.get("shader","res://shaders/meadow.gdshader")
	var key:=code_path+("#unlit" if config.get("unlit",false) else "")
	if not probe_shaders.has(key):
		var probe:=Shader.new()
		probe.code=FileAccess.get_file_as_string(code_path)
		if config.get("unlit",false): probe.code=probe.code.replace("render_mode cull_disabled","render_mode cull_disabled, unshaded")
		probe_shaders[key]=probe
	grass.material_override.shader=probe_shaders[key]
	for name in config:
		if not name in ["name","render_scale","unlit","shader","msaa","taa","hide"]:
			var value:Variant=_setting(config[name])
			# JSON numbers for bool settings.
			if name in ["draw_near","draw_far"]: value=bool(value)
			settings[name]=value
	if grass.has_method("configure"): grass.call("configure",settings)
	terrain.update_detail_culling(app.view.get_viewport().get_camera_3d(),true)
## Render scale and anti-aliasing a timing state asks for (defaults: native, MSAA 2x).
func _view_state(config:Dictionary) -> void:
	root.scaling_3d_scale=float(config.get("render_scale",1.0))
	root.msaa_3d=int(config.get("msaa",Viewport.MSAA_2X))
	root.use_taa=bool(config.get("taa",false))
func _fastest(values:Array) -> float:
	return values.min()
func _median(values:Array) -> float:
	var sorted:=values.duplicate(); sorted.sort()
	var n:=sorted.size()
	return sorted[n/2] if n%2 else (sorted[n/2-1]+sorted[n/2])*0.5
func run() -> void:
	# Timing must not wait for the display: vsync rounds every sample to whole refreshes.
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps=0
	var out:="res://test-results/grass-look/"+env("GRASS_LOOK_OUT","current")
	DirAccess.make_dir_recursive_absolute(out)
	app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	app.ui.hide()
	var world=app.simulation._world
	world.elapsed=float(env("GRASS_LOOK_HOUR","10"))*3600.0
	for entry in env("GRASS_LOOK_PLACE","").split(";",false):
		var parts:=entry.split("@")
		var at:=parts[1].split(",")
		var tile:=Vector2i(int(at[0]),int(at[1]))
		var turns:=int(at[2]) if at.size()>2 else 0
		if world.place_building(parts[0],tile,turns,true)==null: print("GRASS_LOOK_PLACE failed ",entry," ",world.placement_error(parts[0],tile,turns,-1,true))
	app.simulation.publish()
	app._sync_snapshot()
	if not env("GRASS_LOOK_PLACE","").is_empty(): app.view.refresh_buildings()
	# GRASS_LOOK_RUN: let the settlement live for a while (paths wear where settlers walk).
	var hours:=float(env("GRASS_LOOK_RUN","0"))
	if hours>0.0:
		var end:float=world.elapsed+hours*3600.0
		while world.elapsed<end: world.advance(600.0)
		world.elapsed=float(env("GRASS_LOOK_HOUR","10"))*3600.0+floorf(hours/24.0)*86400.0
		app.simulation.publish()
		app._sync_snapshot()
	app.view.update_lighting(1)
	# Default graphics settings, with the chosen lighting look.
	app.shadow_settings=app.ShadowSettings.new()
	app.shadow_settings.lighting_look=env("GRASS_LOOK_LIGHTING","baseline")
	app.shadow_settings.apply_to(app.view,30)
	app.view.update_lighting(1)
	terrain=app.view.map_layer.get_node("Terrain")
	_freeze()
	var grass=terrain.get_node("MeadowTufts")
	# GRASS_LOOK_SET: one JSON config (as in GRASS_LOOK_CONFIGS) applied before capturing.
	if not env("GRASS_LOOK_SET","").is_empty(): _configure(grass,JSON.parse_string(env("GRASS_LOOK_SET","")))
	var timing:=env("GRASS_LOOK_TIMING","0")=="1"
	var results:Array=[]
	print("GRASS_LOOK_SETUP renderer=",RenderingServer.get_current_rendering_method()," adapter=",RenderingServer.get_video_adapter_name()," frame=",root.get_texture().get_image().get_size())
	for view_name in env("GRASS_LOOK_VIEWS",",".join(VIEWS.keys())).split(","):
		_aim(view_name)
		for i in range(6): await process_frame
		RenderingServer.force_draw(false)
		root.get_texture().get_image().save_png(out+"/"+view_name+".png")
		var stats:Dictionary=grass.stats()
		var line:="GRASS_LOOK view=%s active_instances=%d triangles=%d levels=%s"%[view_name,stats.active_instances,stats.triangles,str(stats.get("levels",[]))]
		if timing:
			var configs:Array=JSON.parse_string(env("GRASS_LOOK_CONFIGS","[{\"name\":\"base\"}]"))
			var baseline:={}
			for config in configs:
				for key in config:
					if key!="name" and not baseline.has(key): baseline[key]=grass.get(key)
			var samples:={"off":[]}
			for config in configs: samples[config.name]=[]
			var states:Array=configs.duplicate()
			states.append({"name":"off"})
			for state in states:
				if state.name=="off" or state.get("hide",false):
					grass.visible=false
					_view_state(state)
				else:
					grass.visible=true
					_configure(grass,state)
				await _sample(int(env("GRASS_LOOK_WARMUP","40"))) # compile and warm every state
			for r in range(int(env("GRASS_LOOK_ROUNDS","6"))):
				var order:=states.duplicate()
				if r%2==1: order.reverse()
				for state in order:
					if state.name=="off" or state.get("hide",false):
						grass.visible=false
						_view_state(state)
					else:
						grass.visible=true
						_configure(grass,state)
					samples[state.name].append(await _sample(int(env("GRASS_LOOK_FRAMES","30"))))
			grass.visible=true
			if grass.has_method("configure"): grass.call("configure",baseline)
			terrain.update_detail_culling(app.view.get_viewport().get_camera_3d(),true)
			# Other programs sharing the GPU only ever add time: the fastest sample is the
			# best estimate of a state's own cost; medians are shown alongside.
			var off:=_fastest(samples.off)
			line+=" off=%.2f(med %.2f)"%[off,_median(samples.off)]
			for config in configs: line+=" %s=%+.2f(med %+.2f)"%[config.name,_fastest(samples[config.name])-off,_median(samples[config.name])-_median(samples.off)]
			results.append({"view":view_name,"samples":samples,"stats":stats})
		# GRASS_LOOK_HOLD=seconds: hold each state at GRASS_LOOK_FPS forced frames per
		# second and print its wall-clock window; tools/gpu_utilization_sampler.py records
		# the GPU's busy share meanwhile. Busy share x frame interval = GPU time per frame.
		if float(env("GRASS_LOOK_HOLD","0"))>0.0:
			var configs:Array=JSON.parse_string(env("GRASS_LOOK_CONFIGS","[{\"name\":\"base\"}]"))
			var states:Array=configs.duplicate()
			states.append({"name":"off"})
			var interval:=1.0/float(env("GRASS_LOOK_FPS","20"))
			for r in range(int(env("GRASS_LOOK_ROUNDS","3"))):
				var order:=states.duplicate()
				if r%2==1: order.reverse()
				for state in order:
					if state.name=="off" or state.get("hide",false):
						grass.visible=false
						_view_state(state)
					else:
						grass.visible=true
						_configure(grass,state)
					await _sample(20)
					var start:=Time.get_unix_time_from_system()
					var frames:=0
					while Time.get_unix_time_from_system()-start<float(env("GRASS_LOOK_HOLD","4")):
						var t0:=Time.get_ticks_usec()
						RenderingServer.force_draw(false)
						frames+=1
						OS.delay_usec(maxi(0,int(interval*1e6)-(Time.get_ticks_usec()-t0)))
					var end:=Time.get_unix_time_from_system()
					print("GRASS_HOLD view=%s state=%s start=%.3f end=%.3f fps=%.1f"%[view_name,state.name,start,end,frames/(end-start)])
			grass.visible=true
		print(line)
	if timing and not env("GRASS_LOOK_JSON","").is_empty():
		var file:=FileAccess.open(env("GRASS_LOOK_JSON",""),FileAccess.WRITE)
		file.store_string(JSON.stringify(results,"\t"))
	DebugLog.flush_engine_errors()
	var errors:=0
	for entry in DebugLog.recent:
		if entry.begins_with("ERROR"): errors+=1; print(entry)
	print("GRASS_LOOK_DONE errors=",errors)
	quit(errors)
