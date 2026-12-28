extends SceneTree
const Bays=preload("res://scripts/gas_turbine_bays.gd")
const Flow=Bays.Byproducts
const View=preload("res://scripts/craft_works_view.gd")
const Contract=preload("res://scripts/asset_contract.gd")
var failures:=0
var checks:=0

func expect(condition:bool,label:String) -> void:
	checks+=1
	if not condition:
		failures+=1
		push_error(label)

func close(actual:float,target:float,label:String) -> void:
	expect(absf(actual-target)<.00001,"%s · got %.8f expected %.8f"%[label,actual,target])

func make_world() -> WorldState:
	var w:=WorldState.new()
	w.needs_enabled=false
	w.research.cheat_unlock_all=true
	return w

func plant(w:WorldState,grade:int,origin:=Vector2i(69,110)) -> BuildingData:
	var b:=w.place_building(Definitions.GAS_POWER_PLANTS[grade-1],origin,0,true)
	var worker:=SettlerData.new()
	worker.id=w.next_id
	w.next_id+=1
	worker.skills.electrical_engineering=5
	worker.position=Definitions.tile_center(b.work_tiles()[0])
	w.settlers.append(worker)
	expect(w.assign(worker,"Work",b.id),"Plant crew")
	worker.path.clear()
	worker.position=Definitions.tile_center(worker.work_tile)
	return b

func fit(w,b,kind:String,key:String) -> BuildingData:
	var site:=Bays.layout(b,key)
	var block=w.place_building(kind,site.tile,site.rotation,true)
	expect(block!=null,"Mount "+kind+" in "+key)
	return block

func fuels() -> void:
	for token in Bays.PENALTY:
		var f:=Flow.exhaust({token:100.},true)
		var total:float=f.carbon_dioxide+f.polluted_exhaust
		for qty in f.recovered.values(): total+=qty
		close(total,0 if token=="hydrogen" else 100,token+" conserved")
		if token=="hydrogen":
			expect(f.recovered.is_empty(),"No hydrogen byproducts")
		elif token in ["fuel_gas@3","coal_gas@3","methane","ethane","ethanol","methanol"]:
			close(f.recovered.carbon_dioxide,60,token+" capture")
			close(f.carbon_dioxide,40,token+" released")
		else:
			close(f.polluted_exhaust,2,token+" residual")
			close(f.carbon_dioxide,96.2,token+" converted")
			expect(f.recovered.size()==4,token+" traces")
	var mix:=Flow.exhaust({"hydrogen":30.,"methane":30.,"coal_gas":40.},true)
	close(mix.polluted_exhaust,.8,"Mixed residual")
	close(mix.carbon_dioxide,68.48,"Toxic blend excludes clean capture")
	for id in ["order_heat_3_7098bf9535d8","order_heat_4_8e0b188e7114","order_aluminium_1_a1a31aa7903a"]:
		var r:Dictionary=Definitions.RECIPES[id]
		var power:float=0.
		for entry in r.consumes:
			if entry.good=="electricity": power+=entry.qty*3600000./r.duration
		close(power,700. if id=="order_heat_3_7098bf9535d8" else 800.,id)

func combined(grade:int) -> void:
	var w:=make_world()
	var b:=plant(w,grade)
	var recovery:=fit(w,b,Definitions.HEAT_RECOVERY,"ES")
	var turbine:=fit(w,b,Definitions.STEAM_BLOCK,"WS")
	var treatment:=fit(w,b,Definitions.EXHAUST_TREATMENT,"EN")
	var site:=Bays.layout(b,"WN")
	expect(not w.placement_error(Definitions.EXHAUST_TREATMENT,site.tile,site.rotation,-1,true).is_empty(),"No duplicate scrubber")
	var conditioner:=fit(w,b,Definitions.CONDITIONER,"WN")
	w.stock={"water":4.*grade,"methane":100.*grade}
	for i in 60:w._production_tick(b)
	close(b.stats.electrical_kw,6250*grade,"Self-powered treatment + bottoming cycle")
	close(w.stock.water,0,"Recovery water charged")
	close(w.stock.carbon_dioxide,60.*grade,"Hourly CO2")
	close(w.get_cell(b.tile).pollution_fields.carbon_dioxide,40*grade,"Cell residual")
	close(recovery.inventory_buffers.steam,0,"Steam only spent once")
	close(turbine.inventory_buffers.hot_water,4.*grade,"Condensate")
	expect(b.stats.stack_generator and treatment.operation_working,"Rear generator fitted")
	var node:=Node3D.new()
	View.build(node,b)
	expect(not node.get_meta("rear_stack").visible and node.get_meta("stack_generator").visible,"Stack exchanged")
	var retrofit:Node3D=node.get_meta("stack_generator")
	if grade==2:
		expect(retrofit.find_child("Exhausttransition*",true,false)==null,"No redundant G1 inlets")
		expect(not node.find_child("Rearstackinlet",true,false).visible,"G2 rear inlet removed")
		expect(node.find_child("Northturbinedischarge",true,false).visible,"G2 discharge retained")
	var pad:AABB=retrofit.find_child("Generatorpad",true,false).get_aabb()
	var machine:AABB=retrofit.find_child("Groundalternator",true,false).get_aabb()
	close(pad.size.x,12.,"Pad width")
	close(pad.size.z,12.,"Pad depth")
	close(pad.position.y,.11,"Pad on yard surface")
	expect(pad.has_point(Vector3(10.7,.2,-1.3)),"Pad covers former stack axis")
	expect(machine.position.y>=.11 and machine.position.y<.49 and absf(machine.end.y-10.)<.2,"Grounded 10 m generator")
	expect(retrofit.find_child("*chimney*",true,false)==null and retrofit.find_child("Rearmanifold",true,false)==null,"No chimney stump")
	expect(node.find_child("Exhaustchimney342",true,false).visible,"Front stack retained")
	for part in node.get_meta("stack_services"): expect(not part.visible,"Original services disconnected")
	var scrubber_view:=Node3D.new()
	View.build(scrubber_view,treatment)
	expect(scrubber_view.get_meta("diverted_routes").visible and not scrubber_view.get_meta("normal_routes")[0].visible,"Treatment bypasses removed stack")
	var left:float=treatment.stats.scrubber_left
	w.stock={"hydrogen":100.*grade}
	for i in 60:w._production_tick(b)
	close(treatment.stats.scrubber_left,left,"No media wear on hydrogen")
	close(b.stats.electrical_kw,5000*grade,"Water shortage leaves GT on")
	expect(not treatment.operation_working and not turbine.operation_working,"Bypass")
	w.stock={"coal_gas":100.*grade}
	for i in 60:w._production_tick(b)
	close(w.stock.sulfur,.72*grade,"Sulphur recovery")
	close(w.stock.nitrogen,.36*grade,"Nitrogen recovery")
	close(w.stock.carbon,.54*grade,"Carbon recovery")
	close(w.stock.mineral_salts,.18*grade,"Salt recovery")
	close(w.get_cell(b.tile).pollution_fields.polluted_exhaust,2*grade,"Residual pollution")
	treatment.stats.scrubber_left=0.
	w.stock={"methane":100.*grade}
	w._production_tick(b)
	close(b.stats.exhaust_rate.carbon_dioxide,100*grade,"No filter bypass")
	w.stock["filter_media@2"]=1
	w._production_tick(b)
	close(w.stock["filter_media@2"],0.,"One replacement")
	var sim:=SimulationSession.new(w)
	expect(sim.submit("recovery_mode",{"building":recovery.id,"output":"hot_water"}).ok,"Switch mode")
	recovery.inventory_buffers.water=2.
	w._production_tick(b)
	close(recovery.inventory_buffers.hot_water,16.*grade/60,"Piped water to district heating")
	var path:="/private/tmp/power-extension-test.json"
	expect(w.save_to(path)==OK,"Save plant")
	var copy:=WorldState.load_from(path)
	copy.advance(Definitions.TICK)
	close(copy.get_building(b.id).stats.electrical_kw,5000*grade,"Reload paid hour")
	close(copy.get_building(recovery.id).inventory_buffers.hot_water,32.*grade/60,"Preserve hot water")
	treatment.under_construction=true
	w._production_tick(b)
	View.sync(node,b,.2)
	expect(node.get_meta("rear_stack").visible and not node.get_meta("stack_generator").visible,"Restore chimney")
	if grade==2:expect(node.find_child("Rearstackinlet",true,false).visible,"G2 rear inlet restored")
	for part in node.get_meta("stack_services"): expect(part.visible,"Original services restored")
	View.sync(scrubber_view,treatment,.2)
	expect(not scrubber_view.get_meta("diverted_routes").visible and scrubber_view.get_meta("normal_routes")[0].visible,"Normal routing restored")
	scrubber_view.free()
	node.free()
	expect(conditioner.stats.filter_left>0,"Independent filters")

func standalone() -> void:
	var w:=make_world()
	var unit:=w.place_building(Definitions.SCRUBBER,Vector2i(90,105),0,true)
	expect(unit!=null,"Standalone placement")
	w.production_state={"polluted_exhaust":100.}
	w._production_tick(unit)
	close(w.production_state.polluted_exhaust,100,"No grid, no treatment")
	for i in 60:
		close(w.Production.supply_power(w,1.),.00025,"15 kW demand")
		w._production_tick(unit)
	close(w.production_state.electricity,0,"Only 0.015 MWh used per hour")
	close(w.production_state.polluted_exhaust,0,"Treated industrial stream")
	close(w.get_cell(unit.tile).pollution_fields.polluted_exhaust,10,"Residual industrial toxic exhaust")
	close(w.stock.sulfur,3.6,"Industrial traces")
	var world:=make_world()
	var core:=plant(world,1,Vector2i(69,140))
	var connected:=world.place_building(Definitions.SCRUBBER,core.tile+Vector2i(15,-30),0,true)
	expect(connected!=null,"Connected standalone site")
	if connected==null: return
	world.stock={"methane":100.}
	world._production_tick(core)
	world._production_tick(connected)
	close(core.stats.electrical_kw,4985.,"Ducted standalone uses 15 kW")
	close(connected.stats.draw_kw,15.,"Stand-alone active")
	close(world.stock.carbon_dioxide,1.,"Single charge")
	fit(world,core,Definitions.EXHAUST_TREATMENT,"ES")
	world._production_tick(core)
	close(core.stats.electrical_kw,5000,"Attached unit takes precedence")
	close(world.stock.carbon_dioxide,2.,"No double recovery")
	close(connected.stats.draw_kw,0,"Bypass unused unit")

func shared_heat() -> void:
	var w:=make_world()
	var b:=plant(w,1)
	var a:=fit(w,b,Definitions.HEAT_RECOVERY,"ES")
	var c:=fit(w,b,Definitions.HEAT_RECOVERY,"WS")
	var site:=Bays.layout(b,"EN")
	expect(not w.placement_error(Definitions.HEAT_RECOVERY,site.tile,site.rotation,-1,true).is_empty(),"Maximum two recoveries")
	var gt:=fit(w,b,Definitions.TURBINE_BLOCK,"EN")
	var st:=fit(w,b,Definitions.STEAM_BLOCK,"WN")
	w.stock={"methane":150.,"water":12.}
	w._production_tick(b)
	close(b.stats.electrical_kw,8750.,"Steam runs alongside gas turbines")
	close(a.inventory_buffers.steam,0,"First block feeds local steam turbine")
	close(c.inventory_buffers.steam,2./60.,"Second block receives surplus exhaust only")
	close(b.stats.exhaust_rate.carbon_dioxide,150.,"Running gas turbines emit")
	gt.enabled=false
	w._production_tick(b)
	close(c.inventory_buffers.steam,2./60.,"No duplicate heat")
	a.enabled=false
	c.enabled=false
	w.Industry.Thermal.add(st,"steam",2./60.,1000)
	w._production_tick(b)
	close(b.stats.electrical_kw,5625.,"Half steam inlet supply")
	close(st.inventory_buffers.steam,0,"External inlet drained")
	w._production_tick(b)
	close(b.stats.electrical_kw,5000.,"No phantom steam")

func visuals() -> void:
	for kind in [Definitions.HEAT_RECOVERY,Definitions.STEAM_BLOCK,Definitions.EXHAUST_TREATMENT,Definitions.SCRUBBER]:
		var b:=BuildingData.new()
		b.kind=kind
		b.tile=Vector2i(69,110)
		for turn in 4:
			b.quarter_turns=turn
			b.stats.bay=Bays.BAYS.keys()[turn]
			var node:=Node3D.new()
			View.build(node,b)
			for port in WorldState.Industry.ports(b):
				var marker=node.find_child("Port_"+port.id,true,false)
				expect(marker!=null,kind+" "+port.id)
				if marker!=null:
					var point:Vector3=b.world_position()+Contract.rotate_position(marker.position,turn)
					close(point.distance_to(port.position),0,kind+" "+port.id+" turn "+str(turn))
			if kind in [Definitions.SCRUBBER,Definitions.EXHAUST_TREATMENT]:
				var stacks:=node.find_children("Hallflue*","MeshInstance3D",true,false)
				expect(stacks.size()==6,"Six stacks")
				var tall:=0
				for stack in stacks:
					var h:float=stack.get_aabb().end.y
					if h>30:tall+=1
					expect(absf(h-37)<.01 or absf(h-27)<.01,"Chimney height "+str(h))
				expect(tall==3,"Three 25 m flues")
			if kind==Definitions.HEAT_RECOVERY:
				expect(node.find_child("Upper"+b.stats.bay,true,false)!=null,"Upper duct")
			if kind in [Definitions.HEAT_RECOVERY,Definitions.EXHAUST_TREATMENT] and b.stats.bay.ends_with("N"):
				var bypass:Node3D=node.get_meta("diverted_routes")
				expect(not bypass.visible,"No bypass until the rear stack is removed")
				b.stats.divert_exhaust=true
				View.sync(node,b,0.)
				expect(bypass.visible and bypass.find_child("Low"+b.stats.bay,true,false)!=null,"Rear duct connects "+b.stats.bay)
				expect((bypass.find_child("High"+b.stats.bay,true,false)!=null)==(kind==Definitions.HEAT_RECOVERY),"Second duct only for heat recovery")
				for route in node.get_meta("normal_routes"): expect(not route.visible,"No open duct at removed stack")
				b.stats.divert_exhaust=false
				View.sync(node,b,0.)
				expect(not bypass.visible,"Bypass removed with treatment")
			node.free()

func _init() -> void:
	fuels()
	standalone()
	combined(1)
	combined(2)
	shared_heat()
	visuals()
	print("Power extensions · ",checks," checks · failures ",failures)
	quit(int(failures>0))
