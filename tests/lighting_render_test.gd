extends SceneTree
var app
var failures:=0
func _init() -> void: run.call_deferred()
func expect(ok:bool,label:String) -> void:
	if not ok: failures+=1; push_error(label)
func capture(label:String) -> void:
	await process_frame
	await physics_frame
	await process_frame
	RenderingServer.force_draw(false)
	expect(root.get_texture().get_image().save_png("res://test-results/lighting/"+label+".png")==OK,"Capture saved")
func light(hour:float) -> void:
	app.simulation._world.elapsed=hour*3600
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_lighting(1)
func sample(label:String) -> void:
	for i in range(30): await process_frame
	var samples:Array[float]=[]
	var previous:=Time.get_ticks_usec()
	for i in range(120):
		await process_frame
		var now:=Time.get_ticks_usec()
		samples.append((now-previous)/1000.0)
		previous=now
	var total:=0.0
	for value in samples: total+=value
	samples.sort()
	print("LIGHTING_PERFORMANCE ",label," mean_ms=",total/samples.size()," p95_ms=",samples[int(samples.size()*0.95)]," resolution=",root.size)
func run() -> void:
	DirAccess.make_dir_recursive_absolute("res://test-results/lighting")
	app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	var w:WorldState=app.simulation._world
	w.needs_enabled=false
	var shop:=w.place_building("workshop",Vector2i(54,42),0,true)
	var tent:=w.place_building("tent",Vector2i(54,49),0,true)
	var kiln:=w.place_building("kiln",Vector2i(61,53),0,true)
	var fire:=w.place_building("campfire",Vector2i(48,54),0,true)
	# Completed scenario fixtures: this test is about lighting, not construction payments.
	expect(tent!=null and shop!=null and kiln!=null and fire!=null,"Lighting fixture buildings placed")
	if tent==null or shop==null or kiln==null or fire==null:
		quit(1)
		return
	kiln.status="Producing · 1 worker"
	app.simulation.publish()
	app._sync_snapshot()
	app.view.refresh_buildings()
	for key in app.shadow_settings.values: app.shadow_settings.values[key]=true
	app.shadow_settings.apply_to(app.view,app.distance)
	app.camera_target=Vector3(106,0,101)
	app.distance=50
	app.yaw=0.3
	app.tilt=0.85
	app._update_camera()
	app.ui.hide()
	for hour in [0,4.99,5,5.01,6,12,18,18.99,19,23.99]:
		light(hour)
		expect((app.view.sunlight.light_energy>0)==(hour>5 and hour<19),"Sunlit interval is 05:00 to 19:00")
	# Dawn runs 05:00-06:00 and dusk 18:00-19:00: each starts on the hour and is complete an hour later.
	var Controller=app.view.lighting.get_script()
	expect(Controller.day_weight(5.0)==0.0 and Controller.day_weight(6.0)==1.0,"Dawn starts at 05:00 and is complete at 06:00")
	expect(Controller.day_weight(18.0)==1.0 and Controller.day_weight(19.0)==0.0,"Dusk starts at 18:00 and is complete at 19:00")
	expect(Controller.day_weight(5.5)>0.0 and Controller.day_weight(5.5)<1.0 and Controller.day_weight(18.5)>0.0 and Controller.day_weight(18.5)<1.0,"Both transitions are gradual")
	light(12); var noon:Color=app.view.sunlight.light_color
	light(5.6); var dawn:Color=app.view.sunlight.light_color
	light(18.45); var dusk:Color=app.view.sunlight.light_color
	expect(dawn.g/dawn.r<noon.g/noon.r and dawn.b/dawn.r<noon.b/noon.r,"Dawn sunlight is a little redder than noon")
	expect(dusk.g/dusk.r<dawn.g/dawn.r and dusk.b/dusk.r<dawn.b/dawn.r,"Dusk sunlight is redder than dawn")
	light(18.45); var dusk_sky:Color=app.view.lighting.sky_material.sky_horizon_color
	light(5.6); var dawn_sky:Color=app.view.lighting.sky_material.sky_horizon_color
	expect(dusk_sky.b/dusk_sky.r<dawn_sky.b/dawn_sky.r,"The dusk horizon is redder than the dawn horizon")
	light(19); expect(app.view.lighting.moon.visible and app.view.lighting.night_weight==1.0,"Night is complete at 19:00")
	app.view.update_lighting(10)
	expect(is_equal_approx(app.view.daylight,1.0),"High speeds keep stable noon")
	light(17)
	var frozen:Vector3=app.view.sunlight.rotation_degrees
	app.view.update_lighting(0)
	expect(app.view.sunlight.rotation_degrees==frozen,"Pause freezes sun")
	for node in app.view.building_nodes.values():
		expect(not node.get_node("AccessMarkers").visible,"Access markers hidden during ordinary play")
	app.view.update_people()
	expect(app.view.building_nodes[kiln.id].get_meta("hearth").light_energy>0,"Producing kiln casts warm hearth light")
	light(12)
	await capture("01-noon")
	await sample("contact-on")
	app.view.environment_settings.ssao_enabled=false
	await capture("02-contact-off")
	await sample("contact-off")
	app.view.environment_settings.ssao_enabled=true
	light(17)
	await capture("03-dusk")
	light(0)
	await capture("04-night")
	light(6.3)
	await capture("05-dawn")
	light(9)
	await capture("07-morning")
	app.camera_target=Vector3(112,0,105)
	app.distance=25
	app._update_camera()
	await capture("08-close-contact")
	app.distance=160
	app._update_camera()
	await capture("09-far")
	app.distance=50
	app._update_camera()
	for option in app.ShadowSettings.OPTIONS: app.shadow_settings.values[option[0]]=false
	app.shadow_settings.apply_to(app.view,app.distance)
	await capture("10-full-quality-shadows")
	light(17)
	await capture("11-full-quality-dusk")
	light(12)
	app.ui.show()
	app._select("building",shop.id)
	expect(app.view.building_nodes[shop.id].get_node("AccessMarkers").visible,"Selected building exposes access slots")
	expect(not app.view.building_nodes[tent.id].get_node("AccessMarkers").visible,"Other building slots remain hidden")
	await capture("06-selected-slots")
	app.view.refresh_buildings()
	expect(app.view.building_nodes[shop.id].get_node("AccessMarkers").visible,"Selection survives visual rebuild")
	app._select("settler",w.settlers[0].id)
	expect(not app.view.building_nodes[shop.id].get_node("AccessMarkers").visible,"Selecting settler hides building slots")
	kiln.status="Idle"
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	expect(app.view.building_nodes[kiln.id].get_meta("hearth").light_energy==0,"Inactive kiln has no hearth light")
	app.view.show_preview("workshop",Vector2i(63,43),1,true)
	expect(app.view.preview.get_child_count()>6,"Placement previews include entry and worker slots")
	DebugLog.flush_engine_errors()
	for entry in DebugLog.recent: expect(not entry.begins_with("ERROR"),"No engine errors")
	print("LIGHTING_RENDER_TEST: %d failures"%failures)
	quit(failures)
