extends RefCounted
## The anchor is the north/west bank. Water span and dry approach lengths are independent.
static func supports(kind: String) -> bool:
	return kind in ["bridge", "bridge_g2", "bridge_g3", "bridge_g4"]

static func spec(kind: String) -> Dictionary:
	return Definitions.Catalog.index("buildings")[kind]

# Keep the waterline as the pointer anchor. The two banks reserve the same
# number of whole cells, but the visible road ends at the exact metre mark.
static func fit(world, b, ignore_id: int = -1) -> void:
	var plan := spec(b.kind)
	var span := span_at(world,b.tile,b.quarter_turns,b.kind)
	b.stats.span = span if span > 0 else roundi(plan.reference_span_m / Definitions.TILE_SIZE)
	var extra := ceili(plan.bank_reach_m / Definitions.TILE_SIZE)-1
	var along := Vector2i.RIGHT if b.quarter_turns%2 == 0 else Vector2i.DOWN
	if span > 0 and extra > 0:
		var across := Vector2i.DOWN if along == Vector2i.RIGHT else Vector2i.RIGHT
		var width := int(plan.lanes)*2
		var bounds := Rect2i(b.tile-along*extra,along*(span+2+2*extra)+across*width)
		var blocked := {}
		for r in world.resources:
			if bounds.has_point(r.cell) and r.quantity > 0: blocked[r.cell] = true
		for other in world.buildings:
			if other.id == ignore_id: continue
			var area := bounds.intersection(Rect2i(other.tile,other.footprint()))
			for x in range(area.position.x,area.end.x):
				for y in range(area.position.y,area.end.y): blocked[Vector2i(x,y)] = true
		for depth in range(1,extra+1):
			if not _clear_strip(world,b.tile-along*depth,across,width,blocked) or not _clear_strip(world,b.tile+along*(span+1+depth),across,width,blocked):
				extra = depth-1
				break
	b.stats.approach = extra
	b.tile -= along*extra

static func _clear_strip(world, start: Vector2i, across: Vector2i, width: int, blocked: Dictionary) -> bool:
	for i in width:
		var cell := start+across*i
		if not Definitions.on_map(cell) or blocked.has(cell) or world.water_tiles.has(cell): return false
		if absf(float(world.terrain_heights.get(cell,0)))>0.001: return false
	return true

# Existing saves keep the land they already occupy. The first dry tile
# on each side is included by BuildingData.footprint().
static func deck_tiles(b) -> int:
	return b.bridge_span() + 2*int(b.stats.get("approach",0))

static func bank_reach(b) -> float:
	var reserved := (1+int(b.stats.get("approach",0)))*Definitions.TILE_SIZE
	return minf(float(spec(b.kind).bank_reach_m),reserved)

static func outer_edge(b) -> float:
	return b.bridge_span()*Definitions.TILE_SIZE*0.5 + bank_reach(b)

# Both ramps start halfway along the available dry land.
static func ramp_foot(b) -> float:
	var water: float = b.bridge_span()*Definitions.TILE_SIZE*0.5
	if b.kind == "bridge": return water
	return water+bank_reach(b)*0.5

# Leave a metre of flat deck even on the shortest crossing. Shorten the
# climb and reduce its rise together so the grade stays constant.
static func ramp_run(b) -> float:
	return minf(float(spec(b.kind).get("ramp_run_m",0)),ramp_foot(b)-0.5)

static func ramp_rise(b) -> float:
	if b.kind == "bridge": return 0.0
	var plan := spec(b.kind)
	return ramp_run(b)*float(plan.ramp_rise_m)/float(plan.ramp_run_m)

static func height_at(b, point: Vector3) -> float:
	var distance := point.x if b.quarter_turns%2 == 0 else point.z
	var origin: int = b.tile.x if b.quarter_turns%2 == 0 else b.tile.y
	var centre := (origin+(deck_tiles(b)+2)*0.5)*Definitions.TILE_SIZE
	var offset := absf(distance-centre)
	if b.kind == "bridge": return 0.27 if offset<=outer_edge(b) else 0.0
	var plan := spec(b.kind)
	var climbed := clampf(ramp_foot(b)-offset,0.0,ramp_run(b))
	return climbed*float(plan.ramp_rise_m)/float(plan.ramp_run_m)

static func profile(b) -> PackedVector2Array:
	var bank := outer_edge(b)
	if b.kind == "bridge": return PackedVector2Array([Vector2(-bank,0.27),Vector2(bank,0.27)])
	var foot := ramp_foot(b)
	var top := foot-ramp_run(b)
	var rise := ramp_rise(b)
	return PackedVector2Array([Vector2(-bank,0),Vector2(-foot,0),Vector2(-top,rise),
		Vector2(top,rise),Vector2(foot,0),Vector2(bank,0)])

static func span_at(world, tile: Vector2i, turns: int, kind: String = "bridge") -> int:
	var plan := spec(kind)
	var along := Vector2i.RIGHT if turns % 2 == 0 else Vector2i.DOWN
	var across := Vector2i.DOWN if turns % 2 == 0 else Vector2i.RIGHT
	var limit := floori(float(plan.max_span_m) / Definitions.TILE_SIZE)
	var longest := 0
	var shortest := limit
	var touches_bank := false
	for row in range(int(plan.lanes) * 2):
		var start := tile + across * row
		if world.water_tiles.has(start): return 0
		var i := 1
		if not world.water_tiles.has(start + along): i += 1
		else: touches_bank = true
		var first := i
		while i <= limit and world.water_tiles.has(start + along * i): i += 1
		if first == i or world.water_tiles.has(start + along * i): return 0
		longest = maxi(longest, i - 1)
		shortest = mini(shortest, i - 1)
	# A jagged bank can reach one tile beneath the deck.
	if not touches_bank or longest - shortest > 1: return 0
	for row in range(int(plan.lanes) * 2):
		if world.water_tiles.has(tile + across * row + along * (longest + 1)): return 0
	return longest

static func placement_error(world, candidate) -> String:
	var along := Vector2i.RIGHT if candidate.quarter_turns%2 == 0 else Vector2i.DOWN
	var extra := int(candidate.stats.get("approach",0))
	var span := span_at(world, candidate.tile + along*extra, candidate.quarter_turns, candidate.kind)
	if span == 0:
		return "Start on dry bank and cross up to %d m of water to another dry bank." % spec(candidate.kind).max_span_m
	var size: Vector2i = candidate.footprint()
	for x in range(size.x):
		for z in range(size.y):
			var cell: Vector2i = candidate.tile + Vector2i(x,z)
			if world.water_tiles.has(cell):
				var station := x if along == Vector2i.RIGHT else z
				if station <= extra or station > span+extra: return "Both bridgeheads need dry ground."
				if world.has_method("water_level") and world.water_level(cell) > -0.11:
					return "Build on floodplain water. Use the existing crossing over the high gorge."
			elif absf(float(world.terrain_heights.get(cell,0))) > 0.5:
				return "Choose level floodplain banks."
	return ""

# A lane is two 2 m cells wide. Keep through traffic centred between
# their tile centres. Keep the exact destination for an on-deck stop.
static func align_vehicles(deck: Dictionary, path: PackedVector3Array, start: Vector3) -> void:
	var i := 0
	while i < path.size():
		var first := Definitions.world_tile(path[i])
		var b = deck.get(first)
		if b == null:
			i += 1
			continue
		var begin := i
		while i < path.size() and deck.get(Definitions.world_tile(path[i])) == b:
			i += 1
		if i == path.size(): continue
		var last := Definitions.world_tile(path[i-1])
		var along := 0 if b.quarter_turns % 2 == 0 else 1
		var across := 1-along
		# Rebuilding navigation can start a route in the middle of a lane.
		# Keep its centre line through the exit instead of turning to a tile centre.
		var on_deck: bool = begin==0 and deck.get(Definitions.world_tile(start))==b
		if on_deck:
			if last[along] not in [b.tile[along],b.tile[along]+deck_tiles(b)+1]: continue
		elif absi(last[along]-first[along]) != deck_tiles(b)+1: continue
		var lane := floori((first[across]-b.tile[across])*0.5)
		var centre: float = (b.tile[across] + 2*lane + 1)*Definitions.TILE_SIZE
		# A route may enter/exit via a side of the landing. Keep the
		# original landing waypoints when the exit is in another lane.
		if absi(last[across]-first[across]) > 1: continue
		for j in range(begin,i):
			var p := path[j]
			if across == 0: p.x = centre
			else: p.z = centre
			path[j] = p
		if on_deck and i>1 and Definitions.world_tile(start)==first:
			# Drop the snapped current cell if we already passed its centre.
			if (path[0]-start).dot(path[1]-path[0])<=0.00001 and start.distance_to(path[0])<=1.01:
				path.remove_at(0)
				i-=1
