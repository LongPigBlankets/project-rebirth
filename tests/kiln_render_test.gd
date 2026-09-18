extends SceneTree
var app
var checks:=0
var failures:=0
const OUT="/private/tmp/rebirth-kiln/"
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func capture(label:String) -> void:
	for node in app.view.people_nodes.values(): node.hide()
	app.view.selection.hide(); app.view.show_access_markers(-1)
	for node in app.view.building_nodes.values():
		for i in range(1,node.get_child_count()):
			if node.get_child(i) is Node3D: node.get_child(i).hide()
	for i in range(10): await process_frame
	RenderingServer.force_draw(false)
	expect(root.get_texture().get_image().save_png(OUT+label+".png")==OK,"Capture saved")
func run() -> void:
	var model:=preload("res://scripts/kiln_factory.gd").create(); var camera:=Camera3D.new()
	root.add_child(model); root.add_child(camera); camera.current=true
	for distance in [20,39,40,41,43,70,99,100,101,103,145,101,97,41,37]:
		camera.position=Vector3(0,1.4,distance); camera.look_at(Vector3(0,1.4,0))
		for i in range(4): await process_frame
		RenderingServer.force_draw(false)
		expect(root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_OBJECTS_IN_FRAME)==4,"Only one kiln LOD draws")
	model.queue_free(); camera.queue_free(); await process_frame
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed=0; app.set_process(false); app.set_physics_process(false)
	root.content_scale_size=Vector2i(1920,1080); root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	var w:WorldState=app.simulation._world; w.needs_enabled=false; w.research.cheat_unlock_all=true
	var b:=w.place_building("kiln",Vector2i(54,49),0,true)
	expect(b!=null,"Fixture placed in existing footprint")
	if b==null: quit(1); return
	w.elapsed=9*3600; app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_lighting(1)
	app.shadow_settings.lighting_look="balanced"; app.shadow_settings.apply_to(app.view,30)
	app.ui.hide(); app.camera_controller.input_blocked=true
	for node in app.view.resource_nodes.values(): node.hide()
	for node in app.view.ground_good_nodes.values(): node.hide()
	app.view.map_layer.get_node("Terrain/MeadowTufts").material_override.set_shader_parameter("motion_time",5.)
	var visual:Node3D=app.view.building_nodes[b.id].get_child(0)
	expect(visual.get_child_count()==2 and visual.get_child(0).name=="DetailedRudimentaryKiln","Only kiln plus existing hearth light")
	expect(b.worker_capacity()==2 and b.work_tiles().size()==2,"Worker access unchanged")
	app.camera_target=b.world_position()+Vector3(0,1.5,0); app.distance=13; app.yaw=.65; app.tilt=.40; app._update_camera(); await capture("kiln-close")
	app.distance=10; app.yaw=.12; app.tilt=.15; app._update_camera(); await capture("kiln-mouth")
	b.status="Producing brick"; app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
	visual=app.view.building_nodes[b.id].get_child(0)
	expect(is_equal_approx(visual.get_node("HearthLight").light_energy,.85),"Producing enables existing firelight")
	await capture("kiln-firing")
	app.distance=14; app.yaw=-2.5; app.tilt=.48; app._update_camera(); await capture("kiln-back")
	app.camera_target=b.world_position(); app.distance=70; app.yaw=.65; app._update_camera(); await capture("kiln-medium")
	app.distance=140; app._update_camera(); await capture("kiln-far")
	for turn in range(4):
		b.quarter_turns=turn; app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
		visual=app.view.building_nodes[b.id].get_child(0)
		expect(is_equal_approx(visual.rotation.y,-turn*PI*.5),"Kiln and hearth rotate together")
		var light:OmniLight3D=visual.get_node("HearthLight")
		expect(light.position==Vector3(0,.58,2.15) and not light.shadow_enabled,"Existing cheap hearth light at new mouth height")
	b.under_construction=true; app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
	expect(app.view.building_nodes[b.id].find_child("DetailedRudimentaryKiln",true,false)==null,"Construction uses scaffold")
	b.under_construction=false; app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
	expect(app.view.building_nodes[b.id].find_child("DetailedRudimentaryKiln",true,false)!=null,"Completion reveals model")
	print("KILN_RENDER_TEST: %d checks, %d failures"%[checks,failures])
	app.queue_free(); await process_frame; quit(1 if failures else 0)
