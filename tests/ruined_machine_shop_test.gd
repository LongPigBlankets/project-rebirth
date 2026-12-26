extends SceneTree
## Run headless for gameplay or with a renderer for the live salvage sequence.
const Shop := preload("res://scripts/machine_shop.gd")
const SAVE := "res://test-results/shop-test.json"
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
	var center: Vector3 = app.state.Frontier.ruin_center(Shop.ID)+Vector3.UP*2.84
	camera.size=14.4
	camera.position=center+Vector3(.39,.79,1).normalized()*25
	if tag=="loading":
		center.z+=7
		camera.position=center+Vector3(1,.94,.54).normalized()*30
		camera.size=24.0
	camera.look_at(center)
	for i in 6: await process_frame
	RenderingServer.force_draw(false)
	var path := "res://test-results/machine_shop_"+tag+".jpg"
	expect(root.get_texture().get_image().save_jpg(path,.94)==OK,"Capture "+tag)

func travel(w: WorldState, cart: Dictionary) -> bool:
	for i in range(100):
		if Shop.parked(w,cart): return true
		w.Movement.advance(w,30)
		w.Carts.tick(w)
	return false

func test_round_trips(kind: String) -> void:
	var w := WorldState.new()
	w.needs_enabled=false
	var store:=w.place_building("storage",Shop.AREA.position+Vector2i(-3,7),0,true)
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
	var args:={"cart":int(cart.id),"section":"tools","all":true}
	w.frontier.shop_surveyed.assign(Shop.STOCK.keys())
	w.frontier.dismantled[str(Shop.ID)]=Shop.STOCK.keys()
	expect(not Shop.collect(w,args,null,cart).ok,"No remote loading")
	expect(w.Carts.order(w,cart,Shop.dock(cart),true),"Route to shop")
	var manifest:=preload("res://tests/salvage_manifest.gd").new(Shop.STOCK,kind)
	var trips:=0
	while Shop.total(w.frontier.shop_stock)>0 and trips<manifest.trips:
		if not travel(w,cart):
			expect(false,"Could not park "+kind+" mode "+str(cart.mode))
			return
		var result:=Shop.collect(w,args,null,cart)
		expect(result.ok and manifest.accept(cart.cargo,result.amount),"Full or final load of one good")
		if not result.ok: return
		expect(not Shop.collect(w,args,null,cart).ok,"No double load")
		cart.mode="unload"
		expect(not Shop.parked(w,cart),"Cannot load during unload")
		if not travel(w,cart):
			expect(false,"Return trip failed for "+kind)
			return
		trips+=1
		expect(w.Carts.count(cart)==0,"Reaches storage and empties")
	expect(trips==manifest.trips and trips>=2,"Trip count")
	var totals:={}
	for group in Shop.STOCK.values():
		for good in group:
			totals[good]=totals.get(good,0)+group[good]
	for good in totals:
		expect(w.stock[good]==before[good]+totals[good],"Conserved "+good)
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
	app._select("ruin",Shop.ID)
	var panel=app.inspector.get_node("ShopInventory")
	var model: Node3D=app.view.frontier_view.shop_model
	expect(app.live_details.text.contains("2000"),"Inspector shows initial inventory")
	expect(Shop.total(w.frontier.shop_stock)==2000,"Initial quantity")
	expect(model.get_parent().name=="RuinedMachineShop","Scene installed")
	for mesh in model.find_children("*","MeshInstance3D",true,false):
		var bounds: AABB=mesh.get_aabb()
		expect(bounds.position.x>=-5 and bounds.end.x<=5 and bounds.position.z>=-5 and bounds.end.z<=5,"Bounds "+mesh.name)
		expect(mesh.visibility_range_begin==app.view.frontier_view.DETAIL_RANGES[mesh.name.get_slice("_",1)].x,"LOD "+mesh.name)
	for x in range(Shop.AREA.position.x,Shop.AREA.end.x):
		for y in range(Shop.AREA.position.y,Shop.AREA.end.y): expect(not w.walkable(Vector2i(x,y)),"Occupied footprint")
	expect(not w.frontier.recover_ruin(w,w.settlers[0],10),"Survival required")
	for kind in ["pickup","cart","lorry"]:
		var dock:=Shop.dock({"vehicle_kind":kind})
		expect(w.walkable(dock) and not w.frontier.placement_error(w,"tent",dock,0,-1).is_empty(),"Keep bay clear")
	survivor.skills.mechanical=5
	await capture("intact")
	for i in Shop.STOCK.size():
		var section: String=Shop.STOCK.keys()[i]
		panel.sections.select(i)
		panel.refresh()
		panel.survey.pressed.emit()
		expect(survivor.work_tile==Shop.door(section),"Approach "+section)
		expect(not w.frontier.recover_ruin(w,survivor,Shop.ID,section),"Order not duplicated")
		expect(section not in w.frontier.shop_surveyed,"No remote survey")
		for step in 400:
			w.advance(Definitions.TICK)
			if section in w.frontier.shop_surveyed: break
		expect(section in w.frontier.shop_surveyed,"Survey "+section)
		publish()
		panel.refresh()
		if section in ["beds","bench"]:
			expect(app._command("factory_dismantle",{"ruin":Shop.ID,"settler":survivor.id,"section":section}).ok,"Dismantle "+section)
		if section=="beds":
			var heavy: Dictionary=app._command("shop_collect",{"settler":survivor.id,"section":section,"good":"motor"})
			expect(not heavy.ok and w.frontier.shop_stock.beds.motor==6,"Vehicle required for motor")
		if section=="bin":
			panel.hand.pressed.emit()
			expect(w.frontier.shop_stock.bin.steel==268 and survivor.carried_amount==2,"Hand load")
	expect(not w.frontier.ruin_recovered and not w.recipe_unlocked("inspect_engine"),"Garage separate")
	var storage:=w.place_building("storage",Shop.AREA.position+Vector2i(-3,7),0,true)
	expect(storage!=null,"Accessible storage near the lane")
	w.stock["diesel@2"]=25
	var driver:=w.settlers[0]
	var cart:=w.Carts.create(w,Shop.dock({"vehicle_kind":"lorry"})+Vector2i.DOWN*4,"lorry")
	driver.position=w.Carts.position(cart)
	cart.fuel_metres=900
	expect(w.Carts.assign_driver(w,cart,driver),"Assign shop vehicle")
	w.Carts.tick(w)
	publish()
	app._select("ruin",Shop.ID)
	panel=app.inspector.get_node("ShopInventory")
	panel.dispatch.pressed.emit()
	expect(travel(w,cart),"Inspector dispatch")
	publish()
	panel.sections.select(1)
	panel.refresh()
	panel.goods.select(3)
	expect(not panel.load_one.disabled,"Vehicle ready in inspector")
	panel.load_one.pressed.emit()
	expect(cart.cargo.get("motor")==6 and not model.get_node("Motor1").visible,"Motors removed")
	expect(model.get_node("Engine1").visible,"Engines still visible")
	if camera:
		app.ui.show()
		await capture("inspector")
		app.ui.hide()
	var first:=Shop.total(w.frontier.shop_stock)
	expect(first==1992,"Two distinct collections")
	expect(w.save_to(SAVE)==OK,"Save in progress")
	var restored:=WorldState.load_from(SAVE)
	if restored:
		expect(Shop.total(restored.frontier.shop_stock)==1992,"Restore remaining")
		expect(restored.frontier.shop_surveyed.size()==4,"Restore surveys")
		expect(restored.Carts.get_cart(restored,int(cart.id)).cargo.get("motor")==6,"Restored cargo")
	else: expect(false,"Can reload")
	panel.goods.select(1)
	panel.refresh()
	expect(panel.load_one.disabled and panel.fill.disabled and not panel.unload.disabled,"Unload motors before changing goods")
	var rejected:Dictionary=app._command("shop_collect",{"cart":int(cart.id),"section":"beds","good":panel.goods.get_item_metadata(1)})
	expect(not rejected.ok and rejected.message==w.Carts.UNLOAD_FIRST and cart.cargo=={"motor":6},"Reject selected cargo without changing load")
	cart.mode="unload"
	expect(travel(w,cart),"Deliver motors before changing goods")
	for section in ["beds","bench","tools","bin"]:
		for n in 24:
			var result: Dictionary=app._command("shop_collect",{"cart":int(cart.id),"section":section})
			if not result.ok: break
			if section=="beds" and n==0:
				publish()
				await capture("loading")
			cart.mode="unload"
			if not travel(w,cart):
				expect(false,"Delivery on playable map")
				break
		if section=="beds":
			publish()
			expect(not model.get_node("Lathe").visible and model.get_node("Wire1").visible,"Partially cleared shop")
			await capture("partial")
	publish()
	expect(Shop.total(w.frontier.shop_stock)==0 and Shop.ID in w.frontier.recovered_houses,"Complete")
	for child in model.get_children():
		expect(child.visible==(child.name.begins_with("Shell_") or child.name=="Overgrowth"),"Only shell and vegetation remain "+child.name)
	expect(not w.frontier.recover_ruin(w,survivor,Shop.ID),"No repeat salvage")
	await capture("cleared")
	expect(w.save_to(SAVE)==OK,"Save empty shop")
	var empty:=WorldState.load_from(SAVE)
	expect(empty!=null and Shop.total(empty.frontier.shop_stock)==0,"Empty stays empty")
	var legacy: Dictionary=JSON.parse_string(FileAccess.get_file_as_string(SAVE))
	legacy.frontier.ruin_count=10
	legacy.frontier.recovered_houses=[2]
	legacy.frontier.erase("shop_stock")
	legacy.frontier.erase("shop_surveyed")
	var file:=FileAccess.open(SAVE,FileAccess.WRITE)
	file.store_string(JSON.stringify(legacy))
	file.close()
	var old:=WorldState.load_from(SAVE)
	expect(old!=null and Shop.total(old.frontier.shop_stock)==2000 and old.frontier.recovered_houses==[2],"Upgrade legacy save")
	if old:
		old.settlers[0].position=old.Frontier.ruin_center(Shop.ID)
		old.frontier.preserve_occupied_sites(old,10)
		expect(Shop.ID in old.frontier.omitted_houses,"Occupied site omitted")
	DirAccess.remove_absolute(SAVE)
	for kind in ["pickup","lorry"]: test_round_trips(kind)
	if camera: camera.queue_free()
	app.queue_free()
	for i in 8: await process_frame
	print("MACHINE_SHOP_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
