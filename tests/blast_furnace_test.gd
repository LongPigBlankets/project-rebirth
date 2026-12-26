extends SceneTree
const Modules=preload("res://scripts/industrial_modules.gd")
const Exhaust=preload("res://scripts/exhaust_network.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func add(w,kind:String,tile:Vector2i,turn:int=0) -> BuildingData:
	var b:=BuildingData.new(); b.id=w.next_id; w.next_id+=1; b.kind=kind; b.tile=tile; b.quarter_turns=turn
	b.display_name=Definitions.BUILDING_TYPES[kind].name; w.buildings.append(b); return b
func _init() -> void:
	for turn in range(4):
		var w:=WorldState.new(); w.needs_enabled=false; w.buildings.clear(); w.settlers.clear(); w.research.cheat_unlock_all=true
		var furnace:=add(w,"furnace",Vector2i(40,30),turn)
		var ports:=Modules.ports(furnace)
		expect(ports.map(func(p): return p.id)==["ore","air","molten_iron","heat","exhaust"], "One ore belt, one air dock, one iron tap, heat in and fumes out")
		expect(not Modules.is_module(furnace) and Modules.is_connectable(furnace),"Normal production retained independently of connection support")
		var port:Dictionary=ports[1]
		var vent:=add(w,"rudimentary_ventilation",port.cell+port.direction-Modules.rotate(Vector2i(9,5),(turn+1)%4,Vector2i(10,10)),(turn+1)%4)
		vent.inventory_buffers.engine=1
		w.industry.rebuild(w)
		expect(w.industry.connected(w,furnace,"air")==vent and w.industry.connected(w,vent,"air")==furnace,"Bidirectional connection at rotation "+str(turn))
		furnace.status="Producing · 1 worker"; furnace.progress=2345
		w.industry.tick(w)
		expect(furnace.stats.ventilation_airflow==6,"Engine airflow reaches furnace")
		expect(furnace.status=="Producing · 1 worker" and furnace.progress==2345,"Network doesn't overwrite furnace production")
		expect(Exhaust.active(w,vent,w.industry),"Ventilation recognises an active furnace")
		vent.mode="paused"; w.industry.tick(w)
		expect(furnace.stats.ventilation_airflow==0,"Paused blower reports zero airflow")
		expect(furnace.worker_capacity()==2,"Two furnace workers preserved")
		var reload:=BuildingData.from_dict(furnace.to_dict())
		expect(reload.kind=="furnace" and reload.progress==2345,"Existing save type and progress preserved")
		expect(reload.footprint()==furnace.footprint(),"The 10 x 12 layout survives save/load")
		var fake:Dictionary=Modules.ports(vent)[0]; fake.owner_kind="heat_source"
		expect(not Modules.ports_match(port,fake),"Furnace air port accepts only Ventilation")
	# Real placement and production, not only fabricated network records.
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true; w.resources.clear(); w.buildings.clear(); w.settlers.clear(); w.frontier.carts.clear(); w.terrain_heights.clear(); w.rebuild_navigation()
	var furnace:BuildingData=w.place_building("furnace",Vector2i(26,46),0,true)
	expect(furnace!=null,"Furnace can be placed")
	if furnace!=null:
		var vent:BuildingData=w.place_building("rudimentary_ventilation",Vector2i(26,36),1,true)
		expect(vent!=null,"Ventilation can physically adjoin furnace")
		w.industry.rebuild(w)
		expect(w.industry.connected(w,furnace,"air")==vent,"Placed air connection")
		var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; w.settlers.append(s)
		w.assign(s,"Work",furnace.id); s.path.clear(); s.position=Definitions.tile_center(s.work_tile)
		furnace.current_recipe="melt_scrap"; w.stock.scrap=30; preload("res://tests/steel_line.gd").stoke(furnace)
		w._production_tick(furnace)
		expect(furnace.progress>0,"Existing furnace recipe still progresses without forced-air gate")
		furnace.progress=Definitions.RECIPES.melt_scrap.duration-1
		w._production_tick(furnace)
		expect(furnace.batches==1 and w.stock.iron>0 and w.stock.scrap<30,"Furnace completes and delivers existing recipe output")
		var second:=add(w,"furnace",Vector2i(52,30))
		s.skills.metallurgy=1
		w.stock.hematite=36
		expect(w.set_recipe(furnace,"preheat_hematite"),"Select preheat on the active furnace")
		furnace.progress=Definitions.RECIPES.preheat_hematite.duration-1
		w._production_tick(furnace)
		expect(furnace.inventory_buffers.get("molten_hematite",0)==12 and w.stock.molten_hematite==0,"Preheat fills the local buffer")
		for i in range(60): w.frontier.tick(w)
		expect(furnace.inventory_buffers.molten_hematite==12 and second.inventory_buffers.get("molten_hematite",0)==0,"Molten stock stays in its own furnace")
		for i in 200: w._production_tick(furnace)
		expect(furnace.inventory_buffers.molten_hematite==24 and w.stock.hematite==12 and "full" in furnace.status,"It holds 24, then waits for a chamber: "+furnace.status)
		var before: float = w.stock.iron
		expect(w.set_recipe(furnace,"cast_hematite"),"Switch the same furnace to casting")
		furnace.progress=Definitions.RECIPES.cast_hematite.duration-1
		w._production_tick(furnace)
		expect(furnace.inventory_buffers.molten_hematite==21 and w.stock.iron==before+1,"Local casting still produces one iron")
	print("BLAST_FURNACE_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
