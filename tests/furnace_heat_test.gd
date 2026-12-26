extends SceneTree
## Heat, fumes and ash of the Basic Furnace: which heat each job needs, which fuel gives it, and where the Toxic Exhaust goes.
const Heat=preload("res://scripts/furnace_heat.gd")
const HOUR:=60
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
func hand(w,b) -> SettlerData:
	var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.position=Definitions.tile_center(b.entrance_tile()); w.settlers.append(s); s.skills.metallurgy=1
	expect(w.assign(s,"Work",b.id),"Assign "+b.kind); s.path.clear(); s.position=Definitions.tile_center(s.work_tile); return s
func hours(w,n:float) -> void:
	for i in roundi(n*HOUR): w.elapsed+=Definitions.TICK; w._reference_arrivals(); w._tick()
func _init() -> void: run.call_deferred()
func run() -> void:
	create_timer(60.).timeout.connect(func(): print("STOPPED"); quit(1))
	jobs(); burning(); fumes(); shared()
	print("FURNACE_HEAT_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
func jobs() -> void:
	for row in [["preheat_hematite",2],["melt_hematite",2],["cast_hematite",2],["melt_scrap",3],["refine_iron",3]]:
		var r:=Definitions.cached_recipe("furnace",row[0]); expect(Heat.level(r)==row[1] and Heat.need(r).qty==1,"%s needs %s"%[r.name,Heat.title(row[1])])
		expect(r.produces.any(func(e): return e.good=="wood_ash" and e.qty>0),"%s leaves ash"%r.name); expect(Heat.need(Heat.without(r)).is_empty() and not Heat.need(r).is_empty(),"The recipe itself keeps its heat")
	expect(Heat.level(Definitions.RECIPES.steel_g2)==3 and Heat.need(Definitions.RECIPES.steel_g1).is_empty(),"Steel II needs high heat, liquid iron brings its own")
	for row in [["heat_wood",2],["heat_biofuel",2],["heat_coal",3],["heat_charcoal",3]]:
		var r:=Definitions.cached_recipe("heat_source",row[0]); expect(r.produces[0].grade==row[1] and r.produces[1].good=="wood_ash","%s gives %s and ash"%[r.name,Heat.title(row[1])])
	expect(Heat.title(2)=="Medium heat" and Heat.title(3)=="High heat","Their names")
func burning() -> void:
	var w:=fresh(); var furnace:=w.place_building("furnace",Vector2i(60,114),0,true); w.set_recipe(furnace,"preheat_hematite"); hand(w,furnace); w.stock.hematite=1000.
	hours(w,.1); expect(furnace.status.begins_with("Needs Medium heat") and furnace.progress==0. and w.stock.hematite==1000.,"A furnace alone stays cold: "+furnace.status)
	var fire:=w.place_building("heat_source",Vector2i(50,112),0,true); expect(fire!=null,w.placement_error("heat_source",Vector2i(50,112),0,-1,true))
	expect(fire.tile.x+fire.footprint().x==furnace.tile.x,"It stands against the furnace"); w.industry.rebuild(w)
	expect(w.industry.connected(w,furnace,"heat","heat_source")==fire,"The heat outlet moves to the shared wall")
	w.set_recipe(fire,"heat_wood"); hand(w,fire); w.stock.wood=1000.; hours(w,1.1)
	near(w.stock.wood_ash,.1,"An hour of firewood leaves ash"); expect(furnace.status.begins_with("Producing"),"The furnace is hot: "+furnace.status); expect(furnace.progress>0.,"And works")
	expect(w.recipe_progress(furnace)>0. and w.recipe_progress(fire)>0. and fire.operation_working,"Both show how far they are")
	w.stock.wood_ash=0.; var before:=furnace.batches; hours(w,10.); var done:=furnace.batches-before
	expect(done>=1 and furnace.inventory_buffers.molten_hematite==24.,"It fills with molten iron: %d batches"%done)
	near(w.stock.slag,6.*furnace.batches,"Slag of each batch"); near(w.stock.hematite,1000.-12.*furnace.batches,"Ore of each batch"); expect(w.stock.wood_ash>=.5*done,"Ash of both")
	near(Heat.held(furnace,1)+Heat.held(fire,1),fire.batches-furnace.batches,"One heat for each batch")
	# Nothing but coal or charcoal is hot enough for scrap.
	w.set_recipe(furnace,"melt_scrap"); w.stock.scrap=100.; hours(w,.1)
	expect("High heat" in furnace.status and "Coal or Charcoal" in furnace.status and furnace.progress==0.,"Firewood cannot melt scrap: "+furnace.status)
	w.stock.coal=100.; fire.inventory_buffers.erase("heat@2"); fire.progress=0.; fire.stats.industrial_batch={}; expect(w.set_recipe(fire,"heat_coal"),"Coal"); hours(w,2.); expect(furnace.status.begins_with("Producing"),"Coal can: "+furnace.status)
	hours(w,8.); expect(w.stock.iron>=1.,"Iron from scrap"); near(Definitions.unit_weight("wood_ash"),1.,"Ash is weighed in kilograms")
func fumes() -> void:
	var w:=fresh(); var furnace:=w.place_building("furnace",Vector2i(60,114),0,true); var fire:=w.place_building("heat_source",Vector2i(50,112),0,true)
	w.set_recipe(furnace,"preheat_hematite"); hand(w,furnace); hand(w,fire); w.stock.hematite=1000.; w.stock.coal=100.; hours(w,1.5)
	expect(int(furnace.stats.exhaust_destination)==-1 and furnace.stats.exhaust_flow.toxic==75. and "escapes" in w.Industry.Exhaust.report(w,furnace),"Without an Exhaust its fumes escape")
	var tower:=w.place_building("exhaust_tower",Vector2i(62,111),0,true); expect(tower!=null,w.placement_error("exhaust_tower",Vector2i(62,111),0,-1,true)); furnace.inventory_buffers.erase("molten_hematite"); hours(w,.1)
	expect(w.industry.connected(w,furnace,"exhaust")==tower and int(furnace.stats.exhaust_destination)==tower.id,"An Exhaust against the furnace takes them")
	expect(int(fire.stats.exhaust_destination)==tower.id,"The Heat Source's go through the furnace it heats")
	near(tower.stats.exhaust_received_per_hour,100.,"One furnace and one Heat Source fill a small Exhaust"); near(tower.stats.exhaust_overflow_per_hour,0.,"Nothing is left over"); expect("Venting 100" in tower.status,tower.status)
	expect("to the "+tower.display_name in w.Industry.Exhaust.report(w,furnace),"The furnace says where they go")
	var full:float=w.stock.hematite; for i in 20: hours(w,.1); 
	expect(w.stock.hematite<=full,"Still working")
	w.settlers[1].work_tile=Vector2i(-1,-1); w.assign(w.settlers[1],"Idle"); w.settlers[1].position=Definitions.tile_center(Vector2i(70,100)); hours(w,.05); expect(not fire.stats.has("exhaust_flow"),"A Heat Source nobody feeds gives off nothing")
func shared() -> void:
	# A furnace whose Ventilation has a stack sends its fumes through that; and one stack takes all that touch it.
	var w:=fresh(); var furnace:=w.place_building("furnace",Vector2i(50,114),0,true); var vent:=w.place_building("rudimentary_ventilation",Vector2i(60,111),2,true)
	expect(vent!=null,w.placement_error("rudimentary_ventilation",Vector2i(60,111),2,-1,true)); vent.inventory_buffers.engine=1
	var stack:=w.place_building("exhaust_chimneys",Vector2i(62,121),0,true); expect(stack!=null,w.placement_error("exhaust_chimneys",Vector2i(62,121),0,-1,true)); w.industry.rebuild(w)
	expect(w.industry.connected(w,furnace,"air")==vent and w.industry.connected(w,vent,"exhaust")==stack and w.industry.connected(w,furnace,"exhaust")==null,"Furnace, Ventilation, Large Exhaust Chimney")
	expect(w.Industry.Exhaust.stack(w,furnace,w.industry)==stack,"Its fumes leave through the Ventilation's stack")
	var fire:=w.place_building("heat_source",Vector2i(67,121),0,true); expect(fire!=null,w.placement_error("heat_source",Vector2i(67,121),0,-1,true)); w.industry.rebuild(w)
	expect(w.industry.connected(w,fire,"exhaust")==stack and w.industry.connected(w,vent,"exhaust")==stack,"The same stack also takes a Heat Source beside it")
	# Fumes run on from module to module (owner, 2026-12-25): a Heat Source that only touches another one, and no stack without a chain.
	var second:=w.place_building("heat_source",Vector2i(77,121),0,true); var alone:=w.place_building("heat_source",Vector2i(95,121),0,true); expect(second!=null and alone!=null,"Two more"); w.industry.rebuild(w)
	expect(w.industry.connected(w,second,"exhaust")==null and w.Industry.Exhaust.stack(w,second,w.industry)==stack,"Through the Heat Source next to it"); expect(w.Industry.Exhaust.stack(w,alone,w.industry)==null,"Not across a gap")
	expect(w.industry.flues.filter(func(f): return f.from==second.id).map(func(f): return f.to)==[fire.id] and not w.industry.flues.any(func(f): return f.from in [fire.id,alone.id]),"One flue between the two: %s"%[w.industry.flues]); fire.enabled=false; expect(w.Industry.Exhaust.stack(w,second,w.industry)==null,"Not through a ruin"); fire.enabled=true
	expect(not w.Industry.ports_suit(w.Industry.ports(furnace).filter(func(p): return p.id=="air")[0],w.Industry.ports(fire).filter(func(p): return p.id=="exhaust")[0]),"Fumes are not air")
