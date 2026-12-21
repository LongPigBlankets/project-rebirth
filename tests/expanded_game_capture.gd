extends SceneTree
## Full-scene smoke check of the actual survey shortcuts and ground picks.
func _init() -> void:
	run.call_deferred()

func run() -> void:
	var app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	var w:WorldState=app.simulation._world
	w.elapsed=60.0*3600.0
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_lighting(1)
	for key in [KEY_C,KEY_M,KEY_HOME]:
		var event:=InputEventKey.new()
		event.physical_keycode=key
		event.pressed=true
		app._unhandled_input(event)
		for i in 6: await process_frame
		await RenderingServer.frame_post_draw
		var hit=app._ground_point(root.get_visible_rect().get_center())
		print("Survey ",OS.get_keycode_string(key)," ",app.camera_target," picked ",hit)
		var target_x:float={KEY_C:-4498.0,KEY_M:4860.0,KEY_HOME:100.0}[key]
		if hit==null or absf(hit.x-target_x)>1.0:
			push_error("Survey shortcut or terrain pick failed")
			quit(1)
			return
		var path:=OS.get_cmdline_user_args()[0].path_join("game-"+OS.get_keycode_string(key)+".png")
		if root.get_texture().get_image().save_png(path)!=OK: quit(1)
	# Include the river heads, terrain join and visible core at maximum zoom.
	app.camera_controller.survey(Vector2(0.0,60.0),0.13,1.26,820.0)
	for i in 5: await process_frame
	await RenderingServer.frame_post_draw
	var wide:=OS.get_cmdline_user_args()[0].path_join("valley.png")
	if root.get_texture().get_image().save_png(wide)!=OK: quit(1)
	app.queue_free()
	await process_frame
	quit()
