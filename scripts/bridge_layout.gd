extends RefCounted
## Six-tile span: dry banks at both ends and water between them, four tiles wide or a
## three-tile narrows with the deck's first tile on the bank.
static func placement_error(world, candidate) -> String:
	var size: Vector2i = candidate.footprint()
	var horizontal: bool = candidate.quarter_turns % 2 == 0
	for across in range(2):
		var dry_under_deck:=0
		for along in range(6):
			var cell: Vector2i = candidate.tile + (Vector2i(along, across) if horizontal else Vector2i(across, along))
			var water: bool = world.water_tiles.has(cell)
			if along in [0, 5] and water: return "Both bridge ends must rest on dry riverbanks."
			# Decks sit at floodplain height; the western river runs in a gorge.
			if water and world.has_method("water_level") and world.water_level(cell) > -0.11: return "Bridges cross the floodplain river, not the western gorge."
			if along not in [0, 5] and not water:
				if along in [1, 4] and dry_under_deck==0:
					dry_under_deck+=1
					continue
				return "Place the bridge across three or four water tiles between dry banks."
	return ""
