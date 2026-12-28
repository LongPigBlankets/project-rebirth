extends RefCounted
const Casting=preload("res://scripts/refinery_casting.gd")
## Keep Blender pivots. WorldView supplies a SnapshotRecord, previews use BuildingData.
static var surface:StandardMaterial3D
static var glass:StandardMaterial3D
static var basin:StandardMaterial3D
static var refinery_liquids:Dictionary={}
static var drawing_water:ShaderMaterial
const ROLL_SPEEDS := [0.5, -0.625, -0.75, 1.0]

static func _refinery_liquid(thickener:bool) -> ShaderMaterial:
	if not refinery_liquids.has(thickener):
		var liquid:=ShaderMaterial.new()
		liquid.shader=preload("res://shaders/refinery_liquid.gdshader")
		liquid.set_shader_parameter("thickener",thickener)
		refinery_liquids[thickener]=liquid
	return refinery_liquids[thickener]

# The industrial exporters reserve UV0 for physical finish data. Glass,
# crop templates and imported cargo keep their dedicated surfaces instead.
static func _has_finish(part:MeshInstance3D) -> bool:
	return part.mesh!=null and part.mesh.get_surface_count()>0 and (part.mesh.surface_get_format(0) & Mesh.ARRAY_FORMAT_TEX_UV)!=0

static func _well_finish(key:String,aged:bool,packed_finish:bool=false) -> Material:
	if key.begins_with("WindowPane"): return glass
	return preload("res://scripts/industrial_surface.gd").for_mesh(key,aged,packed_finish)

# Keep working machinery shared with the intact plant. Only the failed
# structures and the vegetation are replaced when each repair completes.
static func _valley_damage(model:Node3D,core:bool) -> void:
	var remove:=["Recessedsashes","Stoneandconcretereveals","WindowPane"]
	if core:
		remove.append_array(["Controlroom*","Gridtransformer*","Exhaustchimney13","Exhausttransition8413",
			"Exhausttransition22513","Exhaustbypassandheatrecovery","Servicerackeastrun","Tankstair31","Waterstorage31"])
	else:
		remove.append_array(["Filterhall*","Hallflue*","Washcircuit*","Aircoolerrotor*","Fandeck*"])
	for pattern in remove:
		for mesh in model.find_children(pattern,"MeshInstance3D",true,false): mesh.free()
	var asset:PackedScene=load("res://assets/buildings/valley_power/valley_power_g1.glb" if core else "res://assets/buildings/valley_scrubber/valley_scrubber_g1.glb")
	model.add_child(asset.instantiate())

static func _overgrowth(parent:Node3D,core:bool) -> void:
	var asset:PackedScene=load("res://assets/buildings/power/valley_power_growth.glb" if core else "res://assets/buildings/power/valley_scrubber_growth.glb")
	var plants:=asset.instantiate()
	parent.add_child(plants)
	for mesh in plants.find_children("*","MeshInstance3D",true,false):
		var limits:Vector2=preload("res://scripts/restoration_view.gd").RANGES[mesh.name.get_slice("_",1)]
		mesh.visibility_range_begin=limits.x
		mesh.visibility_range_end=limits.y
		mesh.visibility_range_begin_margin=0.
		mesh.visibility_range_end_margin=0.
		mesh.set_meta("foliage",true)

# Fit receivers from the current layout, including after loading a saved game.
static func _receivers(model:Node3D,b,world) -> void:
	var factory=preload("res://scripts/manufacturing_bays.gd")
	var fitted:Dictionary=factory.blocks(world,b.id) if world!=null else {}
	for bay in factory.Bays.BAYS:
		var workshop=fitted.get(bay)
		var wide:bool=workshop!=null and workshop.kind==Definitions.POWER_ELECTRICS and not workshop.under_construction
		var side:String=("west" if bay[0]=="W" else "east")+("north" if bay[1]=="N" else "south")
		var unused:="Regular" if wide else "Wide"
		for key in [unused+side,"Panel"+unused+bay,"WindowPane"+unused+bay]:
			model.find_child(key,true,false).free()

static func build(parent:Node3D,b,world=null) -> void:
	if surface==null:
		surface=StandardMaterial3D.new()
		surface.vertex_color_use_as_albedo=true
		surface.roughness=.69
		glass=StandardMaterial3D.new()
		glass.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
		glass.albedo_color=Color(.53,.71,.77,.18)
		glass.roughness=.24
		basin=surface.duplicate()
		basin.roughness=.32
		basin.metallic=.08
	var asset:String=Definitions.BUILDING_TYPES[b.kind].asset
	# Upgraded equipment follows the host grade and retains the same orders.
	if world!=null and (b.kind in Definitions.METAL_ATTACHMENTS or b.kind in Definitions.REFINERY_LINES or b.kind in Definitions.PETROCHEMICAL_ATTACHMENTS or b.kind in ["solvent_recovery",Definitions.EXTRUSION,Definitions.POLYMER_HEAT]):
		var core=world.get_building(int(b.stats.get("refinery_core",-1)))
		if core!=null and core.kind in ["metal_refinery_g2","petroleum_refinery_g2","petrochemical_plant_g2","polymer_works_g2"]:
			asset=asset.trim_suffix("_g1.glb")+"_g2.glb"
	bind_model(parent,b,load(asset).instantiate(),world)

# Staged asset reviews use the same finish, coupling and working-state logic.
static func bind_model(parent:Node3D,b,model:Node3D,world=null) -> void:
	var damaged:bool=b.stats.get("yard","")=="valley_power" and (b.under_construction or b.stats.has("derelict"))
	if damaged: _valley_damage(model,b.kind in Definitions.GAS_POWER_PLANTS)
	if b.kind in Definitions.MANUFACTURING_CORES: _receivers(model,b,world)
	if b.kind in Definitions.METAL_REFINERIES:
		Casting.fit(model,b,world)
		if model.has_meta("casting"): parent.set_meta("casting",model.get_meta("casting"))
	parent.add_child(model)
	# East bays turn 180 degrees to put the coupling on the left.
	# Undo the depth reversal so both yards face the refinery front.
	if (b.kind in Definitions.METAL_ATTACHMENTS or b.kind in Definitions.PROCESS_ATTACHMENTS) and b.stats.get("bay","").begins_with("E"):
		model.transform=Transform3D(Basis.FLIP_Z,Vector3.ZERO)*model.transform
	if b.kind in Definitions.FACTORY_ATTACHMENTS and preload("res://scripts/manufacturing_bays.gd").mirror_depth(b.stats.get("bay","WN")):
		model.transform=Transform3D(Basis.FLIP_Z,Vector3.ZERO)*model.transform
	if not damaged and b.kind in [Definitions.TURBINE_BLOCK,Definitions.HEAT_RECOVERY,Definitions.EXHAUST_TREATMENT] and b.stats.has("bay"):
		# Return meshes use plant-local coordinates. Undo the bay translation
		# and the half-turn for the two west bays.
		var bay:String=b.stats.bay
		var west:=bay.begins_with("W")
		var offset:=Vector3(-40 if west else 40,0,-30 if bay.ends_with("N") else 30)
		var routes:Node3D=load("res://assets/buildings/gas_turbine_returns/gas_turbine_returns_g1.glb").instantiate()
		routes.transform=Transform3D(Basis(Vector3.UP,PI if west else 0.),offset).affine_inverse()
		for branch in routes.find_children("*","MeshInstance3D",true,false):
			if branch.name!="Return"+bay: branch.free()
		model.add_child(routes)
		var normal:=[routes]
		if b.kind==Definitions.HEAT_RECOVERY:
			var upper:Node3D=load("res://assets/buildings/upper_ducts/upper_ducts_g1.glb").instantiate()
			upper.transform=routes.transform
			for branch in upper.find_children("*","MeshInstance3D",true,false):
				if branch.name!="Upper"+bay: branch.free()
			model.add_child(upper)
			normal.append(upper)
		if bay.ends_with("N"):
			var bypass:Node3D=load("res://assets/buildings/diverted_ducts/diverted_ducts_g1.glb").instantiate()
			bypass.transform=routes.transform
			for branch in bypass.find_children("*","MeshInstance3D",true,false):
				if branch.name!="Low"+bay and not (b.kind==Definitions.HEAT_RECOVERY and branch.name=="High"+bay):
					branch.free()
			model.add_child(bypass)
			parent.set_meta("normal_routes",normal)
			parent.set_meta("diverted_routes",bypass)
			_route_exhaust(parent,b)
	if not damaged and b.kind in Definitions.GAS_POWER_PLANTS:
		var generator:Node3D=load("res://assets/buildings/stack_generator/stack_generator_g1.glb").instantiate()
		# Resolve the old branches before adding the replacement geometry.
		var original:=[]
		var inlets:=["Exhausttransition8413","Exhausttransition22513"]
		if b.kind=="gas_power_plant_g2":
			# The single north discharge already meets the generator collector.
			for key in inlets: generator.find_child(key,true,false).free()
			inlets=["Rearstackinlet"]
		for key in inlets+["Exhaustbypassandheatrecovery","Servicerackeastrun"]:
			original.append(model.find_child(key,true,false))
		parent.set_meta("stack_services",original)
		parent.set_meta("rear_stack",model.find_child("Exhaustchimney13",true,false))
		model.add_child(generator)
		parent.set_meta("stack_generator",generator)
		_stack(parent,b)
	var parts:Dictionary={}
	for part in model.find_children("*","MeshInstance3D",true,false):
		var key:=String(part.name)
		part.material_override=_well_finish(key,b.kind=="oil_g1",_has_finish(part))
		if b.kind in Definitions.PROCESS_ATTACHMENTS:
			if key.begins_with("PowderGrain") or key=="Powderimpact":
				if not parts.has("powder_feed"): parts.powder_feed=[]
				parts.powder_feed.append(part)
				part.visible=false
			if b.kind=="cracking_coking" and (key=="Beltflights1" or (key.begins_with("Coker") and key!="Cokergallery")):
				parts[key]=part
				if key=="Cokerpayload": part.visible=false
			if key in ["Rotarykiln","Kilnpinion","Burnerports"] or key.begins_with("Compressorcoupling") or key.begins_with("Pumpcoupling"):
				parts[key]=part
			if b.kind==Definitions.RUBBER_CURING:
				if key.match("Ringram?") or key.match("Dieshuttle?") or key in ["Beltcleats","Sheetcarriage"] or key.begins_with("Transitbundle") or key.ends_with("swingguide") or key.match("Hallpress?") or key.match("Calender?drum?") or key.match("Calender?guide?"):
					parts[key]=part
			if b.kind==Definitions.EXTRUSION:
				if key=="Basinwatersurface":
					if not drawing_water:
						drawing_water=_refinery_liquid(false).duplicate()
						drawing_water.set_shader_parameter("surface_alpha",.46)
					part.material_override=drawing_water
					part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				if key=="Basinreturnjet": part.visible=false
				if key.begins_with("Drawroll") or key.ends_with("shaftcoupling") or key in ["Basinwatersurface","Basinreturnjet"]:
					parts[key]=part
			if b.kind==Definitions.POLYMER_HEAT and key in ["Thermalcore","Thermalreveal"]:
				# Stored heat stays visible when the circulation drives pause.
				var glow:=StandardMaterial3D.new()
				glow.albedo_color=Color("fff0c8") if key=="Thermalcore" else Color("de5310")
				glow.emission_enabled=true
				glow.emission=glow.albedo_color
				glow.emission_energy_multiplier=4.0 if key=="Thermalcore" else 1.65
				part.material_override=glow
			if key=="Burnerports":
				var lit:=StandardMaterial3D.new()
				lit.albedo_color=Color("fc843a")
				lit.emission_enabled=true
				lit.emission=Color("ff590e")
				part.material_override=lit
				part.visible=false
		if b.kind in Definitions.JOB_ATTACHMENTS or b.kind==Definitions.SCRUBBER or b.kind in Definitions.INDUSTRIAL_CORES or b.kind in Definitions.POWER_ATTACHMENTS:
			if damaged:
				part.material_override=glass if key=="WindowPane" else preload("res://scripts/valley_finish.gd").for_mesh(key,b.kind in Definitions.GAS_POWER_PLANTS)
				part.set_meta("ruin_finish",true)
			if b.kind in Definitions.METAL_ATTACHMENTS:
				if key.begins_with("Agitatedleach"): part.material_override=_well_finish("PolishedLids",false,_has_finish(part))
				if key in ["Thickenerliquor","Settlerliquor"]:
					part.material_override=_refinery_liquid(key=="Thickenerliquor")
					part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
					parts[key]=part
				if key=="Platingbathsolution": part.material_override=basin
				if key in ["Slurrysweep","Platingbathsurface","PressheadWest","PressheadEast"] or key.begins_with("CathodeNorth") or key.begins_with("CathodeSouth") or key.begins_with("Robothandler"):
					parts[key]=part
					if key=="Platingbathsurface": part.visible=false
			if b.kind==Definitions.CONDITIONER and key.begins_with("FuelShell"):
				parts[key]=part
			if b.kind in Definitions.MANUFACTURING_CORES and (key.begins_with("Liftplatform") or key.begins_with("Lathespindle") or key.begins_with("Tray")):
				parts[key]=part
			if (b.kind==Definitions.FORMING_DRAWING and key.begins_with("Movingplaten")) or (b.kind=="chemical_plant_g2" and key.begins_with("Plateshifter")):
				part.set_meta("home",part.position)
				parts[key]=part
			if b.kind==Definitions.FORMING_DRAWING and (key.begins_with("Drawingcapstan") or key.begins_with("Wirereel") or key.begins_with("Millroller") or key=="Millflywheel"):
				parts[key]=part
			if b.kind==Definitions.POWER_ELECTRICS and (key.begins_with("Coppermandrel") or key=="Transformeronshippingskid"):
				parts[key]=part
			if b.kind==Definitions.MECHANICAL_ASSEMBLY and key=="Indexingtable": parts[key]=part
			if b.kind==Definitions.MACHINING and (key=="Vesselturningshell" or "Lathespindle" in key): parts[key]=part
			if key.begins_with("Aircoolerrotor"): parts[key]=part
			if key.begins_with("Powershaft") or key.begins_with("Blockshaft"): parts[key]=part
			if b.kind=="metal_refinery_g2" and key in ["Dispatchliftinggear","Dispatchspreader"]:
				parts[key]=part
			if key in ["Ladlecarriage","Chargeload"]:
				parts[key]=part
				var datum:Node3D=model.find_child("LadleStroke" if key=="Ladlecarriage" else "ChargeStep",true,false)
				part.set_meta("travel",datum.position)
			# Power exhaust ducts also use ReturnES and ReturnWS. Only the
			# refinery versions carry molten metal and follow the pour cycle.
			if key=="LiquidMetal" or (key in Casting.STREAMS and (b.kind in Definitions.METAL_REFINERIES or b.kind in Definitions.METAL_ATTACHMENTS)):
				var melt:=StandardMaterial3D.new()
				melt.albedo_color=Color("ff8425")
				melt.emission_enabled=true
				melt.emission=Color("ff5810")
				part.material_override=melt
				part.visible=false
				parts[key]=part
			continue
		if b.kind in Definitions.PROCESS_EQUIPMENT:
			var mechanism:=key.trim_suffix("Twin")
			part.material_override=basin if mechanism in ["Settledwater","Slurry"] else _well_finish(key,false)
			if mechanism in ["Agitator","Needlehot","Needlecold","Rakebridge","Glow","Meter","Impeller"]:
				parts[key]=part
			continue
		if b.kind=="data_centre_g1":
			if key.begins_with("Rack"):
				if not parent.has_meta("rack_lights"):
					var leds:=ShaderMaterial.new()
					leds.shader=preload("res://shaders/server_rack.gdshader")
					parent.set_meta("rack_lights",leds)
				part.material_override=parent.get_meta("rack_lights")
			if key.match("Fan?_?_?"): parts[key]=part
			continue
		if b.kind in Definitions.WASTE_TREATMENT or b.kind in Definitions.MAINTENANCE_CENTRES:
			if key in ["Feedroller","Rotaryscreen","Compostshaft0","Compostshaft1","Oilpumpcoupling",
					"Hosereel","Slings","Gearbox","Diagnosticturntable"] or key.begins_with("Testrobot") or key.trim_prefix("Roof") in ["Overheadcrane","Winch","Liftinghook"]:
				parts[key]=part
				part.set_meta("home",part.position)
			continue
		if b.kind in Definitions.WATER_TREATMENT:
			if key=="Settledwater": part.material_override=basin
			if key in ["Clarifierrake","Pressfollower","Airplumes"]:
				parts[key]=part
				part.set_meta("home",part.position)
				if key=="Airplumes": part.visible=false
			continue
		if b.kind in Definitions.WELLHEADS:
			if key in ["PitmanL","PitmanR","Crosshead","Walkingbeam","Counterweights","Polishedrod","Bridle","Rodclamp","Wellheadvalve"]:
				parts[key]=part
				part.set_meta("home",part.position)
			continue
		if b.kind in Definitions.HANGARS:
			if key in ["Travellinghook","Inspectionlamp","Woodpropeller","PropellerL","PropellerR"] or key.begins_with("Dronerotor"):
				parts[key]=part
				part.set_meta("home",part.position)
			continue
		if b.kind=="marine_g1":
			if key.trim_prefix("Forward") in ["Portalcrane","Overheadcrane","Operatorcab","Winch","Liftinghook","Containerspreader"]:
				parts[key]=part
				part.set_meta("home",part.position)
			continue
		if b.kind in Definitions.GARAGES or b.kind in Definitions.RAIL_WORKS:
			if key in ["Overheadcrane","Winch","Liftinghook","Liftarms"] or key.begins_with("HoistedPickup") or (key.begins_with("Robot") and not key.ends_with("base")):
				parts[key]=part
				part.set_meta("home",part.position)
			continue
		if key=="Discharge": part.visible=false
		if key in ["Gatewheel","Risingstem","Discharge"] or key.begins_with("Woolroll") or key in ["Screwplaten","Feltroller1","Feltroller2","Panelcutter"] or key.begins_with("Dryerroll") or key in ["Circularsaw","Bindingplaten","Chipperdrive","Finishedreel","Feeddrum"] or key.begins_with("Reed") or key.begins_with("Clothtakeup") or key in ["Feedroll","Flywheel","Cuttingcarriage","Liftcradle","Vatpaddle","Tanningdrum","Drivepinion"]:
			parts[key]=part
			part.set_meta("home",part.position)
	if b.kind==Definitions.RUBBER_CURING: _rubber_motion(parts,0.)
	if parts.has("Beltflights1") or parts.has("powder_feed") or b.kind in [Definitions.FORMING_DRAWING,Definitions.ELECTRONICS_ASSEMBLY,Definitions.ROBOTICS_AUTOMATION,Definitions.BLENDING_FORMULATION,Definitions.CATALYST_PREPARATION,Definitions.REACTION_RECOVERY,Definitions.FRACTIONATING_TRAY,"manufacturing_core_g2"]:
		var transfer:AnimationPlayer=model.find_child("AnimationPlayer",true,false)
		transfer.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		transfer.play(&"Scene")
		transfer.seek(0.,true)
		parts.transfer=transfer
	if b.kind in Definitions.MANUFACTURING_CORES:
		for lane in [1,2]:
			for marker in ["Port_infeed_","LiftStop_","Receiver_"]:
				var name:String=marker+str(lane)
				parts[name]=model.find_child(name,true,false)
		for marker in model.find_children("Port_belt_out_*","Node3D",true,false):
			parts[String(marker.name)]=marker
		_factory_motion(parts,0.)
	preload("res://scripts/process_couplings.gd").fit(model,b.kind)
	if damaged: _overgrowth(parent,b.kind in Definitions.GAS_POWER_PLANTS)
	parent.set_meta("mechanisms",parts)
	parent.set_meta("mechanisms_time",0.0)
	if b.kind==Definitions.CONDITIONER: _fuel_tanks(parent,b)

static func _route_exhaust(parent:Node3D,b) -> void:
	var diverted:bool=b.stats.get("divert_exhaust",false)
	var connected:bool=not b.stats.get("core_wrecked",false)
	parent.get_meta("diverted_routes").visible=connected and diverted
	for route in parent.get_meta("normal_routes"): route.visible=connected and not diverted

static func _stack(parent:Node3D,b) -> void:
	var fitted:bool=b.stats.get("stack_generator",false)
	parent.get_meta("rear_stack").visible=not fitted
	for part in parent.get_meta("stack_services"): part.visible=not fitted
	parent.get_meta("stack_generator").visible=fitted

static var bare_shell:StandardMaterial3D

static func _fuel_tanks(parent:Node3D,b) -> void:
	var blend:Dictionary=b.stats.get("fuel_blend",{})
	if parent.has_meta("tank_load") and parent.get_meta("tank_load")==blend: return
	parent.set_meta("tank_load",blend.duplicate())
	# Grades share transport paint. Rank distinct goods by their combined
	# contribution, using the good ID on a tie.
	var amounts:={}
	for token in blend:
		var good:=preload("res://scripts/graded_inventory.gd").good(token)
		amounts[good]=amounts.get(good,0.)+blend[token]
	var ranked:=amounts.keys()
	ranked.sort_custom(func(a,c): return amounts[a]>amounts[c] or (amounts[a]==amounts[c] and a<c))
	if bare_shell==null:
		bare_shell=StandardMaterial3D.new()
		bare_shell.albedo_color=Color("8197a7")
		bare_shell.metallic=.24
	var parts:Dictionary=parent.get_meta("mechanisms")
	for i in 2:
		var shell:MeshInstance3D=parts["FuelShell"+str(i+1)]
		shell.material_override=bare_shell if ranked.is_empty() else preload("res://scripts/goods_loads.gd").tank_paint(ranked[mini(i,ranked.size()-1)])

static func _factory_motion(parts:Dictionary,t:float) -> void:
	# Alternate the lifts. Each tray stays on its rollers until the platform
	# reaches the upper stop, then follows the belt into the enclosed receiver.
	const CYCLE:=25.2
	const DWELL:=3.0
	for lane in [1,2]:
		var clock:float=t+(lane-1)*CYCLE*.5
		var phase:=fposmod(clock,CYCLE)
		var inlet:Vector3=parts["Port_infeed_%d"%lane].position
		var top:Vector3=parts["LiftStop_%d"%lane].position
		var receiver:Vector3=parts["Receiver_%d"%lane].position
		var lift:Node3D=parts["Liftplatform%d"%lane]
		var rise:=smoothstep(DWELL,CYCLE*.5,phase)-smoothstep(CYCLE*.5+DWELL,CYCLE,phase)
		lift.position.y=lerpf(inlet.y,top.y,rise)
		if not parts.has("transfer"):
			parts["Lathespindleandturning%d"%(lane-1)].rotation.x=TAU*t/1.2
		for i in 3:
			var tray:Node3D=parts["Tray%d_%d"%[lane,i]]
			var age:=fposmod(clock,CYCLE)+i*CYCLE
			if age<DWELL:
				tray.position=(inlet+Vector3.FORWARD*1.12).lerp(lift.position,age/DWELL)
			elif age<CYCLE*.5:
				tray.position=lift.position
			else:
				tray.position=top.lerp(receiver+Vector3.FORWARD*3.,(age-CYCLE*.5)/(CYCLE*2.5))

static func _advance_transfer(parts:Dictionary,delta:float) -> float:
	# Drive the whole discharge sequence from the workshop clock, including after a pause.
	var transfer:AnimationPlayer=parts.transfer
	var duration:=transfer.current_animation_length
	var t:=fposmod(transfer.current_animation_position+delta,duration)
	transfer.seek(t,true)
	return TAU*t/duration

static func _forming_motion(parts:Dictionary,delta:float) -> void:
	var phase:=_advance_transfer(parts,delta)
	for i in 2:
		var platen:Node3D=parts["Movingplaten"+str(i+1)]
		var stroke:=smoothstep(.05,.95,.5-.5*cos(phase*3.+i*PI))
		platen.position=platen.get_meta("home")-Vector3.UP*stroke*(1.31 if i==0 else .59)
		parts["Millroller"+str(i)].rotation.x=(1 if i else -1)*phase*4.
		parts["Wirereel"+str(i+1)].rotation.x=(1 if i else -1)*phase*2.
	parts.Millflywheel.rotation.x=phase*4.
	for i in 4: parts["Drawingcapstan0"+str(i)].rotation.y=phase*4.

# A new folded pack enters every six seconds. Each of the six meshes follows
# the same path from the folder, through the lift, into the core's covered intake.
static func _rubber_motion(parts:Dictionary,t:float) -> void:
	const BOTTOM:=.414
	const TOP:=7.52
	const LIFT_X:=-5.21
	const PERIOD:=6.
	const PITCH:=.52
	const SPEED:=10.*PITCH/PERIOD
	var cycle:=fposmod(t+2.3,PERIOD)
	# Let the previous load clear the table before lowering it. The next
	# pack is fully on the carriage before it rises to the export belt.
	var height:=lerpf(BOTTOM,TOP,1.-smoothstep(.18,1.44,cycle)+smoothstep(2.23,3.65,cycle))
	parts.Sheetcarriage.position.y=height-TOP
	parts.Beltcleats.position.x=fposmod(t*SPEED,PITCH)
	for i in 6:
		var load:Node3D=parts["Transitbundle"+str(i)]
		var age:=fposmod(t+2.3+i*PERIOD,6.*PERIOD)
		var centre:=Vector3(LIFT_X,BOTTOM,5.74*maxf(0.,1.-age/2.23))
		if age>=3.65:
			centre.x+=(age-3.65)*SPEED
			centre.y=TOP
		elif age>=2.23:
			centre.y=height
		# The instanced rack mesh has a 32 cm skid offset in local space.
		# Form and withdraw each stack inside its respective hood.
		var fraction:=maxf(.01,smoothstep(0.,.19,age)*(1.-smoothstep(35.52,36.,age)))
		load.scale=Vector3(1.,fraction,1.)
		load.position=centre-Vector3.UP*(.32*fraction)
	var phase:=t*TAU/4.
	if parts.has("Ringram0"):
		for i in 3:
			var stroke:=fposmod(t+i*2.+1.,PERIOD)
			parts["Ringram"+str(i)].position.y=-4.37*(smoothstep(.5,1.85,stroke)-smoothstep(2.7,4.05,stroke))
			parts["Dieshuttle"+str(i)].position.x=3.41*(smoothstep(4.25,5.05,stroke)-smoothstep(5.16,5.99,stroke))
		for i in 6:
			parts["Aircoolerrotor"+str(i)].rotation.y=t*TAU
	for i in 5:
		parts["Hallpress"+str(i)].position.y=5.08-.694*(1.-cos(phase+i*.66))
	for line in 2:
		var prefix:="Calender"+str(line+1)
		for i in 4:
			parts[prefix+"drum"+str(i)].rotation.z=phase*(-2. if i%2==0 else 2.)
		for i in 2:
			parts[prefix+"guide"+str(i)].rotation.z=phase*(3. if i==0 else -3.)
		parts["Folder"+str(line)+"swingguide"].rotation.z=-.26*sin(phase*2.)

static func sync(parent:Node3D,b,delta:float,world=null) -> void:
	if not parent.has_meta("mechanisms"): return
	if parent.has_meta("stack_generator"): _stack(parent,b)
	if parent.has_meta("diverted_routes"): _route_exhaust(parent,b)
	if b.kind==Definitions.CONDITIONER:
		_fuel_tanks(parent,b)
		return
	if delta<=0: return
	var working:bool=b.operation_working and b.enabled and not b.under_construction and b.hp>0
	if b.kind in Definitions.PROCESS_ATTACHMENTS:
		var equipment:Dictionary=parent.get_meta("mechanisms")
		if equipment.has("powder_feed"):
			# Pause the mixer in place, but never leave salt suspended in midair.
			var feeding:bool=working and b.condition>0 and b.mode=="production"
			if equipment.powder_feed[0].visible!=feeding:
				for batch in equipment.powder_feed: batch.visible=feeding
			if feeding: _advance_transfer(equipment,delta)
			return
		if b.kind==Definitions.EXTRUSION:
			equipment.Basinreturnjet.visible=working and b.condition>0 and b.mode=="production"
		if equipment.has("Burnerports"): equipment.Burnerports.visible=working and b.condition>0 and b.mode=="production"
	if (b.kind in Definitions.MANUFACTURING_SITES or b.kind in Definitions.PROCESS_CORES or b.kind in Definitions.PROCESS_ATTACHMENTS) and (b.condition<=0 or b.mode!="production"): return
	if b.kind in Definitions.METAL_REFINERIES or b.kind in Definitions.METAL_ATTACHMENTS:
		working=working and b.condition>0 and b.mode=="production"
		var metal:Dictionary=parent.get_meta("mechanisms")
		if metal.has("LiquidMetal"):
			metal.LiquidMetal.visible=working
			Casting.sync(parent,b,world,metal,working)
			if b.kind in Casting.HOT_BAYS:
				Casting.animate_transfer(metal,float(parent.get_meta("mechanisms_time"))+(delta if working else 0.),working)
		if metal.has("Platingbathsurface"): metal.Platingbathsurface.visible=working
	if b.kind in Definitions.LIQUID_VALVES:
		parent.get_meta("mechanisms").Discharge.visible=working
	if b.kind=="oil_g2" and not working:
		parent.get_meta("mechanisms").Wellheadvalve.rotation.y=0
	var treatment:=""
	if b.kind in Definitions.WATER_TREATMENT:
		var train:Dictionary=parent.get_meta("mechanisms")
		if working: treatment=Definitions.cached_recipe(b.kind,b.current_recipe).production.get("label","")
		var pressing:=treatment=="Press ordinary sludge"
		if not pressing: train.Pressfollower.position=train.Pressfollower.get_meta("home")
		if train.has("Airplumes"):
			train.Airplumes.visible=treatment in ["Biological treatment","Nutrient-assisted treatment"]
	if not working:
		if b.kind=="data_centre_g1": parent.get_meta("rack_lights").set_shader_parameter("activity",-1.)
		return
	if b.kind==Definitions.RUBBER_CURING:
		var rubber_time:=fposmod(float(parent.get_meta("mechanisms_time"))+delta,36.)
		parent.set_meta("mechanisms_time",rubber_time)
		_rubber_motion(parent.get_meta("mechanisms"),rubber_time)
		return
	if b.kind==Definitions.POWER_ELECTRICS:
		# One skid spans both tracks. Hold at either end of the six-second cycle.
		var electrical:Dictionary=parent.get_meta("mechanisms")
		var clock:=fposmod(float(parent.get_meta("mechanisms_time"))+delta,6.)
		parent.set_meta("mechanisms_time",clock)
		for spindle in [electrical.Coppermandrel1,electrical.Coppermandrel2]:
			spindle.rotation.y=clock*PI
		electrical.Transformeronshippingskid.position.x=lerpf(7.3,21.98,smoothstep(23./24.,5.,clock))
		return
	if b.kind in [Definitions.ELECTRONICS_ASSEMBLY,Definitions.ROBOTICS_AUTOMATION,Definitions.BLENDING_FORMULATION,Definitions.CATALYST_PREPARATION,Definitions.REACTION_RECOVERY,Definitions.FRACTIONATING_TRAY]:
		_advance_transfer(parent.get_meta("mechanisms"),delta)
		return
	if b.kind==Definitions.FORMING_DRAWING:
		_forming_motion(parent.get_meta("mechanisms"),delta)
		return
	var t:=fposmod(float(parent.get_meta("mechanisms_time"))+delta,3.6*7.0)
	parent.set_meta("mechanisms_time",t)
	var parts:Dictionary=parent.get_meta("mechanisms")
	var phase:=TAU*t/3.6
	if b.kind==Definitions.EXTRUSION:
		# Blender's roll axis +Y becomes -Z in Godot. The submerged guides
		# contact the underside of the tow, so they turn the other way.
		var clock:=fposmod(float(parent.get_meta("draw_clock",0.0))+delta,8.0)
		parent.set_meta("draw_clock",clock)
		for i in ROLL_SPEEDS.size():
			parts["Drawroll"+str(i)].rotation.z=-TAU*clock*ROLL_SPEEDS[i]
		for key in parts:
			if key.ends_with("shaftcoupling"): parts[key].rotation.z=-TAU*clock
			elif key.begins_with("Pumpcoupling"): parts[key].rotation.x=TAU*clock
			elif key.begins_with("Aircoolerrotor"): parts[key].rotation.y=TAU*clock
		parts.Basinwatersurface.set_instance_shader_parameter("rake_angle",clock*TAU/8.)
		return
	if b.kind=="wet_refining":
		parts.Slurrysweep.rotation.y=phase/7.
		for surface_key in ["Thickenerliquor","Settlerliquor"]:
			parts[surface_key].set_instance_shader_parameter("rake_angle",phase/7.)
		if parts.has("PressheadWest"):
			# Each hydraulic ram retracts while the other press stays closed.
			var stroke:=sin(phase)
			parts.PressheadWest.position.x=.85*pow(maxf(0.,stroke),2.)
			parts.PressheadEast.position.x=.85*pow(maxf(0.,-stroke),2.)
		return
	if b.kind=="electrolysis":
		parts.Platingbathsurface.position.y=.009*sin(phase*5.)
		if parts.has("Robothandler0"):
			# One cell pitch per trip. The two bridges travel away from the
			# centre so the suspended load always stays in its own zone.
			var travel:=6.79*smoothstep(.05,.95,.5-.5*cos(phase*2./7.))
			for key in parts:
				if key.begins_with("CathodeNorth"): parts[key].position.z=-travel
				elif key.begins_with("CathodeSouth"): parts[key].position.z=travel
				elif key.begins_with("Robothandler"):
					parts[key].rotation.y=.12*sin(phase+int(key.right(1))*PI*.5)
		return
	if b.kind in Definitions.METAL_REFINERIES or b.kind in ["smelting","steelmaking"]:
		if parts.has("Dispatchliftinggear"):
			# One double-drum hoist serves both lanes. Only lower over a lane,
			# keeping the sling above the conveyor during the crossing.
			var travel_phase:=.5-.5*cos(TAU*t/12.6)
			var reach:=smoothstep(.21,.79,travel_phase)
			var drop:=1.-smoothstep(0.,.20,minf(travel_phase,1.-travel_phase))
			parts.Dispatchliftinggear.position.x=-7.68*reach
			parts.Dispatchspreader.position=Vector3(-7.68*reach,-drop*2.4,0.)
			parts.Dispatchliftinggear.set_blend_shape_value(0,drop*.6)
		for key in parts:
			if key.begins_with("Aircoolerrotor"): parts[key].rotation.y=phase*4.
			if (key=="LiquidMetal" or key in Casting.STREAMS) and parts[key].visible:
				parts[key].material_override.emission_energy_multiplier=1.8+.21*sin(phase*3.)+.08*sin(phase*7.)
		return
	if b.kind==Definitions.MECHANICAL_ASSEMBLY:
		# Eight detents with a dwell for each loading operation.
		var step:=t*8./25.2
		parts.Indexingtable.rotation.y=TAU/8.*(floorf(step)+smoothstep(.48,1.,fmod(step,1.)))
		return
	if b.kind==Definitions.MACHINING:
		for key in parts:
			if key=="Vesselturningshell": parts[key].rotation.z=phase/7.
			elif key.begins_with("Shop01") or key.begins_with("Shop02"): parts[key].rotation.z=phase*3.
			else: parts[key].rotation.x=phase*3.
		return
	if b.kind in Definitions.MANUFACTURING_CORES:
		if parts.has("transfer"): _advance_transfer(parts,delta)
		_factory_motion(parts,t)
		return
	if b.kind==Definitions.SCRUBBER or b.kind in Definitions.GAS_POWER_PLANTS or b.kind in Definitions.POWER_ATTACHMENTS:
		for shaft in parts.values():
			if shaft.name.begins_with("Aircoolerrotor"): shaft.rotation.y=phase*4.
			else: shaft.rotation.z=phase*3.
		return
	if b.kind in Definitions.INDUSTRIAL_CORES or b.kind in Definitions.PROCESS_ATTACHMENTS:
		if b.kind=="cracking_coking":
			if parts.has("transfer"):
				_advance_transfer(parts,delta)
				return
			_coker_motion(parts,t)
		for part in parts.values():
			if part.name in ["Rotarykiln","Kilnpinion"]:
				# 48 teeth on the drum, 12 on the meshing drive.
				var angle:=phase if part.name=="Rotarykiln" else -4.*phase
				part.basis=Basis(Vector3(1,-.06,0).normalized(),angle)
			elif part.name.begins_with("Compressorcoupling") or part.name.begins_with("Pumpcoupling"):
				if part.name.begins_with("Pumpcouplingaxial"):
					# Longitudinal skids run along Blender +Y, Godot -Z.
					part.rotation.z=-phase*7.
				elif b.kind==Definitions.POLYMER_HEAT and not part.name.begins_with("PumpcouplingX") and not part.name.begins_with("CompressorcouplingX"):
					# G1 has transverse drives. The G2 skids face the core along X.
					part.rotation.z=phase*7.
				else: part.rotation.x=phase*7.
			elif part.name=="Burnerports":
				part.material_override.emission_energy_multiplier=1.6+.22*sin(phase*9.)
			elif part.name.begins_with("Plateshifter"):
				# Keep the carriage between its two rail stops. The idle gate pauses the stroke.
				var home:Vector3=part.get_meta("home")
				part.position.z=home.z-6.7*smoothstep(.05,.95,.5-.5*cos(phase/7.))
			elif not part.name.begins_with("Coker"):
				part.rotation.y=phase*4.
		return
	if b.kind=="data_centre_g1":
		parent.get_meta("rack_lights").set_shader_parameter("activity",t)
		for fan in parts.values(): fan.rotation.y=phase*4.
		return
	if b.kind in Definitions.PROCESS_EQUIPMENT:
		for key:String in parts:
			var part:MeshInstance3D=parts[key]
			var angle:=phase+(.67 if key.ends_with("Twin") else 0.)
			match key.trim_suffix("Twin"):
				"Agitator": part.rotation.y=angle
				"Needlehot": part.rotation.z=.52*sin(angle)
				"Needlecold": part.rotation.z=.33*sin(angle-.78)
				"Rakebridge": part.rotation.y=angle/7.
				"Impeller": part.rotation.z=angle*3.
				"Meter": part.rotation.z=-angle
		return
	if b.kind in Definitions.WASTE_TREATMENT:
		var product:String=Definitions.cached_recipe(b.kind,b.current_recipe).product_family
		if product=="heavy_oil_fraction":
			parts.Oilpumpcoupling.rotation.x=phase*5.
		elif product=="compost":
			parts.Compostshaft0.rotation.x=phase
			parts.Compostshaft1.rotation.x=-phase
		else:
			parts.Feedroller.rotation.x=phase*3.
			parts.Rotaryscreen.rotation.x=-phase
		return
	if b.kind in Definitions.MAINTENANCE_CENTRES:
		_service_motion(parts,phase)
		return
	if b.kind in Definitions.WATER_TREATMENT:
		if treatment=="Press ordinary sludge":
			var base:Vector3=parts.Pressfollower.get_meta("home")
			parts.Pressfollower.position=base+Vector3(.086*(1.-cos(phase)),0,0)
		elif treatment!="Sanitation return":
			parts.Clarifierrake.rotation.y=phase/7.0
		if parts.has("Airplumes") and parts.Airplumes.visible:
			var base:Vector3=parts.Airplumes.get_meta("home")
			parts.Airplumes.position=base+Vector3(.024*sin(phase*3.),.017*sin(phase*8.),.035*cos(phase*2.))
		return
	if b.kind=="oil_g1":
		_pumpjack(parts,phase)
		return
	if b.kind=="oil_g2":
		parts.Wellheadvalve.rotation.y=-PI*.5
		return
	if b.kind in Definitions.HANGARS:
		var drone:bool=Definitions.recipe_for(b.kind,b.current_recipe).product_family=="drones"
		for key:String in parts:
			var part:Node3D=parts[key]
			if key=="Inspectionlamp":
				part.rotation.z=.18*sin(phase)
			elif key=="Travellinghook":
				var home:Vector3=part.get_meta("home")
				if not drone: part.position=home+Vector3(0,0,1.14*sin(phase))
			elif key.begins_with("Dronerotor"):
				if drone: part.rotation.y=phase*9.*(-1. if key.right(2) in ["LL","RR"] else 1.)
			elif not drone:
				part.rotation.z=phase*4.*(-1. if key=="PropellerR" else 1.)
		return
	if b.kind=="marine_g1":
		# Travelling portal, cab and bridge stay together. The trolley moves
		# across the beam with its cables, hook and spreader over the open bay.
		for key:String in parts:
			var part:Node3D=parts[key]
			var home:Vector3=part.get_meta("home")
			var forward:=key.begins_with("Forward")
			var travel:=sin(phase/(3.5 if forward else 7.0))
			var trolley:=key.trim_prefix("Forward") in ["Winch","Liftinghook","Containerspreader"]
			part.position=home+Vector3((3.2 if forward else .13)*travel,0,2.6*sin(phase/3.5) if trolley else 0.)
		return
	if b.kind in Definitions.GARAGES or b.kind in Definitions.RAIL_WORKS:
		_garage_motion(parts,phase,b.kind in Definitions.RAIL_WORKS)
		return
	var product:=""
	if b.kind in Definitions.PAPER_WORKS:
		product=str(Definitions.recipe_for(b.kind,b.current_recipe).product_family)
	for key in parts:
		var part:Node3D=parts[key]
		var home:Vector3=part.get_meta("home")
		match key:
			"Gatewheel": part.rotation.y=phase*.5
			"Risingstem": part.position.y=home.y+.042*sin(phase)
			"Discharge": part.scale.x=1.+.044*sin(phase*5.)
			"Screwplaten": part.rotation.y=.49*sin(phase)
			"Feltroller1": part.rotation.x=phase*2
			"Feltroller2": part.rotation.x=-phase*2
			"Panelcutter": part.position.y=home.y-.264*(1.-cos(phase*2))
			"Bindingplaten":
				part.position.y=home.y-.146*(1.-cos(phase)) if product in ["books","packaging"] else home.y
			"Circularsaw":
				if product=="sawn_lumber": part.rotation.x=phase*5
			"Chipperdrive","Feeddrum":
				# The G1 mill has no paper reel. Its chipper shows the pulping.
				if product in ["woodchips","sawn_lumber"] or (key=="Chipperdrive" and product in ["paper","cardboard"]): part.rotation.x=-phase*3
			"Finishedreel":
				if product in ["paper","cardboard"]: part.rotation.x=phase
			"Vatpaddle": part.rotation.y=phase
			"Tanningdrum": part.rotation.x=phase
			"Drivepinion": part.rotation.x=-phase*38./14.
			"Flywheel": part.rotation.z=phase*4
			"Reedandshuttle": part.position.x=home.x+.31-.94*cos(phase*2)
			"Cuttingcarriage": part.position.x=home.x-.89*(1.-cos(phase))
			"Liftcradle": part.position.y=home.y+.38*(1.-cos(phase))
			_:
				if key.begins_with("Dryerroll"):
					if product in ["paper","cardboard"]: part.rotation.x=phase*3
				elif key.begins_with("Reed"): part.position.z=home.z+.078*sin(phase*4+int(key.right(1)))
				else: part.rotation.x=phase

static func _coker_motion(parts:Dictionary,t:float) -> void:
	# Two alternating cuts per 25.2 s plant clock. The return hose and
	# stem extend from the deck, while the suspension pays out from above.
	for i in 2:
		var suffix:=str(i)
		var cut:=fposmod(t+12.6*i+18.9,25.2)
		var stroke:=smoothstep(0.,5.4,cut)-smoothstep(7.2,12.6,cut)
		var high:=32.57
		var home:=high-3.83*i
		var height:=high-3.83*stroke
		parts["Cokerhead"+suffix].position.y=height
		parts["Cokerstem"+suffix].scale.y=(height-26.55)/(home-26.55)
		parts["Cokerhose"+suffix].scale.y=(height-27.98)/(home-27.98)
		parts["Cokercables"+suffix].scale.y=(37.81-height)/(37.81-home)

	# Lower into the pile, close, raise clear of the wall and cross to
	# the west hopper. Never traverse with the bucket below the lip.
	var time:=fposmod(t,12.6)
	var source:float=parts.Cokerhead0.position.x if t<12.6 else parts.Cokerhead1.position.x
	var other:float=parts.Cokerhead1.position.x if t<12.6 else parts.Cokerhead0.position.x
	var x:=lerpf(source,-16.84,smoothstep(4.3,7.7,time))
	x=lerpf(x,other,smoothstep(9.,12.6,time))
	var lowering:=smoothstep(.35,1.95,time)-smoothstep(2.5,4.2,time)
	var y:=6.98-lowering*4.04
	var opening:=smoothstep(0.,.6,time)-smoothstep(1.95,2.5,time)
	opening+=smoothstep(7.75,8.25,time)-smoothstep(8.55,8.95,time)
	parts.Cokerbridge.position.x=x
	parts.Cokerropes.position.x=x
	parts.Cokerropes.scale.y=(7.55-y)/(7.55-6.98)
	parts.Cokeryoke.position=Vector3(x,y,-12.84)
	parts.Cokerjaw0.position=parts.Cokeryoke.position-Vector3.RIGHT*.245
	parts.Cokerjaw1.position=parts.Cokeryoke.position+Vector3.RIGHT*.245
	parts.Cokerjaw0.rotation.z=-.66*opening
	parts.Cokerjaw1.rotation.z=.66*opening
	parts.Cokerpayload.visible=time>=2.39 and time<8.49
	var fall:=maxf(time-8.,0.)
	parts.Cokerpayload.position=Vector3(x,y-.73-4.905*fall*fall,-12.84)

static func _service_motion(parts:Dictionary,phase:float) -> void:
	var travel:=.5-.5*cos(phase)
	for key:String in parts:
		var part:Node3D=parts[key]
		if key=="Hosereel":
			part.rotation.z=1.4*sin(phase)
			continue
		var home:Vector3=part.get_meta("home")
		if key=="Diagnosticturntable" or key.begins_with("Testrobot"):
			# Carry the bolted base and cable around the off-centre platform as one assembly.
			var pivot:Vector3=parts.Diagnosticturntable.get_meta("home")
			var angle:=.22*sin(phase)
			part.position=pivot+(home-pivot).rotated(Vector3.UP,angle)
			part.rotation.y=angle
		else:
			# The winch, slings and suspended gearbox travel together along the bridge.
			var traverse:=0. if key.ends_with("Overheadcrane") else -.43*travel
			part.position=home+Vector3(traverse,0,-.56*travel)

static func _garage_motion(parts:Dictionary,phase:float,rail:bool) -> void:
	var travel:=.5-.5*cos(phase)
	for key:String in parts:
		var part:Node3D=parts[key]
		var home:Vector3=part.get_meta("home")
		if key.begins_with("Robot"):
			# Move each arm, cable and torch together about its fixed shoulder.
			var side:=key.left(6)
			var pivot:Vector3=parts[side+"shoulder"].get_meta("home")
			var angle:=.18*sin(phase)*(1. if side=="RobotL" else -1.)
			part.position=pivot+(home-pivot).rotated(Vector3.UP,angle)
			part.rotation.y=angle
		elif key=="Liftarms" or key.begins_with("HoistedPickup"):
			part.position=home+Vector3.UP*.51*travel
		else:
			# Winch and hook travel on the crane bridge.
			var traverse:=0. if key=="Overheadcrane" else -.69*travel
			part.position=home+(Vector3(-1.4*travel,0,-traverse) if rail else Vector3(traverse,0,-.61*travel))

static func _pivot(part:Node3D) -> Vector2:
	var home:Vector3=part.get_meta("home")
	return Vector2(home.x,home.y)

static func _pumpjack(parts:Dictionary,phase:float) -> void:
	# Circle intersection keeps both pitmans rigid at every crank angle.
	# The exported pivots define the linkage in the vertical (X,Y) plane.
	var saddle:=_pivot(parts.Walkingbeam)
	var axle:=_pivot(parts.Counterweights)
	var pin:=_pivot(parts.PitmanL)
	var joint:=_pivot(parts.Crosshead)
	var drive:=axle+(pin-axle).rotated(phase)
	var axis:=drive-saddle
	var radius:=(joint-saddle).length()
	var length:=(joint-pin).length()
	var cosine:=(radius*radius+axis.length_squared()-length*length)/(2.*radius*axis.length())
	var rocker:=axis.angle()+acos(clampf(cosine,-1.,1.))
	var swing:=rocker-(joint-saddle).angle()
	var end:=saddle+Vector2.from_angle(rocker)*radius
	parts.Counterweights.rotation.z=phase
	parts.Walkingbeam.rotation.z=swing
	parts.Crosshead.position.x=end.x
	parts.Crosshead.position.y=end.y
	for arm:Node3D in [parts.PitmanL,parts.PitmanR]:
		arm.position.x=drive.x
		arm.position.y=drive.y
		arm.rotation.z=(joint-pin).angle_to(end-drive)
	# The bridle pays out along the arc while the rod slides through its seal.
	var clamp_pos:=_pivot(parts.Rodclamp)
	var travel:float=(saddle.x-clamp_pos.x)*swing
	parts.Rodclamp.position.y=clamp_pos.y-travel
	parts.Bridle.scale.y=1.+travel/(_pivot(parts.Bridle).y-clamp_pos.y)
	parts.Polishedrod.scale.y=1.-travel/(clamp_pos.y-_pivot(parts.Polishedrod).y)
