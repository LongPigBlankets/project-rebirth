extends RefCounted
## Physical water access: reachable river banks or water actually hauled to storage.
const SIDES=[Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]
const Elevation=preload("res://scripts/terrain_elevation.gd")
## Highest a bank may stand above the water for someone to drink from it.
const DRINK_REACH:=0.75

static func rebuild_banks(world) -> void:
	world.river_banks.clear()
	world._lookup.water_map=0
	world._lookup.bank_groups.clear()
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
			elif Definitions.in_valley(next) and Elevation.level(world.terrain_heights,next)-world.water_level(tile)<=DRINK_REACH: banks[next]=true
	for tile in banks: world.river_banks.append(tile)

static func stored(building) -> float:
	return maxf(0,DataSchema.number(building.inventory_buffers.get("water"))) if building!=null else 0.0

static func total_stored(world) -> float:
	var total:=0.0
	for b in world.buildings:
		if Definitions.general_store(b.kind): total+=stored(b)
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
	if world._lookup.assigning:
		world._lookup.index_water(world)
		return world._lookup.water.get(tile,s.id)==s.id
	var point:=Definitions.tile_center(tile)
	for other in world.settlers:
		if other.inside_building>=0: continue
		if other==s: continue
		if other.position.distance_to(point)<1.5: return false
		if other.need_task=="water" and other.need_target==tile: return false
	return true

static func unclaimed(world,b,s:SettlerData) -> bool:
	var remaining:=int(stored(b))
	if remaining<1: return false
	for person in world.settlers:
		if person!=s and person.need_task=="water" and person.water_source.get("building",-1)==b.id:
			remaining-=1
			if remaining==0: return false
	return true

static func choose(world,s: SettlerData) -> Dictionary:
	if world._lookup.assigning and world._core!=null and world._core.water_choices.has(s):
		return world._core.take_water(world,s)
	var nav=world.navigation
	if world._lookup.assigning and world._core!=null and not nav.exterior_sites and nav.region.has_point(Definitions.world_tile(s.position)) and nav._native!=null and not nav._components.is_empty() and nav._overlay.is_empty():
		return _native_choice(world,s)
	world._lookup.water_map=0
	return _script_choice(world,s)

static func _index_sources(world,stores:Array) -> void:
	var lookup=world._lookup
	var nav=world.navigation
	lookup.index_water(world)
	var centers:=PackedVector3Array()
	var sources:=PackedInt64Array()
	# The last group is the river. Strict distance comparisons retain the
	# first store, entrance and bank on ties, even for overlapping tiles.
	for i in stores.size()+1:
		var b=stores[i] if i<stores.size() else null
		if b!=null and not Definitions.general_store(b.kind): continue
		for tile in access_tiles(b) if b!=null else world.river_banks:
			if not world.walkable(tile): continue
			var cell:int=nav._id(tile)
			centers.append(Definitions.tile_center(tile))
			sources.append(cell)
			sources.append(nav._components[cell])
			sources.append(b.id if b!=null else -1)
			sources.append(lookup.water.get(tile,-1))
	lookup.water_map=nav._native.get_instance_id()
	lookup.water_edits.clear()
	for other in world.settlers:
		if other.need_task=="water" and other.water_source.get("building",-1)>=0:
			lookup.claim_store(other,other.water_source.building)
	var start:=Time.get_ticks_usec() if world._profile!=null else 0
	var valid:bool=world._core.engine.index_water(centers,sources)
	assert(valid)
	if world._profile!=null: world._profile.cross(&"index_water",start,centers.size()*44,1)

static func _native_choice(world,s:SettlerData) -> Dictionary:
	var from:=Definitions.world_tile(s.position)
	if not world.walkable(from): return {}
	var nav=world.navigation
	var lookup=world._lookup
	var stores:Array=lookup.stores if lookup.sites_ready else world.buildings
	if lookup.water_map!=nav._native.get_instance_id(): _index_sources(world,stores)
	if world._profile!=null: world._profile.water_stage(&"indexes")
	var balances:=PackedInt64Array()
	if world.stock.water>=1:
		for b in stores:
			if not Definitions.general_store(b.kind) or not world.usable_building(b): continue
			var units:=int(stored(b))
			if units>0:
				balances.append(b.id)
				balances.append(units)
	if world._profile!=null: world._profile.water_stage(&"storage")
	var t:=Time.get_ticks_usec() if world._profile!=null else 0
	var result:PackedInt64Array=world._core.engine.choose_water(s.id,s.position,nav._components[nav._id(from)],balances,lookup.water_edits)
	if world._profile!=null:
		world._profile.cross(&"choose_water",t,28+8*(balances.size()+lookup.water_edits.size()),8*result.size())
		world._profile.water_stage(&"candidates")
	lookup.water_edits.clear()
	var found:={}
	if not result.is_empty():
		var width:int=nav.region.size.x
		var tile:Vector2i=nav.region.position+Vector2i(result[0]%width,result[0]/width)
		found={"kind":"storage" if result[1]>=0 else "river","building":result[1],"tile":tile}
	# In verification mode the reference performs the single live claim.
	if world._profile!=null and world._profile.get("verify_workers")==true:
		var reference:=_script_choice(world,s)
		assert(found==reference,"Water source mismatch for %s at %s"%[s.id,world.elapsed])
		return reference
	if not found.is_empty():
		if not nav.can_reach(from,found.tile): return {}
		lookup.water[found.tile]=s.id
	return found

static func _script_choice(world,s:SettlerData) -> Dictionary:
	var options: Array[Dictionary]=[]
	for b in (world._lookup.stores if world._lookup.sites_ready else world.buildings):
		if not Definitions.general_store(b.kind) or not world.usable_building(b) or world.stock.water<1 or not unclaimed(world,b,s): continue
		for tile in access_tiles(b): options.append({"kind":"storage","building":b.id,"tile":tile})
	# Scan for the closest free point first. Only retry when a bank is
	# unreachable. Equal distances retain source order.
	var from:=Definitions.world_tile(s.position)
	if not world.walkable(from): return {}
	if world._profile!=null: world._profile.water_stage(&"storage")
	if world._lookup.assigning: world._lookup.index_water(world)
	# Standalone queries can follow map edits outside a service pass.
	if not world._lookup.assigning: world._lookup.bank_groups.clear()
	var groups:Array=world._lookup.index_banks(world)
	if world._profile!=null: world._profile.water_stage(&"indexes")
	var rejected:={}
	while true:
		var best:=INF
		var found:={}
		for opt in options:
			var d:=s.position.distance_squared_to(Definitions.tile_center(opt.tile))
			if d<best and not rejected.has(opt.tile) and free_access(world,s,opt.tile) and world.navigation.connected_if_known(from,opt.tile):
				best=d
				found=opt
		var order:=-1
		for group in groups:
			# Distance to the bounding rectangle is a lower bound. Preserve
			# storage-first ties and the original index across different bins.
			if s.position.distance_squared_to(s.position.clamp(group.low,group.high))>best: continue
			for i in group.indices.size():
				var d:=s.position.distance_squared_to(group.centers[i])
				var index:int=group.indices[i]
				if d>best or (d==best and index>=order): continue
				var tile:Vector2i=world.river_banks[index]
				if rejected.has(tile) or not free_access(world,s,tile): continue
				if not world.navigation.connected_if_known(from,tile): continue
				best=d
				order=index
		if order>=0: found={"kind":"river","building":-1,"tile":world.river_banks[order]}
		if world._profile!=null: world._profile.water_stage(&"candidates")
		if found.is_empty(): break
		var reachable:bool=world.navigation.can_reach(from,found.tile)
		if world._profile!=null: world._profile.water_stage(&"reachability")
		if reachable:
			if world._lookup.assigning: world._lookup.water[found.tile]=s.id
			if world._profile!=null: world._profile.water_stage(&"reservation")
			return found
		rejected[found.tile]=true
	return {}

static func valid(world,s: SettlerData) -> bool:
	if not world.walkable(s.need_target): return false
	if s.water_source.get("kind")=="river": return s.need_target in world.river_banks
	if s.water_source.get("kind")=="storage":
		var b=world.get_building(int(DataSchema.number(s.water_source.get("building"),-1)))
		return world.usable_building(b) and Definitions.general_store(b.kind) and stored(b)>=1 and world.stock.water>=1 and s.need_target in access_tiles(b)
	return false

static func consume_nearby(world,s: SettlerData) -> bool:
	for b in world.buildings:
		if not Definitions.general_store(b.kind) or not world.usable_building(b): continue
		for tile in access_tiles(b):
			if s.position.distance_to(Definitions.tile_center(tile))<1.5 and unclaimed(world,b,s) and consume_at(world,b): return true
	return false

static func consume_at(world,b) -> bool:
	if not world.usable_building(b) or stored(b)<1 or world.stock.water<1: return false
	b.inventory_buffers.water=stored(b)-1
	world.stock.water-=1
	world.GoodsAccounting.record(world,"water",0,1)
	return true

static func consume_stock(world,amount: float,committed:float=-1.0) -> void:
	world.GoodsAccounting.record(world,"water",0,minf(maxf(0,amount),world.stock.water))
	# Factories can use initial reserves; account for physically stored water too.
	var physically_stored:=0.0
	for b in world.buildings:
		if Definitions.general_store(b.kind): physically_stored+=stored(b)
	var from_stores:=maxf(0,amount-maxf(0,world.stock.water-physically_stored))
	for b in world.buildings:
		if not Definitions.general_store(b.kind): continue
		var taken:=minf(stored(b),from_stores)
		b.inventory_buffers.water=stored(b)-taken
		from_stores-=taken
	world.stock.water=committed if committed>=0 else maxf(0,world.stock.water-amount)
