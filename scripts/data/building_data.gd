class_name BuildingData
extends Resource
## Tile anchor is the only stored building position; world position is derived.

@export var id: int = 0
@export var kind: String = "tent"
@export var display_name: String = "Communal tent"
@export var tile: Vector2i = Vector2i.ZERO
@export var quarter_turns: int = 0
@export var enabled: bool = true
var priority: int = 3 # 1 highest, 5 lowest.
@export_range(0, 1) var condition: float = 1.0
@export var hp: float = 100.0
@export var current_recipe: String = ""
@export var mode: String = "production"
var staff_assigned: Array = []
var inventory_buffers: Dictionary = {}
var stats: Dictionary = {}
var hydro_connections: Dictionary = {} # Optional committed elevations; old saves stay unconfigured.
var hydro_connection_error: String = ""

func set_hydro_heights(input_m: float, output_m: float, bed_local_y: float, expected_revision: int = -1) -> String:
	return preload("res://scripts/hydro_connections.gd").commit(self,input_m,output_m,bed_local_y,expected_revision)

var progress: float = 0.0
var batches: int = 0
var status: String = "Unstaffed"
var under_construction: bool=false # Missing in older saves means already built.
var construction_progress: float=0.0
var furnace_layout: int=3 # 1: saved compact 3x3; 2: saved long 6x3; 3: approved 5x5.

func worker_capacity() -> int:
	return 2 if under_construction else Definitions.worker_slots(kind,current_recipe)

func footprint() -> Vector2i:
	var type := DataSchema.normalize("building_type", Definitions.BUILDING_TYPES.get(kind))
	var size := DataSchema.vector2i_value(type.footprint, Vector2i.ONE)
	if kind == "quarry_wall_support_g1": size = preload("res://scripts/mine_support.gd").size(int(stats.get("wall_angle",0)))
	if stats.get("survey_layout") == 1: size = Vector2i(2,1)
	if kind=="furnace" and furnace_layout==1: size=Vector2i(3,3)
	if kind=="furnace" and furnace_layout==2: size=Vector2i(6,3)
	return Vector2i(size.y, size.x) if quarter_turns % 2 != 0 else size

func world_position() -> Vector3:
	var center: Vector2 = Vector2(tile) + Vector2(footprint()) * 0.5
	return Vector3(center.x * Definitions.TILE_SIZE, 0, center.y * Definitions.TILE_SIZE)

func entrance_tile() -> Vector2i:
	if kind in ["mine_control_g1","mine_control_g2","mine_control_g3","mine_control_g4"]:
		var landing := Vector3(7,0,3) if kind=="mine_control_g2" else Vector3(-5,0,3)
		if kind=="mine_control_g3": landing=Vector3(9,0,5)
		if kind=="mine_control_g4": landing=Vector3(11,0,12)
		var approach:=landing.rotated(Vector3.UP,-quarter_turns*PI*0.5)
		return Definitions.world_tile(world_position()+approach)
	if Definitions.BUILDING_TYPES[kind].get("module",false):
		return work_tiles()[0]
	var size := footprint()
	if kind == "bridge": return tile + (Vector2i(0, size.y / 2) if quarter_turns % 2 == 0 else Vector2i(size.x / 2, 0))
	match quarter_turns % 4:
		0: return tile + Vector2i(size.x / 2, size.y)
		1: return tile + Vector2i(size.x, size.y / 2)
		2: return tile + Vector2i(size.x / 2, -1)
		_: return tile + Vector2i(-1, size.y / 2)

func to_dict() -> Dictionary:
	return {"id": id, "kind": kind, "name": display_name, "tile": [tile.x, tile.y],
		"rotation": quarter_turns, "enabled": enabled, "condition": condition,"priority":priority,"furnace_layout":furnace_layout,
		"schema_version": DataSchema.VERSION, "building_type": kind, "position": [tile.x, tile.y],
		"hp": hp, "current_recipe": current_recipe, "mode": mode,
		"staff_assigned": staff_assigned, "inventory_buffers": inventory_buffers, "stats": stats,
		"hydro_connections": hydro_connections.duplicate(true), "progress": progress, "batches": batches,"under_construction":under_construction,"construction_progress":construction_progress}

func entry_tiles() -> Array[Vector2i]:
	if kind in ["trap","palisade","fortification"]: return []
	if Definitions.BUILDING_TYPES[kind].get("module",false):
		return [] # Operators approach any available perimeter stand directly.
	var entry:=entrance_tile()
	if kind in ["mine_control_g1","mine_control_g2","mine_control_g3","mine_control_g4"]: return [entry]
	var side:=Vector2i.RIGHT if quarter_turns%2==0 else Vector2i.DOWN
	if kind=="boiler":
		var entries:Array[Vector2i]=[entry,entry-side,entry+side]
		for p in preload("res://scripts/industrial_modules.gd").ports(self): entries.erase(p.cell+p.direction)
		return entries
	return [entry,entry-side,entry+side]

func work_tiles() -> Array[Vector2i]:
	if kind == "block_handling_g1":
		var winch_side: Array[Vector2i] = []
		for local in [Vector3(-2,0,5),Vector3(0,0,5)]:
			winch_side.append(Definitions.world_tile(world_position()+local.rotated(Vector3.UP,-quarter_turns*PI/2)))
		return winch_side
	if Definitions.BUILDING_TYPES[kind].get("module",false):
		var stands: Array[Vector2i]=[]
		var size:=footprint()
		var port_access: Array[Vector2i]=[]
		for p in preload("res://scripts/industrial_modules.gd").ports(self): port_access.append(p.cell+p.direction)
		# Alternative stands keep existing connected compounds usable. Access
		# reservations choose two reachable, unoccupied tiles, never an item port.
		for x in range(size.x):
			for y in [-1,size.y]:
				var point:=tile+Vector2i(x,y)
				if point not in port_access: stands.append(point)
		for y in range(size.y):
			for x in [-1,size.x]:
				var point:=tile+Vector2i(x,y)
				if point not in port_access: stands.append(point)
		return stands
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
	if kind=="boiler":
		for p in preload("res://scripts/industrial_modules.gd").ports(self): result.erase(p.cell+p.direction)
	result.resize(mini(result.size(),worker_capacity()))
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
	b.furnace_layout=clampi(int(DataSchema.number(d.get("furnace_layout"),1)),1,3) if b.kind=="furnace" else 3
	b.display_name = DataSchema.string_value(d.get("name"), Definitions.BUILDINGS[b.kind].name)
	# Preserve the old type ID and custom names in existing saves.
	if b.kind=="exhaust_tower" and b.display_name=="Exhaust Tower": b.display_name="Rudimentary Exhaust"
	if b.kind=="piston_chamber" and b.display_name=="Piston Chamber": b.display_name="Shaft: Straight"
	b.tile = DataSchema.vector2i_value(d.get("position", d.get("tile")))
	b.quarter_turns = posmod(record.rotation, 4)
	b.enabled = d.get("enabled") != false
	b.priority=clampi(int(DataSchema.number(d.get("priority"),3)),1,5)
	var saved_condition := DataSchema.number(d.get("condition"), 1.0)
	var default_version := 2 if d.has("building_type") else 1
	if DataSchema.number(d.get("schema_version"), default_version) < 2 and d.get("condition") != null: saved_condition /= 100.0
	b.condition = clampf(saved_condition, 0, 1)
	b.hp = clampf(record.hp, 0, DataSchema.normalize("building_type", Definitions.BUILDING_TYPES[b.kind]).max_hp)
	b.current_recipe = record.current_recipe
	b.mode = record.mode
	b.staff_assigned = record.staff_assigned
	preload("res://scripts/heat_contract.gd").migrate_building(record)
	b.inventory_buffers = record.inventory_buffers
	b.stats = record.stats
	if b.kind in ["survey_and_assay_g2","survey_and_assay_g3"] and not b.stats.has("survey_layout"):
		b.stats.survey_layout = 1 # The first stations used the G1 shelter and reservation.
	if b.kind == "quarry_wall_support_g1":
		b.stats.wall_tiers = clampi(int(DataSchema.number(b.stats.get("wall_tiers"),1)),1,3)
		var angle := int(DataSchema.number(b.stats.get("wall_angle"),0))
		b.stats.wall_angle = angle if angle in preload("res://scripts/mine_support.gd").ANGLES else 0
	b.hydro_connections = DataSchema.dictionary(d.get("hydro_connections")).duplicate(true)
	b.hydro_connection_error = preload("res://scripts/hydro_connections.gd").error(b.kind,b.hydro_connections) if not b.hydro_connections.is_empty() else ""
	if not b.hydro_connections.is_empty() and b.hydro_connection_error.is_empty():
		b.hydro_connections.version=int(b.hydro_connections.version)
		b.hydro_connections.revision=int(b.hydro_connections.revision)
	b.progress = maxf(0, DataSchema.number(d.get("progress")))
	b.batches = maxi(0, int(DataSchema.number(d.get("batches"))))
	b.under_construction=d.get("under_construction")==true
	b.construction_progress=clampf(DataSchema.number(d.get("construction_progress")),0,preload("res://scripts/construction.gd").duration(b.kind))
	return b
