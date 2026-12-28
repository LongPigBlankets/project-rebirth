extends SceneTree
## Exercise real commands and save/load, then check every wreck.
const Frontier=preload("res://scripts/frontier.gd")
const Factory=Frontier.Factory
const Streets=Frontier.District.Streets
const SAVE:="res://test-results/wreck-salvage-test.json"
var checks:=0
var failures:=0

func check(ok:bool,what:String) -> void:
	checks+=1
	if not ok:
		push_error(what)
		failures+=1

func _init():
	run.call_deferred()

func run() -> void:
	DirAccess.make_dir_recursive_absolute("res://test-results")
	var w:=WorldState.new()
	w.create_map(812)
	w.needs_enabled=false
	# The local Storage in this scenario belongs to an established settlement.
	w.frontier.station=Frontier.Station.restore({"delivered":Frontier.Station.BILL,"seconds":Frontier.Station.DURATION,"claimed":true})
	var survivor:=w.settlers[2]
	var driver:=w.settlers[0]
	w._empty_hands(survivor)
	w._empty_hands(driver)
	check(w.place_building("storage",Streets.ORIGIN+Vector2i(91,86),0,true)!=null,"Storage south of the depot")
	var lorry:Dictionary=Frontier.RUINS[64]
	var full:=Factory.total(lorry.stock)
	var cart:=w.Carts.create(w,lorry.dock,"pickup")
	driver.position=w.Carts.position(cart)
	check(w.Carts.assign_driver(w,cart,driver),"Assign a driver")
	driver.path.clear()
	driver.driving=true
	check(w.Carts.order(w,cart,lorry.dock,false),"Set manual return point at the wreck")
	cart.fuel_metres=800.
	# A newly assigned driver starts on automatic haulage. The player's
	# Send to wreck order sets the return site for repeated salvage runs.
	check(w.Carts.order(w,cart,lorry.dock,true),"Dispatch to the wreck")
	var session:=SimulationSession.new(w)
	var load_args:={"cart":cart.id,"ruin":64,"section":"vehicle","all":true}
	check(not session.submit("factory_collect",load_args).ok,"No loading before survey")
	check(not session.submit("factory_damage",{"ruin":64,"level":2}).ok,"No foundation on a wreck")
	check(not w.frontier.recover_ruin(w,driver,64),"No driver survey")
	survivor.position=Definitions.tile_center(Frontier.ruin_approach(64)+Vector2i.RIGHT)
	check(session.submit("recover_ruin",{"ruin":64,"settler":survivor.id}).ok,"Survey order")
	check(Factory.surveys(lorry,w.frontier).is_empty(),"No remote salvage")
	w.Movement.advance(w,150.)
	w.frontier.tick(w)
	check(Factory.surveys(lorry,w.frontier)==["vehicle"],"Survey on arrival")
	check(not w.frontier.recover_ruin(w,survivor,64),"No duplicate survey")
	var hand:={"settler":survivor.id,"ruin":64,"section":"vehicle","good":"diesel"}
	check(not session.submit("factory_collect",hand).ok,"Diesel requires vehicle")
	hand.good="wire"
	check(not session.submit("factory_collect",hand).ok,"Dismantle the vehicle first")
	survivor.skills.mechanical=5
	check(session.submit("factory_dismantle",{"settler":survivor.id,"ruin":64,"section":"vehicle"}).ok,"Dismantle the lorry")
	var taken:int=session.submit("factory_collect",hand).amount
	check(taken>0 and survivor.carried_good=="wire","Recover wire by hand")
	check(Factory.total(Factory.available(lorry,w.frontier))==full-taken,"Hand load deducted")
	cart.cargo.wood=55
	check(not session.submit("factory_collect",load_args).ok,"Cannot mix salvage into wood")
	check(Factory.total(Factory.available(lorry,w.frontier))==full-taken,"Incompatible loading preserves stock")
	cart.cargo={"scrap":55}
	check(session.submit("factory_collect",load_args).amount==5,"Partial load limited by capacity")
	check(not session.submit("factory_collect",load_args).ok,"Full pickup cannot load again")
	check(not w.walkable(lorry.area.position),"Partial wreck blocks lane")
	check(session.save_to(SAVE)==OK and session.load_from(SAVE),"Reload partial wreck")
	w=session._world
	cart=w.Carts.get_cart(w,int(cart.id))
	check(Definitions.world_tile(w.Carts.position(cart))==lorry.dock,"Vehicle remains beside wreck")
	check(Factory.total(Factory.available(lorry,w.frontier))==full-5-taken,"Partial stock survives")
	check(Factory.total(Factory.available(Frontier.RUINS[67],w.frontier))==Factory.total(Frontier.RUINS[67].stock),"Other lorry independent")
	check(w.Carts.count(cart)==60,"Cargo survives reload")
	w.Carts.tick(w)
	for i in 80:
		w.Movement.advance(w,30.)
		w.Carts.tick(w)
		if Factory.parked(lorry,w,cart): break
	check(w.Carts.count(cart)==0 and Factory.parked(lorry,w,cart),"Unload at Storage and return to wreck")
	for trip in lorry.stock.vehicle.size():
		cart.fuel_metres=1000.
		var result:=session.submit("factory_collect",load_args)
		check(result.ok and cart.cargo.size()==1,"One good per wreck trip")
		if not result.ok or Factory.total(Factory.available(lorry,w.frontier))==0: break
		check(not w.walkable(lorry.area.position),"Lane blocked until final load")
		check(session.submit("cart_unload",{"cart":cart.id}).ok,"Request partial unload")
		w.Carts.tick(w)
		for i in 80:
			w.Movement.advance(w,30.)
			w.Carts.tick(w)
			if Factory.parked(lorry,w,cart): break
		check(w.Carts.count(cart)==0 and Factory.parked(lorry,w,cart),"Return after each good")
	check(w.walkable(lorry.area.position) and session.snapshot.walkable(lorry.area.position),"Cleared lane opens")
	check(not session.submit("factory_collect",load_args).ok,"No double loading")
	check(session.save_to(SAVE)==OK and session.load_from(SAVE),"Reload cleared road")
	w=session._world
	check(w.walkable(lorry.area.position) and Factory.total(Factory.available(lorry,w.frontier))==0,"No respawn")
	cart=w.Carts.get_cart(w,int(cart.id))
	cart.mode="unload"
	w.Carts.tick(w)
	for i in 80:
		w.Movement.advance(w,30.)
		w.Carts.tick(w)
		if Factory.parked(lorry,w,cart): break
	for good in lorry.stock.vehicle:
		check(w.stock[good]==lorry.stock.vehicle[good]-(taken if good=="wire" else 0)+(55 if good=="scrap" else 0),"Delivered "+good)
	var restored:=Frontier.new()
	restored.restore({})
	var found:={}
	for id in Streets.WRECKS:
		var site:Dictionary=Frontier.RUINS[id]
		var parts:Dictionary=Frontier.District.vehicle_parts(site.wreck,id)
		check(Factory.available(site,restored).vehicle==parts,"Same parts on every load %d"%id)
		check(parts.has("tyre")!=parts.has("rubber"),"Wrecks yield intact tyres or salvaged rubber")
		check(not (parts.has("motor") and (parts.has("engine") or parts.has("diesel"))),"Electric cars have no engine or diesel %d"%id)
		for good in parts: found[good]=true
		if id==64: continue
		var person:=w.settlers[2]
		person.position=Definitions.tile_center(Frontier.ruin_approach(id))
		check(w.frontier.recover_ruin(w,person,id),"Accepted survey %d"%id)
		person.path.clear()
		w.frontier.tick(w)
		person.skills.mechanical=5
		check(Factory.dismantle(site,w,"vehicle",person).ok,"Dismantle %d"%id)
		var pickup:=w.Carts.get_cart(w,int(cart.id))
		pickup.cargo.clear()
		check(not Factory.collect(site,w,load_args,null,pickup).ok,"Cannot load remotely")
		var pos:=Definitions.tile_center(site.dock)
		pickup.position=[pos.x,0,pos.z]
		w.settlers[0].position=pos
		var recovered:={}
		for trip in site.stock.vehicle.size():
			pickup.cargo.clear()
			var result:=Factory.collect(site,w,load_args,null,pickup)
			check(result.ok and pickup.cargo.size()==1,"Single-good load %d"%id)
			recovered.merge(pickup.cargo)
		check(recovered==site.stock.vehicle,"Correct grade-one cargo %d"%id)
		check(w.walkable(site.area.position),"Clear road %d"%id)
	for good in ["engine","battery","tyre","rubber"]: check(found.has(good),"Some street wrecks hold "+good)
	for crater in Streets.CRATERS:
		check(not w.walkable(Streets.global_rect(crater).position),"Crater stays blocked")
	DirAccess.remove_absolute(SAVE)
	print("WRECK_SALVAGE_TEST ",checks," checks, ",failures," failures")
	quit(1 if failures else 0)
