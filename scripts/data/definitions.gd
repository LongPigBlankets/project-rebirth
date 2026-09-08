class_name Definitions
extends RefCounted

const TILE_SIZE: float = 2.0
const MAP_SIZE: int = 100
const TICK: float = 0.5
const SETTLER_COLORS: Array[Color] = [Color("a18b4c"), Color("526f8a"), Color("a16d7e"), Color("59775d"), Color("b4b4ac")]
const BUILDINGS: Dictionary = {
	"tent": {"name": "Communal tent", "size": Vector2i(6, 4), "color": Color("827d68"), "workers": 0, "seconds": 0.0, "inputs": {}, "outputs": {}, "description": "Shared shelter for 20. An entrance must remain clear."},
	"kiln": {"name": "Rudimentary kiln", "size": Vector2i(3, 3), "color": Color("765247"), "workers": 2, "seconds": 20.0, "inputs": {"clay": 2, "wood": 1}, "outputs": {"brick": 2}, "description": "Fire clay into bricks. 2 clay + 1 wood → 2 bricks."},
	"workshop": {"name": "Rudimentary workshop", "size": Vector2i(4, 4), "color": Color("64685d"), "workers": 3, "seconds": 30.0, "inputs": {"scrap": 2, "wood": 1}, "outputs": {"parts": 1}, "description": "Recover useful fittings. 2 scrap + 1 wood → 1 part."},
	"pump": {"name": "Water pump", "size": Vector2i(2, 2), "color": Color("496b6e"), "workers": 1, "seconds": 10.0, "inputs": {}, "outputs": {"water": 4}, "description": "Hand-operated. Must stand within 3 tiles of water."},
	"boiler": {"name": "Boiler", "size": Vector2i(3, 2), "color": Color("59666e"), "workers": 2, "seconds": 20.0, "inputs": {"water": 2, "coal": 1}, "outputs": {"hot_water": 2}, "description": "Heat water for camp comfort. 2 water + 1 coal → 2 hot water."}
}
const RESOURCE_TYPES: Dictionary = {
	"wood": {"name": "Trees", "color": Color("42664b")},
	"coal": {"name": "Bog coal", "color": Color("4a4844")},
	"scrap": {"name": "Scrap iron", "color": Color("9a6550")},
	"glass": {"name": "Broken glass", "color": Color("96c1bf")},
	"clay": {"name": "Clay bank", "color": Color("b99165")},
	"berries": {"name": "Wild berries", "color": Color("a56379")},
	"mushrooms": {"name": "Mushrooms", "color": Color("d5cbb0")},
	"fish": {"name": "Pond fishing", "color": Color("669aa0")},
	"hides": {"name": "Wildlife / hides", "color": Color("9d825f")}
}

static func tile_center(tile: Vector2i) -> Vector3:
	return Vector3((tile.x + 0.5) * TILE_SIZE, 0, (tile.y + 0.5) * TILE_SIZE)

static func world_tile(point: Vector3) -> Vector2i:
	return Vector2i(floori(point.x / TILE_SIZE), floori(point.z / TILE_SIZE))
