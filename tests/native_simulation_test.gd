extends SceneTree
## The Rust build is required for this differential test. Each world is
## constructed independently and executes the same ordered movement calls.
const Native=preload("res://scripts/native_simulation.gd")
var checks:=0
var failures:=0

func check(ok:bool,label:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		if failures<=10: push_error(label)

func _init() -> void:
	if not Native.enabled() or not ClassDB.class_exists(&"RebirthWorld"):
		printerr("Native test requires python3 tools/build_simulation.py")
		quit(2)
		return
	for mode in ["crossing","traffic","bridge","refuel","combat","workplace","overlap"]:
		run_pair(mode)
	exit_grid()
	print("NATIVE_SIMULATION_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)

func add(w:WorldState,start:Vector2i,end:Vector2i,kind:String="") -> SettlerData:
	var s:=SettlerData.new()
	s.id=w.next_id
	w.next_id+=1
	s.position=Definitions.tile_center(start)
	w.settlers.append(s)
	if not kind.is_empty():
		var cart:=w.Carts.create(w,start,kind)
		s.driving=true
		s.cart_id=cart.id
		s.pushing=kind=="wheelbarrow"
		cart.driver=s.id
		cart.fuel_metres=1000.0
	var path:=w.navigation.get_id_path(start,end)
	for i in range(1,path.size()): s.path.append(Definitions.tile_center(path[i]))
	return s

func fixture(mode:String) -> WorldState:
	var w:=WorldState.new()
	w.navigation.region=Rect2i(-8,-8,28,28)
	w.navigation.update()
	w.terrain_heights={Vector2i(6,5):0.5,Vector2i(6,6):0.5}
	w.navigation.configure(w.terrain_heights)
	match mode:
		"overlap":
			# A blocked first heading, colocated walkers, a parked lorry
			# and a driver without a route exercise the initial repair pass.
			var origin:=Vector2i(-2,-2)
			w.Carts.create(w,origin,"lorry")
			w.navigation.set_point_solid(origin+Vector2i.RIGHT,true)
			add(w,origin,origin)
			add(w,origin,origin,"wheelbarrow")
			add(w,Vector2i(3,3),Vector2i(3,3),"pickup")
			add(w,Vector2i(3,3),Vector2i(3,3),"lorry")
			add(w,Vector2i(3,3),Vector2i(3,3)).inside_building=5
			add(w,Vector2i(9,9),Vector2i(12,9))
		"crossing":
			for i in 4:
				var kind:String=["","wheelbarrow","pickup","lorry"][i]
				add(w,Vector2i(-4,i*3),Vector2i(12,i*3),kind)
				add(w,Vector2i(8,i*3),Vector2i(-5,i*3),"wheelbarrow" if i==0 else "")
		"workplace":
			var site:=BuildingData.new()
			site.id=42
			site.kind="workshop"
			site.tile=Vector2i(4,9)
			w.buildings.append(site)
			w.navigation.fill_solid_region(Rect2i(site.tile,site.footprint()),true)
			var stand:=site.work_tiles()[0]
			var worker:=add(w,stand,stand)
			worker.job="Work"
			worker.work_tile=stand
			worker.workplace_id=site.id
			worker.working=true
			add(w,stand+Vector2i.LEFT*2,stand+Vector2i.RIGHT*2,"lorry")
		"traffic":
			w.Carts.create(w,Vector2i(4,5),"lorry")
			add(w,Vector2i(1,5),Vector2i(12,5),"pickup")
			add(w,Vector2i(6,5),Vector2i(-5,5))
			add(w,Vector2i(8,5),Vector2i(1,5),"lorry")
			add(w,Vector2i(2,7),Vector2i(8,7))
			w.navigation.set_point_solid(Vector2i(4,7),true)
		"bridge":
			var bridge:=BuildingData.new()
			bridge.kind="bridge_g2"
			bridge.tile=Vector2i(2,2)
			bridge.stats.span=6
			for x in range(2,10):
				for z in range(2,6): w.bridge_tiles[Vector2i(x,z)]=bridge
			for z in range(2,6): add(w,Vector2i(0,z),Vector2i(14,z),"lorry")
		"refuel":
			var driver:=add(w,Vector2i.ZERO,Vector2i(15,0),"lorry")
			var cart:=w.get_cart(driver.cart_id)
			cart.fuel_metres=0.2
			cart.cargo["diesel@2"]=1
		"combat":
			var enemy:=add(w,Vector2i(1,5),Vector2i(14,5))
			w.settlers.erase(enemy)
			w.combat.enemies.append(enemy)
			enemy.combat.engaged=true
			add(w,Vector2i(6,5),Vector2i(0,5),"lorry")
	return w

func state(w:WorldState) -> Array:
	var result:=[]
	for s in w.movement_people():
		result.append([s.position,s.path,s.avoidance_retry,s.uphill_seconds,s.animation_distance,s.activity,s.working])
	result.append_array([w.frontier.carts,w.stock,w.goods_history,w.hour_cells,w.worn_cells,w.hour_wear,w.foot_traffic,w.foot_traffic_changed])
	return result

func run_pair(mode:String) -> void:
	Native._enabled=false
	var reference:=fixture(mode)
	Native._enabled=true
	var rust:=fixture(mode)
	check(rust.navigation.native_searches>0,mode+" uses native search")
	check(var_to_bytes(state(reference))==var_to_bytes(state(rust)),mode+" initial path")
	for tick in 15:
		var dt:float=20.0 if mode=="combat" else [2.0,7.0,20.0,60.0][tick%4]
		Native._enabled=false
		reference.Movement.advance(reference,dt)
		Native._enabled=true
		rust.Movement.advance(rust,dt)
		check(var_to_bytes(state(reference))==var_to_bytes(state(rust)),"%s movement step %d"%[mode,tick])
	check(rust.navigation.native_steps>0 and reference.navigation.native_steps==0,mode+" uses native movement")
	if mode=="workplace":
		var worker:=rust.settlers[0]
		var lorry:=rust.settlers[1]
		check(worker.position==Definitions.tile_center(worker.work_tile) and lorry.path.is_empty(),"Lorry passes a stationary worker")
		check(is_equal_approx(lorry.animation_distance,8.0),"No detour around the stand")
	if mode=="refuel": check(rust.navigation.native_steps<15,"Low tank uses ordered refuelling")
	if mode=="traffic": check(rust.navigation.searches>4,"Traffic issues a fresh route")
	if mode=="overlap":
		check(rust.navigation.native_steps==15,"All overlap steps used the shared grid")
		check(rust.settlers[0].position==rust.settlers[1].position and rust.settlers[0].position!=Definitions.tile_center(Vector2i(-2,-2)),"Barrows can share repaired pedestrian position")
		check(rust.settlers[2].position!=rust.settlers[3].position and rust.settlers[2].animation_distance==0,"Stationary driver repair is not travel")

func exit_grid() -> void:
	var w:=fixture("traffic")
	w.Movement.advance(w,2.0)
	var core=w._core
	var parked:Dictionary=w.frontier.carts[0]
	var point:Vector3=w.Carts.position(parked)
	check(core.matching_vehicles(w) and not core.clear_exit(point),"Parked lorry blocks exits")
	check(core.clear_exit(point+Vector3.RIGHT),"One metre separation permits exits")
	check(not core.clear_exit(w.settlers[0].position),"Driven pickup blocks exits")
	check(core.clear_exit(w.settlers[1].position),"Pedestrians do not block exits")
	parked.position=[-5.0,0.0,-5.0]
	check(not core.matching_vehicles(w),"Changes outside the solver invalidate the exit grid")
	var sleeper:=add(w,Vector2i(-3,-3),Vector2i(-3,-3))
	sleeper.need_task="sleep"
	sleeper.inside_building=111
	sleeper.scheduled_wake_at=0
	w.depot=Vector2i(-3,-3)
	w.Decisions.arrivals(w)
	check(sleeper.inside_building==111 and not core.exit_grid,"Stale grid falls back to the current parked obstacle")
	parked.position=[point.x,0,point.z]
	w.Decisions.arrivals(w)
	check(sleeper.inside_building==-1 and not core.exit_grid,"A clear exit succeeds and the grid is released after arrivals")
