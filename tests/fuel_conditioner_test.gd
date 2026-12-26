extends SceneTree
const Bays=preload("res://scripts/gas_turbine_bays.gd")
const Row=preload("res://scripts/recipe_row.gd")
var failures:=0

func check(ok:bool,label:String) -> void:
	if not ok:
		failures+=1
		push_error(label)

func rim(part:MeshInstance3D,centre:Vector3) -> Array[Vector3]:
	var vertices:PackedVector3Array=part.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var points:Array[Vector3]=[]
	for vertex in vertices:
		var offset:Vector3=part.transform*vertex-centre
		if absf(offset.x)<.001 and absf(offset.length()-.296)<.001 and offset not in points:
			points.append(offset)
	check(points.size()==24,"Imported rim "+str(part.name))
	return points

func _init() -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	w.research.cheat_unlock_all=true
	var core:=w.place_building("gas_power_plant_g1",Vector2i(69,110),0,true)
	var worker:=SettlerData.new()
	worker.id=w.next_id
	w.next_id+=1
	worker.skills.electrical_engineering=5
	worker.position=Definitions.tile_center(core.work_tiles()[0])
	w.settlers.append(worker)
	check(w.assign(worker,"Work",core.id),"Operator")
	worker.path.clear()
	worker.position=Definitions.tile_center(worker.work_tile)
	w.stock={"methane":60,"fuel_gas@2":40}
	w._production_tick(core)
	check(core.progress==0 and w.stock.methane==60,"Base plant methane only")
	var site:=Bays.layout(core,"WS")
	var device:=w.place_building(Definitions.CONDITIONER,site.tile,site.rotation,true)
	var other:=Bays.layout(core,"ES")
	check(not w.placement_error(Definitions.CONDITIONER,other.tile,other.rotation,-1,true).is_empty(),"One conditioner")
	var model:=Node3D.new()
	preload("res://scripts/craft_works_view.gd").build(model,device)
	check(model.find_child("Port_service_0",true,false)!=null and model.find_child("Blockshaft*",true,false)==null,"Service apron")
	var shell:MeshInstance3D=model.find_child("FuelShell1",true,false)
	var second:MeshInstance3D=model.find_child("FuelShell2",true,false)
	var idle=shell.material_override
	var roof=model.find_child("Uppercourses1",true,false).material_override
	for port in w.Industry.ports(device):
		var marker=model.find_child("Port_"+port.id,true,false)
		var position:Vector3=device.world_position()+preload("res://scripts/asset_contract.gd").rotate_position(marker.position,device.quarter_turns)
		check(position.distance_to(port.position)<.001,"Front coupling "+port.id)
	var host:Node3D=load(Definitions.BUILDING_TYPES[core.kind].asset).instantiate()
	var max_error:=0.
	for key in Bays.BAYS:
		var station=host.find_child("Transferstation"+("west" if key[0]=="W" else "east")+("north" if key[1]=="N" else "south"),true,false)
		var layout:=Bays.layout(core,key)
		var origin:Vector3=core.world_position()+Vector3(-40 if key[0]=="W" else 40,0,-30 if key[1]=="N" else 30)
		for i in 5:
			var marker=model.find_child("Port_service_"+str(i),true,false)
			var point:Vector3=origin+preload("res://scripts/asset_contract.gd").rotate_position(marker.position,layout.rotation)
			var target:=core.world_position()+Vector3(-20 if key[0]=="W" else 20,1.52,(-30 if key[1]=="N" else 30)+(i-2)*1.057*(1 if key[0]=="W" else -1))
			check(point.distance_to(target)<.001,"Bay %s coupling %d"%[key,i])
			var fixed:=rim(station,target-core.world_position())
			for vertex in rim(model.find_child("Servicemanifold",true,false),marker.position):
				var rotated:=preload("res://scripts/asset_contract.gd").rotate_position(vertex,layout.rotation)
				var error:=INF
				for v in fixed: error=minf(error,v.distance_to(rotated))
				max_error=maxf(max_error,error)
	host.free()
	print("Worst imported flange error in mm ",max_error*1000.)
	check(max_error<.001,"Mating rims after Godot import")
	var row:=Row.new()
	row.refresh(w,core)
	check(row.all_inputs_ready and row.terms.size()==2,"Blend preview")
	var sim:=SimulationSession.new(w)
	sim.publish()
	row.refresh(sim.snapshot,sim.snapshot.get_building(core.id))
	check(row.all_inputs_ready,"Snapshot preview")
	check(sim.submit("power_fuel",{"building":core.id,"token":"fuel_gas@2","enabled":false}).ok,"Disable a grade")
	w._production_tick(core)
	check(core.progress==0 and w.stock.methane==60,"Disabled grades protected")
	sim.submit("power_fuel",{"building":core.id,"token":"fuel_gas@2","enabled":true})
	w._production_tick(core)
	check(core.stats.electrical_kw==4800 and w.stock.methane==0 and w.stock["fuel_gas@2"]==0,"60 methane + 40 G2 gas")
	var view=preload("res://scripts/craft_works_view.gd")
	var loads=preload("res://scripts/goods_loads.gd")
	view.sync(model,device,.2)
	check(shell.material_override==loads.tank_paint("methane") and second.material_override==loads.tank_paint("fuel_gas"),"Same materials as freight tanks")
	check(roof==model.find_child("Uppercourses1",true,false).material_override,"Upper tank finish preserved")
	check(device.stats.filter_left==960,"Filter used for alternatives only")
	row.refresh(w,core)
	check(row.all_inputs_ready and row.terms.size()==2,"Prepaid blend")
	row.free()
	var path:="/private/tmp/rebirth-blend.json"
	check(w.save_to(path)==OK,"Save")
	var restored:=WorldState.load_from(path)
	restored.advance(Definitions.TICK)
	check(restored.get_building(core.id).stats.electrical_kw==4800 and restored.get_building(device.id).stats.filter_left==960,"No second charge")
	for i in 59: w._production_tick(core)
	check(is_equal_approx(core.stats.generated_mwh,4.8),"Blended hourly energy")
	w.stock={"methane":99,"diesel":100,"naphtha":100,"heavy_oil_fraction":100,"medium_oil_fraction":100,"kerosene":100,"coal_gas":0}
	w._production_tick(core)
	view.sync(model,device,.2)
	check(shell.material_override==idle and second.material_override==idle,"Idle tanks grey")
	check(w.stock.methane==99 and not core.stats.power_running,"No partial payment or unsuitable grades")
	for token in Bays.PENALTY:
		w.stock={token:100}
		var selected:=Bays.plan(w,core,core,100)
		check(selected.ok and Bays.penalty(selected.items)==Bays.PENALTY[token],"Exact grade "+Bays.fuel_name(token))
	for token in ["hydrogen","fuel_gas@3","fuel_gas","fuel_gas@2"]:
		w.stock={token:100}
		for i in 60: w._production_tick(core)
		check(core.stats.electrical_kw==(5000 if token in ["hydrogen","fuel_gas@3"] else 4500),"Pure "+token)
	device.stats.filter_left=190
	w.stock={"light_oil":100}
	w._production_tick(core)
	check(w.stock.light_oil==100 and device.stats.filter_left==190,"Insufficient media")
	w.stock["filter_media@2"]=1
	for i in 60: w._production_tick(core)
	check(core.stats.electrical_kw==3500 and device.stats.filter_left==990 and w.stock["filter_media@2"]==0,"Light oil doubles wear")
	var turbine:=w.place_building(Definitions.TURBINE_BLOCK,other.tile,other.rotation,true)
	w.stock={"methane":100,"light_oil":50}
	w._production_tick(core)
	check(core.stats.electrical_kw==6750 and turbine.stats.electrical_kw==2250,"One site-wide derating")
	for token in Bays.PENALTY:
		var good:=Bays.Inventory.good(token)
		device.stats.fuel_blend={token:100}
		view.sync(model,device,.1)
		check(loads.TANK_COLOURS.has(good) and shell.material_override==loads.tank_paint(good) and second.material_override==shell.material_override,"Single fuel "+token)
	device.stats.fuel_blend={"methane":38,"fuel_gas":25,"fuel_gas@2":20,"light_oil":17}
	view.sync(model,device,0)
	check(shell.material_override==loads.tank_paint("fuel_gas") and second.material_override==loads.tank_paint("methane"),"Combine grades before ranking")
	model.free()
	print("Fuel conditioning · failures ",failures)
	quit(int(failures>0))
