extends SceneTree
const Factory=preload("res://scripts/boiler_factory.gd")
const Modules=preload("res://scripts/industrial_modules.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	expect(Definitions.GOODS.has("steam") and Definitions.GOODS.steam.unit=="kg","Steam is a canonical mass good")
	expect(Definitions.grade_name("steam",1)=="Process Steam","Steam grade authored")
	expect(preload("res://scripts/good_icons.gd").icon("steam")!=null,"Steam icon")
	for method in ["settler","cart","conveyor"]: expect(not Definitions.can_transport("steam",method),"No hauling steam: "+method)
	expect(Definitions.can_transport("steam","pipe") and Definitions.can_transport("steam","building_connection"),"Steam connection transport")
	var model:=Factory.create(); var data:=BuildingData.new(); data.kind="boiler"
	for marker_name in ["Entry_dial_large","Entry_dial_small"]:
		var dial:Node3D=model.find_child(marker_name,true,false)
		expect(dial!=null and dial.position.x < -1.7 and dial.position.y>2.0,"Dial above fire door on west entry face")
	for port in Modules.ports(data):
		if port.id=="steam_out": expect(port.direction==Vector2i.LEFT and port.cell==Vector2i.ZERO,"Steam exits west entry face, separate from fuel")
	expect(Modules.is_connectable(data) and not Modules.is_module(data),"Boiler has ports and retains standard production")
	for turn in range(4):
		data.quarter_turns=turn; model.rotation.y=-turn*PI*.5
		var ports:=Modules.ports(data)
		expect(ports.size()==4,"Exactly four gameplay ports")
		for port in ports:
			var marker:Node3D=model.find_child("Port_"+port.id,true,false)
			expect(marker!=null,"Physical connector anchor "+port.id)
			var pos:Vector3=model.transform*marker.position
			var expected:Vector3=Definitions.tile_center(port.cell)-data.world_position()+Vector3(port.direction.x,0,port.direction.y)
			expect(Vector2(pos.x,pos.z).distance_to(Vector2(expected.x,expected.z))<.002,"Port rotates with its mesh")
			expect(port.cell+port.direction not in data.work_tiles(),"Ports don't consume worker stands")
			var peer:Dictionary=port.duplicate(); peer.cell=port.cell+port.direction; peer.direction=-port.direction; peer.kind="out" if port.kind=="in" else "in"; peer.owner_kind="test"
			expect(Modules.ports_match(port,peer),"Correctly typed counterpart matches")
			peer.transport="gas" if port.transport=="steam" else "steam"
			expect(not Modules.ports_match(port,peer),"Wrong utility cannot match")
		expect(data.work_tiles().size()==2,"Two worker slots survive rotation")
	model.free()
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	var b:=w.place_building("boiler",Vector2i(20,20),0,true)
	if b==null: push_error("Place boiler"); quit(1); return
	var worker:=SettlerData.new(); worker.id=w.next_id; w.next_id+=1; worker.health=6; w.settlers.append(worker)
	worker.position=Definitions.tile_center(b.work_tiles()[0]); expect(w.assign(worker,"Work",b.id),"Staff boiler")
	worker.path.clear(); worker.position=Definitions.tile_center(worker.work_tile)
	w.stock.water=30; w.stock.coal=10; w.stock.wood=10; w.stock.hot_water=0
	b.inventory_buffers.steam=null
	expect(w.set_recipe(b,"boiler_steam"),"Select steam recipe")
	for i in range(480): w._production_tick(b)
	expect(b.batches==1 and w.Inventory.quantity(b.inventory_buffers,"steam")==2,"Steam produced into local buffer")
	expect(w.stock.water==28 and w.stock.coal==9 and w.stock.steam==0 and w.stock.hot_water==0,"No duplicate product or stockpiled steam")
	var report:=preload("res://scripts/goods_accounting.gd").report(w)
	expect(report.steam.quantity==2 and report.steam.produced==2,"Resource ledger includes boiler buffer and production")
	for i in range(1440): w._production_tick(b)
	expect(w.Inventory.quantity(b.inventory_buffers,"steam")==8,"Finite steam buffer")
	var inputs:Dictionary=w.stock.duplicate(); var before:=b.progress
	for i in range(480): w._production_tick(b)
	expect(w.stock==inputs and b.progress==before and b.status.contains("Steam buffer full"),"Full buffer neither consumes nor progresses")
	expect(w.set_recipe(b,"boiler_wood"),"Switch to hot water with wood")
	for i in range(480): w._production_tick(b)
	expect(w.stock.hot_water==0 and b.inventory_buffers.hot_water==2 and w.stock.wood==8 and w.Inventory.quantity(b.inventory_buffers,"steam")==8,"Independent selectable hot-water output")
	for route in ["settler","barrel","lorry","cart","building_connection","pickup","conveyor"]:
		expect(not Definitions.can_transport("hot_water",route),"No hot water by "+route)
		var cart:={"vehicle_kind":route,"cargo":{}}
		expect(w.Carts.load_cargo(cart,"hot_water",1)==0,"Cannot load hot water on "+route)
	expect(Definitions.can_transport("hot_water","pipe"),"Hot water pipe only")
	var pipe:=w.place_building("hot_water_pipe",Vector2i(21,19),1,true)
	var elbow:=w.place_building("hot_water_pipe_elbow",Vector2i(21,18),3,true)
	if pipe==null or elbow==null: push_error("Place hot water pipes"); quit(1); return
	w.industry.tick(w)
	expect(b.inventory_buffers.hot_water==0 and elbow.inventory_buffers.get("hot_water")==2,"Hot water reaches far elbow")
	w.industry.tick(w)
	expect(preload("res://scripts/goods_accounting.gd").report(w).hot_water.quantity==2,"Pipe conserves volume")
	b.inventory_buffers.steam=0
	expect(w.set_recipe(b,"boiler_steam_wood"),"Steam with wood selectable")
	for i in range(480): w._production_tick(b)
	expect(w.Inventory.quantity(b.inventory_buffers,"steam")==2 and w.stock.wood==6,"Wood steam recipe works")
	b.inventory_buffers.hot_water=8
	expect(w.set_recipe(b,"boiler"),"Select hot water")
	inputs=w.stock.duplicate()
	for i in range(480): w._production_tick(b)
	expect(w.stock==inputs and b.status.contains("Hot water buffer full"),"No wasted fuel at capacity")
	w.industry.tick(w)
	expect(pipe.inventory_buffers.get("hot_water")==2 and b.inventory_buffers.hot_water==6,"Second segment fills without overflow")
	w.set_recipe(b,"boiler_steam_wood")
	var path:="/private/tmp/rebirth-steam-boiler-save.json"
	expect(w.save_to(path)==OK,"Save steam boiler")
	var restored:=WorldState.load_from(path)
	expect(restored!=null and restored.get_building(pipe.id).inventory_buffers.get("hot_water")==2 and restored.get_building(b.id).inventory_buffers.get("hot_water")==6,"Hot water stays in the line and boiler on reload")
	expect(restored!=null and restored.get_building(b.id).current_recipe=="boiler_steam_wood" and restored.Inventory.quantity(restored.get_building(b.id).inventory_buffers,"steam")==2,"Steam recipe and local buffer persist")
	print("STEAM_BOILER_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
