extends SceneTree
const Factory=preload("res://scripts/steel_factory.gd")
const Modules=preload("res://scripts/industrial_modules.gd")
var app
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func capture(label:String) -> void:
	for i in range(8): await process_frame
	RenderingServer.force_draw(false)
	expect(root.get_texture().get_image().save_png("/private/tmp/rebirth-steel/compound-"+label+".png")==OK,"Capture saved")
func run() -> void:
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed=0; app.set_process(false); app.set_physics_process(false)
	root.content_scale_size=Vector2i(1920,1080); root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	var w:WorldState=app.simulation._world; w.needs_enabled=false; w.research.cheat_unlock_all=true
	var region:=Rect2i(46,90,32,46)
	for r in w.resources:
		if region.has_point(r.cell): r.quantity=0; r.exhausted=true
	for y in range(region.position.y,region.end.y):
		for x in range(region.position.x,region.end.x): w.terrain_heights.erase(Vector2i(x,y))
	w.rebuild_navigation()
	var n:Dictionary={}
	var offsets={"process_chamber":Vector2i.ZERO,"heat_source":Vector2i(3,-10),"carbon_feeder":Vector2i(10,-6),"rudimentary_ventilation":Vector2i(20,0),"casting_mould":Vector2i(-10,20),"cooling":Vector2i(-21,20)}
	for kind in offsets:
		n[kind]=w.place_building(kind,Vector2i(60,114)+offsets[kind],3 if kind in ["heat_source","carbon_feeder"] else 2 if kind=="rudimentary_ventilation" else 1 if kind in ["casting_mould","cooling"] else 0,true)
		expect(n[kind]!=null,"Completed compound fixture "+kind)
		if n[kind]==null: quit(1); return
	w.elapsed=9*3600; w.industry.rebuild(w)
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_lighting(1)
	app.shadow_settings.lighting_look="balanced"; app.shadow_settings.apply_to(app.view,30)
	app.ui.hide(); app.camera_controller.input_blocked=true
	for node in app.view.resource_nodes.values(): node.hide()
	for node in app.view.ground_good_nodes.values(): node.hide()
	for node in app.view.people_nodes.values(): node.hide()
	for node in app.view.building_nodes.values():
		for i in range(1,node.get_child_count()):
			if node.get_child(i) is Node3D: node.get_child(i).hide()
	app.view.selection.hide()
	app.view.map_layer.get_node("Terrain/MeadowTufts").material_override.set_shader_parameter("motion_time",5.)
	for kind in Factory.SUPPORTED:
		if not n.has(kind): continue
		var b:BuildingData=n[kind]; var visual:Node3D=app.view.building_nodes[b.id]
		# Test via connected() to avoid assumptions about the marker dictionary format.
		for port in Modules.ports(b):
			var peer:BuildingData=w.industry.connected(w,b,port.id)
			if peer==null or peer.kind not in Factory.SUPPORTED: continue
			for other_port in Modules.ports(peer):
				if not Modules.ports_match(port,other_port): continue
				var a_node:Node3D=visual.find_child("Port_"+str(port.id),true,false)
				var b_node:Node3D=app.view.building_nodes[peer.id].find_child("Port_"+str(other_port.id),true,false)
				expect(a_node.global_position.distance_to(b_node.global_position)<.002,"Physical connector anchors meet in 3D: "+kind+"/"+str(port.id))
	app.camera_target=n.process_chamber.world_position()+Vector3(0,1,3)
	app.distance=95; app.yaw=2.5; app.tilt=.9; app._update_camera(); await capture("overview")
	app.distance=90; app.yaw=-.65; app.tilt=.75; app._update_camera(); await capture("output-side")
	app.camera_target=n.process_chamber.world_position()+Vector3(-12,1,-16); app.distance=34; app.yaw=2.5; app.tilt=.48; app._update_camera(); await capture("inputs")
	app.camera_target=n.process_chamber.world_position()+Vector3(9,1.2,-20)
	app.distance=10; app.yaw=1.35; app.tilt=.65; app._update_camera(); await capture("carbon-connection")
	var chamber_model:Node3D=app.view.building_nodes[n.process_chamber.id].find_child("DetailedSteel_process_chamber",true,false)
	expect(chamber_model.find_child("CarbonPipe_near",true,false)!=null,"Round carbon pipe shown in compound")
	app.view.show_access_markers(n.process_chamber.id)
	app.view.show_preview("cooling",Vector2i(39,134),1,true)
	# Existing cooling blocks a valid placement, so inspect marker match mechanics
	# using an isolated preview world only after removing the fixture's last stage.
	w.buildings.erase(n.cooling); w.industry.rebuild(w); app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
	app.view.show_preview("cooling",Vector2i(39,134),1,true)
	expect(app.view.preview.has_node("MatchedPort_casting") and app.view.preview.has_node("MatchedPeer_casting"),"Both mating ports still flash green")
	app.camera_target=n.casting_mould.world_position()+Vector3(-14,1,0); app.distance=40; app.yaw=-.65; app._update_camera(); await capture("matched-ports")
	app.view.show_preview("cooling",Vector2i(39,134),2,true)
	expect(not app.view.preview.has_node("MatchedPort_casting"),"Incorrect rotation does not flash")
	print("STEEL_COMPOUND_RENDER_TEST: %d checks, %d failures"%[checks,failures])
	app.queue_free(); await process_frame; quit(1 if failures else 0)
