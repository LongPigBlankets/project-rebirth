extends SceneTree
## Water Wheel, Magnetic Generator, Power Poles and the Ventilation: which cables form, what they carry, what cuts them.
const Cables=preload("res://scripts/power_lines.gd")
const View=preload("res://scripts/power_line_view.gd")
const Contract=preload("res://scripts/asset_contract.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func near(a:float,b:float) -> bool: return absf(a-b)<=1e-5+absf(b)*1e-3
func _init() -> void: run.call_deferred()
func run() -> void:
	create_timer(5.).timeout.connect(func(): quit(1))
	chain(); spans(); looks()
	print("POWER_LINE_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
func fresh() -> WorldState:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true; w.stock.clear(); return w
func put(w:WorldState,kind:String,at:Vector2i,turn:=0) -> BuildingData:
	var b=w.place_building(kind,at,turn,true); expect(b!=null,"Placed %s: %s"%[kind,w.placement_error(kind,at,turn,-1,true)]); return b
## The "steel mill" cheat's own works on the start map: it finds a river bank and strings the poles itself.
func works() -> WorldState:
	var w:=WorldState.new(); w.create_map(7); w.needs_enabled=false; w.research.cheat_unlock_all=true
	var said:String=preload("res://scripts/cheats.gd").execute(w,"steel mill"); expect("Power Poles carry its current" in said,said); return w
func one(w:WorldState,kind:String) -> BuildingData: return w.buildings.filter(func(b): return b.kind==kind)[-1] # The ruined chamber comes first.
func chain() -> void:
	var w:=works(); var n:={"wheel":one(w,"water_wheel"),"gen":one(w,"electric_turbine"),"vent":one(w,"rudimentary_ventilation"),"chamber":one(w,"process_chamber")}
	var poles:=w.buildings.filter(func(b): return b.kind=="power_pole_g1"); for p in poles: w.buildings.erase(p)
	w.industry.dirty=true; w.industry.tick(w); w.industry.tick(w)
	expect(near(n.gen.stats.electrical_kw,8.) and "No cable" in n.vent.status and n.vent.stats.airflow==0.,"The wheel turns, but no cable: %s, %s"%[n.gen.status,n.vent.status])
	expect(w.industry.connected(w,n.vent,"air")==n.chamber,"The Ventilation touches its chamber")
	w.buildings.append_array(poles); w.industry.dirty=true; w.industry.tick(w)
	expect("no Magnetic Generator" not in poles[0].status and "Carrying up to 8 kW" in poles[1].status,"The poles carry it: "+poles[1].status)
	w.industry.tick(w); w.industry.tick(w)
	expect(near(n.vent.stats.airflow,6.) and "Motor running" in n.vent.status,"The motor runs: "+n.vent.status)
	expect("by cable" in n.gen.status and near(DataSchema.number(w.production_state.get("electricity")),0.),"All by cable, nothing in the pool: "+n.gen.status)
	expect("1 machine on this line" in poles[0].status,poles[0].status)
	# Two motors on 8 kW ask for 10, and get 80% each.
	var second:=BuildingData.new(); second.id=w.next_id; w.next_id+=1; second.kind="rudimentary_ventilation"; second.tile=poles[-1].tile+Vector2i(-9,2); second.quarter_turns=2; second.hp=100; w.buildings.append(second)
	second.stats.fan_draw=w.Industry.fan_draw(second); n.vent.stats.fan_draw=second.stats.fan_draw; second.stats.wired=0.; n.vent.stats.wired=0.; w.industry.rebuild(w)
	var made:=8./1000./60.; expect(near(Cables.feed(w,w.industry,n.gen,made),made) and near(second.stats.wired,made/2.) and near(n.vent.stats.wired,made/2.),"A short supply is shared: %s %s"%[second.stats.wired,n.vent.stats.wired])
	w.buildings.erase(second); w.industry.dirty=true; w.industry.tick(w); w.industry.tick(w)
	# A broken or missing pole cuts the line, a stopped wheel the current.
	poles[1].hp=0; w.industry.tick(w); w.industry.tick(w); expect(n.vent.stats.airflow==0. and "Magnetic Generator" in n.vent.status,"A broken pole cuts it: "+n.vent.status)
	poles[1].hp=100; n.wheel.mode="paused"; w.industry.tick(w); w.industry.tick(w); expect(n.vent.stats.airflow==0. and "needs a running Water Wheel" in n.vent.status,"A stopped wheel: "+n.vent.status)
	n.wheel.mode="production"; w.industry.tick(w); w.industry.tick(w); expect(near(n.vent.stats.airflow,6.),"And on again")
	poles[0].under_construction=true; w.industry.dirty=true; w.industry.tick(w); w.industry.tick(w); expect(n.vent.stats.airflow==0.,"An unfinished pole carries nothing"); poles[0].under_construction=false; w.industry.dirty=true
	# The Engine still works without any.
	n.vent.inventory_buffers.engine=1; w.industry.tick(w); expect(n.vent.stats.airflow==6. and "Engine" in n.vent.status and n.vent.stats.fan_draw==0.,"An Engine asks for nothing")
func spans() -> void:
	var w:=fresh(); var a:=put(w,"power_pole_g1",Vector2i(50,50)); var b:=put(w,"power_pole_g1",Vector2i(65,50)); var c:=put(w,"power_pole_g1",Vector2i(58,54))
	var all:=Cables.survey(w.buildings,w.terrain_heights); expect(all.size()==2,"Three poles take two cables, no loop: %d"%all.size())
	expect(all.all(func(s): return c.id in [s.a,s.b]),"The shortest two")
	w.buildings.erase(c); expect(Cables.survey(w.buildings,w.terrain_heights).size()==1,"30 m apart is in reach")
	b.tile.x=66; b.footprint(); w.buildings.erase(b); b=put(w,"power_pole_g1",Vector2i(66,50)); expect(Cables.survey(w.buildings,w.terrain_heights).is_empty(),"32 m is not")
	w.buildings.erase(b); b=put(w,"power_pole_g1",Vector2i(64,50)); expect(Cables.survey(w.buildings,w.terrain_heights).size()==1,"Clear way")
	var wall:=put(w,"cooling",Vector2i(54,45)); expect(Cables.survey(w.buildings,w.terrain_heights).is_empty(),"A 9 m Cooling Station stands in the way")
	w.buildings.erase(wall); var low:=put(w,"loose_store_g1",Vector2i(55,49)); expect(Cables.survey(w.buildings,w.terrain_heights).size()==1,"A 5.6 m store does not")
	w.buildings.erase(low); b.under_construction=true; expect(Cables.survey(w.buildings,w.terrain_heights).is_empty(),"No cable to an unfinished pole")
	w.industry.dirty=true; w.industry.tick(w); expect("within 30 m" in a.status,"A lone pole says so: "+a.status)
	for s in all: # Never slack enough to walk into.
		for i in 11: expect(Cables.hang(s.from,s.to,i/10.).y>5.,"A cable hangs high")
func looks() -> void:
	var w:=works(); var n:={"gen":one(w,"electric_turbine")}; var omitted:Array=w.frontier.omitted_houses; var poles:=w.buildings.filter(func(b): return b.kind=="power_pole_g1").size()
	var drawn:=View.build(w.buildings,w.terrain_heights,{},omitted); var spans_:=Cables.survey(w.buildings,w.terrain_heights,omitted)
	expect(spans_.size()==poles+1 and drawn.get_child_count()==poles+1,"Generator, %d poles, Ventilation: %d drawn"%[poles,drawn.get_child_count()])
	for i in spans_.size():
		var box:AABB=drawn.get_child(i).mesh.get_aabb(); expect(box.position.y>4.9 and box.end.y<8.1,"Between the masts and the pole tops: %s"%box)
	drawn.free(); n.gen.quarter_turns=1; expect(Cables.top(n.gen,{}).distance_to(n.gen.world_position()+Vector3(-2.45,5.2,2.45))<.01,"The mast turns with its machine")
	for id in ["power_pole_g1","power_landing"]:
		var model:Node3D=load("res://assets/buildings/power/%s.glb"%id).instantiate(); var top:=0.
		for m in model.find_children("*_near","MeshInstance3D",true,false): top=maxf(top,(m.mesh as Mesh).get_aabb().end.y)
		expect(top>(8.2 if id=="power_pole_g1" else 5.3) and top<8.5,id+" height %.2f"%top); model.free()
	expect("power_pole_g1" in preload("res://scripts/build_catalog.gd").grouped_buildings().production,"In the build menu beside the wheel and the generator")
