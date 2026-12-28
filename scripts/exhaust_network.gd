extends RefCounted
const STACKS:=["exhaust_tower","exhaust_chimneys"]
## Generic value-only exhaust routing. Units are nominal duct-load units/hour,
## not kilograms or pollution removal. Passive stacks never filter emissions.
static func active(world,b,network) -> bool:
	if not world.usable_building(b) or b.mode!="production": return false
	if b.kind=="rudimentary_ventilation":
		var chamber=network.connected(world,b,"air")
		return chamber!=null and DataSchema.number(b.stats.get("airflow"))>0 and (chamber.status.begins_with("Processing") or (chamber.kind=="furnace" and chamber.status.begins_with("Producing")))
	if b.kind=="cooling": return b.status=="Cooling steel"
	# Future machines can author exhaust_profile without teaching this network
	# their building ID. Their production loop marks operators as working.
	for s in world.settlers:
		if s.workplace_id==b.id and s.working: return true
	return false

## The chimney smokes with each batch of the chamber or furnace behind the Ventilation (operation_view.gd draws it).
static func puff(tower,host) -> void:
	if host==null: return
	tower.operation_working=true
	if tower.operation_batch!=host.batches:
		tower.operation_batch=host.batches
		tower.operation_starts+=1

## Where a machine's fumes go: the stack at its own outlet, or the one its neighbours pass them on to (port_slide.gd, flues).
## Without either, a Heat Source's follow the heat into the furnace or
## chamber it serves, and those of a furnace or chamber leave through their Ventilation, if that has a stack.
static func stack(world,b,network,seen:=[]):
	seen.append(b.id)
	for tower in network.reached(world,b,"exhaust"):
		if tower.kind in STACKS: return tower
	for flue in network.flues:
		if flue.from!=b.id or flue.to in seen: continue
		var next=world.get_building(flue.to); var far=stack(world,next,network,seen) if world.usable_building(next) else null
		if far!=null: return far
	var on:Array=network.reached(world,b,"heat_w") if b.kind=="heat_source" else network.reached(world,b,"air") if b.kind in ["furnace","process_chamber"] else []
	for next in on:
		var found=null if next.id in seen else stack(world,next,network,seen)
		if found!=null: return found
	return null

## What a machine gives off an hour. Diesel in a Heat Source gives the milder Polluted Exhaust its recipe names, instead of the
## Toxic Exhaust of solid fuel (owner, 2026-12-27).
static func profile(b,recipe:Dictionary={}) -> Dictionary:
	var usual:=DataSchema.dictionary(Definitions.BUILDING_TYPES.get(b.kind,{}).get("exhaust_profile"))
	if usual.is_empty(): return usual
	if recipe.is_empty(): recipe=Definitions.cached_recipe(b.kind,b.current_recipe)
	for e in recipe.get("produces",[]):
		if e.good=="polluted_exhaust": return {"polluted":float(e.qty)*3600./float(recipe.duration)}
	return usual
## What a machine that burns something says about its fumes.
static func report(world,b) -> String:
	var fumes:=profile(b); var medium:="polluted" if fumes.has("polluted") else "toxic"
	if not fumes.has(medium): return ""
	var tower=world.get_building(int(b.stats.get("exhaust_destination",-1)))
	return "\n%s: %.0f an hour while it burns · %s"%[Definitions.GOODS[medium+"_exhaust"].name,fumes[medium],"to the "+tower.display_name if tower!=null else "escapes here. Place an Exhaust against it, or lay a Gas Pipe to one"]

static func tick(world,network) -> void:
	var towers:Array=[]
	for b in world.buildings:
		b.stats.erase("exhaust_destination")
		b.stats.erase("exhaust_flow")
		if b.kind not in STACKS: continue
		towers.append(b)
		b.stats.exhaust_flow={}
		b.stats.exhaust_received_per_hour=0.0
		b.stats.exhaust_overflow_per_hour=0.0
		if not b.under_construction: b.status="Ready · This building doesn't need workers" if world.usable_building(b) and b.mode=="production" else b.display_name+" unavailable"
	for source in world.prioritized_buildings():
		var fumes:=profile(source)
		if fumes.is_empty(): continue
		var tower=stack(world,source,network)
		source.stats.exhaust_destination=tower.id if tower!=null else -1
		if not active(world,source,network): continue
		var hourly:Dictionary={}
		for medium in fumes:
			var amount:=maxf(0,DataSchema.number(fumes[medium]))
			if amount>0: hourly[medium]=amount
		source.stats.exhaust_flow=hourly
		if tower==null: continue # Local vent remains a safe legacy fallback.
		var definition:Dictionary=Definitions.BUILDING_TYPES[tower.kind]
		var accepted:=DataSchema.array(definition.get("exhaust_accepts"))
		var capacity:float=maxf(0,DataSchema.number(definition.get("exhaust_capacity")))*tower.condition
		var totals:=DataSchema.dictionary(tower.stats.get("exhaust_totals"))
		for medium in hourly:
			var available:=maxf(0,capacity-DataSchema.number(tower.stats.exhaust_received_per_hour))
			var amount:=minf(hourly[medium],available) if medium in accepted or "other" in accepted else 0.0
			tower.stats.exhaust_received_per_hour+=amount
			tower.stats.exhaust_overflow_per_hour+=hourly[medium]-amount
			tower.stats.exhaust_flow[medium]=DataSchema.number(tower.stats.exhaust_flow.get(medium))+amount
			totals[medium]=DataSchema.number(totals.get(medium))+amount*Definitions.TICK/3600.0
			if amount>0: puff(tower,source if source.kind in network.FUME_SOURCES else network.connected(world,source,"air"))
		tower.stats.exhaust_totals=totals
	for tower in towers:
		if tower.under_construction or not world.usable_building(tower) or tower.mode!="production": continue
		var flow:=DataSchema.number(tower.stats.get("exhaust_received_per_hour"))
		var capacity:float=DataSchema.number(Definitions.BUILDING_TYPES[tower.kind].get("exhaust_capacity"))*tower.condition
		if flow>0: tower.status="Venting %.1f / %.1f units/h · no workers needed"%[flow,capacity]
		if DataSchema.number(tower.stats.get("exhaust_overflow_per_hour"))>0: tower.status+=" · excess vents locally"
