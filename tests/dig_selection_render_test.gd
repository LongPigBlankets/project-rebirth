extends SceneTree
var failures:=0
var app
func expect(ok: bool,label: String) -> void:
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func run() -> void:
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed=0; app.set_process(false)
	var w: WorldState=app.simulation._world
	w.elapsed=12*3600; w.frontier.depths[37]=2; w.frontier.hematite_mined[37]=4
	w.frontier.depths[38]=1; w.frontier.revision+=1
	app.simulation.publish(); app._sync_snapshot(); app._select("excavation",0)
	var grid: GridContainer=app.inspector.get_node("DigPlotGrid")
	grid.get_child(37).pressed.emit(); grid.get_child(38).pressed.emit(); grid.get_child(47).pressed.emit()
	expect(w.frontier.focused_plots==[37,38,47],"Real grid buttons accumulate selection")
	expect(app.live_details.text.contains("Selected plots: 3 / 100"),"Selection count updates immediately")
	for i in [37,38,47]: expect(grid.get_child(i).button_pressed,"Selected grid button remains pressed")
	expect(grid.get_child(37).tooltip_text.contains("6 / 10"),"Tooltip shows remaining ore")
	app.view.update_people()
	var outline: MeshInstance3D=app.view.frontier_view.focus_outline
	expect(outline.visible and outline.mesh!=null,"World has batched selection outline")
	expect(outline.mesh.get_surface_count()==1,"All selected plots use one surface")
	expect(outline.mesh.surface_get_array_len(0)==72,"Three selected squares rendered")
	grid.get_child(38).pressed.emit(); app.view.update_people()
	expect(not grid.get_child(38).button_pressed and w.frontier.focused_plots==[37,47],"Click again deselects only that square")
	app.camera_target=Vector3(143,-1,105); app.distance=22; app._update_camera(); app.view.update_lighting(1)
	for i in range(6): await process_frame
	RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png("/private/tmp/rebirth-multiple-dig.png")
	print("DIG_SELECTION_RENDER: %d failures"%failures)
	app.queue_free(); await process_frame; quit(1 if failures else 0)
