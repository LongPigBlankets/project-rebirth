extends RefCounted
## Six-tile span: dry banks at both ends, four water tiles between them.
static func placement_error(world, candidate) -> String:
	var size: Vector2i = candidate.footprint()
	var horizontal: bool = candidate.quarter_turns % 2 == 0
	for across in range(2):
		for along in range(6):
			var cell: Vector2i = candidate.tile + (Vector2i(along, across) if horizontal else Vector2i(across, along))
			var water: bool = world.water_tiles.has(cell)
			if along in [0, 5] and water: return "Both bridge ends must rest on dry riverbanks."
			if along not in [0, 5] and not water: return "Place the bridge across four water tiles between dry banks."
	return ""
