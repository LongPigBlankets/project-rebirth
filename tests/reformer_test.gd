extends SceneTree
## The three Reformers as installed: one plot of 20 x 26 m at every grade, gas openings where neighbours join, nothing that moves leaves the plot,
## the heat exchanger is their own, and every grade makes twice as much as the one below.
const Factory:=preload("res://scripts/power_factory.gd")
const Routes:=preload("res://scripts/module_routes.gd")
const Contract:=preload("res://scripts/asset_contract.gd")
const Lines:=preload("res://scripts/process_lines.gd")
const FANS:=[0,2,4]
const HALF:=Vector2(10.01,13.01)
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
	for g in Definitions.REFORMERS.size():
		var kind:String=Definitions.REFORMERS[g]; var row:=Routes.row(kind); var model:=Factory.create(kind); expect(model!=null and model.has_method("run"),kind+" has a model")
		if model==null: continue
		expect(int(row.footprint[0])==10 and int(row.footprint[1])==13,kind+" stands on 20 x 26 m")
		for level in ["_near","_medium","_far"]:
			var box:=bounds(model,level); expect(box.size.x>19.5 and box.size.z>25.5 and inside(box),"%s%s fills its plot and stays on it: %s"%[kind,level,box])
			expect(box.end.y<=row.hit_height and box.end.y>row.hit_height-.5,"%s%s is %.1f m tall"%[kind,level,box.end.y])
		expect(row.hit_height>tallest,kind+" is taller than the grade before it"); tallest=row.hit_height
		var count:=["_near","_medium","_far"].map(func(l): return triangles(model,l)); print(kind," triangles ",count)
		expect(count[0]<=100000 and count[1]<=40000 and count[2]<=15000 and count[0]>count[1] and count[1]>count[2],"%s has bounded levels of detail: %s"%[kind,count])
		for port in row.ports:
			var mark:=model.find_child("Port_"+port.id,true,false) as Node3D
			expect(mark!=null and mark.position.distance_to(Contract.position(port,row.footprint))<.001,kind+" "+port.id)
		expect(model.fans.size()==FANS[g],kind+" has %d fans"%FANS[g])
		if g>0:
			var angle:float=model.fans[0].rotation.y
			for i in 40:
				model.run(.37,true); expect(inside(bounds(model,"_near")),"%s stays on its plot"%kind)
			expect(model.fans[0].rotation.y!=angle,kind+" turns its fans")
			for i in 12: model.run(.5,false)
			var stopped:float=model.clock; model.run(1.,false)
			expect(model.clock==stopped and model.speed==0.,kind+" comes to rest")
		model.free()
	expect(not Definitions.BUILDING_TYPES.has("flow_heater_g4"),"There is no fourth Reformer")
func work() -> void:
	var first:Array=Definitions.BUILDING_TYPES[Definitions.REFORMERS[0]].allowed_recipes
	expect(first.size()>0,"The Reformer has work to do")
	for g in Definitions.REFORMERS.size():
		var kind:String=Definitions.REFORMERS[g]; var type:Dictionary=Definitions.BUILDING_TYPES[kind]
		expect(type.grade==g+1 and type.allowed_recipes==first and type.get("half_speed",[]).is_empty(),kind+" makes all that grade 1 makes")
		expect(g==0 or type.tech_level>Definitions.BUILDING_TYPES[Definitions.REFORMERS[g-1]].tech_level,kind+" comes later than the grade before it")
		for id in type.allowed_recipes: expect(Definitions.RECIPES[id].production.paces.get(kind,1.)==pow(2.,g),"%s makes %s at %d times the speed"%[kind,id,int(pow(2,g))])
	var alone:=0
	for id in first:
		var line:Array=Definitions.RECIPES[id].production.get("line",[])
		if line.is_empty(): alone+=1
		for edge in line: expect(not edge.kinds.any(func(k): return k.begins_with("heat_exchanger")),id+" needs no Heat Exchanger beside it")
	expect(alone>=3,"Synthesis gas and mixed olefins need no second machine: %d"%alone)
## A Reformer on its own, with a worker and what the recipe takes, delivers a batch in the time its grade allows.
func batches() -> void:
	const Inventory:=preload("res://scripts/graded_inventory.gd")
	const Orders:=preload("res://scripts/production_orders.gd")
	for kind in Definitions.REFORMERS:
		for id in Definitions.BUILDING_TYPES[kind].allowed_recipes:
			var r:Dictionary=Definitions.RECIPES[id]
			if r.production.has("line"): continue
			var w:=WorldState.new(false); w.needs_enabled=false; w.research.cheat_unlock_all=true
			var b:=BuildingData.new(); b.id=1; b.kind=kind; w.buildings.append(b)
			expect(w.set_recipe(b,id),"Select %s at %s"%[id,kind])
			var s:=SettlerData.new(); s.id=50; s.job="Work"; s.workplace_id=1; s.inside_building=1; w.settlers.append(s); w.stock={}
			for t in Orders.required(r,b)+([r.production.catalyst] if r.production.has("catalyst") else []):
				if t.good=="steam": Orders.Thermal.add(b,Inventory.key("steam",t.min_grade),t.qty,Orders.Thermal.STEP)
				else: Inventory.add(b.inventory_buffers if t.good=="heat" else w.production_state if t.good in Orders.FLOWS else w.stock,t.good,t.qty,t.min_grade)
			w._production_tick(b)
			var step:float=Definitions.TICK*preload("res://scripts/skill_progression.gd").crew_speed([s],r.knowledge_domain)*r.production.paces.get(kind,1.)
			expect(is_equal_approx(b.progress,step) and b.operation_working,"%s runs %s by itself: %s"%[kind,id,b.status])
			b.progress=r.duration-step*.5; w._production_tick(b)
			expect(b.batches==1,"%s delivers %s: %s"%[kind,id,b.status])
func _init() -> void:
	models(); work(); batches()
	print("REFORMER_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
