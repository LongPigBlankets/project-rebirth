extends SceneTree
const Station=preload("res://scripts/substation.gd")
func _init(): run.call_deferred()

func run():
	DirAccess.make_dir_recursive_absolute("res://test-results")
	var app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	app.set_process(false)
	app.set_physics_process(false)
	root.content_scale_size=Vector2i(1920,1080)
	root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	var world:WorldState=app.simulation._world
	world.elapsed=10.25*Definitions.SECONDS_PER_HOUR
	world.needs_enabled=false
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	app.view.update_lighting(1)
	app._refresh_summary()
	app.region_stat.pressed.emit()
	var panel=app.inspector.get_node("Substation")
	assert(app.region_stat.text=="1/2" and not panel.claim_button.visible)
	await capture("substation")
	world.frontier.station=Station.restore({"seconds":Station.DURATION,"delivered":Station.BILL})
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	app._refresh_live_details()
	assert(panel.claim_button.visible)
	panel.claim_button.pressed.emit()
	assert(app.region_stat.text=="2/2" and app.state.frontier.station.claimed)
	app.view.update_people()
	await capture("claimed")
	var viewer=app.view.frontier_view
	for id in world.Frontier.District.OFFICES:
		app._select("ruin",id)
		assert(app.inspector.get_node("ShopInventory").damage.visible)
	app.ui.hide()
	app.view.selection.hide()
	for marker in app.view.find_children("*","Label3D",true,false): marker.hide()
	var camera:=Camera3D.new()
	root.add_child(camera)
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.current=true
	for level in range(3):
		for id in world.Frontier.District.OFFICES:
			world.frontier.factory_damage[str(id)]=level
		app.simulation.publish()
		app._sync_snapshot()
		viewer.update_live()
		var centre:=Vector3(-137,11 if level==0 else 7 if level==1 else 0,250)
		camera.size=87
		camera.position=centre+Vector3(13,40,68)
		camera.look_at(centre)
		await capture("offices-%d"%level)
		for id in world.Frontier.District.OFFICES:
			centre=world.Frontier.ruin_center(id)
			centre.y=([5,10,21][id-80] if level==0 else [3,7,14][id-80] if level==1 else 1)
			camera.size=([36,55,88][id-80] if level==0 else [35,50,65][id-80] if level==1 else 43)
			camera.position=centre+Vector3(11,22,31)
			camera.look_at(centre)
			await capture("office-%d-%d"%[id,level])
	print("CIVIC_CAPTURE passed")
	app.queue_free()
	for i in 4: await process_frame
	quit()

func capture(label:String):
	for i in 6: await process_frame
	RenderingServer.force_draw(false)
	var file:="res://test-results/%s.jpg"%label
	print(file," ",root.get_texture().get_image().save_jpg(file,.97))
