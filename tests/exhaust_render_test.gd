extends SceneTree
const OUT="/private/tmp/rebirth-exhaust/"
const Factory=preload("res://scripts/steel_factory.gd")
var app
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func capture(name:String) -> void:
	for i in range(8): await process_frame
	RenderingServer.force_draw(false)
	expect(root.get_texture().get_image().save_png(OUT+name+".png")==OK,"Capture "+name)
func run() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed=0; app.set_process(false); app.set_physics_process(false)
	root.content_scale_size=Vector2i(1920,1080); root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	var w:WorldState=app.simulation._world; w.needs_enabled=false; w.research.cheat_unlock_all=true
	var tower_model:=Factory.create("exhaust_tower")
	var left:Node3D=tower_model.find_child("StackMouth_left",true,false)
	var center:Node3D=tower_model.find_child("StackMouth_center",true,false)
	var right:Node3D=tower_model.find_child("StackMouth_right",true,false)
	expect(left!=null and center!=null and right!=null,"Three separate stack outlets")
	if left!=null and center!=null and right!=null:
		expect(left.position.y>center.position.y and right.position.y>center.position.y,"Two stacks slightly taller than the third")
		expect(is_equal_approx(left.position.z,center.position.z) and is_equal_approx(right.position.z,center.position.z),"Three stacks in one line")
	tower_model.free()
	var region:=Rect2i(34,23,30,29)
	for r in w.resources:
		if region.has_point(r.cell): r.quantity=0; r.exhausted=true
	for y in range(region.position.y,region.end.y):
		for x in range(region.position.x,region.end.x): w.terrain_heights.erase(Vector2i(x,y))
	w.rebuild_navigation()
	var parts:Dictionary={}
	var offsets={"process_chamber":Vector2i(40,30),"heat_source":Vector2i(37,31),"carbon_feeder":Vector2i(41,27),"rudimentary_ventilation":Vector2i(45,31),"casting_mould":Vector2i(41,35),"cooling":Vector2i(41,38),"exhaust_tower":Vector2i(45,28)}
	for kind in offsets:
		parts[kind]=w.place_building(kind,offsets[kind],0,true)
		expect(parts[kind]!=null,"Placed "+kind)
		if parts[kind]==null: quit(1); return
	w.industry.rebuild(w)
	expect(w.industry.connected(w,parts.rudimentary_ventilation,"exhaust")==parts.exhaust_tower,"Physical north smoke connection")
	expect(w.industry.connected(w,parts.cooling,"exhaust")==null,"No direct Cooling exhaust connection")
	for kind in parts:
		if kind=="exhaust_tower": continue
		var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.position=Definitions.tile_center(Vector2i(65,55)); w.settlers.append(s)
		w.assign(s,"Work",parts[kind].id); s.path.clear(); s.position=Definitions.tile_center(s.work_tile)
	w.stock["iron@2"]=20; w.stock.coal=30; w.stock.water=30
	for i in range(1000): w.industry.tick(w)
	w.elapsed=9*3600
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_lighting(1)
	app.shadow_settings.lighting_look="balanced"; app.shadow_settings.apply_to(app.view,30)
	app.camera_controller.input_blocked=true; app.camera_controller.height_sampler=Callable(); app.ui.hide(); app.view.selection.hide()
	for node in app.view.resource_nodes.values(): node.hide()
	for node in app.view.people_nodes.values(): node.hide()
	for node in app.view.building_nodes.values():
		for child in node.get_children():
			if child is Node3D and child.name=="AccessMarkers": child.hide()
	app.camera_target=parts.exhaust_tower.world_position()+Vector3(0,2.5,1)
	app.distance=22; app.yaw=2.3; app.tilt=.50; app._update_camera()
	await capture("tower-ventilation")
	app.camera_target=parts.exhaust_tower.world_position()+Vector3(0,3.5,0); app.distance=20; app.yaw=-.70; app.tilt=.40; app._update_camera()
	await capture("tower-service-side")
	app.camera_target=parts.process_chamber.world_position()+Vector3(2,1.5,3); app.distance=37; app.yaw=2.45; app.tilt=.72; app._update_camera()
	await capture("compound")
	app.ui.show(); app._select("building",parts.exhaust_tower.id); app._refresh_live_details()
	expect(app.live_details.text.contains("This building doesn't need workers"),"Actual inspector has passive-worker feedback")
	await capture("tower-inspector")
	# Same tree displays all four material subtypes without creating extra goods.
	var panel=preload("res://scripts/resources_panel.gd").new(); root.add_child(panel)
	panel.refresh(w.GoodsAccounting.report(w))
	for good in ["iron","steel"]: expect(panel.grade_rows[good].size()==4,"Four named subrows for "+good)
	panel.queue_free()
	print("EXHAUST_RENDER_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
