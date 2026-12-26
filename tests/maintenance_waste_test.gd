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
const Orders=preload("res://scripts/production_orders.gd")
const Contract=preload("res://scripts/asset_contract.gd")
const Construction=preload("res://scripts/construction.gd")

func check_grade(kind:String,base:Vector2i,tl:int,bill:int,count:int) -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	w.research.cheat_unlock_all=true
	var b:=BuildingData.new()
	b.kind=kind
	b.id=1
	b.tile=Vector2i(20,30)
	var spec:Dictionary=Definitions.BUILDING_TYPES[kind]
	var orders:Array=spec.allowed_recipes
	expect(orders.size()==count+(0 if kind in Definitions.MAINTENANCE_CENTRES else 1) and spec.tech_level==tl,"Orders and tech "+kind)
	expect(Construction.requirements(kind).size()==bill,"Graded bill "+kind)
	var n:=Node3D.new()
	View.build(n,b)
	var parts:Dictionary=n.get_meta("mechanisms")
	var service:=kind in Definitions.MAINTENANCE_CENTRES
	if service:
		expect(Definitions.recipe_for(kind).production.get("radius")==10*(1<<int(spec.grade)),"Default coverage "+kind)
	var ports:={"oil_in":Vector3(-15,.45,1.756),"heavy_out":Vector3(-15,.45,-2.123),"toxic_out":Vector3(-11.125,.45,-7.5)}
	if not service:
		ports.stock_out=Vector3(8,.8,0) if kind=="waste_g1" else Vector3(15,.8,-1)
		ports.filler_out=Vector3(-8,.65,-2) if kind=="waste_g1" else Vector3(-15,.65,-5)
	for turn in 4:
		b.quarter_turns=turn
		var size:=base if turn%2==0 else Vector2i(base.y,base.x)
		expect(b.footprint()==size,"Rotated plot "+kind)
		expect(w.placement_error(kind,b.tile,turn,-1,true).is_empty(),"Placement "+kind)
		expect(b.entrance_tile() in b.entry_tiles(),"Reachable door "+kind)
		var center:=Definitions.tile_center(b.tile)+Vector3(size.x-1,0,size.y-1)
		expect(Modules.ports(b).size()==(5 if kind=="waste_g2" else (0 if service else 2)),"Pipe count "+kind)
		var endpoints:=Modules.ports(b)
		for i in endpoints.size():
			var endpoint:Dictionary=endpoints[i]
			var point:Vector3=(endpoint.position-center).rotated(Vector3.UP,turn*PI*.5)
			var marker:Node3D=n.find_child("Port_"+endpoint.id,true,false)
			expect(point.distance_to(ports[endpoint.id])<.001,"Pipe location "+endpoint.id)
			expect(marker!=null and marker.position.distance_to(point)<.001,"Actual flange "+endpoint.id)
			expect(Contract.position(spec.ports[i],spec.footprint).distance_to(point)<.001,"Contract "+endpoint.id)
	b.quarter_turns=0
	w.buildings.append(b)
	var worker:=SettlerData.new()
	worker.id=42
	worker.job="Work"
	worker.workplace_id=b.id
	worker.inside_building=b.id
	w.settlers.append(worker)
	for order:String in orders:
		var r:Dictionary=Definitions.RECIPES[order]
		w.buildings.resize(1)
		preload("res://tests/process_fixture.gd").assemble(w,b,r.production)
		var label:String=r.production.label
		expect(w.set_recipe(b,order),"Select "+label)
		expect(not r.production.get("temporary_host",false),"Permanent site")
		w.stock={}
		w.production_state={}
		if r.production.get("repair"):
			worker.skills.mechanical=2
			b.stats.erase("repair_attachment")
			expect(not Orders.qualification(w,b,r,[worker]).is_empty(),"Repair gate")
			w.stock["tool@2"]=1
			expect(Orders.fit_attachment(w,b) and Orders.qualification(w,b,r,[worker]).is_empty(),"Attachment qualifies")
			b.stats.erase("repair_attachment")
			worker.skills.mechanical=3
		for t in r.consumes:
			Inventory.add(b.inventory_buffers if t.good=="heat" else w.production_state if t.good in Orders.FLOWS else w.stock,t.good,t.qty,t.min_grade)
		var before:=b.batches
		b.progress=r.duration-1
		w._production_tick(b)
		expect(b.batches==before+1,"Produce "+label+" "+b.status)
		if r.product_family=="maintenance":
			var target:=BuildingData.new()
			target.kind=kind
			var radius:=int(r.production.radius)
			target.tile=b.tile+Vector2i(radius/2,0)
			expect(Orders.maintenance_at(w,target)==radius and not w.stock.has("maintenance"),"Coverage at boundary")
			target.tile.x+=1
			expect(Orders.maintenance_at(w,target)==0,"Outside radius")
			w.elapsed=b.stats.coverage_until
			expect(Orders.maintenance_at(w,b)==0,"Expired coverage")
		elif not r.production.has("randomMix"):
			for t in r.produces:
				expect(Inventory.quantity(w.stock,t.good,t.grade)>=t.qty,"Output "+t.good)
		var key:String="Diagnosticturntable" if kind=="maintenance_g3" else "Hosereel"
		if not service:
			key={"heavy_oil_fraction":"Oilpumpcoupling","fertiliser":"Compostshaft0","thermoset_plastic":"Rotaryscreen","scrap":"Rotaryscreen"}[r.product_family]
		var start:Transform3D=parts[key].transform
		b.operation_working=true
		View.sync(n,b,.34)
		var running:Transform3D=parts[key].transform
		expect(running!=start,"Moving "+key)
		b.operation_working=false
		View.sync(n,b,.34)
		expect(parts[key].transform==running,"Idle "+key)
	n.free()

func _init() -> void:
	check_grade("waste_g1",Vector2i(8,5),3,4,5)
	check_grade("waste_g2",Vector2i(15,8),5,6,6)
	check_grade("maintenance_g1",Vector2i(10,6),3,3,1)
	check_grade("maintenance_g2",Vector2i(10,6),4,5,4)
	check_grade("maintenance_g3",Vector2i(12,9),5,6,6)
	expect(checks>=290,"All five sites completed their checks")
	print("Maintenance and waste ",checks," checks, ",failures," failures")
	quit(1 if failures else 0)
