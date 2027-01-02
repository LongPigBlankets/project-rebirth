extends SceneTree
## The six sets of 2 January 2027 as installed: Electrolyser, Granulator, Settling Tank, Compressor, Condenser and Drawing & Extrusion. Every model
## stands on its plot, fills it and has its openings where the catalogue says; its parts move at work, stay on the plot, stop and go back.
## Each grade still makes what the grade before it makes, twice as fast; and salvaged plastic runs at full speed only beside a Granulator.
const Factory:=preload("res://scripts/power_factory.gd")
const Routes:=preload("res://scripts/module_routes.gd")
const Contract:=preload("res://scripts/asset_contract.gd")
const Shapes:=preload("res://scripts/plant_shapes.gd")
const Lines:=preload("res://scripts/process_lines.gd")
const PLASTIC:="order_thermoset_plastic_1_1d9fee221a56"
var families:=[Definitions.ELECTROLYSERS,Definitions.GRANULATORS,Definitions.SETTLING_TANKS,Definitions.COMPRESSORS.slice(1),Definitions.CONDENSERS,Definitions.DRAWING]
var outlines:={}
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func bounds(root_node:Node3D,level:="_near") -> AABB:
	var out:=AABB(); var first:=true
	for m in root_node.find_children("*"+level,"MeshInstance3D",true,false):
		if not m.is_visible_in_tree() and m.is_inside_tree(): continue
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
	for family in families:
		for kind:String in family:
			var row:=Routes.row(kind); var model:=Factory.create(kind); var plot:=Vector2(row.footprint[0],row.footprint[1])
			expect(model!=null and model.has_method("run"),kind+" has a model that moves")
			if model==null: continue
			for level in ["_near","_medium","_far"]:
				var box:=bounds(model,level)
				expect(box.size.x>plot.x*2.-.4 and box.size.z>plot.y*2.-.4 and box.end.y<=row.hit_height+.02 and box.end.y>row.hit_height-.8,"%s%s fills its plot and is as tall as the catalogue says: %s"%[kind,level,box])
			var count:=["_near","_medium","_far"].map(func(l): return triangles(model,l)); print(kind," triangles ",count)
			expect(count[0]<=131000 and count[1]<=60000 and count[2]<=22000 and count[0]>count[1] and count[1]>count[2],"%s has bounded levels of detail: %s"%[kind,count])
			for port in Definitions.BUILDING_TYPES[kind].ports:
				var mark:=model.find_child("Port_"+port.id,true,false) as Node3D
				expect(mark!=null and mark.position.distance_to(Contract.position(port,row.footprint))<.02,"%s %s lies where the catalogue says: %s, %s"%[kind,port.id,mark.position if mark!=null else null,Contract.position(port,row.footprint)])
			for body in Shapes.BODIES[kind]: expect(body[0].y<=row.hit_height+.7 and absf(body[1].x)+body[0].x*.5<=plot.x+.01 and absf(body[1].y)+body[0].z*.5<=plot.y+.01,kind+": a click box stays on the plot")
			expect(Shapes.BODIES[kind].any(func(body): return body[0].y>row.hit_height-2.),kind+": the tallest part can be clicked")
			moves(model,kind,row,plot); model.free()
func moves(model:Node3D,kind:String,row:Dictionary,plot:Vector2) -> void:
	var still:={}
	for id in model.parts: still[id]=model.parts[id][0].transform
	model.run(0.,false); var turned:={}
	for i in 90:
		model.run(.27,true)
		if i%3==0:
			var box:=bounds(model)
			expect(box.position.x>=-plot.x-.05 and box.end.x<=plot.x+.05 and box.position.z>=-plot.y-.05 and box.end.z<=plot.y+.05 and box.position.y>=-.05 and box.end.y<=row.hit_height+.1,"%s stays on its plot at %.1f: %s"%[kind,model.clock,box])
		for id in still: if not model.parts[id][0].transform.is_equal_approx(still[id]): turned[id]=true
	expect(turned.size()>0,kind+": something moves at work")
	for i in 60: model.run(.25,false)
	var stopped:float=model.clock; model.run(1.,false); expect(model.clock==stopped and model.speed==0.,kind+" stands still when work stops")
	model.rest()
	for id in still: expect(model.parts[id][0].transform.is_equal_approx(still[id]),"%s: %s goes back to how it is drawn"%[kind,id])
func work() -> void:
	for family in families:
		var below:=[]
		for kind:String in family:
			var type:Dictionary=Definitions.BUILDING_TYPES[kind]; var full:Array=type.allowed_recipes.filter(func(id): return id not in type.half_speed)
			expect(type.worker_slots>0 and type.tech_level>0 and not type.construction_cost.is_empty(),kind+" has places to work, a Tech Level and a cost")
			expect(below.all(func(id): return id in full),"%s keeps what the grade before it makes"%kind)
			for id in below:
				var before:String=family[family.find(kind)-1]
				expect(Definitions.RECIPES[id].production.paces.get(kind,1.)==2.*Definitions.RECIPES[id].production.paces.get(before,1.),"%s makes %s twice as fast"%[kind,id])
			if kind==family[0]: expect(type.half_speed.all(func(id): return not Definitions.RECIPES[id].production.has("equipment") or not kind.begins_with(Definitions.RECIPES[id].production.equipment_of)),kind+" makes nothing for which it lacks the equipment")
			below=full
	for id in Definitions.BUILDING_TYPES.granulator_g1.allowed_recipes: expect(int(Definitions.RECIPES[id].produces[0].grade)==1,"Granulator G1 makes simple salts only: "+id)
	for edge in Definitions.RECIPES.order_alkali_2_d5c7fc0abb81.production.line: if "granulator_g2" in edge.kinds: expect("granulator_g1" in edge.kinds,"every Granulator dries Alkali G2")
	for kind in ["waste_g1","waste_g2","workshop","polymer_works_g1"]: expect(PLASTIC not in Definitions.BUILDING_TYPES[kind].allowed_recipes,kind+" does not recover salvaged plastic")
func put(w:WorldState,kind:String,at:Vector2i) -> BuildingData:
	var b:=BuildingData.new(); b.id=w.next_id; w.next_id+=1; b.kind=kind; b.tile=at; w.buildings.append(b); w.industry.dirty=true; return b
func staff(w:WorldState,b:BuildingData) -> void:
	var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.job="Work"; s.workplace_id=b.id; s.inside_building=b.id; w.settlers.append(s)
## How far one minute of work brings the batch.
func pace(w:WorldState,b:BuildingData) -> float:
	b.progress=0.; w.stock={"salvaged_plastic":2.}; w.industry.reservations=null; w._production_tick(b); return b.progress
func plastic() -> void:
	for kind:String in Definitions.DRAWING:
		for helper:String in Definitions.GRANULATORS:
			var w:=WorldState.new(false); w.needs_enabled=false; w.research.cheat_unlock_all=true
			var b:=put(w,kind,Vector2i(40,40)); staff(w,b); expect(w.set_recipe(b,PLASTIC),kind+" takes salvaged plastic")
			var alone:=pace(w,b); expect(alone>0. and b.operation_working,"%s recovers it alone: %s"%[kind,b.status])
			var far:=put(w,helper,Vector2i(60,40)); expect(is_equal_approx(pace(w,b),alone),"a Granulator that stands apart does not help")
			w.buildings.erase(far)
			var near:=put(w,helper,Vector2i(48,40)); var helped:=pace(w,b)
			expect(is_equal_approx(helped,2.*alone),"%s beside %s runs at full speed: %.3f, %.3f alone"%[kind,helper,helped,alone])
			expect(near.operation_working and near.status.begins_with("Running with "),helper+" works along: "+near.status)
			near.enabled=false; expect(is_equal_approx(pace(w,b),alone),"a Granulator that is switched off does not help")
			near.enabled=true; b.progress=Definitions.RECIPES[PLASTIC].duration-1.; w.stock={"salvaged_plastic":2.}; w.industry.reservations=null; w._production_tick(b)
			expect(w.stock.get("thermoplastic",0)==1 and w.stock.get("thermoset_plastic",0)==1 and w.stock.get("salvaged_plastic",0)==0,"two salvaged plastic give one of each: %s"%w.stock)
	var guide:=Lines.guide("drawing_extrusion",Lines.edges("drawing_extrusion",Definitions.RECIPES[PLASTIC].production)); expect(guide.contains("full speed") and guide.contains("half speed") and not guide.contains("Connect"),"the hint says what the Granulator does: "+guide)
func _init() -> void:
	create_timer(100).timeout.connect(func(): push_error("Out of time"); quit(1))
	models(); work(); plastic()
	print("NEW_WORKS_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
