extends SceneTree
## Full-scene smoke check of the actual survey shortcuts and ground picks.
func _init() -> void:
	run.call_deferred()

func run() -> void:
	root.mode=Window.MODE_WINDOWED
	root.size=Vector2i(1440,900)
	var app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	var w:WorldState=app.simulation._world
	w.elapsed=60.0*3600.0
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_lighting(1)
	for key in [KEY_C,KEY_M,KEY_V,KEY_L,KEY_J,KEY_U,KEY_K,KEY_P,KEY_N,KEY_I,KEY_O,KEY_Y,KEY_HOME]:
		var event:=InputEventKey.new()
		event.physical_keycode=key
		event.pressed=true
		app._unhandled_input(event)
		for i in 6: await process_frame
		RenderingServer.force_draw(false)
		var hit=app._ground_point(root.get_visible_rect().get_center())
		print("Survey ",OS.get_keycode_string(key)," ",app.camera_target," picked ",hit)
		var expected:Vector2={KEY_C:Vector2(2320,Definitions.Extent.shore(2320)+2),KEY_M:Definitions.Extent.placed(Vector2(4860,120)),KEY_V:Definitions.Extent.placed(Vector2(1450,-8450)),KEY_L:Definitions.Extent.placed(Vector2(2300,9990)),KEY_J:Definitions.Extent.placed(Vector2(-3190,10490)),KEY_U:Definitions.Extent.placed(Vector2(40,10290)),KEY_K:Definitions.Extent.placed(Vector2(2320,-3860)),KEY_P:Definitions.Extent.blockades.values()[0].centre,KEY_N:Definitions.Extent.placed(Vector2(-3660,-4942)),KEY_I:Vector2(-3683.425,-5030.46),KEY_O:Vector2(Definitions.Extent.passes[0].crest),KEY_Y:Definitions.Extent.passes[1].bays[Definitions.Extent.passes[1].bays.size()/2],KEY_HOME:Vector2(100,99)}[key]
		if hit==null or Vector2(hit.x,hit.z).distance_to(expected)>1.0:
			push_error("Survey shortcut or terrain pick failed")
			quit(1)
			return
		var path:=OS.get_cmdline_user_args()[0].path_join("game-"+OS.get_keycode_string(key)+".png")
		if root.get_texture().get_image().save_png(path)!=OK: quit(1)
	# Include the river heads, terrain join and visible core at maximum zoom.
	app.camera_controller.survey(Vector2(0.0,60.0),0.13,1.26,820.0)
	for i in 5: await process_frame
	RenderingServer.force_draw(false)
	var wide:=OS.get_cmdline_user_args()[0].path_join("valley.png")
	if root.get_texture().get_image().save_png(wide)!=OK: quit(1)
	app.queue_free()
	await process_frame
	quit()
