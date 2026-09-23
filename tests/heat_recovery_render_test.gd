extends SceneTree
## Process Heat Recovery in the running game: placed through the world, connected through the session command, and
## drawn by the world view with the connected tine shown, the dampers raised while heat is relayed, and the
## inspector listing the buried run.
var app
var failures:=0
var checks:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func has_button(node: Node,prefix: String) -> bool:
	if node is Button and node.text.begins_with(prefix): return true
	for child in node.get_children():
		if has_button(child,prefix): return true
	return false
func run() -> void:
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app); app.speed=0
	app.set_process(false)
	var w: WorldState=app.simulation._world
	w.research.cheat_unlock_all=true; w.needs_enabled=false
	var region:=Rect2i(34,20,24,22)
	for r in w.resources:
		if region.has_point(r.cell): r.quantity=0; r.exhausted=true
	for y in range(region.position.y,region.end.y):
		for x in range(region.position.x,region.end.x): w.terrain_heights.erase(Vector2i(x,y)); w.water_tiles.erase(Vector2i(x,y))
	w.rebuild_navigation()
	for spec in [["process_heat_recovery",Vector2i(40,30)],["heat_source",Vector2i(41,24)],["process_chamber",Vector2i(43,29)]]:
		var why:String=w.placement_error(spec[0],spec[1],0,-1,true)
		if not why.is_empty(): print("placement ",spec[0],": ",why)
	var recovery:=w.place_building("process_heat_recovery",Vector2i(40,30),0,true)
	var source:=w.place_building("heat_source",Vector2i(41,24),0,true)
	var chamber:=w.place_building("process_chamber",Vector2i(43,29),0,true)
	expect(recovery!=null and source!=null and chamber!=null,"Fixture placed in the running game")
	if recovery==null or source==null or chamber==null: print("HEAT_RECOVERY_RENDER_TEST: fixture failed"); quit(1); return
	var result:Dictionary=app._command("heat_link",{"building":recovery.id,"source":source.id,"connect":true})
	expect(result.ok,"Session command connects the source: "+str(result.message))
	preload("res://scripts/graded_inventory.gd").add(source.inventory_buffers,"heat",10,1)
	w.industry.dirty=true; w.industry.tick(w)
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_people()
	var node:Node3D=app.view.building_nodes.get(recovery.id)
	var model:Node3D=node.find_child("DetailedPower_process_heat_recovery",true,false) if node!=null else null
	expect(model!=null,"World view builds the Recovery model through the power factory")
	if model!=null:
		expect(model.find_child("Switch_End_W1",true,false).visible and model.find_child("Switch_Hub_W",true,false).visible,"Connected run shows its tine")
		expect(not model.find_child("Switch_Tee_E1",true,false).visible and model.find_child("Switch_Lid_E1",true,false).visible,"Unconnected collars stay lidded")
		var dampers:Node3D=model.find_child("OutletDampers",true,false)
		var pose=model.find_child("ModulePose",true,false)
		expect(pose!=null and dampers!=null and absf(dampers.transform.origin.y-pose.rest.OutletDampers.origin.y-1.26)<.01,"Dampers raised 1.26 m while heat is relayed (active)")
	# With a window (not --headless), leave a capture of the connected, relaying module for review.
	if DisplayServer.get_name()!="headless" and model!=null:
		app.camera_target=Vector3(83,0,58); app.distance=24; app.tilt=0.85; app.yaw=3.55; app._update_camera()
		for i in range(12): await process_frame
		RenderingServer.force_draw(false)
		root.get_texture().get_image().save_png("/private/tmp/rebirth-heat-recovery-connected.png")
	app._select("building",recovery.id)
	expect(has_button(app.inspector,"Collar W1 · "),"Inspector lists the buried run with a disconnect button")
	result=app._command("heat_link",{"building":recovery.id,"source":source.id,"connect":false})
	expect(result.ok,"Session command disconnects")
	w.industry.tick(w); app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
	if model!=null: expect(model.find_child("Switch_Hub_0",true,false).visible and not model.find_child("Switch_End_W1",true,false).visible,"Disconnected: back to the blanked nozzle")
	print("HEAT_RECOVERY_RENDER_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures>0 else 0)
