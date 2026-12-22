extends RefCounted
## Keep Blender pivots. WorldView supplies a SnapshotRecord, previews use BuildingData.
static var surface:StandardMaterial3D
static var glass:StandardMaterial3D
static var basin:StandardMaterial3D
static var well_finishes:Dictionary={}

static func _well_finish(key:String,aged:bool) -> Material:
	if key.begins_with("WindowPane"): return glass
	var sheet:=key=="Roofsheets"
	var yard:=key=="Pavingandfalls"
	var id:=int(aged)*4+int(sheet)*2+int(yard)
	if not well_finishes.has(id):
		var finish:=ShaderMaterial.new()
		finish.shader=preload("res://shaders/wellhead.gdshader")
		finish.set_shader_parameter("aged",aged)
		finish.set_shader_parameter("sheet",sheet)
		finish.set_shader_parameter("yard",yard)
		well_finishes[id]=finish
	return well_finishes[id]

static func build(parent:Node3D,b) -> void:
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
	var model:Node3D=load(Definitions.BUILDING_TYPES[b.kind].asset).instantiate()
	parent.add_child(model)
	var parts:Dictionary={}
	for part in model.find_children("*","MeshInstance3D",true,false):
		var key:=String(part.name)
		part.material_override=glass if key.begins_with("WindowPane") else surface
		if b.kind in Definitions.PROCESS_EQUIPMENT:
			var mechanism:=key.trim_suffix("Twin")
			part.material_override=basin if mechanism in ["Settledwater","Slurry"] else _well_finish(key,false)
			if mechanism in ["Agitator","Needlehot","Needlecold","Rakebridge","Glow","Meter","Impeller"]:
				parts[key]=part
			if mechanism=="Glow":
				var fire:=surface.duplicate() as StandardMaterial3D
				fire.emission_enabled=true
				fire.emission=Color("d94807")
				part.material_override=fire
				part.visible=false
			continue
		if b.kind=="data_centre_g1":
			part.material_override=_well_finish(key,false)
			if key.begins_with("Rack"):
				if not parent.has_meta("rack_lights"):
					var leds:=ShaderMaterial.new()
					leds.shader=preload("res://shaders/server_rack.gdshader")
					parent.set_meta("rack_lights",leds)
				part.material_override=parent.get_meta("rack_lights")
			if key.match("Fan?_?_?"): parts[key]=part
			continue
		if b.kind in Definitions.WASTE_TREATMENT or b.kind in Definitions.MAINTENANCE_CENTRES:
			part.material_override=_well_finish(key,false)
			if key in ["Feedroller","Rotaryscreen","Compostshaft0","Compostshaft1","Oilpumpcoupling",
					"Hosereel","Slings","Gearbox","Diagnosticturntable"] or key.begins_with("Testrobot") or key.trim_prefix("Roof") in ["Overheadcrane","Winch","Liftinghook"]:
				parts[key]=part
				part.set_meta("home",part.position)
			continue
		if b.kind in Definitions.WATER_TREATMENT:
			part.material_override=basin if key=="Settledwater" else _well_finish(key,false)
			if key in ["Clarifierrake","Pressfollower","Airplumes"]:
				parts[key]=part
				part.set_meta("home",part.position)
				if key=="Airplumes": part.visible=false
			continue
		if b.kind in Definitions.WELLHEADS:
			part.material_override=_well_finish(key,b.kind=="oil_g1")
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
	preload("res://scripts/process_couplings.gd").fit(model,b.kind)
	parent.set_meta("mechanisms",parts)
	parent.set_meta("mechanisms_time",0.0)

static func sync(parent:Node3D,b,delta:float) -> void:
	if not parent.has_meta("mechanisms") or delta<=0: return
	var working:bool=b.operation_working and b.enabled and not b.under_construction and b.hp>0
	if b.kind in Definitions.LIQUID_VALVES:
		parent.get_meta("mechanisms").Discharge.visible=working
	if b.kind=="oil_g2" and not working:
		parent.get_meta("mechanisms").Wellheadvalve.rotation.y=0
	if b.kind in ["flow_heater_g1","flow_heater_g2"]:
		for fire in parent.get_meta("mechanisms").values(): fire.visible=working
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
	var t:=fposmod(float(parent.get_meta("mechanisms_time"))+delta,3.6*7.0)
	parent.set_meta("mechanisms_time",t)
	var parts:Dictionary=parent.get_meta("mechanisms")
	var phase:=TAU*t/3.6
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
				"Glow": part.material_override.emission_energy_multiplier=.54+.17*sin(angle*13.)+.11*sin(angle*19.)
				"Impeller": part.rotation.z=angle*3.
				"Meter": part.rotation.z=-angle
		return
	if b.kind in Definitions.WASTE_TREATMENT:
		var product:String=Definitions.cached_recipe(b.kind,b.current_recipe).product_family
		if product=="heavy_oil_fraction":
			parts.Oilpumpcoupling.rotation.x=phase*5.
		elif product=="fertiliser":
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
