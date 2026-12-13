extends RefCounted
## Shared spatial reservations for work, entrances, and sleeping interiors.
static func sleep_capacity(b) -> int:
	return maxi(0,int(DataSchema.number(Definitions.BUILDING_TYPES.get(b.kind,{}).get("sleep_capacity"))))

static func beds_used(world,b,exclude_id: int=-1) -> int:
	var total:=0
	for person in world.settlers:
		if person.id!=exclude_id and (person.inside_building==b.id or (person.need_task=="sleep" and person.resting_building_id==b.id)): total+=1
	return total

static func bed_available(world,b,s) -> bool:
	if not world.usable_building(b): return false
	var capacity := sleep_capacity(b)
	return capacity>0 and beds_used(world,b,s.id)<capacity

static func resource_tiles(cell: Vector2i) -> Array[Vector2i]:
	return [cell+Vector2i(-1,-1),cell+Vector2i(0,-1),cell+Vector2i(1,-1),cell+Vector2i(-1,1),cell+Vector2i(0,1),cell+Vector2i(1,1)]

static func sleep_entry(world,s: SettlerData,b) -> Vector2i:
	var tiles: Array[Vector2i]=b.entry_tiles()
	if b.kind.begins_with("dense_housing_"):
		var queued: Dictionary={}
		for resident in world.settlers:
			if resident.inside_building<0 and resident.resting_building_id==b.id and resident.need_task=="sleep":
				queued[resident.need_target]=int(queued.get(resident.need_target,0))+1
		tiles.sort_custom(func(a,c): return int(queued.get(a,0))<int(queued.get(c,0)))
	return available(world,s,tiles)

static func available(world,s: SettlerData,tiles: Array[Vector2i]) -> Vector2i:
	for tile in tiles:
		if not world.walkable(tile): continue
		var reserved:=false
		for other in world.settlers:
			if other==s or other.inside_building>=0: continue
			if other.work_tile==tile or other.position.distance_to(Definitions.tile_center(tile))<1.0: reserved=true
		if not reserved and not world.navigation.get_id_path(Definitions.world_tile(s.position),tile).is_empty(): return tile
	return Vector2i(-1,-1)

static func exit_tent(world,s: SettlerData,spread: bool=false) -> bool:
	var b=world.get_building(s.inside_building)
	# A full apartment block can empty into the forecourt in the same tick.
	if b!=null and b.kind.begins_with("dense_housing_"): spread=true
	var tiles: Array[Vector2i]=b.entry_tiles() if b!=null else [world.depot]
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
		if world.Movement.clear_position(world,s,point):
			if spread and world.navigation.get_id_path(tiles[0],tile).is_empty(): continue
			s.position=point
			s.inside_building=-1
			s.eating=false
			return true
	return false

static func enforce_beds(world) -> void:
	# Older saves allowed twenty sleepers. Keep occupied and reserved beds up to the current capacity.
	for b in world.buildings:
		if sleep_capacity(b)==0: continue
		var guests: Array=world.settlers.filter(func(s): return s.inside_building==b.id or (s.need_task=="sleep" and s.resting_building_id==b.id))
		guests.sort_custom(func(a,c): return a.inside_building==b.id and c.inside_building!=b.id)
		for i in range(sleep_capacity(b),guests.size()):
			var s=guests[i]
			if s.inside_building>=0 and not exit_tent(world,s,true): continue
			s.resting_building_id=-1; s.need_task="sleep"; s.sleep_progress=0
			s.need_target=Definitions.world_tile(s.position); s.path.clear()
			s.activity="Needs a free bed"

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
			var condition: Dictionary=cache.discovery_condition
			if s.inside_building>=0 or DataSchema.number(s.skills.get(condition.get("skill","exploration")))<=0: continue
			if s.position.distance_to(point)>DataSchema.number(condition.get("radius"),10.0): continue
			cache.discovered=true
			cache.revealed_at=world.elapsed
			for entry in cache.contents: world.drop_goods(entry.good,int(entry.qty),DataSchema.vector2i_value(cache.location),false,int(entry.get("grade",1)))
			DebugLog.write("INFO","cache_discovered",{"settler":s.id,"cache":cache.id},world.elapsed)
			break
