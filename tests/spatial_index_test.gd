extends SceneTree
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	for i in range(400):
		var s:=SettlerData.new()
		s.id=i+1
		s.position=Vector3((i%20)*8,0,floori(i/20.0)*8)
		w.settlers.append(s)
	var index=w.movement_index
	index.rebuild(w.settlers)
	for s in w.settlers:
		var actual:Array=index.nearby(s.position,2.45)
		var expected:Array=[]
		for other in w.settlers:
			if s.position.distance_to(other.position)<=2.45: expected.append(other)
		expect(actual==expected,"Spatial query exactly matches brute-force oracle")
	expect(index.candidate_checks<4000,"Sparse 400-settler scene avoids 160000 all-pairs candidate checks")
	var sparse_checks:int=index.candidate_checks
	var s:=w.settlers[0]
	var before:=s.position
	s.position=Vector3(-0.1,0,-0.1)
	index.moved(s,before)
	expect(index.nearby(s.position,0.01)==[s],"Negative coordinates and bucket crossing are handled")
	s.inside_building=3
	index.rebuild(w.settlers)
	expect(index.nearby(s.position,0.01).is_empty(),"Sleeping settlers excluded")
	var movement=w.Movement
	expect(is_equal_approx(movement.detection_radius(0.06,0.06),1.5),"Walkers inspect at least 1.5m")
	expect(is_equal_approx(movement.detection_radius(0.3,0.3),2.45),"Two fast carts inspect 2.45m ahead")
	expect(movement.detection_radius(0.3,0.06)>movement.detection_radius(0.06,0.06),"Faster travel expands detection radius")
	# Swept check rejects a crossing even if its endpoint has passed the other person.
	s.inside_building=-1
	s.position=Vector3(11,0,11)
	var other:=w.settlers[1]
	other.position=Vector3(12,0,11)
	var neighbours:Array[SettlerData]=[other]
	expect(movement.clear_move(w,s,Vector3(13,0,11),neighbours),"A walker can pass another walker")
	other.driving=true
	expect(not movement.clear_move(w,s,Vector3(13,0,11),neighbours),"Swept collision stops walkers crossing a motor vehicle")
	s.driving=true
	expect(not movement.clear_move(w,s,Vector3(13,0,11),neighbours),"Motor vehicles block one another")
	other.pushing=true
	expect(not movement.clear_move(w,s,Vector3(13,0,11),neighbours),"A motor vehicle must avoid wheelbarrows")
	s.pushing=true
	expect(movement.clear_move(w,s,Vector3(13,0,11),neighbours),"Wheelbarrows may pass each other")
	check_crossing(false,true)
	check_crossing(true,true)
	check_vehicles()
	check_workplace()
	for kind in ["","wheelbarrow","pickup"]:
		check_oncoming_lorry(kind)
	check_boarding()
	print("SPATIAL_INDEX_TESTS: %d checks, %d failures; sparse candidates %d"%[checks,failures,sparse_checks])
	quit(1 if failures else 0)

func add_person(w:WorldState,tile:Vector2i,kind:String="") -> SettlerData:
	var person:=SettlerData.new()
	person.id=w.next_id
	w.next_id+=1
	person.position=Definitions.tile_center(tile)
	w.settlers.append(person)
	if not kind.is_empty():
		var cart:=w.Carts.create(w,tile,kind)
		cart.driver=person.id
		cart.fuel_metres=1000.0
		person.cart_id=cart.id
		person.driving=true
		person.pushing=kind=="wheelbarrow"
	return person

func check_crossing(left:bool,right:bool):
	var w:=WorldState.new()
	var a:=add_person(w,Vector2i(10,10),"wheelbarrow" if left else "")
	var b:=add_person(w,Vector2i(12,10),"wheelbarrow" if right else "")
	var start:=a.position
	var end:=b.position
	w.command_move(a,Vector2i(12,10),false)
	w.command_move(b,Vector2i(10,10),false)
	var overlapped:=false
	for i in 52:
		w.Movement.advance(w,2.0)
		if a.position.distance_to(b.position)<0.999: overlapped=true
		expect(a.position.z==21 and b.position.z==21 and a.avoidance_retry==0 and b.avoidance_retry==0,"Walking traffic stays on its direct path")
	expect(overlapped and a.path.is_empty() and b.path.is_empty() and a.position.distance_to(end)<0.00001 and b.position.distance_to(start)<0.00001,"Walking traffic crosses at full speed")
	for p in [a,b]:
		if p.pushing:
			var cart:=w.get_cart(p.cart_id)
			expect(w.Carts.position(cart)==p.position and is_equal_approx(cart.distance_driven,4),"Wheelbarrow and driver stay together")
	a.position=b.position
	w.Movement.advance(w,2)
	expect(a.position==b.position and w.Movement.clear_position(w,a,b.position),"No separation on a shared walking tile")

func check_workplace() -> void:
	var w:=WorldState.new()
	var building:=BuildingData.new()
	building.id=40
	building.kind="workshop"
	building.tile=Vector2i(12,12)
	w.buildings.append(building)
	w.navigation.fill_solid_region(Rect2i(building.tile,building.footprint()),true)
	var stand:=building.work_tiles()[0]
	var worker:=add_person(w,stand)
	worker.job="Work"
	worker.workplace_id=building.id
	worker.work_tile=stand
	var spot:=worker.position
	var lorry:=add_person(w,stand,"lorry")
	var index=w.movement_index
	index.rebuild(w.settlers,w)
	expect(not index.order.has(worker) and index.order.has(lorry),"Waiting at a stand removes only the worker from the solver")
	expect(index.nearby(spot,0.1)==[lorry],"Worker omitted from vehicle obstacles")
	worker.working=true
	w.Movement.advance(w,2.0)
	expect(worker.position==spot and lorry.position==spot,"Overlap repair leaves the worker and vehicle in place")
	expect(w.Movement.clear_position(w,lorry,spot),"Stand does not block vehicle")
	expect(not w.Movement.clear_position(w,lorry,Definitions.tile_center(building.tile)),"Building footprint still blocks vehicle")
	worker.path.append(spot+Vector3.RIGHT)
	expect(not w.Movement.clear_position(w,lorry,spot),"Departing worker re-enters avoidance before moving")
	worker.path.clear()
	worker.combat.engaged=true
	expect(not w.Movement.clear_position(w,lorry,spot),"Combatant at a stand stays in avoidance")
	worker.combat.engaged=false
	worker.need_task="water"
	expect(not w.Movement.clear_position(w,lorry,spot),"Interrupted worker re-enters avoidance")
	worker.need_task=""
	worker.driving=true
	expect(not w.Movement.clear_position(w,lorry,spot),"Boarded vehicle remains an obstacle")
	worker.driving=false
	building.enabled=false
	expect(not w.Movement.clear_position(w,lorry,spot),"Disabled workplace cannot hide a worker")
	building.enabled=true
	building.under_construction=true
	worker.work_tile=building.work_tiles()[0]
	worker.position=Definitions.tile_center(worker.work_tile)
	index.rebuild(w.settlers,w)
	expect(not index.order.has(worker),"Construction crews also leave traffic while on site")
	worker.position+=Vector3.RIGHT*20
	index.rebuild(w.settlers,w)
	expect(index.order.has(worker),"Assignment alone never hides a stranded traveller")

func check_vehicles():
	var w:=WorldState.new()
	var walker:=add_person(w,Vector2i(10,10))
	var barrow:=add_person(w,Vector2i(11,10),"wheelbarrow")
	var truck:=add_person(w,Vector2i(13,10),"lorry")
	var van:=add_person(w,Vector2i(15,10),"pickup")
	var parked:=w.Carts.create(w,Vector2i(16,10),"cart")
	var dest:=w.Carts.position(parked)
	for p in [walker,barrow,truck,van]:
		expect(not w.Movement.clear_position(w,p,dest),"Parked vehicle blocks "+str(p.id))
		expect(not w.Movement.clear_position(w,p,truck.position) or p==truck,"Driven vehicle blocks other traffic")
	var wall:=Vector2i(10,11)
	w.navigation.set_point_solid(wall)
	for p in [walker,barrow,truck,van]:
		expect(not w.Movement.clear_position(w,p,Definitions.tile_center(wall)) and not w.command_move(p,wall,false),"Solid footprint rejects all traffic")
	walker.path.append(van.position)
	expect(w.Movement.route_around_people(w,walker),"A walking route can detour around a parked driver")
	expect(Definitions.tile_center(Vector2i(11,10)) in walker.path and truck.position not in walker.path,"Ignore parked wheelbarrow while avoiding lorry")
	walker.path.clear()
	walker.position=truck.position
	w.Movement.advance(w,2)
	expect(walker.position.distance_to(truck.position)>=0.999,"Repair mixed overlaps")
	var index=w.movement_index
	index.rebuild(w.settlers,w)
	expect(index.nearby(truck.position,0.1,true)==[truck],"A driven vehicle is indexed only once")
	var prev:=truck.position
	truck.position=Vector3(99,0,11)
	index.moved(truck,prev)
	expect(index.nearby(prev,0.1,true).is_empty() and index.nearby(truck.position,0.1,true)==[truck],"Vehicle bucket follows movement")
	expect(index.nearby(barrow.position,0.1,true).is_empty(),"Barrows are pedestrians in the collision index")

func check_oncoming_lorry(kind:String):
	var w:=WorldState.new()
	var a:=add_person(w,Vector2i(10,10),kind)
	var b:=add_person(w,Vector2i(13,10),"lorry")
	expect(w.command_move(a,Vector2i(13,10),false) and w.command_move(b,Vector2i(10,10),false),"Both routes begin clear")
	var closest:=INF
	var avoided:=false
	for i in 60:
		w.Movement.advance(w,0.5)
		closest=minf(closest,a.position.distance_to(b.position))
		if a.avoidance_retry>0 or b.avoidance_retry>0: avoided=true
	expect(avoided and closest>=0.999,"Oncoming lorry keeps separation from "+(kind if kind else "walker"))

func check_boarding():
	var w:=WorldState.new()
	var driver:=add_person(w,Vector2i(10,10))
	var pickup:=w.Carts.create(w,Vector2i(13,10),"pickup")
	expect(w.Carts.assign_driver(w,pickup,driver),"Approach a parked pickup")
	for i in 3:
		w.Movement.advance(w,60)
		w.Carts.tick(w)
		if driver.driving: break
	expect(driver.motor_vehicle() and w.Carts.position(pickup)==driver.position,"Parking separation still permits boarding")
	w.Carts.release(w,pickup)
	w.Movement.advance(w,2)
	expect(not driver.driving and driver.position.distance_to(w.Carts.position(pickup))>=0.999,"Released pickup remains an obstacle")
