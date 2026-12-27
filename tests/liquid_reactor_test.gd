extends SceneTree
## The four Liquid Reactors as installed: one plot of 18 x 18 m at every grade. Each grade makes all that the one below makes, twice as fast,
## and has equipment that opens more. The stirrers turn on the spot while work goes on.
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
	for kind in Definitions.LIQUID_REACTORS:
		var row:=Routes.row(kind); var model:=Factory.create(kind); expect(model!=null,kind+" has a model")
		if model==null: continue
		expect(int(row.footprint[0])==9 and int(row.footprint[1])==9,kind+" stands on 18 x 18 m")
		for level in ["_near","_medium","_far"]:
			var box:=bounds(model,level); expect(box.size.x>17.5 and box.size.z>17.5 and inside(box),"%s%s fills its plot and stays on it: %s"%[kind,level,box])
			expect(box.end.y<=row.hit_height and box.end.y>row.hit_height-.5,"%s%s is %.1f m tall"%[kind,level,box.end.y])
		expect(row.hit_height>tallest and row.hit_height<=25.,kind+" is taller than the grade before it"); tallest=row.hit_height
		var count:=["_near","_medium","_far"].map(func(l): return triangles(model,l)); print(kind," triangles ",count)
		expect(count[0]<=140000 and count[1]<=60000 and count[2]<=22000 and count[0]>count[1] and count[1]>count[2],"%s has bounded levels of detail: %s"%[kind,count])
		for port in row.ports:
			var mark:=model.find_child("Port_"+port.id,true,false) as Node3D
			expect(mark!=null and mark.position.distance_to(Contract.position(port,row.footprint))<.001,kind+" "+port.id)
		motion(model,kind)
		model.free()
func motion(model:Node3D,kind:String) -> void:
	expect(model.has_method("run") and model.parts.has("Stirrer0") and model.parts.has("Stirrer1")==(kind in Definitions.LIQUID_REACTORS.slice(2)),kind+" stirs, from grade 3 in two kettles")
	for id in model.parts:
		var part:Node3D=model.parts[id][0]; model.pose(0.); var was:=part.transform
		for i in 24:
			model.pose(i*.5)
			var box:=bounds(model,"_near"); if id=="Stirrer0": expect(inside(box) and box.end.y<=Routes.row(kind).hit_height,"%s stays on its plot at %.1f s"%[kind,i*.5])
			expect(part.position.is_equal_approx(was.origin) and (part.basis*Vector3.UP).is_equal_approx(was.basis*Vector3.UP),"%s turns %s on the spot"%[kind,id])
		model.pose(1.); expect(not part.transform.is_equal_approx(was),"%s turns %s"%[kind,id])
	model.rest(); for i in 30: model.run(.4,true)
	expect(model.clock>5.,kind+" works")
	for i in 12: model.run(.5,false)
	var stopped:float=model.clock; model.run(1.,false); expect(model.clock==stopped and model.speed==0.,kind+" comes to rest")
func work() -> void:
	var below:=[]
	for g in Definitions.LIQUID_REACTORS.size():
		var kind:String=Definitions.LIQUID_REACTORS[g]; var type:Dictionary=Definitions.BUILDING_TYPES[kind]
		var full:Array=type.allowed_recipes.filter(func(id): return id not in type.half_speed)
		expect(type.grade==g+1 and below.all(func(id): return id in full),kind+" keeps all that the grade before it makes")
		expect(full.size()>below.size(),kind+" makes more kinds of things: %d"%full.size())
		for id in below:
			if not Definitions.RECIPES[id].production.paces.has(kind): expect(false,"%s has a pace for %s"%[kind,id]); continue
			expect(Definitions.RECIPES[id].production.paces[kind]==2.*Definitions.RECIPES[id].production.paces.get(Definitions.LIQUID_REACTORS[g-1],1.),"%s makes %s twice as fast"%[kind,id])
		for id in type.half_speed: expect(not Definitions.RECIPES[id].production.has("equipment"),"%s has not the equipment for %s"%[kind,id])
		for id in type.allowed_recipes: expect(Definitions.RECIPES[id].production.group!="Metals",kind+" leaves %s to the refinery and the furnaces"%id)
		if g<3: expect(type.tech_level<Definitions.BUILDING_TYPES[Definitions.LIQUID_REACTORS[g+1]].tech_level,kind+" comes before the next grade")
		# It has no opening for heat, so it must not be asked for any.
		if g==0: for id in type.allowed_recipes: expect(not Definitions.RECIPES[id].consumes.any(func(e): return e.good=="heat"),"Grade 1 needs no heat from outside: "+id)
		below=full
	expect("order_toiletries_2_8ba5d57ae038" in below and "order_diesel_2_890c4fe6ca89" in below,"The highest grade boils soap and treats oils with hydrogen")
	# What the added equipment keeps from a lower grade here is no matter for other buildings.
	for id in Definitions.RECIPES:
		var spec:Dictionary=Definitions.RECIPES[id].get("production",{})
		if spec.get("equipment_of","")=="liquid_reactor": expect(Definitions.LIQUID_REACTORS.any(func(kind): return id in Definitions.BUILDING_TYPES[kind].allowed_recipes),"Some grade has the "+spec.equipment+" for "+id)
	expect("order_solvent_3_4abc5d77fc98" in Definitions.BUILDING_TYPES.condenser_g2.half_speed,"The second Condenser still makes solvent at half speed")
	for id in ["order_gold_1_a9a49296273f","order_alumina_1_8f08baaf49bd"]: expect(id in Definitions.BUILDING_TYPES.metal_refinery_g1.allowed_recipes or id in Definitions.BUILDING_TYPES.wet_refining.allowed_recipes,"The refinery makes "+id)
## Every order that needs no second machine delivers a batch in the time that its grade allows.
func batches() -> void:
	for kind in Definitions.LIQUID_REACTORS:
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
	print("LIQUID_REACTOR_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
