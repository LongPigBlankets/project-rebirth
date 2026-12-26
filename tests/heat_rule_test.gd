extends SceneTree
## The owner's heat rule of 26 December 2026: heat goes from a machine to the one that touches it, and through a pipe only with steam.
const Heat:=preload("res://scripts/furnace_heat.gd")
const Thermal:=preload("res://scripts/thermal_pipes.gd")
const Inventory:=preload("res://scripts/graded_inventory.gd")
const Row:=preload("res://scripts/recipe_row.gd")
const FIRE:="order_heat_1_d5c861d0566f"
const MELT:="order_molten_glass_1_0a7a2563fb97"
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func world() -> WorldState:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true; w.settlers.clear(); w.buildings.clear(); w.stock={}; return w
## The first legal place where `kind` touches `host`, whichever way it has to face.
func against(w:WorldState,host:BuildingData,kind:String,recipe:String) -> BuildingData:
	var o:=BuildingData.new(); o.kind=kind
	for turn in 4:
		for x in range(host.tile.x-4,host.tile.x+host.footprint().x+1):
			for y in range(host.tile.y-4,host.tile.y+host.footprint().y+1):
				o.tile=Vector2i(x,y); o.quarter_turns=turn
				if Heat.touching(o,host) and w.placement_error(kind,o.tile,turn,-1,true).is_empty(): return put(w,kind,o.tile,recipe,turn)
	expect(false,"No place for %s against %s"%[kind,host.kind]); return null
func put(w:WorldState,kind:String,tile:Vector2i,recipe:="",turn:=0) -> BuildingData:
	var b:=w.place_building(kind,tile,turn,true); expect(b!=null,"Place "+kind)
	if b==null: return null
	if not recipe.is_empty(): expect(w.set_recipe(b,recipe),kind+" takes "+recipe)
	for spot in maxi(1,b.work_tiles().size()):
		var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; w.settlers.append(s); s.job="Work"; s.workplace_id=b.id; s.inside_building=b.id
		for domain in ["metallurgy","mechanical","digging","chemistry","glassmaking"]: s.skills[domain]=4
		s.position=Definitions.tile_center(b.work_tiles()[mini(spot,b.work_tiles().size()-1)])
	return b
func finish(w:WorldState,b:BuildingData) -> int:
	var before:=b.batches; b.progress=Definitions.RECIPES[b.current_recipe].duration-1.; w._production_tick(b); return b.batches-before
func _init() -> void:
	by_touch(); full(); through_steam(); boiler()
	print("HEAT_RULE_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
func by_touch() -> void:
	var w:=world(); var kiln:=put(w,"kiln",Vector2i(60,60),"kiln"); var size:=kiln.footprint()
	var away:=put(w,"basic_oven",Vector2i(60+size.x+1,60),FIRE); w.stock={"wood":20.,"clay":60.}
	expect(finish(w,away)==1 and away.inventory_buffers.get("heat",0)==1 and not w.production_state.has("heat"),"The oven keeps its heat: "+away.status)
	expect(finish(w,kiln)==0 and kiln.status.contains("Basic Oven"),"One tile away is too far: "+kiln.status)
	expect(not Row.availability(w,kiln,Definitions.RECIPES.kiln).ready,"The panel says so too")
	var corner:=put(w,"basic_oven",Vector2i(60+size.x,60+size.y),FIRE); finish(w,corner)
	expect(finish(w,kiln)==0,"Corner to corner does not touch")
	var oven:=against(w,kiln,"basic_oven",FIRE); finish(w,oven)
	expect(finish(w,kiln)==1 and oven.inventory_buffers.heat==0 and away.inventory_buffers.heat==1,"The one against it gives its heat: "+kiln.status)
	expect(w.stock.get("brick",0)==12 and w.stock.clay==48,"Twelve clay make twelve bricks")
	# Glass needs Medium heat, and wood in an oven gives Low.
	finish(w,oven); w.stock.broken_glass=12.; expect(w.set_recipe(kiln,MELT),"Choose glass"); expect(finish(w,kiln)==0,"Low heat does not melt glass: "+kiln.status)
	oven.inventory_buffers["heat@2"]=1.; expect(finish(w,kiln)==1 and w.production_state.get("molten_glass",0)==2 and oven.inventory_buffers.heat==1,"Medium heat does, and Low stays: "+kiln.status)
	w.buildings.erase(oven); w.industry.dirty=true; expect(Heat.sources(w,kiln).is_empty(),"A removed oven is forgotten")
func full() -> void:
	var w:=world(); var oven:=put(w,"basic_oven",Vector2i(60,60),FIRE); w.stock={"wood":100.}
	for i in 8: finish(w,oven)
	expect(oven.batches==4 and w.stock.wood==92 and oven.status.contains("Hot enough"),"An oven nobody uses stops burning after four: %d, %s"%[oven.batches,oven.status])
func through_steam() -> void:
	var w:=world(); var kiln:=put(w,"kiln",Vector2i(60,60),"kiln"); w.stock={"clay":60.,"broken_glass":24.}
	expect(Thermal.steam_demand(kiln).get("good")=="steam","A kiln takes steam from a pipe")
	var pipe:=put(w,"steam_pipe",Vector2i(60+kiln.footprint().x,61)); if pipe==null: return
	# 1,500 m left is Medium heat, 500 m is Low.
	Thermal.add(kiln,"steam",1.,500); expect(finish(w,kiln)==1 and Inventory.quantity(kiln.inventory_buffers,"steam")==0,"Steam fires bricks and is spent: "+kiln.status)
	expect(w.set_recipe(kiln,MELT),"Choose glass"); Thermal.add(kiln,"steam",1.,500); expect(finish(w,kiln)==0 and Inventory.quantity(kiln.inventory_buffers,"steam")==1,"Cool steam does not melt glass")
	Thermal.add(kiln,"steam",1.,1500); expect(finish(w,kiln)==1 and Thermal.batches(kiln,"steam")==[{"qty":1.,"range":500}],"Hotter steam does, and the cool steam stays: %s %s"%[kiln.status,Thermal.batches(kiln,"steam")])
	# A pipe hands over only steam that is hot enough when it arrives.
	kiln.inventory_buffers={}; kiln.stats.erase("thermal")
	var state:=[]
	for spec in [[900,0.],[1700,1.]]:
		pipe.inventory_buffers={}; pipe.stats.erase("thermal"); Thermal.add(pipe,"steam",1.,spec[0]); Thermal.send(w,pipe,[pipe],1,true,kiln,-1); state.append(Inventory.quantity(kiln.inventory_buffers,"steam")); expect(state[-1]==spec[1],"Steam with %d m left: %s"%[spec[0],state])
func boiler() -> void:
	var w:=world(); var b:=put(w,"boiler",Vector2i(60,60),"order_steam_1_13d1a5a8f743"); w.stock={"water":5.,"wood":10.}; w.production_state={"heat":9.}
	expect(finish(w,b)==0,"Heat elsewhere boils no water: "+b.status)
	var fire:=against(w,b,"basic_oven",FIRE); finish(w,fire)
	expect(finish(w,b)==1 and fire.inventory_buffers.heat==0 and Inventory.quantity(b.inventory_buffers,"steam")==1,"An oven against the boiler does: "+b.status)
