extends SceneTree
const I=preload("res://scripts/graded_inventory.gd")
const Row=preload("res://scripts/recipe_row.gd")
const Exhaust=preload("res://scripts/exhaust_network.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func building(w,kind:String,tile:Vector2i,turns:int=0) -> BuildingData:
	var b:=BuildingData.new(); b.kind=kind; b.id=w.next_id; w.next_id+=1; b.tile=tile; b.quarter_turns=turns
	b.display_name=Definitions.BUILDING_TYPES[kind].name
	w.buildings.append(b); return b
func _init() -> void:
	var names={"iron":["Pig Iron / Cast Iron","Forgeable Iron","Refined Iron","High-Purity Iron"],"steel":["Basic Steel","Structural Steel","Engineering Steel"]}
	for state in ["molten_steel","hot_cast_steel"]: names[state]=names.steel
	for good in names:
		var rows:=Definitions.GOOD_GRADES.filter(func(row): return row.good_id==good)
		expect(rows.size()==names[good].size(),"Grade count for "+good)
		for i in range(names[good].size()): expect(Definitions.grade_name(good,i+1)==names[good][i],"Named grade "+good+str(i+1))
	expect(not Definitions.GOODS.has("pig_iron") and not Definitions.GOODS.has("cast_iron") and not Definitions.GOODS.has("direct_reduced_iron"),"No proliferation of Iron goods")
	expect(I.plan({"iron":2,"wood":4},Definitions.RECIPES.order_tool_1_053d592c6b00.consumes).ok,"Any iron makes plain tools")
	for id in Definitions.RECIPES: expect(not Definitions.RECIPES[id].produces.any(func(p): return p.good=="tool" and p.grade==2) or not Definitions.RECIPES[id].consumes.any(func(c): return c.good=="iron"),"Tools G2 take steel, not iron: "+id)
	expect(not I.plan({"iron@2":1,"wood":1},Definitions.RECIPES.improved_tools_iron.consumes).ok,"Improved tools need Refined Iron")
	expect(I.plan({"iron@3":1,"wood":1},Definitions.RECIPES.improved_tools_iron.consumes).ok,"Refined Iron makes improved tools")
	expect(not Definitions.RECIPES.has("iron_parts_g1"),"Parts cannot bypass the Cast Iron restriction")
	expect(not I.plan({"iron@4":20,"coal":20},Definitions.RECIPES.refine_iron.consumes).ok,"Cast-Iron refining cannot downgrade high-purity stock")
	expect(I.plan({"iron":2,"coal":1,"heat@3":1},Definitions.RECIPES.refine_iron.consumes).ok,"Exact G1 refining remains possible")
	expect(Row.grade_text({"good":"iron","min_grade":1,"max_grade":1},true).contains("Cast Iron"),"Recipe UI names exact subtype")
	expect(Row.grade_text({"good":"iron","min_grade":2},true).contains("Forgeable Iron or better"),"Recipe UI explains minimum subtype")
	var normalized:=DataSchema.normalize("building_type",{"id":"null_test","exhaust_profile":null,"exhaust_accepts":null,"exhaust_capacity":null})
	expect(normalized.exhaust_profile.is_empty() and normalized.exhaust_accepts.is_empty() and normalized.exhaust_capacity==0,"Null exhaust fields are harmless")
	var w:=WorldState.new(); w.needs_enabled=false; w.buildings.clear(); w.settlers.clear()
	var vent:=building(w,"rudimentary_ventilation",Vector2i(40,27),2)
	var tower:=building(w,"exhaust_tower",Vector2i(40,37),2)
	var chamber:=building(w,"process_chamber",Vector2i(20,27))
	var cooling:=building(w,"cooling",Vector2i(37,27))
	w.industry.rebuild(w)
	expect(w.industry.connected(w,vent,"exhaust")==tower,"Ventilation's smoke outlet matches the Tower's intake")
	expect(w.industry.connected(w,cooling,"exhaust")==null,"Cooling cannot connect directly to tower")
	expect(w.Industry.ports(tower).size()==1,"Tower has just one connection")
	expect(w.industry.connected(w,vent,"air")==chamber,"Air remains a separate connected route")
	var vent_profile:Dictionary=Definitions.BUILDING_TYPES.rudimentary_ventilation.exhaust_profile.duplicate()
	Definitions.BUILDING_TYPES.rudimentary_ventilation.exhaust_profile={"smoke":1,"steam":1}
	vent.stats.airflow=1; chamber.status="Processing"; cooling.status="Cooling steel"
	Exhaust.tick(w,w.industry)
	expect(tower.stats.exhaust_flow.get("smoke")==1 and tower.stats.exhaust_flow.get("steam")==1,"Same tower handles Smoke and Steam simultaneously")
	expect(is_equal_approx(tower.stats.exhaust_received_per_hour,2),"Flow aggregation is exact")
	expect(tower.worker_capacity()==0 and tower.status.contains("no workers"),"Passive stack doesn't require operators")
	expect(is_equal_approx(tower.stats.exhaust_totals.smoke,1.0/60),"Cumulative flow uses simulation minutes")
	tower.condition=.012
	Exhaust.tick(w,w.industry)
	expect(is_equal_approx(tower.stats.exhaust_received_per_hour,1.2) and is_equal_approx(tower.stats.exhaust_overflow_per_hour,.8),"Shared capacity is bounded by condition")
	tower.mode="paused"; Exhaust.tick(w,w.industry)
	expect(tower.stats.exhaust_received_per_hour==0 and vent.stats.exhaust_destination==-1,"Paused tower safely falls back to local exhaust")
	tower.mode="production"; tower.condition=1; chamber.status="Blocked"; cooling.status="Needs Water"
	Exhaust.tick(w,w.industry)
	expect(tower.stats.exhaust_received_per_hour==0,"Idle and water-starved machines generate no routed flow")
	# Other media use the ventilation connection, never extra tower side ports.
	Definitions.BUILDING_TYPES.rudimentary_ventilation.exhaust_profile={"process_gas":2,"invalid":null}
	chamber.status="Processing"; Exhaust.tick(w,w.industry)
	expect(tower.stats.exhaust_flow.get("process_gas")==2,"Other exhaust media work via ventilation")
	Definitions.BUILDING_TYPES.rudimentary_ventilation.exhaust_profile=vent_profile
	# Even a geometrically matching machine exhaust may not bypass ventilation.
	var original:Dictionary=Definitions.BUILDING_TYPES.carbon_feeder.duplicate(true)
	Definitions.BUILDING_TYPES.carbon_feeder.ports=[{"id":"exhaust","offset":[1,6],"direction":"south","kind":"out","height":1.0,"transport_class":"exhaust"}]
	Definitions.BUILDING_TYPES.carbon_feeder.exhaust_profile={"process_gas":2,"invalid":null}
	w.buildings.erase(vent)
	var source:=building(w,"carbon_feeder",Vector2i(40,30))
	var s:=SettlerData.new(); s.id=999; s.workplace_id=source.id; s.working=true; w.settlers.append(s)
	w.industry.rebuild(w); Exhaust.tick(w,w.industry)
	expect(w.industry.connected(w,source,"exhaust")==null and tower.stats.exhaust_received_per_hour==0,"Only ventilation connects to the tower")
	Definitions.BUILDING_TYPES.carbon_feeder=original
	# Persistence: no automatic remapping of legacy metal stock or tower totals.
	w.stock={"iron":7,"iron@2":3,"iron@4":1,"steel":2,"steel@3":1,"durable_alloy@2":1}
	var path:="/private/tmp/rebirth-metal-specs-save.json"
	expect(w.save_to(path)==OK,"Save with new grade definitions")
	var loaded=WorldState.load_from(path)
	expect(loaded!=null,"Save reloads")
	if loaded!=null:
		for token in w.stock: expect(loaded.stock.get(token)==w.stock[token],"Grade IDs and quantities preserved: "+token)
		for medium in tower.stats.exhaust_totals:
			expect(is_equal_approx(loaded.get_building(tower.id).stats.exhaust_totals[medium],tower.stats.exhaust_totals[medium]),"Exhaust totals survive saves: "+medium)
	print("METAL_SPECS_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
