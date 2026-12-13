extends RefCounted
## Ore 2 is the terminal fall. The three upstream floor plates are independently driven on each track.
const OUTLETS := ["primary_ore_out","ore_2_out","ore_3_out"]
const DROPS := {"reject_out":"R","primary_ore_out":"1","ore_3_out":"3"}

static func assign_chutes(world,network,b) -> void:
	var available: Array = []
	for outlet in OUTLETS:
		var peer = world.get_building(network.links.get(b.id,{}).get(outlet,-1))
		if peer != null and peer.kind=="haulage_loadout_g1":
			available.append(outlet)
	if available.is_empty(): available.append(OUTLETS[0])
	# Pin the route for the entire batch, including material still waiting for collection.
	var routes := {}
	var tokens: Array = b.stats.mixed_feed.keys()
	tokens.sort()
	for token in tokens:
		if token!="waste_rock" and b.stats.mixed_feed[token]>0:
			routes[token]=available[routes.size()%available.size()]
	b.stats.ore_chutes=routes

static func active_streams(b) -> Array:
	var streams: Array = []
	if b.stats.mixed_feed.get("waste_rock",0)>0: streams.append("reject_out")
	for outlet in OUTLETS:
		if outlet in b.stats.ore_chutes.values(): streams.append(outlet)
	return streams

static func stream_at(streams:Array, slot:int, lane:int) -> String:
	return streams[(slot+lane)%streams.size()]

static func meter(b, elapsed:int) -> void:
	# Deposit a charge while its gate is open. Both lanes clear before the next charge.
	var window := elapsed-5
	if window<0 or window>=24 or window%6!=3: return
	var streams := active_streams(b)
	if streams.is_empty(): return
	var slot := floori(window/6.0)
	var sorted_mass: Dictionary=b.stats.get("optical_sorted",{})
	for lane in 2:
		var outlet := stream_at(streams,slot,lane)
		var visits := 0
		var ordinal := 0
		for index in 8:
			if stream_at(streams,floori(index/2.0),index%2)==outlet:
				visits+=1
				if index<=slot*2+lane: ordinal+=1
		for token in b.stats.mixed_feed:
			if b.stats.ore_chutes.get(token,"reject_out")!=outlet:continue
			var total := float(b.stats.mixed_feed[token])
			var cumulative := total if ordinal==visits else floorf(total*ordinal/visits)
			var charge := cumulative-floorf(total*(ordinal-1)/visits)
			sorted_mass[token]=float(sorted_mass.get(token,0))+charge
	b.stats.optical_sorted=sorted_mass

static func pose(model: Node3D,b) -> void:
	var elapsed := int(b.stats.get("screen_minutes",0))
	var streams := active_streams(b) if elapsed>0 else []
	for lane in 2:
		var open_gate: String = ""
		if elapsed>=5 and elapsed<29 and not streams.is_empty():
			var window := elapsed-5
			var outlet := stream_at(streams,floori(window/6.0),lane)
			if window%6 in [2,3]: open_gate=DROPS.get(outlet,"")
		for gate in DROPS.values():
			var leaf := model.get_node("Gate"+["A","B"][lane]+gate) as Node3D
			leaf.rotation.z=-deg_to_rad(62.0) if gate==open_gate else -atan(.365)
