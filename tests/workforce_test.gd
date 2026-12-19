extends SceneTree
var checks:=0
var failures:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func world() -> WorldState:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	for good in Definitions.GOODS:
		for grade in range(1,4): w.Inventory.add(w.stock,good,100,grade)
	return w
func worker(w,b) -> SettlerData:
	var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1
	s.position=Definitions.tile_center(Vector2i(65,55)); w.settlers.append(s)
	expect(w.assign(s,"Work",b.id),"Assign "+b.kind)
	s.path.clear(); s.position=Definitions.tile_center(s.work_tile)
	return s
func run_tick(w,b) -> void:
	if w.Industry.is_module(b): w.industry.tick(w)
	else: w._production_tick(b)
func rates(w,b) -> void:
	var one:=worker(w,b)
	b.progress=0; run_tick(w,b)
	var baseline: float=b.progress
	expect(baseline>0,"One worker progresses: "+b.kind)
	var two:=worker(w,b)
	b.progress=0; run_tick(w,b)
	expect(is_equal_approx(b.progress,baseline*1.25),"Second worker +25%: "+b.kind)
	two.need_task="sleep"
	b.progress=0; run_tick(w,b)
	expect(is_equal_approx(b.progress,baseline),"Sleeping assistant adds nothing: "+b.kind)
	one.need_task="sleep"
	b.progress=0; run_tick(w,b)
	expect(b.progress==0,"Zero workers cannot progress: "+b.kind)
func network(w) -> Dictionary:
	var n: Dictionary={}
	var offsets={"process_chamber":Vector2i.ZERO,"heat_source":Vector2i(-3,1),"carbon_feeder":Vector2i(1,-3),"rudimentary_ventilation":Vector2i(5,1),"casting_mould":Vector2i(1,5),"cooling":Vector2i(1,8)}
	for kind in offsets: n[kind]=w.place_building(kind,Vector2i(26,46)+offsets[kind],0,true)
	return n
func _init() -> void:
	for kind in ["workshop","advanced_workshop","kiln","pump","boiler","improvised_kitchen","furnace","digsite","heat_source","carbon_feeder"]:
		var w:=world()
		if kind=="pump": w.water_tiles[Vector2i(28,30)]=true
		var b:=w.place_building(kind,Vector2i(69,56) if kind=="digsite" else Vector2i(30,30),0,true)
		expect(b!=null,"Place "+kind)
		if b==null: continue
		if kind in ["workshop","advanced_workshop"]: w.set_recipe(b,"scrap_tools")
		if kind=="kiln": w.set_recipe(b,"smelt_scrap")
		if kind=="furnace": w.set_recipe(b,"melt_scrap")
		if kind=="carbon_feeder": w.set_recipe(b,"carbon_charcoal")
		rates(w,b)
	# Every processing module uses the same crew rule, with independent buffers.
	for kind in ["process_chamber","casting_mould","cooling"]:
		var w:=world(); var n:=network(w)
		n.heat_source.inventory_buffers.heat=12; n.carbon_feeder.inventory_buffers.carbon=12
		n.rudimentary_ventilation.inventory_buffers.engine=1
		if kind=="casting_mould": n.process_chamber.inventory_buffers.molten_steel=12
		if kind=="cooling": n.casting_mould.inventory_buffers.hot_cast_steel=12
		rates(w,n[kind])
		if kind=="process_chamber": expect(n.process_chamber.stats.get("industrial_batch",{}).size()>0,"Unstaffed sources supply stored utilities")
	var w:=world(); var n:=network(w)
	var one:=worker(w,n.rudimentary_ventilation)
	w.industry.tick(w); expect(n.rudimentary_ventilation.stats.airflow==1,"One manual ventilator")
	var two:=worker(w,n.rudimentary_ventilation)
	w.industry.tick(w); expect(n.rudimentary_ventilation.stats.airflow==1.25,"Two manual ventilators +25%")
	one.need_task="sleep"; two.need_task="sleep"
	w.industry.tick(w); expect(n.rudimentary_ventilation.stats.airflow==0,"Unstaffed manual ventilation stops")
	n.rudimentary_ventilation.inventory_buffers.engine=1
	w.industry.tick(w); expect(n.rudimentary_ventilation.stats.airflow==6,"Engine ventilation remains workerless")
	var crew: Array=[]
	for i in range(4): crew.append(SettlerData.new())
	expect(w.Skills.crew_speed(crew,"cooking")==1.75,"Four workers = 175%")
	crew[0].starving=true
	expect(w.Skills.crew_speed(crew,"cooking")==1.625,"Health modifies individual contributions")
	crew.reverse()
	expect(w.Skills.crew_speed(crew,"cooking")==1.625,"Independent of settler order")
	crew[0].skills.cooking=1
	expect(is_equal_approx(w.Skills.crew_speed(crew,"cooking"),1.725),"Skill bonus preserved")
	# Old digsite saves pool shifts once, preserving sleepers and save/load.
	w=world(); var dig:=w.place_building("digsite",Vector2i(69,56),0,true)
	one=worker(w,dig); two=worker(w,dig)
	one.task_progress=12000; two.need_task="sleep"; two.suspended_task={"job":"Work","workplace":dig.id,"progress":6000}
	w._production_tick(dig)
	expect(dig.progress==18060 and one.task_progress==0 and two.suspended_task.progress==0,"Migrate partial shifts once")
	w._production_tick(dig); expect(dig.progress==18120,"No duplicate legacy credit")
	w.save_to("/private/tmp/rebirth-workforce.json")
	var loaded:=WorldState.load_from("/private/tmp/rebirth-workforce.json")
	expect(loaded.get_building(dig.id).progress==18120,"Shared shift survives save/load")
	# Two workers finish one eight-hour baseline shift in 6.4 game hours.
	w=world(); dig=w.place_building("digsite",Vector2i(69,56),0,true)
	worker(w,dig); worker(w,dig)
	for i in range(383): w._production_tick(dig)
	expect(dig.batches==0,"No premature digging output")
	w._production_tick(dig)
	expect(dig.batches==1 and dig.progress==0 and w.frontier.depths[0]==1,"384 minutes yields one shared dig cycle")
	print("WORKFORCE_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
