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
	# No bonus for extra workers (owner, 2026-12-24), but in a pit each digs a share.
	var gain:=2.0 if b.kind=="digsite" else 1.0
	expect(is_equal_approx(b.progress,baseline*gain),"Second worker x%s: %s"%[gain,b.kind])
	two.need_task="sleep"
	b.progress=0; run_tick(w,b)
	expect(is_equal_approx(b.progress,baseline),"Sleeping assistant adds nothing: "+b.kind)
	one.need_task="sleep"
	b.progress=0; run_tick(w,b)
	expect(b.progress==0,"Zero workers cannot progress: "+b.kind)
func network(w) -> Dictionary:
	var n: Dictionary={}
	var offsets={"process_chamber":Vector2i.ZERO,"heat_source":Vector2i(3,-10),"carbon_feeder":Vector2i(10,-6),"rudimentary_ventilation":Vector2i(20,0),"casting_mould":Vector2i(-10,20),"cooling":Vector2i(-21,20)}
	for kind in offsets: n[kind]=w.place_building(kind,Vector2i(60,114)+offsets[kind],3 if kind in ["heat_source","carbon_feeder"] else 2 if kind=="rudimentary_ventilation" else 1 if kind in ["casting_mould","cooling"] else 0,true)
	preload("res://tests/steel_line.gd").coolant(w,Vector2i(60,114))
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
		if kind=="furnace": w.set_recipe(b,"melt_scrap"); preload("res://tests/steel_line.gd").stoke(b)
		if kind=="carbon_feeder": w.set_recipe(b,"carbon_charcoal")
		rates(w,b)
	# Every processing module uses the same crew rule, with independent buffers.
	for kind in ["process_chamber","casting_mould","cooling"]:
		var w:=world(); var n:=network(w)
		n.heat_source.inventory_buffers["heat@3"]=12; n.carbon_feeder.inventory_buffers.carbon=12
		n.rudimentary_ventilation.inventory_buffers.engine=1
		if kind=="process_chamber": preload("res://tests/steel_line.gd").iron(w,n.process_chamber.tile,24.)
		if kind=="casting_mould": n.process_chamber.inventory_buffers.molten_steel=12
		if kind=="cooling": n.casting_mould.inventory_buffers.hot_cast_steel=12
		rates(w,n[kind])
		if kind=="process_chamber": expect(n.process_chamber.stats.get("industrial_batch",{}).size()>0,"Unstaffed sources supply stored utilities")
	var w:=world(); var n:=network(w)
	w.industry.tick(w); expect(n.rudimentary_ventilation.worker_capacity()==0 and n.rudimentary_ventilation.stats.airflow==0,"Ventilation takes no workers, and stands still without electricity")
	n.rudimentary_ventilation.inventory_buffers.engine=1
	w.industry.tick(w); expect(n.rudimentary_ventilation.stats.airflow==6,"Engine ventilation remains workerless")
	var crew: Array=[]
	for i in range(4): crew.append(SettlerData.new())
	expect(w.Skills.crew_speed(crew,"cooking")==1.0,"Four workers work at the pace of one")
	crew[0].starving=true
	expect(w.Skills.crew_speed(crew,"cooking")==1.0,"The healthiest sets it")
	crew.reverse()
	expect(w.Skills.crew_speed(crew,"cooking")==1.0,"Independent of settler order")
	crew[0].skills.cooking=1
	expect(is_equal_approx(w.Skills.crew_speed(crew,"cooking"),1.1),"Skill bonus preserved")
	crew[2].basic_tool=true; expect(is_equal_approx(w.Skills.crew_speed(crew,"cooking"),1.1),"A Tool in slower hands changes nothing")
	crew[0].basic_tool=true; expect(is_equal_approx(w.Skills.crew_speed(crew,"cooking"),1.155),"In the leader's it adds 5%")
	# Old digsite saves pool shifts once, preserving sleepers and save/load.
	w=world(); var dig:=w.place_building("digsite",Vector2i(69,56),0,true)
	var one:=worker(w,dig); var two:=worker(w,dig)
	one.task_progress=12000; two.need_task="sleep"; two.suspended_task={"job":"Work","workplace":dig.id,"progress":6000}
	w._production_tick(dig)
	expect(dig.progress==18060 and one.task_progress==0 and two.suspended_task.progress==0,"Migrate partial shifts once")
	w._production_tick(dig); expect(dig.progress==18120,"No duplicate legacy credit")
	w.save_to("/private/tmp/rebirth-workforce.json")
	var loaded:=WorldState.load_from("/private/tmp/rebirth-workforce.json")
	expect(loaded.get_building(dig.id).progress==18120,"Shared shift survives save/load")
	# Two workers finish one eight-hour cube in four game hours.
	w=world(); dig=w.place_building("digsite",Vector2i(69,56),0,true)
	worker(w,dig); worker(w,dig)
	for i in range(239): w._production_tick(dig)
	expect(dig.batches==0,"No premature digging output")
	w._production_tick(dig)
	expect(dig.batches==1 and dig.progress==0 and w.frontier.depths[0]==1,"240 minutes yield one shared cube")
	print("WORKFORCE_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
