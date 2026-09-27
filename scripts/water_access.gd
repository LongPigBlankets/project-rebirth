extends RefCounted
## Physical water access: reachable river banks or water actually hauled to storage.
const SIDES=[Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]
const Elevation=preload("res://scripts/terrain_elevation.gd")
## Highest a bank may stand above the water for someone to drink from it.
const DRINK_REACH:=0.75

static func rebuild_banks(world) -> void:
	world.river_banks.clear()
	var visited: Dictionary={}
	var queue: Array[Vector2i]=[]
	for tile in world.water_tiles:
		if tile.y==0 or tile.y==99:
			queue.append(tile)
			visited[tile]=true
	var banks: Dictionary={}
	var cursor:=0
	while cursor<queue.size():
		var tile:=queue[cursor]
		cursor+=1
		for side in SIDES:
			var next: Vector2i=tile+side
			if world.water_tiles.has(next):
				if not visited.has(next):
					visited[next]=true
					queue.append(next)
			elif world.navigation.region.has_point(next) and Elevation.level(world.terrain_heights,next)-world.water_level(tile)<=DRINK_REACH: banks[next]=true
	for tile in banks: world.river_banks.append(tile)

static func stored(building) -> float:
	return maxf(0,DataSchema.number(building.inventory_buffers.get("water"))) if building!=null else 0.0

static func total_stored(world) -> float:
	var total:=0.0
	for b in world.buildings:
		if b.kind=="storage": total+=stored(b)
	return minf(total,world.stock.water)

static func access_tiles(building) -> Array[Vector2i]:
	var result: Array[Vector2i]=[]
	var size: Vector2i=building.footprint()
	for x in range(building.tile.x-1,building.tile.x+size.x+1):
		result.append(Vector2i(x,building.tile.y-1))
		result.append(Vector2i(x,building.tile.y+size.y))
	for z in range(building.tile.y,building.tile.y+size.y):
		result.append(Vector2i(building.tile.x-1,z))
		result.append(Vector2i(building.tile.x+size.x,z))
	return result

static func free_access(world,s: SettlerData,tile: Vector2i) -> bool:
	if not world.walkable(tile): return false
	var point:=Definitions.tile_center(tile)
	for other in world.settlers:
		if other.inside_building>=0: continue
		if other==s: continue
		if other.position.distance_to(point)<1.5: return false
		if other.need_task=="water" and other.need_target==tile: return false
	return true

static func choose(world,s: SettlerData) -> Dictionary:
	var options: Array[Dictionary]=[]
	for b in world.buildings:
		if b.kind!="storage" or not world.usable_building(b) or stored(b)<1 or world.stock.water<1: continue
		for tile in access_tiles(b): options.append({"kind":"storage","building":b.id,"tile":tile})
	for tile in world.river_banks: options.append({"kind":"river","building":-1,"tile":tile})
	options.sort_custom(func(a,b): return s.position.distance_squared_to(Definitions.tile_center(a.tile))<s.position.distance_squared_to(Definitions.tile_center(b.tile)))
	for option in options:
		if free_access(world,s,option.tile) and not world.navigation.get_id_path(Definitions.world_tile(s.position),option.tile).is_empty(): return option
	return {}

static func valid(world,s: SettlerData) -> bool:
	if not world.walkable(s.need_target): return false
	if s.water_source.get("kind")=="river": return s.need_target in world.river_banks
	if s.water_source.get("kind")=="storage":
		var b=world.get_building(int(DataSchema.number(s.water_source.get("building"),-1)))
		return world.usable_building(b) and b.kind=="storage" and stored(b)>=1 and world.stock.water>=1 and s.need_target in access_tiles(b)
	return false

static func consume_nearby(world,s: SettlerData) -> bool:
	for b in world.buildings:
		if b.kind!="storage" or not world.usable_building(b): continue
		for tile in access_tiles(b):
			if s.position.distance_to(Definitions.tile_center(tile))<1.5 and consume_at(world,b): return true
	return false

static func consume_at(world,b) -> bool:
	if not world.usable_building(b) or stored(b)<1 or world.stock.water<1: return false
	b.inventory_buffers.water=stored(b)-1
	world.stock.water-=1
	world.GoodsAccounting.record(world,"water",0,1)
	return true

static func consume_stock(world,amount: float) -> void:
	world.GoodsAccounting.record(world,"water",0,minf(maxf(0,amount),world.stock.water))
	# Factories can use initial reserves; account for physically stored water too.
	var physically_stored:=0.0
	for b in world.buildings:
		if b.kind=="storage": physically_stored+=stored(b)
	var from_stores:=maxf(0,amount-maxf(0,world.stock.water-physically_stored))
	for b in world.buildings:
		if b.kind!="storage": continue
		var taken:=minf(stored(b),from_stores)
		b.inventory_buffers.water=stored(b)-taken
		from_stores-=taken
	world.stock.water=maxf(0,world.stock.water-amount)
