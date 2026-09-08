class_name BuildingData
extends Resource
## Tile anchor is the only stored building position; world position is derived.

@export var id: int = 0
@export var kind: String = "tent"
@export var display_name: String = "Communal tent"
@export var tile: Vector2i = Vector2i.ZERO
@export var quarter_turns: int = 0
@export var enabled: bool = true
@export_range(0, 100) var condition: float = 100.0
var progress: float = 0.0
var batches: int = 0
var status: String = "Unstaffed"

func footprint() -> Vector2i:
	var size: Vector2i = Definitions.BUILDINGS[kind].size
	return Vector2i(size.y, size.x) if quarter_turns % 2 != 0 else size

func world_position() -> Vector3:
	var center: Vector2 = Vector2(tile) + Vector2(footprint()) * 0.5
	return Vector3(center.x * Definitions.TILE_SIZE, 0, center.y * Definitions.TILE_SIZE)

func entrance_tile() -> Vector2i:
	var size := footprint()
	match quarter_turns % 4:
		0: return tile + Vector2i(size.x / 2, size.y)
		1: return tile + Vector2i(size.x, size.y / 2)
		2: return tile + Vector2i(size.x / 2, -1)
		_: return tile + Vector2i(-1, size.y / 2)

func to_dict() -> Dictionary:
	return {"id": id, "kind": kind, "name": display_name, "tile": [tile.x, tile.y],
		"rotation": quarter_turns, "enabled": enabled, "condition": condition,
		"progress": progress, "batches": batches}

static func from_dict(d: Dictionary) -> BuildingData:
	var b := BuildingData.new()
	b.id = int(d.id)
	b.kind = str(d.kind)
	b.display_name = str(d.name)
	b.tile = Vector2i(int(d.tile[0]), int(d.tile[1]))
	b.quarter_turns = posmod(int(d.rotation), 4)
	b.enabled = bool(d.enabled)
	b.condition = clampf(float(d.condition), 0, 100)
	b.progress = maxf(0, float(d.get("progress", 0)))
	b.batches = maxi(0, int(d.get("batches", 0)))
	return b
