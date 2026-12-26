extends SceneTree
const Orders=preload("res://scripts/production_orders.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
const Construction=preload("res://scripts/construction.gd")
var failures:=0
var checks:=0

func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)

func select(w,b,good:String,label:String="") -> Dictionary:
	for id in Definitions.BUILDING_TYPES[b.kind].allowed_recipes:
		var r:Dictionary=Definitions.RECIPES[id]
		if not r.production.is_empty() and r.product_family==good and (label.is_empty() or r.production.label==label):
			expect(w.set_recipe(b,id),"Can select "+id+" at "+b.kind)
			return r
	push_error("Missing "+good+" at "+b.kind)
	failures+=1
	return {}

func staff(w,b) -> void:
	var s:=SettlerData.new()
	s.id=w.next_id
	w.next_id+=1
	s.position=Definitions.tile_center(b.work_tiles()[0])
	w.settlers.append(s)
	expect(w.assign(s,"Work",b.id),"Assign operator to "+b.kind)
	s.position=Definitions.tile_center(s.work_tile)
	s.path.clear()

func complete(w,b) -> void:
	var before:int=b.batches
	b.progress=Definitions.RECIPES[b.current_recipe].duration-1
	w.advance(Definitions.TICK)
	expect(b.batches==before+1,"Complete one batch at "+b.kind+" · "+b.status)

func ore_chain() -> void:
	var w:=WorldState.new()
	w.research.cheat_unlock_all=true
	w.needs_enabled=false
	var pit:=w.place_building("pit_development_g1",Vector2i(20,30),0,true)
	var sorter:=w.place_building("ore_sorter_g2",Vector2i(34,30),0,true)
	expect(pit!=null and sorter!=null,"Place pit and mechanical sorter")
	if pit==null or sorter==null:return
	staff(w,pit)
	staff(w,sorter)
	select(w,pit,"mixed_ore")
	select(w,sorter,"hematite")
	complete(w,pit)
	pit.enabled=false
	expect(w.stock.mixed_ore==100,"Extract a full parcel")
	expect(w.production_state.vein_parcels==1,"One finite draw")
	complete(w,sorter)
	expect(w.stock.hematite==42 and w.stock.galena==8 and w.stock.mixed_ore==50,"Mechanical mass balance")
	var path:="res://test-results/ore-parcels.json"
	expect(w.save_to(path)==OK,"Save partially processed parcel")
	var loaded:=WorldState.load_from(path)
	expect(loaded.production_state.ore_parcels[0].hematite==13,"Remaining mineral mass persists")
	expect(loaded.get_building(sorter.id).current_recipe==sorter.current_recipe,"Save sorter selection")
	var b:=BuildingData.new()
	b.kind="concentrate_beneficiation_g3"
	var gold:=select(loaded,b,"gold_ore")
	loaded.stock.water=10
	loaded.production_state.electricity=10
	expect(not Orders.plan(loaded,b,gold).ok,"Cannot recover gold from the iron-only starter seam")
	var tin:=select(loaded,b,"cassiterite")
	var cut:Dictionary=Orders.plan(loaded,b,tin).cut
	expect(cut.recovered.cassiterite==4 and cut.recovered.hematite==13,"Tin priority respects the remaining mass")
	expect(loaded.production_state.ore_parcels[0].cassiterite==5,"Preview never spends a lot")

func automated_garden() -> void:
	var w:=WorldState.new()
	w.research.cheat_unlock_all=true
	w.needs_enabled=false
	for item in Construction.requirements("garden_g4"):
		Inventory.add(w.stock,item.good,item.qty,2 if item.good=="agri_forestry_robots" else item.min_grade)
	w.stock["construction_equipment@2"]=1
	expect(not Construction.plan(w,"garden_g4").ok,"Lower-grade construction kit is insufficient")
	w.stock["construction_equipment@3"]=1
	var b:=w.place_building("garden_g4",Vector2i(20,30),0)
	expect(b!=null,"G4 placement accepts the graded bill")
	if b==null:return
	expect(w.stock["construction_equipment@3"]==0 and b.stats.robot_grade==2,"Reserve construction equipment and install the actual robot grade")
	staff(w,b)
	staff(w,b)
	Construction.tick(w,b,Construction.duration(b.kind))
	expect(not b.under_construction and w.stock["construction_equipment@3"]==1,"Loan returned after building")
	var r:=select(w,b,"vegetables","Base harvest")
	b.inventory_buffers.water=2
	expect(not Orders.plan(w,b,r).ok,"Robot needs Compute")
	w.production_state.compute=1
	complete(w,b)
	expect(w.stock.vegetables==125 and w.production_state.compute==0,"G2 robot gives +25% and uses one Compute")
	expect(b.inventory_buffers.water==0,"Garden draws irrigation water")

func metal_chain() -> void:
	var w:=WorldState.new()
	w.research.cheat_unlock_all=true
	w.needs_enabled=false
	var mould:=w.place_building("casting_mould_g2",Vector2i(20,30),0,true)
	var cooler:=w.place_building("cooling_g2",Vector2i(34,30),0,true)
	expect(mould!=null and cooler!=null,"Place casting and cooling equipment")
	if mould==null or cooler==null: return
	staff(w,mould)
	staff(w,cooler)
	expect(w.set_recipe(mould,"order_cast_iron_3"),"Select G3 casting")
	expect(w.set_recipe(cooler,"order_cool_iron_3"),"Select G3 cooling")
	Inventory.add(w.production_state,"molten_hematite",1,2)
	expect(not Orders.plan(w,mould,Definitions.RECIPES[mould.current_recipe]).ok,"A G2 melt cannot yield G3 iron")
	Inventory.add(w.production_state,"molten_hematite",1,3)
	complete(w,mould)
	expect(w.production_state.get("hot_cast_iron@3")==1 and w.production_state["molten_hematite@2"]==1,"Cast preserves grade and leaves the G2 melt")
	expect(not Definitions.can_transport("hot_cast_iron","pickup"),"Hot metal stays on site")
	complete(w,cooler)
	expect(w.stock.get("iron@3")==1 and w.production_state.get("hot_cast_iron@3")==0,"Cooling yields the matching finished grade")

func review_gates() -> void:
	var w:=WorldState.new()
	for line in Construction.requirements("ore_sorter_g1"):
		Inventory.add(w.stock,line.good,line.qty,1 if line.good=="hydraulic_equipment" else line.min_grade)
	expect(not Construction.plan(w,"ore_sorter_g1").ok,"Salvaged hydraulics cannot replace G2 hydraulics")
	Inventory.add(w.stock,"hydraulic_equipment",1,2)
	expect(Construction.plan(w,"ore_sorter_g1").ok,"Correct hydraulics allow construction")
	var warnings:Dictionary=preload("res://scripts/data/catalog.gd").document("production_warnings")
	expect(not warnings.has("site/assembly_g3") and Construction.equipment_grade("assembly_g3")==2,"The repairable works opens the G3 assembly loop")
	expect("Circular dependency" in warnings.get("site/machine_tool_g4",""),"G4 machine tool loop is flagged")
	expect("Downstream" in warnings.get("site/assembly_g4","") and not "Computers" in warnings["site/assembly_g4"],"Salvaged servers leave G4 assembly waiting only for its tools")
	expect(warnings.values().any(func(text): return "[accepts G4–G5]" in text),"Show the accepted grades when the example uses one of them")

func routes() -> void:
	var menu:=preload("res://scripts/build_catalog.gd").grouped_buildings()
	var available:={}
	for group in menu.values():
		for kind in group: available[kind]=true
	for r in preload("res://scripts/data/catalog.gd").document("production").recipes:
		for host in r.hosts:
			expect(available.has(host),"Host can be selected "+host)
			expect(Definitions.cached_recipe(host,r.id).id==r.id,"Order resolves "+host+" "+r.id)
			expect(Definitions.worker_slots(host)>0 or host=="garden_g4","Crew enabled "+host)
			expect(not preload("res://scripts/module_routes.gd").prototype(host),"Operational host "+host)
		if r.production.station in ["Beneficiation","Assembly","Mine sorter","Process chamber","Steel casting mould","Boiler","Electrolyser"] and not r.production.get("source",""):
			expect("workshop" not in r.hosts or r.product_family=="construction_equipment","No generic workshop bypass: "+r.name)

func _init() -> void:
	routes()
	review_gates()
	metal_chain()
	ore_chain()
	automated_garden()
	print("PRODUCTION_MODULES_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
