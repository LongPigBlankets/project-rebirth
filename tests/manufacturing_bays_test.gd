extends SceneTree
const Bays=preload("res://scripts/manufacturing_bays.gd")
const View=preload("res://scripts/craft_works_view.gd")
const Contract=preload("res://scripts/asset_contract.gd")
const JOB="order_moving_parts_1_a667cf9006bf"
const OTHER="order_moving_parts_1_91b20375c075"
var failures:=0

func check(ok:bool,msg:String) -> void:
	if not ok:
		push_error(msg)
		failures+=1

func _init() -> void: run.call_deferred()

func local_marker(model:Node3D,key:String) -> Vector3:
	var marker:Node3D=model.find_child(key,true,false)
	return marker.get_parent().transform*marker.position

func check_display_goods(model:Node3D,kind:String) -> void:
	if kind==Definitions.POWER_ELECTRICS:
		var skid:MeshInstance3D=model.find_child("Transformeronshippingskid",true,false)
		check(skid!=null and absf(skid.get_aabb().size.z-4.54)<.002,"Transformer spans both tracks")
		return
	if kind==Definitions.ROBOTICS_AUTOMATION:
		var arms:=model.find_children("Arm*Wrist","MeshInstance3D",true,false)
		check(arms.size()==18 and arms.front().mesh==arms.back().mesh,"18 linked robot wrists")
		check(model.find_child("Unit15closingjib",true,false)!=null,"Folding picker")
		return
	var goods:=["moving_parts","vessel"]
	if kind==Definitions.ELECTRONICS_ASSEMBLY: goods=["integrated_electronics","personal_electronics","printed_circuit_board"]
	if kind==Definitions.FORMING_DRAWING: goods=["wire","flexible_alloy"]
	if kind==Definitions.MECHANICAL_ASSEMBLY: goods.append_array(["motor","engine","transformer","wire","flexible_alloy"])
	for good in goods:
		var copies:=model.find_children("Goods_"+good+"_*","MeshInstance3D",true,false)
		check(not copies.is_empty(),"Missing display good "+good)
		if copies.is_empty(): continue
		var mesh:ArrayMesh=copies[0].mesh
		check(mesh!=null and (mesh.surface_get_format(0)&Mesh.ARRAY_FORMAT_COLOR)!=0,"Baked colour "+good)
		for copy in copies:
			check(copy.mesh==mesh,"Shared geometry "+good)
		if kind==Definitions.FORMING_DRAWING: check(copies.size()==18,"Covered shelf "+good)
		if kind==Definitions.MECHANICAL_ASSEMBLY and good in ["moving_parts","wire","flexible_alloy"]:
			var rack:=copies.filter(func(item):return absf(item.position.z)>24.)
			check(rack.size()==6,"Both front shelves stocked with "+good)

func run() -> void:
	var kinds:Array=Definitions.BUILDING_TYPES[Definitions.MACHINING].allowed_recipes
	check(kinds.size()==156 and kinds.filter(func(id):return Bays.matches(Definitions.RECIPES[id],Definitions.MACHINING)).size()==55,"Recipe coverage")
	check(Definitions.BUILDING_TYPES[Definitions.MECHANICAL_ASSEMBLY].allowed_recipes==kinds,"Assembly catalogue")
	check(Definitions.BUILDING_TYPES[Definitions.FORMING_DRAWING].allowed_recipes==kinds,"Forming catalogue")
	check(kinds.filter(func(id):return Bays.matches(Definitions.RECIPES[id],Definitions.FORMING_DRAWING)).size()==31,"Drawing and press bonus")
	check(kinds.filter(func(id):return Bays.matches(Definitions.RECIPES[id],Definitions.MECHANICAL_ASSEMBLY)).size()==31,"Assembly bonus")
	check(Definitions.BUILDING_TYPES[Definitions.POWER_ELECTRICS].allowed_recipes==kinds,"Power Electrics catalogue")
	check(kinds.filter(func(id):return Bays.matches(Definitions.RECIPES[id],Definitions.POWER_ELECTRICS)).size()==20,"Power Electrics bonus")
	for site in Definitions.MANUFACTURING_SITES:
		check(Definitions.BUILDING_TYPES[site].allowed_recipes==kinds,"Full manufacturing catalogue at "+site)
	var audit:={}
	for id in kinds:
		var recipe:Dictionary=Definitions.RECIPES[id]
		var specialists:=Definitions.FACTORY_ATTACHMENTS.filter(func(k):return Bays.matches(recipe,k))
		check(specialists.size()==1,"Specialists for "+id)
		audit[id]=specialists
	check(kinds.filter(func(id):return Definitions.ELECTRONICS_ASSEMBLY in audit[id]).size()==9,"Electronics bonus")
	check(Definitions.BUILDING_TYPES[Definitions.ROBOTICS_AUTOMATION].tech_level==6,"TL6 robotics")
	check(kinds.filter(func(id):return Definitions.ROBOTICS_AUTOMATION in audit[id]).size()==10,"Robotics bonus")
	for id in Definitions.RECIPES:
		var r:Dictionary=Definitions.RECIPES[id]
		if r.product_family in ["industrial_robots","medical_robots","agri_forestry_robots","medical_imaging_equipment"]:
			if r.building_type.begins_with("assembly_"):
				check(audit.get(id,[])==[Definitions.ROBOTICS_AUTOMATION],"Robotics order "+id)
			else:
				check(id not in audit,"Keep repair separate "+id)
	if "--audit" in OS.get_cmdline_user_args():
		for grade in [1,2]:
			for workshop in Definitions.FACTORY_ATTACHMENTS:
				check_rates(grade,workshop,audit)
		if failures==0: print("BONUS_AUDIT ",JSON.stringify(audit))
	var core:=BuildingData.new()
	core.kind=Definitions.MANUFACTURING_CORES[0]
	var host:=Node3D.new()
	View.build(host,core)
	for kind in Definitions.FACTORY_ATTACHMENTS:
		for key in Bays.Bays.BAYS:
			var part:=BuildingData.new()
			part.kind=kind
			part.stats.bay=key
			var model:=Node3D.new()
			root.add_child(model)
			View.build(model,part)
			check_display_goods(model,kind)
			var window:MeshInstance3D=model.find_child("WindowPane",true,false)
			check(window.material_override.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA and window.material_override.albedo_color.a<.25,"Transparent workshop")
			var edge:="west" if key[0]=="W" else "east"
			var end:="north" if key[1]=="N" else "south"
			var socket:Node3D=host.find_child("Station_"+edge+"_"+end,true,false)
			var port:=local_marker(model,"Port_transfer")
			var wing:=local_marker(model,"Wing_outer")
			var hall:=local_marker(model,"Wing_end")
			for turn in 4:
				core.quarter_turns=turn
				var site:=Bays.layout(core,key)
				part.tile=site.tile
				part.quarter_turns=site.rotation
				var point:=part.world_position()+Contract.rotate_position(port,part.quarter_turns)
				var target:=core.world_position()+Contract.rotate_position(socket.position,turn)
				check(point.distance_to(target)<.001,"Transfer "+key+" rotation "+str(turn))
				var side:=Contract.rotate_position(part.world_position()-core.world_position()+Contract.rotate_position(wing,part.quarter_turns),4-turn)
				var cap:=Contract.rotate_position(part.world_position()-core.world_position()+Contract.rotate_position(hall,part.quarter_turns),4-turn)
				check(side.x*(-1 if edge=="west" else 1)>50 and cap.z*(-1 if end=="north" else 1)>50,"Outside L "+key+" rotation "+str(turn))
			part.operation_working=true
			View.sync(model,part,2.63)
			var moving:Dictionary=model.get_meta("mechanisms")
			if kind==Definitions.MACHINING:
				check(moving.size()==7 and absf(moving.Vesselturningshell.rotation.z)>.01,"Active equipment")
			elif kind==Definitions.POWER_ELECTRICS:
				check(absf(moving.Coppermandrel1.rotation.y)>.01,"Winding")
				var skid:Node3D=moving.Transformeronshippingskid
				var paused:=skid.position.x
				part.operation_working=false
				View.sync(model,part,1.)
				check(skid.position.x==paused,"Pause skid")
				part.operation_working=true
				View.sync(model,part,2.5)
				check(absf(skid.position.x-21.98)<.001,"Skid reaches receiver")
				View.sync(model,part,1.)
				check(absf(skid.position.x-7.3)<.001,"Next transformer")
			elif kind==Definitions.ROBOTICS_AUTOMATION:
				var car:Node3D=model.find_child("Unit15chassis",true,false)
				var arm:Node3D=model.find_child("Arm01Forearm",true,false)
				var pose:=arm.transform
				check(car.position.x>20.,"Rover reaches the core")
				part.operation_working=false
				View.sync(model,part,1.)
				check(arm.transform==pose and is_equal_approx(moving.transfer.current_animation_position,2.63),"Robot line pauses")
				part.operation_working=true
				View.sync(model,part,1.)
				check(not arm.transform.is_equal_approx(pose),"Active robot motion")
				View.sync(model,part,moving.transfer.current_animation_length-3.6)
				check(car.position.x<14. and car.scale.x>.9,"Next dispatch at turntable")
			elif kind==Definitions.ELECTRONICS_ASSEMBLY:
				var rear:Node3D=model.find_child("TrayRear1",true,false)
				var front:Node3D=model.find_child("TrayFront1",true,false)
				check(rear.position.x>21. and rear.scale.x>.99,"Rear tray crosses the seam")
				part.operation_working=false
				View.sync(model,part,1.)
				check(is_equal_approx(moving.transfer.current_animation_position,2.63),"Pause electronics")
				part.operation_working=true
				View.sync(model,part,2.5)
				check(front.position.x>21. and front.scale.x>.99,"Front tray crosses the seam")
			elif kind==Definitions.FORMING_DRAWING:
				var tray:Node3D=model.find_child("Carrier1",true,false)
				var shaft:Node3D=model.find_child("Shop01Finishedshaft",true,false)
				check(moving.transfer.current_animation_position>2.6,"Active discharge")
				check(absf(moving.Millroller0.rotation.x)>.01,"Active mill")
				part.operation_working=false
				View.sync(model,part,2.)
				check(is_equal_approx(moving.transfer.current_animation_position,2.63),"Pause on idle")
				part.operation_working=true
				View.sync(model,part,4.)
				check(tray.position.x>20. and absf(shaft.position.x-tray.position.x)<.001,"Loaded carrier reaches core")
				View.sync(model,part,2.)
				check(tray.position.x<9.,"Start next batch")
			else:
				check(absf(moving.Indexingtable.rotation.y)>.01,"Active rotary table")
			model.free()
	host.free()
	paid_build(Definitions.MACHINING)
	paid_build(Definitions.ELECTRONICS_ASSEMBLY)
	paid_build(Definitions.ROBOTICS_AUTOMATION)
	for grade in [1,2]:
		production(grade)
		assembly_jobs(grade,Definitions.ELECTRONICS_ASSEMBLY,["order_integrated_electronics_2_17aec2409ce7","order_personal_electronics_1_5aed3c32b407"])
		assembly_jobs(grade,Definitions.ROBOTICS_AUTOMATION,["order_medical_robots_2_d9b4bfccd309","order_medical_imaging_equipment_3_8a9a1182dd44"])
	print("Manufacturing bays · 96 orientations · failures ",failures)
	quit(int(failures>0))

func paid_build(kind:String) -> void:
	var w:=WorldState.new()
	w.research.cheat_unlock_all=true
	var core:=w.place_building("manufacturing_core_g1",Vector2i(69,110),0,true)
	var site:=Bays.layout(core,"WS")
	site.kind=kind
	w.stock=Bays.Construction.cost(site.kind)
	var session:=SimulationSession.new(w)
	session.publish()
	var error:=session.snapshot.placement_error(site.kind,site.tile,site.rotation)
	check(error.is_empty(),"Build preview "+error)
	var result:=session.submit("place_building",site)
	check(result.ok,"Purchase through inspector command")
	if result.ok:
		var installed:=w.get_building(result.id)
		check(installed.under_construction and installed.stats.bay=="WS","Correct construction bay")
		check(w.stock.get("steel",0)==0,"Consume construction cost")
		check(session.snapshot.get_building(installed.id).stats.manufacturing_core==core.id,"Published link")

func production(grade:int) -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	w.research.cheat_unlock_all=true
	var kind:String=Definitions.MANUFACTURING_CORES[grade-1]
	var core:=w.place_building(kind,Vector2i(69,110),0,true)
	check(core!=null,"Core placed")
	if not core:return
	var block:BuildingData
	var assembly:BuildingData
	var forming:BuildingData
	var electrical:BuildingData
	for key in Bays.Bays.BAYS:
		var site:=Bays.layout(core,key)
		var workshop:=Definitions.MECHANICAL_ASSEMBLY if key.ends_with("N") else Definitions.MACHINING
		if key=="WN": workshop=Definitions.FORMING_DRAWING
		if key=="WS": workshop=Definitions.POWER_ELECTRICS
		for turn in [1,2,3]:
			check(not w.placement_error(workshop,site.tile,(site.rotation+turn)%4,-1,true).is_empty(),"Reject incorrect orientation")
		var error:=w.placement_error(workshop,site.tile,site.rotation,-1,true)
		check(error.is_empty(),key+" "+error)
		if not error.is_empty():continue
		var installed:=w.place_building(workshop,site.tile,site.rotation,true)
		if installed.kind==Definitions.MACHINING: block=installed
		elif installed.kind==Definitions.FORMING_DRAWING: forming=installed
		elif installed.kind==Definitions.POWER_ELECTRICS: electrical=installed
		else: assembly=installed
		check(installed.stats.manufacturing_core==core.id and installed.stats.bay==key,"Registered")
		check(not w.placement_error(Definitions.MACHINING,site.tile,site.rotation,-1,true).is_empty(),"No duplicate")
	if not block:return
	check(Bays.blocks(w,core.id).size()==4,"Four blocks")
	for b in [core,block]:
		check(w.set_recipe(b,JOB) and Bays.select_second(w,b,OTHER),"Two independent jobs")
		check(not Bays.select_second(w,b,"pump"),"Reject non-factory orders")
		for i in 2:
			var s:=SettlerData.new()
			s.id=w.next_id
			w.next_id+=1
			s.position=Definitions.tile_center(b.work_tiles()[i])
			w.settlers.append(s)
			check(w.assign(s,"Work",b.id),"Assign operator")
			s.path.clear()
			s.position=Definitions.tile_center(s.work_tile)
		w.stock={"wood":4.,"leather":4.,"ceramics":1.}
		w._production_tick(b)
		var expected:float=Definitions.TICK*grade*(1.5 if b==block else 1.)
		check(is_equal_approx(b.progress,expected) and is_equal_approx(b.stats.get("second_progress",0.),expected),"Independent speed "+str(b.progress)+" expected "+str(expected))
		var copy:=BuildingData.from_dict(b.to_dict())
		check(copy.stats.second_recipe==OTHER and copy.stats.second_progress==b.stats.second_progress,"Persist jobs")
		b.progress=Definitions.RECIPES[JOB].duration-1.
		b.stats.second_progress=Definitions.RECIPES[OTHER].duration-1.
		w._production_tick(b)
		check(b.batches==2 and w.stock.get("moving_parts",0)>=2,"Both jobs complete")
		check(Bays.select_second(w,b,JOB),"Duplicate selection")
		w.stock={"wood":4.,"leather":4.}
		b.progress=Definitions.RECIPES[JOB].duration-1.
		b.stats.second_progress=b.progress
		w._production_tick(b)
		check(b.batches==3 and w.stock.get("wood",0)==0,"One input can fund only one completed batch")
	var wire:="order_wire_1_5c362ec9329f"
	var fastener:="order_fastener_1_7e748f6760d6"
	check(w.set_recipe(forming,wire) and Bays.select_second(w,forming,fastener),"Forming and drawing in parallel")
	w.stock={"conductive_alloy":1.}
	w.Inventory.add(w.stock,"iron",2,2) # One batch of Fasteners takes two.
	for i in 2:
		var worker:=SettlerData.new()
		worker.id=w.next_id
		w.next_id+=1
		worker.position=Definitions.tile_center(forming.work_tiles()[i])
		w.settlers.append(worker)
		check(w.assign(worker,"Work",forming.id),"Staff forming")
		worker.path.clear()
		worker.position=Definitions.tile_center(worker.work_tile)
	w._production_tick(forming)
	for progress in [forming.progress,forming.stats.get("second_progress",0.)]:
		check(is_equal_approx(progress,Definitions.TICK*grade*1.5),"Press and drawing speed "+forming.status)
	forming.progress=Definitions.RECIPES[wire].duration-1.
	forming.stats.second_progress=Definitions.RECIPES[fastener].duration-1.
	w._production_tick(forming)
	check(forming.batches==2 and w.stock.get("wire",0)>=1 and w.stock.get("fastener",0)>=1,"Complete a wire and a fastener order")
	var host:=Node3D.new()
	View.build(host,core,w)
	check(host.find_child("PanelWideWS",true,false)!=null and host.find_child("Regularwestsouth",true,false)==null,"Widen only fitted receiver")
	check(host.find_children("PanelRegular*","MeshInstance3D",true,false).size()==3,"Keep three standard openings")
	host.free()
	var orders:=["order_transformer_2_5ff32b9dd35c","order_electrical_components_2_a1f10ea7492e"]
	check(w.set_recipe(electrical,orders[0]) and Bays.select_second(w,electrical,orders[1]),"Electrical orders")
	w.stock={}
	for i in 2:
		var worker:=SettlerData.new()
		worker.id=w.next_id
		w.next_id+=1
		w.settlers.append(worker)
		worker.position=Definitions.tile_center(electrical.work_tiles()[i])
		check(w.assign(worker,"Work",electrical.id),"Staff electrical line")
		worker.path.clear()
		worker.position=Definitions.tile_center(worker.work_tile)
		for item in Definitions.RECIPES[orders[i]].consumes:
			w.Inventory.add(w.stock,item.good,item.qty,item.min_grade)
	w._production_tick(electrical)
	for progress in [electrical.progress,electrical.stats.get("second_progress",0.)]:
		check(is_equal_approx(progress,Definitions.TICK*grade*1.5),"Electrical bonus "+electrical.status)
	electrical.progress=Definitions.RECIPES[orders[0]].duration-1.
	electrical.stats.second_progress=Definitions.RECIPES[orders[1]].duration-1.
	w._production_tick(electrical)
	check(electrical.batches==2 and w.stock.get("transformer@2",0)>=1 and w.stock.get("electrical_components@2",0)>=1,"Electrical orders completed")
	var compressor:="order_compressor_1_073f4feb8227"
	check(w.set_recipe(assembly,compressor),"Select compressor")
	w.stock={}
	for item in Definitions.RECIPES[compressor].consumes:
		w.Inventory.add(w.stock,item.good,item.qty,item.min_grade)
	var operator:=SettlerData.new()
	operator.id=w.next_id
	w.next_id+=1
	operator.position=Definitions.tile_center(assembly.work_tiles()[0])
	w.settlers.append(operator)
	check(w.assign(operator,"Work",assembly.id),"Staff assembly")
	operator.path.clear()
	operator.position=Definitions.tile_center(operator.work_tile)
	w._production_tick(assembly)
	check(is_equal_approx(assembly.progress,Definitions.TICK*grade*1.5),"Assembly bonus "+assembly.status)
	check(w.set_recipe(assembly,JOB),"Switch to non-specialist order")
	w.stock={"wood":8.,"leather":8.}
	w._production_tick(assembly)
	check(is_equal_approx(assembly.progress,Definitions.TICK*grade),"No machining bonus on assembly stand")
	core.enabled=false
	w.stock={"wood":40.,"leather":40.}
	w._production_tick(block)
	check(not block.operation_working,"Offline host")
	var app:=preload("res://scripts/main.gd").new()
	app.simulation=SimulationSession.new(w)
	app.simulation.publish()
	app.inspector=VBoxContainer.new()
	root.add_child(app.inspector)
	Bays.panel(app,app.state.get_building(block.id))
	check(app.inspector.get_node("SecondRecipePicker").item_count==156,"Second picker")
	var dispatch:=app.inspector.get_node_or_null("ManufacturingDispatch") as OptionButton
	check((dispatch!=null)==(grade==2),"Dispatch only on G2")
	if grade==2:
		check(dispatch!=null and dispatch.item_count==8,"All rear routes")
		check(app.simulation.submit("manufacturing_dispatch",{"building":block.id,"route":"lorry"}).ok,"Select lorry for both jobs")
		check(BuildingData.from_dict(block.to_dict()).stats.get("dispatch")=="lorry","Saved dispatch")
		check(not core.stats.has("dispatch"),"Independent attachment route")
	check(app.simulation.submit("second_recipe",{"building":block.id,"recipe":""}).ok,"Stop job")
	app.inspector.free()
	app.camera_controller.camera.free()
	app.camera_controller.free()
	app.free()

func assembly_jobs(grade:int,kind:String,orders:Array) -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	w.research.cheat_unlock_all=true
	var core:=w.place_building(Definitions.MANUFACTURING_CORES[grade-1],Vector2i(69,110),0,true)
	var site:=Bays.layout(core,"EN")
	var shop:=w.place_building(kind,site.tile,site.rotation,true)
	check(w.set_recipe(shop,orders[0]) and Bays.select_second(w,shop,orders[1]),"Two jobs on "+kind)
	w.stock={}
	for i in 2:
		var worker:=SettlerData.new()
		worker.id=w.next_id
		w.next_id+=1
		worker.position=Definitions.tile_center(shop.work_tiles()[i])
		w.settlers.append(worker)
		check(w.assign(worker,"Work",shop.id),"Staff "+kind)
		worker.path.clear()
		worker.position=Definitions.tile_center(worker.work_tile)
		for item in Definitions.RECIPES[orders[i]].consumes:
			w.Inventory.add(w.production_state if item.good in w.Production.FLOWS else w.stock,item.good,item.qty,item.min_grade)
	w._production_tick(shop)
	for progress in [shop.progress,shop.stats.get("second_progress",0.)]:
		check(is_equal_approx(progress,Definitions.TICK*grade*1.5),kind+" bonus "+shop.status)
	shop.progress=Definitions.RECIPES[orders[0]].duration-1.
	shop.stats.second_progress=Definitions.RECIPES[orders[1]].duration-1.
	w._production_tick(shop)
	check(shop.batches==2,"Both jobs completed "+shop.status)
	for id in orders:
		var output:Dictionary=Definitions.RECIPES[id].produces[0]
		check(w.Inventory.quantity(w.stock,output.good,output.grade,output.grade)>=output.qty,"Delivered "+id)
	if kind==Definitions.ROBOTICS_AUTOMATION:
		check(w.production_state.get("compute",0)==0,"Robot manufacturing consumes its Compute")

# Compare all orders against a staffed, equally supplied core on the same site.
func check_rates(grade:int,kind:String,audit:Dictionary) -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	w.research.cheat_unlock_all=true
	var core:=w.place_building(Definitions.MANUFACTURING_CORES[grade-1],Vector2i(69,110),0,true)
	var site:=Bays.layout(core,"WN")
	var block:=w.place_building(kind,site.tile,site.rotation,true)
	for b in [core,block]:
		var s:=SettlerData.new()
		s.id=w.next_id
		w.next_id+=1
		s.job="Work"
		s.workplace_id=b.id
		s.inside_building=b.id
		for domain in Bays.Skills.DOMAINS: s.skills[domain]=4
		w.settlers.append(s)
	for id in audit:
		var r:Dictionary=Definitions.RECIPES[id]
		for b in [core,block]:
			check(w.set_recipe(b,id),"Select "+id+" on "+b.kind)
			w.stock={}
			w.production_state.clear()
			for item in w.Production.required(r,b):
				w.Inventory.add(w.production_state if item.good in w.Production.FLOWS else w.stock,item.good,item.qty,item.min_grade)
			b.progress=0.
			w._production_tick(b)
		var rate:=1.5 if kind in audit[id] else 1.
		check(core.progress>0 and is_equal_approx(block.progress,rate*core.progress),"%s G%d %s · %s / %s"%[kind,grade,id,core.status,block.status])
