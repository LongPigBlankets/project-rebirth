extends SceneTree
var app
var checks:=0
var failures:=0
const OUT="/private/tmp/rebirth-digsite/"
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
	var model:=preload("res://scripts/digsite_factory.gd").create(); var camera:=Camera3D.new()
	root.add_child(model); root.add_child(camera); camera.current=true
	for distance in [15,34,35,36,38,60,84,85,86,88,120,86,82,36,32]:
		camera.position=Vector3(0,1.4,distance); camera.look_at(Vector3(0,1.4,0))
		for i in range(4): await process_frame
		RenderingServer.force_draw(false)
		expect(root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_OBJECTS_IN_FRAME)==3,"Only one digsite LOD draws")
	model.queue_free(); camera.queue_free(); await process_frame
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed=0; app.set_process(false); app.set_physics_process(false)
	root.content_scale_size=Vector2i(1920,1080); root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	var w:WorldState=app.simulation._world; w.needs_enabled=false; w.research.cheat_unlock_all=true
	var b:=w.place_building("digsite",Vector2i(69,56),0,true)
	expect(b!=null,"Fixture beside real excavation patch")
	if b==null: quit(1); return
	w.elapsed=9*3600; app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_lighting(1)
	app.shadow_settings.lighting_look="balanced"; app.shadow_settings.apply_to(app.view,30)
	app.ui.hide(); app.camera_controller.input_blocked=true
	for node in app.view.resource_nodes.values(): node.hide()
	for node in app.view.ground_good_nodes.values(): node.hide()
	app.view.map_layer.get_node("Terrain/MeadowTufts").material_override.set_shader_parameter("motion_time",5.)
	var visual:Node3D=app.view.building_nodes[b.id].get_child(0)
	expect(visual.get_child_count()==1 and visual.get_child(0).name=="DetailedDigsite","Only detailed station replaces primitive art")
	expect(b.worker_capacity()==6 and b.work_tiles().size()==6,"Six worker access slots unchanged")
	app.camera_target=b.world_position()+Vector3(0,1.2,0); app.distance=10; app.yaw=.60; app.tilt=.40; app._update_camera(); await capture("digsite-close")
	app.distance=9; app.yaw=-.65; app.tilt=.29; app._update_camera(); await capture("digsite-left")
	app.distance=11; app.yaw=2.6; app.tilt=.45; app._update_camera(); await capture("digsite-back")
	# Real UI plot selection still controls the separate batched excavation mesh.
	w.frontier.depths[37]=2; w.frontier.hematite_mined[37]=4; w.frontier.depths[38]=1; w.frontier.revision+=1
	app.simulation.publish(); app._sync_snapshot(); app._select("excavation",0)
	var grid:GridContainer=app.inspector.get_node("DigPlotGrid")
	grid.get_child(37).pressed.emit(); grid.get_child(38).pressed.emit(); grid.get_child(47).pressed.emit()
	expect(w.frontier.focused_plots==[37,38,47],"Real plot buttons accumulate selection")
	expect(grid.get_child(37).tooltip_text.contains("6 / 10"),"Ore remainder remains visible")
	app.view.update_people()
	var outline:MeshInstance3D=app.view.frontier_view.focus_outline
	expect(outline.visible and outline.mesh.get_surface_count()==1 and outline.mesh.surface_get_array_len(0)==72,"Three plot outlines remain one draw surface")
	app.ui.hide(); app.camera_target=Vector3(142,0,108); app.distance=25; app.yaw=.30; app.tilt=.65; app._update_camera(); await capture("digsite-excavation")
	app.camera_target=b.world_position(); app.distance=60; app.yaw=.6; app._update_camera(); await capture("digsite-medium")
	app.distance=120; app._update_camera(); await capture("digsite-far")
	for turn in range(4):
		b.quarter_turns=turn; app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
		visual=app.view.building_nodes[b.id].get_child(0)
		expect(is_equal_approx(visual.rotation.y,-turn*PI*.5),"Station rotates with footprint")
	b.under_construction=true; app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
	expect(app.view.building_nodes[b.id].find_child("DetailedDigsite",true,false)==null,"Construction uses scaffold")
	b.under_construction=false; app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
	expect(app.view.building_nodes[b.id].find_child("DetailedDigsite",true,false)!=null,"Completion reveals model")
	print("DIGSITE_RENDER_TEST: %d checks, %d failures"%[checks,failures])
	app.queue_free(); await process_frame; quit(1 if failures else 0)
