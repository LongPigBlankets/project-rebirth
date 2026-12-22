extends SceneTree
const Station=preload("res://scripts/substation.gd")
func _init(): run.call_deferred()

func run():
	DirAccess.make_dir_recursive_absolute("res://test-results")
	var app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	app.set_process(false)
	app.set_process_input(false)
	app.set_process_unhandled_input(false)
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
	assert(app.region_stat.text=="1/2" and panel.repair_button.disabled)
	assert(app.region_stat.tooltip_text.contains("Region 0") and app.region_stat.tooltip_text.contains("Region 1"))
	await capture("substation")
	var st:=world.frontier.station
	var yard=app.view.frontier_view.station
	assert(yard.damaged.is_visible_in_tree() and not yard.restored.visible)
	var camera:=Camera3D.new()
	root.add_child(camera)
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	var focus:=Station.centre(st)+Vector3.UP*4.8
	camera.size=36.5
	camera.position=focus+Vector3(3,24,29)
	camera.look_at(focus)
	camera.current=true
	app.ui.hide()
	app.view.selection.hide()
	yard.marker.hide()
	var crash:Node3D=yard.damaged.get_node("CrashHitch/CrashedLorry")
	assert(crash.is_visible_in_tree())
	# The flatbed faces +Z locally. Its cab belongs inside the room, with
	# the rear of the trailer at the breach in the roadside fence.
	var hitch:=crash.get_parent_node_3d().position
	var nose:=hitch+crash.basis.z*3.64
	var tail:=hitch-crash.basis.z*12.38
	assert(Rect2(-18.6,.7,10.7,9.1).has_point(Vector2(nose.x,nose.z)))
	assert(tail.z>10 and tail.z<14 and tail.x<-5.3)
	# All three detail levels must leave a continuous gap from the
	# trailer to the pedestrian entrance until the site is restored.
	for tier in ["near","medium","far"]:
		var left:MeshInstance3D=yard.damaged.get_node("Fence0/Fence0_"+tier)
		var right:MeshInstance3D=yard.damaged.get_node("Fence1/Fence1_"+tier)
		var gates:MeshInstance3D=yard.damaged.get_node("Gates/Gates_"+tier)
		assert(left.get_aabb().end.x < -8 and right.get_aabb().position.x > -1)
		for vertex in gates.mesh.get_faces():
			assert(vertex.x < -8 or vertex.x > -1)
	await capture("yard-damaged")
	var crash_focus:=focus+Vector3(-13,-2.5,7)
	camera.position=crash_focus+Vector3(5,31,16)
	camera.look_at(crash_focus)
	camera.size=19
	await capture("yard-crash")
	var entry:=Station.centre(st)+Vector3(-6,1.1,12)
	camera.position=entry+Vector3(-3,9,17)
	camera.look_at(entry)
	camera.size=10.5
	await capture("yard-breach")
	camera.position=focus+Vector3(3,24,29)
	camera.look_at(focus)
	camera.size=36.5
	var near_position:=camera.position
	camera.position=focus+Vector3(3,24,29)*4
	camera.size=92
	await capture("yard-district")
	camera.position=near_position
	camera.size=36.5
	# Hit the trailer with the real camera, then survey and unload through
	# the same inspector used for roadside wrecks.
	var site:=Station.lorry_site(st)
	var driver:=world.settlers[4]
	var pickup:=world.Carts.create(world,site.dock,"pickup")
	driver.position=world.Carts.position(pickup)
	assert(world.Carts.assign_driver(world,pickup,driver))
	driver.path.clear()
	driver.driving=true
	var worker:=world.settlers[2]
	world._empty_hands(worker)
	worker.position=Definitions.tile_center(Station.Factory.door(site,"vehicle"))
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	app.camera.current=true
	app.ui.show()
	assert(not panel.clear_button.disabled and panel.roles.is_item_disabled(0))
	assert(yard.damaged.get_node("FloorRubble").is_visible_in_tree())
	panel.clear_button.pressed.emit()
	assert(app.selected_id==Station.LORRY_ID and app.building_panel.visible)
	app._select("substation",0)
	app._pick(app.camera.unproject_position(crash.to_global(Vector3(0,1.4,-9))))
	assert(app.selected_kind=="ruin" and app.selected_id==Station.LORRY_ID)
	var wreck=app.inspector.get_node("ShopInventory")
	assert(wreck.worker_id()==worker.id and wreck.vehicle_id()==pickup.id)
	await capture("yard-clear-order")
	wreck.survey.pressed.emit()
	world.Movement.advance(world,60)
	world.frontier.tick(world)
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	app._refresh_live_details()
	assert(wreck.fill.visible and not wreck.fill.disabled)
	assert(not yard.damaged.get_node("FloorRubble").visible and crash.is_visible_in_tree())
	await capture("yard-salvage")
	worker.skills.mechanical=5
	wreck.dismantle.pressed.emit()
	assert(st.lorry.dismantled==["vehicle"])
	var recovered:={}
	for trip in Station.SALVAGE.size():
		pickup.cargo.clear()
		app.simulation.publish()
		app._sync_snapshot()
		wreck.refresh()
		assert(not wreck.fill.disabled)
		wreck.fill.pressed.emit()
		assert(pickup.cargo.size()==1)
		recovered.merge(pickup.cargo)
	assert(Station.cleared(st) and recovered==Station.SALVAGE)
	assert(not crash.is_visible_in_tree() and not yard.damaged.get_node("LorryDebris").visible)
	assert(not yard.damaged.get_node("FloorRubble").visible)
	for body in yard.wreck_bodies: assert(body.collision_layer==0)
	assert(yard.room_body.collision_layer!=0)
	app._select("cart",pickup.id)
	assert(app.live_details.text.contains("Cargo %d / 60"%world.Carts.count(pickup)))
	app._select("substation",0)
	panel=app.inspector.get_node("Substation")
	assert(panel.vehicles.get_item_text(panel.vehicles.get_item_index(pickup.id)).contains(" / 60"))
	assert(panel.clear_button.disabled and not panel.repair_button.disabled)
	assert(panel.roles.is_item_disabled(0) and not st.repair_started)
	await capture("yard-repair-order")
	panel.repair_button.pressed.emit()
	assert(st.repair_started and panel.crew.visible and not panel.roles.is_item_disabled(0))
	await capture("yard-repair-crew")
	camera.current=true
	app.ui.hide()
	app.view.selection.hide()
	for marker in app.view.find_children("*","Label3D",true,false): marker.hide()
	await capture("yard-cleared")
	world.Carts.create(world,Station.dock(st),"pickup")
	for i in 3:
		var person:=world.settlers[i]
		person.work_tile=Station.work_tile(st,i)
		person.position=Definitions.tile_center(person.work_tile)
		person.job=Station.REPAIR
		person.skills[Station.ROLES[i]]=1
		person.path.clear()
	st.delivered=Station.BILL.duplicate()
	for stage in [1,2,3]:
		Station.tick(world,Station.DURATION/3.)
		assert(st.seconds==stage*Station.DURATION/3.)
		app.simulation.publish()
		app._sync_snapshot()
		app.view.update_people()
		assert(yard.restored.get_node("Transformer0").is_visible_in_tree())
		assert(yard.restored.get_node("Transformer1").is_visible_in_tree())
		assert(not crash.is_visible_in_tree())
		for part in ["Fence0","Fence1","Gates"]:
			assert(yard.restored.get_node(part).is_visible_in_tree()==(stage==3))
		assert(yard.restored.get_node("Tower2").is_visible_in_tree()==(stage>=2))
		assert(yard.work_light.visible==(stage==3))
		assert(yard.damaged.get_node("Bay2").is_visible_in_tree()==(stage<3))
		for marker in app.view.find_children("*","Label3D",true,false): marker.hide()
		await capture("yard-"+["","transformer","gantry","restored"][stage])
	world.elapsed=22.25*Definitions.SECONDS_PER_HOUR
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_lighting(1)
	await capture("yard-night")
	world.elapsed=10.25*Definitions.SECONDS_PER_HOUR
	app.camera_controller.camera.current=true
	app.ui.show()
	app.view.selection.show()
	yard.marker.show()
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	app.view.update_lighting(1)
	app._refresh_live_details()
	assert(app.selected_kind=="substation")
	app._refresh_summary()
	assert(app.region_stat.text=="2/2" and Station.claimed(app.state.frontier.station))
	assert(not panel.steps.visible and app.live_details.text.contains("Region 1 claimed"))
	assert(app.notice.text.contains("Region 1 claimed"))
	app.view.update_people()
	await capture("claimed")
	var viewer=app.view.frontier_view
	for id in world.Frontier.District.OFFICES:
		app._select("ruin",id)
		assert(app.inspector.get_node("ShopInventory").damage.visible)
	app.ui.hide()
	app.view.selection.hide()
	for marker in app.view.find_children("*","Label3D",true,false): marker.hide()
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
	if DisplayServer.get_name()=="headless": return
	for i in 6: await process_frame
	RenderingServer.force_draw(false)
	var file:="res://test-results/%s.jpg"%label
	print(file," ",root.get_texture().get_image().save_jpg(file,.97))
