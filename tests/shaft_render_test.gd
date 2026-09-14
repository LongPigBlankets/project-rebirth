extends SceneTree
const Factory=preload("res://scripts/power_factory.gd")
const Power=preload("res://scripts/power_network.gd")
const OUT="/private/tmp/rebirth-shafts/"
var app
func _init() -> void: run.call_deferred()
func capture(name:String) -> void:
	for i in range(12): await process_frame
	RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png(OUT+name+".png")
func run() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	root.size=Vector2i(1920,1080); root.content_scale_size=Vector2i(1920,1080)
	root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	var board:=Control.new(); board.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); root.add_child(board)
	var subtitles:=["WEST + EAST  /  GUARDED LINE SHAFT","WEST + SOUTH  /  BEVEL GEARBOX, 90° TURN","WEST + EAST + SOUTH  /  SPLIT OR MERGE","ALL FOUR SIDES  /  SPLIT OR MERGE"]
	for i in range(4):
		var panel:=SubViewportContainer.new(); panel.position=Vector2((i%2)*960,(i/2)*540); panel.size=Vector2(960,540); board.add_child(panel)
		var viewport:=SubViewport.new(); viewport.size=Vector2i(960,540); viewport.own_world_3d=true; viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS; viewport.msaa_3d=Viewport.MSAA_4X; panel.add_child(viewport)
		var scene:=Node3D.new(); viewport.add_child(scene)
		var model:=Factory.create(Power.TRANSMISSIONS[i]); scene.add_child(model); model.sync_power(.63)
		var env:=WorldEnvironment.new(); env.environment=Environment.new()
		env.environment.background_mode=Environment.BG_COLOR; env.environment.background_color=Color("28332f")
		env.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR; env.environment.ambient_light_color=Color("c9d5d6"); env.environment.ambient_light_energy=.45
		env.environment.tonemap_mode=Environment.TONE_MAPPER_FILMIC
		env.environment.ssao_enabled=true; env.environment.ssao_radius=1.2; env.environment.ssao_intensity=1.4
		scene.add_child(env)
		var sun:=DirectionalLight3D.new(); sun.rotation_degrees=Vector3(-48,-35,0); sun.light_color=Color("fff1dd"); sun.light_energy=1.25; sun.shadow_enabled=true; sun.directional_shadow_max_distance=45; sun.light_angular_distance=.8; scene.add_child(sun)
		var ground:=MeshInstance3D.new(); var mesh:=PlaneMesh.new(); mesh.size=Vector2(200,200); ground.mesh=mesh
		var mat:=StandardMaterial3D.new(); mat.albedo_color=Color("28312e"); mat.roughness=1; ground.material_override=mat; ground.position.y=-.01; scene.add_child(ground)
		var camera:=Camera3D.new(); scene.add_child(camera); camera.projection=Camera3D.PROJECTION_ORTHOGONAL; camera.size=8.4
		camera.position=Vector3(-10,9,13); camera.look_at(Vector3(0,.8,0)); camera.current=true
		var title:=Label.new(); title.position=panel.position+Vector2(26,16); title.text=Definitions.BUILDINGS[Power.TRANSMISSIONS[i]].name; title.add_theme_font_size_override("font_size",26); board.add_child(title)
		var subtitle:=Label.new(); subtitle.position=panel.position+Vector2(26,502); subtitle.text=subtitles[i]; subtitle.add_theme_font_size_override("font_size",14); subtitle.modulate=Color("e4d1b1"); board.add_child(subtitle)
	await capture("four-shaft-pieces")
	board.queue_free(); await process_frame
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed=0; app.set_process(false); app.set_physics_process(false)
	var w:WorldState=app.simulation._world; w.needs_enabled=false; w.research.cheat_unlock_all=true
	var region:=Rect2i(25,30,22,20)
	for resource in w.resources:
		if region.has_point(resource.cell): resource.quantity=0; resource.exhausted=true
	for y in range(region.position.y,region.end.y):
		for x in range(region.position.x,region.end.x): w.terrain_heights.erase(Vector2i(x,y))
	w.rebuild_navigation()
	# Wheel → tee; the tee feeds one generator east and turns a branch south through a corner.
	var placed:Array=[]
	for record in [["water_wheel",Vector2i(28,35),0],["shaft_tee",Vector2i(31,35),0],["electric_turbine",Vector2i(34,35),0],["shaft_corner",Vector2i(31,38),2],["electric_turbine",Vector2i(34,38),0]]:
		var error:=w.placement_error(record[0],record[1],record[2],-1,true)
		if not error.is_empty(): push_error(str(record)+error); quit(1); return
		placed.append(w.place_building(record[0],record[1],record[2],true))
	w.industry.tick(w); w.elapsed=9*3600
	var failures:=0
	for generator in [placed[2],placed[4]]:
		if not is_equal_approx(generator.stats.electrical_kw,4.0): failures+=1; push_error("Shared generator output "+generator.status)
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_lighting(1)
	app.shadow_settings.lighting_look="balanced"; app.shadow_settings.apply_to(app.view,30)
	app.camera_controller.input_blocked=true; app.camera_controller.height_sampler=Callable(); app.ui.hide(); app.view.selection.hide()
	app.camera_target=placed[1].world_position()+Vector3(0,1,3); app.distance=30; app.yaw=-.65; app.tilt=.55; app._update_camera()
	await capture("river-shaft-network")
	app.ui.show(); app._select("building",placed[1].id); app._refresh_live_details()
	await capture("shaft-inspector")
	print("SHAFT_RENDER_TEST: %d failures"%failures); quit(1 if failures else 0)
