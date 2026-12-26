extends SceneTree
const Inventory=preload("res://scripts/graded_inventory.gd")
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
	var offsets={"process_chamber":Vector2i(0,0),"heat_source":Vector2i(-3,1),"carbon_feeder":Vector2i(1,-3),"rudimentary_ventilation":Vector2i(5,1),"casting_mould":Vector2i(1,5),"cooling":Vector2i(1,8)}
	var result: Dictionary={}
	for kind in offsets:
		var tile: Vector2i=Vector2i(26,46)+offsets[kind]
		expect(w.placement_error(kind,tile,0,-1,true).is_empty(),"Place completed module "+kind+": "+w.placement_error(kind,tile,0,-1,true))
		result[kind]=w.place_building(kind,tile,0,true)
		if kind=="carbon_feeder": w.set_recipe(result[kind],"carbon_charcoal")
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
	expect(Inventory.plan(g,Definitions.RECIPES.make_tools.consumes).items.get("iron@2",0)==1,"G2 tools use Forgeable Iron and prefer its lowest acceptable grade")
	expect(not Inventory.plan(g,Definitions.RECIPES.refine_iron.consumes).ok,"Refining also needs fuel")
	expect(Inventory.plan(g,Definitions.RECIPES.improved_tools_iron.consumes).items.get("iron@3",0)==1,"Refined Iron permits Tools G3")
	g["iron@2"]=0; g["iron@3"]=0; g.iron=20
	expect(not Inventory.plan(g,Definitions.RECIPES.improved_tools_iron.consumes).ok,"Iron G1 cannot produce Tools G3")
	var w:=world(); var b:=w.place_building("workshop",Vector2i(20,20),0,true); s=worker(w,b,1); s.skills.mechanical=1
	for r in ["repair_tools","scrap_tools","make_tools","steel_tools","improved_tools_iron","improved_tools_steel"]:
		for token in w.stock: w.stock[token]=0
		var recipe: Dictionary=Definitions.RECIPES[r]
		for e in recipe.consumes: Inventory.add(w.stock,e.good,e.qty,e.min_grade)
		w.set_recipe(b,r); b.progress=recipe.duration-1; w._production_tick(b)
		expect(Inventory.quantity(w.stock,"tool",recipe.produces[0].grade,recipe.produces[0].grade)==1,"Produce grade-correct tools: "+r)
		expect(Inventory.quantity(w.stock,"tool")==1,"No duplicated G1 outputs: "+r)
	var normal: float=s.working_speed; s.basic_tool=true; s.tool_grade=3
	expect(s.working_speed==normal,"Tool grades do not add unrequested speed bonuses")
	w=world(); w.research.cheat_unlock_all=false
	w.stock.iron=100; w.record_product("iron",20,2)
	expect(not w.research.unlocked("workshop_upgrade"),"Existing stock and Iron G2 do not trigger 10 Iron G1")
	w.record_product("iron",9); expect(not w.research.unlocked("workshop_upgrade"),"Nine Iron G1 remains locked")
	w.record_product("iron",1); expect(w.research.unlocked("workshop_upgrade") and w.research.unlocked("steelmaking"),"Ten Iron G1 unlocks Workshop and modular steelmaking")
	b=w.place_building("advanced_workshop",Vector2i(20,20),0,true); s=worker(w,b,1)
	for id in Definitions.BUILDING_TYPES.workshop.allowed_recipes: expect(id in Definitions.BUILDING_TYPES.advanced_workshop.allowed_recipes,"Workshop inherits "+id)
	for id in ["workshop","make_tools","steel_tools"]:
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
func _test_modules() -> void:
	var w:=world(); var n:=network(w)
	var chamber: BuildingData=n.process_chamber; var vent: BuildingData=n.rudimentary_ventilation
	expect(w.walkable(w.Industry.outlet(chamber,"iron")),"Iron input remains accessible with all modules attached")
	for port in ["heat","carbon","air","molten"]: expect(w.industry.connected(w,chamber,port)!=null,"Matching port connects: "+port)
	for turns in range(4):
		var a:=BuildingData.new(); a.kind="heat_source"; a.quarter_turns=turns
		var ports:=w.Industry.ports(a)
		expect(ports.size()==4,"Rotated Heat Source has one input and three heat sides")
		for p in ports: expect(Rect2i(a.tile,a.footprint()).has_point(p.cell),"Rotated port stays on footprint")
	for id in range(2): worker(w,vent,id+1)
	var extra:=SettlerData.new(); extra.id=99; extra.position=Definitions.tile_center(Vector2i(60,50)); w.settlers.append(extra)
	expect(not w.assign(extra,"Work",vent.id),"Third ventilation worker refused")
	w.industry.tick(w); expect(vent.stats.airflow==1.25,"Two manual workers generate airflow")
	w.stock["engine@3"]=1
	expect(w.Industry.install_engine(w,vent,true) and vent.inventory_buffers.get("engine@3")==1,"Mount a graded engine")
	expect(w.Industry.install_engine(w,vent,false) and w.stock["engine@3"]==1,"Removal preserves the original engine grade")
	w.stock.engine=1
	expect(w.Industry.install_engine(w,vent,true) and w.stock.engine==0,"Engine is withdrawn from stock exactly once")
	expect(not w.Industry.install_engine(w,vent,true),"Cannot install twice")
	w.industry.tick(w); expect(vent.stats.airflow==6,"Engine and manual workers never stack above six")
	for s in w.settlers: s.need_task="sleep"
	w.industry.tick(w); expect(vent.stats.airflow==6,"Engine keeps ventilation running without staff")
	staff_modules(w,n)
	w.stock["iron@2"]=4; w.stock.charcoal=2; w.stock.coal=4; w.stock.water=4
	for i in range(2):
		n.heat_source.progress=Definitions.RECIPES.heat_coal.duration-1
		n.carbon_feeder.progress=Definitions.RECIPES.carbon_charcoal.duration-1
		w.industry.tick(w)
	expect(chamber.progress>0 and chamber.inventory_buffers.heat==2 and chamber.inventory_buffers.carbon==1,"Real Heat and Carbon are reserved from source outputs")
	expect(not w.set_recipe(chamber,"steel_g2"),"Cannot overwrite an active batch with a different grade")
	n.heat_source.enabled=false; var progress: float=chamber.progress
	w.industry.tick(w); expect(chamber.progress==progress,"Disabled heat pauses processing")
	n.heat_source.enabled=true
	w.save_to("/private/tmp/rebirth-industry-batch.json")
	var loaded:=WorldState.load_from("/private/tmp/rebirth-industry-batch.json")
	for s in loaded.settlers:
		if s.workplace_id>=0 and s.need_task.is_empty(): s.path.clear(); s.position=Definitions.tile_center(s.work_tile)
	expect(loaded.get_building(chamber.id).progress==chamber.progress,"Industrial progress survives save/load")
	for i in range(2000): loaded.industry.tick(loaded)
	var steel:=0
	for pile in loaded.ground_goods:
		if pile.good=="steel": steel+=pile.quantity; expect(pile.grade==1,"Cooling preserves steel grade")
	expect(steel==4 and loaded.research.progress("steel_produced")==4,"Cooling outputs exactly four physical steel; no lost/duplicated batches after load")
	expect(loaded.stock.steel==0,"Finished steel awaits hauling; not remote stock credit")
	expect(loaded.stock["iron@2"]==0 and loaded.stock.coal==0 and loaded.stock.charcoal==0,"Steel chain conserves all recipe inputs")
	w=world(); n=network(w); chamber=n.process_chamber; vent=n.rudimentary_ventilation
	w.stock.engine=1; w.Industry.install_engine(w,vent,true)
	staff_modules(w,n)
	w.stock["iron@2"]=3; w.stock.charcoal=2; w.stock.coal=3; w.stock.water=2
	w.set_recipe(chamber,"steel_g2")
	n.carbon_feeder.tile+=Vector2i.UP; w.industry.dirty=true; w.industry.tick(w)
	expect(chamber.progress==0 and w.stock["iron@2"]==3,"A one-tile connection gap prevents consuming inputs")
	n.carbon_feeder.tile-=Vector2i.UP; w.industry.dirty=true
	# Three 6.4h heat cycles, 12.8h chamber, then two 0.8h stages.
	for i in range(2200): w.industry.tick(w)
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
	for i in range(2): worker(w,n.rudimentary_ventilation,200+i)
	w.stock["iron@2"]=2; w.stock.charcoal=1; w.stock.coal=2
	for kind in n:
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
	var q: Dictionary=w.Industry.ports(n.heat_source).filter(func(port): return port.id=="heat_e")[0]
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
	var missing:=w.Industry.missing_inputs(w,Definitions.RECIPES.steel_g1)
	expect(missing.contains("Iron G2") and missing.contains("Carbon G1") and missing.contains("Heat G1"),"All shortages reported together")
	var storage:=w.place_building("storage",Vector2i(70,60),0,true)
	var s:=SettlerData.new(); s.id=999; s.position=Definitions.tile_center(Vector2i(65,55)); w.settlers.append(s)
	var session:=SimulationSession.new(w)
	var result:=session.submit("assign",{"settler":s.id,"job":"Work","building":storage.id})
	expect(not result.ok and result.message=="This building doesn't need workers","Exact zero-worker rejection feedback")

func _test_rotations_and_migration() -> void:
	var offsets={"process_chamber":Vector2i(0,0),"heat_source":Vector2i(-3,1),"carbon_feeder":Vector2i(1,-3),"rudimentary_ventilation":Vector2i(5,1),"casting_mould":Vector2i(1,5),"cooling":Vector2i(1,8)}
	for turns in range(4):
		var w:=world(); var n: Dictionary={}
		for kind in offsets:
			var size:=DataSchema.vector2i_value(Definitions.BUILDING_TYPES[kind].footprint)
			var corner:=Vector2i(999,999)
			for point in [offsets[kind],offsets[kind]+Vector2i(size.x-1,0),offsets[kind]+size-Vector2i.ONE,offsets[kind]+Vector2i(0,size.y-1)]:
				var rotated:=w.Industry.rotate(point,turns)
				corner=Vector2i(mini(corner.x,rotated.x),mini(corner.y,rotated.y))
			var tile:=Vector2i(26,46)+corner
			expect(w.placement_error(kind,tile,turns,-1,true).is_empty(),"Whole network rotated: "+kind+" turn "+str(turns))
			n[kind]=w.place_building(kind,tile,turns,true)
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
