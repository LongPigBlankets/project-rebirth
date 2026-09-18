class_name BuildingData
extends Resource
## Tile anchor is the only stored building position; world position is derived.

@export var id: int = 0
@export var kind: String = "tent"
@export var display_name: String = "Communal tent"
@export var tile: Vector2i = Vector2i.ZERO
@export var quarter_turns: int = 0
@export var enabled: bool = true
@export_range(0, 1) var condition: float = 1.0
@export var hp: float = 100.0
@export var current_recipe: String = ""
@export var mode: String = "production"
var staff_assigned: Array = []
var inventory_buffers: Dictionary = {}
var stats: Dictionary = {}
var progress: float = 0.0
var batches: int = 0
var status: String = "Unstaffed"

func footprint() -> Vector2i:
	var type := DataSchema.normalize("building_type", Definitions.BUILDING_TYPES.get(kind))
	var size := DataSchema.vector2i_value(type.footprint, Vector2i.ONE)
	return Vector2i(size.y, size.x) if quarter_turns % 2 != 0 else size

func world_position() -> Vector3:
	var center: Vector2 = Vector2(tile) + Vector2(footprint()) * 0.5
	return Vector3(center.x * Definitions.TILE_SIZE, 0, center.y * Definitions.TILE_SIZE)

func entrance_tile() -> Vector2i:
	var size := footprint()
	if kind == "bridge": return tile + (Vector2i(0, size.y / 2) if quarter_turns % 2 == 0 else Vector2i(size.x / 2, 0))
	match quarter_turns % 4:
		0: return tile + Vector2i(size.x / 2, size.y)
		1: return tile + Vector2i(size.x, size.y / 2)
		2: return tile + Vector2i(size.x / 2, -1)
		_: return tile + Vector2i(-1, size.y / 2)

func to_dict() -> Dictionary:
	return {"id": id, "kind": kind, "name": display_name, "tile": [tile.x, tile.y],
		"rotation": quarter_turns, "enabled": enabled, "condition": condition,
		"schema_version": DataSchema.VERSION, "building_type": kind, "position": [tile.x, tile.y],
		"hp": hp, "current_recipe": current_recipe, "mode": mode,
		"staff_assigned": staff_assigned, "inventory_buffers": inventory_buffers, "stats": stats,
		"progress": progress, "batches": batches}

func entry_tiles() -> Array[Vector2i]:
	var entry:=entrance_tile()
	var side:=Vector2i.RIGHT if quarter_turns%2==0 else Vector2i.DOWN
	return [entry,entry-side,entry+side]

func work_tiles() -> Array[Vector2i]:
	var result: Array[Vector2i]=[]
	var size:=footprint()
	# Work stands wrap around the work area; the entry apron remains clear.
	for x in range(size.x):
		for y in [-1,size.y]:
			var point:=tile+Vector2i(x,y)
			if point not in entry_tiles(): result.append(point)
	for y in range(size.y):
		for x in [-1,size.x]:
			var point:=tile+Vector2i(x,y)
			if point not in entry_tiles(): result.append(point)
	result.resize(mini(result.size(),Definitions.worker_slots(kind,current_recipe)))
	return result

func pollution_cell() -> Vector2i:
	return tile

func accident_multiplier() -> float:
	return 1.0 + (1.0 - clampf(condition, 0.0, 1.0))

static func from_dict(source: Variant) -> BuildingData:
	var d := DataSchema.dictionary(source)
	var b := BuildingData.new()
	var record := DataSchema.normalize("building_instance", d)
	b.id = record.id
	b.kind = DataSchema.string_value(d.get("building_type"), DataSchema.string_value(d.get("kind"), "tent"))
	if not Definitions.BUILDING_TYPES.has(b.kind): b.kind = "tent"
	b.display_name = DataSchema.string_value(d.get("name"), Definitions.BUILDINGS[b.kind].name)
	b.tile = DataSchema.vector2i_value(d.get("position", d.get("tile")))
	b.quarter_turns = posmod(record.rotation, 4)
	b.enabled = d.get("enabled") != false
	var saved_condition := DataSchema.number(d.get("condition"), 1.0)
	var default_version := 2 if d.has("building_type") else 1
	if DataSchema.number(d.get("schema_version"), default_version) < 2 and d.get("condition") != null: saved_condition /= 100.0
	b.condition = clampf(saved_condition, 0, 1)
	b.hp = clampf(record.hp, 0, DataSchema.normalize("building_type", Definitions.BUILDING_TYPES[b.kind]).max_hp)
	b.current_recipe = record.current_recipe
	b.mode = record.mode
	b.staff_assigned = record.staff_assigned
	b.inventory_buffers = record.inventory_buffers
	b.stats = record.stats
	b.progress = maxf(0, DataSchema.number(d.get("progress")))
	b.batches = maxi(0, int(DataSchema.number(d.get("batches"))))
	return b
