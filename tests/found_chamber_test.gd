extends SceneTree
## The first steelworks: find the ruined Process Chamber, search its shed, repair it, make steel with its own small lance and
## flue, then see each taken down as the real modules arrive. 3, 6 and 12 Molten Steel an hour.
const Restoration=preload("res://scripts/restoration.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
const Line=preload("res://tests/steel_line.gd")
const HOUR:=60 # ticks
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func run() -> void:
	site(); repair(); output(); other_order(); built(); looks()
	print("FOUND_CHAMBER_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)

func ruin(w): return Restoration.modules(w,"steelworks")[0]
func hand(w,b) -> void:
	var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.position=Definitions.tile_center(Vector2i(70,104) if w.settlers.size()>10 else Vector2i(65,55)); s.skills.metallurgy=1 if b.kind=="furnace" else 0; w.settlers.append(s)
	expect(w.assign(s,"Work",b.id),"Assign "+b.kind); s.path.clear(); s.position=Definitions.tile_center(s.work_tile)
## A settler may not stand where a module goes, so everyone steps aside and then goes back to work.
func place(w,kind:String,offset:Vector2i,turns:int=0) -> BuildingData:
	for s in w.settlers: s.path.clear(); s.position=Definitions.tile_center(Vector2i(70,104))
	var tile:Vector2i=ruin(w).tile+offset; var why:String=w.placement_error(kind,tile,turns,-1,true)
	expect(why.is_empty(),"%s beside the found chamber: %s"%[kind,why])
	var b:BuildingData=w.place_building(kind,tile,turns,true)
	if b!=null and b.worker_capacity()>0: hand(w,b)
	if kind=="rudimentary_ventilation": b.inventory_buffers.engine=1 # No electricity here.
	for s in w.settlers:
		if s.job!="Work": continue
		var at:int=s.workplace_id; w.assign(s,"Idle"); expect(w.assign(s,"Work",at),"Back to work at %d after %s"%[at,kind]); s.path.clear(); s.position=Definitions.tile_center(s.work_tile)
	return b
## A repaired chamber with a furnace, a mould and cooling round it, and nothing else.
func works(w):
	var b=ruin(w); b.stats.erase("derelict"); b.condition=1.; b.under_construction=false; w.rebuild_navigation(); hand(w,b)
	Line.coolant(w,b.tile) # Before the workers come, who might stand there.
	place(w,"casting_mould",Vector2i(-10,20),1); place(w,"cooling",Vector2i(-21,20),1)
	hand(w,Line.iron(w,b.tile)); w.industry.dirty=true; return b
func fresh() -> WorldState:
	var w:=WorldState.new(); w.create_map(812); w.needs_enabled=false; w.research.cheat_unlock_all=true
	for good in ["carbon","coal","hematite"]: w.stock[good]=2000.
	return w
## Molten steel in a day, with iron never short and the mould always empty.
func day(w,b) -> float:
	var furnace=w.buildings.filter(func(f): return f.kind=="furnace")[0]
	var run:=func(hours:int) -> void:
		for i in hours*HOUR: furnace.inventory_buffers.molten_hematite=24.; b.inventory_buffers.erase("molten_steel"); w.industry.tick(w)
	run.call(6); var had:int=b.batches; run.call(24); return (b.batches-had)*6./24.

func site() -> void:
	var w:=fresh(); var b=ruin(w); var away:float=b.world_position().distance_to(Definitions.tile_center(w.depot))
	expect(away>100. and away<250.,"A short walk from camp: %.0f m"%away)
	expect(b.kind=="process_chamber" and Restoration.derelict(b) and b.worker_capacity()==0 and not w.usable_building(b),"It starts as a ruin")
	expect(b.stats.starter==["lance","flue"],"With a small lance and a small flue")
	var area:Rect2i=Restoration.SITES.steelworks.area
	for r in Restoration.blocks("steelworks")+[Rect2i(b.tile,b.footprint())]: expect(area.encloses(r),"Inside its ground")
	for x in range(area.position.x-12,area.end.x+6):
		for y in range(area.position.y-8,area.end.y): expect(absf(w.walking_surface_height(Definitions.tile_center(Vector2i(x,y))))<.05,"Level at %d,%d"%[x,y])
	for id in w.Frontier.RUINS: expect(not w.Frontier.ruin_area(id).intersects(area.grow(4)),"Clear of ruin %d"%id)
	for spot in [Restoration.dock("steelworks"),Restoration.dock("steelworks")+Vector2i.LEFT,Restoration.shed_door("steelworks")]: expect(w.walkable(spot) and not w.navigation.get_id_path(w.depot+Vector2i(0,3),spot).is_empty(),"On foot to %s"%spot)
	for access in [Definitions.Extent.Access.LIGHT,Definitions.Extent.Access.HEAVY]: expect(not w.navigation.get_id_path(w.depot+Vector2i(0,3),Restoration.dock("steelworks"),false,access).is_empty(),"By vehicle %d"%access)
	var need:={}
	for line in Restoration.shortfall(w,"steelworks"): need[line.good]=int(line.qty)
	expect(need=={"brick":10,"iron":5,"concrete_block":5,"welding_equipment":1,"construction_equipment":1},"The bill: %s"%need)
	expect(Restoration.requirement(Restoration.SITES.steelworks)=="5 settlers, one of them with Mechanics L1",Restoration.requirement(Restoration.SITES.steelworks))
	# Every module of a first steelworks fits beside it, with the shed and the bay in place.
	works(w); place(w,"rudimentary_ventilation",Vector2i(20,0),2); place(w,"exhaust_chimneys",Vector2i(20,10),2); place(w,"heat_source",Vector2i(3,-10),3); place(w,"injection_lance",Vector2i(14,-10)); place(w,"carbon_feeder",Vector2i(20,-10))
	w.industry.rebuild(w); var met:Dictionary=w.industry.connections(b)
	for port in ["molten_iron","molten","air","heat","carbon"]: expect(met.has(port),"Its %s port meets a module"%port)

## From the first walk to the finished repair, by the camp's own settlers with their needs on.
func repair() -> void:
	var w:=WorldState.new(); w.create_map(812); var session:=SimulationSession.new(w); var b=ruin(w)
	w.stock.cooked_food=400; w.elapsed=6.*3600.
	for s in w.settlers: s.food_seconds=86400; s.water_seconds=s.water_capacity; s.sleep_seconds=60000; s.health_components.warmth=1.
	expect(not session.submit("restore_module",{"building":b.id}).ok,"Nothing to repair with yet")
	var scout=w.settlers.filter(func(s): return w.Skills.level(s,"survival")>0)[0]
	expect(session.submit("yard_search",{"yard":"steelworks","settler":scout.id}).ok,"A scout sets off"); var began:float=w.elapsed
	while not w.frontier.yards.steelworks.found and w.elapsed-began<6*3600.: w.advance(600)
	print("Shed searched after %.1f h"%((w.elapsed-began)/3600.))
	expect(w.frontier.yards.steelworks.found,"The shed is searched")
	expect(w.frontier.yards.steelworks.stores.get("welding_equipment")==1 and w.frontier.yards.steelworks.stores.get("construction_equipment")==1,"It held the tools")
	for good in ["brick","iron","concrete_block"]: Restoration.accept(w,"steelworks",good,20)
	expect(w.frontier.yards.steelworks.stores.brick==10 and w.frontier.yards.steelworks.stores.iron==5,"The yard takes no more than it needs")
	expect(session.submit("restore_module",{"building":b.id}).ok and b.under_construction,"The repair is ordered")
	var sent:Dictionary=session.submit("restore_crew",{"building":b.id}); expect(sent.ok and "5 settlers" in sent.message,"A crew goes: "+sent.message); began=w.elapsed
	while b.under_construction and w.elapsed-began<96*3600.: w.advance(1800)
	print("Repaired after %.1f h · %s"%[(w.elapsed-began)/3600.,b.status])
	expect(not Restoration.broken(b) and b.condition==1.,"It is repaired: "+b.status)
	expect(w.frontier.yards.steelworks.stores=={"welding_equipment":1,"construction_equipment":1},"The tools are back in the yard: %s"%w.frontier.yards.steelworks.stores)
	expect(b.worker_capacity()>0 and b.stats.starter==["lance","flue"],"Ready for a worker, small parts and all")
	var s=w.settlers[5]; w.assign(s,"Work",b.id); expect(not Restoration.encamped(w,s),"Its worker lives at camp")
	var path:="user://found_chamber_test.save"
	if w.save_to(path)==OK:
		var back:=WorldState.load_from(path); expect(back!=null and ruin(back).stats.starter==["lance","flue"] and not Restoration.broken(ruin(back)),"A save keeps it"); DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	else: expect(false,"Saving")

func output() -> void:
	var w:=fresh(); var b=works(w); var text:String=w.Industry.starter_text(b); expect("3 of 12" in text,text)
	var carbon:float=w.stock.carbon; var made:=day(w,b); print("As found: %.2f an hour · %s"%[made,b.status])
	expect(absf(made-3.)<=.26,"3 an hour as found: %.2f"%made); expect("small flue" in b.status and "small lance" in b.status,b.status)
	expect(absf(carbon-w.stock.carbon-30.)<=3.,"An hour's steel takes 1 Carbon from Storage: %.0f in 30 hours"%(carbon-w.stock.carbon))
	var vent=place(w,"rudimentary_ventilation",Vector2i(20,0),2); w.industry.dirty=true; made=day(w,b)
	expect("flue" in b.stats.starter and absf(made-3.)<=.26,"Ventilation alone changes nothing, for the smoke has nowhere else to go: %.2f"%made)
	place(w,"exhaust_chimneys",Vector2i(20,10),2); w.industry.dirty=true; made=day(w,b); print("With ventilation and exhaust: %.2f an hour · %s"%[made,b.status])
	expect(b.stats.starter==["lance"],"The flue is gone: %s"%[b.stats.starter]); expect(absf(made-6.)<=.3,"6 an hour with an Exhaust: %.2f"%made); expect("6 of 12" in w.Industry.starter_text(b),"The panel says 6")
	place(w,"injection_lance",Vector2i(14,-10)); w.industry.dirty=true; made=day(w,b)
	expect(b.stats.starter==["lance"] and absf(made-6.)<=.3,"A lance without Carbon does not take over: %.2f"%made)
	place(w,"carbon_feeder",Vector2i(20,-10)); w.industry.dirty=true; made=day(w,b)
	print("With the lance and its Carbon Source: %.2f an hour · %s"%[made,b.status])
	expect(b.stats.starter.is_empty() and w.Industry.starter_text(b).is_empty(),"The small lance is gone")
	expect(b.stats.feeds.by=="lance","The real one feeds it: "+b.status)
	expect(absf(made-12.)<=.3,"One lance and one Carbon Source give 12 an hour in full: %.2f"%made)
	vent.enabled=false; w.industry.dirty=true; w.industry.tick(w)
	expect("Ventilation" in b.status and b.stats.starter.is_empty(),"The small parts never come back: "+b.status)

## The lance first and the ventilation later.
func other_order() -> void:
	var w:=fresh(); var b=works(w); place(w,"injection_lance",Vector2i(14,-10)); place(w,"carbon_feeder",Vector2i(20,-10)); w.industry.dirty=true; var made:=day(w,b)
	expect(b.stats.starter==["flue"] and absf(made-6.)<=.3,"6 an hour that way round: %.2f, %s"%[made,b.stats.starter])

## The one the settlement builds has neither part, and needs the modules from the start.
func built() -> void:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true; w.stock.carbon=100.
	var b=w.place_building("process_chamber",Vector2i(60,110),0,true); hand(w,b); w.industry.tick(w)
	expect(not b.stats.has("starter") and w.Industry.starter_text(b).is_empty(),"No small parts on a built one")
	hand(w,Line.iron(w,b.tile,24.)); w.place_building("casting_mould",b.tile+Vector2i(-10,20),1,true); w.place_building("cooling",b.tile+Vector2i(-21,20),1,true); w.industry.dirty=true; w.industry.tick(w)
	expect("Ventilation" in b.status,"It asks for Ventilation: "+b.status)

func looks() -> void:
	var model=preload("res://scripts/steel_factory.gd").create("process_chamber"); root.add_child(model)
	for state in [[["lance","flue"],true],[["lance","flue"],false],[["lance"],false],[[],false]]:
		model.dress(state[0],state[1])
		for part in {"StarterFlue":"flue" in state[0],"FumeDuct":"flue" not in state[0],"StarterLance":"lance" in state[0],"Ruin":state[1]}:
			var wanted:bool={"StarterFlue":"flue" in state[0],"FumeDuct":"flue" not in state[0],"StarterLance":"lance" in state[0],"Ruin":state[1]}[part]
			expect(model.find_child(part,true,false).visible==wanted,"%s when %s"%[part,state])
			for level in ["near","medium","far"]: expect(model.find_child(part+"_"+level,true,false)!=null,"%s from %s"%[part,level])
		expect((absf(model.lid.rotation.x)>.05)==state[1],"The lid sticks ajar only in the ruin")
	model.free()
