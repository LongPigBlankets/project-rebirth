extends RefCounted
## Banks are tile coordinates. Keep straight reaches for the full width of
## the crossings, then let the rivers bend without changing their widths.
const NORTH := Vector2i(72,-57)
const WEST := Vector2i(-111,68)
const NORTH_WIDTH := 15
const WEST_WIDTH := 40

static func north_bank(x: int) -> int:
	var d := x - clampi(x,68,83)
	return NORTH.y + 1 + roundi(3.0*sin(d*0.088) + 1.5*sin(d*0.16))

static func west_bank(y: int) -> int:
	var d := y - clampi(y,65,82)
	return WEST.x + 1 + roundi(3.0*sin(d*0.11))

static func channels(water: Dictionary, level, apron := false) -> void:
	for x in range(-13 if apron else 0,180 if apron else 125):
		if apron and x >= 0 and x < 125: continue
		var bank := north_bank(x)
		for y in range(bank,bank+NORTH_WIDTH): water[Vector2i(x,y)] = level
	for y in range(-150 if apron else 50,180 if apron else 100):
		if apron and y >= 50 and y < 100: continue
		var bank := west_bank(y)
		for x in range(bank,bank+WEST_WIDTH): water[Vector2i(x,y)] = level

static func populate(world) -> void:
	channels(world.water_tiles,true)
	# Join the original river mouth to the new channel in both map variants.
	for x in range(12,35):
		if not world.water_tiles.has(Vector2i(x,-25)): continue
		for y in range(north_bank(x)+NORTH_WIDTH,-25):
			world.water_tiles[Vector2i(x,y)] = true
	var rng := RandomNumberGenerator.new()
	rng.seed = 13122026
	for area in [Rect2i(0,-75,125,50),Rect2i(-130,50,80,50)]:
		for y in range(area.position.y,area.end.y):
			for x in range(area.position.x,area.end.x):
				var tile := Vector2i(x,y)
				if world.water_tiles.has(tile) or x%5 == 0 or y%5 == 0: continue
				if (y<0 and x>=69 and x<=82) or (x<0 and y>=65 and y<=82): continue
				if rng.randf() < 0.059: world._add_resource("wood",tile,rng.randi_range(12,28))
