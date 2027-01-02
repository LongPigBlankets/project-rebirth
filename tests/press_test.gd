extends SceneTree
## The four Presses as installed: one plot of 16 x 10 m, more than half of it under the great screw press; stock comes in and goods leave on the
## conveyor along the back edge. The wheel, the screw and the ram move together, the ram meets the piece and never the bed, and nothing leaves the plot.
## Each grade still makes what the grade before it makes, twice as fast.
const Factory:=preload("res://scripts/power_factory.gd")
const Routes:=preload("res://scripts/module_routes.gd")
const Contract:=preload("res://scripts/asset_contract.gd")
const SHEET:="order_sheet_1_04be13b6122f"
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
	for g in Definitions.PRESSES.size():
		var kind:String=Definitions.PRESSES[g]; var row:=Routes.row(kind); var model:=Factory.create(kind); expect(model!=null and model.has_method("run") and model.grade==g+1,kind+" moves as its own grade")
		if model==null: continue
		expect(int(row.footprint[0])==8 and int(row.footprint[1])==5,kind+" stands on 16 x 10 m")
		for level in ["_near","_medium","_far"]:
			var box:=bounds(model,level); expect(box.size.x>15.7 and box.size.z>9.7 and box.end.y<=row.hit_height+.01 and box.end.y>row.hit_height-.8,"%s%s fills its plot, %.1f m tall"%[kind,level,box.end.y])
		var count:=["_near","_medium","_far"].map(func(l): return triangles(model,l)); print(kind," triangles ",count)
		expect(count[0]<=90000 and count[1]<=36000 and count[2]<=12000 and count[0]>count[1] and count[1]>count[2],"%s has bounded levels of detail: %s"%[kind,count])
		expect(row.ports.size()==2,kind+" has one way in and one way out")
		for port in row.ports:
			var mark:=model.find_child("Port_"+port.id,true,false) as Node3D
			expect(mark!=null and mark.position.distance_to(Contract.position(port,row.footprint))<.01,kind+" "+port.id)
		moves(model,kind,row); model.free()
func moves(model:Node3D,kind:String,row:Dictionary) -> void:
	model.run(0.,false); expect(model.heat==0.,kind+": nothing glows in a Press where nobody has worked")
	var ram:Node3D=model.parts.PressRam[0]; var wheel:Node3D=model.parts.PressWheel[0]; var piece:Node3D=model.parts.PressPiece[0]
	var high:=ram.position.y; var foot:=piece.position.y; var low:=high; var turned:=false; var still:=wheel.transform
	var under:float=(piece.transform*piece.find_children("*_near","MeshInstance3D",true,false)[0].mesh.get_aabb()).end.y if not piece.find_children("*_near","MeshInstance3D",true,false).is_empty() else foot
	for i in 160:
		model.run(.1,true); var box:=bounds(model); low=minf(low,ram.position.y)
		expect(box.position.x>=-8.02 and box.end.x<=8.02 and box.position.z>=-5.02 and box.end.z<=5.02 and box.position.y>=-.02 and box.end.y<=row.hit_height+.01,"%s stays on its plot at %.2f: %s"%[kind,model.clock,box])
		expect(ram.position.y>foot+.05,"%s: the ram stays above the bed at %.2f"%[kind,model.clock])
		turned=turned or not wheel.transform.is_equal_approx(still)
	expect(high-low>.6 and turned,"%s: the wheel turns and the ram comes down %.2f m"%[kind,high-low]); expect(under<=high+.01,kind+": the piece fits under the raised ram")
	var fire:BaseMaterial3D=model.fires.Rolling_Hot[0]; expect(fire.emission_operator==BaseMaterial3D.EMISSION_OP_MULTIPLY,kind+": its light can fade by its colour"); expect(model.heat==1. and fire.emission.r>.9,kind+" glows at work")
	for i in 40: model.run(.25,false)
	expect(model.heat==0. and fire.emission.r==0.,kind+": the metal goes cold when nobody works there")
	var stopped:float=model.clock; model.run(1.,false); expect(model.clock==stopped and model.speed==0.,kind+" stands still when work stops")
	model.rest(); expect(wheel.transform.is_equal_approx(still) and is_equal_approx(ram.position.y,high),kind+" can go back to how it is drawn")
func work() -> void:
	var below:=[]
	for g in Definitions.PRESSES.size():
		var kind:String=Definitions.PRESSES[g]; var type:Dictionary=Definitions.BUILDING_TYPES[kind]; var full:Array=type.allowed_recipes.filter(func(id): return id not in type.half_speed)
		expect(type.grade==g+1 and type.tech_level==g+2 and type.worker_slots>0,kind+" has its grade, its Tech Level and places to work")
		expect(below.all(func(id): return id in full) and full.size()>below.size(),"%s keeps what the grade before it makes and adds to it: %d"%[kind,full.size()])
		for id in below: expect(Definitions.RECIPES[id].production.paces.get(kind,1.)==2.*Definitions.RECIPES[id].production.paces.get(Definitions.PRESSES[g-1],1.),"%s makes %s twice as fast"%[kind,id])
		below=full
		var w:=WorldState.new(false); w.needs_enabled=false; w.research.cheat_unlock_all=true; w.stock={"iron":4.}
		var b:=BuildingData.new(); b.id=w.next_id; w.next_id+=1; b.kind=kind; b.tile=Vector2i(40,40); w.buildings.append(b)
		var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.job="Work"; s.workplace_id=b.id; s.inside_building=b.id; w.settlers.append(s)
		expect(w.set_recipe(b,SHEET),"Sheet at "+kind); w._production_tick(b); expect(b.operation_working,kind+" works: "+b.status)
		b.progress=Definitions.RECIPES[SHEET].duration-1.; w._production_tick(b); expect(w.stock.get("iron",0)==0 and w.stock.get("sheet",0)==8,"%s presses 8 sheets from 4 iron: %s"%[kind,w.stock])
func _init() -> void:
	create_timer(80).timeout.connect(func(): push_error("Out of time"); quit(1))
	models(); work()
	print("PRESS_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
