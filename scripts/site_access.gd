extends RefCounted
## Shared spatial reservations for work, entrances, and sleeping interiors.
static func resource_tiles(cell: Vector2i) -> Array[Vector2i]:
	return [cell+Vector2i(-1,-1),cell+Vector2i(0,-1),cell+Vector2i(1,-1),cell+Vector2i(-1,1),cell+Vector2i(0,1),cell+Vector2i(1,1)]

static func available(world,s: SettlerData,tiles: Array[Vector2i]) -> Vector2i:
	for tile in tiles:
		if not world.walkable(tile): continue
		var reserved:=false
		for other in world.settlers:
			if other==s or other.inside_building>=0: continue
			if other.work_tile==tile or other.position.distance_to(Definitions.tile_center(tile))<1.0: reserved=true
		if not reserved and not world.navigation.get_id_path(Definitions.world_tile(s.position),tile).is_empty(): return tile
	return Vector2i(-1,-1)

static func exit_tent(world,s: SettlerData) -> bool:
	var b=world.get_building(s.inside_building)
	var tiles: Array[Vector2i]=b.entry_tiles() if b!=null else [world.depot]
	for tile in tiles:
		var point:=Definitions.tile_center(tile)
		if world.Movement.clear_position(world,s,point):
			s.position=point
			s.inside_building=-1
			s.eating=false
			return true
	return false

static func hold(world,s: SettlerData) -> bool:
	if s.hold_seconds<=0: return false
	if s.food_seconds<=0 and s.water_seconds<=0 and s.sleep_seconds<=0:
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
			if s.inside_building>=0 or DataSchema.number(s.skills.get("exploration"))<=0: continue
			if s.position.distance_to(point)>10.0: continue
			cache.discovered=true
			cache.revealed_at=world.elapsed
			for entry in cache.contents: world.drop_goods(entry.good,int(entry.qty),DataSchema.vector2i_value(cache.location))
			DebugLog.write("INFO","cache_discovered",{"settler":s.id,"cache":cache.id},world.elapsed)
			break
