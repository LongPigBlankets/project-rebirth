extends SceneTree
## Render-only A/B test. Pass an output directory and a directory containing
## the pre-tide northern_sea, outer_land and channel_bed shader sources.
const Swash=preload("res://scripts/swash.gd")
const Horizon=preload("res://scripts/world_horizon.gd")
const Capture=preload("res://tests/river_shoals_capture.gd")
const FRAMES:=30
const ROUNDS:=6
var view:RID
var horizon:Horizon
var original:Array[Shader]=[]
var current:Array[Shader]=[]

func _init() -> void: run.call_deferred()

func baseline(dir:String,name:String) -> Shader:
	var source:=FileAccess.get_file_as_string(dir.path_join(name+".gdshader"))
	var bed:=FileAccess.get_file_as_string(dir.path_join("channel_bed.gdshaderinc"))
	assert(not source.is_empty() and not bed.is_empty())
	var shader:=Shader.new()
	shader.code=source.replace('#include "res://shaders/channel_bed.gdshaderinc"',bed)
	return shader

func select_variant(legacy:bool) -> void:
	var pair:=original if legacy else current
	horizon.sea.shader=pair[0]
	horizon.land.shader=pair[1]
	horizon.last_seconds=-1.

# Original wave update, without the new level calculation or uniform writes.
func old_sync(time:float) -> void:
	var seconds:=time/Definitions.GAME_SECONDS_PER_REAL_SECOND
	horizon.elapsed_seconds=time
	if horizon.last_seconds==seconds: return
	horizon.last_seconds=seconds
	horizon.sea.set_shader_parameter("river_phase",fposmod(seconds*.16,1.))
	var waves:=horizon.swash.sample(seconds)
	horizon.sea.set_shader_parameter("swell",waves)
	horizon.land.set_shader_parameter("primary",waves[0])
	horizon.sea.set_shader_parameter("drift",Vector2(fposmod(seconds*.009,1.),fposmod(seconds*.044,1.)))

func batch(legacy:bool,start:float,frames:int) -> Dictionary:
	var cpu:=0.
	var gpu:=0.
	var then:=Time.get_ticks_usec()
	for i in frames:
		var t:=start+i*Definitions.GAME_SECONDS_PER_REAL_SECOND/60.
		if legacy: old_sync(t)
		else: horizon.sync(t)
		RenderingServer.force_draw(false)
		cpu+=RenderingServer.viewport_get_measured_render_time_cpu(view)
		gpu+=RenderingServer.viewport_get_measured_render_time_gpu(view)
	RenderingServer.force_sync()
	return {"ms":(Time.get_ticks_usec()-then)*.001/frames,"cpu":cpu/frames,"gpu":gpu/frames}

func run() -> void:
	var args:=OS.get_cmdline_user_args()
	if args.size()<2 or DisplayServer.get_name()=="headless":
		push_error("Render with output and reference shader directories")
		quit(1)
		return
	root.mode=Window.MODE_WINDOWED
	root.size=Vector2i(1920,1080)
	root.content_scale_size=root.size
	root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps=0
	view=root.get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(view,true)
	var app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	for child in app.get_children():
		if child is CanvasLayer: child.visible=false
	app.set_process(false)
	app.set_physics_process(false)
	app.simulation._world.elapsed=12.*3600.
	app.simulation.publish()
	app._sync_snapshot()
	app.view.lighting.rain_override=0.
	app.view.update_lighting(1.)
	horizon=app.view.map_layer.get_node("Terrain").horizon
	current=[horizon.sea.shader,horizon.land.shader]
	original=[baseline(args[1],"northern_sea"),baseline(args[1],"outer_land")]
	var rows:=[]
	var clocks:=[]
	for camera in Capture.VIEWS:
		if not camera[0] in ["delta_lip","inland"]: continue
		app.camera_controller.survey(Definitions.Extent.placed(Vector2(camera[1],camera[2])),camera[3],camera[5],camera[4])
		for i in 8:
			await process_frame
			RenderingServer.force_draw(false)
		print("TIDE_BENCH ",RenderingServer.get_video_adapter_name()," ",root.get_texture().get_image().get_size()," ",camera[0]," scale ",root.scaling_3d_scale)
		for legacy in [true,false]:
			select_variant(legacy)
			batch(legacy,.75*Swash.TIDE_PERIOD,12)
			root.get_texture().get_image().save_png(args[0].path_join("%s-%s.png"%[camera[0],"before" if legacy else "after"]))
		var phases:=[.75,1.,1.25] if camera[0]=="delta_lip" else [1.]
		for n in ROUNDS:
			for phase in phases:
				var start:float=phase*Swash.TIDE_PERIOD
				for legacy in [n%2==0,n%2!=0]:
					await process_frame
					select_variant(legacy)
					batch(legacy,start-100.,6)
					var row:=batch(legacy,start,FRAMES)
					row.merge({"view":camera[0],"phase":phase,"before":legacy,"round":n})
					rows.append(row)
			print(camera[0]," round ",n+1," / ",ROUNDS)
	for n in 10:
		for legacy in [n%2==0,n%2!=0]:
			await process_frame
			select_variant(legacy)
			var then:=Time.get_ticks_usec()
			for i in 2500:
				if legacy: old_sync(48000.+i*10.)
				else: horizon.sync(48000.+i*10.)
			clocks.append({"before":legacy,"usec":(Time.get_ticks_usec()-then)/2500.})
	var file:=FileAccess.open(args[0].path_join("timings.json"),FileAccess.WRITE)
	file.store_string(JSON.stringify({"frames":FRAMES,"rows":rows,"updates":clocks},"  "))
	file.close()
	print("TIDE_BENCH_DONE")
	app.queue_free()
	await process_frame
	quit()
