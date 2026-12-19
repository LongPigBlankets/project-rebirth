extends SceneTree
var app
var failures:=0
func expect(ok: bool,label: String) -> void:
	if not ok:
		failures+=1
		push_error(label)
func _init() -> void: run.call_deferred()
func capture(name: String) -> void:
	# Let the terrain and newly selected building finish drawing before readback.
	for frame in 9: await process_frame
	RenderingServer.force_draw(false)
	expect(root.get_texture().get_image().save_png("res://test-results/production-ui/"+name+".png")==OK,"Screenshot saved")
func run() -> void:
	DirAccess.make_dir_recursive_absolute("res://test-results/production-ui")
	app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	await process_frame
	var w: WorldState=app.simulation._world
	w.needs_enabled=false
	w.elapsed=12*3600
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_lighting(1)
	w.stock.hematite=7
	app.simulation.publish()
	app._sync_snapshot()
	app._refresh_summary()
	expect(app.state.goods_report.hematite.quantity>=7,"Hematite appears in the goods report the Resources panel lists (the top bar shows no goods)")
	app.simulation.publish()
	app._sync_snapshot()
	app._select("settler",w.settlers[0].id)
	expect(app.skills_label.text.contains("Mechanical") and app.skills_label.text.contains("level 1"),"Selected settler visibly lists skill names and levels")
	await capture("01-skills-and-stock")
	var workshop:=w.place_building("workshop",Vector2i(54,42),0,true)
	w.set_recipe(workshop,"make_bottles")
	workshop.progress=14400
	workshop.stats.recipe_runs={"make_bottles":4}
	w.settlers[0].bottle="bottled_water"
	app.simulation.publish()
	app._sync_snapshot()
	app.view.refresh_buildings()
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	app.simulation.publish()
	app._sync_snapshot()
	app._select("building",workshop.id)
	expect(app.building_progress_bar.value==50,"Inspector reports fifty percent recipe progress")
	var bar: Node3D=app.view.building_nodes[workshop.id].get_node("RecipeProgressBar")
	expect(bar.last_progress==0.5 and bar.fill.visible,"World-space recipe progress bar fills")
	expect(app.live_details.text.contains("Small Containers produced here: 4") and app.live_details.text.contains("1 filled"),"Container output and personal equipment remain visible")
	app.camera_target=workshop.world_position()
	app.distance=35
	app._update_camera()
	await capture("02-building-progress-and-bottles")
	var dig:=w.place_building("digsite",Vector2i(69,56),0,true)
	app.simulation.publish()
	app._sync_snapshot()
	app.view.refresh_buildings()
	app.simulation.publish()
	app._sync_snapshot()
	app._select("building",dig.id)
	for button in app.inspector.find_children("*","Button",true,false):
		if button.text=="Choose digging / mining plots":
			button.pressed.emit()
			break
	var grid: GridContainer=app.inspector.get_node("DigPlotGrid")
	expect(grid.get_child_count()==100,"Digsite offers all one hundred one-metre plots")
	grid.get_child(37).pressed.emit()
	expect(w.frontier.focused_plot==37 and grid.get_child(37).button_pressed,"Clicking specific plot sets focused excavation")
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	expect(app.view.frontier_view.focus_outline.visible,"Focused plot has a visible map highlight")
	app.camera_target=Vector3(143,0,108)
	app.distance=28
	app._update_camera()
	await capture("03-focused-digging")
	app.speed=2
	app._toggle_terminal()
	expect(app.debug_terminal.visible and app.speed==0 and app.camera_controller.input_blocked,"Terminal pauses simulation and camera")
	app.debug_terminal.command.text_submitted.emit("unlock all")
	for topic in w.Research.TOPICS: expect(w.research.unlocked(topic),"Terminal command unlocks research")
	expect(app.debug_terminal.output.text.contains("All research unlocked"),"Terminal displays cheat result")
	var key:=InputEventKey.new()
	key.pressed=true
	key.physical_keycode=KEY_T
	key.keycode=KEY_T
	app._input(key)
	expect(not app.research_panel.visible,"Typing in terminal does not trigger research hotkey")
	await capture("04-debug-terminal")
	key.physical_keycode=KEY_ESCAPE
	key.keycode=KEY_ESCAPE
	app._input(key)
	expect(not app.debug_terminal.visible and app.speed==2 and not app.game_menu.visible,"Esc closes terminal and restores previous speed, not game menu")
	app.speed=0
	print("PRODUCTION_UI_RENDER_TESTS: %d failures"%failures)
	quit(1 if failures else 0)
