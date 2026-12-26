extends SceneTree
## Run headless for gameplay or with a renderer for the live salvage sequence.
const Factory := preload("res://scripts/factory_salvage.gd")
const Mill := preload("res://scripts/textile_mill.gd")
const SAVE := "res://test-results/mill-test.json"
var checks := 0
var failures := 0
var app
var camera: Camera3D

func _init() -> void:
	run.call_deferred()

func expect(ok: bool, what: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(what)

func publish() -> void:
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()

func capture(tag: String) -> void:
	if not camera: return
	for label in app.view.find_children("*","Label3D",true,false): label.visible=false
	app.view.selection.visible=false
	var center: Vector3 = app.state.Frontier.ruin_center(Mill.ID)+Vector3.UP*4.05
	camera.size=23.3
	camera.position=center+Vector3(.36,.61,1).normalized()*34
	if tag=="loading":
		center.z+=7
		camera.position=center+Vector3(.79,.78,1).normalized()*30
		camera.size=34.0
	camera.look_at(center)
	for i in 6: await process_frame
	RenderingServer.force_draw(false)
	var path := "res://test-results/textile_mill_"+tag+".jpg"
	expect(root.get_texture().get_image().save_jpg(path,.94)==OK,"Capture "+tag)

func travel(w: WorldState, cart: Dictionary) -> bool:
	for i in range(100):
		if Factory.parked(Mill.SITE,w,cart): return true
		w.Movement.advance(w,30)
		w.Carts.tick(w)
	return false

func test_round_trips(kind: String) -> void:
	var w := WorldState.new()
	w.needs_enabled=false
	var store:=w.place_building("storage",Mill.AREA.position+Vector2i(3,11),0,true)
	var start:=store.entrance_tile()
	var cart:=w.Carts.create(w,start,kind)
	var driver:=SettlerData.new()
	driver.id=w.next_id
	w.next_id+=1
	driver.position=Definitions.tile_center(start)
	w.settlers.append(driver)
	w.stock["diesel@2"]=25
	var before:=w.stock.duplicate()
	expect(w.Carts.assign_driver(w,cart,driver),"Assign driver")
	w.Carts.tick(w)
	var args:={"cart":int(cart.id),"section":"stores","all":true}
	w.frontier.mill_surveyed.assign(Mill.STOCK.keys())
	w.frontier.dismantled[str(Mill.ID)]=Mill.STOCK.keys()
	expect(not Factory.collect(Mill.SITE,w,args,null,cart).ok,"No remote loading")
	expect(w.Carts.order(w,cart,Factory.dock(Mill.SITE,cart),true),"Route to mill")
	var manifest:=preload("res://tests/salvage_manifest.gd").new(Mill.STOCK,kind)
	var trips:=0
	while Factory.total(w.frontier.mill_stock)>0 and trips<manifest.trips:
		if not travel(w,cart):
			expect(false,"Could not park "+kind+" mode "+str(cart.mode))
			return
		var result:=Factory.collect(Mill.SITE,w,args,null,cart)
		expect(result.ok and manifest.accept(cart.cargo,result.amount),"Full or final load of one good")
		if not result.ok: return
		expect(not Factory.collect(Mill.SITE,w,args,null,cart).ok,"No double load")
		cart.mode="unload"
		expect(not Factory.parked(Mill.SITE,w,cart),"Cannot load during unload")
		if not travel(w,cart):
			expect(false,"Return trip failed for "+kind)
			return
		trips+=1
		expect(w.Carts.count(cart)==0,"Reaches storage and empties")
	expect(trips==manifest.trips and trips>=2,"Trip count")
	for group in Mill.STOCK.values():
		for good in group:
			expect(w.stock[good]==before[good]+group[good],"Conserved "+good)
	print(kind," delivered all goods in ",trips," loads")

func run() -> void:
	DirAccess.make_dir_recursive_absolute("res://test-results")
	app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	app.set_process(false)
	app.ui.hide()
	await process_frame
	var w: WorldState=app.simulation._world
	w.needs_enabled=false
	w.elapsed=10.25*Definitions.SECONDS_PER_HOUR
	var survivor:=w.settlers[2]
	w._empty_hands(survivor)
	publish()
	if DisplayServer.get_name()!="headless":
		app.view.update_lighting(1)
		camera=Camera3D.new()
		root.add_child(camera)
		camera.projection=Camera3D.PROJECTION_ORTHOGONAL
		camera.current=true
	app._select("ruin",Mill.ID)
	var panel=app.inspector.get_node("ShopInventory")
	var model: Node3D=app.view.frontier_view.mill_model
	expect(app.live_details.text.contains("4000"),"Inspector shows initial inventory")
	expect(Factory.total(w.frontier.mill_stock)==4000,"Initial quantity")
	expect(w.frontier.mill_stock.stores.silk==20,"Recovered silk in fabric stores")
	expect(model.get_parent().name=="RuinedTextileMill","Scene installed")
	for mesh in model.find_children("*","MeshInstance3D",true,false):
		var bounds: AABB=mesh.get_aabb()
		expect(bounds.position.x>=-15 and bounds.end.x<=15 and bounds.position.z>=-9 and bounds.end.z<=9,"Bounds "+mesh.name)
		expect(mesh.visibility_range_begin==app.view.frontier_view.DETAIL_RANGES[mesh.name.get_slice("_",1)].x,"LOD "+mesh.name)
	for x in range(Mill.AREA.position.x,Mill.AREA.end.x):
		for y in range(Mill.AREA.position.y,Mill.AREA.end.y): expect(not w.walkable(Vector2i(x,y)),"Occupied footprint")
	expect(not w.frontier.recover_ruin(w,w.settlers[0],Mill.ID),"Survival required")
	for kind in ["pickup","cart","lorry"]:
		var dock:=Factory.dock(Mill.SITE,{"vehicle_kind":kind})
		expect(w.walkable(dock) and not w.frontier.placement_error(w,"tent",dock,0,-1).is_empty(),"Keep bay clear")
	survivor.skills.mechanical=5
	await capture("intact")
	for i in Mill.STOCK.size():
		var section: String=Mill.STOCK.keys()[i]
		panel.sections.select(i)
		panel.refresh()
		panel.survey.pressed.emit()
		expect(survivor.work_tile==Factory.door(Mill.SITE,section),"Approach "+section)
		expect(not w.frontier.recover_ruin(w,survivor,Mill.ID,section),"Order not duplicated")
		expect(section not in w.frontier.mill_surveyed,"No remote survey")
		for step in 400:
			w.advance(Definitions.TICK)
			if section in w.frontier.mill_surveyed: break
		expect(section in w.frontier.mill_surveyed,"Survey "+section)
		publish()
		panel.refresh()
		if section!="stores":
			expect(panel.dismantle.visible and not panel.dismantle.disabled,"Ready to dismantle "+section)
			panel.dismantle.pressed.emit()
			expect(section in Factory.dismantled(Mill.SITE,w.frontier) and not panel.dismantle.visible,"Dismantled "+section)
		else: expect(not panel.dismantle.visible,"Loose goods need no dismantling")
		if section=="drives":
			var heavy: Dictionary=app._command("factory_collect",{"ruin":Mill.ID,"settler":survivor.id,"section":section,"good":"motor"})
			expect(not heavy.ok and w.frontier.mill_stock.drives.motor==32,"Vehicle required for motor")
		if section=="stores":
			panel.hand.pressed.emit()
			expect(w.frontier.mill_stock.stores.fabric==798 and survivor.carried_amount==2,"Hand load")
	expect(not w.frontier.ruin_recovered and not w.recipe_unlocked("inspect_engine"),"Garage separate")
	var storage:=w.place_building("storage",Mill.AREA.position+Vector2i(3,11),0,true)
	expect(storage!=null,"Accessible storage near the lane")
	w.stock["diesel@2"]=25
	var driver:=w.settlers[0]
	var cart:=w.Carts.create(w,Factory.dock(Mill.SITE,{"vehicle_kind":"lorry"})+Vector2i.DOWN*4,"lorry")
	driver.position=w.Carts.position(cart)
	cart.fuel_metres=900
	expect(w.Carts.assign_driver(w,cart,driver),"Assign mill vehicle")
	w.Carts.tick(w)
	publish()
	app._select("ruin",Mill.ID)
	panel=app.inspector.get_node("ShopInventory")
	panel.dispatch.pressed.emit()
	expect(travel(w,cart),"Inspector dispatch")
	publish()
	panel.sections.select(1)
	panel.refresh()
	panel.goods.select(0)
	panel.refresh()
	expect(not panel.load_one.disabled,"Vehicle ready in inspector")
	panel.load_one.pressed.emit()
	expect(cart.cargo.get("motor")==32 and not model.get_node("Drive1").visible,"Motors removed")
	expect(model.get_node("Engine1").visible,"Engines still visible")
	if camera:
		app.ui.show()
		await capture("inspector")
		app.ui.hide()
	var first:=Factory.total(w.frontier.mill_stock)
	expect(first==3966,"Two distinct collections")
	expect(w.frontier.shop_surveyed.is_empty() and Factory.total(w.frontier.shop_stock)==2000,"Independent factory inventories")
	w.frontier.shop_stock.tools.tool=23
	w.frontier.shop_surveyed.append("tools")
	expect(w.save_to(SAVE)==OK,"Save in progress")
	var restored:=WorldState.load_from(SAVE)
	if restored:
		expect(Factory.total(restored.frontier.mill_stock)==3966,"Restore remaining")
		expect(restored.frontier.shop_stock.tools.tool==23 and restored.frontier.shop_surveyed==["tools"],"Retain the other factory")
		expect(restored.frontier.mill_surveyed.size()==4,"Restore surveys")
		expect(restored.Carts.get_cart(restored,int(cart.id)).cargo.get("motor")==32,"Restored cargo")
	else: expect(false,"Can reload")
	cart.mode="unload"
	expect(travel(w,cart),"Deliver motors before changing goods")
	for section in ["drives","switches","stores","maintenance"]:
		for n in 33:
			var result: Dictionary=app._command("factory_collect",{"ruin":Mill.ID,"cart":int(cart.id),"section":section})
			if not result.ok: break
			if section=="drives" and n==0:
				publish()
				await capture("loading")
			cart.mode="unload"
			if not travel(w,cart):
				expect(false,"Delivery on playable map")
				break
		if section=="drives":
			publish()
			expect(not model.get_node("Loom1").visible and model.get_node("Fabric1").visible,"Partially cleared mill")
			await capture("partial")
	publish()
	expect(Factory.total(w.frontier.mill_stock)==0 and Mill.ID in w.frontier.recovered_houses,"Complete")
	for child in model.get_children():
		expect(child.visible==(child.name.begins_with("Shell_") or child.name in ["WestPitch","CentrePitch","EastPitch","Services","Overgrowth"]),"Only fixed structure and vegetation remain "+child.name)
	expect(not w.frontier.recover_ruin(w,survivor,Mill.ID),"No repeat salvage")
	await capture("cleared")
	expect(w.save_to(SAVE)==OK,"Save empty mill")
	var empty:=WorldState.load_from(SAVE)
	expect(empty!=null and Factory.total(empty.frontier.mill_stock)==0,"Empty stays empty")
	var legacy: Dictionary=JSON.parse_string(FileAccess.get_file_as_string(SAVE))
	legacy.frontier.ruin_count=11
	legacy.frontier.recovered_houses=[2]
	legacy.frontier.erase("mill_stock")
	legacy.frontier.erase("mill_surveyed")
	var file:=FileAccess.open(SAVE,FileAccess.WRITE)
	file.store_string(JSON.stringify(legacy))
	file.close()
	var old:=WorldState.load_from(SAVE)
	expect(old!=null and Factory.total(old.frontier.mill_stock)==4000 and old.frontier.recovered_houses==[2] and old.frontier.shop_stock.tools.tool==23,"Upgrade legacy save")
	if old:
		old.settlers[0].position=old.Frontier.ruin_center(Mill.ID)
		old.frontier.preserve_occupied_sites(old,11)
		expect(Mill.ID in old.frontier.omitted_houses,"Occupied site omitted")
	DirAccess.remove_absolute(SAVE)
	for kind in ["pickup","lorry"]: test_round_trips(kind)
	if camera: camera.queue_free()
	app.queue_free()
	for i in 8: await process_frame
	print("TEXTILE_MILL_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
