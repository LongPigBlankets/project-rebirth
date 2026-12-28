extends RefCounted
## Cheap static module meshes and clearly labelled, colour-coded edge connectors.
const Modules=preload("res://scripts/industrial_modules.gd")
const PortPulse=preload("res://shaders/port_match.gdshader")
const Tokens=preload("res://scripts/style_tokens.gd")
static func build(view,visual,b) -> void:
	if view and view.belt_parts.has(b.id):
		visual.add_child(preload("res://scripts/conveyor_runs.gd").create(b.kind,view.belt_parts[b.id])); return
	if preload("res://scripts/module_routes.gd").factory(b.kind)=="workshop":
		var made:=preload("res://scripts/workshop_factory.gd").create(b.kind); visual.add_child(made)
		if Modules.Channel.is_channel(b.kind): Modules.Channel.dress(made)
		return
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
			view.box(visual,Vector3(11,2.7,7),Vector3(-1.3,1.35,0),brick)
			view.box(visual,Vector3(11,2.6,4.6),Vector3(-1.3,4.0,0),brick)
			view.box(visual,Vector3(3.3,2.6,4),Vector3(-8.35,1.3,0),brick)
			view.box(visual,Vector3(2.6,1.1,2.6),Vector3(1.55,6.4,0),dark)
		"carbon_feeder":
			for z in [-5.,5.]:
				view.cylinder(visual,2.2,4.5,Vector3(-1.5,2.6,z),Color("74755f"),2.6)
				view.box(visual,Vector3(1,0.6,3),Vector3(-1.5,0.7,z*.6),dark)
			view.box(visual,Vector3(2.4,2.2,12),Vector3(4.4,1.2,0),dark)
		"process_chamber":
			view.cylinder(visual,13.6,4.0,Vector3(0,2.0,0),brick,13.6)
			view.cylinder(visual,12.4,9.0,Vector3(0,8.5,0),dark,12.4)
			view.cylinder(visual,8.25,1.4,Vector3(0,14.0,0),dark,12.4)
			view.cylinder(visual,1.3,21.0,Vector3(16.7,10.5,-16.2),dark)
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
			for x in [-.9,2.]: view.box(visual,Vector3(2.4,.2,17),Vector3(x,.8,-.6),dark)
			view.box(visual,Vector3(3.8,1.1,15.6),Vector3(-4.4,.55,-1.8),Color("3f5553"))
static func port_markers(view,parent,b,origin: Vector3,valid: bool=true) -> void:
	var matches:=Modules.port_matches(view.state,b) if valid else {}
	if parent==view.preview and b.kind in Definitions.THERMAL_PIPES:
		var text:=Modules.Thermal.preview(view.state,b,matches)
		if not text.is_empty():
			var forecast:=Label3D.new()
			forecast.text=text
			forecast.font_size=30
			forecast.pixel_size=.014
			forecast.billboard=BaseMaterial3D.BILLBOARD_ENABLED
			forecast.position=Vector3.UP*4.2
			parent.add_child(forecast)
	if valid and parent==view.preview: # Show the pipes that will form.
		var pulse:=ShaderMaterial.new(); pulse.shader=PortPulse
		for other in view.state.buildings:
			if not Modules.is_connectable(other) or other.id==b.id: continue
			for route in Modules.SnapPipes.routes(b,other,view.site_height):
				if route.transport=="heat": continue
				var pipe:=Modules.SnapPipes.draw(route,pulse); pipe.position=-origin
				pipe.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; parent.add_child(pipe)
		if Modules.moves_any(b): # And the ports that will move to a shared edge.
			var id:int=b.id; b.id=-2
			for joint in Modules.Slide.joints_at(view.state.buildings.filter(func(q): return q.id!=id),b):
				Modules._match_moved(matches,b,joint)
				if joint.transport=="heat": continue
				var fitting:=Modules.Slide.draw(joint,view.site_height(b),pulse); fitting.position-=origin; parent.add_child(fitting)
			if b.kind in Modules.FUME_SOURCES+Modules.VENTILATION_GRADES+Modules.Exhaust.STACKS: # And fumes handed on to a stack further off.
				for flue in Modules.Slide.flues(view.state.buildings.filter(func(q): return q.id!=id and not q.under_construction)+[b]):
					if b.id not in [flue.from,flue.to]: continue
					var stub:=Modules.Slide.draw(flue,view.site_height(b),pulse); stub.position-=origin; parent.add_child(stub)
			b.id=id
	for p in Modules.ports(b):
		var point:=Definitions.tile_center(p.cell)-origin+Vector3(p.direction.x,0,p.direction.y)*0.95
		point.y=0.3
		if p.get("connection_mode")=="routed": point=p.position-origin
		if matches.has(p.id) and matches[p.id].has("moved"): # Shown where the port has moved to.
			var joint:Dictionary=matches[p.id].moved; var mine:bool=joint.out==p.id and joint.transport==p.transport and p.kind=="out"
			point=Definitions.tile_center(joint.cell if mine else joint.cell+joint.way)-origin+Vector3(joint.way.x,0,joint.way.y)*(.95 if mine else -.95); point.y=.3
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
## A store's keepers: what they do, and which good they give out.
static func keepers(ui,b) -> void:
	var Keepers:=preload("res://scripts/store_keepers.gd")
	var pick:=OptionButton.new(); pick.name="StoreDuty"
	for row in [[Keepers.FILL,"Keep it full"],[Keepers.GIVE,"Give out what it holds"]]:
		pick.add_item(row[1]); pick.set_item_metadata(pick.item_count-1,row[0])
		if Keepers.duty(b)==row[0]: pick.select(pick.item_count-1)
	var good:="" if Modules.Loose.is_store(b.kind) else Keepers.gives(b)
	pick.item_selected.connect(func(i): ui._command("store_duty",{"building":b.id,"duty":pick.get_item_metadata(i),"good":good}); ui._show_building.call_deferred(ui.state.get_building(b.id)))
	ui.inspector.add_child(pick)
	if Keepers.duty(b)==Keepers.GIVE and not Modules.Loose.is_store(b.kind) and not Modules.Coolant.vessel(b.kind):
		var which:=OptionButton.new(); which.name="GiveGood"
		which.add_item("Whatever a vehicle already carries"); which.set_item_metadata(0,"")
		for id in Keepers.choices(ui.state,b):
			ui._good_item(which,id)
			if id==good: which.select(which.item_count-1)
		which.item_selected.connect(func(i): ui._command("store_duty",{"building":b.id,"duty":Keepers.GIVE,"good":which.get_item_metadata(i)}); ui._show_building.call_deferred(ui.state.get_building(b.id)))
		ui.inspector.add_child(which)
	ui._hint(ui.inspector,Keepers.hint(b))

static func controls(ui,b) -> void:
	if Definitions.keeper_slots(b.kind)>0 and not b.under_construction: keepers(ui,b)
	if Modules.Lines.Splitter.is_splitter(b.kind): Modules.Lines.Splitter.panel(ui,b); return
	if b.kind.begins_with("flat_conveyor_"):
		ui._hint(ui.inspector,"Joins a goods outlet to a store, or to a module that uses the goods. A belt from a Manufacturing Core that ends in the open sets them down past its last section, so keep that tile clear.")
		return
	if b.kind in Definitions.STEAM_PIPES:
		ui._hint(ui.inspector,"Connect the raised boiler outlet to a steam inlet or end the run against a steam-consuming building. Each 50 tiles costs one heat grade.")
		return
	if b.kind in Modules.Thermal.BOILERS:
		var current:=Definitions.cached_recipe(b.kind,b.current_recipe)
		if current.get("product_family")=="steam" and current.consumes.any(func(t): return t.good=="heat"):
			ui._label(ui.inspector,"Steam heat input",14,ui.GOLD)
			var picker:=OptionButton.new()
			picker.add_item("Automatic · lowest available")
			for grade in range(1,5): picker.add_item("G%d %s Heat · %d m to condensation"%[grade,Modules.Thermal.LABELS[grade],grade*Modules.Thermal.STEP])
			picker.select(int(b.stats.get("steam_heat",0)))
			var id:int=b.id
			picker.item_selected.connect(func(i): ui._command("steam_heat",{"building":id,"level":i}))
			ui.inspector.add_child(picker)
		ui._hint(ui.inspector,"Raised steam outlet · 8 kg. Steam loses a heat grade every 1 km. Hot water cools to water after another 5 km.")
		return
	if b.current_recipe.begins_with("order_"):
		ui._hint(ui.inspector,"This order uses settlement stock and shared process supplies.")
		return
	if b.kind in Definitions.HOT_WATER_PIPES:
		ui._hint(ui.inspector,"Join the orange ports to the boiler’s north outlet. Each segment holds 2 L. Hot water becomes water after 5 km.")
		return
	if b.kind in Definitions.COLD_WATER_PIPES or b.kind=="pump" or (b.kind in Definitions.IRRIGATED_SITES and b.kind!="garden_g1"):
		ui._hint(ui.inspector,"Join Water OUT on a pump to Water IN on a garden or industrial farm. Use straight pipe or elbows for longer runs. Rotate with R. Matching ports flash green.")
		return
	if Modules.Channel.is_channel(b.kind):
		ui._hint(ui.inspector,"Carries molten metal and glass from a molten outlet to a Process Chamber or Casting Mould, as if the two touched. Water and other liquids go in pipes. A splitter shares one source between several modules, or joins two sources of the same metal.")
		return
	if Modules.Gas.is_pipe(b.kind):
		ui._hint(ui.inspector,"Carries one gas: fuel gas from the module that makes it to one that burns or stores it, or the fumes of a furnace, a Heat Source or Ventilation to an Exhaust, which takes it at any free stretch of its wall. Lay it from the outlet to where it should go. A tee joins several outlets, or shares one between several inlets. Modules that touch a machine with a pipe hand it their fumes too.")
		return
	if b.kind in ["condenser", "coolant_valve"]:
		ui._hint(ui.inspector,"Rotate with R when placing; matching ports flash green. Construction needs two builders for 48 hours.")
		return
	if b.kind in preload("res://scripts/retort_factory.gd").RETORTS:
		ui._hint(ui.inspector,"%s · processing not configured yet. The east gas outlet is 45 cm above ground and joins a Condenser; rotate with R when placing. It does not produce or consume goods until a recipe is defined. This building doesn't need workers in this prototype; construction still needs two builders."%Definitions.BUILDINGS[b.kind].name)
		return
	if Modules.Mixed.is_store(b.kind):
		ui._hint(ui.inspector,"Takes any goods, like Storage: settlers and vehicles bring them here, and settlers fetch drinking water. The six bays fit themselves out for what the settlement has: pallets, one loose good to a bay, one liquid to a bay. They show what the Loose and Palletised Stores have no room for, and are drawn full at %.0f kg; more than that still fits.%s"%[Modules.Mixed.capacity(b.kind)," Conveyors, troughs and a Pump's Water Pipe join at the back." if Modules.Mixed.hall(b.kind) else " All by hand: it has no place for conveyors or pipes."])
		return
	if Modules.Pallets.is_store(b.kind):
		ui._hint(ui.inspector,"Holds boxed goods, plates, bars and parts, in any mix. No loose solids, liquids or molten goods, and nothing too big for a pallet. Settlers carrying such goods by hand bring them here or to Storage, whichever is nearer. The racks show the settlement's stock of them and are drawn full at %.0f kg; more than that still fits."%Modules.Pallets.capacity(b.kind))
		return
	if Modules.Loose.is_store(b.kind):
		var pick:=OptionButton.new(); pick.name="LooseGood"
		for id in Modules.Loose.choices(ui.state,b):
			ui._good_item(pick,id)
			if id==Modules.Loose.good(b): pick.select(pick.item_count-1); pick.tooltip_text=ui.Icons.name_of(id)
		pick.item_selected.connect(func(i): ui._command("loose_store_good",{"building":b.id,"good":pick.get_item_metadata(i)}); ui._show_building.call_deferred(ui.state.get_building(b.id)))
		ui.inspector.add_child(pick)
		ui._hint(ui.inspector,"Choose the loose good kept here. Settlers carrying it by hand bring it to this store or to Storage, whichever is nearer. The heap shows the settlement's stock of it and is drawn full at %s; more than that still fits."%Modules.Loose.amount(Modules.Loose.good(b),Modules.Loose.capacity(b.kind)))
		if Modules.Loose.has_lane(b.kind): ui._hint(ui.inspector,"Pickups and lorries fill up in the lane below. Select a vehicle with a driver, then secondary-click this store. An empty Pickup Truck takes 30 minutes, an empty Lorry 1 hour. Keep both ends of the lane clear.")
		else: ui._hint(ui.inspector,"Grades 3 and 4 stand high enough to load vehicles from above.")
		return
	if preload("res://scripts/module_routes.gd").prototype(b.kind):
		ui._hint(ui.inspector,"%s · processing not configured yet. Ports: %s. Rotate with R when placing; matching ports flash green. It does not produce or consume goods until a recipe is defined. This building doesn't need workers. Construction needs two builders for 48 hours; cost and research are provisional."%[Definitions.BUILDINGS[b.kind].name,preload("res://scripts/module_routes.gd").port_summary(b.kind)])
		return
	if b.kind in preload("res://scripts/power_factory.gd").BURNERS:
		ui._hint(ui.inspector,"%s · processing not configured yet. Fuel gas enters on the north edge at 45 cm and combustion air or oxygen beside it at 1.05 m; the square east heat outlet sits at 1.05 m and joins a Process Chamber. Rotate with R when placing. It does not produce or consume goods until a recipe is defined. This building doesn't need workers in this prototype; construction still needs two builders."%Definitions.BUILDINGS[b.kind].name)
		return
	if b.kind in preload("res://scripts/power_factory.gd").CHAMBERS:
		ui._hint(ui.inspector,"%s · processing not configured yet. Iron, heat, carbon and air meet the same edges as the Process Chamber, so a rung drops into an existing line, and the south molten outlet stays at 80 cm. Rotate with R when placing. It does not produce or consume goods until a recipe is defined. This building doesn't need workers in this prototype; construction still needs two builders."%Definitions.BUILDINGS[b.kind].name)
		return
	if b.kind in preload("res://scripts/power_factory.gd").LANCES:
		ui._hint(ui.inspector,"The lance joins a Process Chamber's carbon inlet, and a Carbon Source joins the lance beside it. The chamber's air inlet stays free for Ventilation. Turn the lance with R so its nozzle faces the chamber. It blows in up to 4 Carbon an hour, twice what a trough can, and a chamber on Steel G1 works twice as fast with it. It makes no Carbon itself. No workers needed yet.")
		return
	if b.kind in preload("res://scripts/power_network.gd").KINDS:
		ui._paragraph(ui.inspector,"This building doesn't need workers")
		ui._hint(ui.inspector,"Gold ports carry shaft power, and shaft pieces work in either direction; yellow ports output electricity. Match opposite-facing ports; green flashes confirm alignment. Everything joined by shafts shares one pool of power: wheels add up and generators split it. Continuous recipe quantities are MWh per game-hour, not stored goods.")
		return
	if b.kind=="furnace":
		ui._hint(ui.inspector,"One east air intake connects only to Ventilation. Green flashing ports confirm alignment. A Heat Source against any wall gives it the Heat each batch needs, and an Exhaust against any wall takes its Toxic Exhaust. The charging hopper and tap runner are integrated parts, not extra module sockets. Ventilation airflow is reported; this asset pass does not change recipe speed or require a blower.")
		return
	if not Modules.is_connectable(b): return
	if b.worker_capacity()==0: ui._paragraph(ui.inspector,"This building doesn't need workers")
	elif Definitions.keeper_slots(b.kind)==0: ui._hint(ui.inspector,"Requires 1 worker present; a second only takes over while the first is away. Health, skill and a Tool (+5%) set the speed. Green flashing ports confirm a matching input/output connection.")
	if not Definitions.BUILDING_TYPES[b.kind].get("port_areas",[]).is_empty(): ui._hint(ui.inspector,"Each connector-bank stub is a separate connection for a routed pipe, belt or chute. Rotate with R while placing.")
	else: ui._hint(ui.inspector,"Ports connect automatically when matching edge squares touch and face one another. Orange: heat · tan: carbon · blue: air. Rotate with R while placing.")
	if b.kind=="rudimentary_ventilation":
		ui._hint(ui.inspector,"The air outlet joins a Process Chamber or a Basic Furnace. The smoke outlet joins an Exhaust; without one the smoke leaves here. The Exhaust neither cleans the smoke nor speeds up the work.")
		var installed: bool=Modules.engine_installed(b)
		ui._button(ui.inspector,"Remove Engine" if installed else "Install Engine · instead of electricity",func():
			var result: Dictionary=ui._command("ventilation_engine",{"building":b.id,"install":not installed})
			ui.message("Ventilation engine updated." if result.ok else "Deliver an Engine to Storage first.")
			ui._show_building.call_deferred(ui.state.get_building(b.id)))
		ui._hint(ui.inspector,"Its electric motor takes %d kW by cable. Put a Water Wheel in a river, a Magnetic Generator on its shaft, and Power Poles from there to here: they string their own cables, up to 30 m at a time. One wheel and one generator are enough. With an Engine on the bed it needs no electricity, and the Engine burns no fuel for now."%int(Definitions.BUILDING_TYPES[b.kind].motor_kw))
	if b.kind=="process_chamber":
		ui._hint(ui.inspector,"Steel G1 takes Molten Iron from a Basic Furnace, directly or along a Molten Metal Channel, and Carbon three ways: shovelled in from Storage by its worker, 1 an hour and half speed; from a Carbon Source at its inlet or at the end of a conveyor, 2 an hour; or through an Injection Lance, 4 an hour and double speed. No crew can push more Carbon in than that. Steel G2 takes Iron G2 from storage and also needs a Heat Source.")
		ui._hint(ui.inspector,"Exhaust leaves through the chamber's own dust catcher and stack. No additional exhaust connection is required; the separate air inlet still needs Ventilation. The lid swings open now and then while steel is being made, to take a pan of molten iron; that is only for show.")
	if b.kind in ["heat_source","carbon_feeder"]:
		var fuels:="Wood (2 kg a batch) and Solid Biofuel (1 kg) give Medium heat, enough for iron from ore. Metallurgical Coal and Charcoal (1 kg) give High heat, needed for scrap, refining iron and Steel G2. Diesel (10 L) with Water (10 L) gives Medium heat and Steam. Fresh Diesel makes more steam, half the Polluted Exhaust and no Oil Waste. The Steam Pipe and the Hot Water Pipe join the east side." if b.kind=="heat_source" else "Choose Metallurgical Coal or Charcoal for Carbon."
		ui._hint(ui.inspector,fuels+(" Heat passes only to a machine that touches it, or with the steam." if b.kind=="heat_source" else " It feeds a Process Chamber or an Injection Lance that touches it, or stands at the other end of a single conveyor. On its own it sets the Carbon down to be hauled to Storage."))
	if b.kind=="casting_mould": ui._hint(ui.inspector,"One worker casts whatever grade of steel arrives. The west channel takes the Molten Steel and the south rollers pass the glowing ingots to Cooling, or straight to a Rolling Mill; whichever it is must touch them. The wheel holds nine castings, so the first ingots reach the rollers after nine batches; the steel itself is ready after each one.")
	if b.kind in Definitions.ROLLING_MILLS: ui._hint(ui.inspector,"It rolls glowing ingots: put it against the south side of a Casting Mould, in the place of Cooling, or cast other metals to order. "+("It has no furnace for cold metal, except for lead, which is rolled cold." if b.kind=="rolling_mill" else "Its furnace also heats cold metal from Storage."))
	if b.kind=="cooling": ui._hint(ui.inspector,"One worker cools whatever grade of steel arrives and sets it down at the out-port for hauling. The rollers and the bath hold fourteen batches, so the first cold ingots roll out in sight after that many; the Steel itself is ready batch by batch.")
	if b.kind in Modules.Coolant.STATIONS+Modules.Coolant.TANKS: ui._hint(ui.inspector,Modules.Coolant.hint(ui.state,b))
	if b.kind in ["exhaust_tower","exhaust_chimneys"]: ui._hint(ui.inspector,"It takes the Toxic and Polluted Exhaust of every furnace and Heat Source that touches it, or that a Gas Pipe brings to its wall, and through its south pipe, 3.2 m up, the Smoke, Steam and Other exhausts that Ventilation sends, up to %d units an hour in full repair. No workers, fuel or electricity. It does not clean the smoke. What it cannot take escapes at the machine."%int(Definitions.BUILDING_TYPES[b.kind].exhaust_capacity))
