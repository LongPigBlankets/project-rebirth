extends SceneTree
var checks:=0
var failures:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func world() -> WorldState:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	for token in w.stock: w.stock[token]=1000
	return w
func person(w,tile:=Vector2i(35,35)) -> SettlerData:
	var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.position=Definitions.tile_center(tile); w.settlers.append(s); return s
func builder(w,b) -> SettlerData:
	var s:=person(w,Vector2i(35+w.settlers.size(),35)); expect(w.assign(s,"Work",b.id),"Builder assigned to "+b.kind)
	s.need_task=""; s.position=Definitions.tile_center(s.work_tile); s.path.clear(); return s

func check_cargo_rules() -> void:
	var w:=world()
	var tile:=Vector2i(35,35)
	var worker:=person(w,tile)
	for kind in ["pickup","lorry"]:
		var truck:=w.Carts.create(w,tile,kind)
		truck.driver=999
		truck.mode="site"
		worker.carried_good="wood"
		worker.carried_amount=2
		expect(w.Carts.assign_delivery(w,truck,worker),"Empty "+kind+" accepts a delivery")
		expect(w.Carts.load_cargo(truck,"wire@2",7)==7,"First load selects wire")
		expect(w.Carts.load_cargo(truck,"wire",2)==2,"Grades of wire can share a load")
		expect(w.Carts.load_cargo(truck,"wood",1)==0,"Reject another good on "+kind)
		w.Carts.tick(w)
		expect(worker.carried_amount==2 and truck.cargo=={"wire@2":7,"wire":2},"Recheck at arrival without losing goods")
		var refused:=SimulationSession.new(w).submit("cart_deliver",{"cart":truck.id,"settler":worker.id})
		expect(not refused.ok and refused.message==w.Carts.UNLOAD_FIRST and worker.job=="Idle","Explain incompatible orders before assigning")
		expect(w.Carts.delivery_target(w,worker).is_empty(),"Skip incompatible automatic targets")
		worker.carried_good="wire"
		expect(w.Carts.delivery_target(w,worker).get("cart")==truck.id,"Accept matching automatic deliveries")
		worker.carried_good="diesel"; worker.carried_grade=2
		truck.fuel_metres=w.Carts.tank_metres(truck)-w.Carts.unit_metres(truck)
		expect(w.Carts.assign_delivery(w,truck,worker),"Refuel a loaded "+kind)
		w.Carts.tick(w)
		expect(is_equal_approx(truck.fuel_metres,w.Carts.tank_metres(truck)) and worker.carried_amount==1 and w.Carts.count(truck)==9,"Only the tank receives fuel")
		truck.cargo={"wire":1,"wood":1}
		expect(w.Carts.load_cargo(truck,"wood",2)==0 and w.Carts.count(truck)==2,"Preserve legacy mixed loads for unloading")
		truck.cargo={"wire":0}
		var limit:=60 if kind=="pickup" else 1000
		expect(w.Carts.capacity(truck)==limit and w.Carts.load_cargo(truck,"wood",limit+1)==limit,"Fill "+kind+" to its limit despite zero balances")
		expect(w.Carts.load_cargo(truck,"wood",1)==0,"No overfill on "+kind)
		truck.cargo.clear()
		var maximum:=1 if kind=="pickup" else 14
		expect(w.Carts.load_cargo(truck,"transformer",1)==1,"First transformer")
		expect(w.Carts.load_cargo(truck,"transformer@2",maximum)==maximum-1,kind+" shares the weight limit across grades")
		expect(w.Carts.count(truck)==maximum and w.Carts.weight(truck)==50*maximum and w.Carts.full(truck),"Full transformer load on "+kind)
		expect(w.Carts.deck_full(truck)==(kind=="lorry"),kind+" distinguishes deck space from payload weight")
		expect(w.Carts.load_cargo(truck,"transformer",1)==0,"No part units above weight limit")
		truck.cargo.clear()
		var boards:=120 if kind=="pickup" else 2000
		expect(w.Carts.load_cargo(truck,"printed_circuit_board",1)==1 and w.Carts.weight(truck)==0.5,"Half a weight unit for one circuit board")
		expect(w.Carts.load_cargo(truck,"printed_circuit_board@2",boards)==boards-1,kind+" shares board capacity across grades")
		expect(w.Carts.full(truck) and w.Carts.weight(truck)==limit and w.Carts.load_cargo(truck,"printed_circuit_board",1)==0,"No extra board on a full "+kind)
		truck.mode="manual"
	for kind in ["cart","wheelbarrow"]:
		var small:=w.Carts.create(w,tile,kind)
		expect(w.Carts.load_cargo(small,"transformer",1)==0 and small.cargo.is_empty(),kind+" cannot carry a transformer")
	for good in ["motor","compressor","hydraulic_equipment","engine"]:
		var weight:=20 if good=="engine" else 10
		expect(Definitions.unit_weight(good)==weight,good+" weight")
		expect(worker.carry_capacity(good)==0 and w.Carts.room_for({"vehicle_kind":"wheelbarrow","cargo":{}},good)==0,good+" too heavy for hand transport")
		expect(w.Carts.room_for({"vehicle_kind":"cart","cargo":{}},good)==(1 if good=="engine" else 2),good+" cart capacity")
	expect(worker.carry_capacity("transformer")==0,"No hand transport of transformers")
	expect(worker.carry_capacity("printed_circuit_board")==4,"Four boards fit in a worker's hands")
	for good in Definitions.GOODS:
		expect(Definitions.GOODS[good].weight>0,"Positive unit weight for "+good)
	var cart:=w.Carts.create(w,tile)
	expect(w.Carts.capacity(cart)==20 and w.Carts.load_cargo(cart,"wood",12)==12 and w.Carts.load_cargo(cart,"wire",30)==8,"Motorised cart can still mix goods")

func _init() -> void:
	check_cargo_rules()
	var hours := {"tent": 2, "latrine": 6, "bridge_g2": 120, "bridge_g3": 360, "bridge_g4": 720,
		"garden_g1": 4, "garden_g2": 12, "garden_g4": 96, "water_pipe": 1, "water_pipe_elbow": 1, "hot_water_pipe": 1, "hot_water_pipe_elbow": 1}
	# A one-tile belt is half a normal section.
	for grade in [1,2,3,4]:
		for wide in ["single","double"]: hours["flat_conveyor_g%d_%s_half"%[grade,wide]]=24
	hours["molten_channel_g1_half"]=24
	hours.merge({"gas_pipe":2,"gas_pipe_half":1,"gas_pipe_corner":1,"gas_pipe_splitter":1,"power_pole_g1":6,"mixer_g1":36,"mixer_g2":72,"mixer_g3":96,"basic_oven":24,"machine_tool_g1":36,"machine_tool_g3":72,"machine_tool_g4":96,"machine_tool_g5":108,"flow_heater_g1":72,"flow_heater_g2":96,"flow_heater_g3":120,"gas_reactor_g1":72,"gas_reactor_g2":96,"gas_reactor_g3":120,"press_g2":72,"press_g3":96,"press_g4":120,"rolling_mill_g2":96,"rolling_mill_g3":120,"coker_g1":96,"coker_g2":120,"coker_g3":144,"liquid_reactor_g1":48,"liquid_reactor_g2":72,"liquid_reactor_g3":96,"liquid_reactor_g4":120,"contactor_g1":48,"contactor_g2":72,"contactor_g3":96,"contactor_g4":120})
	hours.merge({"compressor_g2":72,"compressor_g3":96,"compressor_g4":120,"condenser_g2":96,"condenser_g3":120,"drawing_extrusion_g2":96,"drawing_extrusion_g3":120,"electrolyser_g2":72,"electrolyser_g3":120,"settling_tank_g2":96,"granulator_g2":96,"granulator_g3":144})
	for kind in Definitions.BUILDING_TYPES:
		var expected: int = hours.get(kind, 48)
		expect(preload("res://scripts/construction.gd").duration(kind)==expected*3600,"Duration: "+kind)
	for kind in ["tent","latrine","kiln","storage","trap"]:
		var w:=world(); var before: float=w.stock.wood
		var b:=w.place_building(kind,Vector2i(20,20),0)
		expect(b!=null and b.under_construction and not w.usable_building(b),"New site unavailable: "+kind)
		expect(b.worker_capacity()==2 and b.work_tiles().size()>=2,"Site has two builder slots: "+kind)
		var a:=builder(w,b)
		w.Construction.tick(w,b,3600); expect(b.construction_progress==0,"One builder cannot progress: "+kind)
		var c:=builder(w,b); var extra:=person(w)
		expect(not w.assign(extra,"Work",b.id),"Third builder rejected")
		c.need_task="sleep"; w.Construction.tick(w,b,3600); expect(b.construction_progress==0,"Sleeping worker pauses crew")
		c.need_task=""; c.position+=Vector3(5,0,0); w.Construction.tick(w,b,3600); expect(b.construction_progress==0,"Assigned but absent builder doesn't count")
		c.position=Definitions.tile_center(c.work_tile)
		var duration: float=w.Construction.duration(kind)
		w.Construction.tick(w,b,duration-60)
		expect(b.under_construction and b.construction_progress==duration-60 and b.batches==0,"No early completion or production: "+kind)
		b.enabled=false; w.Construction.tick(w,b,60); expect(b.under_construction,"Disabled site pauses")
		b.enabled=true; w.Construction.tick(w,b,60)
		expect(not b.under_construction and w.usable_building(b),"Completes exactly at requested crew time: "+kind)
		expect(w.stock.wood==before-DataSchema.number(w.Construction.cost(kind).get("wood")),"Construction doesn't charge materials twice")
		if Definitions.worker_slots(kind)==0: expect(a.workplace_id<0 and c.workplace_id<0,"Zero-staff facility releases builders")
	# Exercise the actual simulation clock, rather than only the construction helper.
	var w:=world(); var b:=w.place_building("tent",Vector2i(20,20),0); builder(w,b); builder(w,b)
	w.advance(7140); expect(b.under_construction and b.construction_progress==7140,"Fixed-step simulation keeps tent unfinished before two hours")
	w.advance(60); expect(not b.under_construction,"Fixed-step simulation completes tent at two active hours")
	# Incomplete sites persist; absent fields in old saves retain completed buildings.
	w=world(); b=w.place_building("storage",Vector2i(40,40),0); builder(w,b); builder(w,b); w.Construction.tick(w,b,3600)
	w.save_to("/private/tmp/rebirth-build-time-save.json")
	var loaded:=WorldState.load_from("/private/tmp/rebirth-build-time-save.json")
	var restored:=loaded.get_building(b.id)
	expect(restored.under_construction and restored.construction_progress==3600 and restored.worker_capacity()==2,"Construction state survives save/load")
	expect(not BuildingData.from_dict({"kind":"tent"}).under_construction,"Old buildings do not restart construction")
	# New founder vehicles and persistence; no extra fuel is granted.
	w=WorldState.new(); w.create_map(12345); w.needs_enabled=false
	expect(w.frontier.carts.size()==2,"Two arrival vehicles")
	var broken: Dictionary={}; var truck: Dictionary={}
	for cart in w.frontier.carts:
		expect(cart.vehicle_kind=="pickup" and cart.fuel_metres==0 and cart.cargo.is_empty(),"Pickup starts empty and dry")
		expect(w.settlers.any(func(s): return s.position.distance_to(w.Carts.position(cart))<10),"Truck beside founders")
		if cart.broken: broken=cart
		else: truck=cart
	expect(not broken.is_empty() and not truck.is_empty() and w.stock["diesel@2"]==0,"Exactly one broken, one functional, no fuel")
	var s: SettlerData=w.settlers[-1]
	expect(not w.Carts.assign_driver(w,broken,s) and not w.Carts.assign_delivery(w,broken,s),"Wreck cannot drive or accept deliveries")
	expect(w.Carts.assign_salvage(w,broken,s),"Wreck can be assigned for salvage")
	w.Carts.tick(w); expect(w.frontier.carts.size()==2,"No salvage before settler reaches wreck")
	s.position=w.Carts.position(broken); s.path.clear(); w.Carts.tick(w)
	expect(w.frontier.carts.size()==1 and w.ground_goods.any(func(p): return p.good=="scrap" and p.quantity==30),"Arrival dismantles wreck into one thirty-Scrap pile")
	var piles:=w.ground_goods.size(); w.Carts.tick(w); expect(w.ground_goods.size()==piles,"Salvage is not duplicated")
	w.Carts.assign_driver(w,truck,s); s.position=w.Carts.position(truck); s.path.clear(); w.Carts.tick(w)
	expect(s.driving and s.walking_speed()==0.3,"Pickup uses five-times walking speed")
	w.Carts.order(w,truck,Vector2i(44,55),false)
	var start: Vector3=s.position; w.advance(120)
	expect(s.position.distance_to(start)<0.001 and truck.fuel_metres==0,"No fuel means no driving movement")
	# Another settler physically delivers fuel, even to an empty tank.
	var fueler: SettlerData=w.settlers[-2]; fueler.carried_good="diesel"; fueler.carried_grade=2; fueler.carried_amount=1
	expect(w.Carts.assign_delivery(w,truck,fueler),"Fuel delivery order accepted")
	fueler.position=w.Carts.position(truck)+Vector3(0,0,1.1); fueler.path.clear(); w.Carts.tick(w)
	expect(truck.fuel_metres==3000 and fueler.carried_amount==0,"One delivered fuel gives a pickup three kilometres")
	fueler.position+=Vector3(5,0,0); w.advance(60)
	expect(s.position.distance_to(start)>1 and truck.fuel_metres<3000,"Fuelled pickup actually drives")
	expect(is_equal_approx(truck.distance_driven,3000-truck.fuel_metres),"Fuel consumed by metres driven")
	truck.cargo={"wood":60}; w.Carts.tick(w); expect(truck.mode=="unload","Full pickup automatically seeks storage")
	w.Carts.release(w,truck); expect(s.cart_id<0 and truck.driver<0,"Release settler unlinks pickup driver")
	w.save_to("/private/tmp/rebirth-pickup-save.json"); loaded=WorldState.load_from("/private/tmp/rebirth-pickup-save.json")
	expect(loaded.frontier.carts.size()==1 and loaded.frontier.carts[0].vehicle_kind=="pickup" and not loaded.frontier.carts[0].broken,"Truck save/load does not respawn salvaged wreck")
	expect(loaded.frontier.carts[0].cargo.wood==60 and is_equal_approx(loaded.frontier.carts[0].fuel_metres,truck.fuel_metres),"Truck cargo and remaining fuel persist")
	var session := SimulationSession.new(loaded)
	var spawn := session.submit("cheat", {"command": "spawn lorry"})
	expect(spawn.ok and session.snapshot.frontier.carts.size() == 2, "Terminal spawns a lorry in the settlement")
	if spawn.ok:
		var lorry: Dictionary = session.snapshot.frontier.carts.back()
		expect(loaded.Carts.load_cargo(loaded.frontier.carts.back(),"wire",1000)==1000,"Load a full lorry")
		var save_path := "/private/tmp/rebirth-lorry-%d.json" % OS.get_process_id()
		expect(lorry.vehicle_kind == "lorry" and session.save_to(save_path) == OK and session.load_from(save_path), "Lorry can be saved and loaded")
		lorry = session.snapshot.frontier.carts.back()
		expect(lorry.cargo=={"wire":1000},"All 1000 units survive save and reload")
		expect(lorry.vehicle_kind == "lorry" and w.Carts.display_name(lorry) == "Lorry", "Lorry keeps its model kind after a save round trip")
		if FileAccess.file_exists(save_path): DirAccess.remove_absolute(save_path)
	print("BUILD_TIME_TRUCKS_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
