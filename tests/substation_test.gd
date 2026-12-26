extends SceneTree
const Station=preload("res://scripts/substation.gd")
const SAVE:="res://test-results/substation-test.json"
var checks:=0
var failures:=0
func check(ok:bool,label:String):
	checks+=1
	if not ok:
		failures+=1
		push_error(label)

func _init(): run.call_deferred()

func run():
	DirAccess.make_dir_recursive_absolute("res://test-results")
	var w:=WorldState.new()
	w.create_map(812)
	w.needs_enabled=false
	var session:=SimulationSession.new(w)
	var st:=w.frontier.station
	var bay:=Station.dock(st)
	var plot:=Vector2i(-34,216)
	print("Substation ",Station.area(st)," delivery bay ",bay)
	var yard:=Station.area(st)
	check(yard==Rect2i(-39,109,22,14),"Full yard at the northern entrance")
	check(not w.Frontier.District.Streets.overlaps(yard),"Yard is off the street")
	check(not w.walkable(yard.position),"Site occupied")
	check(yard.has_point(bay),"Unload inside fence")
	var road:=bay+Vector2i.DOWN*5
	var gate:=yard.position+Vector2i(9,13)
	for i in 3:
		var tile:=Station.work_tile(st,i)
		check(yard.has_point(tile) and w.navigation.get_id_path(road,tile).has(gate),"Crew %d uses pedestrian gate"%i)
	check(not w.navigation.get_id_path(road,bay).has(gate),"Truck uses wide gate")
	check(w.walkable(bay),"Bay clear")
	check(w.placement_error("storage",plot,0,-1,true).contains("claim"),"Permanent construction locked")
	check(w.placement_error("tent",plot,0,-1,true)=="","Temporary camp")
	check(w.placement_error("campfire",plot,0,-1,true)=="","Temporary fire")
	check(Station.placement_error(st,"storage",Rect2i(-40,99,4,3)).contains("claim"),"Straddling boundary")
	w.research.cheat_unlock_all=true
	check(w.enclosure_error("steel_hall",Rect2i(plot,Vector2i(4,4)),true).contains("claim"),"Hall gate")
	check(Station.held_count(st)==1 and Station.claimed(st,0) and not Station.claimed(st,1),"Only Region 0 held")
	check(st.modifiers.is_empty() and not st.repair_started,"No starting claim modifier or order")
	check(not session.submit("station_start_repair").ok,"No repair order before clearance")
	check(not session.submit("station_repair",{"settler":w.settlers[4].id,"role":1}).ok,"No unskilled worker")
	var courier:=w.settlers[5]
	courier.position=Definitions.tile_center(bay+Vector2i.LEFT)
	courier.carried_good="wire"
	courier.carried_grade=2
	courier.carried_amount=2
	check(session.submit("station_delivery",{"settler":courier.id}).ok,"Manual delivery dispatched")
	check(st.delivered.is_empty(),"No instant delivery")
	w.Movement.advance(w,180)
	w._tick()
	check(st.delivered.get("wire")==2 and courier.carried_amount==0,"Grade 2 wire arrives")
	var driver:=w.settlers[4]
	var source:Vector2i=road
	driver.position=Definitions.tile_center(source)
	var cart:=w.Carts.create(w,source,"lorry")
	cart.fuel_metres=1000.
	check(w.Carts.assign_driver(w,cart,driver),"Staff lorry")
	driver.path.clear()
	driver.driving=true
	w.stock.wire=300
	check(not session.submit("station_vehicle",{"cart":cart.id}).ok and w.stock.wire==300,"No remote loading")
	cart.cargo={"wire":50}
	var dispatch:=session.submit("station_vehicle",{"cart":cart.id})
	check(dispatch.ok,"Send a full vehicle")
	w.Carts.tick(w)
	check(cart.mode=="substation" and st.delivered.wire==2,"Full vehicle keeps the substation order")
	check(session.save_to(SAVE)==OK and session.load_from(SAVE),"Reload dispatch")
	w=session._world
	st=w.frontier.station
	cart=w.Carts.get_cart(w,int(cart.id))
	check(cart.mode=="substation" and Station.dock(st)==bay,"Route saved")
	for i in 20:
		w.Movement.advance(w,15)
		w.Carts.tick(w)
		if cart.mode=="manual": break
	check(cart.cargo.is_empty() and st.delivered.wire==52,"Lorry unloaded at bay")
	cart.cargo={"wire":10,"wood":2}
	check(Station.transfer(w,cart)==10 and cart.cargo=={"wood":2},"Unrelated goods kept")
	check(not session.submit("station_repair",{"settler":w.settlers[0].id,"role":0}).ok,"Clear the lorry before repairs")
	var survivor:=w.settlers[2]
	var site:=Station.lorry_site(st)
	var access:=Station.Factory.door(site,"vehicle")
	var survey:={"settler":survivor.id,"ruin":Station.LORRY_ID,"section":"vehicle"}
	var load_wreck:={"cart":cart.id,"ruin":Station.LORRY_ID,"section":"vehicle","all":true}
	check(w.walkable(access) and w.walkable(site.dock),"Lorry survey and loading points clear")
	survivor.position=Definitions.tile_center(access+Vector2i.LEFT)
	w._empty_hands(survivor)
	check(session.submit("recover_ruin",survey).ok,"Send Survival specialist to the crash")
	check(not Station.rubble_cleared(st),"No remote clearance")
	check(not session.submit("factory_collect",load_wreck).ok,"No remote collection")
	w.Movement.advance(w,120.)
	w.frontier.tick(w)
	check(Station.rubble_cleared(st) and not Station.cleared(st),"Rubble cleared on arrival, but lorry still blocks repairs")
	check(not session.submit("factory_collect",load_wreck).ok,"Vehicle must park beside the wreck")
	var hand:=survey.duplicate()
	hand.good="diesel"
	check(not session.submit("factory_collect",hand).ok,"Stale diesel needs a vehicle")
	hand.good="wire"
	survivor.skills.mechanical=5
	check(session.submit("factory_dismantle",survey).ok,"Dismantle the lorry")
	var carried:int=session.submit("factory_collect",hand).amount
	check(carried>0 and not Station.cleared(st),"Partial salvage keeps the wreck")
	check(session.save_to(SAVE)==OK and session.load_from(SAVE),"Save partial station wreck")
	w=session._world
	st=w.frontier.station
	cart=w.Carts.get_cart(w,int(cart.id))
	check(st.lorry.surveyed==["vehicle"] and Station.Factory.total(st.lorry.stock)==46-carried,"Partial stock and survey persisted")
	check(not session.submit("station_start_repair").ok,"Partial salvage cannot unlock repair")
	check(not session.submit("station_repair",{"settler":w.settlers[0].id,"role":0}).ok,"Partial salvage cannot assign crew")
	check(w.Carts.order(w,cart,site.dock,true) and travel(w,cart,site.dock),"Drive from the yard to the wreck")
	check(not session.submit("factory_collect",load_wreck).ok,"Unload the leftover wood before collecting wreckage")
	var recovered:={}
	for trip in Station.SALVAGE.size():
		cart.cargo.clear()
		var load_result:=session.submit("factory_collect",load_wreck)
		check(load_result.ok and cart.cargo.size()==1,"Salvage one good per trip")
		recovered.merge(cart.cargo)
	var expected:=Station.SALVAGE.duplicate()
	expected.wire-=carried
	check(expected==recovered,"Recovered all remaining lorry goods")
	check(Station.cleared(st) and Station.cleared(session.snapshot.frontier.station),"Wreck cleared in world and snapshot")
	check(not session.submit("factory_collect",load_wreck).ok and not session.submit("recover_ruin",survey).ok,"No duplicate salvage")
	check(session.save_to(SAVE)==OK and session.load_from(SAVE),"Reload cleared lorry")
	w=session._world
	st=w.frontier.station
	cart=w.Carts.get_cart(w,int(cart.id))
	check(Station.cleared(st) and not st.repair_started and st.seconds==0,"Clearance persists without auto-starting repairs")
	check(not session.submit("station_repair",{"settler":w.settlers[0].id,"role":0}).ok,"Order required before assignment")
	check(session.submit("station_start_repair").ok and session.snapshot.frontier.station.repair_started,"Order repairs")
	check(not session.submit("station_start_repair").ok,"No repeat order")
	check(session.save_to(SAVE)==OK and session.load_from(SAVE),"Reload pending order")
	w=session._world
	st=w.frontier.station
	cart=w.Carts.get_cart(w,int(cart.id))
	check(st.repair_started and st.seconds==0,"Order persists before supplies arrive")
	check(w.Carts.order(w,cart,bay,true) and travel(w,cart,bay),"Return to the delivery bay")
	var people:=[w.settlers[0],w.settlers[1],w.settlers[2]]
	people[1].skills.metallurgy=1
	for i in 3:
		var p=people[i]
		p.position=Definitions.tile_center(Station.work_tile(st,i)+Vector2i.DOWN)
		check(session.submit("station_repair",{"settler":p.id,"role":i}).ok,"Assign "+Station.ROLES[i])
		check(not session.submit("station_repair",{"settler":p.id,"role":i}).ok,"Duplicate refused")
	w.Movement.advance(w,180)
	w._tick()
	check(st.seconds==0,"No work without parts")
	for good in Station.BILL:
		var left:=Station.missing(st,good)
		while left>0:
			cart.cargo={good:mini(w.Carts.capacity(cart),left+1)}
			var used:=Station.transfer(w,cart)
			check(used==mini(w.Carts.capacity(cart),left),"Capped delivery "+good)
			if used<=0: break
			left-=used
		check(cart.cargo.get(good,0)==1,"Extra stock remains "+good)
	check(Station.ready(st),"All materials on site")
	# A save from before the clearance requirement can have a crew already assigned.
	var cleared_lorry:Dictionary=st.lorry
	st.lorry=Station.fresh().lorry
	Station.tick(w,3600)
	check(st.seconds==0,"A full crew with every part still waits for lorry clearance")
	st.lorry=cleared_lorry
	st.repair_started=false
	Station.tick(w,3600)
	check(st.seconds==0,"A fully supplied crew still waits for an order")
	check(session.submit("station_start_repair").ok,"Start with workers already present")
	w._tick()
	check(st.seconds==Definitions.TICK,"All three crew working")
	people[0].combat.engaged=true
	Station.tick(w,3600)
	check(st.seconds==Definitions.TICK,"Combat pauses repairs")
	people[0].combat.engaged=false
	people[1].need_task="sleep"
	Station.tick(w,3600)
	check(st.seconds==Definitions.TICK,"Break pauses repairs")
	people[1].need_task=""
	Station.tick(w,12*3600)
	check(session.save_to(SAVE)==OK and session.load_from(SAVE),"Reload work in progress")
	w=session._world
	st=w.frontier.station
	check(Station.area(st)==yard,"Occupied yard stays put after reload")
	check(st.seconds==12*3600+Definitions.TICK and not Station.claimed(st),"Crew hours persisted")
	Station.tick(w,12*3600)
	session.publish()
	check(st.seconds==Station.DURATION and Station.claimed(st),"Final repair tick claims the region")
	check(session.snapshot.frontier.station.modifiers=={"Region 1 claimed":{}},"One empty region modifier")
	check(Station.held_count(st)==2 and Station.claimed(st,1),"Region 1 increments held count")
	Station.tick(w,3600)
	check(not session.submit("station_start_repair").ok and st.modifiers.size()==1,"No duplicate claim")
	check(w.place_building("storage",plot,0,true)!=null,"Permanent construction after claim")
	check(session.save_to(SAVE)==OK and session.load_from(SAVE) and session.snapshot.frontier.station.modifiers=={"Region 1 claimed":{}},"Claim persisted")
	check(not Station.claimed(Station.restore({"claimed":true,"modifiers":{"Region 1 claimed":{}},"seconds":999999})),"Incomplete save cannot grant ownership")
	var legacy:=Station.restore({"delivered":Station.BILL,"seconds":Station.DURATION,"claimed":false})
	check(Station.claimed(legacy) and legacy.repair_started,"Legacy completed repairs gain the claim")
	var blocked:=Station.fresh()
	blocked.delivered=Station.BILL.duplicate()
	blocked.seconds=Station.DURATION
	check(not Station.start_repair(blocked).ok and Station.restore(blocked).seconds==0,"No claim or saved progress with lorry present")
	check(not Station.cleared(Station.restore({"delivered":Station.BILL})),"Unstarted legacy repairs require clearance")
	legacy_yard()
	round_trips("pickup",9)
	round_trips("lorry",6)
	storage_trip()
	print("SUBSTATION_TEST ",checks," checks, ",failures," failures")
	quit(1 if failures else 0)


func legacy_yard():
	var w:=WorldState.new()
	w.create_map(812)
	var st:=w.frontier.station
	st.large=false
	st.x=-38
	st.delivered=Station.BILL.duplicate()
	st.seconds=3600.
	for i in 3:
		var person:=w.settlers[i]
		person.work_tile=Station.work_tile(st,i)
		person.position=Definitions.tile_center(person.work_tile)
		person.job=Station.REPAIR
		person.skills[Station.ROLES[i]]=1
	var vehicle:=w.Carts.create(w,Station.dock(st),"pickup")
	vehicle.mode="substation"
	# Reproduce the station record that predates the yard.
	st.erase("large")
	st.erase("lorry")
	st.erase("repair_started")
	st.erase("modifiers")
	check(w.save_to(SAVE)==OK,"Save legacy repairs")
	w=WorldState.load_from(SAVE)
	st=w.frontier.station
	check(st.large and st.seconds==3600. and Station.ready(st) and Station.cleared(st),"Legacy progress retained")
	check(DataSchema.vector2i_value(w.frontier.carts.back().site)==Station.dock(st),"Old order follows new gate")
	for i in 3:
		check(Station.assigned(st,w.settlers[i],i),"Old crew moved to new slot %d"%i)
	Station.tick(w,60)
	w.Movement.advance(w,600)
	Station.tick(w,60)
	check(st.seconds==3660.,"Crew can enter the new gate and resume")
	# A player already using the expansion strip keeps the old plot.
	w=WorldState.load_from(SAVE)
	w.drop_goods("wire",1,Vector2i(-31,112))
	w.frontier.station.x=-38
	for i in 3: w.settlers[i].position=Definitions.tile_center(Vector2i(-37+2*i,123))
	Station.migrate(w,{"x":-38})
	check(Station.area(w.frontier.station)==Rect2i(-38,118,10,5),"Existing land use preserved")

func travel(w:WorldState,cart:Dictionary,tile:Vector2i) -> bool:
	for step in 90:
		if cart.fuel_metres<=.0001:
			var helper:=w.settlers[9]
			helper.position=w.Carts.position(cart)
			helper.carried_good="diesel"; helper.carried_grade=2
			helper.carried_amount=1
			check(w.Carts.assign_delivery(w,cart,helper),"Refuel a supply run")
			w.Carts.tick(w)
			helper.position=Definitions.tile_center(w.depot)
		w.Movement.advance(w,15)
		w.Carts.tick(w)
		if w.Carts.position(cart).distance_to(Definitions.tile_center(tile))<.3 and cart.mode!="substation": return true
	return false

func round_trips(kind:String,trips:int):
	var w:=WorldState.new()
	w.create_map(812)
	w.needs_enabled=false
	var session:=SimulationSession.new(w)
	var works:Dictionary=w.Frontier.FACTORIES[34]
	var driver:=w.settlers[7]
	var origin:Vector2i=w.Frontier.Factory.dock(works,{"vehicle_kind":kind})
	var cart:=w.Carts.create(w,origin,kind)
	driver.position=Definitions.tile_center(origin)
	cart.fuel_metres=w.Carts.tank_metres(cart)
	check(w.Carts.assign_driver(w,cart,driver),"Assign "+kind+" at assembly plant")
	driver.driving=true
	driver.path.clear()
	var order:={"ruin":34,"cart":cart.id}
	check(not session.submit("station_salvage",order).ok,"No automatic survey")
	var initial:=w.Frontier.Factory.total(w.frontier.store_34_stock)
	w.frontier.store_34_surveyed.append("electrical_stores")
	w.frontier.store_34_surveyed.append("conveyor_hall")
	w.frontier.dismantled["34"]=["electrical_stores","conveyor_hall"]
	for trip in trips:
		var sent:=session.submit("station_salvage",order)
		check(sent.ok,"Dispatch %d %s"%[trip,sent.message])
		if not sent.ok: return
		check(cart.cargo.size()==1 and w.Carts.weight(cart)<=w.Carts.capacity(cart),"One repair part per run %d"%trip)
		check(travel(w,cart,Station.dock(w.frontier.station)),"Real drive to station %d"%trip)
		check(w.Carts.count(cart)==0,"No unrelated stock loaded")
		if trip+1<trips:
			check(w.Carts.order(w,cart,origin,true),"Return trip")
			check(travel(w,cart,origin),"Real drive back %d"%trip)
	check(Station.ready(w.frontier.station),"%d %s trips complete the bill"%[trips,kind])
	check(initial-w.Frontier.Factory.total(w.frontier.store_34_stock)==300,"Exactly 300 deducted from works")
	print(trips," ",kind," supply runs ",cart.distance_driven," metres")
	check(cart.distance_driven>0 and cart.fuel_metres<w.Carts.tank_metres(cart),"Fuel is required on supply runs")


func storage_trip():
	var w:=WorldState.new()
	w.research.cheat_unlock_all=true
	var store:=w.place_building("storage",Vector2i(39,42),0,true)
	check(store!=null,"Storage in home territory")
	if store==null: return
	var driver:=SettlerData.new()
	driver.id=w.next_id
	w.next_id+=1
	driver.position=Definitions.tile_center(store.entrance_tile())
	w.settlers.append(driver)
	var cart:=w.Carts.create(w,store.entrance_tile(),"pickup")
	check(w.Carts.assign_driver(w,cart,driver),"Staff storage pickup")
	driver.path.clear()
	driver.driving=true
	w.stock.wire=43
	w.stock["wire@2"]=22
	w.stock.steel=20
	var session:=SimulationSession.new(w)
	check(session.submit("station_vehicle",{"cart":cart.id}).ok,"Load directly at a Storage entrance")
	check(w.stock.wire==0 and w.stock["wire@2"]==5 and w.stock.steel==20,"Debit only loaded grades")
	check(cart.cargo=={"wire":43,"wire@2":17},"Physical graded load")
	check(w.frontier.station.delivered.is_empty(),"Nothing credited before travel")
	cart.cargo.clear()
	check(session.submit("station_vehicle",{"cart":cart.id}).ok,"Dispatch a partial load from storage")
	check(cart.cargo=={"wire@2":5} and w.stock.steel==20,"Spare space cannot mix in steel parts")
	cart.cargo={"wood":1}
	check(not session.submit("station_vehicle",{"cart":cart.id}).ok and w.stock.steel==20,"Incompatible dispatch keeps storage stock")
	cart.cargo.clear()
	w.stock.steel=0
	w.stock.transformer=4
	check(session.submit("station_vehicle",{"cart":cart.id}).ok,"Dispatch one oversized transformer")
	check(cart.cargo=={"transformer":1} and w.stock.transformer==3,"Storage retains everything that does not fit")
	check(w.relocate_building(store,Vector2i(-34,216),0).contains("claim"),"Relocation cannot bypass claim")
