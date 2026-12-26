extends SceneTree
const Needs=preload("res://scripts/settler_needs.gd")
const Anywhere=preload("res://tests/any_map.gd")
const Water=preload("res://scripts/water_access.gd")
var checks:=0
var failures:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)
func finish_trip(w:WorldState,s:SettlerData) -> void:
	for i in 30:
		if s.path.is_empty(): break
		w.Movement.advance(w,Definitions.TICK)
	expect(s.path.is_empty() and s.position.distance_to(Definitions.tile_center(s.need_target))<1.5,"Reached drinking point")

func _init() -> void:
	var w:=WorldState.new()
	# Use the base map and its 20 units of communal water. New-game
	# distribution would transfer starting supplies into carried loads.
	w.create_map(42,false)
	expect(w.river_banks.size()>100,"River has many possible drinking spots")
	var flowing:=preload("res://scripts/power_network.gd").flowing_cells(w)
	for tile in w.river_banks:
		if not w.navigation.region.grow(-2).has_point(tile): continue
		expect([Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN].any(func(side): return flowing.has(tile+side)),"People drink from running water, not from a closed pond: %s"%tile)
	w.advance(9*3600)
	var thirsty:=0
	for s in w.settlers:
		if s.water_seconds<=0: thirsty+=1
		expect(not w.water_tiles.has(Definitions.world_tile(s.position)),"Drinking settlers remain on dry land")
	expect(thirsty==0,"All 20 settlers hydrate without water stock or supply-point deadlock")
	expect(w.stock.water==20,"River drinking does not draw down communal stock")
	w.advance(10*3600)
	# A half-hour drain can empty water at 19:00 before the next dispatch.
	for person in w.settlers:
		expect(person.water_seconds>0 or person._needs_due,"Thirst wakes dispatch at the next minute")
	w.advance(Definitions.NEED_INTERVAL)
	thirsty=0
	for person in w.settlers:
		if person.water_seconds<=0: thirsty+=1
	expect(thirsty==0,"Repeated hydration cycles do not recreate the crowd deadlock")
	var s:=w.settlers[0]
	s.sleep_seconds=86400 # This case tests hydration, not the low-rest interruption.
	w.assign(s,"wood")
	s.water_seconds=0
	Needs.begin(w,s)
	expect(s.need_task=="water" and s.suspended_task.job=="wood","Thirst temporarily suspends gathering")
	w.advance(2*3600)
	expect(s.need_task.is_empty() and s.job=="wood" and s.water_seconds>0,"Wood assignment resumes after drinking")
	# Isolate source accounting and pump logistics on clear test ground.
	w=WorldState.new()
	w.needs_enabled=false
	w.water_tiles[Vector2i(9,10)]=true
	var pump:=w.place_building("pump",Vector2i(10,10),0,true)
	var store:=w.place_building("storage",Vector2i(18,10),0,true)
	if pump==null or store==null:
		expect(false,"Completed pump and storage fixtures")
		quit(1)
		return
	s=SettlerData.new()
	s.id=w.next_id
	w.next_id+=1
	s.position=Definitions.tile_center(pump.work_tiles()[0])
	w.settlers.append(s)
	expect(w.assign(s,"Work",pump.id),"Pump operator assigned")
	s.position=Definitions.tile_center(s.work_tile)
	s.path.clear()
	pump.progress=Definitions.WORK_CYCLE_SECONDS-Definitions.TICK
	w._production_tick(pump)
	expect(w.stock.water==20 and not w.ground_goods.is_empty() and w.ground_goods[0].quantity==4,"Pump produces four physical water units, not remote stock")
	expect(Water.stored(store)==0,"Empty storage is not a drinking source")
	var carrier:=SettlerData.new()
	carrier.id=w.next_id
	w.next_id+=1
	carrier.position=Definitions.tile_center(pump.entrance_tile()+Vector2i.RIGHT)
	w.settlers.append(carrier)
	w.advance(1800)
	expect(w.stock.water==24 and Water.stored(store)==4,"Idle hauler physically transfers pump output to storage")
	w.needs_enabled=true
	w.settlers=[carrier]
	carrier.manual_wait=true
	carrier.job="Idle"
	carrier.path.clear()
	carrier.position=Definitions.tile_center(store.entrance_tile())
	carrier.water_seconds=0
	Needs.begin(w,carrier)
	expect(carrier.water_source.get("kind")=="storage","Nearby delivered storage water is chosen")
	finish_trip(w,carrier)
	Needs.service(w,carrier)
	expect(carrier.water_seconds==21600 and Water.stored(store)==3 and w.stock.water==23,"Stored drink restores six hours and consumes exactly one delivered unit")
	w.stock.bottles=1
	expect(Needs.equip_water(w,carrier) and carrier.water_seconds==86400 and Water.stored(store)==2,"Bottles refill from physically stored water")
	Water.consume_stock(w,21)
	expect(w.stock.water==1 and Water.stored(store)==1,"Factory use cannot leave duplicate water in storage buffers")
	w.save_to("/private/tmp/rebirth-river-water.json")
	var restored:=WorldState.load_from("/private/tmp/rebirth-river-water.json")
	expect(Water.stored(restored.get_building(store.id))==1,"Delivered water inventory survives save/load")
	# A drink trip to depleted storage reroutes at arrival.
	w=WorldState.new()
	w.create_map(42,false)
	w.settlers.resize(1)
	s=w.settlers[0]
	store=w.place_building("storage",Anywhere.site(w,"storage",w.depot),0,true)
	if store==null:
		expect(false,"Completed storage fixture")
		quit(1)
		return
	store.inventory_buffers.water=1
	w.stock.water=1
	s.water_seconds=0
	Needs.begin(w,s)
	expect(s.water_source.kind=="storage","Stored water can be targeted before arrival")
	store.inventory_buffers.water=0
	w.stock.water=0
	finish_trip(w,s)
	Needs.service(w,s)
	expect(s.water_source.kind=="river","Empty storage reroutes to river rather than waiting forever")
	w.save_to("/private/tmp/rebirth-water-trip.json")
	restored=WorldState.load_from("/private/tmp/rebirth-water-trip.json")
	expect(restored.settlers[0].water_source.kind=="river" and restored.settlers[0].need_task=="water","Water destination and interrupted work persist")
	s.position=Definitions.tile_center(s.need_target)
	s.path.clear()
	s.bottle="bottled_water"
	s.water_capacity=86400
	s.water_seconds=80000
	Needs.service(w,s)
	expect(s.water_seconds==80000 and s.water_capacity==86400 and s.need_task.is_empty(),"Manual river drinking preserves carried bottled-water hydration")
	print("RIVER_WATER_TESTS: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
