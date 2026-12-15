extends SceneTree
var app
var failures:=0
func expect(ok: bool,label: String) -> void:
	if not ok:
		failures+=1
		push_error(label)
func _init() -> void: run.call_deferred()
func run() -> void:
	app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	await process_frame
	var w: WorldState=app.simulation._world
	w.needs_enabled=false
	w.elapsed=43200
	w.place_building("tent",Vector2i(42,40),0)
	app.simulation.publish()
	app._sync_snapshot()
	app.view.refresh_buildings()
	app._toggle_terminal()
	app.debug_terminal.command.text_submitted.emit("add iron 5")
	app.debug_terminal.command.text_submitted.emit("add hematite")
	expect(app.debug_terminal.output.text.contains("Added 5 Iron") and app.debug_terminal.output.text.contains("Added 1 Hematite"),"Terminal reports spawned goods")
	app._close_terminal()
	app.speed=0
	app.view.update_people()
	for pile in w.ground_goods:
		expect(app.view.ground_good_nodes.has(pile.id) and app.view.ground_good_nodes[pile.id].visible,"Cheat pile immediately renders while paused")
	var s: SettlerData=w.settlers[0]
	var pile: Dictionary=w.ground_goods[0]
	app._select("settler",s.id)
	app._command("pickup",{"settler":s.id,"pile":pile.id})
	s.position=Definitions.tile_center(pile.cell)
	s.path.clear()
	w._loose_tick(s)
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	app._refresh_live_details()
	expect(app.settler_facts.carry.tooltip_text.contains("Carrying 3 / 3"),"Selected settler shows the cheat cargo and correct capacity")
	expect(app.carry_goods_control.get_item_metadata(app.carry_goods_control.selected)=="iron","Existing inspector updates its goods dropdown after pickup")
	expect(app.view.people_nodes[s.id].get_node("CarryVisual").visible,"Previously unsupported cheat cargo renders in settler hands")
	expect(app.state.goods_report.iron.quantity==5 and app.state.goods_report.iron.produced==0,"Resource browser counts total grant without production")
	print("ADD_CHEAT_RENDER_TEST: %d failures"%failures)
	app.queue_free()
	await process_frame
	await process_frame
	RenderingServer.force_draw(false)
	await process_frame
	quit(1 if failures else 0)
