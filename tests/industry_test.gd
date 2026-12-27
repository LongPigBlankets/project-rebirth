extends SceneTree
const Inventory=preload("res://scripts/graded_inventory.gd")
## Clear, level ground for 36 tiles each way.
const SITE:=Vector2i(60,98)
const AT:=SITE+Vector2i(10,4)
const Line=preload("res://tests/steel_line.gd")
var checks:=0
var failures:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func worker(w,b,id: int) -> SettlerData:
	var s:=SettlerData.new(); s.id=id; s.position=Definitions.tile_center(b.entrance_tile()+Vector2i(2,id%4))
	if w.Industry.is_module(b): s.position=Definitions.tile_center(Vector2i(65,55))
	w.settlers.append(s)
	expect(w.assign(s,"Work",b.id),"Assign worker "+str(id))
	s.position=Definitions.tile_center(s.work_tile); s.path.clear()
	return s
func world() -> WorldState:
	var w:=WorldState.new(); w.needs_enabled=false
	w.research.cheat_unlock_all=true
	return w
func staff_modules(w,n) -> void:
	for kind in n:
		if kind=="rudimentary_ventilation": continue
		for i in range(2): worker(w,n[kind],100+w.settlers.size())
func network(w) -> Dictionary:
	var offsets={"process_chamber":Vector2i(0,0),"heat_source":Vector2i(3,-10),"carbon_feeder":Vector2i(10,-6),"rudimentary_ventilation":Vector2i(20,0),"casting_mould":Vector2i(-10,20),"cooling":Vector2i(-21,20)}
	var result: Dictionary={}
	for kind in offsets:
		var tile: Vector2i=AT+offsets[kind]
		var turn:=3 if kind in ["heat_source","carbon_feeder"] else 2 if kind=="rudimentary_ventilation" else 1 if kind in ["casting_mould","cooling"] else 0; expect(w.placement_error(kind,tile,turn,-1,true).is_empty(),"Place completed module "+kind+": "+w.placement_error(kind,tile,turn,-1,true))
		result[kind]=w.place_building(kind,tile,turn,true)
		if kind=="carbon_feeder": w.set_recipe(result[kind],"carbon_charcoal")
	preload("res://tests/steel_line.gd").coolant(w,AT)
	w.industry.rebuild(w)
	return result
func _init() -> void:
	for id in Definitions.RECIPES:
		var r: Dictionary=Definitions.RECIPES[id]
		expect(Definitions.BUILDING_TYPES.has(r.building_type),"Recipe building exists: "+id)
		for e in r.consumes+r.produces: expect(Definitions.GOODS.has(e.good),"Recipe good exists: "+e.good)
	for id in Definitions.BUILDING_TYPES:
		for r in Definitions.BUILDING_TYPES[id].allowed_recipes: expect(not Definitions.recipe_for(id,r).placeholder,"Allowed recipe resolves: "+r)
	var s:=SettlerData.new()
	expect(not s.can_carry("coal"),"Coal remains research gated")
	expect(s.can_carry("steel") and s.can_carry("broken_weapons"),"New physical goods are haulable")
	var g: Dictionary={"iron":2.0,"iron@2":4.0,"iron@3":2.0,"wood":10.0}
	expect(Inventory.plan(g,Definitions.RECIPES.order_tool_1_053d592c6b00.consumes).items.get("iron",0)==2,"G1 tools prefer the lowest grade of iron")
	expect(not Inventory.plan(g,Definitions.RECIPES.refine_iron.consumes).ok,"Refining also needs fuel")
	expect(Inventory.plan(g,Definitions.RECIPES.improved_tools_iron.consumes).items.get("iron@3",0)==1,"Refined Iron permits Tools G3")
	g["iron@2"]=0; g["iron@3"]=0; g.iron=20
	expect(not Inventory.plan(g,Definitions.RECIPES.improved_tools_iron.consumes).ok,"Iron G1 cannot produce Tools G3")
	var w:=world(); var b:=w.place_building("workshop",Vector2i(20,20),0,true); s=worker(w,b,1); s.skills.mechanical=1
	for r in ["repair_tools","scrap_tools","improved_tools_iron","improved_tools_steel"]:
		for token in w.stock: w.stock[token]=0
		var recipe: Dictionary=Definitions.RECIPES[r]
		for e in recipe.consumes: Inventory.add(w.stock,e.good,e.qty,e.min_grade)
		w.set_recipe(b,r); b.progress=recipe.duration-1; w._production_tick(b)
		expect(Inventory.quantity(w.stock,"tool",recipe.produces[0].grade,recipe.produces[0].grade)==recipe.produces[0].qty,"Produce grade-correct tools: "+r)
		expect(Inventory.quantity(w.stock,"tool")==recipe.produces[0].qty,"No duplicated G1 outputs: "+r)
	var normal: float=s.working_speed; s.basic_tool=true; s.tool_grade=3
	expect(s.working_speed==normal,"Tool grades do not add unrequested speed bonuses")
	w=world(); w.research.cheat_unlock_all=false
	w.stock.iron=100; w.record_product("iron",20,2)
	expect(not w.research.unlocked("workshop_upgrade"),"Existing stock and Iron G2 do not trigger 10 Iron G1")
	w.record_product("iron",9); expect(not w.research.unlocked("workshop_upgrade"),"Nine Iron G1 remains locked")
	w.record_product("iron",1); expect(w.research.unlocked("workshop_upgrade") and w.research.unlocked("steelmaking"),"Ten Iron G1 unlocks Workshop and modular steelmaking")
	b=w.place_building("advanced_workshop",Vector2i(20,20),0,true); s=worker(w,b,1)
	for id in Definitions.BUILDING_TYPES.workshop.allowed_recipes: expect(id in Definitions.BUILDING_TYPES.advanced_workshop.allowed_recipes,"Workshop inherits "+id)
	for id in ["workshop","scrap_tools"]:
		var r: Dictionary=Definitions.RECIPES[id]
		for token in w.stock: w.stock[token]=0
		for e in r.consumes: Inventory.add(w.stock,e.good,e.qty,e.min_grade)
		w.set_recipe(b,id); b.progress=r.duration-1; w._production_tick(b)
		for e in r.produces: expect(Inventory.quantity(w.stock,e.good,e.grade,e.grade)==e.qty,"Workshop produces "+id)
	expect(not w.recipe_unlocked("repair_weapons"),"Weapons require steel milestone")
	w.record_product("steel",10)
	w.stock.broken_weapons=1; w.stock.steel=1; w.set_recipe(b,"repair_weapons"); b.progress=28800-1; w._production_tick(b)
	expect(w.stock.melee_weapons==1 and w.stock.broken_weapons==0 and w.stock.steel==0,"Weapon repair consumes broken weapon and steel")
	_test_modules(); _test_grades_and_cache(); _test_rotations_and_migration(); _test_staffing_feedback()
	print("INDUSTRY_TESTS: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
func near(value:float,wanted:float,label:String) -> void: expect(absf(value-wanted)<=1e-6+absf(wanted)*1e-4,"%s: %s, wanted %s"%[label,value,wanted])
func _test_modules() -> void:
	var w:=world(); var n:=network(w); var furnace:=Line.iron(w,AT,24.)
	var chamber: BuildingData=n.process_chamber; var vent: BuildingData=n.rudimentary_ventilation
	expect(w.walkable(w.Industry.outlet(chamber,"iron")),"Iron input remains accessible with all modules attached")
	for port in ["heat","carbon","air","molten"]: expect(w.industry.connected(w,chamber,port)!=null,"Matching port connects: "+port)
	for turns in range(4):
		var a:=BuildingData.new(); a.kind="heat_source"; a.quarter_turns=turns
		var ports:=w.Industry.ports(a)
		var sorts:=ports.map(func(p): return [p.transport,p.kind])
		for sort in [["bulk","in",2],["heat","out",1],["exhaust","out",1],["liquid","in",1],["steam","out",1],["hot_water","out",1]]: expect(sorts.count([sort[0],sort[1]])==sort[2],"Rotated Heat Source: %d %s %s"%[sort[2],sort[0],sort[1]])
		for p in ports: expect(Rect2i(a.tile,a.footprint()).has_point(p.cell),"Rotated port stays on footprint")
	var extra:=SettlerData.new(); extra.id=99; extra.position=Definitions.tile_center(Vector2i(60,50)); w.settlers.append(extra)
	expect(not w.assign(extra,"Work",vent.id),"Ventilation takes no workers")
	w.industry.tick(w); expect(vent.stats.airflow==0 and "No cable" in vent.status,"The motor stands still without a cable: "+vent.status)
	# 5 kW for one minute, in MWh. power_line_test.gd covers the cables.
	var minute:=5./1000./60.; near(vent.stats.fan_draw,minute,"It asks for 5 kW")
	w.production_state.electricity=1.; w.industry.tick(w); near(vent.stats.airflow,0.,"The settlement's pool does not reach it"); w.production_state.electricity=0.
	near(w.Production.supply_power(w,1.),0.,"And it asks nothing of the pool")
	vent.stats.wired=minute; w.industry.tick(w); near(vent.stats.airflow,6.,"With all of it the blower runs flat out"); expect("Motor running" in vent.status,vent.status); near(DataSchema.number(vent.stats.wired),0.,"And uses it up")
	vent.stats.wired=minute*.5; w.industry.tick(w); near(vent.stats.airflow,3.,"Half the electricity, half the air"); expect("Short of electricity" in vent.status,vent.status)
	vent.mode="paused"; w.industry.tick(w); expect(vent.stats.fan_draw==0,"A paused one asks for nothing"); vent.mode="production"
	w.stock["engine@3"]=1
	expect(w.Industry.install_engine(w,vent,true) and vent.inventory_buffers.get("engine@3")==1,"Mount a graded engine")
	expect(w.Industry.install_engine(w,vent,false) and w.stock["engine@3"]==1,"Removal preserves the original engine grade")
	w.stock.engine=1
	expect(w.Industry.install_engine(w,vent,true) and w.stock.engine==0,"Engine is withdrawn from stock exactly once")
	expect(not w.Industry.install_engine(w,vent,true),"Cannot install twice")
	w.industry.tick(w); expect(vent.stats.airflow==6 and vent.stats.fan_draw==0,"The Engine takes over and the motor asks for nothing")
	for s in w.settlers: s.need_task="sleep"
	w.industry.tick(w); expect(vent.stats.airflow==6,"Engine keeps ventilation running without staff")
	staff_modules(w,n)
	w.stock.charcoal=4
	for i in range(2):
		n.carbon_feeder.progress=Definitions.RECIPES.carbon_charcoal.duration-1
		w.industry.tick(w)
	expect(chamber.progress>0 and chamber.inventory_buffers.molten_hematite==12 and chamber.inventory_buffers.carbon==2 and furnace.inventory_buffers.molten_hematite==12,"Molten iron comes down the channel, and carbon from its source")
	expect(not w.set_recipe(chamber,"steel_g2"),"Cannot overwrite an active batch with a different grade")
	n.carbon_feeder.enabled=false; var progress: float=chamber.progress
	w.industry.tick(w); expect(chamber.progress==progress,"A disabled carbon source pauses processing")
	n.carbon_feeder.enabled=true
	w.save_to("/private/tmp/rebirth-industry-batch.json")
	var loaded:=WorldState.load_from("/private/tmp/rebirth-industry-batch.json")
	for s in loaded.settlers:
		if s.workplace_id>=0 and s.need_task.is_empty(): s.path.clear(); s.position=Definitions.tile_center(s.work_tile)
	expect(loaded.get_building(chamber.id).progress==chamber.progress,"Industrial progress survives save/load")
	for i in range(2000): loaded.industry.tick(loaded)
	var steel:=0
	for pile in loaded.ground_goods:
		if pile.good=="steel": steel+=pile.quantity; expect(pile.grade==1,"Cooling preserves steel grade")
	expect(steel==12 and loaded.research.progress("steel_produced")==12,"Cooling outputs exactly twelve physical steel; no lost/duplicated batches after load")
	expect(loaded.stock.steel==0,"Finished steel awaits hauling; not remote stock credit")
	expect(is_zero_approx(loaded.get_building(furnace.id).inventory_buffers.molten_hematite) and loaded.stock.charcoal==0,"Steel chain conserves all recipe inputs")
	w=world(); n=network(w); chamber=n.process_chamber; vent=n.rudimentary_ventilation
	w.stock.engine=1; w.Industry.install_engine(w,vent,true)
	staff_modules(w,n)
	w.stock["iron@2"]=3; w.stock.charcoal=4; w.stock.coal=3
	w.set_recipe(chamber,"steel_g2")
	n.carbon_feeder.tile+=Vector2i.UP; w.industry.dirty=true; w.industry.tick(w)
	expect(chamber.progress==0 and w.stock["iron@2"]==3,"A one-tile connection gap prevents consuming inputs")
	n.carbon_feeder.tile-=Vector2i.UP; w.industry.dirty=true
	# Three 8h heat cycles, 16h chamber, then two 1h stages.
	for i in range(2700): w.industry.tick(w)
	expect(w.ground_goods.size()==1 and w.ground_goods[0].good=="steel" and w.ground_goods[0].grade==2,"Higher-grade steel flows automatically through mould and cooling")
func _test_grades_and_cache() -> void:
	var w:=world(); var storage:=w.place_building("storage",Vector2i(20,20),0,true)
	var s:=SettlerData.new(); s.id=1; s.position=Definitions.tile_center(Vector2i(25,25)); w.settlers.append(s)
	w.drop_goods("tool",3,Vector2i(25,25),false,3)
	expect(w.assign_pickup(s,w.ground_goods[0].id),"Graded tool pile can be collected")
	s.path.clear(); w._loose_tick(s)
	expect(s.carried_grade==3 and s.carried_amount==2 and w.ground_goods[0].quantity==1,"Pickup preserves Tools G3")
	w.assign(s,"Work",storage.id); s.position=Definitions.tile_center(storage.entrance_tile()); s.path.clear(); w._loose_tick(s)
	expect(Inventory.quantity(w.stock,"tool",3,3)==2,"Storage delivery preserves grade")
	expect(Inventory.equip(w,s) and s.tool_grade==3,"Tool pickup selects real available grade")
	w.save_to("/private/tmp/rebirth-industry-grades.json"); var restored:=WorldState.load_from("/private/tmp/rebirth-industry-grades.json")
	expect(restored.settlers[0].tool_grade==3 and Inventory.quantity(restored.stock,"tool",3,3)==1,"Equipped and stored grades survive save/load")
	w=WorldState.new(); w.create_map(); w.needs_enabled=false
	expect(Definitions.in_valley(Vector2i(124,-25)) and not Definitions.in_valley(Vector2i(125,-25)) and Definitions.on_map(Vector2i(125,-25)),"Land continues past the original valley")
	var cache: Dictionary={}
	for c in w.caches:
		if c.id=="northeast_weapons": cache=c
	expect(not cache.is_empty() and not cache.discovered,"New northeast weapons cache begins hidden")
	s=w.settlers[0]; s.position=Definitions.tile_center(Vector2i(115,-15)); s.skills={}; w.Access.discover(w)
	expect(not cache.discovered,"Unskilled settler cannot reveal hidden cache")
	s.skills.exploration=1; w.Access.discover(w)
	var count:=w.ground_goods.size(); w.Access.discover(w)
	expect(cache.discovered and w.ground_goods.size()==count,"Exploration reveals cache once")
	var broken:=0
	for pile in w.ground_goods:
		if pile.good=="broken_weapons": broken+=pile.quantity
	expect(broken==20,"Cache contains twenty broken weapons")
	w.save_to("/private/tmp/rebirth-industry-cache.json"); restored=WorldState.load_from("/private/tmp/rebirth-industry-cache.json")
	restored.Access.discover(restored)
	expect(restored.ground_goods.size()==count,"Loaded discovered cache cannot respawn contents")

func _test_staffing_feedback() -> void:
	var w:=world(); var n:=network(w)
	staff_modules(w,n)
	w.stock["iron@2"]=2; w.stock.charcoal=1; w.stock.coal=2
	for kind in n:
		if kind=="rudimentary_ventilation": continue
		var b=n[kind]
		expect(Definitions.worker_slots(kind)==2,"Two worker capacity: "+kind)
		var people:=w.Industry.workers(w,b)
		expect(people.size()==2,"Two accessible reserved stands: "+kind)
		people[0].need_task="sleep"

		w.industry.tick(w)
		expect(w.Industry.staffed(w,b),"One present worker operates module: "+kind)
		people[1].need_task="sleep"
		expect(not w.Industry.staffed(w,b),"No present workers pauses module: "+kind)
		people[1].need_task=""
		people[0].need_task=""
	var p: Dictionary=w.Industry.ports(n.process_chamber).filter(func(port): return port.id=="heat")[0]
	var q: Dictionary=w.Industry.ports(n.heat_source).filter(func(port): return port.id=="heat_w")[0]
	expect(w.Industry.ports_match(p,q),"Preview uses real matching-port predicate")
	var wrong: Dictionary=q.duplicate(); wrong.kind="in"
	expect(not w.Industry.ports_match(p,wrong),"Input-input must not flash")
	wrong=q.duplicate(); wrong.transport="carbon"
	expect(not w.Industry.ports_match(p,wrong),"Wrong transport type must not flash")
	wrong=q.duplicate(); wrong.direction=-wrong.direction
	expect(not w.Industry.ports_match(p,wrong),"Wrong direction must not flash")
	wrong=q.duplicate(); wrong.cell+=Vector2i.UP
	expect(not w.Industry.ports_match(p,wrong),"Separated ports must not flash")
	expect(w.Industry.port_matches(w,n.process_chamber).size()==4,"All four compound connections found")
	w.stock["iron@2"]=0; w.stock.charcoal=0
	var missing:=w.Industry.missing_inputs(w,Definitions.RECIPES.steel_g2)
	expect(missing.contains("Iron G2") and missing.contains("Carbon G1") and missing.contains("Heat G3"),"All shortages reported together")
	missing=w.Industry.missing_inputs(w,Definitions.RECIPES.steel_g1)
	expect(missing.contains("Molten Iron") and missing.contains("Carbon G1") and not missing.contains("Heat"),"Steel G1 asks for molten iron and carbon, not heat: "+missing)
	var storage:=w.place_building("exhaust_tower",Vector2i(70,60),0,true)
	var s:=SettlerData.new(); s.id=999; s.position=Definitions.tile_center(Vector2i(65,55)); w.settlers.append(s)
	var session:=SimulationSession.new(w)
	var result:=session.submit("assign",{"settler":s.id,"job":"Work","building":storage.id})
	expect(not result.ok and result.message=="This building doesn't need workers","Exact zero-worker rejection feedback")

func _test_rotations_and_migration() -> void:
	var offsets={"process_chamber":Vector2i(0,0),"heat_source":Vector2i(3,-10),"carbon_feeder":Vector2i(10,-6),"rudimentary_ventilation":Vector2i(20,0),"casting_mould":Vector2i(-10,20),"cooling":Vector2i(-21,20)}
	for turns in range(4):
		var w:=world(); var n: Dictionary={}
		var spots:={}
		for kind in offsets:
			var own:=3 if kind in ["heat_source","carbon_feeder"] else 2 if kind=="rudimentary_ventilation" else 1 if kind in ["casting_mould","cooling"] else 0; var size:=DataSchema.vector2i_value(Definitions.BUILDING_TYPES[kind].footprint)
			if own%2==1: size=Vector2i(size.y,size.x)
			var corner:=Vector2i(999,999)
			for point in [offsets[kind],offsets[kind]+Vector2i(size.x-1,0),offsets[kind]+size-Vector2i.ONE,offsets[kind]+Vector2i(0,size.y-1)]:
				var rotated:=w.Industry.rotate(point,turns)
				corner=Vector2i(mini(corner.x,rotated.x),mini(corner.y,rotated.y))
			spots[kind]=[corner,(turns+own)%4]
		# The nearest ground to SITE that has room for all of it.
		var homes:=[]
		for y in range(-20,60,4): for x in range(-20,80,4): homes.append(SITE+Vector2i(x,y))
		var fitting:=homes.filter(func(at): return spots.keys().all(func(k): return w.placement_error(k,at+spots[k][0],spots[k][1],-1,true).is_empty()))
		expect(not fitting.is_empty(),"Room for the whole network, turn %d"%turns)
		if fitting.is_empty(): continue
		for kind in spots:
			n[kind]=w.place_building(kind,fitting[0]+spots[kind][0],spots[kind][1],true); expect(n[kind]!=null,"Whole network rotated: %s turn %d"%[kind,turns])
		w.industry.rebuild(w)
		for port in ["heat","carbon","air","molten"]: expect(w.industry.connected(w,n.process_chamber,port)!=null,"Rotated network connects "+port)
		expect(w.industry.connected(w,n.casting_mould,"casting")==n.cooling,"Rotated mould touches cooling")
	var w:=WorldState.new(); w.create_map(); w.needs_enabled=false
	w.resources[0].quantity=0; w.resources[0].exhausted=true
	w.save_to("/private/tmp/rebirth-industry-v6.json")
	var old: Dictionary=JSON.parse_string(FileAccess.get_file_as_string("/private/tmp/rebirth-industry-v6.json"))
	old.version=6
	old.caches=old.caches.filter(func(c): return c.id!="northeast_weapons")
	old.resources=old.resources.filter(func(r): return int(r.cell[0])<100 and int(r.cell[1])>=0)
	var file:=FileAccess.open("/private/tmp/rebirth-industry-v6.json",FileAccess.WRITE); file.store_string(JSON.stringify(old)); file.close()
	var loaded:=WorldState.load_from("/private/tmp/rebirth-industry-v6.json")
	var count:=0
	for cache in loaded.caches:
		if cache.id=="northeast_weapons": count+=1
	expect(count==1 and loaded.resources[0].exhausted,"Version 6 migration adds cache once without restoring old depleted resources")
	var cart:=loaded.Carts.create(loaded,Vector2i(50,50)); cart.cargo={"steel@2":3}
	loaded.save_to("/private/tmp/rebirth-industry-cartgrade.json")
	loaded=WorldState.load_from("/private/tmp/rebirth-industry-cartgrade.json")
	var restored_cart:Array=loaded.frontier.carts.filter(func(c): return c.id==cart.id)
	expect(restored_cart.size()==1 and restored_cart[0].cargo.get("steel@2",0)==3,"Cart save preserves Steel G2 independently of starting pickups")
