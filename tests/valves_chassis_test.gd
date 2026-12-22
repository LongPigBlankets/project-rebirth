extends SceneTree
const View=preload("res://scripts/craft_works_view.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
const Cargo=preload("res://scripts/cargo_visual.gd")
var failures:=0
var checks:=0

func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)

func outlet(kind:String,turn:int) -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	var probe:=BuildingData.new()
	probe.kind=kind
	probe.tile=Vector2i(20,30)
	probe.quarter_turns=turn
	var size:Vector2i=Definitions.BUILDINGS[kind].size
	var pumped:=kind=="valve_g2"
	var first:=4 if pumped else 3
	expect(not w.placement_error(kind,probe.tile,turn,-1,true).is_empty(),"Dry outfall rejected")
	for row in range(first,size.y):
		for col in 5: w.water_tiles[probe.valve_tile(col,row)]=true
	var mouth:=probe.valve_tile(2,size.y-1)
	w.water_tiles.erase(mouth)
	expect(not w.placement_error(kind,probe.tile,turn,-1,true).is_empty(),"Reject dry pipe mouth")
	w.water_tiles[mouth]=true
	var error:=w.placement_error(kind,probe.tile,turn,-1,true)
	expect(error.is_empty(),"Shore "+kind+" "+error)
	if not error.is_empty():return
	var b:=w.place_building(kind,probe.tile,turn,true)
	for stand in b.entry_tiles()+b.work_tiles():expect(not w.water_tiles.has(stand),"Dry access")
	var s:=SettlerData.new()
	s.id=w.next_id
	w.next_id+=1
	s.position=Definitions.tile_center(b.work_tiles()[0])
	w.settlers.append(s)
	expect(w.assign(s,"Work",b.id),"Assign "+kind)
	s.position=Definitions.tile_center(s.work_tile)
	s.path.clear()
	var orders:Array=Definitions.BUILDING_TYPES[kind].allowed_recipes
	expect(orders.size()==6,"All waste streams")
	for id in orders:
		expect(w.set_recipe(b,id),"Select "+id)
		var r:=Definitions.recipe_for(kind,id)
		expect(r.duration==(900 if pumped else 3600),"Rate "+id)
		expect(id not in Definitions.BUILDING_TYPES.pump.allowed_recipes,"No pump shortcut")
		var line:Dictionary=r.consumes[0]
		Inventory.add(w.stock,line.good,line.qty,line.min_grade)
		var prev:=b.batches
		b.progress=r.duration-1
		w.advance(Definitions.TICK)
		expect(b.batches==prev+1,"Complete "+id+" "+b.status)
	expect(w.get_cell(mouth).pollution_fields.get("surface_water",0)==6,"Discharge at mouth only")
	var n:=Node3D.new()
	View.build(n,b)
	var flow:Node3D=n.get_meta("mechanisms").get("Discharge")
	expect(flow!=null and not flow.visible,"Idle outlet")
	b.operation_working=true
	View.sync(n,b,.31)
	expect(flow!=null and flow.visible,"Active outlet")
	b.enabled=false
	View.sync(n,b,.31)
	expect(flow!=null and not flow.visible,"Closed outlet")
	n.free()

func check_cargo() -> void:
	expect(preload("res://scripts/good_icons.gd").installed("chassis")!=null,"Installed icon")
	for kind in ["pickup","lorry"]:
		var count:=1 if kind=="pickup" else 12
		var cart:={"vehicle_kind":kind,"cargo":{}}
		expect(Cargo.Carts.room_for(cart,"chassis")==count,"Deck limit "+kind)
		cart.cargo["chassis@2"]=count
		var vehicle:=Node3D.new()
		Cargo.update_vehicle(vehicle,cart)
		var load_root:=vehicle.get_node_or_null("Cargo")
		expect(load_root!=null and load_root.get_child_count()==count,"Vehicle models "+kind)
		for item in load_root.get_children():
			expect(item.get_meta("good","")=="chassis" and item.find_child("Cab",true,false)!=null and item.find_child("Saloon",true,false)!=null,"Paired chassis shells "+kind)
		vehicle.free()

func _init() -> void:
	check_cargo()
	for turn in 4:
		for kind in Definitions.LIQUID_VALVES: outlet(kind,turn)
	var targets:={"car":2,"pickup_truck":2,"truck":2,"military_vehicles":3,"flying_vehicles":3,"locomotive":3}
	var found:={}
	for r in Definitions.RECIPES.values():
		if r.production.is_empty() or r.produces.is_empty():continue
		var good:String=r.produces[0].good
		var frames:Array=r.consumes.filter(func(t):return t.good=="chassis")
		if good not in targets:
			for t in frames:expect(good=="chassis" and t.max_grade<3,"Reinforced reserved")
			continue
		if r.production.get("finite",false) or r.production.get("field",false):continue
		found[good]=true
		var g:int=targets[good]
		expect(frames.size()==1 and frames[0].min_grade==g and frames[0].max_grade==g and frames[0].qty==1,r.name)
		expect(not Inventory.plan({"chassis@3":1} if g==2 else {"chassis@2":1},frames).ok,"No cross-grade substitution "+r.name)
	expect(found.size()==6,"All vehicle families")
	print("Valves and chassis ",checks," checks, ",failures," failures")
	quit(int(failures>0))
