extends SceneTree
## The three Gas Reactors as installed: one plot of 18 x 18 m at every grade, at most 25 m tall. Each grade makes all that the one below makes,
## twice as fast, and has equipment that opens more. A Compressor or a Heat Exchanger helps by standing against it.
const Factory:=preload("res://scripts/power_factory.gd")
const Routes:=preload("res://scripts/module_routes.gd")
const Contract:=preload("res://scripts/asset_contract.gd")
const Lines:=preload("res://scripts/process_lines.gd")
const Orders:=preload("res://scripts/production_orders.gd")
const Inventory:=preload("res://scripts/graded_inventory.gd")
const HALF:=Vector2(9.01,9.01)
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func bounds(root_node:Node3D,level:String) -> AABB:
	var out:=AABB(); var first:=true
	for m in root_node.find_children("*"+level,"MeshInstance3D",true,false):
		var to:=Transform3D.IDENTITY; var n:Node=m
		while n!=root_node: to=n.transform*to; n=n.get_parent()
		var box:AABB=to*m.mesh.get_aabb()
		if first: out=box; first=false
		else: out=out.merge(box)
	return out
func triangles(model:Node3D,level:String) -> int:
	var n:=0
	for m in model.find_children("*"+level,"MeshInstance3D",true,false):
		for s in m.mesh.get_surface_count(): n+=m.mesh.surface_get_array_index_len(s)/3
	return n
func inside(box:AABB) -> bool: return box.position.x>=-HALF.x and box.end.x<=HALF.x and box.position.z>=-HALF.y and box.end.z<=HALF.y
func models() -> void:
	var tallest:=0.
	for kind in Definitions.GAS_REACTORS:
		var row:=Routes.row(kind); var model:=Factory.create(kind); expect(model!=null,kind+" has a model")
		if model==null: continue
		expect(int(row.footprint[0])==9 and int(row.footprint[1])==9,kind+" stands on 18 x 18 m")
		for level in ["_near","_medium","_far"]:
			var box:=bounds(model,level); expect(box.size.x>17.5 and box.size.z>17.5 and inside(box),"%s%s fills its plot and stays on it: %s"%[kind,level,box])
			expect(box.end.y<=row.hit_height and box.end.y>row.hit_height-.5,"%s%s is %.1f m tall"%[kind,level,box.end.y])
		expect(row.hit_height>tallest and row.hit_height<=25.,kind+" is taller than the grade before it, at most 25 m"); tallest=row.hit_height
		var count:=["_near","_medium","_far"].map(func(l): return triangles(model,l)); print(kind," triangles ",count)
		expect(count[0]<=100000 and count[1]<=40000 and count[2]<=15000 and count[0]>count[1] and count[1]>count[2],"%s has bounded levels of detail: %s"%[kind,count])
		for port in row.ports:
			var mark:=model.find_child("Port_"+port.id,true,false) as Node3D
			expect(mark!=null and mark.position.distance_to(Contract.position(port,row.footprint))<.001,kind+" "+port.id)
		model.free()
## Whether an order needs equipment that a Gas Reactor has to have. What a Liquid Reactor needs for it is that machine's own matter.
func special(id:String) -> bool:
	var spec:Dictionary=Definitions.RECIPES[id].production
	return spec.has("equipment") and "gas_reactor".begins_with(spec.get("equipment_of",""))
func work() -> void:
	var below:=[]
	for g in Definitions.GAS_REACTORS.size():
		var kind:String=Definitions.GAS_REACTORS[g]; var type:Dictionary=Definitions.BUILDING_TYPES[kind]
		var full:Array=type.allowed_recipes.filter(func(id): return id not in type.half_speed)
		expect(type.grade==g+1 and below.all(func(id): return id in full),kind+" keeps all that the grade before it makes")
		expect(full.size()>below.size(),kind+" makes more kinds of things: %d"%full.size())
		for id in below:
			if not Definitions.RECIPES[id].production.paces.has(kind): expect(false,"%s has a pace for %s"%[kind,id]); continue
			expect(Definitions.RECIPES[id].production.paces[kind]==2.*Definitions.RECIPES[id].production.paces.get(Definitions.GAS_REACTORS[g-1],1.),"%s makes %s twice as fast"%[kind,id])
		for id in type.half_speed: expect(not special(id),"%s has not the equipment for %s"%[kind,id])
		for id in type.allowed_recipes: expect(Definitions.RECIPES[id].product_family not in ["hydrogen","olefins"],kind+" leaves %s to others"%id)
		below=full
	for id in Definitions.BUILDING_TYPES.gas_reactor_g1.allowed_recipes: expect(not special(id),"Grade 1 has no added equipment: "+id)
	for family in ["hydrogen","olefins"]: expect(Definitions.BUILDING_TYPES.flow_heater_g1.allowed_recipes.any(func(id): return Definitions.RECIPES[id].product_family==family),"The Reformer makes "+family)
	expect(Definitions.BUILDING_TYPES.process_column_g3.allowed_recipes.any(func(id): return Definitions.RECIPES[id].product_family=="olefins"),"The Process Tower separates olefins")
## Every order, with the help it asks for beside it, delivers a batch in the time that the slowest of the machines allows.
func batches() -> void:
	const Fixture:=preload("res://tests/process_fixture.gd")
	for kind in Definitions.GAS_REACTORS:
		for id in Definitions.BUILDING_TYPES[kind].allowed_recipes:
			var r:Dictionary=Definitions.RECIPES[id]; var needs:Array=Lines.edges(kind,r.production)
			if needs.any(func(edge): return not edge.get("beside",false)): continue # tests/process_lines_test.gd lays these out.
			var w:=WorldState.new(false); w.needs_enabled=false; w.research.cheat_unlock_all=true
			var b:=BuildingData.new(); b.id=1; b.kind=kind; b.tile=Vector2i(40,40); w.buildings.append(b)
			expect(w.set_recipe(b,id),"Select %s at %s"%[id,kind])
			var s:=SettlerData.new(); s.id=50; s.job="Work"; s.workplace_id=1; s.inside_building=1; w.settlers.append(s); w.stock={}
			for t in Orders.required(r,b)+([r.production.catalyst] if r.production.has("catalyst") else []):
				if t.good=="steam": Orders.Thermal.add(b,Inventory.key("steam",t.min_grade),t.qty,Orders.Thermal.STEP)
				else: Inventory.add(b.inventory_buffers if t.good=="heat" else w.production_state if t.good in Orders.FLOWS else w.stock,t.good,t.qty,t.min_grade)
			var pace:float=r.production.paces.get(kind,1.)*(.5 if id in Definitions.BUILDING_TYPES[kind].half_speed else 1.)
			if not needs.is_empty():
				w._production_tick(b); expect(b.progress==0. and b.status.begins_with("Connect Compressor"),"%s asks for a Compressor for %s: %s"%[kind,id,b.status])
				Fixture.assemble(w,b,r.production); pace=minf(pace,needs[0].paces.get(needs[0].kinds[0],1.))
			w._production_tick(b)
			var step:float=Definitions.TICK*preload("res://scripts/skill_progression.gd").crew_speed([s],r.knowledge_domain)*pace
			expect(is_equal_approx(b.progress,step) and b.operation_working,"%s runs %s: %s"%[kind,id,b.status])
			b.progress=r.duration-step*.5; w._production_tick(b)
			expect(b.batches==1,"%s delivers %s: %s"%[kind,id,b.status])
	var pressed:Array=Definitions.RECIPES.values().filter(func(r): return r.get("production",{}).get("line",[]).any(func(edge): return edge.get("beside",false) and not edge.get("optional",false)))
	expect(pressed.size()>1 and pressed.all(func(r): return Lines.edges("gas_reactor_g3",r.production).is_empty()),"Grade 3 presses its own gas")
	for r in pressed: expect(Lines.guide("gas_reactor_g3",Lines.edges("gas_reactor_g3",r.production)).is_empty() and "Compressor" in Lines.guide("gas_reactor_g1",Lines.edges("gas_reactor_g1",r.production)),"The screen says what "+r.id+" needs")
func _init() -> void:
	models(); work(); batches()
	print("GAS_REACTOR_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
