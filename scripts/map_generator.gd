extends RefCounted
## Deterministic terrain and deposit layout, independent of UI and rendering.
const RiverCourse = preload("res://scripts/river_course.gd")
static func populate(world) -> void:
	world.water_surface.clear()
	world.fixed_bridges.clear()
	for y in range(100):
		var span:=RiverCourse.main_span(y)
		for x in range(span.x, span.y + 1): world.water_tiles[Vector2i(x, y)] = true
	for y in range(58, 76):
		for x in range(64, 83):
			if Vector2(x - 73, y - 67).length() < 8: world.water_tiles[Vector2i(x, y)] = true
	# The western river falls 5.24 m down the annex in pools and rapids.
	for y in range(50, 100):
		var west:=RiverCourse.west_span(y)
		for x in range(west.x, west.y + 1):
			world.water_tiles[Vector2i(x, y)] = true
			world.water_surface[Vector2i(x, y)] = RiverCourse.west_level(y * 2.0 + 1.0)
	# Each cove's small bay, below its path down from the upland.
	for row in RiverCourse.WEST_COVE_ROWS:
		var bay:=RiverCourse.west_cove_bay(row)
		world.water_tiles[bay] = true
		world.water_surface[bay] = RiverCourse.west_level(row * 2.0 + 1.0)
	# The concrete bridge over the gorge, a fixed landmark.
	world.fixed_bridges = [{"rect": RiverCourse.west_bridge_rect(), "deck": RiverCourse.west_bridge_deck(), "kind": "concrete", "condition": 1.0}]
	var rng := RandomNumberGenerator.new()
	rng.seed = 24062026
	for index in range(90):
		var tile := Vector2i(rng.randi_range(31, 91), rng.randi_range(10, 89))
		if Rect2i(38, 37, 25, 22).has_point(tile) or world.water_tiles.has(tile): continue
		if Rect2i(66,47,11,11).has_point(tile): continue # Excavation and its work apron.
		world._add_resource("wood", tile, rng.randi_range(12, 25))
	world.caches.append(DataSchema.normalize("cache",{"id":"northwest_tools","location":[2,2],"discovered":false,"discovery_condition":{"skill":"exploration","radius":10},"contents":[{"good":"broken_tools","qty":20}]}))
	for record in [["coal", 38, 29, 250], ["scrap", 65, 44, 180], ["broken_glass", 62, 35, 120], ["clay", 34, 48, 300], ["berries", 41, 61, 80], ["berries", 58, 59, 80], ["mushrooms", 58, 30, 70], ["fish", 63, 67, 200], ["wild_game", 79, 40, 30]]:
		world._add_resource(str(record[0]), Vector2i(record[1], record[2]), int(record[3]))
	# Place named sites first so woodland cannot overwrite them. The west bank is
	# across the starting bridge; leave its approach and a connected trail lattice.
	for record in [["wild_game",8,28,30],["wild_game",12,62,30],["wild_game",7,78,30],["mushrooms",12,37,70],["mushrooms",8,69,70],["berries",10,21,80],["berries",14,56,80],["berries",11,83,80]]:
		world._add_resource(record[0],Vector2i(record[1],record[2]),record[3])
	world._add_resource("fish",Vector2i(20,48),300)
	var fishing: Dictionary = world.resources[-1]
	fishing.site_type = "river"
	fishing.regen_rate = 2.0
	fishing.capacity = 300.0
	for z in range(14,89):
		for x in range(4,18):
			if x%3==0 or z%4==0 or rng.randf()>0.38: continue
			var clearing := false
			for site in world.resources:
				if site.good!="wood" and Vector2(site.cell-Vector2i(x,z)).length()<2.1: clearing=true
			if clearing: continue
			var tile:=Vector2i(x,z)
			if world.water_tiles.has(tile): tile=_free_woodland_tile(world,tile)
			var amount:=rng.randi_range(15,30)
			if tile.x>=0: world._add_resource("wood",tile,amount)
	preload("res://scripts/map_expansion.gd").populate(world)
	# Fishing spots at the western river's coves, added last so every earlier resource
	# keeps its id.
	for row in RiverCourse.WEST_COVE_ROWS:
		world._add_resource("fish", RiverCourse.west_cove_fishing(row), 300)
		var cove_fishing: Dictionary = world.resources[-1]
		cove_fishing.site_type = "river"
		cove_fishing.regen_rate = 2.0
		cove_fishing.capacity = 300.0
	preload("res://scripts/outer_rivers.gd").populate(world)
	var refinery = world.Frontier.Refinery
	if refinery.ID not in world.frontier.omitted_houses and not refinery.clear_site(world):
		world.frontier.omitted_houses.append(refinery.ID)
	for site in world.Frontier.FACTORIES.values():
		if site.has("woodland") and site.id not in world.frontier.omitted_houses:
			if not world.Frontier.Factory.clear_trees(world,site.area,site.woodland,site.lane.grow(1)):
				world.frontier.omitted_houses.append(site.id)
	world.terrain_heights=world.Elevation.generate(world)

## Where the widened river covers a woodland spot, its tree takes the nearest free spot
## to the west in the same row (off the trail lattice and clear of named sites), so every
## later tree keeps its id and therefore its shape. (-1,-1) if the row has no room.
static func _free_woodland_tile(world,tile:Vector2i) -> Vector2i:
	while tile.x>=4:
		var free:bool=tile.x%3!=0 and not world.water_tiles.has(tile)
		for site in world.resources:
			if site.cell==tile or (site.good!="wood" and Vector2(site.cell-tile).length()<2.1): free=false
		if free: return tile
		tile.x-=1
	return Vector2i(-1,-1)
