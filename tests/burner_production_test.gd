extends SceneTree
## Burner production: solid fuel from storage to heat on the doubling ladder, a docked Process Chamber and a Process
## Heat Recovery drawing it, forced draught from G2, pipe-only fuel gas from a docked supplier, the full-buffer stop,
## and G4 waiting for oxygen.
const Burner=preload("res://scripts/burner_production.gd")
const Recovery=preload("res://scripts/heat_recovery.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
const Modules=preload("res://scripts/industrial_modules.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func ticks(w,count:int) -> void:
	for i in range(count): w.industry.tick(w)
## A placement for `kind` whose ports dock `port_id` of `host`, found by probing rotations and nearby tiles.
func dock(w,kind:String,host,port_id:String):
	for turns in range(4):
		for dy in range(-6,7):
			for dx in range(-6,7):
				var probe:=BuildingData.new(); probe.kind=kind; probe.tile=host.tile+Vector2i(dx,dy); probe.quarter_turns=turns
				for p in Modules.ports(probe):
					for q in Modules.ports(host):
						if q.id==port_id and Modules.ports_match(p,q) and w.placement_error(kind,probe.tile,turns,-1,true)=="":
							return w.place_building(kind,probe.tile,turns,true)
	return null
func _init() -> void:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	for g in range(1,4):
		var kind:="burner_g%d"%g
		var allowed:Array=Definitions.BUILDING_TYPES[kind].allowed_recipes
		expect(allowed==["burn_coal_g%d"%g,"burn_charcoal_g%d"%g] and float(Definitions.BUILDING_TYPES[kind].storage_capacity)==12,"%s burns Coal or Charcoal into a heat buffer"%kind)
		var recipe:=Definitions.recipe_for(kind,"burn_coal_g%d"%g)
		expect(float(recipe.produces[0].qty)==[1,2,4][g-1] and absf(float(recipe.consumes[0].qty)-[1.0,1.5,2.25][g-1])<.001,"%s follows the doubling ladder"%kind)
	expect(Definitions.BUILDING_TYPES.burner_g4.allowed_recipes.is_empty(),"G4 waits for an oxygen supply")
	var g1:=w.place_building("burner_g1",Vector2i(40,30),0,true)
	var chamber:=w.place_building("process_chamber",Vector2i(43,29),0,true)
	expect(g1!=null and chamber!=null,"G1 with a Process Chamber on its heat outlet")
	if g1==null or chamber==null: quit(1); return
	g1.current_recipe="burn_coal_g1"; w.stock.coal=5.0
	w.industry.dirty=true; w.industry.tick(w)
	expect(not g1.status.contains("not configured"),"Burners are configured now: "+g1.status)
	expect(g1.status.begins_with("Firing Coal · 1 heat per 8 h"),"G1 fires coal from storage with no workers and natural draught: "+g1.status)
	ticks(w,480)
	expect(absf(Inventory.quantity(g1.inventory_buffers,"heat")-1.0)<.001 and absf(float(w.stock.coal)-3.0)<.001,"One batch: 1 heat made, next batch's coal reserved (%.2f heat, %.2f coal)"%[Inventory.quantity(g1.inventory_buffers,"heat"),float(w.stock.coal)])
	expect(Inventory.quantity(Modules.input_pool(w,chamber),"heat")>=1.0,"The docked Process Chamber sees the Burner's heat")
	expect(not chamber.status.begins_with("Connect Heat Source"),"The chamber accepts a Burner as its heat supplier: "+chamber.status)
	# A Process Heat Recovery takes what the chamber leaves (the chamber keeps its own batch's worth).
	var recovery:=w.place_building("process_heat_recovery",Vector2i(40,24),2,true)
	if recovery!=null:
		expect(Recovery.connect_source(w,recovery,g1.id).ok,"A Burner feeds a Process Heat Recovery")
	# Full buffer stops firing.
	g1.stats.industrial_batch={}; g1.progress=0; g1.inventory_buffers={"heat":12.0}
	if recovery!=null: recovery.stats.heat_links=[]
	w.industry.tick(w)
	expect(g1.status.begins_with("Heat buffer full"),"A full buffer stops the Burner: "+g1.status)
	# G2: forced draught, then pipe-only fuel gas.
	var g2:=w.place_building("burner_g2",Vector2i(60,40),0,true)
	expect(g2!=null,"G2 placed")
	if g2!=null:
		g2.current_recipe="burn_coal_g2"; w.stock.coal=10.0
		w.industry.dirty=true; w.industry.tick(w)
		expect(g2.status.begins_with("Forced draught"),"G2 needs forced draught: "+g2.status)
		var fan=dock(w,"rudimentary_ventilation",g2,"air_in")
		expect(fan!=null,"Ventilation docks on the G2 air inlet")
		if fan!=null:
			fan.inventory_buffers.car_engine=1
			w.industry.dirty=true; ticks(w,2)
			expect(DataSchema.number(fan.stats.get("airflow"))>0 and g2.status.begins_with("Firing Coal · 2 heat per 8 h"),"Engine-driven Ventilation blows; G2 fires at twice G1: "+g2.status+" / "+fan.status)
	# The gas path, with a temporary recipe until the settlement makes gas: pipe-only fuel from the building docked on
	# the fuel pipe. On G1, whose air inlet is on the far edge, so a docked supplier has room on the north edge.
	Definitions.RECIPES["test_burn_coal_gas_g1"]={"id":"test_burn_coal_gas_g1","name":"Heat · Coal Gas","building_type":"burner_g1","consumes":[{"good":"coal_gas","qty":1.0,"min_grade":1}],"produces":[{"good":"heat","qty":1,"grade":1}],"duration":28800}
	Definitions.BUILDING_TYPES.burner_g1.allowed_recipes.append("test_burn_coal_gas_g1")
	var gas_burner:=w.place_building("burner_g1",Vector2i(30,50),0,true)
	if gas_burner!=null:
		gas_burner.current_recipe="test_burn_coal_gas_g1"
		w.industry.dirty=true; w.industry.tick(w)
		expect(gas_burner.status=="Needs Coal Gas through the fuel pipe","Pipe-only fuel gas needs a docked supplier: "+gas_burner.status)
		var works=dock(w,"retort",gas_burner,"fuel_in")
		expect(works!=null,"A Retort's gas outlet docks on the fuel pipe")
		if works!=null:
			Inventory.add(works.inventory_buffers,"coal_gas",3,1)
			w.industry.dirty=true; w.industry.tick(w)
			expect(gas_burner.status.begins_with("Firing Coal Gas") and absf(Inventory.quantity(works.inventory_buffers,"coal_gas")-2.0)<.001,"The Burner draws its gas from the docked supplier: "+gas_burner.status)
	Definitions.BUILDING_TYPES.burner_g1.allowed_recipes.erase("test_burn_coal_gas_g1"); Definitions.RECIPES.erase("test_burn_coal_gas_g1")
	var g4:=w.place_building("burner_g4",Vector2i(60,20),0,true)
	if g4!=null:
		w.industry.dirty=true; w.industry.tick(w)
		expect(g4.status.contains("not configured"),"G4 stays unconfigured without oxygen: "+g4.status)
	print("BURNER_PRODUCTION_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures>0 else 0)
