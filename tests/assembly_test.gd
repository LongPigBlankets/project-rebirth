extends SceneTree
## The four Assemblies as installed: they fill their plots, their ports are where goods leave, nothing moves off the plot, and in each one the rotor
## goes into the housing without the thing that carries it running into the housing. Each grade still makes what its predecessor makes.
const Factory:=preload("res://scripts/power_factory.gd")
const Routes:=preload("res://scripts/module_routes.gd")
const Contract:=preload("res://scripts/asset_contract.gd")
const Lines:=preload("res://scripts/process_lines.gd")
## What carries the rotor, where the housing's open end lies from the middle of the plot, and where the core of the rotor and its carrier begin, both
## in metres east of the carrier's own middle.
const WORKS:={"assembly_g1":["Crane",.33,-.90,-.45],"assembly_g2":["Ram",-.95,-2.05,0.],"assembly_g3":["Yoke",-.80,-1.68,-.16],"assembly_g4":["Carry",-.80,-1.63,.36]}
const FRAME:="order_frame_1_77db5ca890b5"
var outlines:={}
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func bounds(root_node:Node3D,level:="_near") -> AABB:
	var out:=AABB(); var first:=true
	for m in root_node.find_children("*"+level,"MeshInstance3D",true,false):
		var to:=Transform3D.IDENTITY; var n:Node=m
		while n!=root_node: to=n.transform*to; n=n.get_parent()
		if not outlines.has(m.mesh): outlines[m.mesh]=m.mesh.create_convex_shape(true,false).points
		for p in to*outlines[m.mesh]:
			if first: out=AABB(p,Vector3.ZERO); first=false
			else: out=out.expand(p)
	return out
func triangles(model:Node3D,level:String) -> int:
	var n:=0
	for m in model.find_children("*"+level,"MeshInstance3D",true,false):
		for s in m.mesh.get_surface_count(): n+=m.mesh.surface_get_array_index_len(s)/3
	return n
func models() -> void:
	for kind in Definitions.ASSEMBLIES:
		var row:=Routes.row(kind); var model:=Factory.create(kind); expect(model!=null and model.has_method("run"),kind+" moves")
		if model==null: continue
		expect(row.footprint==[8.,5.] or row.footprint==[8,5],kind+" stands on 16 x 10 m")
		for level in ["_near","_medium","_far"]:
			var box:=bounds(model,level); expect(box.size.x>15.7 and box.size.z>9.7 and box.end.y<=row.hit_height+.01 and box.end.y>row.hit_height-.8,"%s%s fills its plot, %.1f m tall"%[kind,level,box.end.y])
		var count:=["_near","_medium","_far"].map(func(l): return triangles(model,l)); print(kind," triangles ",count)
		expect(count[0]<=90000 and count[1]<=36000 and count[2]<=12000 and count[0]>count[1] and count[1]>count[2],"%s has bounded levels of detail: %s"%[kind,count])
		expect(row.ports.size()==2,kind+" has one way in and one way out")
		for port in row.ports:
			var mark:=model.find_child("Port_"+port.id,true,false) as Node3D
			expect(mark!=null and mark.position.distance_to(Contract.position(port,row.footprint))<.01,kind+" "+port.id)
		var spec:Array=WORKS[kind]; var part:Node3D=model.node(spec[0]); var start:=part.position; var west:=start.x
		for i in 160:
			model.run(.25,true); var box:=bounds(model); west=minf(west,part.position.x)
			expect(box.position.x>=-8.02 and box.end.x<=8.02 and box.position.z>=-5.02 and box.end.z<=5.02 and box.end.y<=row.hit_height+.01,"%s stays on its plot at %.2f: %s"%[kind,i*.25,box])
			expect(is_equal_approx(part.position.y,start.y) and is_equal_approx(part.position.z,start.z),kind+" keeps the rotor on its axis")
		expect(west+spec[2]<spec[1]-.35,"%s: the core goes %.2f m into the housing"%[kind,spec[1]-west-spec[2]])
		expect(west+spec[3]>spec[1]-.001,"%s: the carrier stays %.2f m clear of the housing"%[kind,west+spec[3]-spec[1]])
		var held:float=model.clock
		for i in 20: model.run(.25,false)
		var stopped:float=model.clock; model.run(1.,false)
		expect(stopped<held+2.5 and model.clock==stopped and model.speed==0.,kind+" comes to rest")
		model.free()
	expect(not Definitions.BUILDING_TYPES.has("assembly_g5"),"There is no fifth Assembly")
func work() -> void:
	for i in 4:
		var kind:String=Definitions.ASSEMBLIES[i]; var types:Dictionary=Definitions.BUILDING_TYPES[kind]; var w:=WorldState.new(false); w.research.cheat_unlock_all=true
		var b:=BuildingData.new(); b.kind=kind; b.id=1; w.buildings.append(b)
		expect(types.grade==i+1 and types.tech_level==i+2,kind+" grade and Tech Level"); expect(FRAME in types.allowed_recipes and w.set_recipe(b,FRAME),kind+" makes frames")
		expect(Lines.rate(w,b,Definitions.RECIPES[FRAME].production)>=1.,kind+" works at full speed")
		if i>0: expect(Definitions.BUILDING_TYPES[Definitions.ASSEMBLIES[i-1]].allowed_recipes.filter(func(id): return id not in Definitions.BUILDING_TYPES[Definitions.ASSEMBLIES[i-1]].get("half_speed",[])).all(func(id): return id in types.allowed_recipes),kind+" does all its predecessor does")
func _init() -> void:
	models(); work()
	print("ASSEMBLY_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
