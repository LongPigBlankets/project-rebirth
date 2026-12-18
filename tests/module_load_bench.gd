extends SceneTree
## Module-load benchmark: 24 completed modules in view at three zoom levels.
## See docs/asset-roadmap/09-renderer-and-gpu-load.md. Run with --rendering-method gl_compatibility, forward_plus or mobile;
## the output directory comes from REBIRTH_BENCH_OUT (default /private/tmp/rebirth-module-bench).
## Wall-clock frame intervals with an explicitly scheduled render loop (heat_pilot_compare pattern).
const KINDS=["process_chamber","alloy_retort","brick_retort","retort","condenser","coolant_valve","heat_source","carbon_feeder","rudimentary_ventilation","casting_mould","cooling","exhaust_tower","exhaust_chimneys","coking_furnace","electric_turbine","piston_chamber","shaft_tee","shaft_cross","boiler","kiln","improvised_kitchen","furnace","advanced_workshop","storage"]
var app
var out:String
var results:Array=[]
func _init() -> void: run.call_deferred()
func measure(label:String,warm:int=90,frames:int=240) -> Dictionary:
	for i in range(warm):
		await process_frame
		RenderingServer.force_draw(false)
	var values:Array[float]=[]
	var last:int=Time.get_ticks_usec()
	for i in range(frames):
		await process_frame
		RenderingServer.force_draw(false)
		var now:int=Time.get_ticks_usec(); values.append((now-last)/1000.0); last=now
	values.sort(); var sum:=0.0
	for v in values: sum+=v
	var r={"view":label,"mean_ms":snappedf(sum/values.size(),0.001),"median_ms":snappedf(values[values.size()/2],0.001),"p95_ms":snappedf(values[int(values.size()*.95)],0.001),
		"draw_calls":root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME),
		"primitives":root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME),
		"objects":root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_OBJECTS_IN_FRAME),
		"shadow_draw_calls":root.get_render_info(Viewport.RENDER_INFO_TYPE_SHADOW,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME),
		"shadow_primitives":root.get_render_info(Viewport.RENDER_INFO_TYPE_SHADOW,Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME)}
	results.append(r); print("MODULE_BENCH ",JSON.stringify(r))
	var img:Image=root.get_texture().get_image()
	img.save_png(out+"/"+RenderingServer.get_current_rendering_method()+"-"+label+".png")
	return r
func view(label:String,distance:float,tilt:float) -> void:
	app.distance=distance; app.tilt=tilt; app.yaw=0.3; app._update_camera()
	await measure(label)
func run() -> void:
	out=OS.get_environment("REBIRTH_BENCH_OUT"); if out.is_empty(): out="/private/tmp/rebirth-module-bench"
	DirAccess.make_dir_recursive_absolute(out)
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed=0; app.set_process(false); app.set_physics_process(false)
	root.mode=Window.MODE_WINDOWED; root.size=Vector2i(1920,1080)
	root.content_scale_size=Vector2i(1920,1080); root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	Engine.max_fps=0; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); OS.low_processor_usage_mode=false
	if RenderingServer.has_method("set_render_loop_enabled"): RenderingServer.call("set_render_loop_enabled",false)
	var w:WorldState=app.simulation._world; w.needs_enabled=false; w.research.cheat_unlock_all=true
	var region:=Rect2i(34,24,48,28)
	for r in w.resources:
		if region.has_point(r.cell): r.quantity=0; r.exhausted=true
	for y in range(region.position.y,region.end.y):
		for x in range(region.position.x,region.end.x): w.terrain_heights.erase(Vector2i(x,y))
	w.rebuild_navigation()
	var placed:=0
	for i in range(KINDS.size()):
		var col:int=i%6; var row:int=i/6
		var tile:=Vector2i(36+col*7,26+row*6)
		var b:BuildingData=w.place_building(KINDS[i],tile,0,true)
		if b==null:
			push_error("placement failed for "+KINDS[i]+" at "+str(tile))
		else:
			placed+=1
	print("MODULE_BENCH placed ",placed," of ",KINDS.size())
	w.elapsed=9*3600; w.industry.rebuild(w)
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_lighting(1)
	app.shadow_settings.lighting_look="balanced"; app.shadow_settings.apply_to(app.view,30)
	app.ui.hide(); app.camera_controller.input_blocked=true
	app.view.selection.hide()
	app.view.map_layer.get_node("Terrain/MeadowTufts").material_override.set_shader_parameter("motion_time",5.)
	app.camera_target=Vector3(2*(36+21.0),0,2*(26+12.0))
	await view("near35",35,0.85)
	await view("strategy90",90,0.85)
	await view("far180",180,0.85)
	# Same three views with the five shadow optimisations enabled.
	for key in app.shadow_settings.values: app.shadow_settings.values[key]=true
	app.shadow_settings.values.contact_shading=true
	app.shadow_settings.apply_to(app.view,30)
	await view("strategy90_shadowopt",90,0.85)
	await view("near35_shadowopt",35,0.85)
	var file:=FileAccess.open(out+"/bench-"+RenderingServer.get_current_rendering_method()+".json",FileAccess.WRITE)
	file.store_string(JSON.stringify({"renderer":RenderingServer.get_current_rendering_method(),"driver":RenderingServer.get_current_rendering_driver_name(),"gpu":RenderingServer.get_video_adapter_name(),"render_resolution":root.get_texture().get_size(),"modules_placed":placed,"vsync":"disabled","timing":"wall-clock intervals between explicitly drawn frames, not GPU timestamps","passes":results},"\t")); file.close()
	print("MODULE_BENCH_DONE ",RenderingServer.get_current_rendering_method())
	app.queue_free(); await process_frame; quit(0)
