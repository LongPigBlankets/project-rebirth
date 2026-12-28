extends SceneTree

const View=preload("res://scripts/craft_works_view.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
const Orders=preload("res://scripts/production_orders.gd")
const METAL="metal_refinery_g1"
const FACTORY="manufacturing_core_g1"
var baseline:Dictionary={}
const CHEMICAL="chemical_plant_g1"
const CRACKER="petrochemical_plant_g1"
var failures:=0

func check(ok:bool,label:String) -> void:
	if not ok:
		push_error(label)
		failures+=1

func _init() -> void:
	check_site("petroleum_refinery_g1",27,13)
	check_site(CRACKER,16,39)
	check_site(CHEMICAL,8,40)
	check_site(METAL,0,46)
	check_site(FACTORY,0,160)
	quit(int(failures>0))

func check_site(base:String,fans:int,orders:int) -> void:
	check_grade(base,base,fans,orders)
	check_grade(base,base.trim_suffix("_g1")+"_g2",24 if base==CRACKER else fans,orders)

func check_cracker_outlets(parent:Node3D,site:Dictionary,probe:BuildingData) -> void:
	const Contract=preload("res://scripts/asset_contract.gd")
	const Modules=preload("res://scripts/industrial_modules.gd")
	check(site.asset.ends_with("petrochemical_plant_g2.glb") and site.hit_height==59.8,"Dedicated petrochemical G2")
	check(parent.find_children("Rearreceiver*","MeshInstance3D",true,false).size()==4,"Four horizontal tanks")
	check(parent.find_child("Solidsfeeder",true,false)!=null,"Pneumatic solids feeder")
	check(parent.find_children("Separationcolumn*","MeshInstance3D",true,false).size()==4,"Four separation columns")
	# Both generations of G2 firebox use the same deck, recovery housing and stack elevations.
	var heights:={"Furnace":18.16,"Convectionandcatalyst":30.809,"Chimney":58.}
	for prefix in heights:
		var bank:=parent.find_children(prefix+"*","MeshInstance3D",true,false)
		check(bank.size()==4,"Four "+prefix+" assemblies")
		for part in bank:
			check(absf(part.get_aabb().end.y-heights[prefix])<.002,"Retain elevation "+part.name)
			check(View._has_finish(part) and part.material_override.get_shader_parameter("packed_finish"),"Packed surface "+part.name)
	check(site.ports.size()==5,"Five rear pipes")
	for turn in 4:
		probe.quarter_turns=turn
		var size:=probe.footprint()
		var center:=Definitions.tile_center(probe.tile)+Vector3(size.x-1,0,size.y-1)
		var outlets:=Modules.ports(probe)
		for port in outlets:
			var marker:Node3D=parent.find_child("Port_"+port.id,true,false)
			check(marker!=null,"Output marker "+port.id)
			if not marker: continue
			var actual:=center+Contract.rotate_position(marker.position,turn)
			check(actual.distance_to(port.position)<.001,"G2 pipe alignment %s %d"%[port.id,turn])
			check(port.kind=="out" and port.direction==Modules.rotate(Vector2i.UP,turn),"Rear pipe direction")
			check(port.transport=={"pipe_out_1":"gas","pipe_out_2":"gas","pipe_out_3":"liquid","pipe_out_4":"liquid","pipe_out_bulk":"bulk"}[port.id],"Pipe class "+port.id)
	probe.quarter_turns=0
	for id in site.allowed_recipes:
		for item in Definitions.RECIPES[id].produces:
			check(site.ports.any(func(p):return item.good in p.carries and p.transport_class==Definitions.GOODS[item.good].transport_class),"Output for "+item.good)

func check_grade(base:String,kind:String,fans:int,orders:int) -> void:
	var menu=preload("res://scripts/build_catalog.gd")
	var section:String="metallurgy" if base==METAL else "chemistry"
	if base==FACTORY: section="manufacturing"
	check(kind in menu.grouped_buildings()[section],"Menu "+kind)
	var site:Dictionary=Definitions.Catalog.index("buildings")[kind]
	var tier:=3 if base in [METAL,FACTORY] else 4
	if base!=kind: tier=6 if base in [CRACKER,CHEMICAL,FACTORY,"petroleum_refinery_g1"] else 5
	check(site.tech_level==tier,"Tech "+kind)
	check(site.allowed_recipes==Definitions.BUILDING_TYPES[base].allowed_recipes,"Grade parity "+kind)
	var w:=WorldState.new()
	w.needs_enabled=false
	w.research.cheat_unlock_all=true
	var pos:=Vector2i(70,102)
	for x in range(-110,128,5):
		if w.placement_error(kind,pos,0,-1,true).is_empty(): break
		pos=Vector2i(x,-73)
	var b:=w.place_building(kind,pos,0,true)
	if not b:
		check(false,kind+" placement "+w.placement_error(kind,pos,0,-1,true))
		return
	var parent:=Node3D.new()
	View.build(parent,b)
	var mechanisms:Dictionary=parent.get_meta("mechanisms")
	var g2_metal:=kind=="metal_refinery_g2"
	var g2_chemical:=kind=="chemical_plant_g2"
	if g2_chemical:
		check(site.asset.ends_with("chemical_plant_g2.glb") and is_equal_approx(site.hit_height,23.6418),"Dedicated chemical G2")
		var shells:=parent.find_children("Rolledshell*","MeshInstance3D",true,false)
		check(shells.size()==2 and parent.find_child("Tankcrossover",true,false)!=null,"Twin tanks with roof crossing")
		for shell in shells:
			check(shell.get_aabb().size.distance_to(Vector3(14,14.6,14))<.01,"Tank dimensions")
		check(parent.find_children("WindowPane*","MeshInstance3D",true,false).size()>0,"Inset glazing")
		check(parent.find_children("Plateshifter*","MeshInstance3D",true,false).size()==3,"Three press carriages")
	if kind=="petroleum_refinery_g2":
		check(site.asset.ends_with("petroleum_refinery_g2.glb") and site.hit_height==72,"Dedicated petroleum G2")
		check(parent.find_children("Frontprocesstank*","MeshInstance3D",true,false).size()==2,"Twin inlet tanks")
		check(parent.find_children("Chimney*","MeshInstance3D",true,false).size()==2,"Two heaters")
	if g2_metal:
		check(site.asset.ends_with("metal_refinery_g2.glb"),"G2 dedicated mesh")
		check(mechanisms.Dispatchliftinggear.get_blend_shape_count()==1,"Hoist cable payout")
		check(parent.find_children("WindowPane*","MeshInstance3D",true,false).size()==3,"G2 glass roof and bevel")
		for vehicle in ["pickup","lorry"]:
			check(parent.find_child("Dispatch_"+vehicle,true,false)!=null,vehicle+" loading marker")
	if base==FACTORY:
		for port in site.ports:
			var expected=preload("res://scripts/asset_contract.gd").position(port,site.footprint)
			check(mechanisms["Port_"+port.id].position.distance_to(expected)<.001,"Factory inlet "+port.id)
	else:
		check(mechanisms.size()==(7 if g2_metal else 1 if base==METAL else fans+3 if g2_chemical else fans),"Mechanisms "+kind)
	check(parent.find_children("Fandeck*","MeshInstance3D",true,false).size()==(1 if g2_metal or base==CHEMICAL else fans),"Cooler guards")
	for edge in ["west","east"]:
		for end in ["north","south"]:
			var marker:Node3D=parent.find_child("Station_"+edge+"_"+end,true,false)
			var expected:=Vector3(-20 if edge=="west" else 20,1.52,-30 if end=="north" else 30)
			check(marker!=null and marker.position.distance_to(expected)<.001,"Station "+edge+" "+end)
	var probe:=BuildingData.new()
	probe.kind=kind
	probe.tile=b.tile
	if kind=="petrochemical_plant_g2": check_cracker_outlets(parent,site,probe)
	for turn in 4:
		probe.quarter_turns=turn
		check(probe.footprint()==(Vector2i(20,60) if turn%2==0 else Vector2i(60,20)),"Orientation")
		var door:=probe.local_tile(10,-1) if base==CHEMICAL else probe.local_tile(9 if base==METAL else 15,60)
		if base==FACTORY: door=probe.local_tile(1,60)
		check(probe.entrance_tile()==door and door in probe.entry_tiles(),"Staff entrance")
		check(probe.work_tiles().size()==4,"Work standing positions")
	check(b.entrance_tile() in b.entry_tiles() and w.walkable(b.entrance_tile()),"Access")
	var s:=SettlerData.new()
	s.id=w.next_id
	w.next_id+=1
	s.job="Work"
	s.workplace_id=b.id
	s.inside_building=b.id
	s.skills.mechanical=4
	s.skills.chemistry=4
	s.skills.metallurgy=4
	w.settlers.append(s)
	var ids:Array=Definitions.BUILDING_TYPES[kind].allowed_recipes
	check(ids.size()==orders,"Recipe count "+kind)
	var cuts:=0
	var integrated:=0
	var products:Dictionary={}
	for id in ids:
		var r:Dictionary=Definitions.RECIPES[id]
		var original:Dictionary=Definitions.RECIPES[r.production.get("derived_from",id)]
		if base==METAL:
			var stages:Array=r.production.casting
			var mould:Dictionary=Definitions.RECIPES[stages[0]]
			var cooler:Dictionary=Definitions.RECIPES[stages[1]]
			check(mould.building_type.begins_with("casting_mould") and cooler.building_type.begins_with("cooling"),"Standalone sources "+id)
			check(r.duration==mould.duration+cooler.duration and r.consumes==mould.consumes+r.consumes.slice(1) and r.consumes.slice(1).all(func(e): return e.good=="water") and (r.consumes.size()==2)==(cooler.building_type.begins_with("cooling") and r.consumes[0].good=="molten_steel" or cooler.consumes.size()==2) and r.produces==cooler.produces,"Combined casting bill "+id)
		else:
			check(original.building_type!=kind and original.id in Definitions.BUILDING_TYPES[original.building_type].allowed_recipes,"Original order "+id)
		check(not r.production.has("line"),"Self-contained "+id)
		if original.id!=id:
			integrated+=1
			check(original.production.has("line") and original.consumes==r.consumes and original.produces==r.produces and original.production.get("catalyst")==r.production.get("catalyst"),"Integrated bill "+id)
		if base==FACTORY:
			products[r.product_family]=true
			var medical:bool=r.product_family in ["medical_robots","medical_imaging_equipment"] and r.building_type.begins_with("assembly_")
			check((medical or r.production.group in ["Alloys and parts","Machinery","Electronics"]) and r.product_family not in ["chips","diamond"],"Factory scope "+id)
		if base==CHEMICAL:
			var family:String="catalyst" if r.product_family.begins_with("catalyst_") else r.product_family
			products[family]=products.get(family,0)+1
			check((r.production.get("chemical_specialist")=="blending_formulation")==(family in ["cleaning_products","paint","fertiliser"]),"Blending coverage "+id)
			check((r.production.get("chemical_specialist")=="catalyst_preparation")==(family=="catalyst"),"Catalyst coverage "+id)
			check((r.production.get("chemical_specialist")==Definitions.SALTS_ALKALIS)==(family in ["alkali","lithium_salt"]),"Salt and alkali coverage "+id)
			check((r.production.get("chemical_specialist")==Definitions.REACTION_RECOVERY)==(family in ["acid","amine","fluorine","formaldehyde","phosgene","solvent"]),"Reactions and recovery coverage "+id)
			if family=="fertiliser":
				check(r.produces[0].grade in [2,3] and original.building_type=="granulator_g1","Only mineral and advanced fertilisers "+id)
		if base==CRACKER:
			products[r.product_family]=products.get(r.product_family,0)+1
			for t in r.consumes+r.produces:
				check(t.good not in ["crude_oil","light_oil","medium_oil_fraction","heavy_oil_fraction","vacuum_residue","thermoplastic","thermoset_plastic","rubber"],"Excluded route "+id)
		check(w.set_recipe(b,id),"Select "+id)
		w.stock={}
		w.production_state.clear()
		for t in Orders.required(r,b)+([r.production.catalyst] if r.production.has("catalyst") else []):
			if t.good=="steam": Orders.Thermal.add(b,Inventory.key("steam",t.min_grade),t.qty,Orders.Thermal.STEP)
			else: Inventory.add(b.inventory_buffers if t.good=="heat" else w.production_state if t.good in Orders.FLOWS else w.stock,t.good,t.qty,t.min_grade)
		b.progress=0
		w._production_tick(b)
		if base==kind: baseline[id]=b.progress
		else: check(b.progress>0 and is_equal_approx(b.progress,2.0*baseline[id]),"Double speed "+id)
		b.progress=r.duration-1
		var before:=b.batches
		w._production_tick(b)
		check(b.batches==before+1,id+" "+b.status)
		if r.product_family=="light_oil":
			cuts+=1
			check(r.produces.size()==6 and r.emits.size()==1,"Three fractions, three recovery streams and an emission")
		for item in r.produces:
			var got:=Inventory.quantity(w.production_state if item.good in Orders.FLOWS else w.stock,item.good,item.grade,item.grade)
			check(got==item.qty,id+" "+item.good+" output "+str(got))
		if r.product_family=="light_oil":
			check_crude_batch(w,b,r)
	if base==FACTORY:
		for key in ["wire","fastener","moving_parts","electrical_components","motor","integrated_electronics"]:
			check(products.has(key),"Factory order "+key)
	elif base==CRACKER:
		check(integrated>0,"Lines of several machines run inside the plant")
		# Whatever a Reformer makes, with or without neighbours, the plant makes by itself.
		for id in Definitions.BUILDING_TYPES.flow_heater_g1.allowed_recipes:
			if Definitions.RECIPES[id].product_family in ["fuel_gas","olefins","hydrogen"] and Definitions.RECIPES[id].consumes.all(func(line): return line.good!="ethanol"):
				check(Definitions.BUILDING_TYPES[kind].allowed_recipes.any(func(own): return Definitions.RECIPES[own].production.get("derived_from",own)==id),kind+" makes "+id)
		check(products=={"fuel_gas":6,"olefins":6,"hydrogen":12,"aromatics":1,"methanol":2,"solvent":1,"lubricant":1,"methane":4,"ethane":2,"ethanol":2,"carbon_monoxide":2},"Approved recipe families")
	elif base==CHEMICAL:
		check(integrated==14,"Integrated reactor, filter and fertiliser lines")
		check(products=={"acid":4,"alkali":4,"amine":1,"phosgene":1,"formaldehyde":1,"fluorine":1,"catalyst":11,"lithium_salt":4,"solvent":2,"cleaning_products":6,"paint":1,"fertiliser":4},"Chemical plant scope")
	elif base==METAL:
		check(integrated==0,"Core casting orders")
		check(ids.all(func(id):return Definitions.RECIPES[id].production.group=="Metals"),"Only metals")
	else:
		check(cuts==5,"Five crude splits")
	b.operation_working=false
	View.sync(parent,b,.33)
	if base==FACTORY:
		check(is_equal_approx(mechanisms.Liftplatform1.position.y,mechanisms.Port_infeed_1.position.y),"Idle lift")
		b.operation_working=true
		View.sync(parent,b,7.0)
		check(mechanisms.Liftplatform1.position.y>5 and mechanisms.Liftplatform2.position.y<14,"Lift travel")
		check(mechanisms.Tray1_0.position.is_equal_approx(mechanisms.Liftplatform1.position),"Lift holds load")
		View.sync(parent,b,5.6)
		check(mechanisms.Liftplatform1.position.is_equal_approx(mechanisms.LiftStop_1.position),"Upper stop")
		View.sync(parent,b,4.)
		check(mechanisms.Tray1_0.position.z<mechanisms.LiftStop_1.position.z,"Conveyor travel")
		var paused:Vector3=mechanisms.Tray1_0.position
		b.operation_working=false
		View.sync(parent,b,1.)
		check(paused==mechanisms.Tray1_0.position,"Paused transport")
		parent.free()
		print(kind," orders ",ids.size()," failures ",failures)
		return
	if base==METAL: check(not mechanisms.LiquidMetal.visible,"Idle channel")
	else:
		for fan in mechanisms.values(): check(absf(fan.rotation.y)<.001,"Idle cooling")
	b.operation_working=true
	View.sync(parent,b,.33)
	if g2_metal:
		View.sync(parent,b,2.82)
		check(mechanisms.Dispatchspreader.position.is_equal_approx(Vector3(-3.84,0.,0.)),"Crossing fully raised")
		View.sync(parent,b,3.15)
		check(is_equal_approx(mechanisms.Dispatchspreader.position.y,-2.4),"Lower only over lane")
		check(is_equal_approx(mechanisms.Dispatchspreader.position.x,-7.68),"Pickup reach")
		check(is_equal_approx(mechanisms.Dispatchliftinggear.position.x,-7.68),"Trolley follows sling")
		for key in mechanisms:
			if key.begins_with("Aircoolerrotor"): check(absf(mechanisms[key].rotation.y)>.01,"G2 fan turning")
	if base==METAL: check(mechanisms.LiquidMetal.visible,"Working channel")
	else:
		for fan in mechanisms.values():
			if fan.name.begins_with("Aircoolerrotor"): check(absf(fan.rotation.y)>.01,"Active cooling")
	if g2_chemical:
		View.sync(parent,b,12.27)
		for part in mechanisms.values():
			if part.name.begins_with("Plateshifter"):
				check(is_equal_approx(part.position.z,44.4),"Shifter reaches far end of track")
		b.operation_working=false
		View.sync(parent,b,3.)
		b.operation_working=true
		View.sync(parent,b,12.6)
		for part in mechanisms.values():
			if part.name.begins_with("Plateshifter"):
				check(part.position.is_equal_approx(part.get_meta("home")),"Shifter pauses and returns")
	parent.free()
	print(kind," orders ",ids.size()," failures ",failures)

# Run the actual 10- and 20-crude batches so fractional streams cannot
# silently round away or change with refinery grade.
func check_crude_batch(w,b,r:Dictionary) -> void:
	var expected:Dictionary={
		"Heavy cut":[60,20,20,1,2,3,1],
		"Medium cut":[20,60,20,2,3,2,2],
		"Light cut":[20,20,60,2,3,2,2],
		"Advanced medium cut":[5,85,10,4,6,4,6],
		"Advanced light cut":[5,10,85,4,6,6,6],
	}
	var amounts:Array=expected[r.production.label]
	var goods:=["heavy_oil_fraction","medium_oil_fraction","light_oil","oil_waste","vacuum_residue","sour_water"]
	w.stock={"crude_oil":100.}
	var pos:Vector2i=b.pollution_cell()
	var air:float=w.get_cell(pos).pollution_fields.get("air",0.)
	for i in int(100/r.consumes[0].qty):
		b.progress=r.duration-1
		w._production_tick(b)
	check(is_zero_approx(Inventory.quantity(w.stock,"crude_oil")),r.id+" crude consumed")
	for i in goods.size():
		check(is_equal_approx(Inventory.quantity(w.stock,goods[i]),amounts[i]),r.id+" per 100 crude "+goods[i])
	check(is_equal_approx(w.get_cell(pos).pollution_fields.get("air",0.)-air,amounts[-1]),r.id+" air pollution")
