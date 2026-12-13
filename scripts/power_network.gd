extends RefCounted
## Continuous rates, not stockpiled mechanical energy. No scene-tree dependency.
## Every connected shaft network pools its running sources and shares that power
## between its consumers, so branches never duplicate power and order never matters.
const Hydro=preload("res://scripts/water/hydro_power.gd")
const SOURCES=["water_wheel","hydro_turbine","kaplan_turbine"]
const TRANSMISSIONS=["piston_chamber","shaft_corner","shaft_tee","shaft_cross"]
const CONSUMERS=["electric_turbine"]
const KINDS=["water_wheel","hydro_turbine","kaplan_turbine","piston_chamber","shaft_corner","shaft_tee","shaft_cross","electric_turbine"]
static func flowing_cells(world) -> Dictionary:
	# Rivers connect to the map boundary; closed pond components do not.
	var bounds:=Definitions.map_region(); var found:Dictionary={}; var queue:Array=[]
	for cell in world.water_tiles:
		if cell.y==bounds.position.y or cell.y==bounds.end.y-1:
			found[cell]=true; queue.append(cell)
	var cursor:=0
	while cursor<queue.size():
		var cell:Vector2i=queue[cursor]; cursor+=1
		for offset in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
			var next:Vector2i=cell+offset
			if world.water_tiles.has(next) and not found.has(next): found[next]=true; queue.append(next)
	if world.surface_water!=null:
		var sim=world.surface_water
		for z in sim.height:
			for x in sim.width:
				var tile:Vector2i=world.GameWater.ORIGIN+Vector2i(x,z)
				var i:int=sim.index(x,z)
				if sim.depth[i]<0.1 or sim.velocity(i).length()<0.0001: found.erase(tile)
				else: found[tile]=true
	return found
static func shore_error(world,b,flowing:Dictionary={}) -> String:
	if flowing.is_empty(): flowing=flowing_cells(world)
	for z in range(3):
		for x in range(3):
			var cell:Vector2i=b.tile+world.Industry.rotate(Vector2i(x,z),b.quarter_turns,Vector2i(3,3))
			if x==0 and not flowing.has(cell): return "Put the wheel's western strip in flowing river water. Rotate with R."
			if x>0 and world.water_tiles.has(cell): return "The wheel's gearing and shaft need dry riverbank."
	return ""
static func enabled(world,b) -> bool:
	return b!=null and world.usable_building(b) and b.mode=="production" and world.recipe_unlocked(b.current_recipe)
static func running(world,b) -> bool:
	return b!=null and b.kind in KINDS and not b.under_construction and enabled(world,b)
static func mechanical_ports(b) -> Array:
	return DataSchema.array(Definitions.BUILDING_TYPES[b.kind].get("ports")).filter(func(p): return p.get("transport_class")=="mechanical")
static func networks(world,network) -> Array:
	# Paused, damaged, unfinished or research-locked pieces break the shaft line.
	var result:Array=[]; var seen:Dictionary={}
	for start in world.buildings:
		if seen.has(start.id) or not running(world,start): continue
		var members:Array=[]; var queue:Array=[start]; seen[start.id]=true
		while not queue.is_empty():
			var b=queue.pop_back(); members.append(b)
			var links:Dictionary=network.links.get(b.id,{})
			for port in mechanical_ports(b):
				if not links.has(port.id): continue
				var other=world.get_building(int(links[port.id]))
				# Only mutual links count, so a stale one-sided entry cannot bridge networks.
				if other==null or seen.has(other.id) or not running(world,other) or b.id not in network.links.get(other.id,{}).values(): continue
				seen[other.id]=true; queue.append(other)
		result.append(members)
	return result
static func produced_kw(b,world=null) -> float:
	if world==null or world.surface_water==null: return Definitions.recipe_for(b.kind,b.current_recipe).produces[0].qty*1000*b.condition
	return Hydro.wheel_kw(world,b) if b.kind=="water_wheel" else float(b.stats.get("hydro_kw",0))
static func intake_kw(b) -> float:
	return Definitions.recipe_for(b.kind,b.current_recipe).consumes[0].qty*1000
static func network_summary(world,network,b,used:float,consumers:int) -> String:
	var text:=" · no generator on this shaft" if consumers==0 else " · generators use %.1f kW"%used
	var open:=mechanical_ports(b).filter(func(p): return network.connected(world,b,p.id)==null).size()
	if open>0: text+=" · %d shaft end%s unconnected"%[open,"" if open==1 else "s"]
	return text
static func tick(world,network) -> void:
	if not world.buildings.any(func(b): return b.kind in KINDS): return
	var flowing:Dictionary=flowing_cells(world)
	network.flowing_water=flowing
	for b in world.buildings:
		if b.kind not in KINDS: continue
		b.stats.mechanical_kw=0.0; b.stats.electrical_kw=0.0; b.stats.power_running=false
		if not b.under_construction and not enabled(world,b): b.status="Power stopped · paused, damaged or research unavailable"
	for members in networks(world,network):
		var supply:=0.0; var demand:=0.0; var efficiency:=1.0; var consumers:=0
		for b in members:
			if b.kind in SOURCES:
				if (shore_error(world,b,flowing) if b.kind=="water_wheel" else Hydro.connection_error(world,b)).is_empty(): supply+=produced_kw(b,world)
			elif b.kind in CONSUMERS: demand+=intake_kw(b); consumers+=1
			else: efficiency=minf(efficiency,b.condition)
		# A worn connector slows the whole shaft line it belongs to.
		var available:=supply*efficiency
		var used:=minf(available,demand)
		for b in members:
			var kw:=0.0
			if b.kind in SOURCES:
				var error:=shore_error(world,b,flowing) if b.kind=="water_wheel" else Hydro.connection_error(world,b)
				if not error.is_empty(): b.status=error; continue
				kw=produced_kw(b,world)
			elif b.kind in CONSUMERS:
				kw=used*intake_kw(b)/demand*b.condition if demand>0 else 0.0
			else:
				kw=available
			b.stats.mechanical_kw=kw
			if kw<=0:
				if b.kind in SOURCES:
					b.status="No hydraulic power · insufficient flow, head or submergence"; continue
				b.status="No mechanical power · connect the west shaft input to a running Water Wheel or shaft network" if b.kind in CONSUMERS else "No mechanical power · connect a running Water Wheel to any shaft end"
				continue
			b.stats.power_running=true
			# Visual phase is saved, snapshot-driven and naturally stops when paused.
			b.stats.power_phase=fposmod(DataSchema.number(b.stats.get("power_phase"))+Definitions.TICK/7200.0*TAU*(kw/10.0),TAU)
			b.progress=fposmod(b.progress+Definitions.TICK,3600.0)
			var energy:float=kw/1000.0*(Definitions.TICK/Definitions.GAME_SECONDS_PER_REAL_SECOND)/3600.0
			if b.kind in CONSUMERS:
				var recipe:=Definitions.recipe_for(b.kind,b.current_recipe)
				var conversion:float=recipe.produces[0].qty/recipe.consumes[0].qty
				b.stats.electrical_kw=kw*conversion
				var generated:=energy*conversion
				b.stats.generated_mwh=DataSchema.number(b.stats.get("generated_mwh"))+generated
				world.GoodsAccounting.record(world,"electricity",generated,generated)
				b.status="Generating %.1f kW · no electrical consumers yet (not stored)"%b.stats.electrical_kw
				if consumers>1: b.status+=" · sharing the shaft with %d other generator%s"%[consumers-1,"" if consumers==2 else "s"]
			elif b.kind in SOURCES:
				world.GoodsAccounting.record(world,"mechanical_power",energy,energy)
				b.status="Mechanical power %.1f kW"%kw+network_summary(world,network,b,used,consumers)
			else:
				b.status="Transmitting %.1f kW"%kw+network_summary(world,network,b,used,consumers)
				if b.condition<1 and is_equal_approx(b.condition,efficiency): b.status+=" · this worn piece limits the whole shaft to %d%%"%roundi(b.condition*100)
