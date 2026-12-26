extends SceneTree
const Bays=preload("res://scripts/gas_turbine_bays.gd")
const View=preload("res://scripts/craft_works_view.gd")
const Contract=preload("res://scripts/asset_contract.gd")
const Block=Definitions.TURBINE_BLOCK
var failures:=0

func expect(ok:bool,msg:String) -> void:
	if not ok:
		failures+=1
		push_error(msg)

class MockView extends WorldView:
	func refresh_buildings() -> void: pass

class Inspector extends "res://scripts/main.gd":
	func _select(kind:String,id:int) -> void:
		selected_id=id
		selected_kind=kind
	func message(text:String) -> void:
		push_error(text)

func paid_site() -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	w.research.cheat_unlock_all=true
	var core:=w.place_building("gas_power_plant_g1",Vector2i(69,110),0,true)
	var site:=Bays.layout(core,"ES")
	w.stock=w.Construction.cost(Block)
	var ui:=Inspector.new()
	ui.inspector=VBoxContainer.new()
	ui.view=MockView.new()
	ui.simulation=SimulationSession.new(w)
	ui.simulation.publish()
	Bays.panel(ui,ui.state.get_building(core.id))
	var buttons:=ui.inspector.find_children("*","Button",false,false)
	expect(buttons.size()==20,"Five choices per bay")
	if buttons.size()==20: buttons[0].pressed.emit()
	var b:=w.get_building(ui.selected_id)
	ui.inspector.free()
	ui.view.operations.free()
	ui.view.free()
	ui.camera_controller.camera.free()
	ui.camera_controller.free()
	ui.free()
	if b==null or b.kind!=Block:
		expect(false,"Inspector places block")
		return
	expect(b.under_construction and b.tile==site.tile and w.stock.steel==0,"Paid front-right site")
	for stand in b.work_tiles():
		var worker:=SettlerData.new()
		worker.id=w.next_id
		w.next_id+=1
		worker.position=Definitions.tile_center(stand)
		w.settlers.append(worker)
		expect(w.assign(worker,"Work",b.id),"Assign construction crew")
		worker.path.clear()
		worker.position=Definitions.tile_center(worker.work_tile)
	b.construction_progress=w.Construction.duration(Block)-1
	w._production_tick(b)
	expect(not b.under_construction and b.worker_capacity()==0,"Core crew takes over")

func _init() -> void:
	paid_site()
	for turn in 4:
		check_site(turn)
	print("Gas turbine bays · failures ",failures)
	quit(int(failures>0))

func check_site(turn:int) -> void:
	var world:=WorldState.new()
	world.needs_enabled=false
	world.research.cheat_unlock_all=true
	var grade:=1+turn%2
	var kind:String=Definitions.GAS_POWER_PLANTS[grade-1]
	var base:=5000.*grade
	var tile:=Vector2i(49,110)+(Vector2i(20,0) if turn%2==0 else Vector2i(0,20))
	expect(not world.placement_error(Block,tile,turn,-1,true).is_empty(),"Reject freestanding pair")
	var plant:=world.place_building(kind,tile,turn,true)
	if not plant:
		expect(false,world.placement_error(kind,tile,turn,-1,true))
		return
	var output:Dictionary=world.Industry.ports(plant).filter(func(p): return p.id=="electricity_out")[0]
	expect(output.position.is_equal_approx(plant.world_position()+Contract.rotate_position(Vector3(-3,20.5,-60),turn)),"Overhead connector")
	var worker:=SettlerData.new()
	worker.id=world.next_id
	world.next_id+=1
	worker.skills.electrical_engineering=5
	worker.position=Definitions.tile_center(plant.work_tiles()[0])
	world.settlers.append(worker)
	expect(world.assign(worker,"Work",plant.id),"Operator")
	worker.path.clear()
	worker.position=Definitions.tile_center(worker.work_tile)
	world.stock={"methane":100*grade}
	world._production_tick(plant)
	for key in Bays.BAYS:
		var site:=Bays.layout(plant,key)
		var b:=world.place_building(Block,site.tile,site.rotation,true)
		if not b:
			expect(false,key+" "+world.placement_error(Block,site.tile,site.rotation,-1,true))
			return
		expect(b.stats.power_core==plant.id and b.stats.bay==key,"Correct ownership")
		expect(not world.placement_error(Block,site.tile,site.rotation,-1,true).is_empty(),"Bay occupied")
		var node:=Node3D.new()
		View.build(node,b)
		var branch=node.find_child("Return"+key,true,false)
		expect(branch!=null and node.find_children("Return*","MeshInstance3D",true,false).size()==1,"Only selected return "+key)
		if branch:
			var pos:Vector3=b.world_position()+Contract.rotate_position(branch.get_parent().position,b.quarter_turns)
			expect(pos.distance_to(plant.world_position())<.001,"Return route anchor")
		for i in 5:
			var marker=node.find_child("Port_service_"+str(i),true,false)
			if marker==null:
				expect(false,"Missing service marker")
				continue
			var actual:Vector3=b.world_position()+Contract.rotate_position(marker.position,b.quarter_turns)
			var west:bool=key.begins_with("W")
			var local:=Vector3(-20 if west else 20,1.52,(-30 if key.ends_with("N") else 30)+(i-2)*1.057*(1 if west else -1))
			expect(actual.distance_to(plant.world_position()+Contract.rotate_position(local,turn))<.001,"Service "+key)
		world._production_tick(plant)
		expect(not b.operation_working,"No added generation without fuel")
		world.stock.methane=50*grade
		world._production_tick(plant)
		expect(b.operation_working and world.stock.methane==0,"Fuel acquired")
		var count:=Bays.blocks(world,plant).size()
		expect(plant.stats.electrical_kw==base*(1+.5*count),"Rated output")
		var shafts:Dictionary=node.get_meta("mechanisms")
		View.sync(node,b,.2)
		expect(shafts.size()==2,"Only the two shafts animate")
		for shaft in shafts.values():
			expect(shaft.name.begins_with("Blockshaft") and absf(shaft.rotation.z)>.01,"Turning shafts")
		if branch:
			expect(branch.visible and branch.rotation.is_zero_approx(),"Fixed exhaust duct "+key)
		node.free()
	var bank:=Bays.blocks(world,plant)
	expect(bank.size()==4,"Four occupied bays")
	bank.ES.enabled=false
	bank.EN.under_construction=true
	world._production_tick(plant)
	expect(plant.stats.electrical_kw==2*base and not bank.ES.operation_working and not bank.EN.operation_working,"Only operating blocks")
	bank.ES.enabled=true
	bank.EN.under_construction=false
	plant.enabled=false
	world._production_tick(plant)
	expect(plant.stats.electrical_kw==0 and not bank.WN.operation_working,"Core pause")
	plant.enabled=true
	var file:="/private/tmp/rebirth-turbines-%d.json"%turn
	expect(world.save_to(file)==OK,"Save")
	var restored:=WorldState.load_from(file)
	if restored:
		var loaded:=restored.get_building(plant.id)
		restored.advance(Definitions.TICK)
		expect(loaded.stats.electrical_kw==base*3 and Bays.blocks(restored,loaded).size()==4,"Reload linked plant")
	else: expect(false,"Load")
