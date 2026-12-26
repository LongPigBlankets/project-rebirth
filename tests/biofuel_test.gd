extends SceneTree

const Ledger=preload("res://scripts/goods_accounting.gd")
var failures:=0
var checks:=0

func check(ok:bool,message:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(message)

func gather(w:WorldState,s:SettlerData,resource:int) -> void:
	var r:=w.resources[resource]
	s.job=r.good
	s.work_tile=r.cell+Vector2i.DOWN
	s.position=Definitions.tile_center(s.work_tile)
	s.resource_id=resource
	s.task_progress=Definitions.GATHER_CYCLE_SECONDS-1
	w._gather_tick(s)

func harvest() -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	w._add_resource("wood",Vector2i(10,10),5)
	w._add_resource("vegetables",Vector2i(15,15),10)
	var s:=SettlerData.new()
	w.settlers.append(s)
	for i in 3:
		gather(w,s,0)
		check(s.carried_good=="wood" and s.carried_amount==[2,2,1][i],"Wood yield retained")
		check(w.ground_goods.size()==int(i==2),"Only the final cut creates forestry waste")
		w._empty_hands(s)
	if w.ground_goods.is_empty(): return
	var pile:=w.ground_goods[0]
	check(pile.good=="forestry_waste" and pile.quantity==5 and pile.cell==Vector2i(10,10),"One batch at the stump")
	var store:=w.place_building("storage",Vector2i(20,20),0,true)
	check(store!=null,"Storage for residue")
	if store==null: return
	for remaining in [3,1,0]:
		check(w.assign_pickup(s,pile.id),"Reach the felled tree")
		s.path.clear()
		s.position=Definitions.tile_center(pile.cell)
		w._loose_tick(s)
		check(pile.quantity==remaining and s.carried_good=="forestry_waste","Take a hand load")
		s.job="Haul"
		s.workplace_id=store.id
		s.position=Definitions.tile_center(store.entrance_tile())
		w._loose_tick(s)
	check(w.stock.get("forestry_waste")==5 and Ledger.report(w).forestry_waste.produced==5,"Hauling leaves output counted once")
	for i in 5:
		gather(w,s,1)
		w._empty_hands(s)
	check(Ledger.report(w).agricultural_waste.produced==3 and w.ground_goods.size()==2,"Trimmings merge at the backyard plot")

func press(kind:String,source:String) -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	w.research.cheat_unlock_all=kind=="advanced_workshop"
	var b:=w.place_building(kind,Vector2i(30,30),0,true)
	check(b!=null,"Place "+kind)
	if b==null: return
	var s:=SettlerData.new()
	s.id=w.next_id
	w.next_id+=1
	s.health=6
	s.position=Definitions.tile_center(b.work_tiles()[0])
	w.settlers.append(s)
	check(w.assign(s,"Work",b.id),"Assign worker")
	s.path.clear()
	s.position=Definitions.tile_center(s.work_tile)
	var recipe_id:="press_"+source
	check(w.set_recipe(b,recipe_id),kind+" selects "+recipe_id)
	w.stock[source]=4
	w._production_tick(b)
	check(b.progress==0 and b.status.begins_with("Needs") and w.stock[source]==4,"Wait for a full batch of "+source)
	w.stock[source]+=1
	b.progress=Definitions.recipe_for(kind,recipe_id).duration-1
	w._production_tick(b)
	var report:=Ledger.report(w)
	check(b.batches==1 and w.stock[source]==0 and report[source].consumed==5,"Consume only "+source)
	check(w.stock.get("solid_biofuel@2")==4 and report.solid_biofuel.grades["2"].produced==4,"Four kg of compressed G2 slabs")
	check(w.stock.get("lignin")==1 and report.lignin.produced==1,"One kg of lignin")
	w._production_tick(b)
	check(b.batches==1 and w.stock.get("lignin")==1,"No second batch without inputs")

func fuel_use(kind:String,recipe:String,output:String,amount:int,water:int=0) -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	w.research.cheat_unlock_all=true
	var b:=w.place_building(kind,Vector2i(30,30),0,true)
	check(b!=null,"Place "+kind)
	if b==null: return
	var s:=SettlerData.new()
	s.id=w.next_id
	s.position=Definitions.tile_center(Vector2i(45,36))
	w.settlers.append(s)
	check(w.assign(s,"Work",b.id),"Staff "+kind)
	s.path.clear()
	s.position=Definitions.tile_center(s.work_tile)
	check(w.set_recipe(b,recipe),"Select "+recipe)
	w.stock.wood=2
	w.stock.water=2
	w.stock["solid_biofuel@2"]=4
	b.progress=Definitions.RECIPES[recipe].duration-1
	if kind=="heat_source": w.industry.tick(w)
	else: w._production_tick(b)
	var stock:Dictionary=b.inventory_buffers if output in ["heat","steam","hot_water"] else w.stock
	check(b.batches==1 and stock.get("heat@2" if output=="heat" else output)==amount,recipe+" output · "+b.status)
	var slabs:=0 if recipe=="heat_wood" else 4 if kind=="advanced_workshop" else 1
	check(w.stock["solid_biofuel@2"]==4-slabs and w.stock.wood==(0 if slabs==0 else 2) and w.stock.water==2-water,recipe+" input balance")

func soap_chain() -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	var b:=w.place_building("workshop",Vector2i(30,30),0,true)
	var s:=SettlerData.new()
	s.id=w.next_id
	s.position=Definitions.tile_center(Vector2i(36,36))
	w.settlers.append(s)
	check(w.assign(s,"Work",b.id),"Staff workshop")
	s.path.clear()
	s.position=Definitions.tile_center(s.work_tile)
	w.stock.wood_ash=.95
	w.stock.water=1
	w.stock.vegetable_oil=1
	check(w.set_recipe(b,"leach_wood_ash"),"Select ash leaching")
	w._production_tick(b)
	check(b.progress==0 and w.stock.water==1,"Wait for one kg of wood ash")
	w.stock.wood_ash+=.05
	for recipe in ["leach_wood_ash","make_soap"]:
		check(w.set_recipe(b,recipe),"Select "+recipe)
		b.progress=Definitions.RECIPES[recipe].duration-1
		w._production_tick(b)
		if recipe=="leach_wood_ash": check(w.stock.alkali==1 and w.stock.wood_ash==0 and w.stock.water==0,"Recover G1 alkali")
	check(w.stock.toiletries==1 and w.stock.vegetable_oil==0 and w.stock.alkali==0,"G1 soap consumes oil and alkali")
	for id in ["heat_wood","boiler_wood","boiler_steam_wood","order_heat_1_d5c861d0566f","cook_fish","cook_meat","cook_mushrooms"]:
		var outputs:Array=Definitions.RECIPES[id].produces
		check(outputs.size()==2 and outputs[1].good=="wood_ash","Firewood ash from "+id)
	check(Definitions.RECIPES.make_charcoal.produces.size()==1,"Carbonising wood is separate from burning it")

func _init() -> void:
	soap_chain()
	fuel_use("heat_source","heat_wood","heat",1)
	fuel_use("heat_source","heat_biofuel","heat",1)
	fuel_use("boiler","boiler_biofuel","hot_water",2,2)
	fuel_use("boiler","boiler_steam_biofuel","steam",2,2)
	fuel_use("advanced_workshop","biofuel_ethanol","ethanol",1,2)
	fuel_use("advanced_workshop","biofuel_methanol","methanol",1)
	harvest()
	for kind in ["workshop","advanced_workshop"]:
		for source in ["agricultural_waste","forestry_waste"]:
			press(kind,source)
	print("BIOFUEL_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
