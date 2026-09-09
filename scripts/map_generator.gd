extends RefCounted
## Deterministic terrain and deposit layout, independent of UI and rendering.
static func populate(world) -> void:
	for y in range(100):
		var river_x: int = 23 + roundi(sin(y * 0.075) * 5)
		for x in range(river_x, river_x + 4): world.water_tiles[Vector2i(x, y)] = true
	for y in range(58, 76):
		for x in range(64, 83):
			if Vector2(x - 73, y - 67).length() < 8: world.water_tiles[Vector2i(x, y)] = true
	var rng := RandomNumberGenerator.new()
	rng.seed = 24062026
	for index in range(90):
		var tile := Vector2i(rng.randi_range(31, 91), rng.randi_range(10, 89))
		if Rect2i(38, 37, 25, 22).has_point(tile) or world.water_tiles.has(tile): continue
		world._add_resource("wood", tile, rng.randi_range(12, 25))
	for record in [["coal", 38, 29, 250], ["scrap", 65, 44, 180], ["glass", 62, 35, 120], ["clay", 34, 48, 300], ["berries", 41, 61, 80], ["berries", 58, 59, 80], ["mushrooms", 58, 30, 70], ["fish", 63, 67, 200], ["wild_game", 79, 40, 30]]:
		world._add_resource(str(record[0]), Vector2i(record[1], record[2]), int(record[3]))
