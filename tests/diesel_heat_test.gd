extends SceneTree
## Diesel in the Heat Source (owner, 2026-12-27): 10 L with 10 L of water gives Medium heat, steam and Polluted Exhaust. Stale
## diesel gives less steam, some hot water, twice the exhaust and Oil Waste. Solid fuel still gives the worse Toxic Exhaust.
const Heat=preload("res://scripts/furnace_heat.gd")
const Thermal=preload("res://scripts/thermal_pipes.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
const Row=preload("res://scripts/recipe_row.gd")
const AT:=Vector2i(50,112)
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func near(a:float,b:float,label:String) -> void: expect(absf(a-b)<.001,"%s: %.3f, wanted %.3f"%[label,a,b])
func fresh() -> WorldState:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	for token in w.stock: w.stock[token]=0.
	return w
func fire(w,id:String):
	var b=w.place_building("heat_source",AT,0,true); expect(b!=null,w.placement_error("heat_source",AT,0,-1,true)); expect(w.set_recipe(b,id),"It can burn "+id)
	var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.position=Definitions.tile_center(b.entrance_tile()); w.settlers.append(s); s.skills.metallurgy=1
	expect(w.assign(s,"Work",b.id),"Assign"); s.path.clear(); s.position=Definitions.tile_center(s.work_tile); return b
func batches(w,b,n:int) -> void:
	var until:int=b.batches+n
	for i in n*200:
		if b.batches>=until: break
		w.elapsed+=Definitions.TICK; w._reference_arrivals(); w._tick()
	expect(b.batches==until,"%d batches: %s"%[n,b.status])
func _init() -> void: run.call_deferred()
func run() -> void:
	create_timer(60.).timeout.connect(func(): print("STOPPED"); quit(1))
	amounts(); fumes(); piped(); barrel()
	print("DIESEL_HEAT_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
func amounts() -> void:
	for row in [["heat_diesel","diesel@2",{"steam":10.,"hot_water":0.},4.,0.],["heat_stale_diesel","diesel",{"steam":8.,"hot_water":2.},8.,2.]]:
		var w:=fresh(); var b=fire(w,row[0]); var other:String="diesel" if row[1]=="diesel@2" else "diesel@2"
		w.stock.water=100.; w.stock[other]=100.; w._tick(); expect(b.status.begins_with("Needs"),"%s leaves the other diesel alone: %s"%[row[0],b.status])
		w.stock[row[1]]=100.; batches(w,b,1)
		near(100.-w.stock[row[1]]-Inventory.quantity(b.inventory_buffers,"diesel"),10.,"Diesel burnt"); near(100.-w.stock.water-float(b.inventory_buffers.get("water",0.)),10.,"Water boiled")
		near(Heat.held(b,2),1.,"One Medium heat"); near(Heat.held(b,3),0.,"And no High heat"); near(w.stock.get("oil_waste",0.),row[4],"Oil waste"); near(w.stock.get("wood_ash",0.),0.,"No ash")
		for good in row[2]: near(Inventory.quantity(b.inventory_buffers,good),row[2][good],good); near(Inventory.quantity(w.stock,good),0.,good+" is never put in Storage")
		near(w.production_state.get("polluted_exhaust",0.),row[3],"Polluted Exhaust, for a scrubber"); expect("blows off" in b.status,"It says the steam is wasted: "+b.status)
		# With no pipe it goes on until nobody takes the heat, and the steam never piles up.
		batches(w,b,5); expect(Inventory.quantity(b.inventory_buffers,"steam")<=20. and Heat.held(b,2)==6.,"The heat does not wait for the steam")
func fumes() -> void:
	var w:=fresh(); var b=fire(w,"heat_diesel"); w.stock["diesel@2"]=1000.; w.stock.diesel=1000.; w.stock.water=1000.; w.stock.coal=100.
	for row in [["heat_diesel","polluted",4.],["heat_stale_diesel","polluted",8.],["heat_coal","toxic",25.]]:
		b.progress=0.; b.stats.industrial_batch={}; b.inventory_buffers={}; b.stats.erase("thermal"); w.set_recipe(b,row[0]); w._tick(); w._tick()
		expect(b.stats.get("exhaust_flow",{})=={row[1]:row[2]},"%s gives off %s"%[row[0],b.stats.get("exhaust_flow")]); expect(Definitions.GOODS[row[1]+"_exhaust"].name in w.Industry.Exhaust.report(w,b),"And says so")
		var shown:=Row.new(); shown.refresh(w,b); var terms:=shown.equation.get_children().map(func(c): return str(c.name))
		expect(("Output_toxic_exhaust" in terms)==(row[1]=="toxic") and ("Output_polluted_exhaust" in terms)==(row[1]=="polluted"),"The recipe shows the right cloud: %s"%[terms]); shown.free()
	expect(not Definitions.cached_recipe("heat_source","heat_coal").produces.any(func(e): return e.good=="toxic_exhaust"),"The recipe itself is not changed by showing it")
	expect(preload("res://scripts/good_icons.gd").installed("toxic_exhaust")!=null,"Toxic Exhaust has its own icon")
	b.progress=0.; b.stats.industrial_batch={}; b.inventory_buffers={}; w.set_recipe(b,"heat_diesel"); w.production_state.erase("polluted_exhaust")
	var stack=w.place_building("exhaust_tower",b.tile+Vector2i(4,-3),0,true); expect(stack!=null,"A chimney against it"); batches(w,b,1)
	near(stack.stats.exhaust_received_per_hour,4.,"The chimney takes it"); near(w.production_state.get("polluted_exhaust",0.),0.,"So nothing is left for the scrubber")
func piped() -> void:
	var w:=fresh(); var b=fire(w,"heat_stale_diesel"); w.stock.diesel=1000.; w.stock.water=1000.
	for port in ["steam_out","hot_water_out"]:
		var from:Vector2i=w.Industry.outlet(b,port); var long:=4 if port=="steam_out" else 2
		for i in long:
			var pipe=w.place_building("steam_pipe" if port=="steam_out" else "hot_water_pipe",from+Vector2i(i,0),0,true); expect(pipe!=null,"Pipe %d at the %s: %s"%[i,port,w.placement_error("steam_pipe",from+Vector2i(i,0),0,-1,true)])
	w.industry.rebuild(w)
	for port in ["steam_out","hot_water_out"]: expect(w.industry.links.get(b.id,{}).has(port),"A pipe joins the "+port)
	batches(w,b,2); w._tick(); w._tick(); expect("blows off" not in b.status,b.status)
	var steam:=0.; var hot:=0.; var best:=0
	for pipe in w.buildings:
		if pipe.kind not in Definitions.THERMAL_PIPES: continue
		steam+=Inventory.quantity(pipe.inventory_buffers,"steam"); hot+=Inventory.quantity(pipe.inventory_buffers,"hot_water")
		for lot in Thermal.batches(pipe,"steam"): best=maxi(best,int(lot.range))
	expect(steam>0. and hot>0.,"Steam %.1f and hot water %.1f run into the pipes"%[steam,hot]); expect(best>Thermal.STEP and best<2*Thermal.STEP,"The steam carries Medium heat: %d m"%best)
	# While the pipe has room it burns on, though nobody takes the heat.
	b.inventory_buffers["heat@2"]=12.
	for token in b.inventory_buffers.keys():
		if Inventory.good(token)=="steam": b.inventory_buffers.erase(token)
	b.stats.thermal={}; batches(w,b,1); near(Heat.held(b,2),12.,"The heat stays within its room")

## The barrel (owner, 2026-12-27): its inlet takes water by pipe, and the furnace burns from it before anyone carries water from Storage.
func barrel() -> void:
	var w:=fresh(); var b=fire(w,"heat_diesel"); w.stock["diesel@2"]=1000.; var room:float=w.Industry.Coolant.basin("heat_source")
	expect(room>=10.,"The barrel holds at least one batch: %.0f"%room); w._tick(); expect("barrel" in b.status,"Without water it says where to pipe it: "+b.status)
	w.stock.water=100.; b.inventory_buffers.water=4.; w._tick(); near(w.stock.water,94.,"The crew carry only what the barrel lacks"); batches(w,b,1)
	near(float(b.inventory_buffers.get("water",0.))+w.stock.water,94.,"Ten of the 104 boiled")
	w=fresh(); b=fire(w,"heat_diesel"); w.stock["diesel@2"]=1000.
	var store=null
	for y in [5,4,6,3]: # Any place along the east side where the two inlets can meet.
		store=w.place_building("liquid_storage_g1",b.tile+Vector2i(10,y),0,true)
		if store==null: continue
		w.industry.rebuild(w)
		if w.industry.piped(w,b,"water_in")==store: break
		w.buildings.erase(store); store=null; w.industry.rebuild(w)
	expect(store!=null,"A Liquid Storage against the east side joins the barrel")
	if store==null: return
	store.inventory_buffers.water=400.; batches(w,b,2); expect(float(b.inventory_buffers.water)>0.,"The pipe brings more than it boils")
	b.inventory_buffers.water=room-3.; for i in 30: w._tick()
	expect(w.stock.water==0.,"No water came from Storage"); expect(float(b.inventory_buffers.water)>room-1.1 and float(b.inventory_buffers.water)<=room,"The barrel fills up and no further: %.1f"%b.inventory_buffers.water)
	b.stats.industrial_batch={}; w.set_recipe(b,"heat_coal"); expect(not w.Industry.boils(b),"Coal needs no water")
