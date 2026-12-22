extends SceneTree
const Visual=preload("res://scripts/cargo_visual.gd")
const Skills=preload("res://scripts/skill_progression.gd")
var checks:=0
var failures:=0

func expect(ok:bool,message:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(message)

func person(w:WorldState,tile:Vector2i) -> SettlerData:
	var s:=SettlerData.new()
	s.id=w.next_id
	w.next_id+=1
	s.position=Definitions.tile_center(tile)
	w.settlers.append(s)
	return s

func _init() -> void: run.call_deferred()

func run() -> void:
	clocks()
	reservations()
	meals()
	hauling()
	auto_freight()
	shelters()
	print("DAY_CYCLE_TESTS: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)

func clocks() -> void:
	var w:=WorldState.new()
	w.elapsed=43200
	var s:=person(w,Vector2i(12,12))
	s.manual_wait=true
	s.health=-5
	w.advance(59)
	expect(w.elapsed==43200 and w.pending_seconds==59,"Peace waits for a game minute")
	w.advance(1)
	expect(w.elapsed==43260 and s.food_seconds==86400,"Exactly one continuous update")
	w.advance(1740)
	expect(s.food_seconds==84600 and s.sleep_seconds==84600 and s.water_seconds==19800,"All three half-hour drains")
	expect(s.health==-5,"Health waits for the hour")
	w.advance(1800)
	expect(is_equal_approx(s.health,-5+2.0/24),"Hourly health preserves the daily rate")
	s.skill_practice.cooking={"solo":159.99}
	Skills.record(w,s,"cooking",60)
	Skills.finish_tick(w)
	expect(Skills.level(s,"cooking")==0 and Skills.progress(s,"cooking")==1,"Completed practice waits for midnight")
	w.elapsed=86340
	w.advance(60)
	expect(Skills.level(s,"cooking")==1,"Daily skill award")
	var enemy:=SettlerData.new()
	enemy.id=100
	enemy.position=s.position+Vector3.RIGHT
	w.combat.enemies.append(enemy)
	w.advance(19)
	expect(w.elapsed==86400,"Combat queues partial time")
	w.advance(1)
	expect(w.elapsed==86420 and w.tick_remainder==20,"Combat advances in 20 second steps")
	w.combat.enemies.clear()
	w.advance(40)
	expect(w.elapsed==86460 and w.tick_remainder==0,"Combat exit finishes the current minute")

func reservations() -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	var a:=person(w,Vector2i(10,10))
	var b:=person(w,Vector2i(10,11))
	w.drop_goods("wood",3,Vector2i(16,10))
	expect(w.assign_pickup(a,0) and a.pickup_units==2,"First trip owns two units")
	expect(w.assign_pickup(b,0) and b.pickup_units==1,"Second trip can reserve only the remainder")
	expect(w.Orders.available_pile(w,0)==0 and w.ground_goods[0].quantity==3,"Reserving leaves physical stock at source")
	w.Needs.interrupt(w,a,"food")
	expect(w.Orders.available_pile(w,0)==0,"Need break holds the job")
	expect(w.command_move(a,Vector2i(12,11)) and w.Orders.available_pile(w,0)==2,"New orders release a suspended claim")
	w._add_resource("wood",Vector2i(14,16),1)
	expect(w.assign_resource(a,0) and not w.assign_resource(b,0),"Last extractable unit reserved before walking")
	w.assign(a,"Idle")
	expect(w.assign_resource(b,0) and w.Orders.available_pile(w,0)==3,"Replacing a pickup releases its units")
	a.carried_good="wood"
	b.carried_good="wood"
	a.carried_amount=1
	b.carried_amount=1
	var pickup:=w.Carts.create(w,Vector2i(8,8),"pickup")
	pickup.cargo.wood=59
	expect(w.Carts.assign_delivery(w,pickup,a) and not w.Carts.assign_delivery(w,pickup,b),"Final deck slot assigned once")
	w.assign(a,"Idle")
	expect(w.Carts.assign_delivery(w,pickup,b),"Cancelled deck slot is reusable")
	var store:=w.place_building("storage",Vector2i(20,20),0,true)
	store.inventory_buffers.water=1
	w.stock.water=1
	w.Needs.interrupt(w,a,"water")
	w.Needs.interrupt(w,b,"water")
	expect(a.water_source.get("kind")=="storage" and b.water_source.is_empty(),"One drink cannot attract two claimants")

func meals() -> void:
	var w:=WorldState.new()
	var a:=person(w,w.depot)
	var b:=person(w,w.depot)
	w.stock.berries=1
	w.elapsed=43260
	w.Needs.interrupt(w,a,"food")
	w.Needs.interrupt(w,b,"food")
	expect(a.meal_good=="berries" and b.meal_good=="" and w.stock.berries==0,"Meal is claimed at decision time")
	w.assign(a,"Idle")
	expect(w.stock.berries==1,"Cancelled meal returns to stock")
	a.manual_wait=true
	b.path.clear()
	b.food_seconds=0
	w.Needs.service(w,b)
	expect(b.eating and b.eating_until==46800 and b.food_seconds==0,"12:01 arrival finishes at 13:00")
	var path:="/private/tmp/rebirth-day-meal.json"
	expect(w.save_to(path)==OK,"Save meal")
	var loaded:=WorldState.load_from(path)
	var diner:=loaded.get_settler(b.id)
	expect(diner.eating and diner.eating_until==46800,"Restore in-progress meal")
	loaded.advance(3540)
	expect(not diner.eating and diner.food_seconds==86400 and loaded.stock.berries==0,"Finish exactly once after load")
	w.elapsed=45000
	a.meal_good="berries"
	w.Needs.start_meal(w,a)
	expect(a.eating_until-w.elapsed==1800,"Exact half-hour arrival lasts 30 minutes")

func hauling() -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	var driver:=person(w,Vector2i(10,10))
	var lorry:=w.Carts.create(w,Vector2i(10,10),"lorry")
	lorry.fuel_metres=500
	expect(w.Carts.assign_driver(w,lorry,driver),"Driver accepts vehicle")
	w.advance(60)
	expect(driver.driving,"Driver boards")
	var node:=Node3D.new()
	root.add_child(node)
	Visual.update_vehicle(node,lorry)
	w.drop_goods("water",7,Vector2i(15,10))
	w.drop_goods("wood",2,Vector2i(17,10))
	expect(not w.Carts.compatible(lorry,"steam") and not w.Carts.compatible(lorry,"hot_water"),"Pipe utilities are never road cargo")
	var spec:Dictionary=Definitions.GOODS.water
	var previous:Array=spec.allowed_transport
	spec.allowed_transport=["pipe"]
	expect(not w.assign_pickup(driver,0) and driver.loose_target<0 and lorry.mode=="manual","A pipe-only liquid cannot be claimed by a lorry")
	spec.allowed_transport=["lorry","pipe"]
	expect(not Definitions.can_transport("water","pickup") and not Definitions.can_transport("water","settler"),"Explicit transport list filters other modes")
	expect(w.assign_pickup(driver,0) and lorry.cargo.is_empty() and driver.pickup_units==7,"Compatible liquid reserved before arrival")
	spec.allowed_transport=previous
	Visual.update_vehicle(node,lorry)
	var tank:=node.get_node_or_null("Cargo") as Node3D
	expect(node.get_meta("tanker",false) and tank!=null and tank.get_child_count()>0 and tank.has_meta("body_motion"),"Empty tanker installed by an animated swap")
	if tank!=null and tank.has_meta("body_motion"):
		tank.get_meta("body_motion").custom_step(0.6)
		expect(is_zero_approx(tank.position.y),"Tanker settles on deck")
	var path:="/private/tmp/rebirth-day-truck.json"
	expect(w.save_to(path)==OK,"Save dispatched driver")
	var loaded:=WorldState.load_from(path)
	var restored:=loaded.get_settler(driver.id)
	var truck:=loaded.get_cart(lorry.id)
	expect(restored.pickup_units==7 and restored.driving and truck.mode=="collect" and truck.body_good=="water","Reload retains vehicle, liquid body and source claim")
	loaded.advance(120)
	expect(truck.cargo.get("water")==7 and loaded.ground_goods[0].quantity==0,"Transfer only on arrival")
	expect(not loaded.assign_pickup(restored,1),"Loaded tanker cannot mix in solids")
	truck.cargo.clear()
	expect(loaded.assign_pickup(restored,1),"Empty tanker can accept a solids job")
	Visual.update_vehicle(node,truck)
	expect(not node.get_meta("tanker",true) and node.has_node("DepartingBody") and not node.has_node("Cargo"),"Tanker detaches before solids pickup")
	loaded.Carts.order(loaded,truck,Vector2i(19,10),false)
	expect(restored.reserved_cart==-1 and loaded.Orders.available_pile(loaded,1)==2,"New destination releases the vehicle load")
	node.free()

func auto_freight() -> void:
	var w:=WorldState.new()
	w.elapsed=43200
	w.needs_enabled=false
	w.place_building("storage",Vector2i(30,10),0,true)
	var driver:=person(w,Vector2i(10,10))
	var cart:=w.Carts.create(w,Vector2i(10,10),"lorry")
	cart.fuel_metres=w.Carts.tank_metres(cart) # A full tank leaves the delivery alone.
	w.Carts.assign_driver(w,cart,driver)
	w.drop_goods("wood",2,Vector2i(12,10))
	w.drop_goods("diesel",12,Vector2i(25,10),true,2)
	var spec:Dictionary=Definitions.GOODS.wood
	var old:Array=spec.allowed_transport
	spec.allowed_transport=["pipe"]
	w.advance(900)
	expect(driver.driving and driver.loose_target==-1,"Boarding does not bypass the idle job interval")
	w.advance(60)
	spec.allowed_transport=old
	expect(driver.loose_target==1 and cart.body_good=="diesel@2" and cart.cargo.is_empty(),"Automatic driver skips nearer pipe-only freight")
	expect(w.Orders.available_pile(w,1)==0 and driver.incoming_units==12,"Source and destination quantities are committed together")
	var before:float=w.stock.get("diesel@2",0)
	w.advance(60)
	expect(cart.cargo.get("diesel@2")==12 and cart.mode=="unload","Load the selected grade only")
	w.advance(360)
	expect(w.stock.get("diesel@2",0)==before+12 and cart.cargo.is_empty() and w.ground_goods[0].quantity==2,"Automatic delivery conserves the grade and ignores unsuitable cargo")

func shelters() -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	var tent:=w.place_building("tent",Vector2i(16,10),0,true)
	var other:=w.place_building("tent",Vector2i(24,10),0,true)
	for i in range(7):
		var s:=person(w,Vector2i(10,10+i))
		expect(w.assign_rest(s,other)==(i<6),"Manual rest orders claim only a free bed in the selected tent")
	expect(w.Access.beds_used(w,other)==6 and w.Access.beds_used(w,tent)==0,"Travelling sleepers hold their chosen beds")
	w.assign(w.settlers[0],"Idle")
	expect(w.assign_rest(w.settlers[6],other),"Cancelling a trip immediately frees the bed")
	var kiln:=w.place_building("kiln",Vector2i(20,20),0,true)
	var worker:=w.settlers[0]
	w.assign(worker,"Work",kiln.id)
	w.Needs.interrupt(w,worker,"food")
	kill_site(w,kiln)
	expect(not w.assigned_to(worker,kiln.id) and worker.need_task=="food","Destruction releases the suspended job without cancelling the meal")

func kill_site(w:WorldState,b:BuildingData) -> void:
	b.hp=0
	w.rebuild_navigation()
	w.Orders.destroyed(w,b.id)
