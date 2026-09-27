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
	for i in range(2):
		var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.position=Definitions.tile_center(Vector2i(65,55))
		w.settlers.append(s)
		expect(w.assign(s,"Work",b.id),"Assign operator: "+b.kind)
		s.path.clear(); s.position=Definitions.tile_center(s.work_tile)
func network(w) -> Dictionary:
	var offsets={"process_chamber":Vector2i(0,0),"heat_source":Vector2i(-3,1),"carbon_feeder":Vector2i(1,-3),"rudimentary_ventilation":Vector2i(5,1),"casting_mould":Vector2i(1,5),"cooling":Vector2i(1,8)}
	var n: Dictionary={}
	for kind in offsets: n[kind]=w.place_building(kind,Vector2i(40,30)+offsets[kind],0,true)
	for kind in n: staff(w,n[kind])
	return n
func _init() -> void:
	for kind in ["heat_source","carbon_feeder"]:
		for recipe_id in Definitions.BUILDING_TYPES[kind].allowed_recipes:
			var w:=world(); var b:=w.place_building(kind,Vector2i(30,30),0,true); staff(w,b)
			w.set_recipe(b,recipe_id)
			var recipe: Dictionary=Definitions.RECIPES[recipe_id]
			var fuel: String=recipe.consumes[0].good; var output: String=recipe.produces[0].good
			w.stock[fuel]=1; b.progress=recipe.duration-1
			w.industry.tick(w)
			expect(w.stock[fuel]==0 and b.inventory_buffers.get(output)==1,"Real fuel conversion: "+recipe_id)
			expect(w.stock[output]==0 and w.ground_goods.is_empty(),"Utility never credited to stock/piles")
			b.inventory_buffers[output]=12; w.stock[fuel]=2
			w.industry.tick(w); expect(w.stock[fuel]==2,"Full buffer stops wasting fuel")
	for fuel_mode in ["coal","charcoal","mixed"]:
		var w:=world(); var n:=network(w)
		if fuel_mode!="coal": w.set_recipe(n.carbon_feeder,"carbon_charcoal")
		if fuel_mode=="charcoal": w.set_recipe(n.heat_source,"heat_charcoal")
		w.stock.coal=3 if fuel_mode=="coal" else 2 if fuel_mode=="mixed" else 0
		w.stock.charcoal=3 if fuel_mode=="charcoal" else 1 if fuel_mode=="mixed" else 0
		w.stock["iron@2"]=2
		w.stock.water=2 # Cooling now reserves real water.
		for i in range(1200):
			w.industry.tick(w)
			if not DataSchema.dictionary(n.process_chamber.stats.get("industrial_batch")).is_empty(): break
		expect(n.process_chamber.progress>0,"Utilities feed actual chamber: "+fuel_mode)
		expect(Row.availability(w,n.process_chamber,Definitions.RECIPES.steel_g1).ready,"Reserved Heat/Carbon show ready")
		var path: String="/private/tmp/rebirth-utilities-"+fuel_mode+".json"
		w.save_to(path)
		if fuel_mode=="coal":
			# A real reserved batch from the previous generic-heat save format.
			var legacy: Dictionary=JSON.parse_string(FileAccess.get_file_as_string(path))
			for saved in legacy.buildings:
				if saved.inventory_buffers.has("high_heat"):
					saved.inventory_buffers.heat=saved.inventory_buffers.high_heat
					saved.inventory_buffers.erase("high_heat")
				var batch: Dictionary=saved.stats.get("industrial_batch",{})
				for field in ["inputs","routes"]:
					if batch.get(field,{}).has("high_heat"):
						batch[field].heat=batch[field].high_heat
						batch[field].erase("high_heat")
			var file:=FileAccess.open(path,FileAccess.WRITE)
			file.store_string(JSON.stringify(legacy)); file.close()
		w=WorldState.load_from(path)
		for s in w.settlers: s.path.clear(); s.position=Definitions.tile_center(s.work_tile)
		for i in range(1000): w.industry.tick(w)
		var steel:=0
		for pile in w.ground_goods:
			if pile.good=="steel": steel+=pile.quantity
		expect(steel==2,"Exactly two steel after utility batch save/load: "+fuel_mode)
		expect(w.stock.coal==0 and w.stock.charcoal==0,"Consumes exactly three fuel, no duplicate burn: "+fuel_mode)
		expect(w.stock.high_heat==0 and w.stock.carbon==0,"Utilities remain local after load")
	# Previous version-7 batches finish their original reserved fuel, once.
	var w:=world(); var n:=network(w); var chamber: BuildingData=n.process_chamber
	chamber.inventory_buffers={"iron@2":2}; n.heat_source.inventory_buffers.coal=2; n.carbon_feeder.inventory_buffers.charcoal=1
	chamber.stats.industrial_batch={"recipe":"steel_g1","inputs":{"iron@2":2,"coal":2,"charcoal":1},"routes":{"iron@2":chamber.id,"coal":n.heat_source.id,"charcoal":n.carbon_feeder.id},"heat":n.heat_source.id,"carbon":n.carbon_feeder.id}
	chamber.progress=Definitions.RECIPES.steel_g1.duration-1
	w.industry.tick(w)
	expect(chamber.batches==1 and n.heat_source.inventory_buffers.coal==0 and n.carbon_feeder.inventory_buffers.charcoal==0,"Legacy fuel reservations complete without duplication")
	for good in Definitions.Heat.GOODS+["carbon"]:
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
