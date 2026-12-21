extends SceneTree
## Regression checks for the indexed simulation and incremental publication.
var checks:=0
var failures:=0

func check(ok:bool,label:String) -> void:
	checks+=1
	if not ok:
		push_error(label)
		failures+=1

func _init() -> void:
	layouts()
	indices()
	priority_claims()
	delivery_sites()
	reachability()
	cooking_and_rest()
	events()
	publication()
	print("SIMULATION_SCALE_TESTS: %s checks, %s failures"%[checks,failures])
	quit(1 if failures else 0)

func layouts() -> void:
	var b:=BuildingData.new()
	for kind in ["tent","kiln","garden_g1","boiler","furnace","trap","bridge_g3","medical_station_g3","rudimentary_ventilation"]:
		for i in 4:
			b.kind=kind
			b.tile=Vector2i(-10+i,50)
			b.quarter_turns=i
			b.furnace_layout=i%2+1
			b.under_construction=i%2==0
			b.stats={"span":i+4,"approach":i,"compact_pit":i%2==0}
			var fresh:=BuildingData.from_dict(b.to_dict())
			check(b.footprint()==fresh.footprint() and b.entrance_tile()==fresh.entrance_tile(),kind+" rotated layout")
			check(b.work_tiles()==fresh.work_tiles() and b.entry_tiles()==fresh.entry_tiles(),kind+" stands")
			b.entry_tiles().clear()
			b.work_tiles().clear()
			check(b.work_tiles()==fresh.work_tiles() and b.entry_tiles()==fresh.entry_tiles(),kind+" private cache")
	b.kind="bridge"
	var previous:=b.footprint()
	b.stats.span+=1
	check(previous!=b.footprint(),"In-place span edit")
	b.kind="kiln"
	var all:=b.work_tiles()
	b.walled_out.append(all[0])
	check(all[0] not in b.work_tiles(),"Walls are applied after layout caching")
	b.walled_out.clear()
	check(b.work_tiles()==all,"Opening wall restores stands")
	var recipe:=Definitions.recipe_for("kiln")
	recipe.consumes.clear()
	check(not Definitions.recipe_for("kiln").consumes.is_empty(),"Caller cannot edit cached recipe")

func indices() -> void:
	var w:=WorldState.new()
	for id in [10,20,30]:
		var s:=SettlerData.new()
		s.id=id
		w.settlers.append(s)
		var b:=BuildingData.new()
		b.id=id+1
		b.tile=Vector2i(id,50)
		w.buildings.append(b)
		w.Carts.create(w,b.tile,"pickup")
	check(w.get_settler(20)==w.settlers[1] and w.get_building(21)==w.buildings[1],"Direct fixture lookup")
	var cart:Dictionary=w.frontier.carts[2]
	check(is_same(w.get_cart(cart.id),cart),"Live cart lookup")
	w.frontier.carts.reverse()
	w.buildings.remove_at(0)
	w.settlers[1]=SettlerData.new()
	w.settlers[1].id=22
	check(is_same(w.get_cart(cart.id),cart) and w.get_building(11)==null and w.get_building(21)==w.buildings[0],"Reorder and deletion")
	check(w.get_settler(20)==null and w.get_settler(22)==w.settlers[1],"Replacement at constant population")
	w.buildings[1].kind="storage"
	var person:=w.settlers[0]
	w._lookup.index_sites(w)
	person.position=Definitions.tile_center(w.buildings[0].entrance_tile())
	check(not w.Needs.at_supply(w,person),"Reachable store outranks adjacent tent")
	person.position=Definitions.tile_center(w.buildings[1].entrance_tile())+Vector3(1.49,0,0)
	check(w.Needs.at_supply(w,person),"Supply across tile boundary")
	w.buildings[0].enabled=false
	w.buildings[1].hp=0
	person.position=Definitions.tile_center(w.depot)
	check(w.Needs.at_supply(w,person),"Fallback depot remains reachable")
	for i in range(3):
		var s:=w.settlers[i]
		s.position=Vector3(-0.1+5*i,0,-0.1)
		w.Skills.record(w,s,"cooking",60)
	w.settlers[2].skills.cooking=1
	w.Skills.finish_tick(w)
	check(person.practice_mode.cooking=="mentor","Mentor at ten metres outranks closer peer across cell boundary")

func events() -> void:
	var w:=WorldState.new()
	w.elapsed=43200
	var s:=SettlerData.new()
	s.position=Definitions.tile_center(w.depot)
	s.food_seconds=30
	s.uphill_seconds=20
	w.Needs.dispatch(w,s,false)
	w.elapsed+=1780
	w.Needs.advance(w,s,20)
	w.elapsed+=20
	check(s.need_task.is_empty() and s.food_seconds==0,"Depletion waits for decision boundary")
	w.Needs.dispatch(w,s,false)
	check(s.need_task=="food","Uphill drain wakes a food decision")
	s=SettlerData.new()
	s.position=Definitions.tile_center(w.depot)
	w.Needs.dispatch(w,s,false)
	w.stock.bottled_water=1.0
	w.Needs.dispatch(w,s,false)
	check(s.bottle=="bottled_water" and w.stock.bottled_water==0,"New supply wakes healthy settler")
	var recipe:=Definitions.cached_recipe("kiln")
	w.stock.clay=2.0
	w.stock.wood=1.0
	w._schedule.begin(w.stock)
	var first:=w._schedule.inputs(w.stock,recipe,0,0)
	check(first.ok and is_same(first,w._schedule.inputs(w.stock,recipe,0,0)),"Unchanged recipe shares input decision")
	w.Inventory.take(w.stock,first.items)
	check(not w._schedule.inputs(w.stock,recipe,0,0).ok,"Earlier batch exhausts inputs in same minute")
	w.stock["clay@2"]=2.0
	w.stock.wood=1.0
	check(w._schedule.inputs(w.stock,recipe,0,0).items.has("clay@2"),"New grade wakes blocked batch")
	var local:={"id":"local","consumes":[{"good":"water","qty":1,"optional":false},{"good":"molten_hematite","qty":2,"optional":true,"optional_penalty":0.5}]}
	w.stock.water=0.0
	check(w._schedule.inputs(w.stock,local,1,0).multiplier==0.5 and w._schedule.inputs(w.stock,local,1,2).multiplier==1.0,"Optional local input changes yield")
	check(not w._schedule.inputs(w.stock,local,0,2).ok,"Separate pipe buffers do not share water")
	w._schedule.finish()

func publication() -> void:
	var w:=WorldState.new()
	var s:=SettlerData.new()
	s.id=10
	s.path.append(Vector3.ONE)
	s.workplace_id=11
	s.working=true
	s.suspended_task={"workplace":11}
	w.settlers.append(s)
	var b:=BuildingData.new()
	b.id=11
	w.buildings.append(b)
	var cart:=w.Carts.create(w,Vector2i(1,1),"lorry")
	var sim:=SimulationSession.new(w)
	sim.publish()
	var old:=sim.snapshot
	sim.publish()
	check(old.get_settler(10)==sim.snapshot.get_settler(10) and old.get_building(11)==sim.snapshot.get_building(11),"Repeat publication shares records")
	check(old.staff_counts(b)==Vector2i(1,1),"Suspended workplace counted once")
	s.path[0]=Vector3.UP
	s.combat.hp=7
	s.workplace_id=-1
	s.working=false
	cart.cargo.clay=3
	sim.publish()
	var current:=sim.snapshot
	check(old.get_settler(10).path[0]==Vector3.ONE and current.get_settler(10).path[0]==Vector3.UP,"Mutable paths detached")
	check(old.get_settler(10).combat.hp!=7 and current.get_settler(10).combat.hp==7,"Nested delta")
	check(old.get_cart(cart.id).cargo.is_empty() and current.get_cart(cart.id).cargo.clay==3,"Retained cart cargo")
	check(is_same(old.get_settler(10).skills,current.get_settler(10).skills) and current.get_settler(10).skills.is_read_only(),"Shared immutable subrecord")
	check(current.staff_counts(b)==Vector2i(1,0),"Suspended staff still assigned")
	w.settlers.clear()
	w.buildings.clear()
	sim.publish()
	check(sim.snapshot.get_settler(10)==null and sim.snapshot.get_building(11)==null and old.get_building(11)!=null,"Removed entities leave new snapshot only")

func person(w:WorldState,tile:Vector2i) -> SettlerData:
	var s:=SettlerData.new()
	s.id=w.next_id
	w.next_id+=1
	s.position=Definitions.tile_center(tile)
	s.combat.last_latrine_day=w.day_index()
	w.settlers.append(s)
	return s

func priority_claims():
	var w:=WorldState.new()
	w.needs_enabled=false
	var a:=person(w,Vector2i(10,10))
	var b:=person(w,Vector2i(10,10))
	var c:=person(w,Vector2i(10,10))
	w.place_building("storage",Vector2i(20,20),0,true)
	w.drop_goods("wood",1,Vector2i(12,10))
	w.drop_goods("water",1,Vector2i(8,10))
	w._lookup.index_sites(w)
	w._begin_tick()
	check(a.loose_target==0 and b.loose_target==1 and c.loose_target==-1,"Equal distance keeps pile order and earlier settlers claim first")
	w.assign(a,"Idle")
	a.manual_wait=true
	w._begin_tick()
	check(c.loose_target==0 and a.manual_wait,"Released claim becomes available without overriding a player order")
	var r:=w.Priorities.Reservations.new()
	b.inside_building=99
	b.loose_target=0
	r.prepare_jobs(w,a)
	check(r.claims[0]==2,"Indoor and duplicate manual claims both count")
	r.mark(b,-1)
	check(r.claims[0]==1,"Releasing one duplicate does not release the other")
	r.mark(c,-1)
	check(r.claims[0]==0,"Last claimant releases pile")
	c.workplace_id=99
	r.mark(c,1)
	check(r.staff[99]==1,"New workstation is occupied in the same pass")
	r.mark(c,-1)
	check(r.staff[99]==0,"Departing worker releases station before choosing a new job")

func delivery_sites():
	var w:=WorldState.new()
	w.needs_enabled=false
	var s:=person(w,Vector2i(12,10))
	var first:=w.place_building("storage",Vector2i(8,20),0,true)
	var second:=w.place_building("storage",Vector2i(24,20),0,true)
	var tent:=w.place_building("tent",Vector2i(14,15),0,true)
	w._lookup.index_sites(w)
	s.position=(first.world_position()+second.world_position())*0.5
	check(w._delivery_target(s).building==first.id,"Equidistant storage preserves original sort result")
	w.navigation.set_point_solid(first.entrance_tile(),true)
	check(w._delivery_target(s).building==second.id,"An inaccessible store does not hide a reachable one")
	s.position=Definitions.tile_center(Vector2i(11,17))
	check(w._delivery_target(s).building==second.id,"Skip a unique nearest store with a blocked entrance")
	second.enabled=false
	check(w._delivery_target(s).building==tent.id,"Tent fallback only after all stores fail")
	first.enabled=false
	second.enabled=true
	s.position=Vector3(12,0,21)
	var a:=w.Carts.create(w,Vector2i(5,10),"pickup")
	var b:=w.Carts.create(w,Vector2i(6,10),"lorry")
	for cart in [a,b]:
		cart.driver=999
		cart.mode="site"
	w._lookup.choosing_jobs=true
	check(w._delivery_target(s,true).cart==a.id,"Fleet order wins equal distances across spatial bins")
	a.cargo={"wire":1}
	check(w._delivery_target(s,true).cart==b.id,"Live cargo compatibility after index creation")
	b.cargo={"wood":2000}
	check(w._delivery_target(s,true).building==second.id,"Full lorry and incompatible pickup fall back to storage")
	w._lookup.finish_jobs()
	a.cargo.clear()
	a.mode="manual"
	w._lookup.choosing_jobs=true
	check(w._delivery_target(s,true).building==second.id,"A changed order removes a vehicle next pass")
	w._lookup.finish_jobs()

func reachability():
	var nav:=WorldState.TerrainNavigation.new()
	nav.region=Rect2i(-2,0,5,1)
	nav.cell_size=Vector2.ONE*2
	nav.update()
	var a:=Vector2i(-2,0)
	var b:=Vector2i(2,0)
	for graph in [false,true]:
		nav.configure({},graph)
		check(nav.can_reach(a,b) and nav.can_reach(b,a),"Symmetric delivery connectivity")
		nav.set_point_solid(Vector2i.ZERO)
		check(not nav.can_reach(a,b),"Point closure invalidates known path")
		nav.set_point_solid(Vector2i.ZERO,false)
		check(nav.can_reach(a,b),"Opening a route takes effect immediately")
		nav.fill_solid_region(Rect2i(0,0,1,1),true)
		check(not nav.can_reach(a,b),"Temporary blockers invalidate connectivity")
		nav.fill_solid_region(Rect2i(0,0,1,1),false)
		check(nav.can_reach(a,b),"Temporary blockers can be removed")
	nav.set_walls({Vector4i(0,0,1,0):true})
	check(not nav.can_reach(a,b),"Wall invalidates previously connected tiles")
	nav.set_walls({})
	check(nav.can_reach(a,b),"Opening the wall restores connectivity")
	nav.configure({Vector2i.ZERO:2.0})
	check(not nav.can_reach(a,b),"A cliff breaks reachability")
	check(not nav.can_reach(a,Vector2i(3,0)),"Out-of-bounds target fails")

func cooking_and_rest():
	var w:=WorldState.new()
	w.research.cheat_unlock_all=true
	w.needs_enabled=false
	var a:=person(w,Vector2i(10,10))
	var b:=person(w,Vector2i(11,10))
	var oven:=w.place_building("improvised_kitchen",Vector2i(20,20),0,true)
	var other:=w.place_building("improvised_kitchen",Vector2i(30,20),0,true)
	var kiln:=w.place_building("kiln",Vector2i(16,12),0,true)
	oven.priority=3
	other.priority=1
	kiln.priority=1
	w.stock.mushrooms=10
	w.stock.wood=10
	var r:=w.Priorities.Reservations.new()
	check(r.kitchens(w)==[other,oven],"Cooking order respects priority and excludes a non-cooking kiln")
	w._begin_tick()
	check(a.workplace_id==other.id and b.workplace_id==oven.id,"Cook assignments observe earlier staffing in the same pass")
	kiln.current_recipe="cook_fish"
	check(w.Priorities.Reservations.new().kitchens(w)==[other,kiln,oven],"Cooking kiln joins the list in building ID order on a priority tie")
	kiln.enabled=false
	other.enabled=false
	check(w.Priorities.Reservations.new().kitchens(w)==[oven],"Disabled kitchen removed on next decision")
	var tile:=Vector2i(9,9)
	check(r.open_tile(w,tile),"Standing tile initially available")
	w.navigation.set_point_solid(tile)
	check(not w.Priorities.Reservations.new().open_tile(w,tile),"Standing tile cache expires with the priority pass")
