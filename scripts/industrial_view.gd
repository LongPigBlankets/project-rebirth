extends RefCounted
## Cheap static module meshes and clearly labelled, colour-coded edge connectors.
const Modules=preload("res://scripts/industrial_modules.gd")
const Survey = preload("res://scripts/mine_survey.gd")
const PortPulse=preload("res://shaders/port_match.gdshader")
const Tokens=preload("res://scripts/style_tokens.gd")
static func build(view,visual,b,hillside:bool=false) -> void:
	if preload("res://scripts/module_routes.gd").factory(b.kind)=="workshop":
		visual.add_child(preload("res://scripts/workshop_factory.gd").create(b.kind)); return
	if b.kind in preload("res://scripts/retort_factory.gd").SUPPORTED or preload("res://scripts/module_routes.gd").factory(b.kind)=="retort":
		visual.add_child(preload("res://scripts/retort_factory.gd").create(b.kind))
		return
	var model_kind: String = Survey.ID if b.stats.get("survey_layout") == 1 else b.kind
	var power=preload("res://scripts/power_factory.gd").create(model_kind,hillside,int(b.stats.get("wall_tiers",1)),int(b.stats.get("wall_angle",0)))
	if power!=null:
		visual.add_child(power)
		return
	var detailed=preload("res://scripts/steel_factory.gd").create(b.kind)
	if detailed!=null:
		visual.add_child(detailed)
		return
	var dark:=Color("424946")
	var brick:=Color("926b51")
	match b.kind:
		"shaft_corner","shaft_tee","shaft_cross":
			# Plain stand-in whose brick arms, shafts and couplings follow the catalogue ports.
			view.box(visual,Vector3(1.9,0.32,1.9),Vector3(0,0.16,0),brick)
			view.box(visual,Vector3(1.0,1.1,1.0),Vector3(0,1.0,0),dark)
			for port in Definitions.BUILDING_TYPES[b.kind].ports:
				var arm:Vector3={"west":Vector3.LEFT,"east":Vector3.RIGHT,"north":Vector3.FORWARD,"south":Vector3.BACK}[port.direction]
				var along:=arm.abs()
				view.box(visual,Vector3(0.9,0.32,0.9)+along*1.2,arm*1.95+Vector3(0,0.16,0),brick)
				view.box(visual,Vector3(0.24,0.24,0.24)+along*2.26,arm*1.75+Vector3(0,1.05,0),Color("8d918b"))
				view.box(visual,Vector3(0.42,0.42,0.42)-along*0.22,arm*2.9+Vector3(0,1.05,0),dark)
		"heat_source":
			view.box(visual,Vector3(3.8,2.2,3.8),Vector3(0,1.2,0),brick)
			view.box(visual,Vector3(1.7,1.1,0.08),Vector3(0,1,-1.95),Color("302923"))
			view.box(visual,Vector3(1.2,0.35,0.10),Vector3(0,0.6,-2),Color("bd713b"))
			for p in [Vector3(2.4,1,0),Vector3(-2.4,1,0),Vector3(0,1,2.4)]: view.box(visual,Vector3(1.2,1.1,1.2),p,dark)
		"carbon_feeder":
			view.cylinder(visual,1.15,2.5,Vector3(0,1.6,0),Color("74755f"),1.6)
			view.box(visual,Vector3(1,0.6,2.6),Vector3(0,0.7,1.6),dark)
			view.cylinder(visual,1.45,0.10,Vector3(0,2.88,0),Color("292c28"))
		"process_chamber":
			view.cylinder(visual,1.85,2.8,Vector3(0,1.5,0),brick,1.6)
			view.cylinder(visual,1.6,0.16,Vector3(0,2.96,0),dark)
			view.cylinder(visual,0.85,0.05,Vector3(0,3.06,0),Color("d39351"))
			for p in [Vector3(-3.2,0.9,0),Vector3(3.2,1.1,0),Vector3(0,0.8,-3.2),Vector3(0,0.55,3.2)]: view.box(visual,Vector3(3.6,0.7,1.15) if p.x!=0 else Vector3(1.15,0.7,3.6),p,dark)
			view.box(visual,Vector3(1.4,1.2,1.8),Vector3(-4,0.7,-4),dark)
		"rudimentary_ventilation":
			view.box(visual,Vector3(3.6,1.8,2.4),Vector3(0,1.1,0),Color("747d72"))
			view.box(visual,Vector3(2.0,0.7,0.8),Vector3(-2,1.1,0),dark)
			view.cylinder(visual,0.25,4.5,Vector3(0,2.35,-1.9),dark)
			var crank:=Node3D.new(); crank.name="VentilationCrank"; crank.position=Vector3(2,1.5,0); visual.add_child(crank)
			for angle in [0,PI*0.5]:
				var arm=view.box(crank,Vector3(0.15,2.2,0.15),Vector3.ZERO,Color("a7afa2")); arm.rotation.x=angle
			for z in [-0.9,0.9]: view.box(crank,Vector3(0.6,0.12,0.12),Vector3(0.25,0,z),Color("ac8e65"))
			var engine:=Node3D.new(); engine.name="MountedEngine"; visual.add_child(engine)
			view.box(engine,Vector3(1.4,0.7,1),Vector3(1.6,0.55,1.6),Color("687980"))
		"casting_mould":
			view.box(visual,Vector3(2.2,0.55,5.6),Vector3(0,0.45,0),dark)
			for x in [-0.65,0.65]:
				for z in [-1.4,0,1.4]: view.box(visual,Vector3(0.65,0.11,1.0),Vector3(x,0.79,z),Color("a77d54"))
		"cooling":
			for z in [-2,-1,0,1,2]: view.box(visual,Vector3(4.2,0.13,0.18),Vector3(0,0.75,z),dark)
			for x in [-1.8,1.8]: view.box(visual,Vector3(0.2,0.8,4.7),Vector3(x,0.4,0),Color("7f887a"))
			for x in [-1,0,1]: view.box(visual,Vector3(0.5,0.18,3),Vector3(x,0.9,0),Color("8a9c9e"))
static func port_markers(view,parent,b,origin: Vector3,valid: bool=true) -> void:
	var matches:=Modules.port_matches(view.state,b) if valid else {}
	for p in Modules.ports(b):
		var point:=Definitions.tile_center(p.cell)-origin+Vector3(p.direction.x,0,p.direction.y)*0.95
		point.y=0.3
		if p.get("connection_mode")=="routed": point=p.position-origin
		var color: Color=Tokens.port_color(p.transport) # data/catalog/style_tokens.json ports
		var marker=view.box(parent,(Vector3(.18,.18,.18) if p.get("connection_mode")=="routed" else Vector3(0.85,0.06,0.85)),point,color)
		marker.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		marker.material_override=view.material(color,true)
		if matches.has(p.id):
			marker.name="MatchedPort_"+p.id
			var pulse:=ShaderMaterial.new(); pulse.shader=PortPulse
			marker.material_override=pulse
			var beacon=view.sphere(parent,0.22,point+Vector3.UP*2.5,Color.GREEN)
			beacon.name="PortBeacon_"+p.id
			beacon.material_override=pulse
			beacon.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			# The far endpoint is also shown while placing: no need to remember
			# another module's hidden port labels. No extra lights or shadows.
			if parent==view.preview:
				var q: Dictionary=matches[p.id].port
				var remote:=Definitions.tile_center(q.cell)-origin+Vector3(q.direction.x,0,q.direction.y)*0.95
				remote.y=0.3
				var other=view.box(parent,Vector3(0.85,0.06,0.85),remote,Color.GREEN)
				other.name="MatchedPeer_"+p.id
				other.material_override=pulse
				other.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var label:=Label3D.new(); label.text=p.id.replace("_"," ").to_upper()+(" · CONNECTED" if matches.has(p.id) else ""); label.font_size=24; label.pixel_size=0.012
		label.billboard=BaseMaterial3D.BILLBOARD_ENABLED; label.position=point+Vector3.UP*0.65; parent.add_child(label)
static func survey_controls(ui, b) -> void:
	var hosts := [b]
	if b.stats.get("survey_layout") == 1:
		ui._paragraph(ui.inspector,"This station uses its original compact plot. Move it to clear ground to fit the larger building.")
	if Survey.is_control(b.kind):
		for other in ui.state.buildings:
			if Survey.can_dispatch(b, other): hosts.append(other)
	for host in hosts:
		var level := Survey.grade(host.kind)
		var title := "Survey area" if level == 0 else "Start G%d survey" % level
		if host.id != b.id: title = "Dispatch %s #%d" % [host.display_name, host.id]
		var button: Button = ui._button(ui.inspector, "%s · %d days · %s m" % [title, Survey.DAYS[level], str(Survey.radius_m(host.kind)).trim_suffix(".0")], func():
			ui.message(ui._command("start_mine_survey", {"building": b.id, "host": host.id}).message))
		button.name = "StartSurvey%d" % host.id
		button.disabled = host.stats.has("survey_seconds") or not ui.state.usable_building(b) or not ui.state.usable_building(host) or b.mode != "production" or host.mode != "production"

static func survey_controls_state(world, b) -> Array:
	# Refresh action buttons and seam selectors only when their availability changes.
	var result := [world.frontier.iron_survey_grade]
	for host in world.buildings:
		if host.id == b.id or Survey.can_dispatch(b, host):
			result.append([host.id, host.stats.has("survey_seconds"), world.usable_building(host), host.mode])
	return result

static func controls(ui,b) -> void:
	var pit=preload("res://scripts/iron_pit.gd")
	if Survey.can_survey(b.kind):
		if b.under_construction: return
		ui.inspector.set_meta("survey_controls", survey_controls_state(ui.state, b))
		survey_controls(ui, b)
		if not Survey.is_control(b.kind) or not pit.office(b): return
		var level: int = ui.state.frontier.iron_survey_grade
		if level < 2:
			ui._paragraph(ui.inspector, "Workings can run together. A G2 survey identifies individual seams.")
			if level == 1:
				ui._paragraph(ui.inspector, "Frontier hematite · more than 2 seams.")
			for all_seams in [false, true]:
				var label := "Work all available seams" if all_seams else "Work the first seam"
				ui._button(ui.inspector, label, func(): ui.message(ui._command("set_iron_workings", {"building": b.id, "all": all_seams}).message))
			return
		ui._paragraph(ui.inspector,"Select the seams to work at the frontier hematite deposit.")
		for i in pit.QUALITY.size():
			var toggle := CheckButton.new()
			toggle.name = "IronSeam%d" % (i + 1)
			toggle.text = "Seam %d" % (i + 1)
			if level >= 3: toggle.text += "    ·    %d%% quality" % pit.QUALITY[i]
			toggle.button_pressed = (int(ui.state.frontier.iron_seams) & (1 << i)) != 0
			toggle.toggled.connect(func(active: bool):
				var result = ui._command("set_iron_seam", {"building": b.id, "seam": i, "enabled": active})
				if not result.ok: toggle.set_pressed_no_signal(not active))
			ui.inspector.add_child(toggle)
		return
	if b.kind=="pit_development_g1":
		ui._paragraph(ui.inspector,"Assign one miner near the frontier hematite deposit. Select working seams at a nearby Mine Control and connect the east discharge to the mixed inlet of an Ore Sorter.")
		return
	if b.kind=="concentrate_beneficiation_g1":
		ui._paragraph(ui.inspector,"A staffed jig recovers 100 kg of hematite from each 800 kg of fresh sorter rejects. Connect the raised skip to loadout and the tailings launder to Mine Waste Handling.")
		return
	if b.kind == "tunnel_support_g1":
		ui._paragraph(ui.inspector, "Three timber portal sets leave a route through the middle of the tunnel.")
		return
	if b.kind == "quarry_wall_support_g1":
		ui._paragraph(ui.inspector, "Quarry wall · " + preload("res://scripts/mine_support.gd").description(int(b.stats.wall_tiers),int(b.stats.wall_angle)))
		return
	if b.kind == "rehabilitation_yard_g1":
		if not ui.state.frontier.east_working_blocked:
			ui._paragraph(ui.inspector, "The east hematite working is open for digging and mining.")
		elif not preload("res://scripts/frontier.gd").within_recovery_range(b):
			ui._paragraph(ui.inspector, "The east hematite working lies beyond this yard’s 30 m reach.")
		else:
			ui._paragraph(ui.inspector, "One worker clears the east hematite working in one working hour. Shoring uses 5 wood and 5 iron once per repair.")
			ui._button(ui.inspector, "Assign east hematite working", func():
				ui.message(ui._command("clear_east_working", {"building":b.id}).message))
		return
	if b.kind == "quarry_development_g1":
		ui._paragraph(ui.inspector, "Assign a quarry worker to open the working face. Four working hours expose the first block. Each further block needs one working hour. Align the derrick on the open side and assign a separate winch operator for pickup.")
		return
	if b.kind=="block_processing_station_g1":
		ui._paragraph(ui.inspector,"Connect the east bed to Block Handling G1 and the west chute to the sorter’s mixed inlet. One operator splits each block and returns oversize pieces to the breaker. Maximum feed size 50 mm. Blocks processed: %d." % b.batches)
		return
	if b.kind=="ore_sorter_g3":
		ui._paragraph(ui.inspector,"Connect up to three east chutes to loadout. Each batch assigns its ore streams to the connected chutes in order. Rejects go north. Closed gate plates carry material to the next opening.")
		for token in b.stats.get("ore_chutes",{}):
			var port: String=b.stats.ore_chutes[token]
			var number: int=preload("res://scripts/optical_sorter.gd").OUTLETS.find(port)+1
			ui._paragraph(ui.inspector,"%s · G%d → Ore %d" % [Definitions.GOODS[Modules.Inventory.good(token)].name,Modules.Inventory.grade(token),number])
		return
	if Modules.is_ore_sorter(b):
		ui._paragraph(ui.inspector,"One operator screens and picks the mixed batch. Connect the primary outlet to loadout and the reject outlet to the dry inlet of Mine Waste Handling G1. Each outlet holds its batch until collected.")
		return
	if b.kind=="haulage_loadout_g1":
		for vehicle in ui.state.frontier.carts:
			if int(vehicle.driver)>=0 and not vehicle.get("broken",false):
				ui._button(ui.inspector,"Collect here · "+ui.state.Carts.display_name(vehicle)+" #"+str(vehicle.id),func():ui.message(ui._command("collect_loadout",{"building":b.id,"cart":vehicle.id}).message))
		ui._button(ui.inspector,"Deploy lorry · 1 Truck",func():ui.message(ui._command("deploy_lorry",{"building":b.id}).message))
		ui._paragraph(ui.inspector,"Station a driven vehicle at the east bay to collect sorted goods. Pickup payload 300 kg. Lorry payload 1,000 kg.")
		ui._paragraph(ui.inspector,"Align the east dock with the derrick’s west cradle connection. One yard operator draws the block to dispatch. At the dock: %d · Dispatched: %d." % [int(b.inventory_buffers.get("dimension_stone_block",0)),int(b.stats.get("blocks_dispatched",0))])
		return
	if b.kind == "block_handling_g1":
		ui._paragraph(ui.inspector, "Assign one winch operator. Connect the quarry face to the derrick and the cradle to a staffed loadout. The winch takes the next cut block when the loadout clears the cradle. A standalone derrick uses its staged pick bed.")
		return
	if b.kind == "underground_ventilation_g1":
		ui._paragraph(ui.inspector, "The blower feeds one working face through its own supply duct and exhaust stack. It operates without workers or port connections.")
		return
	if b.kind=="boiler":
		ui._paragraph(ui.inspector,"West entry face: fuel IN + raised steam OUT · South: water IN · North: hot water OUT. Rotate with R. Select one product and fuel in the recipe menu. Inputs/hot water still use settlement storage; automatic pipe transfer and steam consumers are not implemented yet.")
		ui._paragraph(ui.inspector,"Steam is kept in the boiler buffer (8 kg maximum), not carried by settlers. A full buffer stops steam production without consuming more fuel. See Resources → Steam for the live quantity.")
		return
	if b.kind in ["condenser", "coolant_valve"]:
		ui._paragraph(ui.inspector,"Rotate with R when placing; matching ports flash green. Construction needs two builders for 48 hours.")
		return
	if b.kind in preload("res://scripts/retort_factory.gd").RETORTS:
		ui._paragraph(ui.inspector,"%s · processing not configured yet. The east gas outlet is 45 cm above ground and joins a Condenser; rotate with R when placing. It does not produce or consume goods until a recipe is defined. This building doesn't need workers in this prototype; construction still needs two builders."%Definitions.BUILDINGS[b.kind].name)
		return
	if preload("res://scripts/module_routes.gd").prototype(b.kind):
		ui._paragraph(ui.inspector,"%s · processing not configured yet. Ports: %s. Rotate with R when placing; matching ports flash green. It does not produce or consume goods until a recipe is defined. This building doesn't need workers. Construction needs two builders for 48 hours; cost and research are provisional."%[Definitions.BUILDINGS[b.kind].name,preload("res://scripts/module_routes.gd").port_summary(b.kind)])
		return
	if b.kind in preload("res://scripts/power_factory.gd").BURNERS:
		ui._paragraph(ui.inspector,"%s · processing not configured yet. Fuel gas enters on the north edge at 45 cm and combustion air or oxygen beside it at 1.05 m; the square east heat outlet sits at 1.05 m and joins a Process Chamber. Rotate with R when placing. It does not produce or consume goods until a recipe is defined. This building doesn't need workers in this prototype; construction still needs two builders."%Definitions.BUILDINGS[b.kind].name)
		return
	if b.kind in preload("res://scripts/power_factory.gd").CHAMBERS:
		ui._paragraph(ui.inspector,"%s · processing not configured yet. Iron, heat, carbon and air meet the same edges as the Process Chamber, so a rung drops into an existing line, and the south molten outlet stays at 80 cm. Rotate with R when placing. It does not produce or consume goods until a recipe is defined. This building doesn't need workers in this prototype; construction still needs two builders."%Definitions.BUILDINGS[b.kind].name)
		return
	if b.kind in preload("res://scripts/power_factory.gd").LANCES:
		ui._paragraph(ui.inspector,"%s · processing not configured yet. The west lance outlet sits at 1.05 m and docks with a Process Chamber's east air inlet; blast air arrives from the east and carbon powder from the north at 1.2 m. Rotate with R when placing. It does not produce or consume goods until a recipe is defined. This building doesn't need workers in this prototype; construction still needs two builders."%Definitions.BUILDINGS[b.kind].name)
		return
	if b.kind in preload("res://scripts/power_network.gd").KINDS:
		ui._paragraph(ui.inspector,"This building doesn't need workers. Gold ports carry shaft power, and shaft pieces work in either direction; yellow ports output electricity. Match opposite-facing ports; green flashes confirm alignment. Everything joined by shafts shares one pool of power: wheels add up and generators split it. Continuous recipe quantities are MWh per game-hour, not stored goods.")
		return
	if b.kind=="furnace":
		ui._paragraph(ui.inspector,"One east air intake connects only to Ventilation. Green flashing ports confirm alignment. The charging hopper, fuel hearth and tap runner are integrated parts, not extra module sockets. Existing recipes and Crucible links are unchanged. Ventilation airflow is reported; this asset pass does not change recipe speed or require a blower.")
		return
	if not Modules.is_connectable(b): return
	ui._paragraph(ui.inspector,"This building doesn't need workers" if b.worker_capacity()==0 else "Requires 1 worker present. A second adds 25% throughput, adjusted for health and skills. Green flashing ports confirm a matching input/output connection.")
	if not Definitions.BUILDING_TYPES[b.kind].get("port_areas",[]).is_empty(): ui._paragraph(ui.inspector,"Each connector-bank stub is a separate connection for a routed pipe, belt or chute. Rotate with R while placing.")
	else: ui._paragraph(ui.inspector,"Ports connect automatically when matching edge squares touch and face one another. Orange: heat · tan: carbon · blue: air. Rotate with R while placing.")
	if b.kind=="rudimentary_ventilation":
		ui._paragraph(ui.inspector,"North exhaust outlet → Rudimentary Exhaust or Exhaust Chimneys. Optional: without a connected, available tower it vents locally, preserving existing compounds. The tower does not filter pollution or grant a speed bonus.")
		var installed: bool=DataSchema.number(b.inventory_buffers.get("car_engine"))>=1
		ui._button(ui.inspector,"Remove Car Engine" if installed else "Install Car Engine · replaces 6 crank workers",func():
			var result: Dictionary=ui._command("ventilation_engine",{"building":b.id,"install":not installed})
			ui.message("Ventilation engine updated." if result.ok else "Deliver a Car Engine to Storage first.")
			ui._show_building.call_deferred(ui.state.get_building(b.id)))
		ui._paragraph(ui.inspector,"Manual: one worker required; a second adds 25% airflow. Engine supplies 6 airflow without workers. Airflow limits chamber speed; it does not multiply the chamber's worker bonus. Engine running fuel is not charged in this first implementation.")
	if b.kind=="process_chamber":
		ui._paragraph(ui.inspector,"Iron comes from storage. Heat and Carbon come only from connected module buffers. Either Coal or Charcoal can supply both source modules. Refine Iron G2 at a Basic Furnace.")
		ui._paragraph(ui.inspector,"Exhaust leaves through the chamber's built-in open flue. No additional exhaust connection is required; the separate air inlet still needs Ventilation.")
	if b.kind in ["heat_source","carbon_feeder"]: ui._paragraph(ui.inspector,"Choose Coal or Charcoal in the recipe dropdown. Output stays inside the building and transfers only through matching module connections. No hauling, ordinary pipes, conveyors or chutes. Heat needs dedicated heat outlets; heat pipes are reserved and not buildable.")
	if b.kind in ["casting_mould","cooling"]: ui._paragraph(ui.inspector,"One worker processes the incoming steel grade; a second adds 25% speed. Cooling releases finished steel at its out-port for hauling.")
	if b.kind=="cooling": ui._paragraph(ui.inspector,"Spray cooling reserves Water from Storage alongside each batch of Hot Cast Steel; quantities are shown in the recipe row. Deliver pumped Water to Storage first. Without Water the batch waits; paused or unstaffed work stops the spray and pump. The narrow conveyor retains its existing placement footprint for saved compounds.")
	if b.kind in ["exhaust_tower","exhaust_chimneys"]: ui._paragraph(ui.inspector,"One south intake connects exclusively to Ventilation at 3.2m height. Its three stacks can vent Smoke, Steam and Other exhausts supplied by that ventilation system. Capacity: 12 nominal duct-load units/hour at full condition. No workers, fuel or electricity. This is an outlet, not a scrubber: pollutants are not removed. Unconnected or excess exhaust vents locally. Future electric ventilation bonuses are separate upgrades.")
