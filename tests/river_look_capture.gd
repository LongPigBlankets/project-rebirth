extends SceneTree
## Captures the river from fixed review cameras so water looks can be compared
## like for like. Environment variables (all optional):
##   RIVER_LOOK_QUALITY Water quality setting: high (default) or standard
##   RIVER_LOOK_LIGHTING lighting look id from lighting_looks.gd (default baseline)
##   RIVER_LOOK_PRESET  High-quality optical preset from water_look.gd PRESETS
##   RIVER_LOOK_SHADER  experimental shader file to swap onto the water (absolute or res://)
##   RIVER_LOOK_OUT     output folder name under res://test-results/river-look/
##   RIVER_LOOK_VIEWS   comma-separated view names (default: all)
##   RIVER_LOOK_HOUR    hour of day (default 10)
##   RIVER_LOOK_TIME    fixed water animation time in seconds (default 12)
##   RIVER_LOOK_TIMING  "1" samples frame time for each view
##   RIVER_LOOK_HIDE_WATER "1" hides the water surface (reference frames)
##   RIVER_LOOK_CLIP    number of 24 fps motion frames to write per view (default 0)
##   RIVER_LOOK_PARAMS  "name=value;..." shader overrides, values in Godot var syntax
##   RIVER_LOOK_FIELD   "sediment=0.8;..." fills water field arrays (sediment, pollutant, wet_memory)
##   RIVER_LOOK_PLACE   "kind@x,y[,turns];..." places finished buildings first (bridges of
##                      different spans, a building on a slope); invalid placements fail
const WaterLook=preload("res://scripts/water_look.gd")
const VIEWS:={
	"boulders":{"z":69.0,"distance":23.0,"yaw":0.5,"tilt":0.7},
	"bridge":{"z":102.0,"distance":42.0,"yaw":0.5,"tilt":0.7},
	"low-reflect":{"z":126.0,"distance":34.0,"yaw":1.45,"tilt":0.42},
	"close":{"z":58.0,"distance":14.0,"yaw":0.9,"tilt":0.95},
	"pool":{"z":42.0,"distance":26.0,"yaw":0.3,"tilt":0.95},
	"riffle":{"z":84.0,"distance":24.0,"yaw":0.6,"tilt":0.9},
	"pond":{"target":Vector3(146,0,134),"distance":52.0,"yaw":0.5,"tilt":0.7},
	"camp":{"target":Vector3(100,0,100),"distance":60.0,"yaw":0.5,"tilt":0.8},
	"forest":{"target":Vector3(26,0,112),"distance":38.0,"yaw":2.2,"tilt":0.62},
	"overview":{"target":Vector3(50,0,105),"distance":180.0,"yaw":0.5,"tilt":0.7},
	# The northern strip (rows -25..-1) and the river's valleys beyond both map edges.
	"north":{"target":Vector3(50,0,-24),"distance":40.0,"yaw":0.5,"tilt":0.75},
	"north-apron":{"target":Vector3(50,0,-72),"distance":55.0,"yaw":0.3,"tilt":0.62},
	"south-apron":{"target":Vector3(60,0,214),"distance":55.0,"yaw":2.9,"tilt":0.62},
	# The western river in the annex: its gorge, a rapid, a beach, the exit cascade (also
	# low from downstream, facing the drop).
	"west-gorge":{"target":Vector3(-80,0,108),"distance":30.0,"yaw":0.9,"tilt":0.72},
	"west-rapids":{"target":Vector3(-80,0,122),"distance":22.0,"yaw":1.2,"tilt":0.8},
	"west-beach":{"target":Vector3(-79,0,151),"distance":28.0,"yaw":1.3,"tilt":0.7},
	"west-cascade":{"target":Vector3(-88,0,197),"distance":30.0,"yaw":1.0,"tilt":0.7},
	"west-cascade-low":{"target":Vector3(-87,0,196),"distance":18.0,"yaw":0.1,"tilt":0.2},
	"west-overview":{"target":Vector3(-60,0,150),"distance":110.0,"yaw":0.8,"tilt":0.75},
	# The concrete bridge from the east bank and from downstream, and the middle cove.
	"west-bridge":{"target":Vector3(-82,0,110),"distance":34.0,"yaw":1.15,"tilt":0.5},
	"west-bridge-low":{"target":Vector3(-82,0,108),"distance":30.0,"yaw":0.2,"tilt":0.32},
	"west-cove":{"target":Vector3(-72,0,133),"distance":22.0,"yaw":1.25,"tilt":0.62},
	# Floodplain crossings of 6, 8 and 10 m with RIVER_LOOK_PLACE
	# "bridge@28,20;bridge@25,33;bridge@21,41", and the slope where a kiln at (-19,56)
	# levels its site.
	"spans":{"target":Vector3(56,0,62),"distance":62.0,"yaw":0.9,"tilt":0.78},
	# The northern strip: its bend and cut bank, and the backswamp east of it.
	"north-bend":{"target":Vector3(34,0,-27),"distance":30.0,"yaw":1.35,"tilt":0.55},
	"north-swamp":{"target":Vector3(120,0,-34),"distance":34.0,"yaw":0.45,"tilt":0.62},
	"flatten":{"target":Vector3(-35,0,115),"distance":16.0,"yaw":0.0,"tilt":0.2},
}
var app
func _init() -> void: run.call_deferred()
## Tree leaves sway on the engine clock; pin them so repeated captures match.
func _freeze_foliage(node:Node) -> void:
	var foliage:=load("res://shaders/foliage.gdshader")
	for child in node.find_children("*","MeshInstance3D",true,false):
		var mesh:Mesh=child.mesh
		if mesh==null: continue
		for i in range(mesh.get_surface_count()):
			var material:=mesh.surface_get_material(i)
			if material is ShaderMaterial and material.shader==foliage: material.set_shader_parameter("motion_time",5.0)
func env(key:String,fallback:String) -> String:
	var value:=OS.get_environment(key)
	return fallback if value.is_empty() else value
func run() -> void:
	var out:="res://test-results/river-look/"+env("RIVER_LOOK_OUT","current")
	DirAccess.make_dir_recursive_absolute(out)
	app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	app.ui.hide()
	app.simulation._world.elapsed=float(env("RIVER_LOOK_HOUR","10"))*3600.0
	var placing_failed:=0
	for entry in env("RIVER_LOOK_PLACE","").split(";",false):
		var parts:=entry.split("@")
		var at:=parts[1].split(",")
		var tile:=Vector2i(int(at[0]),int(at[1]))
		var turns:=int(at[2]) if at.size()>2 else 0
		var error:String=app.simulation._world.placement_error(parts[0],tile,turns,-1,true)
		if not error.is_empty() or app.simulation._world.place_building(parts[0],tile,turns,true)==null:
			print("RIVER_LOOK_PLACE failed ",entry," ",error)
			placing_failed+=1
	app.simulation.publish()
	app._sync_snapshot()
	# The game redraws buildings (and the ground they levelled) after placing them.
	if not env("RIVER_LOOK_PLACE","").is_empty(): app.view.refresh_buildings()
	app.view.update_lighting(1)
	for key in app.shadow_settings.values: app.shadow_settings.values[key]=true
	app.shadow_settings.water_quality=env("RIVER_LOOK_QUALITY","high")
	app.shadow_settings.lighting_look=env("RIVER_LOOK_LIGHTING","baseline")
	app.shadow_settings.apply_to(app.view,30)
	app.view.update_lighting(1) # applies the look's scene-node responses (terrain saturation, emissives)
	var terrain=app.view.map_layer.get_node("Terrain")
	var shader_path:=env("RIVER_LOOK_SHADER","")
	if not shader_path.is_empty():
		var shader:=Shader.new()
		shader.code=FileAccess.get_file_as_string(shader_path)
		terrain.water_material.shader=shader
		WaterLook.bind(terrain.water_material,app.view.lighting)
	if not env("RIVER_LOOK_PRESET","").is_empty(): WaterLook.apply_preset(terrain.water_material,env("RIVER_LOOK_PRESET",""))
	terrain.water_material.set_shader_parameter("motion_time",float(env("RIVER_LOOK_TIME","12")))
	# Freeze the meadow wind too: travelling gusts shift field brightness between runs.
	terrain.get_node("MeadowTufts").material_override.set_shader_parameter("motion_time",5.0)
	_freeze_foliage(app.view)
	# Reeds sway, mist drifts and spray flies on the engine clock: pin them too.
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
	if env("RIVER_LOOK_HIDE_WATER","0")=="1":
		for label in ["Water","WaterDetail"]:
			if terrain.get_node_or_null(label)!=null: terrain.get_node(label).visible=false
	# RIVER_LOOK_FIELD="sediment=0.8;pollutant=0.3;wet_memory=1" fills the water field's
	# quality arrays everywhere, to preview what a water simulation would show.
	for pair in env("RIVER_LOOK_FIELD","").split(";",false):
		var kv:=pair.split("=")
		var values:PackedFloat32Array=terrain.water_field.get(kv[0].strip_edges())
		values.fill(float(kv[1]))
		terrain.water_field.set(kv[0].strip_edges(),values)
	if not env("RIVER_LOOK_FIELD","").is_empty(): terrain.water_field.upload()
	# RIVER_LOOK_PARAMS="name=value;name=value" overrides float/int/vec3 shader inputs.
	for pair in env("RIVER_LOOK_PARAMS","").split(";",false):
		var kv:=pair.split("=")
		var value:Variant=str_to_var(kv[1])
		terrain.water_material.set_shader_parameter(kv[0].strip_edges(),value)
	var names:=env("RIVER_LOOK_VIEWS",",".join(VIEWS.keys())).split(",")
	for view_name in names:
		var v:Dictionary=VIEWS[view_name]
		app.camera_target=v.get("target",Vector3(terrain.river_details.center_at(v.get("z",100.0)),0,v.get("z",100.0)))
		app.distance=v.distance
		app.yaw=v.yaw
		app.tilt=v.tilt
		app._update_camera()
		for i in range(6): await process_frame
		RenderingServer.force_draw(false)
		root.get_texture().get_image().save_png(out+"/"+view_name+".png")
		# RIVER_LOOK_CLIP="frames" also writes a 1280-wide motion sequence at 24 fps.
		var clip:=int(env("RIVER_LOOK_CLIP","0"))
		for f in range(clip):
			terrain.water_material.set_shader_parameter("motion_time",float(env("RIVER_LOOK_TIME","12"))+f/24.0)
			for i in range(2): await process_frame
			RenderingServer.force_draw(false)
			var frame:=root.get_texture().get_image()
			frame.resize(1280,int(1280.0*frame.get_height()/frame.get_width()),Image.INTERPOLATE_LANCZOS)
			DirAccess.make_dir_recursive_absolute(out+"/"+view_name+"-clip")
			frame.save_jpg(out+"/"+view_name+"-clip/%03d.jpg"%f,0.9)
		if env("RIVER_LOOK_TIMING","0")=="1":
			# GPU timestamps for the main viewport are far less sensitive to other
			# processes than wall-clock frame intervals.
			var viewport_rid:=root.get_viewport_rid()
			RenderingServer.viewport_set_measure_render_time(viewport_rid,true)
			for i in range(30): await process_frame; RenderingServer.force_draw(false)
			var start:=Time.get_ticks_usec()
			var gpu:=0.0
			for i in range(120):
				await process_frame; RenderingServer.force_draw(false)
				gpu+=RenderingServer.viewport_get_measured_render_time_gpu(viewport_rid)
			print("RIVER_LOOK_PERF ",view_name," frame_ms=%.2f gpu_ms=%.2f"%[(Time.get_ticks_usec()-start)/120000.0,gpu/120.0])
	print("RIVER_LOOK_RENDERER ",RenderingServer.get_current_rendering_method()," ",RenderingServer.get_video_adapter_name())
	DebugLog.flush_engine_errors()
	var errors:=0
	for entry in DebugLog.recent:
		if entry.begins_with("ERROR"): errors+=1; print(entry)
	errors+=placing_failed
	print("RIVER_LOOK_DONE errors=",errors)
	quit(errors)
