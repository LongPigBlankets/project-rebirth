extends RefCounted
## An additive expansion: legacy coordinates and depleted deposits are untouched.
static func populate(world) -> void:
	var data: Dictionary=preload("res://scripts/data/catalog.gd").document("map_features")
	var cache: Dictionary=DataSchema.normalize("cache",data.cache)
	for existing in world.caches:
		if existing.id==cache.id: return
	world.caches.append(cache)
	var rng:=RandomNumberGenerator.new()
	rng.seed=int(data.forest.seed)
	var bounds: Array=data.forest.bounds
	var center:=DataSchema.vector2i_value(cache.location)
	for y in range(int(bounds[1]),int(bounds[1]+bounds[3])):
		for x in range(int(bounds[0]),int(bounds[0]+bounds[2])):
			# A clear approach and cross-paths guarantee the 10m discovery radius is reachable.
			if x%4==0 or y%4==0 or Vector2(Vector2i(x,y)-center).length()<2.5 or rng.randf()>float(data.forest.density): continue
			world._add_resource("wood",Vector2i(x,y),rng.randi_range(15,30))
	for y in range(-25,0):
		var span:=preload("res://scripts/river_course.gd").main_span(y)
		for x in range(span.x,span.y+1): world.water_tiles[Vector2i(x,y)]=true
	# Standing water in the northern backswamp: pools at the floodplain level.
	var swamp:=preload("res://scripts/north_swamp.gd")
	for y in range(swamp.RECT.position.y,swamp.RECT.end.y):
		for x in range(swamp.RECT.position.x,swamp.RECT.end.x):
			if swamp.pool(Vector2i(x,y)): world.water_tiles[Vector2i(x,y)]=true
