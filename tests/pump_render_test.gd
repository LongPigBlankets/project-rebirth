extends SceneTree
var app
var checks:=0
var failures:=0
const OUT="/private/tmp/rebirth-wooden-pump/"
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	run.call_deferred()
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
	var model:=preload("res://scripts/pump_factory.gd").create(); var camera:=Camera3D.new()
	root.add_child(model); root.add_child(camera); camera.current=true
	for distance in [18,38,40,42,60,98,100,102,120,102,98,42,38]:
		camera.position=Vector3(0,5.2,distance); camera.look_at(Vector3(0,5.2,0))
		for i in range(4): await process_frame
		RenderingServer.force_draw(false)
		expect(root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_OBJECTS_IN_FRAME)==6,"One LOD per assembly draws six approved material surfaces")
	model.queue_free(); camera.queue_free(); await process_frame
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed=0; app.set_process(false); app.set_physics_process(false)
	root.content_scale_size=Vector2i(1920,1080); root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	var w:WorldState=app.simulation._world; w.needs_enabled=false; w.research.cheat_unlock_all=true
	var b:BuildingData
	for y in range(50,85):
		for x in range(50,90):
			if w.placement_error("pump",Vector2i(x,y),0,-1,true).is_empty(): b=w.place_building("pump",Vector2i(x,y),0,true); break
		if b!=null: break
	expect(b!=null,"Pump placed with existing source rules")
	if b==null: quit(1); return
	w.elapsed=9*3600; app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_lighting(1)
	app.shadow_settings.lighting_look="balanced"; app.shadow_settings.apply_to(app.view,30)
	app.ui.hide(); app.camera_controller.input_blocked=true
	for node in app.view.resource_nodes.values(): node.hide()
	for node in app.view.ground_good_nodes.values(): node.hide()
	app.view.map_layer.get_node("Terrain/MeadowTufts").material_override.set_shader_parameter("motion_time",5.)
	var visual:Node3D=app.view.building_nodes[b.id].get_child(0)
	expect(visual.get_child_count()==1 and visual.get_child(0).name=="DetailedWaterPump","Only detailed pump replaces primitives")
	expect(b.worker_capacity()==2 and b.work_tiles().size()==2,"Two worker access slots unchanged")
	app.camera_target=b.world_position()+Vector3(0,5.2,0); app.distance=24; app.yaw=.60; app.tilt=.42; app._update_camera(); await capture("pump-close")
	app.distance=24; app.yaw=-.65; app.tilt=.29; app._update_camera(); await capture("pump-left")
	app.distance=24; app.yaw=2.6; app.tilt=.46; app._update_camera(); await capture("pump-back")
	# Exact in-game rig, no scale adjustment, posed solely as an art scale reference.
	var reference:=Node3D.new(); app.view.add_child(reference)
	app.view._settler_rig(reference,Definitions.SETTLER_COLORS[0])
	reference.position=b.world_position()+Vector3(-1.12,0,-2.20)
	reference.position.y=app.view.building_nodes[b.id].position.y
	reference.rotation.y=PI
	var shoulder:Node3D=reference.get_node("Waist/LeftArm")
	var hand:MeshInstance3D=shoulder.get_node("Hand")
	var head:MeshInstance3D=reference.get_node("Waist/Head")
	var head_top:float=head.global_position.y-reference.position.y+head.mesh.size.y*.5
	var shoulder_height:float=shoulder.global_position.y-reference.position.y
	var grip:=Vector3(-1.12,preload("res://scripts/pump_factory.gd").GRIP_HEIGHT,-1.72)+b.world_position()
	grip.y+=reference.position.y
	expect(is_equal_approx(head_top,1.82) and is_equal_approx(shoulder_height,1.30),"Scale reference uses actual 1.82m head / 1.30m shoulder rig")
	expect(grip.y-reference.position.y>.85 and grip.y-reference.position.y<shoulder_height,"Grip is between waist and shoulders from ground")
	expect(shoulder.global_position.distance_to(grip)<.64,"Grip within actual arm length from close operating stance")
	expect(preload("res://scripts/pump_factory.gd").GRIP_DIAMETER<hand.mesh.size.x*.5,"Grip diameter fits the stylised hand")
	var pose:=SettlerData.new(); pose.working=true
	app.view._animate_settler(reference,pose)
	app.camera_target=b.world_position()+Vector3(-.6,1.2,0); app.distance=8; app.yaw=2.35; app.tilt=.30; app._update_camera(); await capture("pump-settler-scale")
	reference.queue_free(); await process_frame
	app.camera_target=b.world_position(); app.distance=60; app.yaw=.6; app._update_camera(); await capture("pump-medium")
	app.distance=120; app._update_camera(); await capture("pump-far")
	for turn in range(4):
		b.quarter_turns=turn; app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
		visual=app.view.building_nodes[b.id].get_child(0)
		expect(is_equal_approx(visual.rotation.y,-turn*PI*.5),"Pump rotates with footprint")
	b.under_construction=true; app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
	expect(app.view.building_nodes[b.id].find_child("DetailedWaterPump",true,false)==null,"Construction uses scaffold")
	b.under_construction=false; app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
	expect(app.view.building_nodes[b.id].find_child("DetailedWaterPump",true,false)!=null,"Completion reveals model")
	print("PUMP_RENDER_TEST: %d checks, %d failures"%[checks,failures])
	app.queue_free(); await process_frame; quit(1 if failures else 0)
