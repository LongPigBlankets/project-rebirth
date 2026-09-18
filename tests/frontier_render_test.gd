extends SceneTree
var failures:=0
var app
func expect(ok: bool,label: String) -> void:
	if not ok:
		failures+=1
		push_error(label)
func _init() -> void: run.call_deferred()
func capture(label: String,point: Vector3,distance: float) -> void:
	app.camera_target=point
	app.distance=distance
	app._update_camera()
	await process_frame
	await process_frame
	RenderingServer.force_draw(false)
	expect(root.get_texture().get_image().save_png("res://test-results/frontier/"+label+".png")==OK,"Saved "+label)
func run() -> void:
	DirAccess.make_dir_recursive_absolute("res://test-results/frontier")
	app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	await process_frame
	var w: WorldState=app.simulation._world
	w.needs_enabled=false
	for hour in [0,4.99,5,5.01,6,12,18,18.99,19,19.01,23.99]:
		w.elapsed=hour*3600
		app.simulation.publish()
		app._sync_snapshot()
		app.view.update_lighting(1)
		expect((app.view.daylight>0)==(hour>5 and hour<19),"Sun above horizon only between 05:00 and 19:00")
	w.elapsed=12*3600
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_lighting(1)
	var exhausted: Dictionary=w.resources[0]
	exhausted.quantity=0
	var renewable: Dictionary
	for r in w.resources:
		if r.good=="berries": renewable=r; break
	renewable.quantity=0
	w.rebuild_navigation()
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	for r in [exhausted,renewable]:
		var node: Node3D=app.view.resource_nodes[r.id]
		expect(not node.visible,"Exhausted resource hidden")
		for body in node.find_children("*","StaticBody3D",true,false): expect(body.collision_layer==0,"Exhausted resource cannot intercept clicks")
	renewable.quantity=1
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	expect(not app.view.resource_nodes[renewable.id].visible,"Exhausted renewable resource stays gone")
	var dig:=w.place_building("digsite",Vector2i(69,56),0)
	w.frontier.depths.fill(1)
	for i in range(30): w.frontier.depths[i]=2
	w.frontier.revision+=1
	w.stock.brick=50
	w.research.record("kiln_seconds",432000)
	var a:=w.place_building("furnace",Vector2i(61,53),0)
	var b:=w.place_building("furnace",Vector2i(61,60),0)
	var c:=w.place_building("crucible",Vector2i(66,57),0)
	expect(a!=null and b!=null and c!=null and dig!=null,"Render fixture buildings place")
	if a==null or b==null or c==null or dig==null:
		quit(1)
		return
	w.frontier.connect_furnaces(w,c,a.id,b.id)
	w.assign(w.settlers[0],"Work",a.id)
	w.Needs.interrupt(w,w.settlers[0],"sleep")
	var cart:=w.Carts.create(w,Vector2i(66,54))
	app.simulation.publish()
	app._sync_snapshot()
	app.view.refresh_buildings()
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	app.simulation.publish()
	app._sync_snapshot()
	app._select("building",a.id)
	expect(app.live_details.text.contains("Staff  1 / 2 (0 working)") and not app.live_details.text.contains("Position"),"Building inspector counts sleeping staff and hides coordinates")
	await capture("01-excavation-and-furnaces",Vector3(135,0,112),65)
	app.simulation.publish()
	app._sync_snapshot()
	app._select("excavation",0)
	await capture("02-pit-detail",Vector3(143,-1,105),24)
	app.simulation.publish()
	app._sync_snapshot()
	app._select("cart",cart.id)
	await capture("03-cart",w.Carts.position(cart),20)
	for button in app.inspector.find_children("*","Button",true,false):
		if button.text=="Assign driver":
			button.pressed.emit()
			break
	expect(int(cart.driver)==w.settlers[0].id,"Cart inspector assigns chosen driver")
	app.simulation.publish()
	app._sync_snapshot()
	app._select("settler",w.settlers[0].id)
	expect(app.selected_kind=="cart","Selecting linked driver selects cart controls")
	var released:=false
	for button in app.inspector.find_children("*","Button",true,false):
		if button.text=="Release settler":
			button.pressed.emit()
			released=true
			break
	expect(released and int(cart.driver)<0 and w.settlers[0].cart_id<0,"Release settler button unlinks driver")
	app.simulation.publish()
	app._sync_snapshot()
	app._select("ruin",0)
	await capture("04-western-ruin",Definitions.tile_center(w.Frontier.RUIN),35)
	w.elapsed=11*86400
	w.frontier.tick(w)
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	app.simulation.publish()
	app._sync_snapshot()
	app._refresh_summary()
	expect(app.roster.buttons.size()==23 and app.view.people_nodes.size()==23,"New refugees appear in world and roster")
	for s in w.settlers:
		if s.job=="Idle": expect(app.roster.buttons[s.id].text.ends_with("(idle)"),"Idle roster suffix updates live")
	app._show_overview()
	await capture("05-western-annex",Vector3(-35,0,145),135)
	print("FRONTIER_RENDER_TESTS: %d failures"%failures)
	quit(1 if failures else 0)
