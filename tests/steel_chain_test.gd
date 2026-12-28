extends SceneTree
## The G1 steelworks from the pit to the rolling mill, at the owner's hourly numbers with one worker at each module:
## 6 ore dug by each of up to eight · 12 ore to 12 molten iron · 12 iron and 2 carbon to 6 molten steel · 6 cast · 6 cooled with 5 coolant ·
## 6 steel to 30 rebar or 24 sheets.
const Line=preload("res://tests/steel_line.gd")
const Row=preload("res://scripts/recipe_row.gd")
const AT:=Vector2i(60,114) # Clear, level ground.
const HOUR:=60 # ticks
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func near(a:float,b:float,label:String) -> void: expect(is_equal_approx(a,b),"%s: %.2f, wanted %.2f"%[label,a,b])
func hand(w,b:BuildingData) -> SettlerData:
	if b.kind=="rudimentary_ventilation": b.inventory_buffers.engine=1; return null # No electricity here.
	var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.position=Definitions.tile_center(Vector2i(65,55)); w.settlers.append(s)
	s.basic_tool=b.kind=="digsite" # Mining needs a Tool. Elsewhere one adds 5%, which would blur the hourly numbers.
	if b.kind=="furnace": s.skills.metallurgy=1
	expect(w.assign(s,"Work",b.id),"Assign "+b.kind); s.path.clear(); s.position=Definitions.tile_center(s.work_tile); return s
func fresh() -> WorldState:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	for token in w.stock: w.stock[token]=0.
	return w
func loose(w,good:String) -> float:
	var sum:=0.
	for pile in w.ground_goods: if pile.good==good: sum+=pile.quantity
	return sum
func _init() -> void:
	catalogue(); pit(); works(); works("injection_lance"); feeds(); belt_tool(); mill(); whole()
	print("STEEL_CHAIN_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)

func catalogue() -> void:
	# Both ways of running each step agree: the modules' own recipe and the production order.
	var wanted:={"mine_hematite":[{},{"hematite":6}],"preheat_hematite":[{"hematite":12,"heat":1},{"molten_hematite":12,"slag":6,"wood_ash":.5}],
		"carbon_coal":[{"coal":4},{"carbon":4}],"carbon_charcoal":[{"charcoal":4},{"carbon":4}],
		"steel_g1":[{"molten_hematite":12,"carbon":2},{"molten_steel":6}],"cast_steel_g1":[{"molten_steel":6},{"hot_cast_steel":6}],
		"cool_steel_g1":[{"hot_cast_steel":6},{"steel":6}],"order_molten_steel_1_2dccd52aa5da":[{"molten_hematite":12,"carbon":2},{"molten_steel":6}],
		"order_hot_cast_steel_1_c81f80197cf7":[{"molten_steel":6},{"hot_cast_steel":6}],"order_steel_1_2bb4033f561c":[{"hot_cast_steel":6},{"steel":6}],
		"order_rebar_1_a4b10d80c04d":[{"steel":6},{"rebar":30,"waste_metal":4}],"order_sheet_2_rolled_steel":[{"steel":6},{"sheet":10,"waste_metal":4}]}
	for id in wanted:
		var r:Dictionary=Definitions.RECIPES[id]; near(r.duration,1800. if (r.building_type.begins_with("casting_mould") or r.building_type.begins_with("cooling")) else 3600.,"An hour each, casting and cooling half: "+id)
		for side in [["consumes",0],["produces",1]]:
			var found:={}
			for e in r[side[0]]: found[e.good]=float(e.qty)
			expect(found.size()==wanted[id][side[1]].size() and found.keys().all(func(g): return is_equal_approx(found[g],float(wanted[id][side[1]].get(g,-1.)))),"%s %s: %s"%[id,side[0],found])
	for id in Definitions.BUILDING_TYPES.rolling_mill.allowed_recipes:
		var r:Dictionary=Definitions.RECIPES[id]
		if r.consumes[0].good!="sheet": expect(int(r.consumes[0].qty)==6 and r.produces[-1].good=="waste_metal","The mill takes the 6 ingots of one cast and trims some off: "+id)

func pit() -> void:
	var w:=fresh(); var dig:=w.place_building("digsite",Vector2i(69,56),0,true); hand(w,dig)
	for i in 100: w.frontier.depths[i]=2
	w.set_recipe(dig,"mine_hematite")
	for i in 3*HOUR: w._production_tick(dig)
	near(loose(w,"hematite"),18.,"Three hours alone in the pit")
	expect(w.frontier.depths.max()==2,"Which hardly dents the first metre")
	near(w.recipe_progress(dig),.15,"The Tool has put it 5% ahead")
	expect(dig.worker_capacity()==8,"Eight places"); var had:=loose(w,"hematite")
	for i in 7: hand(w,dig)
	expect(w.workplace_candidates(dig.id).filter(func(s): return w.at_building(s,dig)).size()==8,"Eight people at the pit")
	var stands:={}
	for tile in dig.work_tiles(): stands[tile]=true
	expect(stands.size()==8,"Each has a place of their own")
	var people:=w.workplace_candidates(dig.id); var bare:=people.duplicate()
	for s in people: s.basic_tool=false
	near(6.*w.Skills.site_speed(dig,bare,"mining"),48.,"Eight dig 48 an hour before any bonus")
	for s in people: s.basic_tool=true
	near(6.*w.Skills.site_speed(dig,people,"mining"),50.4,"Their Tools add 5%")
	for i in 20*HOUR: w._production_tick(dig)
	expect(absf(loose(w,"hematite")-had-20*50.4)<=6.,"Twenty hours with a full crew: %.0f"%(loose(w,"hematite")-had))
	expect(not w.Frontier.install_equipment(w,dig,true),"No Mining Equipment in Storage yet")
	w.stock.mining_equipment=1.; w.stock["mining_equipment@3"]=1.
	expect(SimulationSession.new(w).submit("mining_equipment",{"building":dig.id,"install":true}).ok and w.stock["mining_equipment@3"]==0. and w.stock.mining_equipment==1.,"The best kit is set up")
	near(6.*w.Skills.site_speed(dig,people,"mining"),50.4*1.3,"Grade 3 adds 30%"); had=loose(w,"hematite")
	expect(not w.Frontier.install_equipment(w,dig,true),"One kit to a pit")
	for i in 20*HOUR: w._production_tick(dig)
	expect(absf(loose(w,"hematite")-had-20*65.52)<=6.,"And the ore shows it: %.0f"%(loose(w,"hematite")-had))
	expect(w.Frontier.install_equipment(w,dig,false) and w.stock["mining_equipment@3"]==1. and w.Skills.equipment_grade(dig)==0,"It goes back to Storage")
	near(w.Skills.crew_speed(people,"metallurgy"),1.05,"Anywhere else a crew works at the pace of one, plus the Tool")

## The whole line, with the Carbon Source on the chamber itself or behind an Injection Lance.
func works(lance:="") -> void:
	var w:=fresh(); var n:={}
	var offsets:={"process_chamber":Vector2i.ZERO,"carbon_feeder":Vector2i(10,-6),"rudimentary_ventilation":Vector2i(20,0),"casting_mould":Vector2i(-10,20),"cooling":Vector2i(-21,20)}
	if not lance.is_empty(): offsets.carbon_feeder=Vector2i(20,-10)
	for kind in offsets: n[kind]=w.place_building(kind,AT+offsets[kind],3 if kind=="carbon_feeder" and lance.is_empty() else 2 if kind=="rudimentary_ventilation" else 1 if kind in ["casting_mould","cooling"] else 0,true)
	var pipe:BuildingData=null if lance.is_empty() else w.place_building(lance,AT+Vector2i(14,-10),0,true)
	expect(lance.is_empty() or pipe!=null,"The lance fits between the Carbon Source and the chamber")
	var tank=Line.coolant(w,AT)
	n.furnace=Line.iron(w,AT); w.set_recipe(n.furnace,"preheat_hematite")
	for kind in n: hand(w,n[kind])
	w.industry.rebuild(w)
	expect(w.industry.connected(w,n.process_chamber,"molten_iron","furnace")==n.furnace and w.industry.connected(w,n.furnace,"molten_iron")==n.process_chamber,"The channel joins the furnace and the chamber")
	w.stock.hematite=1000.; w.stock.coal=1000.
	var step:=func(ticks:int) -> void:
		for i in ticks: w._production_tick(n.furnace); w.industry.tick(w)
	step.call(12*HOUR) # Fill every buffer on the way.
	var channel:BuildingData=w.buildings.filter(func(b): return b.kind=="molten_channel_g1")[0]
	expect(channel.stats.flow=="molten_hematite" and "Molten Iron" in channel.status,"The channel says it carries iron: "+channel.status)
	expect(n.furnace.stats.flow=="molten_hematite" and n.process_chamber.stats.flow=="molten_hematite","So do the spouts at its ends")
	expect(Row.availability(w,n.process_chamber,Definitions.RECIPES.steel_g1).ready,"The chamber's panel shows its inputs")
	expect(pipe==null or "Blowing Carbon" in pipe.status,"The lance blows carbon: "+("" if pipe==null else pipe.status))
	expect(w.industry.connected(w,n.process_chamber,"air")==n.rudimentary_ventilation,"Ventilation has its own inlet")
	var slag:float=w.stock.slag; var ore:float=w.stock.hematite; var coal:float=w.stock.coal; var steel:=loose(w,"steel"); var coolant:float=tank.inventory_buffers.water
	var made:Array=[n.furnace.batches,n.process_chamber.batches,n.carbon_feeder.batches,n.casting_mould.batches,n.cooling.batches]
	step.call(24*HOUR)
	var after:Array=[n.furnace.batches,n.process_chamber.batches,n.carbon_feeder.batches,n.casting_mould.batches,n.cooling.batches]
	print("A day of the works, batches: ",made," to ",after," · ore ",ore-w.stock.hematite," coal ",coal-w.stock.coal," steel ",loose(w,"steel")-steel," coolant ",coolant-tank.inventory_buffers.water)
	# A Carbon Source at the chamber gives 2 an hour, just enough for 6 steel. A lance gives more, so then the furnace
	# sets the pace, and its worker, at metallurgy level 1, is 10% quicker. Cooling runs only half of each hour.
	var pace:=1. if lance.is_empty() else 1.1
	expect(absf(ore-w.stock.hematite-288.*pace)<=12.,"A day eats 288 ore, or 317: %.0f"%(ore-w.stock.hematite))
	expect(absf(w.stock.slag-slag-(ore-w.stock.hematite)*.5)<=6.,"Every 12 ore leaves 6 slag: %.0f"%(w.stock.slag-slag))
	expect(absf(coal-w.stock.coal-48.*pace)<=4.,"And 48 coal, or 53: %.0f"%(coal-w.stock.coal))
	expect(absf(loose(w,"steel")-steel-144.*pace)<=6.,"And makes 144 steel, or 158: %.0f"%(loose(w,"steel")-steel))
	expect(absf(coolant-tank.inventory_buffers.water-60.*pace)<=5.,"With 60 coolant, or 66: %.0f"%(coolant-tank.inventory_buffers.water))
	expect(loose(w,"steel")>0. and w.stock.heat==0.,"No heat source stands here")
	# Cut the channel: the chamber stops and the furnace fills up.
	channel.enabled=false; w.industry.dirty=true; step.call(8*HOUR)
	expect("Furnace" in n.process_chamber.status,"Without the channel the chamber asks for a furnace: "+n.process_chamber.status)
	near(n.furnace.inventory_buffers.molten_hematite,24.,"And the furnace stops at 24"); expect("full" in n.furnace.status,"It says so: "+n.furnace.status)

## How fast a chamber takes carbon: 1 an hour by hand, 2 down a trough, 4 through a lance (owner, 2026-12-24).
func feeds() -> void:
	for by in ["hand","touching","belt","one belt, two sources","lance","lance, one source"]:
		var w:=fresh(); var lance:bool=by.begins_with("lance"); var n:={}
		for spot in [["process_chamber",Vector2i.ZERO,0],["rudimentary_ventilation",Vector2i(20,0),2],["casting_mould",Vector2i(-10,20),1],["cooling",Vector2i(-21,20),1]]: n[spot[0]]=w.place_building(spot[0],AT+spot[1],spot[2],true)
		var sources:Array=[]; var belts:Array=[]; var furnaces:Array=[]
		match by:
			"touching": sources=[[Vector2i(10,-6),3]]
			"belt": sources=[[Vector2i(10,-10),3]]; belts=[["",Vector2i(14,-4),0],["",Vector2i(14,-2),0]]
			"one belt, two sources": sources=[[Vector2i(10,-16),3],[Vector2i(15,-10),0]]; belts=[["",Vector2i(14,-10),0],["",Vector2i(14,-8),0],["_merge",Vector2i(14,-6),0],["",Vector2i(14,-5),0],["",Vector2i(14,-3),0],["_half",Vector2i(14,-1),0]]
			"lance":
				sources=[[Vector2i(23,-10),0],[Vector2i(17,-16),3]]; belts=[["_half",Vector2i(22,-6),1],["_merge",Vector2i(21,-6),3],["_half",Vector2i(20,-6),1],["",Vector2i(21,-10),0],["",Vector2i(21,-8),0]]
				n.lance=w.place_building("injection_lance",AT+Vector2i(14,-10),0,true)
			"lance, one source":
				sources=[[Vector2i(20,-10),0]]
				n.lance=w.place_building("injection_lance",AT+Vector2i(14,-10),0,true)
		for spot in sources: furnaces.append(w.place_building("carbon_feeder",AT+spot[0],spot[1],true))
		sources=furnaces; furnaces=[]
		var run:Array=[]
		for spot in belts: run.append(w.place_building("flat_conveyor_g1_single"+spot[0],AT+spot[1],spot[2],true))
		expect(sources.all(func(b): return b!=null) and run.all(func(b): return b!=null),"Everything fits: "+by)
		# Two furnaces pour into one channel, so that iron never holds the chamber back.
		furnaces=[w.place_building("furnace",AT+Vector2i(-14,-6),0,true),w.place_building("furnace",AT+Vector2i(-14,6),3,true)]
		for spot in [["_splitter",Vector2i(-4,4),1],["_half",Vector2i(-4,5),0],["",Vector2i(-3,4),1],["_half",Vector2i(-1,4),1]]: expect(w.place_building("molten_channel_g1"+spot[0],AT+spot[1],spot[2],true)!=null,"Channel")
		expect(furnaces.all(func(b): return b!=null),"Two furnaces")
		if furnaces.has(null) or sources.has(null) or run.has(null): continue
		for b in furnaces: w.set_recipe(b,"preheat_hematite"); hand(w,b); Line.stoke(b)
		for b in sources+[n.process_chamber,n.rudimentary_ventilation]: hand(w,b)
		if by=="lance": # The whole works at full pace: one casting mould and one Cooling Station keep up.
			n.tank=Line.coolant(w,AT); hand(w,n.casting_mould); hand(w,n.cooling)
		w.industry.rebuild(w); w.stock.hematite=5000.; w.stock.coal=5000.; w.stock.carbon=100. if by=="hand" else 0.
		expect(w.industry.reached(w,n.process_chamber,"molten_iron","furnace").size()==2,"The chamber reaches both furnaces")
		expect(w.industry.carbon_feed(w,n.process_chamber).sources.size()==sources.size(),"And every Carbon Source: "+by)
		var step:=func(hours:int) -> void:
			for i in hours*HOUR:
				for b in furnaces: w._production_tick(b)
				w.industry.tick(w)
				if by!="lance": n.process_chamber.inventory_buffers.molten_steel=0.
		step.call(4)
		var steel:=loose(w,"steel"); var coolant:float=0. if by!="lance" else n.tank.inventory_buffers.water
		var before:int=n.process_chamber.batches; var iron:=[furnaces[0].batches,furnaces[1].batches]
		step.call(24)
		var wanted:int={"hand":12,"lance":48,"lance, one source":48}.get(by,24); var made:int=n.process_chamber.batches-before
		expect(absi(made-wanted)<=1,"%s: %d batches of 2 carbon a day, wanted %d (%s)"%[by,made,wanted,n.process_chamber.status])
		print("Carbon %s: %.1f an hour, %d steel an hour · %s"%[by,made*2./24.,roundi(made*6./24.),n.process_chamber.status])
		if by=="lance":
			print("Whole works a day: %d steel, %.0f coolant"%[loose(w,"steel")-steel,coolant-n.tank.inventory_buffers.water])
			expect(absf(loose(w,"steel")-steel-288.)<=12.,"Twelve steel an hour come out of Cooling: %.0f a day"%(loose(w,"steel")-steel))
			expect(absf(coolant-n.tank.inventory_buffers.water-120.)<=6.,"For 5 coolant an hour: %.0f a day"%(coolant-n.tank.inventory_buffers.water))
		if lance: expect(absi(furnaces[0].batches-iron[0]-furnaces[1].batches+iron[1])<=2,"The furnaces share the work: %s"%[[furnaces[0].batches-iron[0],furnaces[1].batches-iron[1]]])
		if by=="hand":
			expect(is_equal_approx(w.stock.carbon,100.-2.*n.process_chamber.batches) or is_equal_approx(w.stock.carbon,98.-2.*n.process_chamber.batches),"It comes out of Storage: %s"%w.stock.carbon)
			w.stock.carbon=0.; step.call(4); expect("by hand" in n.process_chamber.status and "Storage" in n.process_chamber.status,"Without any it says what to do: "+n.process_chamber.status)
			hand(w,n.process_chamber).basic_tool=true; w.stock.carbon=100.; step.call(2); before=n.process_chamber.batches; step.call(24)
			expect(absi(n.process_chamber.batches-before-12)<=1,"A second worker, even with a Tool, shovels no faster: %d"%(n.process_chamber.batches-before))
		if not run.is_empty():
			expect(run.all(func(b): return b.stats.flow=="carbon" and "Carrying Carbon" in b.status),"The belt says it carries carbon: "+run[0].status)
			run[0].enabled=false; w.industry.dirty=true; w.industry.tick(w)
			expect(w.industry.carbon_feed(w,n.process_chamber).sources.size()<sources.size(),"A broken belt carries nothing")
	# A Carbon Source on its own sets its carbon down.
	var w:=fresh(); var alone:=w.place_building("carbon_feeder",AT,0,true); hand(w,alone); w.stock.coal=20.
	for i in 3*HOUR+1: w.industry.tick(w)
	near(loose(w,"carbon"),12.,"Twelve carbon to haul after three hours (%s)"%alone.status)
	w.stock.coal=100.
	for i in 24*HOUR: w.industry.tick(w)
	expect(loose(w,"carbon")==12. and "full" in alone.status and w.stock.coal>=70.,"Left alone it stops: %s, %s coal left"%[alone.status,w.stock.coal])

## The conveyor tool leaves the Carbon Source straight and turns into the chamber by itself.
func belt_tool() -> void:
	var w:=fresh(); var chamber:=w.place_building("process_chamber",AT,0,true); var source:=w.place_building("carbon_feeder",AT+Vector2i(-9,-10),3,true)
	var from:=AT+Vector2i(-5,-4); var to:=AT+Vector2i(14,-1); var kind:="flat_conveyor_g1_single"
	var built:Array=w.build_conveyor(kind,w.plan_conveyor(kind,[from],to).points if w.has_method("plan_conveyor") else preload("res://scripts/conveyor_route.gd").plan(w,kind,[from],to).points,true)
	for b in w.buildings: b.under_construction=false
	w.industry.rebuild(w)
	expect(built.size()>3 and w.industry.carbon_source(w,chamber)==source,"A belt laid from port to port joins them: %d sections"%built.size())

func mill() -> void:
	for job in [["order_rebar_1_a4b10d80c04d","rebar",30.],["order_sheet_1_rolled_lead","sheet",15.]]:
		var w:=fresh(); var b:=w.place_building("rolling_mill",Vector2i(30,30),0,true); expect(b!=null and b.worker_capacity()==2,"A mill with two places"); hand(w,b)
		expect(w.set_recipe(b,job[0]),"Select "+job[1]); var metal:String=Definitions.RECIPES[job[0]].consumes[0].good; w.production_state["hot_cast_"+metal]=18.
		for i in 3*HOUR+2: w._production_tick(b)
		near(w.stock[job[1]]+loose(w,job[1]),3.*job[2],"Three hours of %s (%s)"%[job[1],b.status]); near(w.production_state["hot_cast_"+metal],0.,"From 18 glowing ingots")

## Whole world ticks, through the compiled core where it is built.
func whole() -> void:
	var w:=fresh(); var furnace:=Line.iron(w,AT); w.set_recipe(furnace,"preheat_hematite"); hand(w,furnace); w.stock.hematite=1000.
	w.advance(Definitions.TICK); print("Compiled core: ",w._core!=null)
	for i in 2*HOUR+2: w.advance(Definitions.TICK)
	near(furnace.inventory_buffers.get("molten_hematite",0.),24.,"Two hours at the furnace"); near(w.stock.hematite,976.,"Take 24 ore")
	for i in HOUR: w.advance(Definitions.TICK)
	near(furnace.inventory_buffers.molten_hematite,24.,"Then it is full"); near(w.stock.hematite,976.,"And takes no more"); expect("full" in furnace.status,furnace.status)
	furnace.inventory_buffers.molten_hematite-=12. # As a chamber draws it.
	for i in HOUR+1: w.advance(Definitions.TICK)
	near(furnace.inventory_buffers.molten_hematite,24.,"It fills up again"); near(w.stock.hematite,964.,"With 12 more ore")
