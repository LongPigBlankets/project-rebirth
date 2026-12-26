extends SceneTree
var checks:=0
var failures:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)
func person(w: WorldState,id: int,tile: Vector2i) -> SettlerData:
	var s:=SettlerData.new()
	s.id=id
	s.position=Definitions.tile_center(tile)
	w.settlers.append(s)
	return s
func worker(w: WorldState,b: BuildingData,id: int) -> SettlerData:
	var s:=person(w,id,b.work_tiles()[0])
	w.assign(s,"Work",b.id)
	s.path.clear()
	return s
func _init() -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	w.create_map()
	expect(w.settlers[2].skills.get("survival")==1,"Third settler starts with Survival")
	expect(w.walkable(Vector2i(-20,51)) and not w.walkable(Vector2i(-20,49)),"Western annex adds exactly a 100m square")
	expect(not w.walkable(Vector2i(70,51)),"Excavation is not a walk-through pit")
	var workshop:=w.place_building("workshop",Vector2i(40,40),0,true)
	var s:=w.settlers[0]
	expect(w.assign(s,"Work",workshop.id),"Worker assigned before sleep")
	w.Needs.interrupt(w,s,"sleep")
	expect(w.staff_counts(workshop)==Vector2i(1,0),"Sleeping worker remains assigned, not actively working")
	# Recovery is physical and once-only; engine is not granted remotely.
	var pile_count:=w.ground_goods.size()
	var survivor:=w.settlers[2]
	expect(w.frontier.recover_ruin(w,survivor),"Survival settler can route to western ruin")
	expect(not w.frontier.ruin_recovered and w.stock.engine==0,"Travelling to ruin does not grant salvage")
	survivor.position=Definitions.tile_center(w.Frontier.RUIN+Vector2i(0,2))
	survivor.path.clear()
	w.frontier.tick(w)
	expect(w.frontier.ruin_recovered and w.ground_goods.size()==pile_count+1 and w.stock.car==1,"Ruin registers a car and exposes diesel as haulable salvage")
	expect(not w.frontier.recover_ruin(w,survivor),"Ruin cannot duplicate salvage")
	expect(w.recipe_unlocked("inspect_engine"),"Ruin recovery unlocks Inspect Engine")
	w.Needs.resume(w,s)
	w.assign(s,"Work",workshop.id)
	s.position=Definitions.tile_center(s.work_tile)
	s.path.clear()
	expect(w.set_recipe(workshop,"dismantle_car"),"Workshop accepts a salvaged car")
	workshop.progress=28800-1
	w._production_tick(workshop)
	expect(w.stock.car==0 and w.stock.engine==1,"Dismantling a car recovers one engine")
	w.set_recipe(workshop,"inspect_engine")
	workshop.progress=28800-60
	w._production_tick(workshop)
	expect(w.stock.engine==1 and w.research.unlocked("motorised_cart"),"Ada inspects without consuming engine, unlocking cart research")
	expect(not Definitions.GOODS.has("engine_knowledge") and not w.stock.has("engine_knowledge"),"Knowledge is a research milestone only")
	expect(w.research.progress("engines_inspected")==1 and not w.recipe_unlocked("inspect_engine"),"Inspection awards knowledge once")
	var start_count:=w.frontier.carts.size()
	w.stock.frame=1; w.stock["diesel@2"]=DataSchema.number(w.stock.get("diesel@2"))+1
	w.set_recipe(workshop,"build_cart")
	workshop.progress=28800-60
	w._production_tick(workshop)
	expect(w.stock.engine==0 and w.frontier.carts.size()==start_count+1,"Build Cart consumes exactly one engine and creates vehicle")
	expect(w.stock.frame==0 and w.frontier.carts.back().fuel_metres==5000,"The cart takes a chassis and leaves with a full tank")
	w.stock.wood=3
	expect(w.set_recipe(workshop,"build_wheelbarrow"),"Wheelbarrow recipe at the rudimentary workshop")
	workshop.progress=14400-60
	w._production_tick(workshop)
	expect(w.stock.wood==0 and w.frontier.carts.back().vehicle_kind=="wheelbarrow","Workshop deploys a barrow for three wood")
	test_wheelbarrow()
	# Each plot is one metre square, excavated one metre per worker-shift.
	w=WorldState.new()
	w.needs_enabled=false
	expect(not w.placement_error("digsite",Vector2i(10,10),0).is_empty(),"Digsite rejects remote placement")
	var dig:=w.place_building("digsite",Vector2i(69,56),0,true)
	expect(dig!=null,"Digsite accepted within five metres of patch")
	s=worker(w,dig,1)
	dig.progress=28800-60
	w._production_tick(dig)
	expect(w.frontier.depths[0]==1 and w.frontier.depths[1]==0,"One 8h shift digs exactly one 1m cube")
	w.frontier.depths.fill(1)
	dig.progress=28800-60
	w._production_tick(dig)
	expect(w.frontier.depths[0]==2,"Second layer exposes hematite at 2m")
	w.set_recipe(dig,"mine_hematite")
	w._production_tick(dig)
	expect(s.need_task=="tool","Mining hematite requires tool pickup")
	s.basic_tool=true
	w.Needs.resume(w,s)
	s.position=Definitions.tile_center(s.work_tile)
	s.path.clear()
	dig.progress=3600-60
	w._production_tick(dig)
	expect(w.ground_goods.size()==1 and w.ground_goods[0].good=="hematite" and w.ground_goods[0].quantity==6,"One worker mines 6 iron ore in an hour")
	# Furnace costs, skills, local buffers and casting.
	w=WorldState.new()
	w.needs_enabled=false
	w.research.record("kiln_seconds",432000-1)
	w.stock.brick=50
	expect(not w.placement_error("furnace",Vector2i(20,20),0).is_empty(),"Furnace locked before five kiln days")
	w.research.record("kiln_seconds",1)
	var a:=w.place_building("furnace",Vector2i(20,20),0)
	var b:=w.place_building("furnace",Vector2i(10,20),0)
	expect(a!=null and b!=null and w.stock.brick==20,"Two furnaces cost thirty bricks")
	a.under_construction=false
	b.under_construction=false
	for site in [a,b]: preload("res://tests/steel_line.gd").stoke(site)
	s=worker(w,a,1)
	w.stock.hematite=20
	w.set_recipe(a,"melt_hematite")
	a.progress=3600-60
	w._production_tick(a)
	expect(w.stock.hematite==8 and w.stock.iron==6 and w.stock.slag==6,"Twelve ore melt to six iron and six slag")
	w.stock.hematite=15
	w.set_recipe(a,"preheat_hematite")
	a.progress=3600-60
	w._production_tick(a)
	expect(a.status=="Requires Metallurgy" and w.stock.hematite==15,"Unskilled worker cannot preheat")
	s.skills.metallurgy=1
	w._production_tick(a)
	expect(w.stock.hematite==3 and a.inventory_buffers.molten_hematite==12 and w.stock.molten_hematite==0,"Preheat produces local, not global, molten buffer")
	for i in range(60): w.frontier.tick(w)
	expect(a.inventory_buffers.molten_hematite==12 and b.inventory_buffers.get("molten_hematite",0)==0,"Each furnace keeps its molten stock")
	worker(w,b,2)
	w.set_recipe(a,"cast_hematite")
	a.progress=28800-60
	w._production_tick(a)
	expect(w.stock.iron==7 and is_equal_approx(a.inventory_buffers.molten_hematite,9),"Cast consumes three local molten to make one iron")
	s.skills.erase("metallurgy")
	w.stock.hematite=20
	s.furnace_seconds=160*3600-60
	s.skill_practice.metallurgy={"solo":160.0-1.0/60.0}
	w.practice_jobs.clear()
	w.set_recipe(a,"melt_hematite")
	w._production_tick(a)
	w.Skills.finish_tick(w)
	expect(not s.skills.has("metallurgy"),"Metallurgy award waits for midnight")
	w.Skills.midnight(w)
	expect(s.skills.get("metallurgy")==1,"160 productive hours teach Metallurgy")
	w.elapsed=11*86400-60
	w.frontier.tick(w)
	expect(not w.frontier.refugees_arrived,"No refugees before day twelve")
	w.elapsed+=60
	w.frontier.tick(w)
	expect(w.settlers.size()==5 and w.frontier.refugees_arrived,"Three refugees arrive at start of day twelve")
	w.frontier.tick(w)
	expect(w.settlers.size()==5,"Day twelve event fires only once")
	w.save_to("/private/tmp/rebirth-frontier-save.json")
	var loaded:=WorldState.load_from("/private/tmp/rebirth-frontier-save.json")
	expect(loaded!=null and loaded.frontier.refugees_arrived and loaded.settlers[0].furnace_seconds==s.furnace_seconds,"Frontier and training progress survive save/load")
	# Simultaneous kiln operation contributes wall-clock time per building.
	w=WorldState.new()
	w.needs_enabled=false
	var kiln_a:=w.place_building("kiln",Vector2i(20,20),0,true)
	var kiln_b:=w.place_building("kiln",Vector2i(10,20),0,true)
	worker(w,kiln_a,1)
	worker(w,kiln_b,2)
	w.stock.clay=24; kiln_a.inventory_buffers.heat=1.; kiln_b.inventory_buffers.heat=1.
	w.research.record("kiln_seconds",432000-120)
	w._production_tick(kiln_a)
	expect(not w.research.unlocked("basic_furnace"),"One remaining kiln-minute is not rounded up")
	w._production_tick(kiln_b)
	expect(w.research.unlocked("basic_furnace"),"Two active kilns contribute two minutes in one shared minute")
	_test_cart()
	print("FRONTIER_TESTS: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)

func _test_cart() -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	var storage:=w.place_building("storage",Vector2i(20,20),0,true)
	var cart:=w.Carts.create(w,storage.entrance_tile())
	var s:=person(w,100,storage.entrance_tile())
	expect(w.Carts.assign_driver(w,cart,s),"Cart accepts one driver")
	w.stock.diesel=2
	expect(w.Carts.driving_budget(w,s,10)==0 and w.stock.diesel==2,"Stale diesel cannot fuel a motorised cart")
	w.stock["diesel@2"]=2
	w.Carts.tick(w)
	expect(s.driving and is_equal_approx(s.walking_speed(),0.3),"Cart drives at five times unencumbered speed")
	expect(not w.assign(s,"wood"),"Linked driver cannot silently abandon cart")
	w.Carts.order(w,cart,Vector2i(30,30),true)
	var before:=s.position
	w.Movement.advance(w,10)
	expect(is_equal_approx(s.animation_distance,3) and is_equal_approx(cart.fuel_metres,1997) and w.stock["diesel@2"]==0,"Ten seconds driving moves three metres and consumes three metres of fuel range")
	# Reserve 1000m per fuel unit and charge every travelled metre.
	w.Carts.record_travel(w,s,997)
	s.position=Definitions.tile_center(storage.entrance_tile())
	expect(is_equal_approx(w.Carts.driving_budget(w,s,10),10) and w.stock["diesel@2"]==0,"A second fuel unit is loaded only after the first kilometre")
	w.Carts.release(w,cart)
	expect(s.cart_id<0 and not s.driving and w.assign(s,"wood"),"Release settler restores ordinary jobs and speed")
	w.Carts.assign_driver(w,cart,s)
	s.position=w.Carts.position(cart)
	s.path.clear()
	w.Carts.tick(w)
	expect(w.Carts.order(w,cart,Definitions.world_tile(s.position),true),"Assign return site instead of auto-hauling")
	var hauler:=person(w,101,Definitions.world_tile(s.position)+Vector2i(1,0))
	hauler.carried_good="wood"
	hauler.carried_amount=2
	cart.cargo.wood=19
	var target:=w.Carts.delivery_target(w,hauler)
	w.Carts.deposit(w,hauler,target)
	expect(w.Carts.count(cart)==20 and hauler.carried_amount==1,"Cart capacity is exactly twenty; excess stays with hauler")
	w.Carts.tick(w)
	expect(cart.mode=="unload","Full cart automatically returns to Storage")
	var total: float=w.stock.wood
	w.advance(3600)
	expect(w.stock.wood==total+20 and w.Carts.count(cart)==1 and hauler.carried_amount==0 and cart.mode=="site","Cart unloads twenty once, returns and receives remaining unit from hauler")
	w.save_to("/private/tmp/rebirth-cart-save.json")
	var loaded:=WorldState.load_from("/private/tmp/rebirth-cart-save.json")
	expect(loaded.frontier.carts.size()==1 and is_equal_approx(loaded.frontier.carts[0].fuel_metres,cart.fuel_metres),"Cart cargo, driver and fractional fuel range persist")
	# Stop exactly when fuel runs out; physical fuel delivery can rescue a full cart.
	s.position=Definitions.tile_center(Vector2i(40,40))
	s.path.clear()
	cart.position=[s.position.x,0,s.position.z]
	cart.fuel_metres=0
	cart.cargo={"wood":20}
	w.Carts.order(w,cart,Vector2i(45,40),true)
	var stopped:=s.position
	w.Movement.advance(w,60)
	expect(s.position==stopped,"Out-of-fuel cart cannot move")
	hauler.position=stopped+Vector3(1,0,0)
	hauler.carried_good="diesel"; hauler.carried_grade=2
	hauler.carried_amount=1
	w.Carts.assign_delivery(w,cart,hauler)
	hauler.path.clear()
	w.Carts.tick(w)
	expect(cart.fuel_metres==1000 and hauler.carried_amount==0 and w.Carts.count(cart)==20,"Fuel delivery restarts even a full stranded cart without overfilling cargo")
	w.Needs.interrupt(w,s,"water")
	expect(not s.driving and s.cart_id==cart.id,"Needs break parks cart without releasing its driver")
	w.Needs.resume(w,s)
	expect(s.job=="Cart" and s.cart_id==cart.id,"Driver returns to linked cart after needs break")
	var empty:=w.Frontier.new()
	empty.restore({"depths":[null],"carts":[null,{"id":1,"position":null,"cargo":{"wood":90,"diesel":null},"fuel_metres":null}]})
	expect(empty.depths[0]==0 and w.Carts.count(empty.carts[0])==20 and empty.carts[0].fuel_metres==0,"Optional frontier fields are null-safe and cargo clamps to twenty")
	empty.restore({"carts":[{"id":1,"vehicle_kind":"cart","cargo":{"wood":30,"wire@2":20}}]})
	var old_cart:Dictionary=empty.carts[0]
	expect(w.Carts.count(old_cart)==50 and w.Carts.load_cargo(old_cart,"wood",1)==0,"Legacy cart keeps cargo without accepting extra units")
	old_cart.cargo.clear()
	expect(w.Carts.load_cargo(old_cart,"wood",50)==20,"Legacy cart uses new limit after unloading")

	empty.restore({"carts":[{"id":2,"vehicle_kind":"pickup","cargo":{"transformer":2}}]})
	var loaded_pickup:Dictionary=empty.carts[0]
	expect(w.Carts.weight(loaded_pickup)==100 and w.Carts.load_cargo(loaded_pickup,"transformer",1)==0,"Keep older transformer loads until unloading")
	loaded_pickup.cargo.clear()
	expect(w.Carts.load_cargo(loaded_pickup,"transformer",2)==1,"Only one new transformer fits a pickup")

	for kind in ["pickup","lorry","cart","wheelbarrow"]:
		var limit:int={"pickup":120,"lorry":2000,"cart":40,"wheelbarrow":12}[kind]
		empty.restore({"carts":[{"id":1,"vehicle_kind":kind,"cargo":{"printed_circuit_board":1,"printed_circuit_board@2":limit-1}}]})
		var saved:=empty.to_dict().duplicate(true)
		empty.restore(saved)
		expect(w.Carts.count(empty.carts[0])==limit and w.Carts.full(empty.carts[0]),kind+" restores a full load of circuit boards")
	empty.restore({"carts":[{"id":1,"vehicle_kind":"lorry","cargo":{"motor":800,"motor@2":200}}]})
	var motors:Dictionary=empty.carts[0]
	expect(w.Carts.count(motors)==1000 and w.Carts.load_cargo(motors,"motor",1)==0,"Keep a legacy motor load for unloading")
	motors.cargo.clear()
	expect(w.Carts.load_cargo(motors,"motor",1000)==85,"After unloading only 85 full-size motors fit")
	empty.restore({"carts":[{"id":1,"vehicle_kind":"lorry","cargo":{"wire":200}}]})
	expect(w.Carts.load_cargo(empty.carts[0],"wire",1000)==800,"An old full lorry can take another 800 units")
	empty.restore({"carts":[{"id":1,"vehicle_kind":"lorry","cargo":{"transformer":20}}]})
	var legacy_lorry:Dictionary=empty.carts[0]
	expect(w.Carts.count(legacy_lorry)==20 and w.Carts.full(legacy_lorry),"Keep older twenty-transformer loads for unloading")
	legacy_lorry.cargo.clear()
	expect(w.Carts.load_cargo(legacy_lorry,"transformer",20)==14,"After unloading only fourteen full-size transformers fit")
	empty.restore({"carts":[{"id":1,"vehicle_kind":"lorry","cargo":{"transformer":201}}]})
	expect(w.Carts.count(empty.carts[0])==20,"Larger capacity does not expand the old unit-limit exception")
	empty.restore({"carts":[{"id":1,"vehicle_kind":"cart","cargo":{"wood":19,"printed_circuit_board":1}}]})
	var mixed:Dictionary=empty.carts[0]
	expect(w.Carts.weight(mixed)==19.5 and w.Carts.room_for(mixed,"wood")==0 and w.Carts.room_for(mixed,"printed_circuit_board")==1,"Half a weight unit remains available to boards only")

func test_wheelbarrow() -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	w.stock["diesel@2"]=0
	var storage:=w.place_building("storage",Vector2i(20,20),0,true)
	var tile:=storage.entrance_tile()+Vector2i.DOWN*4
	var barrow:=w.Carts.create(w,tile,"wheelbarrow")
	var pusher:=person(w,100,tile)
	var helper:=person(w,101,tile+Vector2i.RIGHT)
	expect(w.Carts.assign_driver(w,barrow,pusher),"Assign wheelbarrow")
	w.Carts.tick(w)
	expect(w.Carts.order(w,barrow,tile,true),"Assign wheelbarrow return site")
	expect(pusher.pushing and pusher.walking_speed()==SettlerData.CARRY_SPEED,"Walking pace")
	helper.carried_good="diesel"; helper.carried_grade=2
	helper.carried_amount=2
	expect(w.Carts.assign_delivery(w,barrow,helper),"Accept fuel as ordinary goods")
	helper.position=pusher.position+Vector3.RIGHT*1.1
	helper.path.clear()
	w.Carts.tick(w)
	expect(barrow.cargo.get("diesel@2")==2 and barrow.fuel_metres==0,"No fuel consumed by barrow")
	expect(w.Carts.load_cargo(barrow,"wood",10)==4 and w.Carts.count(barrow)==6,"Six units separate from personal capacity")
	var restored:=w.Frontier.new()
	restored.restore(w.frontier.to_dict().duplicate(true))
	var saved:Dictionary=restored.carts[0]
	expect(saved.vehicle_kind=="wheelbarrow" and saved.cargo==barrow.cargo and w.Carts.capacity(saved)==6,"Wheelbarrow survives save boundary")
	var wood:float=w.stock.wood
	w.Carts.tick(w)
	for step in 24:
		w.Movement.advance(w,30)
		w.Carts.tick(w)
		if barrow.mode=="site" and pusher.path.is_empty(): break
	expect(barrow.cargo.is_empty() and w.stock.wood==wood+4 and w.stock["diesel@2"]==2,"Full barrow reaches Storage without fuel")
	expect(barrow.distance_driven>0 and pusher.position.distance_to(Definitions.tile_center(tile))<1.2,"Returns to worksite on foot")
	w.Carts.release(w,barrow)
	expect(not pusher.pushing and pusher.carry_capacity("wood")==2,"Release restores ordinary movement and two-unit load")
