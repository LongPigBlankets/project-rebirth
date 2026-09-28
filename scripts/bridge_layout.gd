extends RefCounted
## A bridge spans 2 to 10 m of water (1 to 5 tiles) and ends one tile onto dry bank at
## each side, two tiles wide. The span follows the water where it is placed: bank corners
## may reach under either end of the deck, never its middle. Graded bridges with their
## own spans and loads (wood, stone, metal, concrete) come later.
const MIN_SPAN:=1
const MAX_SPAN:=5
const ERROR_SPAN:="Place the bridge across 2 to 10 m of water, with dry bank at both ends."

## Water tiles a bridge anchored at `tile` would span, eastward for even quarter turns
## and southward for odd ones; 0 when there is no crossing there.
static func span_at(world, tile: Vector2i, quarter_turns: int) -> int:
	for span in range(MIN_SPAN, MAX_SPAN + 1):
		if _fits(world, tile, quarter_turns, span): return span
	return 0

static func placement_error(world, candidate) -> String:
	var span := int(candidate.stats.get("span", 0))
	if span < MIN_SPAN or span > MAX_SPAN or not _fits(world, candidate.tile, candidate.quarter_turns, span): return ERROR_SPAN
	var size: Vector2i = candidate.footprint()
	for x in range(size.x):
		for z in range(size.y):
			var cell: Vector2i = candidate.tile + Vector2i(x, z)
			# Decks sit at floodplain height; the western river runs in a gorge.
			if world.water_tiles.has(cell) and world.has_method("water_level") and world.water_level(cell) > -0.11:
				return "Bridges cross the floodplain river and the pond; the western gorge has its concrete bridge."
	return ""

static func _fits(world, tile: Vector2i, quarter_turns: int, span: int) -> bool:
	var along := Vector2i.RIGHT if quarter_turns % 2 == 0 else Vector2i.DOWN
	var across := Vector2i.DOWN if quarter_turns % 2 == 0 else Vector2i.RIGHT
	for row in range(2):
		var start: Vector2i = tile + across * row
		if world.water_tiles.has(start) or world.water_tiles.has(start + along * (span + 1)): return false
		var water := 0
		for i in range(1, span + 1):
			if world.water_tiles.has(start + along * i): water += 1
			elif i != 1 and i != span: return false
		if water == 0: return false
	return true
