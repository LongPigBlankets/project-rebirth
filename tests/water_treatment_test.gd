extends SceneTree
const View=preload("res://scripts/craft_works_view.gd")
const Modules=preload("res://scripts/industrial_modules.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
var failures:=0
var checks:=0

func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)
func hosts(order:String) -> Array:
	var matches:=[]
	for kind in Definitions.BUILDING_TYPES:
		if order in Definitions.BUILDING_TYPES[kind].allowed_recipes: matches.append(kind)
	matches.sort()
	return matches

func check_grade(kind:String) -> void:
	var old:=kind=="water_g1"
	var base:=Vector2i(9,7) if old else Vector2i(11,10)
	var w:=WorldState.new()
	w.needs_enabled=false
	w.research.cheat_unlock_all=true
	var b:=BuildingData.new()
	b.id=1
	b.kind=kind
	b.tile=Vector2i(20,30)
	var orders:Array=Definitions.BUILDING_TYPES[kind].allowed_recipes
	expect(orders.size()==(5 if old else 8),"Order count "+kind)
	expect(preload("res://scripts/construction.gd").requirements(kind).size()==(5 if old else 6),"Graded construction bill")
	var z:=4.13 if old else 7.13
	var ports:={"dirty_in":Vector3(-base.x,.45,z),"water_out":Vector3(base.x,.45,z),"sludge_out":Vector3(-.095,.45,-base.y)}
	for turn in 4:
		b.quarter_turns=turn
		var size:=base if turn%2==0 else Vector2i(base.y,base.x)
		expect(b.footprint()==size,"Rotated plot "+kind)
		expect(w.placement_error(kind,b.tile,turn,-1,true).is_empty(),"Placement "+kind)
		var center:=Definitions.tile_center(b.tile)+Vector3(size.x-1,0,size.y-1)
		expect(Modules.ports(b).size()==3,"Ports "+kind)
		for endpoint in Modules.ports(b):
			var point:Vector3=(endpoint.position-center).rotated(Vector3.UP,turn*PI*.5)
			expect(point.distance_to(ports[endpoint.id])<.001,"Connection "+endpoint.id+" "+str(point))
		expect(b.entrance_tile() in b.entry_tiles(),"Reachable entrance")
	b.quarter_turns=0
	w.buildings.append(b)
	var worker:=SettlerData.new()
	worker.id=42
	worker.job="Work"
	worker.workplace_id=b.id
	worker.inside_building=b.id
	w.settlers.append(worker)
	var n:=Node3D.new()
	View.build(n,b)
	var parts:Dictionary=n.get_meta("mechanisms")
	expect(parts.size()==(2 if old else 3),"Imported mechanisms")
	for order:String in orders:
		var r:Dictionary=Definitions.RECIPES[order]
		var label:String=r.production.label
		var bio:=label in ["Biological treatment","Nutrient-assisted treatment"]
		var sites:Array=["water_g2"] if bio or label=="Filter toxic waste" else Definitions.WATER_TREATMENT
		if label in ["Settle and filter","Clarify and polish","Recover coal fines"]:
			sites=["settling_tank_g1","settling_tank_g2"]+sites
		expect(hosts(order)==sites,"Permanent hosts "+label)
		expect(w.set_recipe(b,order),"Select "+label)
		w.stock={}
		w.production_state={"electricity":1.}
		for t in r.consumes:
			if t.good!="electricity":Inventory.add(w.stock,t.good,t.qty,t.min_grade)
		if order=="order_filter_toxic_waste":
			var port:Dictionary=Definitions.BUILDING_TYPES[kind].ports[0]
			expect("toxic_waste" in port.carries,"Dirty inlet takes Toxic Waste")
			w.stock.toxic_waste=4
			w.stock.red_mud=5
			w.stock.oil_waste=5
			b.progress=r.duration-1
			w._production_tick(b)
			expect(b.status.contains("Needs"),"Short batch waits")
			expect(w.stock.toxic_waste==4 and not w.stock.has("toxic_sludge"),"No substitute for toxic waste")
			w.stock.toxic_waste=5
		var before:=b.batches
		b.progress=r.duration-1
		w._production_tick(b)
		expect(b.batches==before+1,"Produce "+label+" "+b.status)
		for t in r.produces:
			expect(Inventory.quantity(w.stock,t.good,t.grade)>=t.qty,"Output "+t.good)
		b.operation_working=true
		var angle:float=parts.Clarifierrake.rotation.y
		View.sync(n,b,.34)
		if bio:expect(parts.Airplumes.visible,"Biological aeration")
		if label=="Press ordinary sludge":
			expect(parts.Pressfollower.position.x>parts.Pressfollower.get_meta("home").x,"Press follows ram")
		elif label!="Sanitation return":expect(parts.Clarifierrake.rotation.y!=angle,"Scraper rotates")
		b.operation_working=false
		View.sync(n,b,.12)
		if not old:expect(not parts.Airplumes.visible,"Idle air")
		expect(parts.Pressfollower.position==parts.Pressfollower.get_meta("home"),"Idle press")
	n.free()

func check_toxic_routes() -> void:
	var sources:=[]
	var sinks:=[]
	for r in Definitions.RECIPES.values():
		if r.consumes.any(func(t): return t.good=="toxic_waste"): sinks.append(r.id)
		if not r.produces.any(func(t): return t.good=="toxic_waste"): continue
		sources.append(r.product_family)
		expect(not r.produces.any(func(t):return t.good in ["red_mud","toxic_sludge","oil_waste"]),"Separate toxic outputs "+r.id)
		if r.product_family=="solvent": expect(r.produces[0].grade==3,"Chlorinated solvent only")
	sources.sort()
	expect(sources==["gold","gold_ore","moving_parts","solvent","solvent"],"Only wet gold processing and chlorinated solvents")
	expect(sinks==["order_filter_toxic_waste"],"Raw toxic waste must be filtered before discharge")

func _init() -> void:
	check_toxic_routes()
	for kind in Definitions.WATER_TREATMENT:check_grade(kind)
	print("Water treatment ",checks," checks, ",failures," failures")
	quit(1 if failures else 0)
