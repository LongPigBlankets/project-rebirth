extends RefCounted
## Finds places on whatever map there is, so a test never has to write one down.
const Land=preload("res://scripts/world_extent.gd")
const Elevation=preload("res://scripts/terrain_elevation.gd")

## Level, dry, empty ground, for a test that needs room and does not care about the map.
static func clear(w:WorldState,area:Rect2i) -> void:
	for deposit in w.resources:
		if area.has_point(DataSchema.vector2i_value(deposit.cell)): deposit.quantity=0; deposit.exhausted=true
	for y in range(area.position.y,area.end.y):
		for x in range(area.position.x,area.end.x):
			w.terrain_heights.erase(Vector2i(x,y)); w.water_tiles.erase(Vector2i(x,y))
	w.rebuild_navigation()

## The nearest place to `near` where this building can stand, searched outward ring by ring. Vector2i.MAX when there is none within reach.
static func site(w:WorldState,kind:String,near:Vector2i,turns:int=0,reach:int=60) -> Vector2i:
	for ring in range(reach):
		for y in range(-ring,ring+1):
			for x in range(-ring,ring+1):
				if maxi(absi(x),absi(y))==ring and w.placement_error(kind,near+Vector2i(x,y),turns,-1,true).is_empty(): return near+Vector2i(x,y)
	return Vector2i.MAX

## Random places all over the world that pass a test, always the same ones for the same seed and map.
static func places(want:int,accept:Callable,seed_value:int=7,tries:int=60000,area:Rect2i=Land.REGION) -> Array[Vector2i]:
	var rng:=RandomNumberGenerator.new(); rng.seed=seed_value; var found:Array[Vector2i]=[]
	for i in range(tries):
		var tile:=area.position+Vector2i(rng.randi_range(0,area.size.x-1),rng.randi_range(0,area.size.y-1))
		if accept.call(tile): found.append(tile)
		if found.size()==want: break
	return found

## The nearest place to `near` where several buildings can stand together, each `parts` entry a kind and its offset from the first.
static func row(w:WorldState,parts:Array,near:Vector2i,reach:int=90) -> Vector2i:
	for ring in range(reach):
		for y in range(-ring,ring+1):
			for x in range(-ring,ring+1):
				if maxi(absi(x),absi(y))!=ring: continue
				var at:=near+Vector2i(x,y)
				if parts.all(func(part): return w.placement_error(part[0],at+part[1],0,-1,true).is_empty()): return at
	return Vector2i.MAX

## Level dry blocks of open meadow, `size` tiles square, nearest the camp first: no water within a few tiles, no deposit, building, ruin or street.
static func meadows(w:WorldState,size:int,want:int,reach:int=60) -> Array[Rect2i]:
	var taken:={}; var found:Array[Rect2i]=[]
	for deposit in w.resources: taken[DataSchema.vector2i_value(deposit.cell)]=true
	for ring in range(4,reach,2):
		for y in range(-ring,ring+1,2):
			for x in range(-ring,ring+1,2):
				if maxi(absi(x),absi(y))!=ring: continue
				var block:=Rect2i(w.depot+Vector2i(x,y),Vector2i(size,size))
				if found.any(func(other): return other.intersects(block)) or not _meadow(w,block,taken): continue
				found.append(block)
				if found.size()==want: return found
	return found
static func _meadow(w:WorldState,block:Rect2i,taken:Dictionary) -> bool:
	if not w.navigation.region.encloses(block.grow(3)) or preload("res://scripts/street_plan.gd").overlaps(block.grow(2)): return false
	for y in range(block.position.y-3,block.end.y+3):
		for x in range(block.position.x-3,block.end.x+3):
			var tile:=Vector2i(x,y)
			if w.water_tiles.has(tile) or w.terrain_heights.has(tile): return false
			if block.has_point(tile) and (taken.has(tile) or not w.walkable(tile)): return false
	return true
