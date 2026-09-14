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
	expect(people.all(func(s): return s.job=="Idle"),"Builders released; no phantom production jobs")
	var inventory:Dictionary=w.stock.duplicate(true)
	w.industry.tick(w)
	expect(b.status.contains("Processing not configured"),"Honest prototype status")
	expect(w.stock==inventory and b.batches==0 and b.progress==0,"No invented conversions")
	b.stats={}; b.inventory_buffers={}; w.industry.tick(w)
	expect(b.status.contains("Processing not configured"),"Empty stats/buffers safe")
	b.enabled=false; w.industry.tick(w)
	expect(b.status=="Unavailable","Disabled retort remains unavailable")
	b.enabled=true
	var path:="/private/tmp/rebirth-retort-integration.json"
	expect(w.save_to(path)==OK,"Retort saves")
	var loaded:=WorldState.load_from(path)
	expect(loaded!=null and loaded.get_building(b.id).kind=="retort","Retort loads")
	if loaded!=null:
		loaded.industry.tick(loaded)
		expect(loaded.get_building(b.id).status.contains("Processing not configured"),"Loaded retort status")
	print("RETORT_INTEGRATION_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
