extends SceneTree
## Water quality profile: Standard versus High with everything else held equal.
## One process, one paused scene, fixed cameras, fixed water clock and default
## graphics settings. Variants alternate every round (forward, then reversed) so
## background load and thermal drift land on every variant equally. Each sample
## is the mean wall-clock interval of forced draws; results are medians and
## quartiles over rounds. GPU timestamps are not reported on this platform, so
## the viewport's CPU render time is recorded separately.
##   WATER_BENCH_VIEWS    views from river_look_capture.gd (default: all six)
##   WATER_BENCH_VARIANTS none,standard,medium,high,high_no_ssr,high_no_fx,transparency_only
##     (high_no_fx hides the spray and mist High adds; high_no_plants hides reeds and
##     lily pads, which every quality draws)
##   WATER_BENCH_SCALES   3D render scales (default 1.0,0.5,0.3)
##   WATER_BENCH_ROUNDS   rounds per view and scale (default 6)
##   WATER_BENCH_FRAMES   frames per sample (default 36)
##   WATER_BENCH_JSON     optional path for the raw results
##   WATER_BENCH_MODE     "frametime" (default) or "utilization": hold each variant
##                        at a capped frame rate and print wall-clock hold windows,
##                        for tools/gpu_utilization_sampler.py to join by timestamp
##   WATER_BENCH_FPS      frame cap for utilization mode (default 20)
##   WATER_BENCH_HOLD     seconds per utilization hold (default 4)
const Capture=preload("res://tests/river_look_capture.gd")
const WaterLook=preload("res://scripts/water_look.gd")
# The fixed cost of any refractive water: transparent pass plus depth and colour copies.
const TRANSPARENCY_ONLY:="""shader_type spatial;
render_mode unshaded;
uniform sampler2D shore_mask : filter_linear, repeat_disable;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D screen_tex : hint_screen_texture, filter_linear, repeat_disable;
varying vec3 world;
void vertex() { world=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; }
void fragment() {
	vec2 p=world.xz;
	if(texture(shore_mask,((p+160.0)*0.5+0.5)/261.0).r<0.42) discard;
	ALBEDO=textureLod(screen_tex,SCREEN_UV,0.0).rgb+vec3(texture(depth_tex,SCREEN_UV).r*1e-6);
}
"""
const COVERAGE:="""shader_type spatial;
render_mode unshaded;
uniform sampler2D shore_mask : filter_linear, repeat_disable;
varying vec3 world;
void vertex() { world=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; }
void fragment() {
	vec2 p=world.xz;
	if(texture(shore_mask,((p+160.0)*0.5+0.5)/261.0).r<0.42) discard;
	ALBEDO=vec3(1.0,0.0,1.0);
}
"""
var app
var terrain
var water:MeshInstance3D
var viewport_rid:RID
var probe_shaders:={}
func _init() -> void: run.call_deferred()
func env(key:String,fallback:String) -> String:
	var value:=OS.get_environment(key)
	return fallback if value.is_empty() else value
func shader(code:String) -> Shader:
	if not probe_shaders.has(code):
		var s:=Shader.new(); s.code=code; probe_shaders[code]=s
	return probe_shaders[code]
func use(variant:String) -> void:
	var material:ShaderMaterial=terrain.water_material
	water.visible=variant!="none"
	for batch in ["RiverReeds","LilyPads","LilyFlowers"]: terrain.get_node(batch).visible=variant!="high_no_plants"
	# Every variant starts from its setting's ground (riverbed shading with High and
	# Medium, as the settings do); probes start from Standard.
	WaterLook.set_quality(app.view,"high" if variant.begins_with("high") else ("medium" if variant=="medium" else "standard"))
	if variant.begins_with("high"): material.set_shader_parameter("ssr_steps",0 if variant=="high_no_ssr" else 28)
	match variant:
		"high_no_fx":
			for effect in ["RiverSpray","RiverMist"]: terrain.get_node(effect).visible=false
		"transparency_only": material.shader=shader(TRANSPARENCY_ONLY)
		"coverage": material.shader=shader(COVERAGE)
func sample(frames:int) -> Vector2:
	for i in range(6): await process_frame; RenderingServer.force_draw(false)
	var cpu:=0.0
	var start:=Time.get_ticks_usec()
	for i in range(frames):
		await process_frame
		RenderingServer.force_draw(false)
		cpu+=RenderingServer.viewport_get_measured_render_time_cpu(viewport_rid)
	return Vector2((Time.get_ticks_usec()-start)/1000.0/frames,cpu/frames)
func quartiles(values:Array) -> Vector3:
	var sorted:=values.duplicate(); sorted.sort()
	var n:=sorted.size()
	return Vector3(sorted[int(floor((n-1)*0.25))],sorted[(n-1)/2] if n%2 else (sorted[n/2-1]+sorted[n/2])*0.5,sorted[int(ceil((n-1)*0.75))])
func utilization() -> void:
	# A fixed frame rate for every variant, so the GPU's busy share measures work per
	# frame. Frames are forced at that rate: an unfocused macOS window otherwise stops
	# drawing. Holds alternate like the frame-time rounds.
	var interval:=1.0/float(env("WATER_BENCH_FPS","20"))
	var hold:=float(env("WATER_BENCH_HOLD","4"))
	var variants:=env("WATER_BENCH_VARIANTS","none,standard,medium,high").split(",")
	for view_name in env("WATER_BENCH_VIEWS","boulders,bridge,overview").split(","):
		var v:Dictionary=Capture.VIEWS[view_name]
		app.camera_target=v.get("target",Vector3(terrain.river_details.center_at(v.get("z",100.0)),0,v.get("z",100.0)))
		app.distance=v.distance; app.yaw=v.yaw; app.tilt=v.tilt
		app._update_camera()
		for variant in variants: use(variant); await sample(12)
		for r in range(int(env("WATER_BENCH_ROUNDS","4"))):
			var order:=Array(variants)
			if r%2==1: order.reverse()
			for variant in order:
				use(variant)
				await sample(6) # settle
				var start:=Time.get_unix_time_from_system()
				var frames:=0
				while Time.get_unix_time_from_system()-start<hold:
					var t0:=Time.get_ticks_usec()
					RenderingServer.force_draw(false)
					frames+=1
					OS.delay_usec(maxi(0,int(interval*1e6)-(Time.get_ticks_usec()-t0)))
				var end:=Time.get_unix_time_from_system()
				print("WATER_UTIL_HOLD view=%s variant=%s start=%.3f end=%.3f fps=%.1f"%[view_name,variant,start,end,frames/(end-start)])
	print("WATER_BENCH_DONE")
	quit(0)

func run() -> void:
	viewport_rid=root.get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(viewport_rid,true)
	app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	app.ui.hide()
	app.simulation._world.elapsed=10*3600.0
	app.simulation.publish()
	app._sync_snapshot()
	# Default graphics settings for everything that is not water.
	app.shadow_settings=app.ShadowSettings.new()
	app.shadow_settings.apply_to(app.view,app.distance)
	app.view.update_lighting(1)
	terrain=app.view.map_layer.get_node("Terrain")
	water=terrain.get_node("Water")
	terrain.water_material.set_shader_parameter("motion_time",12.0)
	if env("WATER_BENCH_MODE","frametime")=="utilization":
		await utilization()
		return
	var variants:=env("WATER_BENCH_VARIANTS","none,standard,medium,high,high_no_ssr,high_no_fx,transparency_only").split(",")
	var views:=env("WATER_BENCH_VIEWS","boulders,close,bridge,low-reflect,pond,overview").split(",")
	var scales:=Array(env("WATER_BENCH_SCALES","1.0,0.5,0.3").split(",")).map(func(s): return float(s))
	var rounds:=int(env("WATER_BENCH_ROUNDS","6"))
	var frames:=int(env("WATER_BENCH_FRAMES","36"))
	var results:Array=[]
	# ViewportTexture.get_size() over-reports with canvas_items stretch (6750×3797 for a
	# 3600×2025 frame on a 2× display); the read-back image is the size actually drawn.
	var render_size:=Vector2(root.get_texture().get_image().get_size())
	print("WATER_BENCH_SETUP renderer=",RenderingServer.get_current_rendering_method()," adapter=",RenderingServer.get_video_adapter_name()," render_size=",render_size," variants=",variants)
	for view_name in views:
		var v:Dictionary=Capture.VIEWS[view_name]
		app.camera_target=v.get("target",Vector3(terrain.river_details.center_at(v.get("z",100.0)),0,v.get("z",100.0)))
		app.distance=v.distance; app.yaw=v.yaw; app.tilt=v.tilt
		app._update_camera()
		# Share of the frame covered by visible water, from a flat unlit probe.
		root.scaling_3d_scale=1.0
		use("coverage")
		for i in range(6): await process_frame
		RenderingServer.force_draw(false)
		var frame:=root.get_texture().get_image()
		frame.resize(frame.get_width()/4,frame.get_height()/4,Image.INTERPOLATE_NEAREST)
		var covered:=0
		for y in frame.get_height():
			for x in frame.get_width():
				var c:=frame.get_pixel(x,y)
				# Tonemapping desaturates the probe colour; test the magenta signature instead.
				if c.r-c.g>0.3 and c.b-c.g>0.3 and absf(c.r-c.b)<0.12: covered+=1
		var coverage:=float(covered)/(frame.get_width()*frame.get_height())
		for scale in scales:
			root.scaling_3d_scale=scale
			for variant in variants: use(variant); await sample(12) # warm shaders and caches
			var frame_ms:={}; var cpu_ms:={}
			for variant in variants: frame_ms[variant]=[]; cpu_ms[variant]=[]
			for r in range(rounds):
				var order:=Array(variants)
				if r%2==1: order.reverse()
				for variant in order:
					use(variant)
					var result:Vector2=await sample(frames)
					frame_ms[variant].append(result.x); cpu_ms[variant].append(result.y)
			var pixels:float=render_size.x*render_size.y*scale*scale
			var row:={"view":view_name,"scale":scale,"render_mpx":pixels/1e6,"water_coverage":coverage,"variants":{}}
			var line:="WATER_BENCH view=%s scale=%.2f render_mpx=%.1f coverage=%.2f"%[view_name,scale,pixels/1e6,coverage]
			for variant in variants:
				var q:=quartiles(frame_ms[variant])
				var c:=quartiles(cpu_ms[variant])
				row.variants[variant]={"frame_ms":[q.x,q.y,q.z],"cpu_render_ms":c.y,"samples":frame_ms[variant]}
				line+=" %s=%.2f[%.2f-%.2f]cpu%.2f"%[variant,q.y,q.x,q.z,c.y]
			print(line)
			results.append(row)
	root.scaling_3d_scale=1.0
	if not env("WATER_BENCH_JSON","").is_empty():
		var file:=FileAccess.open(env("WATER_BENCH_JSON",""),FileAccess.WRITE)
		file.store_string(JSON.stringify({"renderer":RenderingServer.get_current_rendering_method(),"adapter":RenderingServer.get_video_adapter_name(),"rounds":rounds,"frames":frames,"results":results},"\t"))
	print("WATER_BENCH_DONE")
	quit(0)
