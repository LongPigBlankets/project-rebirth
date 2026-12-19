extends SceneTree
var app
var failures:=0
func expect(ok: bool,label: String) -> void:
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func run() -> void:
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app); app.speed=0; app.set_process(false); app.set_physics_process(false)
	var w: WorldState=app.simulation._world; w.needs_enabled=false
	app.view.update_people()
	expect(app.view.frontier_view.cart_nodes.size()==2,"Two pickup models rendered beside founders")
	var pickup:Dictionary=w.frontier.carts.filter(func(c): return not c.broken)[0]
	pickup.cargo={"scrap":5}
	app.simulation.publish()
	app._sync_snapshot()
	app._select("cart",pickup.id)
	expect(app.live_details.text.contains("Metal Scrap G1 × 5"),"Pickup cargo uses the catalogue name")
	pickup.cargo.clear()
	var wreck: Dictionary=w.frontier.carts.filter(func(c): return c.broken)[0]
	app._select("cart",wreck.id)
	expect(app.inspector.get_node_or_null("SalvageWorker")!=null,"Wreck offers salvage worker control")
	expect(app.live_details.text.contains("30 Metal Scrap"),"Wreck shows salvage yield")
	var result: Dictionary=app._command("place_building",{"kind":"tent","tile":Vector2i(40,40)})
	expect(result.ok,"Paid tent site is placeable")
	var b: BuildingData=w.get_building(result.id)
	app.view.refresh_buildings(); app._select("building",b.id)
	expect(app.inspector.get_node_or_null("WorkerPicker")!=null,"Tent construction exposes builder assignment despite zero operational workers")
	expect(app.building_progress_bar!=null and app.building_facts.build.tooltip_text.contains("2 builders must be present"),"Construction bar and crew feedback shown")
	expect(app.view.building_nodes[b.id].get_meta("construction")==true,"Construction scaffolding replaces finished tent")
	for s in [w.settlers[-1],w.settlers[-2]]:
		expect(app._command("assign",{"settler":s.id,"job":"Work","building":b.id}).ok,"Assign through command boundary")
		s.position=Definitions.tile_center(s.work_tile); s.path.clear(); s.need_task=""
	w.Construction.tick(w,b,3600); app.simulation.publish(); app._sync_snapshot(); app.view.update_people(); app._refresh_live_details()
	expect(is_equal_approx(app.building_progress_bar.value,50),"Tent progress shows fifty percent after one crew-hour")
	# An unfinished fire must not create light or access a missing flame node.
	w.stock.wood=5; var fire:=w.place_building("campfire",Vector2i(54,40),0)
	expect(fire!=null,"Campfire site fixture")
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_people()
	app.camera_target=Vector3(90,0,92); app.distance=40; app._update_camera(); app.view.update_lighting(5)
	for i in range(6): await process_frame
	RenderingServer.force_draw(false); root.get_texture().get_image().save_png("/private/tmp/rebirth-construction-trucks.png")
	w.Construction.tick(w,b,3600); app.simulation.publish(); app._sync_snapshot(); app.view.update_people(); app._refresh_live_details()
	for i in range(3): await process_frame
	expect(not app.view.building_nodes[b.id].get_meta("construction"),"Completed site swaps to finished tent model")
	expect(app.inspector.get_node_or_null("WorkerPicker")==null,"Completed tent restores zero-worker inspector")
	var s: SettlerData=w.settlers[-1]
	w.Carts.assign_salvage(w,wreck,s); s.position=w.Carts.position(wreck); s.path.clear(); w.Carts.tick(w)
	app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
	expect(not app.view.frontier_view.cart_nodes.has(wreck.id),"Salvaged wreck disappears visually")
	print("BUILD_TIME_RENDER_TEST: %d failures"%failures)
	app.queue_free(); await process_frame; quit(1 if failures else 0)
