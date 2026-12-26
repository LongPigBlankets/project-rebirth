extends SceneTree
const Factory=preload("res://scripts/retort_factory.gd")
const Menu=preload("res://scripts/build_catalog.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	expect("retort" in Menu.grouped_buildings().production,"Retort in Production menu")
	var w:=WorldState.new(); w.needs_enabled=false; w.stock.brick=100; w.stock.copper_plates=100
	expect(w.placement_error("retort",Vector2i(40,30),0).contains("Research"),"Research gate")
	w.research.cheat_unlock_all=true
	for rotation in range(4):
		var b:=w.place_building("retort",Vector2i(40+rotation*8,30),rotation,true)
		expect(b!=null,"Place rotated retort "+str(rotation)); if b==null: continue
		var model:=Factory.create(); model.rotation.y=-rotation*PI*.5
		var port:Dictionary=w.Industry.ports(b)[0]
		var anchor:Node3D=model.find_child("Port_gas_out",true,false)
		var actual:Vector3=model.transform*anchor.position
		var expected:Vector3=Definitions.tile_center(port.cell)-b.world_position()+Vector3(port.direction.x,.45,port.direction.y)
		expect(actual.distance_to(expected)<.002,"Gas port aligns at 45cm, rotation "+str(rotation))
		expect(b.footprint()==(Vector2i(4,3) if rotation%2==0 else Vector2i(3,4)),"Footprint rotates")
		model.free()
	var b:=w.place_building("retort",Vector2i(40,42),0)
	expect(b!=null and b.under_construction and w.stock.copper_plates==90 and w.stock.brick==100,"Paid construction site costs 10 Copper Plates and no bricks")
	if b==null: quit(1); return
	var people:Array=[]
	for i in range(2):
		var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; w.settlers.append(s)
		s.position=Definitions.tile_center(Vector2i(38,40+i))
		expect(w.assign(s,"Work",b.id),"Assign builder")
		s.path.clear(); s.position=Definitions.tile_center(s.work_tile); people.append(s)
		if i==0:
			w.Construction.tick(w,b,3600)
			expect(b.construction_progress==0,"One builder cannot construct")
	w.Construction.tick(w,b,48*3600)
	expect(not b.under_construction,"Two builders complete 48h construction")
	expect(people.all(func(s): return s.workplace_id==b.id),"Builders remain as operators")
	for person in people: w.assign(person,"Idle")
	var inventory:Dictionary=w.stock.duplicate(true)
	w.advance(Definitions.TICK)
	expect(b.status.contains("Waiting for workers"),"Unstaffed retort")
	expect(w.stock==inventory and b.batches==0 and b.progress==0,"No invented conversions")
	b.stats={}; b.inventory_buffers={}; w.advance(Definitions.TICK)
	expect(b.status.contains("Waiting for workers"),"Empty stats/buffers safe")
	b.enabled=false; w.advance(Definitions.TICK)
	expect(b.status=="Unavailable","Disabled retort remains unavailable")
	b.enabled=true
	var path:="/private/tmp/rebirth-retort-integration.json"
	expect(w.save_to(path)==OK,"Retort saves")
	var loaded:=WorldState.load_from(path)
	expect(loaded!=null and loaded.get_building(b.id).kind=="retort","Retort loads")
	if loaded!=null:
		loaded.advance(Definitions.TICK)
		expect(loaded.get_building(b.id).status.contains("Waiting for workers"),"Loaded retort status")
	for kind in ["brick_retort","alloy_retort"]:
		expect(kind in Menu.grouped_buildings().production,kind+" in Production menu")
		var locked:=WorldState.new(); locked.needs_enabled=false
		for good in Definitions.BUILDING_TYPES[kind].construction_cost: locked.stock[good]=100
		expect(locked.placement_error(kind,Vector2i(40,30),0).contains("Research"),kind+" research gate")
		var world:=WorldState.new(); world.needs_enabled=false; world.research.cheat_unlock_all=true
		for rotation in range(4):
			var r:=world.place_building(kind,Vector2i(40+rotation*8,30),rotation,true)
			expect(r!=null,"Place rotated %s %d"%[kind,rotation]); if r==null: continue
			var model:=Factory.create(kind); model.rotation.y=-rotation*PI*.5
			expect(model.name==kind.to_pascal_case(),kind+" model named")
			var port:Dictionary=world.Industry.ports(r)[0]
			var anchor:Node3D=model.find_child("Port_gas_out",true,false)
			var expected:Vector3=Definitions.tile_center(port.cell)-r.world_position()+Vector3(port.direction.x,.45,port.direction.y)
			expect(anchor!=null and (model.transform*anchor.position).distance_to(expected)<.002,"%s gas port aligns at 45cm, rotation %d"%[kind,rotation])
			model.free()
		var rung:=world.place_building(kind,Vector2i(40,40),0,true)
		var condenser:=world.place_building("condenser",Vector2i(44,40),0,true)
		expect(rung!=null and condenser!=null,kind+" and condenser placed")
		if rung==null or condenser==null: continue
		var stock:Dictionary=world.stock.duplicate(true)
		world.advance(Definitions.TICK)
		expect(world.industry.connected(world,rung,"gas_out")==condenser,kind+" gas joins condenser")
		expect(rung.status.contains("Waiting for workers"),kind+" waits for staff")
		expect(world.stock==stock and rung.batches==0,kind+" invents no conversions")
		var save:="/private/tmp/rebirth-%s-integration.json"%kind
		expect(world.save_to(save)==OK,kind+" saves")
		var reloaded:=WorldState.load_from(save)
		expect(reloaded!=null and reloaded.get_building(rung.id).kind==kind,kind+" loads")
	print("RETORT_INTEGRATION_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
