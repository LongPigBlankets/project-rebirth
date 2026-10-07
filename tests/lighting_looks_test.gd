extends SceneTree
const Looks=preload("res://scripts/lighting_looks.gd")
const Preferences=preload("res://scripts/shadow_settings.gd")
var app
var checks:=0
var failures:=0
var captures:Array[Image]=[]
var output: String = "/private/tmp/rebirth-lighting-looks"
func _init() -> void: run.call_deferred()
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func sample() -> Dictionary:
	var env:Environment=app.view.environment_settings
	return {"sun":app.view.sunlight.light_energy,"fill":env.ambient_light_energy,"exposure":env.tonemap_exposure,"mode":env.tonemap_mode,"ao":env.ssao_enabled,"sat":app.view.map_layer.get_node("Terrain/Ground").material_override.get_shader_parameter("look_saturation")}
func select_look(id:String) -> void:
	app.shadow_settings.lighting_look=id
	app.shadow_settings.apply_to(app.view,app.distance)
func run() -> void:
	DirAccess.make_dir_recursive_absolute(output)
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed=0; app.set_process(false); app.set_physics_process(false)
	root.content_scale_size=Vector2i(1920,1080)
	root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	app.shadow_settings.path=output+"/test-preferences.cfg"
	for key in app.shadow_settings.values: app.shadow_settings.values[key]=false
	app.shadow_settings.values.contact_shading=true
	var w:WorldState=app.simulation._world; w.needs_enabled=false
	var tent:=w.place_building("tent",Vector2i(54,49),0,true)
	var store:=w.place_building("storage",Vector2i(61,49),0,true)
	expect(tent!=null and store!=null,"Both fixture buildings placed without touching player saves")
	if tent==null or store==null: quit(1); return
	w.elapsed=9*3600
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_lighting(1)
	app.view.map_layer.get_node("Terrain/MeadowTufts").material_override.set_shader_parameter("motion_time",5.0)
	app.camera_target=Vector3(117,0,102); app.distance=25; app.yaw=0.28; app.tilt=0.53
	app.camera_controller.input_blocked=true
	app._update_camera(); app.ui.hide()
	# Remove distracting labels and founders only from this disposable comparison scene.
	for node in app.view.people_nodes.values(): node.hide()
	# Clear foreground obstructions only in the disposable fixture, equally for every look.
	for node in app.view.resource_nodes.values(): node.hide()
	for node in app.view.ground_good_nodes.values(): node.hide()
	select_look("baseline")
	var original:=sample()
	var overlay:=CanvasLayer.new(); root.add_child(overlay)
	var panel:=ColorRect.new(); panel.color=Color(0.025,0.035,0.03,0.91); panel.size=Vector2(1920,82); overlay.add_child(panel)
	var caption:=Label.new(); caption.position=Vector2(28,12); caption.add_theme_font_size_override("font_size",24); panel.add_child(caption)
	var detail:=Label.new(); detail.position=Vector2(28,45); detail.add_theme_font_size_override("font_size",17); panel.add_child(detail)
	var details:PackedStringArray=["Existing ACES lighting · existing greens", "AgX colour response only · unchanged sun, sky and greens", "AgX · sun −14% · sky fill +12% · greens 18% less saturated", "AgX · sun −28% · sky fill +22% · greens 32% less saturated", "AgX · overgrown grade by day · moonlit grade by night · stepped dusk cubes", "AgX · inclined sun path · sky shader, depth haze, bounce light · moonlit night"]
	for index in range(Looks.IDS.size()):
		var id:String=Looks.IDS[index]
		select_look(id)
		caption.text="%d  /  %s — TENT + WAREHOUSE" % [index,Looks.LABELS[index]]
		detail.text=details[index]+"     |     Same camera · 09:00 · same geometry and shadow settings"
		for i in range(12): await process_frame
		RenderingServer.force_draw(false)
		var state:=sample()
		expect(state.mode==(Environment.TONE_MAPPER_ACES if id=="baseline" else Environment.TONE_MAPPER_AGX),"Tonemapper applies: "+id)
		expect(is_equal_approx(float(state.sat),float(Looks.PRESETS[id].saturation)),"Ground desaturation: "+id)
		var grass:float=app.view.map_layer.get_node("Terrain/MeadowTufts").material_override.get_shader_parameter("look_saturation")
		expect(is_equal_approx(grass,float(state.sat)),"Grass and ground stay matched: "+id)
		expect(state.ao,"Contact shading kept on: "+id)
		print("LOOK_STATE ",id," ",state)
		print("LOOK_RENDER ",id," draws=",root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME))
		if DisplayServer.get_name()!="headless":
			var shot:=root.get_texture().get_image()
			expect(shot.save_png(output+"/%d-%s.png"%[index,id])==OK,"Capture saved")
			captures.append(shot)
	# Same frozen time, exact settings restoration; not a guessed inverse multiplier.
	select_look("baseline")
	expect(sample()==original,"Original look restored exactly at paused time")
	app.shadow_settings.values.contact_shading=false
	select_look("soft")
	expect(not app.view.environment_settings.ssao_enabled,"Preset does not override disabled AO")
	# UI staging, cancellation, persistence and resetting to baseline.
	app.game_menu.show(); app.game_menu.open_settings()
	app.game_menu.look_picker.select(2); app.game_menu.look_picker.item_selected.emit(2)
	expect(app.shadow_settings.lighting_look=="soft","Dropdown is staged until Apply")
	app.game_menu.back(); app.game_menu.open_settings()
	expect(app.game_menu.pending_look=="soft","Back discards draft")
	app.game_menu.look_picker.select(2); app.game_menu.look_picker.item_selected.emit(2)
	app.game_menu.apply_changes()
	expect(app.shadow_settings.lighting_look=="balanced","Apply switches look")
	var loaded:=Preferences.new(); loaded.path=app.shadow_settings.path; loaded.load_preferences()
	expect(loaded.lighting_look=="balanced","Look saved in graphics config only")
	# Pristine is the default: preferences without a look get it, and preferences saved
	# before it became the default switch to it once; a look chosen since stays.
	var legacy:=ConfigFile.new(); legacy.set_value("shadows","two_cascades",true)
	legacy.save(output+"/legacy.cfg")
	var old:=Preferences.new(); old.path=output+"/legacy.cfg"; old.load_preferences()
	expect(old.lighting_look=="pristine" and old.values.two_cascades,"Graphics settings without a look get the default look")
	var earlier:=ConfigFile.new(); earlier.set_value("lighting","look","overgrown")
	earlier.save(output+"/earlier.cfg")
	var before:=Preferences.new(); before.path=output+"/earlier.cfg"; before.load_preferences()
	expect(before.lighting_look=="pristine","A look saved before the new default switches to it once")
	before.commit({},"overgrown")
	var chosen:=Preferences.new(); chosen.path=output+"/earlier.cfg"; chosen.load_preferences()
	expect(chosen.lighting_look=="overgrown","A look chosen since the new default stays")
	select_look("baseline")
	for hour in [0.0,6.0,9.0,12.0,18.0,23.0]:
		app.view.lighting.last_hour=-1
		app.view.lighting.update(hour,1)
		var baseline:=sample()
		for id in Looks.IDS:
			app.view.lighting.set_look(id)
			expect((app.view.sunlight.light_energy>0)==(hour>5 and hour<19),"Sun schedule is the same under every look")
		app.view.lighting.set_look("baseline")
		expect(sample()==baseline,"Baseline restores at every time of day")
	expect(Looks.validated("unknown")==Looks.DEFAULT,"Unknown preferences fall back to the default look")
	# The day-and-night look: overgrown cube by day, moonlight cube by night, stepped cubes across dusk, boosted fires at night.
	app.view.lighting.set_look("overgrown")
	var env:Environment=app.view.environment_settings
	app.view.lighting.last_hour=-1; app.view.lighting.update(12.0,1)
	var day_cube=env.adjustment_color_correction
	expect(env.adjustment_enabled and day_cube is Texture3D and env.glow_enabled,"Day grade applies a 3D colour cube and glow")
	expect(is_equal_approx(app.view.lighting.hearth_boost,1.2) and is_equal_approx(app.view.lighting.emissive_boost,1.0),"Day keeps fires near their authored strength")
	var day_exposure:float=env.tonemap_exposure
	app.view.lighting.last_hour=-1; app.view.lighting.update(18.5,1)
	expect(env.adjustment_color_correction!=day_cube,"Dusk steps through an intermediate cube")
	var dusk_cube=env.adjustment_color_correction
	app.view.lighting.last_hour=-1; app.view.lighting.update(23.0,1)
	expect(env.adjustment_color_correction is Texture3D and env.adjustment_color_correction!=day_cube and env.adjustment_color_correction!=dusk_cube,"Night uses its own cube")
	expect(is_equal_approx(app.view.lighting.hearth_boost,2.6) and is_equal_approx(app.view.lighting.hearth_range,1.8) and is_equal_approx(app.view.lighting.emissive_boost,2.4),"Night boosts hearths and emissives")
	expect(is_equal_approx(app.view.lighting.terrain_saturation,0.84),"Night desaturates the terrain")
	app.view.lighting.set_look("baseline")
	app.view.lighting.last_hour=-1; app.view.lighting.update(23.0,1)
	# Forward+ keeps adjustments on for its renderer match (saturation/contrast), never a cube.
	expect(env.adjustment_enabled==app.view.lighting.forward_renderer and env.adjustment_color_correction==null and not env.glow_enabled and is_equal_approx(app.view.lighting.hearth_boost,1.0),"Returning to baseline removes the cube, glow and boosts")
	expect(day_exposure>0,"Exposure sampled")
	# Inspect the actual menu at normal resolution as well.
	app.ui.show(); overlay.hide(); app.game_menu.show(); app.game_menu.open_settings()
	for i in range(4): await process_frame
	RenderingServer.force_draw(false)
	if DisplayServer.get_name()!="headless": root.get_texture().get_image().save_png(output+"/settings.png")
	if captures.size()>=4:
		var sheet:=Image.create(1920,1080,false,Image.FORMAT_RGBA8)
		for i in range(4):
			var tile:=captures[i].duplicate() as Image; tile.convert(Image.FORMAT_RGBA8); tile.resize(960,540,Image.INTERPOLATE_LANCZOS)
			sheet.blit_rect(tile,Rect2i(0,0,960,540),Vector2i((i%2)*960,(i/2)*540))
		expect(sheet.save_png(output+"/comparison.png")==OK,"Comparison sheet saved")
	print("LIGHTING_LOOKS_TEST: %d checks, %d failures"%[checks,failures])
	app.queue_free(); overlay.queue_free(); await process_frame; quit(1 if failures else 0)
