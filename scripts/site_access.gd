extends RefCounted
## Shared spatial reservations for work, entrances, and sleeping interiors.
static func sleep_capacity(b) -> int:
	return maxi(0,int(DataSchema.number(Definitions.BUILDING_TYPES.get(b.kind,{}).get("sleep_capacity"))))

static func beds_used(world,b,exclude_id: int=-1) -> int:
	# The interface asks too, with a snapshot that keeps no lookup.
	if world is WorldState and world._lookup.assigning:
		world._lookup.index_beds(world)
		var own:=0
		if exclude_id>=0:
			var s=world.get_settler(exclude_id)
			if s!=null and (s.inside_building==b.id or (s.need_task=="sleep" and s.resting_building_id==b.id)): own=1
		return int(world._lookup.beds.get(b.id,0))-own
	var total:=0
	for person in world.settlers:
		if person.id!=exclude_id and (person.inside_building==b.id or (person.need_task=="sleep" and person.resting_building_id==b.id)): total+=1
	return total

static func bed_available(world,b,s) -> bool:
	# Flats have named residents. Tents take whoever comes first.
	if world.Restoration.housing(b) and s.id not in world.Restoration.residents(world,b): return false
	return world.usable_building(b) and beds_used(world,b,s.id)<sleep_capacity(b)

static func bed_entry(world,s,b) -> Vector2i:
	# Beds are exclusive. Pedestrians can share the approach.
	for tile in b.entry_tiles():
		if world.walkable(tile) and world.navigation.can_reach(Definitions.world_tile(s.position),tile):
			if world._lookup.assigning:
				world._lookup.beds[b.id]=world._lookup.beds.get(b.id,0)+1
				if world._lookup.beds[b.id]>=sleep_capacity(b): world._lookup.open_tents.erase(b)
			return tile
	return Vector2i(-1,-1)

static func resource_tiles(cell: Vector2i) -> Array[Vector2i]:
	return [cell+Vector2i(-1,-1),cell+Vector2i(0,-1),cell+Vector2i(1,-1),cell+Vector2i(-1,1),cell+Vector2i(0,1),cell+Vector2i(1,1)]

static func available(world,s: SettlerData,tiles: Array[Vector2i]) -> Vector2i:
	for tile in tiles:
		if not world.walkable(tile): continue
		var reserved:=false
		for other in world.settlers:
			if other==s: continue
			if other.work_tile==tile or (other.inside_building<0 and other.position.distance_to(Definitions.tile_center(tile))<1.0): reserved=true
		if not reserved and world.navigation.can_reach(Definitions.world_tile(s.position),tile): return tile
	return Vector2i(-1,-1)

static func exit_tent(world,s: SettlerData,spread: bool=false) -> bool:
	var b=world.get_building(s.inside_building)
	if b!=null and Definitions.visitor_slots(b.kind)>0: spread=true
	var tiles: Array[Vector2i]=[]
	if b!=null: tiles=b.entry_tiles()
	else: tiles.append(world.depot)
	if spread and not tiles.is_empty():
		var entry:=tiles[0]
		for radius in range(1,10):
			for y in range(-radius,radius+1):
				for x in range(-radius,radius+1):
					if absi(x)!=radius and absi(y)!=radius: continue
					var tile:=entry+Vector2i(x,y)
					if world.walkable(tile): tiles.append(tile)
	for tile in tiles:
		var point:=Definitions.tile_center(tile)
		# Spread overflow occupants across distinct exit slots on load.
		if world.Movement.clear_position(world,s,point,spread):
			if spread and world.navigation.get_id_path(tiles[0],tile).is_empty(): continue
			s.position=point
			s.inside_building=-1
			s.eating=false
			return true
	return false

static func enforce_beds(world) -> void:
	# Older saves allowed twenty sleepers. Keep six, move overflow outside safely.
	for b in world.buildings:
		if b.kind!="tent": continue
		var guests: Array=world.settlers.filter(func(s): return s.inside_building==b.id or (s.need_task=="sleep" and s.resting_building_id==b.id))
		guests.sort_custom(func(a,c): return a.inside_building==b.id and c.inside_building!=b.id)
		for i in range(sleep_capacity(b),guests.size()):
			var s=guests[i]
			if s.inside_building>=0 and not exit_tent(world,s,true): continue
			s.resting_building_id=-1; s.need_task="sleep"; s.sleep_progress=0; s.heated_seconds=0
			s.need_target=Definitions.world_tile(s.position); s.clear_path()
			s.activity="Needs a free tent bed (6 per tent)"

static func hold(world,s: SettlerData) -> bool:
	if s.hold_seconds<=0: return false
	if s.food_seconds<=0 and s.water_seconds<=0 and s.sleep_seconds<=0:
		s.changed_view()
		s.hold_seconds=0
		return false
	if s.path.is_empty() and s.position.distance_to(Definitions.tile_center(s.hold_target))<1.5:
		s.hold_arrived=true
		s.activity="Holding position · %.1f h remaining"%(s.hold_seconds/3600.0)
	return true

static func discover(world) -> void:
	for cache in world.caches:
		if cache.discovered: continue
		var point:=Definitions.tile_center(DataSchema.vector2i_value(cache.location))
		for s in world.settlers:
			var condition: Dictionary=cache.discovery_condition
			if s.inside_building>=0 or DataSchema.number(s.skills.get(condition.get("skill","exploration")))<=0: continue
			if s.position.distance_to(point)>DataSchema.number(condition.get("radius"),10.0): continue
			reveal(world,cache,s.id)
			break

static func reveal(world,cache:Dictionary,settler_id:int) -> void:
	cache.discovered=true
	cache.revealed_at=world.elapsed
	for entry in cache.contents: world.drop_goods(entry.good,int(entry.qty),DataSchema.vector2i_value(cache.location),false,int(entry.get("grade",1)))
	DebugLog.write("INFO","cache_discovered",{"settler":settler_id,"cache":cache.id},world.elapsed)
