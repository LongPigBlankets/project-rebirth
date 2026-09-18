extends SceneTree
var app
var checks:=0
var failures:=0
const OUT="/private/tmp/rebirth-workshop-kiln/"
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func capture(label:String) -> void:
	# Clean review only; keep normal labels and progress bars in the actual game.
	for node in app.view.people_nodes.values(): node.hide()
	app.view.selection.hide(); app.view.show_access_markers(-1)
	for node in app.view.building_nodes.values():
		for i in range(1,node.get_child_count()):
			if node.get_child(i) is Node3D: node.get_child(i).hide()
	for i in range(10): await process_frame
	RenderingServer.force_draw(false)
	expect(root.get_texture().get_image().save_png(OUT+label+".png")==OK,"Capture saved: "+label)
func verify_lods() -> void:
	for kind in ["workshop","advanced_workshop"]:
		var model:=preload("res://scripts/workshop_factory.gd").create(kind)
		var camera:=Camera3D.new(); root.add_child(model); root.add_child(camera); camera.current=true
		for distance in [20,44,45,46,48,70,109,110,111,113,150,111,107,46,42]:
			camera.position=Vector3(0,1.5,distance); camera.look_at(Vector3(0,1.5,0))
			for i in range(4): await process_frame
			RenderingServer.force_draw(false)
			var count:=root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_OBJECTS_IN_FRAME)
			# Actual rendered surfaces: one LOD only, including both hysteresis directions.
			expect(count==5 if kind=="advanced_workshop" else count in [3,4],"Exactly one rendered LOD at "+str(distance))
		model.queue_free(); camera.queue_free(); await process_frame
func run() -> void:
	await verify_lods()
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed=0; app.set_process(false); app.set_physics_process(false)
	root.content_scale_size=Vector2i(1920,1080); root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	var w:WorldState=app.simulation._world; w.needs_enabled=false; w.research.cheat_unlock_all=true
	var basic:=w.place_building("workshop",Vector2i(53,48),0,true)
	var upgraded:=w.place_building("advanced_workshop",Vector2i(60,48),0,true)
	expect(basic!=null and upgraded!=null,"Both existing footprints placeable")
	if basic==null or upgraded==null: quit(1); return
	w.elapsed=9*3600; app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_lighting(1)
	app.shadow_settings.lighting_look="balanced"; app.shadow_settings.apply_to(app.view,30)
	app.ui.hide(); app.camera_controller.input_blocked=true
	for node in app.view.people_nodes.values(): node.hide()
	for node in app.view.resource_nodes.values(): node.hide()
	for node in app.view.ground_good_nodes.values(): node.hide()
	app.view.map_layer.get_node("Terrain/MeadowTufts").material_override.set_shader_parameter("motion_time",5.)
	for b in [basic,upgraded]:
		var expected: String="DetailedRudimentaryWorkshop" if b==basic else "DetailedWorkshop"
		var visual:Node3D=app.view.building_nodes[b.id].get_child(0)
		expect(visual.get_child_count()==1 and visual.get_child(0).name==expected,"Model replaces old boxes/foundation")
		expect(b.worker_capacity()==4 and b.work_tiles().size()==4 and b.entry_tiles().size()==3,"Existing worker slots and entrance preserved")
		app.camera_target=b.world_position()+Vector3(0,1,0); app.distance=19; app.yaw=.6; app.tilt=.55; app._update_camera()
		await capture(b.kind+"-close")
		app.distance=14; app.yaw=.20; app.tilt=.28; app._update_camera(); await capture(b.kind+"-entry")
		if b==upgraded:
			app.camera_target=b.world_position()+Vector3(-2.35,1.55,.80); app.distance=9; app.yaw=.38; app.tilt=.12; app._update_camera(); await capture("kiln-close")
		app.distance=18; app.yaw=-.80; app.tilt=.28; app._update_camera(); await capture(b.kind+"-left")
		app.yaw=3.65; app.tilt=.40; app.distance=17; app._update_camera(); await capture(b.kind+"-rear")
		for turn in range(4):
			b.quarter_turns=turn; app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
			visual=app.view.building_nodes[b.id].get_child(0)
			expect(is_equal_approx(visual.rotation.y,-turn*PI*.5),"Model rotation preserved")
		b.quarter_turns=0; b.under_construction=true
		app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
		expect(app.view.building_nodes[b.id].find_child(expected,true,false)==null,"Scaffold while under construction")
		b.under_construction=false; app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
		expect(app.view.building_nodes[b.id].find_child(expected,true,false)!=null,"Completion swaps to finished model")
		app._select("building",b.id)
		expect(app.view.building_nodes[b.id].get_node("AccessMarkers").visible,"Selection markers functional")
		app.view.building_nodes[b.id].get_node("AccessMarkers").hide()
	app.camera_target=(basic.world_position()+upgraded.world_position())*.5; app.distance=31; app.yaw=.18; app.tilt=.58; app._update_camera(); await capture("both")
	app.distance=75; app._update_camera(); await capture("medium")
	app.distance=150; app._update_camera(); await capture("far")
	print("WORKSHOP_RENDER_TEST: %d checks, %d failures"%[checks,failures])
	app.queue_free(); await process_frame; quit(1 if failures else 0)
