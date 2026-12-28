extends SceneTree
const Bays=preload("res://scripts/manufacturing_bays.gd")
const View=preload("res://scripts/craft_works_view.gd")
const Contract=preload("res://scripts/asset_contract.gd")
const Thermal=preload("res://scripts/thermal_pipes.gd")
const SPECIALTIES={"distillation":6,"fuel_finishing_recovery":6,"cracking_coking":6,"steam_cracker":8,"reformer":15,"gas_treatment":10,"synthesis_finishing":6,"solvent_recovery":10,"extrusion_granulation":5,"rubber_curing":3,"blending_formulation":11,"catalyst_preparation":11,"salts_alkalis":8,"reaction_recovery":10}
var failures:=0

func check(ok:bool,detail:String):
	if not ok:
		push_error(detail)
		failures+=1

func _init():
	run.call_deferred()

func run():
	for kind in Definitions.PROCESS_CORES:
		var world:=WorldState.new()
		world.research.cheat_unlock_all=true
		world.needs_enabled=false
		var core:=world.place_building(kind,Vector2i(69,110),0,true)
		check(core!=null,"Place "+kind)
		if core==null: continue
		var host:=Node3D.new()
		View.build(host,core,world)
		var sites=[core]
		var options:=Bays.options(kind).duplicate()
		options.erase(Definitions.POLYMER_HEAT)
		# Keep the ten-job layout covered separately from the single-loop bay.
		if kind in Definitions.PETROLEUM_REFINERIES:
			check(Definitions.FRACTIONATING_TRAY in options,"Tray available "+kind)
			check_tray(kind)
			options.erase(Definitions.FRACTIONATING_TRAY)
		for bay in Bays.Bays.BAYS:
			var name:String=options[(sites.size()-1)%options.size()]
			var layout:=Bays.layout(core,bay)
			for wrong in Definitions.PROCESS_ATTACHMENTS+[Definitions.MACHINING]:
				if wrong in Bays.options(kind): continue
				check(not world.placement_error(wrong,layout.tile,layout.rotation,-1,true).is_empty(),"Reject "+wrong)
			if name in Definitions.CHEMICAL_ATTACHMENTS:
				var bill:Dictionary=Definitions.BUILDING_TYPES[name].construction_cost
				for good in bill: world.stock[good]=bill[good]
				var error:=world.placement_error(name,layout.tile,layout.rotation)
				check(error.is_empty(),"Player placement "+kind+" "+bay+" "+error)
				check(not world.placement_error(name,core.tile,0).is_empty(),"Reject detached chemical attachment")
				for good in bill: world.stock[good]=0
			var b:=world.place_building(name,layout.tile,layout.rotation,true)
			check(b!=null,"Place "+name+" "+bay)
			if b==null: continue
			check(Bays.Dispatch.owner(world,b)==core and b.stats.bay==bay,"Host "+bay)
			check(Bays.matches(Definitions.RECIPES[b.current_recipe],name),"Default "+name)
			sites.append(b)
			check_ports(world,core,host,b,bay)
		check(Bays.blocks(world,core.id).size()==4,"Four populated bays")
		check(not world.placement_error(core.kind,core.tile,0,core.id).is_empty(),"Keep fitted core fixed")
		host.free()
		for b in sites:
			for i in 2:
				var s:=SettlerData.new()
				s.id=world.next_id
				world.next_id+=1
				s.job="Work"
				s.workplace_id=b.id
				s.inside_building=b.id
				for domain in Bays.Skills.DOMAINS: s.skills[domain]=4
				world.settlers.append(s)
		for i in range(1,options.size()+1):
			check_orders(world,core,sites[i])
		var id:String=Definitions.BUILDING_TYPES[core.kind].allowed_recipes[0]
		world.stock={}
		world.production_state.clear()
		var count:=0
		for b in sites:
			check(world.set_recipe(b,id) and Bays.select_second(world,b,id),"Ordinary jobs")
			count+=b.batches
			supply(world,b,Definitions.RECIPES[id])
			b.progress=Definitions.RECIPES[id].duration-1
			b.stats.second_progress=b.progress
		for b in sites:
			world._production_tick(b)
			count-=b.batches
		check(count==-10,"Ten simultaneous jobs "+kind+" "+str(-count))
		core.enabled=false
		world._production_tick(sites[1])
		check(not sites[1].operation_working,"Disabled core")
	print("Process attachment failures ",failures)
	quit(int(failures>0))

func check_ports(world,core,host,b,bay):
	var unit:=Node3D.new()
	View.build(unit,b,world)
	var station:Node3D=host.find_child("Station_"+("west" if bay[0]=="W" else "east")+("_north" if bay[1]=="N" else "_south"),true,false)
	var ports:=unit.find_children("Port_service_*","Node3D",true,false)
	check(ports.size()==5,"Five service pipes")
	if b.kind in Definitions.POLYMER_ATTACHMENTS:
		var jobs:Array=Definitions.BUILDING_TYPES[b.kind].allowed_recipes
		var core_jobs:Array=Definitions.BUILDING_TYPES[core.kind].allowed_recipes
		check(jobs.size()==18 and jobs.all(func(id): return id in core_jobs),"All Polymer Works jobs")
		for id in jobs:
			var recipe:Dictionary=Definitions.RECIPES[id]
			var families:Dictionary={Definitions.RUBBER_CURING:["rubber"],Definitions.EXTRUSION:["thermoplastic"],"solvent_recovery":["solvent","thermoset_plastic"]}
			var matching:bool=recipe.product_family in families[b.kind]
			check(Bays.matches(recipe,b.kind)==matching,"Correct specialist "+id)
			if recipe.product_family=="thermoplastic":
				check(recipe.production.polymer_specialist=="extrusion_granulation","Thermoplastic specialist "+id)
			if recipe.product_family=="solvent" and recipe.produces[0].grade==2:
				check(Bays.matches(recipe,"synthesis_finishing"),"Preserve petrochemical solvent bonus")
	if b.kind==Definitions.EXTRUSION:
		var grade:=2 if core.kind=="polymer_works_g2" else 1
		check(unit.get_child(0).scene_file_path=="res://assets/buildings/extrusion_granulation/extrusion_granulation_g%d.glb"%grade,"Extrusion follows "+core.kind)
		check(unit.find_children("Line*shaftcoupling","MeshInstance3D",true,false).size()==grade+1,"Extruder drives "+core.kind)
		check(unit.find_children("Aircoolerrotor*","MeshInstance3D",true,false).size()==(4 if grade==2 else 0),"Extrusion fan deck "+core.kind)
		for key in (["WindowPane","WindowPaneSkylights"] if grade==1 else ["WindowPane"]):
			check(unit.find_child(key,true,false).material_override==View.glass,"Transparent drying hall "+key)
		check(unit.find_child("Basinwatersurface",true,false).material_override.get_shader_parameter("surface_alpha")<.6,"Visible submerged strands")
		check(unit.find_child("Drawingtautwhitefibres",true,false)!=null,"Installed drawing line")
		check(unit.find_children("Drawroll*","MeshInstance3D",true,false).size()==4,"Four rollers")
	if b.kind=="solvent_recovery":
		var grade:=2 if core.kind=="polymer_works_g2" else 1
		check(unit.get_child(0).scene_file_path=="res://assets/buildings/solvent_recovery/solvent_recovery_g%d.glb"%grade,"Solvent recovery follows "+core.kind)
		check(unit.find_children("Aircoolerrotor*","MeshInstance3D",true,false).size()==(10 if grade==2 else 8),"Solvent fan deck "+core.kind)
		for load in [["Storehardhats*",25],["Storeplasticbottles*",24],["Storelinednurdlebaskets*",21],["Pumpcoupling*",4]]:
			check(unit.find_children(load[0],"MeshInstance3D",true,false).size()==load[1],"Exported "+load[0])
		check(unit.find_child("WindowPane",true,false).material_override==View.glass,"Transparent pump hall")
	if b.kind=="synthesis_finishing":
		var pane:MeshInstance3D=unit.find_child("WindowPane",true,false)
		check(pane!=null and pane.material_override==View.glass and View.glass.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA and View.glass.albedo_color.a<.3,"Transparent reactor hall")
		var pumps:=unit.find_children("Pumpcoupling*","MeshInstance3D",true,false)
		check(pumps.size()==5,"Five pump drives")
		var jobs:Array=Definitions.BUILDING_TYPES[b.kind].allowed_recipes
		var core_jobs:Array=Definitions.BUILDING_TYPES[core.kind].allowed_recipes
		check(jobs.size()==39 and jobs.all(func(id): return id in core_jobs),"All plant orders available in synthesis bay")
		for id in jobs:
			check(Definitions.RECIPES[id].production.get("specialist","") in Definitions.PETROCHEMICAL_ATTACHMENTS,"Missing specialist "+id)
	var services:MeshInstance3D=unit.find_child("Servicerack" if b.kind in Definitions.PETROCHEMICAL_ATTACHMENTS and core.kind=="petrochemical_plant_g2" else "Feedpump0" if b.kind==Definitions.FRACTIONATING_TRAY else "Absorber" if b.kind==Definitions.REACTION_RECOVERY else "Mixershell" if b.kind==Definitions.SALTS_ALKALIS else "Presspowerpack" if b.kind==Definitions.CATALYST_PREPARATION else "Premixpump0" if b.kind==Definitions.BLENDING_FORMULATION else "Calender1castcheeksandbearings" if b.kind==Definitions.RUBBER_CURING else "Waterskidbaseandexchanger" if b.kind==Definitions.EXTRUSION else "Deliverypumpspressuremanifold" if b.kind=="solvent_recovery" else "Transfermanifold",true,false)
	var apron:MeshInstance3D=unit.find_child("Pavingmovementjoints",true,false)
	check(services!=null and apron!=null,"Material check meshes")
	if services and apron:
		check(services.material_override.get_shader_parameter("packed_finish")==true,"Use exported finish")
		check(apron.material_override.get_shader_parameter("yard")==true,"Use concrete detail")
		var pairs:PackedVector2Array=services.mesh.surface_get_arrays(0)[Mesh.ARRAY_TEX_UV]
		var metal:=false
		var concrete:=false
		for pair in pairs:
			metal=metal or (pair.x>.46 and pair.y<.5)
			concrete=concrete or (pair.x<.02 and pair.y>.85)
		check(metal and concrete,"Distinct metal and concrete lobes")
	for i in 5:
		var flange:MeshInstance3D=unit.find_child("Serviceflange"+str(i),true,false)
		var face:=AABB()
		var count:=0
		for pt:Vector3 in flange.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
			if absf(pt.x-20.)>.002: continue
			face=AABB(pt,Vector3.ZERO) if count==0 else face.expand(pt)
			count+=1
		check(count>=24 and face.get_center().distance_to(Vector3(20.,1.52,(2-i)*1.057))<.002,"Flange rim matches marker "+str(i))
	for turn in 4:
		core.quarter_turns=turn
		var site:=Bays.layout(core,bay)
		b.tile=site.tile
		b.quarter_turns=site.rotation
		if b.kind==Definitions.RUBBER_CURING:
			var outlet:Node3D=unit.find_child("Port_rubber_out",true,false)
			var belt_at:Vector3=b.world_position()+Contract.rotate_position(outlet.get_parent().transform*outlet.position,b.quarter_turns)
			var handoff:Vector3=core.world_position()+Contract.rotate_position(station.position+Vector3.UP*6.,turn)
			check(belt_at.distance_to(handoff)<.002,"Rubber handoff "+bay+" turn "+str(turn))
		for marker in ports:
			var at:Vector3=marker.get_parent().transform*marker.position
			var actual:Vector3=b.world_position()+Contract.rotate_position(at,b.quarter_turns)
			var target:Vector3=core.world_position()+Contract.rotate_position(station.position+Vector3.FORWARD*(int(str(marker.name).right(1))-2)*1.057,turn)
			check(actual.distance_to(target)<.002,"%s %s turn %d"%[bay,marker.name,turn])
	core.quarter_turns=0
	var layout:=Bays.layout(core,bay)
	b.tile=layout.tile
	b.quarter_turns=layout.rotation
	if b.kind==Definitions.FRACTIONATING_TRAY:
		var moving:=unit.find_children("Feedspindle*","MeshInstance3D",true,false)
		check(moving.size()==3,"Three pump spindles")
		moving.append_array(unit.find_children("Aircoolerrotor*","MeshInstance3D",true,false))
		check(moving.size()==7,"Four cooler rotors")
		moving.append(unit.find_child("Mainspindle",true,false))
		var shells:=unit.find_children("Separator*","MeshInstance3D",true,false)
		check(shells.size()==3,"Three stationary housings")
		var poses:=func(nodes):return nodes.map(func(n):return n.transform)
		var fixed:Array=poses.call(shells)
		var initial:Array=poses.call(moving)
		b.operation_working=true
		View.sync(unit,b,.31,world)
		var running:Array=poses.call(moving)
		for i in moving.size():
			check(not initial[i].is_equal_approx(running[i]),"Running "+moving[i].name)
		b.operation_working=false
		View.sync(unit,b,.41,world)
		check(poses.call(moving)==running,"Tray pauses in place")
		b.operation_working=true
		View.sync(unit,b,3.69,world)
		for i in moving.size():
			check(initial[i].is_equal_approx(moving[i].transform),"Four second loop "+moving[i].name)
		check(poses.call(shells)==fixed,"Separator shells stay fixed")
		b.operation_working=false
		unit.free()
		return
	if b.kind in Definitions.CHEMICAL_ATTACHMENTS:
		var jobs:Array=Definitions.BUILDING_TYPES[b.kind].allowed_recipes
		var core_jobs:Array=Definitions.BUILDING_TYPES[core.kind].allowed_recipes
		check(jobs.size()==40 and jobs.all(func(id): return id in core_jobs),"All Chemical Plant jobs")
		for id in jobs:
			var r:Dictionary=Definitions.RECIPES[id]
			var boosted:bool=r.product_family in ["cleaning_products","paint"] or (r.product_family=="fertiliser" and r.produces[0].grade in [2,3])
			if b.kind==Definitions.CATALYST_PREPARATION: boosted=String(r.product_family).begins_with("catalyst_")
			if b.kind==Definitions.SALTS_ALKALIS: boosted=r.product_family in ["alkali","lithium_salt"]
			if b.kind==Definitions.REACTION_RECOVERY: boosted=r.product_family in ["acid","amine","fluorine","formaldehyde","phosgene"] or (r.product_family=="solvent" and r.produces[0].grade==3)
			check(Bays.matches(r,b.kind)==boosted,"Chemical specialist "+b.kind+" "+id)
		unit.free()
		return
	if b.kind==Definitions.RUBBER_CURING:
		var grade:=2 if core.kind=="polymer_works_g2" else 1
		check(unit.get_child(0).scene_file_path=="res://assets/buildings/rubber_curing/rubber_curing_g%d.glb"%grade,"Rubber line follows "+core.kind)
		for prefix in ["Ringram","Dieshuttle"]:
			check(unit.find_children(prefix+"*","MeshInstance3D",true,false).size()==(3 if grade==2 else 0),prefix+" count on "+core.kind)
		check_rubber(unit,b,world)
		unit.free()
		return
	if b.kind=="cracking_coking" and core.kind=="petroleum_refinery_g2":
		check_coker_g2(unit,b,world)
		unit.free()
		return
	if (b.kind in ["distillation","fuel_finishing_recovery"] and core.kind=="petroleum_refinery_g2") or (b.kind in Definitions.PETROCHEMICAL_ATTACHMENTS and core.kind=="petrochemical_plant_g2"):
		check_cooling_g2(unit,b,world)
		unit.free()
		return
	var fans:=unit.find_children("Aircoolerrotor*","MeshInstance3D",true,false)
	if b.kind not in ["solvent_recovery",Definitions.EXTRUSION]:
		check(fans.size()==(4 if b.kind=="fuel_finishing_recovery" else 6),"Fan count")
	b.operation_working=true
	View.sync(unit,b,.31,world)
	var burner:MeshInstance3D=unit.find_child("Burnerports",true,false)
	var coupling:Node3D=unit.find_child("Pumpcoupling0" if b.kind in ["distillation","synthesis_finishing","solvent_recovery",Definitions.EXTRUSION] else "Compressorcoupling",true,false)
	var pinion:Node3D=unit.find_child("Kilnpinion",true,false)
	var kiln:Node3D=unit.find_child("Rotarykiln",true,false)
	if b.kind not in ["fuel_finishing_recovery","gas_treatment","synthesis_finishing","solvent_recovery",Definitions.EXTRUSION]: check(burner!=null and burner.visible,"Burner lit")
	check(coupling!=null and absf(coupling.rotation.x)>.01,"Coupling running "+b.kind)
	if b.kind=="cracking_coking":
		check(kiln!=null and absf(kiln.rotation.x)>.01,"Kiln turning")
		var inverse:=kiln.basis.inverse()
		check(pinion!=null and pinion.basis.is_equal_approx(inverse*inverse*inverse*inverse),"Coker pinion counter-rotates 4:1")
	var pinion_pose:Basis=pinion.basis if pinion else Basis.IDENTITY
	var drive_pose:Basis=coupling.basis
	var kiln_pose:Basis=kiln.basis if kiln else Basis.IDENTITY
	var rotor:Node3D=unit.find_child("Drawroll0",true,false) if b.kind==Definitions.EXTRUSION else fans[0]
	if b.kind==Definitions.EXTRUSION:
		check(unit.find_child("Basinreturnjet",true,false).visible,"Pool recirculating")
		for i in 4:
			var roll:Node3D=unit.find_child("Drawroll"+str(i),true,false)
			check(is_equal_approx(roll.rotation.z,-TAU*.31*View.ROLL_SPEEDS[i]),"Drawing roll "+str(i))
		for shaft in unit.find_children("Line*shaftcoupling","MeshInstance3D",true,false):
			check(absf(shaft.rotation.z)>.1,"Extruder shaft "+str(shaft.name))
	var pose:=rotor.transform
	b.operation_working=false
	View.sync(unit,b,.31,world)
	check((not burner or not burner.visible) and coupling.basis==drive_pose and (not kiln or kiln_pose==kiln.basis),"Plant stops and goes dark")
	check(not pinion or pinion.basis==pinion_pose,"Kiln pinion stops")
	check(rotor.rotation.length()>.1 and pose==rotor.transform,"Cooling fan or draw roll stops")
	if b.kind==Definitions.EXTRUSION: check(not unit.find_child("Basinreturnjet",true,false).visible,"Pump off")
	if b.kind=="cracking_coking": check_coker(unit,b,world)
	unit.free()

func check_cooling_g2(unit:Node3D,b,world):
	var finishing:bool=b.kind=="fuel_finishing_recovery"
	var asset_key:String="reformer_attachment" if b.kind=="reformer" else b.kind
	check(unit.get_child(0).scene_file_path=="res://assets/buildings/%s/%s_g2.glb"%[asset_key,asset_key],"G2 model "+b.kind)
	var fans:=unit.find_children("Aircoolerrotor*","MeshInstance3D",true,false)
	var pumps:=unit.find_children("Pumpcoupling*","MeshInstance3D",true,false)
	var shafts:=unit.find_children("Compressorcoupling*","MeshInstance3D",true,false)
	var cracker:bool=b.kind=="steam_cracker"
	if b.kind=="synthesis_finishing":
		check(fans.size()==6 and pumps.size()==5 and shafts.size()==1,"G2 synthesis drives")
		check(unit.find_children("Reactor?","MeshInstance3D",true,false).size()==2,"Two G2 synthesis reactors")
	elif b.kind=="gas_treatment":
		check(fans.size()==8 and pumps.size()==2 and shafts.is_empty(),"G2 gas treatment drives")
		check(unit.find_children("LPGsphere*","MeshInstance3D",true,false).size()==2,"Two G2 product spheres")
	elif b.kind=="reformer":
		check(fans.size()==6 and pumps.is_empty() and shafts.size()==2,"G2 Reformer drives")
	elif cracker:
		check(fans.size()==9 and pumps.is_empty() and shafts.size()==1,"G2 Steam Cracker equipment")
	else:
		check(fans.size()==(6 if finishing else 8) and pumps.size()==2 and shafts.size()==int(finishing),"G2 equipment "+b.kind)
	var moving:=fans+pumps+shafts
	var poses:=func():return moving.map(func(part):return part.transform)
	var start:Array=poses.call()
	var burner:=unit.find_child("Burnerports",true,false) as MeshInstance3D
	b.operation_working=true
	View.sync(unit,b,.127,world)
	var fired:bool=cracker or b.kind in ["distillation","reformer"]
	if fired: check(burner!=null and burner.visible,"G2 heater lit")
	var running:Array=poses.call()
	for i in moving.size():
		var axis:=Vector3.UP if i<fans.size() else (Vector3.RIGHT if finishing or b.kind in Definitions.PETROCHEMICAL_ATTACHMENTS else Vector3.FORWARD)
		check(not running[i].is_equal_approx(start[i]) and running[i].origin.is_equal_approx(start[i].origin),"Fixed pivot "+moving[i].name)
		check((running[i].basis*axis).is_equal_approx(axis),"Shaft direction "+moving[i].name)
	b.operation_working=false
	View.sync(unit,b,.35,world)
	check((not fired or (burner!=null and not burner.visible)) and running==poses.call(),"Idle "+b.kind)
	b.operation_working=true
	View.sync(unit,b,3.473,world)
	for i in moving.size():
		check(moving[i].transform.is_equal_approx(start[i]),"Restart and loop "+moving[i].name)
	b.operation_working=false

func check_coker_g2(unit:Node3D,b,world):
	var parts:Dictionary=unit.get_meta("mechanisms")
	check(parts.has("transfer") and not parts.has("Cokerbridge"),"G2 refinery uses the conveyor attachment")
	if not parts.has("transfer"): return
	var player:AnimationPlayer=parts.transfer
	check(is_equal_approx(player.current_animation_length,16.),"Full coker cycle")
	check(unit.find_children("Aircoolerrotor*","MeshInstance3D",true,false).size()==4,"G2 cooling deck")
	var belts:=unit.find_children("Beltflights*","MeshInstance3D",true,false)
	check(belts.size()==3,"All three belt runs")
	var start:=belts.map(func(belt): return belt.position)
	var high:float=parts.Cokerhead0.position.y
	var low:float=parts.Cokerhead1.position.y
	b.operation_working=true
	View.sync(unit,b,7.5,world)
	check(high-low>3. and absf(parts.Cokerhead0.position.y-low)<.01 and absf(parts.Cokerhead1.position.y-high)<.01,"Cutters alternate")
	for i in belts.size():
		check(belts[i].position.distance_to(start[i])>.05,"Coke moves on "+belts[i].name)
	var running:=belts.map(func(belt): return belt.position)
	b.operation_working=false
	View.sync(unit,b,1.3,world)
	check(not parts.Burnerports.visible and is_equal_approx(player.current_animation_position,7.5),"Idle stops burner and drive")
	for i in belts.size(): check(belts[i].position==running[i],"Paused "+belts[i].name)
	b.operation_working=true
	View.sync(unit,b,8.5,world)
	check(parts.Burnerports.visible and is_equal_approx(parts.Cokerhead0.position.y,high),"Restart and loop")
	for i in belts.size(): check(belts[i].position.is_equal_approx(start[i]),"Loop "+belts[i].name)
	b.operation_working=false

func check_coker(unit,b,world):
	var parts:Dictionary=unit.get_meta("mechanisms")
	b.operation_working=true
	# Start .31 seconds into the shared drive clock and sample two loads.
	View.sync(unit,b,1.69,world)
	for i in 2:
		var pile:float=parts["Cokerhead"+str(i)].position.x
		check(is_equal_approx(parts.Cokerbridge.position.x,pile) and parts.Cokeryoke.position.y<3.,"Grab reaches pile")
		check(parts.Cokerjaw0.rotation.z<-.6 and parts.Cokerjaw1.rotation.z>.6,"Clamshell opens")
		View.sync(unit,b,4.3,world)
		check(parts.Cokerpayload.visible and parts.Cokeryoke.position.y>6.9 and parts.Cokerjaw0.rotation.z==0.,"Carry with closed jaws above hopper")
		check(parts.Cokerbridge.position.x<pile and parts.Cokerbridge.position.x>-16.84,"Bridge travelling")
		check(parts["Cokerhead"+str(1-i)].position.y>32.5,"Cutter withdrawn")
		var before:Dictionary={}
		for key in parts:
			if key.begins_with("Coker"): before[key]=parts[key].transform
		b.operation_working=false
		View.sync(unit,b,1.,world)
		for key in before: check(parts[key].transform==before[key],"Idle pause "+key)
		b.operation_working=true
		View.sync(unit,b,2.1,world)
		check(is_equal_approx(parts.Cokerbridge.position.x,-16.84) and parts.Cokerjaw1.rotation.z>.6,"Release above conveyor")
		check(parts.Cokerpayload.visible and parts.Cokerpayload.position.y<5.5,"Load falls into receiver")
		View.sync(unit,b,4.2,world)
		check(not parts.Cokerpayload.visible and parts["Cokerhead"+str(i)].position.y<28.8,"Empty return and alternate cut")
		for j in 2:
			var suffix:=str(j)
			var h:float=parts["Cokerhead"+suffix].position.y
			var stem:MeshInstance3D=parts["Cokerstem"+suffix]
			var cable:MeshInstance3D=parts["Cokercables"+suffix]
			check(absf((stem.transform*stem.get_aabb()).end.y-h)<.01,"Stem follows head")
			check(absf((cable.transform*cable.get_aabb()).position.y-h-.71)<.01,"Cables stay taut")
		View.sync(unit,b,2.,world)
	b.operation_working=false

func check_rubber(unit,b,world):
	var parts:Dictionary=unit.get_meta("mechanisms")
	check(unit.find_child("WindowPane",true,false).material_override==View.glass,"Transparent curing hall")
	check(unit.find_child("Rubberreceiverrollers",true,false).position.x==20.,"Receiver mounted at station")
	var start:float=parts.Sheetcarriage.position.y
	var on_belt:Vector3=parts.Transitbundle1.position
	b.operation_working=true
	View.sync(unit,b,.51,world)
	check(parts.Sheetcarriage.position.y>start and parts.Beltcleats.position.x>.4,"Lift and belt in motion")
	check(parts.Transitbundle1.position.x>on_belt.x and parts.Calender1drum0.rotation.z<0.,"Bundle advances and rolls turn")
	check(is_equal_approx(parts.Transitbundle0.position.y+.32,7.52+parts.Sheetcarriage.position.y),"Bundle rides lift")
	for key in ["operation_working","enabled","under_construction","condition","hp","mode"]:
		var before:Dictionary={}
		for part in parts.values(): before[part.name]=part.transform
		var original=b.get(key)
		b.set(key,{"operation_working":false,"enabled":false,"under_construction":true,"condition":0,"hp":0,"mode":"idle"}[key])
		View.sync(unit,b,.31,world)
		for part in parts.values():
			check(before[part.name]==part.transform,"Machine stops "+key+" "+str(part.name))
		b.set(key,original)
	View.sync(unit,b,.84,world)
	check(is_zero_approx(parts.Sheetcarriage.position.y),"Lift reaches conveyor")
	View.sync(unit,b,2.85,world)
	check(parts.Transitbundle0.position.x>-3. and parts.Sheetcarriage.position.y<-1.,"Pack clears lift before descent")
	View.sync(unit,b,1.8,world)
	check(is_equal_approx(parts.Sheetcarriage.position.y,start),"Lift cycle repeats")
	b.operation_working=false

func supply(w,b,r):
	var inputs:Array=w.Production.required(r,b)
	if r.production.has("catalyst"): inputs.append(r.production.catalyst)
	for item in inputs:
		if item.good=="steam": Thermal.add(b,w.Inventory.key("steam",item.min_grade),2*item.qty,Thermal.STEP)
		else: w.Inventory.add(b.inventory_buffers if item.good=="heat" else w.production_state if item.good in w.Production.FLOWS else w.stock,item.good,2*item.qty,item.min_grade)

func check_orders(w,core,b):
	var matches:=0
	var ordinary:=""
	for id in Definitions.BUILDING_TYPES[b.kind].allowed_recipes:
		var r:Dictionary=Definitions.RECIPES[id]
		if not Bays.matches(r,b.kind):
			if ordinary=="" and not r.consumes.any(func(t): return t.good=="steam"): ordinary=id
			continue
		matches+=1
		check(not r.production.has("line"),"No standalone machine claim "+id)
		check(w.set_recipe(b,id) and Bays.select_second(w,b,id),"Two selections "+id)
		w.stock={}
		w.production_state.clear()
		b.inventory_buffers.clear()
		supply(w,b,r)
		b.progress=0.
		b.stats.second_progress=0.
		w._production_tick(b)
		var expected:float=Definitions.TICK*Bays.Skills.crew_speed([w.settlers.back()],r.knowledge_domain)*1.5*Definitions.BUILDING_TYPES[core.kind].grade
		check(is_equal_approx(b.progress,expected) and is_equal_approx(b.progress,b.stats.second_progress),"%s %s %s"%[b.kind,id,b.status])
		var before:int=b.batches
		b.progress=r.duration-1
		b.stats.second_progress=r.duration-1
		w._production_tick(b)
		check(b.batches==before+2,"Double completion "+id+" "+b.status)
		if b.kind=="solvent_recovery" and r.product_family=="solvent":
			for item in r.produces:
				check(w.Inventory.quantity(w.stock,item.good,item.grade,item.grade)==2*item.qty,"Both lines deliver "+item.good+" "+id)
		elif b.kind in Definitions.POLYMER_ATTACHMENTS:
			var docks=[core.local_tile(7,-1),core.local_tile(4,-1)]
			check(w.ground_goods.any(func(p): return p.cell in docks and p.good==r.product_family and p.grade==r.produces[0].grade),"Finished plastic at core docks "+id)
		if id=="order_coke_3_34784e2d57d1":
			check(id in Definitions.BUILDING_TYPES["coker_g3"].allowed_recipes,"Keep the standalone clean-feed coker route")
			check(w.Inventory.quantity(w.stock,"coke",3,3)==2 and w.Inventory.quantity(w.stock,"aromatics")==0,"Aromatics to needle coke")
		if id=="order_visbreaking":
			check(w.Inventory.quantity(w.stock,"vacuum_residue")==0,"Visbreaking spends residue")
			check(w.Inventory.quantity(w.stock,"heavy_oil_fraction")==14 and w.Inventory.quantity(w.stock,"medium_oil_fraction")==4,"Visbreaking liquid cuts")
			check(w.Inventory.quantity(w.stock,"naphtha",2,2)==2,"Visbreaking yields fresh naphtha")
		if id=="order_hydrocracking":
			check(w.Inventory.quantity(w.stock,"medium_oil_fraction")==14 and w.Inventory.quantity(w.stock,"light_oil")==6,"Hydrocracked cuts")
			check(w.Inventory.quantity(w.stock,"hydrogen")==0,"Hydrogen spent")
	check(matches==SPECIALTIES[b.kind],"Matching recipes "+b.kind)
	check(w.set_recipe(b,ordinary) and Bays.select_second(w,b,ordinary),"Non-specialist job")
	var base:Dictionary=Definitions.RECIPES[ordinary]
	w.stock={}
	w.production_state.clear()
	b.inventory_buffers.clear()
	supply(w,b,base)
	b.progress=0.
	b.stats.second_progress=0.
	w._production_tick(b)
	var normal:float=Definitions.TICK*Bays.Skills.crew_speed([w.settlers.back()],base.knowledge_domain)*Definitions.BUILDING_TYPES[core.kind].grade
	check(is_equal_approx(b.progress,normal) and is_equal_approx(b.stats.second_progress,normal),"Regular speed on both jobs "+ordinary)
	for id in Definitions.BUILDING_TYPES[b.kind].allowed_recipes:
		if Definitions.RECIPES[id].consumes.any(func(t): return t.good=="steam"):
			check(Bays.select_second(w,b,id) and not Thermal.steam_demand(b).is_empty(),"Steam on job two")
			break

func check_tray(kind:String) -> void:
	var w:=WorldState.new()
	w.research.cheat_unlock_all=true
	w.needs_enabled=false
	var core:=w.place_building(kind,Vector2i(69,110),0,true)
	var site:=Bays.layout(core,"EN")
	var key:=Definitions.FRACTIONATING_TRAY
	var d:Dictionary=Definitions.BUILDING_TYPES[key]
	check(d.grade==1 and d.tech_level==5 and d.allowed_recipes.size()==3,"G1 tray at TL5")
	for good in d.construction_cost: w.stock[good]=d.construction_cost[good]
	check(w.placement_error(key,site.tile,site.rotation).is_empty(),"Install on "+kind)
	check(not w.placement_error(key,core.tile,0).is_empty(),"Reject detached tray")
	var tray:=w.place_building(key,site.tile,site.rotation,true)
	var host:=Node3D.new()
	View.build(host,core,w)
	check_ports(w,core,host,tray,"EN")
	host.free()
	var worker:=SettlerData.new()
	worker.id=w.next_id
	worker.job="Work"
	worker.workplace_id=tray.id
	worker.inside_building=tray.id
	for domain in Bays.Skills.DOMAINS: worker.skills[domain]=4
	w.settlers.append(worker)
	var normal:String=Definitions.BUILDING_TYPES[kind].allowed_recipes[0]
	check(not w.set_recipe(tray,normal),"Reject ordinary refinery orders")
	var cuts:={"heavy":"heavy_oil_fraction","medium":"medium_oil_fraction","light":"light_oil"}
	for target in cuts:
		var id:String="order_looped_"+target+"_fraction"
		for k in Definitions.BUILDING_TYPES:
			check((id in Definitions.BUILDING_TYPES[k].allowed_recipes)==(k==key),"Exclusive target "+id+" at "+k)
		check(w.set_recipe(tray,id) and tray.progress==0,"Switch loop "+id)
		check(not Bays.select_second(w,tray,id),"No second loop")
		var r:Dictionary=Definitions.RECIPES[id]
		check(r.duration==3600 and r.emits.size()==1 and r.emits[0].good=="polluted_exhaust","One hour, toxic exhaust "+id)
		w.stock={"crude_oil":100.}
		w.production_state.clear()
		var pos:=tray.pollution_cell()
		var air:float=w.get_cell(pos).pollution_fields.get("air",0.)
		var before:=tray.batches
		tray.progress=r.duration-1
		w._production_tick(tray)
		check(tray.batches==before and w.stock.crude_oil==100 and w.get_cell(pos).pollution_fields.get("air",0.)==air,"No power, no production")
		w.production_state.electricity=.3
		core.enabled=false
		w._production_tick(tray)
		check(tray.batches==before,"Refinery must be running")
		core.enabled=true
		tray.progress=0
		w._production_tick(tray)
		var expected:float=Definitions.TICK*Bays.Skills.crew_speed([worker],r.knowledge_domain)
		check(is_equal_approx(tray.progress,expected),"Same tray throughput on "+kind+" "+id)
		tray.progress=r.duration-1
		w._production_tick(tray)
		check(tray.batches==before+1 and w.Inventory.quantity(w.stock,"crude_oil")==0 and is_zero_approx(w.production_state.get("electricity",0.)),"Charge once "+id)
		for fraction in cuts:
			check(w.Inventory.quantity(w.stock,cuts[fraction])==(96 if fraction==target else 2),"Yield "+id+" "+fraction)
		var heavy:bool=target=="heavy"
		for stream in [["vacuum_residue",12],["oil_waste",6 if heavy else 10],["sour_water",{"heavy":10,"medium":8,"light":12}[target]]]:
			check(w.Inventory.quantity(w.stock,stream[0])==stream[1],"Recovery stream "+stream[0])
		check(w.get_cell(pos).pollution_fields.get("air",0.)==air+(8 if heavy else 12),"Emit on completion "+id)
