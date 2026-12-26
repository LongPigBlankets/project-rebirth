extends SceneTree
const Exhaust=preload("res://scripts/exhaust_network.gd")
const Menu=preload("res://scripts/build_catalog.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func building(w,kind:String,tile:Vector2i,turns:int=0) -> BuildingData:
	var b:=BuildingData.new(); b.kind=kind; b.id=w.next_id; w.next_id+=1; b.tile=tile; b.quarter_turns=turns
	b.display_name=Definitions.BUILDING_TYPES[kind].name; w.buildings.append(b); return b
func _init() -> void:
	expect(Definitions.BUILDING_TYPES.exhaust_tower.name=="Exhaust Chimney" and not Definitions.BUILDING_TYPES.exhaust_tower.has("ladder"),"The small one has one grade only")
	expect(Definitions.BUILDING_TYPES.exhaust_chimneys.name=="Large Exhaust Chimney G1" and Definitions.BUILDING_TYPES.exhaust_chimneys.grade==1,"The large one is a grade 1 of three")
	var legacy:=BuildingData.from_dict({"kind":"exhaust_tower","name":"Exhaust Tower"})
	expect(legacy.display_name=="Exhaust Chimney","Old default save name migrated")
	legacy=BuildingData.from_dict({"kind":"exhaust_tower","name":"My north exhaust"})
	expect(legacy.display_name=="My north exhaust","Custom save names preserved")
	var profile:Dictionary=Definitions.BUILDING_TYPES.rudimentary_ventilation.exhaust_profile.duplicate()
	Definitions.BUILDING_TYPES.rudimentary_ventilation.exhaust_profile={"smoke":1,"steam":2,"process_gas":3,"invalid":null}
	for kind in ["exhaust_tower","exhaust_chimneys"]:
		var w:=WorldState.new(); w.needs_enabled=false; w.buildings.clear(); w.settlers.clear()
		var vent:=building(w,"rudimentary_ventilation",Vector2i(40,27),2)
		var tower:=building(w,kind,Vector2i(40,37),2) # Turned round, both sizes meet the Ventilation from the same corner tile.
		var chamber:=building(w,"process_chamber",Vector2i(20,27))
		w.industry.rebuild(w); vent.stats.airflow=1; chamber.status="Processing"
		expect(kind in Menu.grouped_buildings().production,kind+" listed under Production")
		expect(w.industry.connected(w,vent,"exhaust")==tower,kind+" connected to existing ventilation")
		expect(w.Industry.ports(tower).size()==1,kind+" has only one port")
		Exhaust.tick(w,w.industry)
		expect(tower.worker_capacity()==0 and tower.status.contains("no workers"),kind+" passive feedback")
		expect(tower.stats.exhaust_received_per_hour==6,kind+" smoke steam and other exhausts routed")
		expect(is_equal_approx(tower.stats.exhaust_totals.process_gas,.05),kind+" cumulative flow")
		expect(tower.operation_working and tower.operation_starts==1,kind+" smokes with the first batch")
		Exhaust.tick(w,w.industry); expect(tower.operation_starts==1,kind+" one puff a batch")
		chamber.batches+=1; Exhaust.tick(w,w.industry); expect(tower.operation_starts==2,kind+" and another with the next")
		var full:float=Definitions.BUILDING_TYPES[kind].exhaust_capacity; expect(full==(500. if kind=="exhaust_chimneys" else 100.),kind+" capacity")
		Definitions.BUILDING_TYPES.rudimentary_ventilation.exhaust_profile={"smoke":full*.5}
		tower.condition=.25; Exhaust.tick(w,w.industry)
		expect(is_equal_approx(tower.stats.exhaust_received_per_hour,full*.25) and is_equal_approx(tower.stats.exhaust_overflow_per_hour,full*.25),kind+" capacity and local overflow")
		tower.mode="paused"; Exhaust.tick(w,w.industry)
		expect(vent.stats.exhaust_destination==-1 and tower.stats.exhaust_received_per_hour==0,kind+" paused local fallback")
		tower.mode="production"; tower.condition=1; Definitions.BUILDING_TYPES.rudimentary_ventilation.exhaust_profile={"smoke":1,"steam":2,"process_gas":3,"invalid":null}
		var p:Dictionary=w.Industry.ports(tower)[0]
		var q:Dictionary=w.Industry.ports(vent).filter(func(port): return port.id=="exhaust")[0]
		for other in ["cooling","casting_mould","exhaust_chimneys","exhaust_tower"]:
			q.owner_kind=other
			expect(not w.Industry.ports_match(p,q) and not w.Industry.ports_match(q,p),kind+" rejects non-ventilation "+other)
		var path:String="/private/tmp/rebirth-"+kind+"-save.json"
		expect(w.save_to(path)==OK,kind+" save")
		var loaded=WorldState.load_from(path)
		expect(loaded!=null and loaded.get_building(tower.id).kind==kind,kind+" reload type")
		if loaded!=null:
			expect(loaded.get_building(tower.id).display_name==tower.display_name,kind+" reload name")
			expect(is_equal_approx(loaded.get_building(tower.id).stats.exhaust_totals.process_gas,tower.stats.exhaust_totals.process_gas),kind+" reload flow")
	Definitions.BUILDING_TYPES.rudimentary_ventilation.exhaust_profile=profile
	print("EXHAUST_CHIMNEYS_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
