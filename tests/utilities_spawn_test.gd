extends SceneTree
const Cheats=preload("res://scripts/cheats.gd")
const Row=preload("res://scripts/recipe_row.gd")
var checks:=0
var failures:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func world() -> WorldState:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	for token in w.stock: w.stock[token]=0
	return w
func staff(w,b) -> void:
	if b.kind=="rudimentary_ventilation": b.inventory_buffers.engine=1; return # No electricity here.
	for i in range(2):
		var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.position=Definitions.tile_center(Vector2i(65,55))
		w.settlers.append(s)
		expect(w.assign(s,"Work",b.id),"Assign operator: "+b.kind)
		s.path.clear(); s.position=Definitions.tile_center(s.work_tile)
func network(w) -> Dictionary:
	var offsets={"process_chamber":Vector2i(0,0),"heat_source":Vector2i(3,-10),"carbon_feeder":Vector2i(10,-6),"rudimentary_ventilation":Vector2i(20,0),"casting_mould":Vector2i(-10,20),"cooling":Vector2i(-21,20)}
	var n: Dictionary={}
	for kind in offsets: n[kind]=w.place_building(kind,Vector2i(60,114)+offsets[kind],3 if kind in ["heat_source","carbon_feeder"] else 2 if kind=="rudimentary_ventilation" else 1 if kind in ["casting_mould","cooling"] else 0,true)
	preload("res://tests/steel_line.gd").coolant(w,Vector2i(60,114))
	for kind in n: staff(w,n[kind])
	return n
func _init() -> void:
	for kind in ["heat_source","carbon_feeder"]:
		for recipe_id in Definitions.BUILDING_TYPES[kind].allowed_recipes:
			var w:=world(); var b:=w.place_building(kind,Vector2i(30,30),0,true); staff(w,b)
			w.set_recipe(b,recipe_id)
			var recipe: Dictionary=Definitions.RECIPES[recipe_id]
			var fuel: String=w.Inventory.key(recipe.consumes[0].good,int(recipe.consumes[0].get("min_grade",1))); var output: String=recipe.produces[0].good
			for e in recipe.consumes: w.stock[w.Inventory.key(e.good,int(e.get("min_grade",1)))]=e.qty
			b.progress=recipe.duration-1
			w.industry.tick(w)
			expect(w.stock[fuel]==0 and b.inventory_buffers.get(w.Inventory.key(output,int(recipe.produces[0].get("grade",1))))==recipe.produces[0].qty,"Real fuel conversion: "+recipe_id)
			expect(w.stock[output]==0 and w.ground_goods.is_empty(),"Utility never credited to stock/piles")
			var ash: float={"heat_wood":.1,"heat_biofuel":.1,"heat_coal":.2,"heat_charcoal":.05}.get(recipe_id,0.)
			expect(is_equal_approx(w.stock.wood_ash,ash) and not b.inventory_buffers.has("wood_ash"),"Recover the ash of each fuel separately")
			b.inventory_buffers[output]=12; w.stock[fuel]=2
			if kind=="carbon_feeder": w.drop_goods(output,12,b.entrance_tile()) # Joined to nothing, it also sets down one bufferful.
			w.industry.tick(w); expect(w.stock[fuel]==2 and is_equal_approx(w.stock.wood_ash,ash),"Full buffer stops wasting fuel and producing ash")
	for fuel_mode in ["coal","charcoal","mixed"]:
		var w:=world(); var n:=network(w)
		if fuel_mode!="coal": w.set_recipe(n.carbon_feeder,"carbon_charcoal")
		if fuel_mode=="charcoal": w.set_recipe(n.heat_source,"heat_charcoal")
		w.set_recipe(n.process_chamber,"steel_g2") # Three heat and two carbon.
		w.stock.coal=7 if fuel_mode=="coal" else 3 if fuel_mode=="mixed" else 0
		w.stock.charcoal=7 if fuel_mode=="charcoal" else 4 if fuel_mode=="mixed" else 0
		w.stock["iron@2"]=3; w.stock.water=0 # Cooling draws on its Coolant Tank.
		for i in range(1959):
			w.industry.tick(w)
			if n.carbon_feeder.batches>0: for s in w.Industry.workers(w,n.carbon_feeder): s.need_task="sleep" # Leave the rest for heat.
			if not DataSchema.dictionary(n.process_chamber.stats.get("industrial_batch")).is_empty(): break
		expect(n.process_chamber.progress>0,"Utilities feed actual chamber: "+fuel_mode)
		expect(Row.availability(w,n.process_chamber,Definitions.RECIPES.steel_g2).ready,"Reserved Heat/Carbon show ready")
		var path: String="/private/tmp/rebirth-utilities-"+fuel_mode+".json"
		w.save_to(path); w=WorldState.load_from(path)
		for s in w.settlers: s.path.clear(); s.position=Definitions.tile_center(s.work_tile)
		for i in range(1400): w.industry.tick(w)
		var steel:=0
		for pile in w.ground_goods:
			if pile.good=="steel": steel+=pile.quantity
		expect(steel==2,"Exactly two steel after utility batch save/load: "+fuel_mode)
		expect(w.stock.coal==0 and w.stock.charcoal==0,"Consumes exactly seven fuel: a batch of four for carbon, three for heat, no duplicate burn: "+fuel_mode)
		expect(w.stock.heat==0 and w.stock.carbon==0,"Utilities remain local after load")
	var w:=world(); var n:=network(w); var chamber: BuildingData=n.process_chamber
	for method in ["settler","cart","building_connection"]:
		expect(Definitions.can_transport("carbon",method),"Carbon permits "+method)
	expect(not Definitions.can_transport("carbon","pipe"),"Carbon powder is solid freight")
	w.stock["carbon@3"]=12
	expect(not w.industry.input_pool(w,chamber).has("carbon@3"),"Stored graphite cannot bypass the feeder")
	expect(w.industry.input_pool(w,null).get("carbon@3")==12,"Stored graphite remains available for other uses")
	for good in ["heat"]:
		for method in ["settler","cart","pipe","conveyor"]: expect(not Definitions.can_transport(good,method),good+" blocks "+method)
		expect(Definitions.can_transport(good,"building_connection"),"Matching building transfer permitted")
		expect(not SettlerData.new().can_carry(good),"Not haulable")
		expect(Cheats.execute(w,"add "+good+" 3").begins_with("Error:"),"Cheat cannot bypass building-only goods")
		w.drop_goods(good,2,Vector2i(65,55),true); expect(w.ground_goods.is_empty(),"No utility ground pile")
		var s:=SettlerData.new(); s.carried_good=good; s.carried_amount=1; s.cheat_cargo=true
		expect(s.cargo_capacity()==0 and w.pickup_capacity(s,{"good":good,"cheat_spawned":true})==0,"Cheat cargo also denied")
		var cart:=w.Carts.create(w,Vector2i(65,55))
		expect(not w.Carts.assign_delivery(w,cart,s),"Cart delivery denied")
		w.Carts.deposit(w,s,{"cart":cart.id}); expect(cart.cargo.is_empty(),"Cart storage denied")
	spawn_tests()
	print("UTILITIES_SPAWN_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
func spawn_tests() -> void:
	var w:=WorldState.new()
	expect(Cheats.execute(w,"spawn settler").begins_with("Error:"),"No map/spawn location fails safely")
	w.create_map(); var before:=w.settlers.size(); var start_stock:=w.stock.duplicate()
	expect(Cheats.execute(w,"spawn settler").begins_with("Spawned 1 settler "),"Default count one")
	expect(Cheats.execute(w,"  SPAWN\tSETTLER  10  ").begins_with("Spawned 10 settlers"),"Explicit count ten")
	expect(w.settlers.size()==before+11,"Eleven new settlers created")
	var ids: Dictionary={}
	for s in w.settlers:
		expect(not ids.has(s.id),"Unique settler identity"); ids[s.id]=true
	for s in w.settlers.slice(before):
		expect(s.food_seconds==86400 and s.sleep_seconds==86400 and s.water_seconds==21600 and s.job=="Idle","New settlers have full needs and can work")
		expect(w.walkable(Definitions.world_tile(s.position)),"Spawn on walkable terrain")
		for other in w.settlers:
			if other!=s and other.inside_building<0: expect(s.position.distance_to(other.position)>=1.5,"No overlapping spawn")
	for command in ["spawn settler 0","spawn settler -2","spawn settler 1.5","spawn settler ten","spawn settler 101","spawn settler 2 3","spawn settler 99999999999"]:
		var count:=w.settlers.size(); var id:=w.next_id
		expect(Cheats.execute(w,command).begins_with("Error:"),"Reject malformed count: "+command)
		expect(w.settlers.size()==count and w.next_id==id,"Rejected command atomic")
	expect(w.stock==start_stock,"Spawning does not grant resources")
	w.save_to("/private/tmp/rebirth-spawn-settlers.json")
	var loaded:=WorldState.load_from("/private/tmp/rebirth-spawn-settlers.json")
	expect(loaded.settlers.size()==w.settlers.size(),"Spawned settlers survive save/load")
