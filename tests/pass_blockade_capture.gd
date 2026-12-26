extends SceneTree
## In-game views including the actual inventory, removal and pick collider.
const Land=preload("res://scripts/world_extent.gd")

func _init() -> void:
	run.call_deferred()

func capture(app,point:Vector2,yaw:float,angle:float,distance:float,label:String) -> void:
	app.camera_controller.survey(point,yaw,angle,distance)
	for j in 6:
		await process_frame
		RenderingServer.force_draw(false)
	var path:=OS.get_cmdline_user_args()[0].path_join(label+".png")
	print("Survey ",label," ",point)
	if root.get_texture().get_image().save_png(path)!=OK: quit(1)

func check_clearance() -> bool:
	const Trails=preload("res://scripts/mountain_trails.gd")
	var checked:=0
	var minimum:=INF
	for batch:MultiMeshInstance3D in get_nodes_in_group("pass_boulders"):
		var group:=batch.multimesh
		var id:int=batch.get_parent().get_meta("site_id")
		var half:float=Land.blockades[id].width*.5
		var vertices:PackedVector3Array=group.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		for i in group.instance_count:
			var pose:=batch.global_transform*group.get_instance_transform(i)
			for vertex in vertices:
				for shear in [-.155,.155]:
					var point:Vector3=pose*(vertex+Vector3.RIGHT*vertex.y*shear)
					var field:=Trails.road_field(Vector2(point.x,point.z))
					if field.a>.02:
						minimum=minf(minimum,absf(field.b*25.5-12.8)-half)
			checked+=1
	print("Boulder clearance ",minimum," m across ",checked," rocks")
	return checked>0 and minimum>0.

func run() -> void:
	var app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	for child in app.get_children():
		if child is CanvasLayer: child.visible=false
	var w:WorldState=app.simulation._world
	w.elapsed=60.*3600.
	w.needs_enabled=false
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_lighting(1)
	await process_frame
	if not check_clearance():
		push_error("Boulder on the paved road")
		quit(1)
		return
	if "--all" in OS.get_cmdline_user_args():
		for gate in Land.blockades.values():
			var direction:Vector2=gate.spine[-1]-gate.spine[0]
			var centre:Vector2=gate.spine[gate.spine.size()/2]
			var yaw:=atan2(direction.x,direction.y)+.91
			var distance:=maxf(85.,gate.spine.size()*7.4)
			await capture(app,centre,yaw,1.12,distance,"pass%d"%gate.id)
		app.queue_free()
		await process_frame
		quit()
		return
	for id in [200,201,202,312,323,326,334]:
		var gate:Dictionary=Land.blockades[id]
		var yaw:=atan2(gate.direction.x,gate.direction.y)
		await capture(app,gate.centre,yaw+.36,.84,38. if gate.width>10 else 24.,"block%d"%id)
		await capture(app,gate.centre,yaw-.18,1.26,256. if gate.width<10 else 163.,"cut%d"%id)
	for id in [202,312,323]:
		var gate:Dictionary=Land.blockades[id]
		var yaw:=atan2(gate.direction.x,gate.direction.y)
		await capture(app,gate.centre,yaw+.57,.74,72. if gate.width>10 else 49.,"queue%d"%id)
	for i in [1,5,11,26]:
		var road:Dictionary=Land.passes[i]
		await capture(app,road.bend,atan2(road.facing.x,road.facing.y)+.25,1.04,340.,"ridge%d"%i)
	await capture(app,Land.blockades[201].centre,.45,.97,370.,"saddle")
	var site:Dictionary=w.Frontier.RUINS[312]
	var gate:Dictionary=site.blockade
	var worker:=w.settlers[2]
	var driver:=w.settlers[0]
	worker.position=Definitions.tile_center(gate.doors[1])
	var cart:=w.Carts.create(w,gate.docks[1],"pickup")
	driver.position=w.Carts.position(cart)
	w.Carts.assign_driver(w,cart,driver)
	driver.driving=true
	driver.path.clear()
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	app._select("ruin",site.id)
	var panel=app.inspector.get_node("ShopInventory")
	if panel.survey.text!="Survey wreck" or panel.has_node("Damage"):
		push_error("Missing salvage panel")
		quit(1)
		return
	panel.send_worker()
	w.Movement.advance(w,5.)
	w.frontier.tick(w)
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	for trip in 64:
		cart.cargo.clear()
		app.simulation.publish()
		app._sync_snapshot()
		panel.refresh()
		if panel.fill.disabled: break
		panel.collect(true,true)
		if site.id in w.frontier.recovered_houses: break
	app._sync_snapshot()
	app.view.frontier_view.update_live()
	var fv=app.view.frontier_view
	if site.id not in w.frontier.recovered_houses or fv.ruin_labels[site.id].get_parent().visible or fv.wreck_colliders[site.id].collision_layer!=0:
		push_error("Clearing via the salvage panel failed")
		quit(1)
		return
	await capture(app,gate.centre,atan2(gate.direction.x,gate.direction.y)+.36,.84,38.,"cleared312")
	app.queue_free()
	await process_frame
	quit()
