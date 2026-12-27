extends SceneTree
## The three Cokers as installed: one plot of 20 x 24 m at every grade, at most 40 m tall. Each grade makes all that the one below makes, twice as fast,
## and adds the equipment for the next grade of coke. Nothing leaves the plot while it moves, the ropes stay tied, the drums take turns and the gears mesh.
const Factory:=preload("res://scripts/power_factory.gd")
const Routes:=preload("res://scripts/module_routes.gd")
const Contract:=preload("res://scripts/asset_contract.gd")
const Orders:=preload("res://scripts/production_orders.gd")
const Inventory:=preload("res://scripts/graded_inventory.gd")
const HALF:=Vector2(10.01,12.01)
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
## `skip` leaves out the round parts that turn in place: the corners of their boxes would swing out where the parts do not.
func box_of(top:Node3D,start:Node,level:String,skip:=[]) -> AABB:
	var out:=AABB(); var first:=true
	for m in start.find_children("*"+level,"MeshInstance3D",true,false):
		var to:=Transform3D.IDENTITY; var n:Node=m
		var left_out:=false
		while n!=top: left_out=left_out or str(n.name) in skip; to=n.transform*to; n=n.get_parent()
		if left_out: continue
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
	for g in Definitions.COKERS.size():
		var kind:String=Definitions.COKERS[g]; var row:=Routes.row(kind); var model:=Factory.create(kind); expect(model!=null and model.has_method("run"),kind+" has a model that moves")
		if model==null: continue
		expect(int(row.footprint[0])==10 and int(row.footprint[1])==12,kind+" stands on 20 x 24 m")
		for level in ["_near","_medium","_far"]:
			var box:=box_of(model,model,level); expect(box.size.x>19.5 and box.size.z>23.5 and inside(box),"%s%s fills its plot and stays on it: %s"%[kind,level,box])
			expect(box.end.y<=row.hit_height and box.end.y>row.hit_height-.5,"%s%s is %.1f m tall"%[kind,level,box.end.y])
		expect(row.hit_height>tallest and row.hit_height<=40.2,kind+" is taller than the grade before it"); tallest=row.hit_height
		var count:=["_near","_medium","_far"].map(func(l): return triangles(model,l)); print(kind," triangles ",count)
		expect(count[0]<=170000 and count[1]<=70000 and count[2]<=26000 and count[0]>count[1] and count[1]>count[2],"%s has bounded levels of detail: %s"%[kind,count])
		for port in row.ports:
			var mark:=model.find_child("Port_"+port.id,true,false) as Node3D
			expect(mark!=null and mark.position.distance_to(Contract.position(port,row.footprint))<.001,kind+" "+port.id)
		motion(model,kind,g)
		model.free()
func motion(model:Node3D,kind:String,g:int) -> void:
	expect(model.parts.has("Drill1")==(g>0) and model.parts.has("Kiln")==(g>0),kind+" has one drum at grade 1 and two above, with a kiln")
	var low:=INF; var high:=-INF; var deepest:=INF; var east:=-INF
	for i in 96:
		var at:float=float(i)*model.DRILL/48.; model.pose(at)
		var box:=box_of(model,model,"_near",["CokerKiln","CokerPinion"])
		expect(inside(box) and box.end.y<=Routes.row(kind).hit_height,"%s stays on its plot at %.1f s"%[kind,at])
		for d in (2 if g>0 else 1):
			var drill:Node3D=model.node("Drill%d"%d); var rope:Node3D=model.node("Rope%d"%d)
			low=minf(low,drill.position.y); high=maxf(high,drill.position.y)
			expect(absf(rope.position.y-rope.scale.y-drill.position.y-model.HEAD)<.01,"%s has drill %d on its rope at %.1f s"%[kind,d,at])
		if g>0: expect(absf(model.node("Drill0").position.y+model.node("Drill1").position.y-model.REACH[kind][0]-model.REACH[kind][1])<.01,"%s drills one drum while the other fills"%kind)
		var grab:=box_of(model,model.node("Grab"),"_near"); deepest=minf(deepest,grab.position.y); east=maxf(east,grab.end.x)
		var hook:Vector3=model.node("Trolley").position+model.node("Bridge").position; var cable:Node3D=model.node("Cable")
		expect(absf(cable.position.y-cable.scale.y-model.node("Grab").position.y-.12)<.02,"%s has its grab on the ropes at %.1f s"%[kind,at])
		# Low enough to touch the walls or the runway only where the pit is open.
		expect(grab.position.y>3. or grab.position.x>-8.2 and grab.end.x<1.8 and grab.position.z>1.6 and grab.end.z<8.,"%s keeps its grab off the pit's walls at %.1f s: %s %s"%[kind,at,grab,hook])
	expect(high-low>6.,"%s drills %.1f m deep"%[kind,high-low])
	expect(deepest<1.8 and east>2.,"%s lifts coke from the pit (%.1f m) to the slide (%.1f m)"%[kind,deepest,east])
	if g>0:
		for id in ["Kiln","Pinion"]: # Their own axis is Y, and lies along the plot's east edge.
			var body:=box_of(model.node(id),model.node(id),"_near"); var reach:=maxf(maxf(body.end.x,-body.position.x),maxf(body.end.z,-body.position.z))
			expect(reach>.4 and model.node(id).position.x+reach<=HALF.x,"%s turns its %s inside the plot"%[kind,id])
		model.pose(0.); var ring:Basis=model.node("Kiln").transform.basis; var small:Basis=model.node("Pinion").transform.basis
		model.pose(.5); var one:float=(ring.inverse()*model.node("Kiln").transform.basis).get_euler().y; var other:float=(small.inverse()*model.node("Pinion").transform.basis).get_euler().y
		expect(absf(one*model.TEETH+other)<.001 and absf(one)>.01,"%s turns its kiln by the small wheel"%kind)
	model.rest(); for i in 30: model.run(.4,true)
	expect(model.clock>5.,kind+" works")
	for i in 12: model.run(.5,false)
	var stopped:float=model.clock; model.run(1.,false); expect(model.clock==stopped and model.speed==0.,kind+" comes to rest")
func work() -> void:
	var below:=[]
	for g in Definitions.COKERS.size():
		var kind:String=Definitions.COKERS[g]; var type:Dictionary=Definitions.BUILDING_TYPES[kind]
		var full:Array=type.allowed_recipes.filter(func(id): return id not in type.get("half_speed",[]))
		var grades:=full.map(func(id): return int(Definitions.RECIPES[id].produces[0].grade))
		expect(type.grade==g+1 and grades.max()==g+1 and full.all(func(id): return Definitions.RECIPES[id].product_family=="coke"),kind+" makes Petroleum Coke up to G%d"%(g+1))
		expect(below.all(func(id): return id in full) and full.size()>below.size() and type.get("half_speed",[]).is_empty(),kind+" keeps all that the grade before it makes, and has the equipment for more")
		for id in below: expect(Definitions.RECIPES[id].production.paces[kind]==2.*Definitions.RECIPES[id].production.paces.get(Definitions.COKERS[g-1],1.),"%s makes %s twice as fast"%[kind,id])
		below=full
	# Grade 1 has a feed from the start: something a building no later than itself makes.
	var first:Dictionary=Definitions.BUILDING_TYPES.coker_g1
	expect(first.allowed_recipes.any(func(id): return Definitions.RECIPES[id].consumes.any(func(e): return e.good=="heavy_oil_fraction")),"Grade 1 runs on heavy oil")
	expect(first.allowed_recipes.any(func(id): return Definitions.RECIPES[id].consumes.any(func(e): return e.good=="vacuum_residue")),"Grade 1 runs on vacuum residue")
	expect(Definitions.BUILDING_TYPES.values().any(func(t): return int(t.get("tech_level",9))<=first.tech_level and t.allowed_recipes.any(func(id): return id not in t.get("half_speed",[]) and Definitions.RECIPES.has(id) and Definitions.RECIPES[id].produces.any(func(e): return e.good=="heavy_oil_fraction"))),"Heavy oil can be had by then")
	for old in ["kiln","coking_furnace"]: expect(Definitions.BUILDING_TYPES[old].allowed_recipes.all(func(id): return Definitions.RECIPES[id].get("product_family","")!="coke"),old+" no longer makes petroleum coke")
	expect("coke_coal" in Definitions.BUILDING_TYPES.coking_furnace.allowed_recipes and "make_charcoal" in Definitions.BUILDING_TYPES.kiln.allowed_recipes,"The old furnaces keep coal and charcoal")
## A Coker by itself, with a worker and what the recipe takes, delivers a batch in the time its grade allows.
func batches() -> void:
	for kind in Definitions.COKERS:
		for id in Definitions.BUILDING_TYPES[kind].allowed_recipes:
			var r:Dictionary=Definitions.RECIPES[id]; var w:=WorldState.new(false); w.needs_enabled=false; w.research.cheat_unlock_all=true
			var b:=BuildingData.new(); b.id=1; b.kind=kind; w.buildings.append(b)
			expect(w.set_recipe(b,id),"Select %s at %s"%[id,kind])
			var s:=SettlerData.new(); s.id=50; s.job="Work"; s.workplace_id=1; s.inside_building=1; w.settlers.append(s); w.stock={}
			for t in Orders.required(r,b):
				if t.good=="steam": Orders.Thermal.add(b,Inventory.key("steam",t.min_grade),t.qty,Orders.Thermal.STEP)
				else: Inventory.add(b.inventory_buffers if t.good=="heat" else w.production_state if t.good in Orders.FLOWS else w.stock,t.good,t.qty,t.min_grade)
			w._production_tick(b)
			var step:float=Definitions.TICK*preload("res://scripts/skill_progression.gd").crew_speed([s],r.knowledge_domain)*r.production.paces.get(kind,1.)
			expect(is_equal_approx(b.progress,step) and b.operation_working,"%s runs %s by itself: %s"%[kind,id,b.status])
			b.progress=r.duration-step*.5; w._production_tick(b)
			expect(b.batches==1,"%s delivers %s: %s"%[kind,id,b.status])
func _init() -> void:
	models(); work(); batches()
	print("COKER_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
