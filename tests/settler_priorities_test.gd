extends SceneTree
const RiverCourse=preload("res://scripts/river_course.gd")
var checks := 0
var failures := 0

func expect(ok: bool, label: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)

func person(world, point: Vector3) -> SettlerData:
	var s := SettlerData.new()
	s.id=world.settlers.size()+1
	s.position=point
	world.settlers.append(s)
	return s

func _init() -> void:
	DirAccess.make_dir_recursive_absolute("res://test-results")
	var world := WorldState.new()
	world.create_map()
	var west := {"wood":0,"meat":0,"mushrooms":0,"berries":0}
	var fish: Array = []
	for r in world.resources:
		if r.cell.x<18 and west.has(r.good): west[r.good]+=1
		if r.good=="fish": fish.append(r)
		if r.cell.x<21 and r.good!="wood":
			var reachable := false
			for offset in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
				if world.walkable(r.cell+offset) and not world.navigation.get_id_path(Definitions.world_tile(world.settlers[0].position),r.cell+offset).is_empty(): reachable=true
			expect(reachable,"Far-bank food site reachable through bridge and forest trails")
	expect(west.wood>150 and west.meat==3 and west.mushrooms==2 and west.berries==3,"Dense west-bank forest and exact extra food sites")
	# One pond site; river fishing on the floodplain river and at each western cove.
	var pond:=fish.filter(func(site): return site.site_type=="pond")
	var river:=fish.filter(func(site): return site.site_type=="river")
	expect(pond.size()==1 and river.size()==1+RiverCourse.WEST_COVE_ROWS.size(),"Fishing sites: one pond, the floodplain river and every cove: %d pond, %d river" % [pond.size(),river.size()])
	for site in river:
		expect(pond.size()==1 and site.capacity==pond[0].capacity*1.5 and site.regen_rate==pond[0].regen_rate*2,"River fishing doubles recovery and has 1.5x capacity")
	fish[0].quantity=100
	fish[1].quantity=100
	world.settlers.clear()
	world.advance(Definitions.DAY_SECONDS)
	expect(is_equal_approx(fish[0].quantity,101) and is_equal_approx(fish[1].quantity,102),"Actual daily fishing replenishment")
	fish[0].quantity=200
	fish[1].quantity=300
	world.advance(Definitions.DAY_SECONDS)
	expect(fish[0].quantity==200 and fish[1].quantity==300,"Fishing does not exceed carrying capacity")
	world.save_to("res://test-results/river-save.json")
	world=WorldState.load_from("res://test-results/river-save.json")
	expect(world.resources[fish[1].id].regen_rate==2 and world.resources[fish[1].id].capacity==300,"River site settings persist")
	world=WorldState.new()
	world.needs_enabled=false
	var s:=person(world,Vector3(21,0,21))
	world.drop_goods("wood",3,Vector2i(12,10))
	expect(world.assign_pickup(s,0),"Manual loose-goods pickup accepts reachable wood")
	world.advance(300)
	expect(s.carried_amount==2 and world.ground_goods[0].quantity==1 and s.manual_wait and s.path.is_empty(),"Manual pickup transfers exactly two then waits")
	var position:=s.position
	world.place_building("storage",Vector2i(15,10),0,true)
	world.advance(600)
	expect(s.position==position and s.carried_amount==2,"Idle hauling cannot override manual wait")
	world.save_to("res://test-results/manual-pickup.json")
	var loaded:=WorldState.load_from("res://test-results/manual-pickup.json")
	expect(loaded.settlers[0].manual_wait and loaded.settlers[0].carried_amount==2,"Manual hold survives save/load")
	world.assign(s,"Idle")
	world.advance(2*Definitions.JOB_INTERVAL+600)
	expect(s.carried_amount==0 and world.stock.wood==15,"Released idle settler brings carried goods to storage")
	world.drop_goods("water",5,Vector2i(12,10))
	world.advance(3*Definitions.JOB_INTERVAL+600)
	expect(world.stock.water==25 and world.ground_goods[1].quantity==0,"Idle hauler makes capacity-limited trips without duplicating goods")
	world=WorldState.new()
	world.needs_enabled=false
	s=person(world,Vector3(21,0,21))
	world.drop_goods("wood",3,Vector2i(12,10))
	world.advance(300)
	expect(s.carried_amount==0 and world.ground_goods[0].quantity==3,"No storage means no automatic pickup/drop loop")
	world.research.record("wood",20)
	world.research.record("coal",10)
	world.research.record("wood",20)
	world.research.record("coal",10)
	world.research.record("clay",10)
	var oven:=world.place_building("improvised_kitchen",Vector2i(15,10),0,true)
	world.stock.mushrooms=3
	world.advance(8*Definitions.SECONDS_PER_HOUR+2*Definitions.JOB_INTERVAL)
	expect(world.stock.cooked_mushrooms==3 and s.workplace_id==-1,"Idle cook runs available recipe then releases oven: %s / %s / %s"%[world.stock.cooked_mushrooms,s.to_dict(),oven.status if oven else "no oven"])
	var fire:=world.place_building("campfire",Vector2i(10,15),0,true)
	world.place_building("tent",Vector2i(20,20),0,true)
	s.health_components.warmth=0
	world.advance(1200)
	expect(s.auto_task=="fire" and s.position.distance_to(fire.world_position())<=5,"Cold idle settler stays within campfire warmth radius")
	s.health_components.warmth=1
	world.advance(1800)
	expect(s.auto_task=="tent","Warm idle settler stays by tent")
	world=WorldState.new()
	world.needs_enabled=false
	var a:=person(world,Vector3(21,0,21))
	var b:=person(world,Vector3(35,0,21))
	world.command_move(a,Vector2i(17,10))
	world.command_move(b,Vector2i(10,10))
	var crossed:=false
	for i in range(8):
		world.advance(Definitions.SIMULATION_STEP)
		if a.position.distance_to(b.position)<0.999: crossed=true
		expect(a.position.z==21 and b.position.z==21,"Walkers follow their own lane without side-stepping")
	expect(crossed and a.position.x>b.position.x,"Walkers pass directly through each other")
	expect(a.path.is_empty() and b.path.is_empty(),"Head-on walkers pass rather than deadlock")
	if not a.path.is_empty() or not b.path.is_empty(): print("HEADON ",a.position," ",a.path," / ",b.position," ",b.path)
	world.command_move(a,Vector2i(12,12))
	world.command_move(b,Vector2i(12,12))
	world.advance_real_seconds(2.0,5) # the same 100 game-minutes as before, at the new top speed
	expect(a.position==b.position and a.path.is_empty() and b.path.is_empty(),"Walkers can share a commanded destination at 5x")
	b.position=a.position
	world.advance(Definitions.SIMULATION_STEP)
	expect(a.position==b.position,"Stacked pedestrians are not displaced by overlap repair")
	world=WorldState.new()
	world.needs_enabled=false
	world.place_building("storage",Vector2i(20,20),0,true)
	world.drop_goods("wood",3,Vector2i(10,10))
	a=person(world,Vector3(19,0,21))
	b=person(world,Vector3(23,0,21))
	world.assign_pickup(a,0)
	world.assign_pickup(b,0)
	world.advance(600)
	expect(a.carried_amount+b.carried_amount==3 and world.ground_goods[0].quantity==0,"Competing manual pickups cannot duplicate or overdraw stock")
	world=WorldState.new()
	world.needs_enabled=false
	var crowd_fire:=world.place_building("campfire",Vector2i(15,15),0,true)
	for i in range(20):
		var resident:=person(world,Vector3(10+i%5*2,0,10+i/5*2))
		resident.health_components.warmth=0
	for i in range(50):
		world.advance(60)
		var spots:={}
		for resident in world.settlers:
			var point:Vector3=resident.position if resident.path.is_empty() else resident.path[-1]
			expect(not spots.has(point),"Campfire destinations remain separately reserved while walking")
			spots[point]=true
	var warm_count:=0
	for resident in world.settlers:
		if resident.position.distance_to(crowd_fire.world_position())<=5: warm_count+=1
	expect(warm_count==20,"All twenty settlers reach separate warm standing places: %d/20"%warm_count)
	if warm_count!=20:
		for resident in world.settlers: print("CROWD ",resident.id," ",resident.position," ",resident.path," ",resident.auto_task)
	print("SETTLER_PRIORITIES_TESTS: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
