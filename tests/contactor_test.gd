extends SceneTree
## The four Contactors as installed: glass rain towers on one plot of 12 x 18 m. Each grade makes all that the one below makes, twice as fast,
## and has equipment that opens more. While work goes on, water falls behind the panes; its colour comes from its own picture, not from the sun.
const Factory:=preload("res://scripts/power_factory.gd")
const Routes:=preload("res://scripts/module_routes.gd")
const Contract:=preload("res://scripts/asset_contract.gd")
const Lines:=preload("res://scripts/process_lines.gd")
const Orders:=preload("res://scripts/production_orders.gd")
const Inventory:=preload("res://scripts/graded_inventory.gd")
const HALF:=Vector2(6.01,9.01)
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
	for kind in Definitions.CONTACTORS:
		var row:=Routes.row(kind); var model:=Factory.create(kind); expect(model!=null,kind+" has a model")
		if model==null: continue
		expect(int(row.footprint[0])==6 and int(row.footprint[1])==9,kind+" stands on 12 x 18 m")
		for level in ["_near","_medium","_far"]:
			var box:=bounds(model,level); expect(box.size.x>11.5 and box.size.z>17.5 and inside(box),"%s%s fills its plot and stays on it: %s"%[kind,level,box])
			expect(box.end.y<=row.hit_height and box.end.y>row.hit_height-.5,"%s%s is %.1f m tall"%[kind,level,box.end.y])
		expect(row.hit_height>tallest and row.hit_height<=24.,kind+" is taller than the grade before it"); tallest=row.hit_height
		var count:=["_near","_medium","_far"].map(func(l): return triangles(model,l)); print(kind," triangles ",count)
		expect(count[0]<=130000 and count[1]<=60000 and count[2]<=22000 and count[0]>count[1] and count[1]>count[2],"%s has bounded levels of detail: %s"%[kind,count])
		for port in row.ports:
			var mark:=model.find_child("Port_"+port.id,true,false) as Node3D
			expect(mark!=null and mark.position.distance_to(Contract.position(port,row.footprint))<.001,kind+" "+port.id)
		rain(model,kind); model.free()
func rain(model:Node3D,kind:String) -> void:
	var sheets:=[]
	for id in model.parts: if model.parts[id].has("fall"): sheets.append(id)
	expect(sheets.size()==(4 if kind=="contactor_g4" else 2),"%s has two sheets of rain in each tower: %s"%[kind,sheets])
	expect(not model.water.is_empty() and model.water.all(func(m): return not m.visible),kind+" is dry at rest")
	var lit:={}
	for m in model.water:
		for i in m.mesh.get_surface_count():
			var stuff:=m.get_active_material(i) as BaseMaterial3D
			if stuff.resource_name.begins_with("Machine_Rain"): lit[stuff.resource_name]=stuff.emission_enabled and stuff.emission_texture!=null
	expect(lit.size()>=2 and lit.values().all(func(ok): return ok),"%s: the water brings its own colour: %s"%[kind,lit])
	model.speed=1.
	for id in sheets:
		var it:Dictionary=model.parts[id]; model.pose(0.); var top:float=it.node.position.y; model.pose(.1); expect(it.node.position.y<top,"%s: %s falls"%[kind,id])
		for i in 40:
			model.pose(i*.13); expect(it.node.position.y<=top+.001 and it.node.position.y>top-it.fall-.001,"%s: %s starts again after one pattern"%[kind,id])
	expect(model.water.all(func(m): return m.visible),kind+" rains at work")
	model.rest(); for i in 30: model.run(.4,true)
	expect(model.clock>5.,kind+" works")
	for i in 12: model.run(.5,false)
	var stopped:float=model.clock; model.run(1.,false); expect(model.clock==stopped and model.speed==0. and model.water.all(func(m): return not m.visible),kind+" runs dry when work stops")
func work() -> void:
	var below:=[]
	for g in Definitions.CONTACTORS.size():
		var kind:String=Definitions.CONTACTORS[g]; var type:Dictionary=Definitions.BUILDING_TYPES[kind]
		var full:Array=type.allowed_recipes.filter(func(id): return id not in type.half_speed)
		expect(type.grade==g+1,kind+" has its grade")
		# The first grade bakes coal over a fire of its own, the others with steam: the same gas by another way.
		expect(below.all(func(id): return id in full or id=="order_coal_gas_1_own_fire" and "order_coal_gas_1_8a7d5951a7fd" in full),kind+" keeps all that the grade before it makes")
		expect(g==0 or full.size()>=below.size(),kind+" makes no less: %d"%full.size())
		for id in below:
			if id in full: expect(Definitions.RECIPES[id].production.paces.get(kind,1.)==2.*Definitions.RECIPES[id].production.paces.get(Definitions.CONTACTORS[g-1],1.),"%s makes %s twice as fast"%[kind,id])
		for id in type.half_speed: expect(Definitions.RECIPES[id].production.get("equipment_of","")!="contactor","%s has not the equipment for %s"%[kind,id])
		if g==0: for id in type.allowed_recipes: expect(not Definitions.RECIPES[id].consumes.any(func(e): return e.good in ["heat","steam"]),"Grade 1 has no opening for heat: "+id)
		if g<3: expect(type.tech_level<Definitions.BUILDING_TYPES[Definitions.CONTACTORS[g+1]].tech_level,kind+" comes before the next grade")
		below=full
	expect("order_semiconductor_gases_1_18de54195050" in below and "order_carbon_dioxide_1_2e766f39115e" in below,"The highest grade cleans gases for chips and washes exhaust")
	for id in Definitions.RECIPES:
		var spec:Dictionary=Definitions.RECIPES[id].get("production",{})
		if spec.get("equipment_of","")=="contactor": expect(Definitions.CONTACTORS.any(func(kind): return id in Definitions.BUILDING_TYPES[kind].allowed_recipes),"Some grade has the "+spec.equipment+" for "+id)
## Every order that needs no second machine delivers a batch in the time that its grade allows.
func batches() -> void:
	for kind in Definitions.CONTACTORS:
		for id in Definitions.BUILDING_TYPES[kind].allowed_recipes:
			var r:Dictionary=Definitions.RECIPES[id]; var needs:Array=Lines.edges(kind,r.production)
			if not needs.is_empty(): continue # tests/process_lines_test.gd lays these out.
			var w:=WorldState.new(false); w.needs_enabled=false; w.research.cheat_unlock_all=true
			var b:=BuildingData.new(); b.id=1; b.kind=kind; b.tile=Vector2i(40,40); w.buildings.append(b)
			expect(w.set_recipe(b,id),"Select %s at %s"%[id,kind])
			var s:=SettlerData.new(); s.id=50; s.job="Work"; s.workplace_id=1; s.inside_building=1; w.settlers.append(s); w.stock={}
			for t in Orders.required(r,b)+([r.production.catalyst] if r.production.has("catalyst") else []):
				if t.good=="steam": Orders.Thermal.add(b,Inventory.key("steam",t.min_grade),t.qty,Orders.Thermal.STEP)
				else: Inventory.add(b.inventory_buffers if t.good=="heat" else w.production_state if t.good in Orders.FLOWS else w.stock,t.good,t.qty,t.min_grade)
			var pace:float=r.production.paces.get(kind,1.)*(.5 if id in Definitions.BUILDING_TYPES[kind].half_speed else 1.)
			w._production_tick(b)
			var step:float=Definitions.TICK*preload("res://scripts/skill_progression.gd").crew_speed([s],r.knowledge_domain)*pace
			expect(is_equal_approx(b.progress,step) and b.operation_working,"%s runs %s: %s"%[kind,id,b.status])
			b.progress=r.duration-step*.5; w._production_tick(b)
			expect(b.batches==1,"%s delivers %s: %s"%[kind,id,b.status])
func _init() -> void:
	models(); work(); batches()
	print("CONTACTOR_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
