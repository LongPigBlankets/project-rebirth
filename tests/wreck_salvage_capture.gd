extends SceneTree
## Exercise the inspector, collision bodies and street meshes in a running scene.
func _init():
	run.call_deferred()

func run():
	var app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	app.set_process(false)
	app.set_physics_process(false)
	root.content_scale_size=Vector2i(2100,1400)
	root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	var w:WorldState=app.simulation._world
	w.elapsed=10.25*Definitions.SECONDS_PER_HOUR
	w.needs_enabled=false
	var worker:=w.settlers[2]
	var driver:=w.settlers[0]
	w._empty_hands(worker)
	var cart:=w.Carts.create(w,w.Frontier.RUINS[60].dock,"pickup")
	driver.position=w.Carts.position(cart)
	assert(w.Carts.assign_driver(w,cart,driver))
	driver.driving=true
	driver.path.clear()
	var camera:=Camera3D.new()
	root.add_child(camera)
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.current=true
	for id in [60,61,64]:
		var site:Dictionary=w.Frontier.RUINS[id]
		var point:=w.Frontier.ruin_center(id)
		var view=app.view.frontier_view
		var wreck:Node3D=view.ruin_labels[id].get_parent()
		assert(wreck.visible and view.wreck_colliders[id].collision_layer!=0)
		worker.position=Definitions.tile_center(w.Frontier.ruin_approach(id))
		driver.position=Definitions.tile_center(site.dock)
		cart.site=[site.dock.x,site.dock.y]
		cart.cargo.clear()
		w.Carts.tick(w)
		app.simulation.publish()
		app._sync_snapshot()
		app.view.update_people()
		app._select("ruin",id)
		var panel=app.inspector.get_node("ShopInventory")
		assert(panel.survey.text=="Survey wreck" and not panel.has_node("Damage"))
		panel.send_worker()
		w.Movement.advance(w,5.)
		w.frontier.tick(w)
		app.simulation.publish()
		app._sync_snapshot()
		app.view.update_people()
		app.view.update_lighting(1)
		app._refresh_summary()
		panel.refresh()
		assert(panel.contents.text.contains("Stale diesel") and not panel.fill.disabled)
		camera.size=25 if id==64 else 17
		camera.position=point+Vector3(9,19,22)
		camera.look_at(point)
		await capture(site.wreck)
		worker.skills.mechanical=5
		assert(panel.dismantle.visible and not panel.dismantle.disabled)
		panel.dismantle.pressed.emit()
		app.simulation.publish()
		app._sync_snapshot()
		panel.refresh()
		for trip in site.stock.vehicle.size():
			cart.cargo.clear()
			app.simulation.publish()
			app._sync_snapshot()
			panel.refresh()
			assert(panel.fill.text=="Load next good" and not panel.fill.disabled)
			panel.collect(true,true)
			assert(cart.cargo.size()==1)
			if trip+1<site.stock.vehicle.size(): assert(wreck.visible and panel.fill.disabled)
		assert(not wreck.visible and view.wreck_colliders[id].collision_layer==0)
		assert(app.state.walkable(site.area.position))
		if id==64: await capture("cleared")
	app.queue_free()
	for i in 5: await process_frame
	print("WRECK_INSPECTOR_TEST passed")
	quit()

func capture(label:String):
	if DisplayServer.get_name()=="headless": return
	for frame in 6: await process_frame
	RenderingServer.force_draw(false)
	print(label," ",root.get_texture().get_image().save_jpg("res://test-results/salvage-%s.jpg"%label,.97))
