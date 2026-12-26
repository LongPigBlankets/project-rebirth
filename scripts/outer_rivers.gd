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

# The former backdrop now ends on visible ground. Round the free ends of
# the wide channels into pools. Rendering and navigation share these tiles.
static func _cap(distance:float,width:int) -> int:
	var radius:=width*0.5
	if distance>=radius: return 0
	return roundi(radius-sqrt(maxf(0.0,radius*radius-pow(radius-distance,2.0))))

static func channels(water: Dictionary, level, apron := false) -> void:
	for x in range(-13 if apron else 0,180 if apron else 125):
		if apron and x >= 0 and x < 125: continue
		var bank := north_bank(x)
		var cut:=_cap(mini(x+13,179-x)+0.5,NORTH_WIDTH) if apron else 0
		for y in range(bank+cut,bank+NORTH_WIDTH-cut): water[Vector2i(x,y)] = level
	# The playable launch bank replaces the old decorative western
	# continuation. Both rendering and navigation use this same edge.
	if apron: return
	for y in range(50,100):
		var bank := west_bank(y)
		for x in range(bank,bank+WEST_WIDTH): water[Vector2i(x,y)] = level

static func populate(world) -> void:
	channels(world.water_tiles,true)
	# The two western channels join in a broad pool above the town.
	for j in range(20):
		var half:=roundi(sqrt(400.-j*j))
		var centre:=west_bank(100+j)+20
		for x in range(centre-half,centre+half):
			world.water_tiles[Vector2i(x,100+j)]=true
	for i in range(36):
		var y:=roundi(100.+12.*sin(i*PI/63.))
		for z in range(maxi(100,y-3),y+4):
			world.water_tiles[Vector2i(-42-i,z)]=true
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
