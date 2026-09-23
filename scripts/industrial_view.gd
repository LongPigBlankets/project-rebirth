extends RefCounted
## Cheap static module meshes and clearly labelled, colour-coded edge connectors.
const Modules=preload("res://scripts/industrial_modules.gd")
const PortPulse=preload("res://shaders/port_match.gdshader")
const Tokens=preload("res://scripts/style_tokens.gd")
static func build(view,visual,b) -> void:
	if preload("res://scripts/module_routes.gd").factory(b.kind)=="workshop":
		visual.add_child(preload("res://scripts/workshop_factory.gd").create(b.kind)); return
	if b.kind in preload("res://scripts/retort_factory.gd").SUPPORTED or preload("res://scripts/module_routes.gd").factory(b.kind)=="retort":
		visual.add_child(preload("res://scripts/retort_factory.gd").create(b.kind))
		return
	var power=preload("res://scripts/power_factory.gd").create(b.kind)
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
static func controls(ui,b) -> void:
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
	if load("res://scripts/heat_recovery.gd").is_recovery(b):
		load("res://scripts/heat_recovery.gd").controls(ui,b)
		return
	if preload("res://scripts/module_routes.gd").prototype(b.kind):
		ui._paragraph(ui.inspector,"%s · processing not configured yet. Ports: %s. Rotate with R when placing; matching ports flash green. It does not produce or consume goods until a recipe is defined. This building doesn't need workers. Construction needs two builders for 48 hours; cost and research are provisional."%[Definitions.BUILDINGS[b.kind].name,preload("res://scripts/module_routes.gd").port_summary(b.kind)])
		return
	if b.kind in preload("res://scripts/power_factory.gd").BURNERS:
		var Burner=load("res://scripts/burner_production.gd")
		if Definitions.BUILDING_TYPES[b.kind].allowed_recipes.is_empty():
			ui._paragraph(ui.inspector,"%s burns fuel gas in oxygen, which reaches it through the oxygen pipe (1.05 m). Nothing in the settlement makes oxygen yet: this rung runs once a cryogenic air separation supply exists. Heat leaves the square east outlet at 1.05 m. This building doesn't need workers."%Definitions.BUILDINGS[b.kind].name)
			return
		ui._paragraph(ui.inspector,"%s burns any fuel to heat. Coal or Charcoal comes from storage%s%s. Heat fills a 12-unit buffer at the square east outlet (1.05 m): a docked Process Chamber draws from it, and a Process Heat Recovery within 12 m takes what that consumer leaves. Choose the fuel in the recipe menu. This building doesn't need workers; quantities are provisional."%[Definitions.BUILDINGS[b.kind].name,"; gas fuels will arrive through the north fuel pipe (45 cm) once the settlement makes them" if int(preload("res://scripts/module_routes.gd").row(b.kind).get("grade",1))>=2 else "",". Forced draught: dock a Ventilation with airflow on the air inlet (1.05 m)" if Burner.needs_forced_air(b) else (". It burns in oxygen from the oxygen pipe (1.05 m)" if int(preload("res://scripts/module_routes.gd").row(b.kind).get("grade",1))>=4 else "; it draws its combustion air naturally")])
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
	if b.kind in ["heat_source","carbon_feeder"]: ui._paragraph(ui.inspector,"Choose Coal or Charcoal in the recipe dropdown. Output stays inside the building and transfers only through matching module connections. No hauling, pipes or conveyor belts.")
	if b.kind in ["casting_mould","cooling"]: ui._paragraph(ui.inspector,"One worker processes the incoming steel grade; a second adds 25% speed. Cooling releases finished steel at its out-port for hauling.")
	if b.kind=="cooling": ui._paragraph(ui.inspector,"Spray cooling reserves Water from Storage alongside each batch of Hot Cast Steel; quantities are shown in the recipe row. Deliver pumped Water to Storage first. Without Water the batch waits; paused or unstaffed work stops the spray and pump. The narrow conveyor retains its existing placement footprint for saved compounds.")
	if b.kind in ["exhaust_tower","exhaust_chimneys"]: ui._paragraph(ui.inspector,"One south intake connects exclusively to Ventilation at 3.2m height. Its three stacks can vent Smoke, Steam and Other exhausts supplied by that ventilation system. Capacity: 12 nominal duct-load units/hour at full condition. No workers, fuel or electricity. This is an outlet, not a scrubber: pollutants are not removed. Unconnected or excess exhaust vents locally. Future electric ventilation bonuses are separate upgrades.")
