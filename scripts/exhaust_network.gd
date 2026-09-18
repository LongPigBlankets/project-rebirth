extends RefCounted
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

static func tick(world,network) -> void:
	var towers:Array=[]
	for b in world.buildings:
		b.stats.erase("exhaust_destination")
		b.stats.erase("exhaust_flow")
		if b.kind not in ["exhaust_tower","exhaust_chimneys"]: continue
		towers.append(b)
		b.stats.exhaust_flow={}
		b.stats.exhaust_received_per_hour=0.0
		b.stats.exhaust_overflow_per_hour=0.0
		if not b.under_construction: b.status="Ready · This building doesn't need workers" if world.usable_building(b) and b.mode=="production" else b.display_name+" unavailable"
	for source in world.prioritized_buildings():
		var profile:=DataSchema.dictionary(Definitions.BUILDING_TYPES.get(source.kind,{}).get("exhaust_profile"))
		if profile.is_empty(): continue
		var tower=network.connected(world,source,"exhaust")
		if tower!=null and tower.kind not in ["exhaust_tower","exhaust_chimneys"]: tower=null
		source.stats.exhaust_destination=tower.id if tower!=null else -1
		if not active(world,source,network): continue
		var hourly:Dictionary={}
		for medium in profile:
			var amount:=maxf(0,DataSchema.number(profile[medium]))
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
		tower.stats.exhaust_totals=totals
	for tower in towers:
		if tower.under_construction or not world.usable_building(tower) or tower.mode!="production": continue
		var flow:=DataSchema.number(tower.stats.get("exhaust_received_per_hour"))
		var capacity:float=DataSchema.number(Definitions.BUILDING_TYPES[tower.kind].get("exhaust_capacity"))*tower.condition
		if flow>0: tower.status="Venting %.1f / %.1f units/h · no workers needed"%[flow,capacity]
		if DataSchema.number(tower.stats.get("exhaust_overflow_per_hour"))>0: tower.status+=" · excess vents locally"
