class_name BuildingData
extends Resource

# Only infrequently edited scalar fields bump this counter. SnapshotRecord
# samples motion and in-place container edits separately. Never serialized.
var _snapshot_revision:=0
const BridgeLayout = preload("res://scripts/bridge_layout.gd")
const Restoration = preload("res://scripts/restoration.gd")
## Tile anchor is the only stored building position; world position is derived.

@export var id: int = 0:
	set(value):
		if id!=value: _snapshot_revision+=1
		id=value
@export var kind: String = "tent":
	set(value):
		if kind!=value: _snapshot_revision+=1
		kind=value
@export var display_name: String = "Communal tent":
	set(value):
		if display_name!=value: _snapshot_revision+=1
		display_name=value
@export var tile: Vector2i = Vector2i.ZERO:
	set(value):
		if tile!=value: _snapshot_revision+=1
		tile=value
@export var quarter_turns: int = 0:
	set(value):
		if quarter_turns!=value: _snapshot_revision+=1
		quarter_turns=value
@export var enabled: bool = true:
	set(value):
		if enabled!=value: _snapshot_revision+=1
		enabled=value
const TALL_FURNACES:=["furnace","furnace_g2","furnace_g3","furnace_g4"] ## On 20 by 24 m plots, reached from any side as the modules are.
const NORMAL:=5
var priority: int = NORMAL: # 1 comes first, 10 last.
	set(value):
		if priority!=value: _snapshot_revision+=1
		priority=value
@export_range(0, 1) var condition: float = 1.0:
	set(value):
		if condition!=value: _snapshot_revision+=1
		condition=value
@export var hp: float = 100.0:
	set(value):
		if hp!=value: _snapshot_revision+=1
		hp=value
@export var current_recipe: String = "":
	set(value):
		if current_recipe!=value: _snapshot_revision+=1
		current_recipe=value
@export var mode: String = "production":
	set(value):
		if mode!=value: _snapshot_revision+=1
		mode=value
var staff_assigned: Array = []
var inventory_buffers: Dictionary = {}
var stats: Dictionary = {}
var progress: float = 0.0
var batches: int = 0
var status: String = "Unstaffed"
var under_construction: bool=false: # Missing in older saves means already built.
	set(value):
		if under_construction!=value: _snapshot_revision+=1
		under_construction=value
var construction_progress: float=0.0
## Work stands on the far side of a hall's wall from the building, which its staff cannot
## use (enclosures.gd sets them whenever navigation is rebuilt; not saved).
var walled_out: Array = []

# The batch marker is saved to avoid replaying a start when resuming a game.
# The event serial and current tick's activity are presentation-only snapshot fields.
var operation_batch := -1
var operation_starts := 0
var operation_working := false
# Tick-local presentation state, never saved or published.
var _view_before_progress:=0.0
var _view_before_batches:=0
var _view_before_status:=""
var operation_plot := 0
var operation_floor := 0.0

func note_recipe_work() -> void:
	operation_working = true
	if operation_batch != batches:
		operation_batch = batches
		operation_starts += 1

func worker_capacity() -> int:
	if stats.has("derelict"): return 0
	if under_construction: return Restoration.places(self) if stats.has("yard") else 2
	return maxi(Definitions.worker_slots(kind,current_recipe),Definitions.keeper_slots(kind))

# Older wooden bridges stored no span and crossed four water tiles.
func bridge_span() -> int:
	return clampi(int(stats.get("span",4)),1,50)

# Derived only. Layout fields can change in place during placement, upgrades and loading.
var _layout_kind := ""
var _layout_turns := -1
var _layout_variant := -1
var _layout_size := Vector2i.ZERO
var _layout_tile := Vector2i.ZERO
var _layout_center := Vector3.ZERO
var _layout_capacity := -1
var _layout_door: Variant
var _layout_entries: Variant
var _layout_stands: Variant

func footprint() -> Vector2i:
	var variant := 0
	if kind=="trap": variant=int(bool(stats.get("compact_pit",false)))
	elif BridgeLayout.supports(kind): variant=BridgeLayout.deck_tiles(self)
	var resized:=kind!=_layout_kind or quarter_turns!=_layout_turns or variant!=_layout_variant
	if resized:
		_layout_kind=kind
		_layout_turns=quarter_turns
		_layout_variant=variant
		var size: Vector2i=Definitions.BUILDINGS.get(kind,{}).get("size",Vector2i.ONE)
		if kind=="trap" and variant==1: size=Vector2i.ONE
		if BridgeLayout.supports(kind): size.x=variant+2
		_layout_size=Vector2i(size.y,size.x) if quarter_turns%2!=0 else size
		_layout_capacity=-1
	if _layout_tile!=tile or resized:
		_layout_tile=tile
		_layout_capacity=-1
		var center:=Vector2(tile)+Vector2(_layout_size)*0.5
		_layout_center=Vector3(center.x*Definitions.TILE_SIZE,0,center.y*Definitions.TILE_SIZE)
	return _layout_size

func _refresh_layout() -> void:
	footprint()
	var capacity:=worker_capacity()
	if _layout_capacity==capacity: return
	_layout_capacity=capacity
	_layout_entries=null
	_layout_door=null
	_layout_stands=null

func world_position() -> Vector3:
	footprint()
	return _layout_center

# Offsets on the public side of each sanitary block, including the central accessible bay.
func sanitation_entries() -> Array[Vector2i]:
	var columns := [1, 2] if kind=="public_toilets" else [3, 1, 6]
	return front_tiles(columns)

# Rotate doors and the staff positions with the model, keeping the ambulance lane clear.
func front_tiles(columns: Array) -> Array[Vector2i]:
	var result: Array[Vector2i] = []
	var size: Vector2i = Definitions.BUILDINGS[kind].size
	for column in columns:
		result.append(tile + preload("res://scripts/industrial_modules.gd").rotate(Vector2i(column, size.y), quarter_turns, size))
	return result

func entrance_tile() -> Vector2i:
	_refresh_layout()
	# Module doors depend on the current wall exclusions.
	if Definitions.BUILDING_TYPES[kind].get("module",false) or kind in TALL_FURNACES: return work_tiles()[0]
	if _layout_door==null: _layout_door=_compute_entrance()
	return _layout_door

func valve_tile(column:int,row:int) -> Vector2i:
	return local_tile(column,row)

func local_tile(column:int,row:int) -> Vector2i:
	var plan:Vector2i=Definitions.BUILDINGS[kind].size
	return tile+preload("res://scripts/industrial_modules.gd").rotate(Vector2i(column,row),quarter_turns,plan)

func shore_bank() -> Rect2i:
	if kind=="marine_g1":
		# Five 2 m tiles at the east end form the launch apron.
		var first:=local_tile(0,0)
		var last:=local_tile(114,39)
		return Rect2i(first.min(last),(first-last).abs()+Vector2i.ONE)
	if kind not in Definitions.LIQUID_VALVES: return Rect2i(tile,footprint())
	return valve_bank()

func valve_bank() -> Rect2i:
	var last:=3 if kind=="valve_g2" else 2
	var a:=valve_tile(0,0)
	var b:=valve_tile(4,last)
	return Rect2i(a.min(b), (a-b).abs()+Vector2i.ONE)

func rail_apron(row:int) -> Vector2i:
	var plan:Vector2i=Definitions.BUILDINGS[kind].size
	return tile+preload("res://scripts/industrial_modules.gd").rotate(Vector2i(plan.x,plan.y/2+row),quarter_turns,plan)

func _compute_entrance() -> Vector2i:
	if kind in Definitions.POWER_ATTACHMENTS or kind==Definitions.SCRUBBER: return local_tile(20,15)
	if kind in Definitions.GAS_POWER_PLANTS: return front_tiles([18])[0]
	if kind in Definitions.JOB_ATTACHMENTS: return local_tile(-1,15)
	if kind in Definitions.MANUFACTURING_CORES: return front_tiles([1])[0]
	if kind in Definitions.METAL_REFINERIES: return front_tiles([9])[0]
	if kind in Definitions.PETROLEUM_REFINERIES or kind in Definitions.PETROCHEMICAL_PLANTS: return front_tiles([15])[0]
	if kind in Definitions.POLYMER_WORKS or kind in Definitions.CHEMICAL_PLANTS: return local_tile(10,-1)
	if kind in Definitions.WASTE_TREATMENT: return front_tiles([2 if kind=="waste_g1" else 6])[0]
	if kind=="data_centre_g1": return front_tiles([4])[0]
	if kind in Definitions.MAINTENANCE_CENTRES: return front_tiles([7 if kind=="maintenance_g3" else 6])[0]
	if kind in Definitions.PROCESS_EQUIPMENT: return front_tiles([4 if kind in Definitions.PROCESS_G2 else 2])[0]
	if kind in Definitions.WATER_TREATMENT: return front_tiles([2 if kind=="water_g1" else 4])[0]
	if kind in Definitions.WELLHEADS: return local_tile(2,15)
	if kind in Definitions.HANGARS: return local_tile(24,-1)
	if kind=="marine_g1": return local_tile(26,-1)
	if kind in Definitions.RAIL_WORKS: return rail_apron(1)
	if kind in Definitions.LIQUID_VALVES: return valve_tile(2,-1)
	if kind in Definitions.INDUSTRIAL_FARMS: return front_tiles([3])[0]
	if kind in Definitions.WATCHTOWERS: return front_tiles([1])[0]
	if kind in ["frozen_storage_g1","frozen_storage_g2"]: return entry_tiles()[0]
	if kind in Definitions.MEDICAL_STATIONS: return entry_tiles()[0]
	if kind in ["public_toilets", "public_toilets_g3"]: return sanitation_entries()[0]
	if kind != "armoury" and Definitions.ARMOURY_HEIGHTS.has(kind):
		# Offset the service approach with the pedestrian door, clear of the shutter.
		var half_tile := Definitions.TILE_SIZE * 0.5
		var depth: int = Definitions.BUILDINGS[kind].size.y
		var approach := Vector3(-half_tile, 0, (depth + 1) * half_tile).rotated(Vector3.UP, -quarter_turns * PI / 2)
		return Definitions.world_tile(world_position() + approach)
	var size := footprint()
	if BridgeLayout.supports(kind): return tile + (Vector2i(0, size.y / 2) if quarter_turns % 2 == 0 else Vector2i(size.x / 2, 0))
	match quarter_turns % 4:
		0: return tile + Vector2i(size.x / 2, size.y)
		1: return tile + Vector2i(size.x, size.y / 2)
		2: return tile + Vector2i(size.x / 2, -1)
		_: return tile + Vector2i(-1, size.y / 2)

func to_dict() -> Dictionary:
	return {"id": id, "kind": kind, "name": display_name, "tile": [tile.x, tile.y],
		"rotation": quarter_turns, "enabled": enabled, "condition": condition,"priority":priority,
		"schema_version": DataSchema.VERSION, "building_type": kind, "position": [tile.x, tile.y],
		"hp": hp, "current_recipe": current_recipe, "mode": mode,
		"staff_assigned": staff_assigned, "inventory_buffers": inventory_buffers, "stats": stats,
		"operation_batch": operation_batch, "progress": progress, "batches": batches,"under_construction":under_construction,"construction_progress":construction_progress}

func entry_tiles() -> Array[Vector2i]:
	_refresh_layout()
	if _layout_entries==null: _layout_entries=_compute_entries()
	return _layout_entries.duplicate()

func _compute_entries() -> Array[Vector2i]:
	if kind in Definitions.POWER_ATTACHMENTS or kind==Definitions.SCRUBBER: return [local_tile(20,15),local_tile(20,14)]
	if kind in Definitions.GAS_POWER_PLANTS: return front_tiles([18,1])
	if kind in Definitions.JOB_ATTACHMENTS: return [local_tile(-1,15),local_tile(-1,14)]
	if kind in Definitions.MANUFACTURING_CORES: return front_tiles([1,18])
	if kind in Definitions.METAL_REFINERIES: return front_tiles([9,10])
	if kind in Definitions.PETROLEUM_REFINERIES or kind in Definitions.PETROCHEMICAL_PLANTS: return front_tiles([15,14])
	if kind in Definitions.CHEMICAL_PLANTS: return [local_tile(10,-1),local_tile(9,-1)]
	if kind in Definitions.POLYMER_WORKS: return [local_tile(10,-1),local_tile(11,-1)]
	if kind in Definitions.WASTE_TREATMENT: return front_tiles([2,5] if kind=="waste_g1" else [6,9])
	if kind=="data_centre_g1": return front_tiles([4,5])
	if kind in Definitions.MAINTENANCE_CENTRES: return front_tiles([7,10] if kind=="maintenance_g3" else [6,8])
	if kind in Definitions.PROCESS_EQUIPMENT: return front_tiles([4,8] if kind in Definitions.PROCESS_G2 else [2,5])
	if kind in Definitions.WATER_TREATMENT: return front_tiles([2,7] if kind=="water_g1" else [4,9])
	if kind in Definitions.WELLHEADS: return front_tiles([2,12])
	if kind in Definitions.HANGARS: return [local_tile(24,-1),local_tile(25,-1)]
	if kind=="marine_g1": return [local_tile(26,-1),local_tile(27,-1)]
	if kind in Definitions.RAIL_WORKS: return [rail_apron(1),rail_apron(0)]
	if kind in Definitions.INDUSTRIAL_FARMS: return front_tiles([3,7])
	if BridgeLayout.supports(kind): return work_tiles()
	if kind in Definitions.WATCHTOWERS: return front_tiles([1,0])
	if kind=="frozen_storage_g2": return front_tiles([7,1,3,5]) # Stair and three sealed bays.
	if kind=="frozen_storage_g1": return front_tiles([5,1,3]) # Personnel stair, then both loading doors.
	if kind=="medical_station": return front_tiles([1,0,2])
	if kind=="medical_station_g3":
		var doors := front_tiles([4,5]) # Lobby and direct stretcher entrance.
		# Side approach to the transfer doors behind the ambulance.
		var plan: Vector2i = Definitions.BUILDINGS[kind].size
		doors.append(tile + preload("res://scripts/industrial_modules.gd").rotate(Vector2i(plan.x,1), quarter_turns, plan))
		return doors
	if kind=="medical_station_g2": return front_tiles([2,4]) # Steps and ramp.
	if kind in ["public_toilets", "public_toilets_g3"]: return sanitation_entries()
	if Definitions.is_field_defence(kind): return []
	if Definitions.BUILDING_TYPES[kind].get("module",false) or kind in TALL_FURNACES:
		return [] # Operators approach any available perimeter stand directly.
	var entry:=entrance_tile()
	var side:=Vector2i.RIGHT if quarter_turns%2==0 else Vector2i.DOWN
	if kind=="boiler":
		var entries:Array[Vector2i]=[entry,entry-side,entry+side]
		for p in preload("res://scripts/industrial_modules.gd").ports(self): entries.erase(p.cell+p.direction)
		return entries
	return [entry,entry-side,entry+side]

## The stands the building's workers use: every stand round it less those a hall's wall
## cuts off (all of them if, wrongly, none were left).
func work_tiles() -> Array[Vector2i]:
	if BridgeLayout.supports(kind):
		var along := Vector2i.RIGHT if quarter_turns % 2 == 0 else Vector2i.DOWN
		var across := Vector2i.DOWN if quarter_turns % 2 == 0 else Vector2i.RIGHT
		var stand := entrance_tile() + along * (BridgeLayout.deck_tiles(self)+2 if quarter_turns >= 2 else -1)
		return [stand, stand-across]
	var all:=stands()
	if walled_out.is_empty(): return all
	var open: Array[Vector2i]=[]
	for t in all:
		if t not in walled_out: open.append(t)
	return open if not open.is_empty() else all

## Every stand round the building, whichever side of a wall it lies.
func stands() -> Array[Vector2i]:
	_refresh_layout()
	if _layout_stands==null: _layout_stands=_compute_stands()
	return _layout_stands.duplicate()

func _compute_stands() -> Array[Vector2i]:
	# A restoration crew needs ten places clear of both the adjacent bays
	# and the delivery dock. The usual operator stands return after repairs.
	if under_construction and stats.has("yard"):
		if kind in Definitions.GAS_POWER_PLANTS: return front_tiles(range(5,15))
		if kind in Definitions.POWER_ATTACHMENTS:
			var outside:Array[Vector2i]=[]
			for row in range(10,20): outside.append(local_tile(20,row))
			return outside
	if kind in Definitions.POWER_ATTACHMENTS or kind==Definitions.SCRUBBER: return [local_tile(20,15),local_tile(20,14)]
	if kind in Definitions.JOB_ATTACHMENTS: return [local_tile(-1,15),local_tile(-1,14),local_tile(-1,16),local_tile(-1,13)]
	if kind in Definitions.GAS_POWER_PLANTS or kind in Definitions.MANUFACTURING_CORES: return front_tiles([1,18,0,19])
	if kind in Definitions.METAL_REFINERIES: return front_tiles([8,9,10,11])
	if kind in Definitions.PETROLEUM_REFINERIES or kind in Definitions.PETROCHEMICAL_PLANTS: return front_tiles([13,14,15,16])
	if kind in Definitions.CHEMICAL_PLANTS: return [local_tile(8,-1),local_tile(11,-1),local_tile(9,-2),local_tile(10,-2)]
	if kind in Definitions.POLYMER_WORKS: return [local_tile(8,-1),local_tile(13,-1),local_tile(10,-2),local_tile(11,-2)]
	if kind in Definitions.WASTE_TREATMENT: return front_tiles([3,4] if kind=="waste_g1" else [8,11])
	if kind=="data_centre_g1": return front_tiles([3,6])
	if kind in Definitions.MAINTENANCE_CENTRES: return front_tiles([1,4,6] if kind=="maintenance_g3" else [1,5])
	if kind in Definitions.PROCESS_EQUIPMENT: return front_tiles([4,8] if kind in Definitions.PROCESS_G2 else [2,5])
	if kind in Definitions.WATER_TREATMENT: return front_tiles([1,5] if kind=="water_g1" else [3,7])
	if kind in Definitions.WELLHEADS: return front_tiles([1,13])
	if kind in Definitions.HANGARS: return [local_tile(23,-1),local_tile(26,-1)]
	if kind=="marine_g1": return [local_tile(24,-1),local_tile(25,-1),local_tile(28,-1),local_tile(29,-1)]
	if kind in Definitions.RAIL_WORKS: return [rail_apron(2),rail_apron(3)]
	if kind in Definitions.LIQUID_VALVES: return [valve_tile(0,-1),valve_tile(4,-1)]
	if Definitions.BUILDING_TYPES[kind].get("module",false) or kind in TALL_FURNACES:
		var around: Array[Vector2i]=[]
		var size:=footprint()
		var port_access: Array[Vector2i]=[]
		for p in preload("res://scripts/industrial_modules.gd").ports(self): port_access.append(p.cell+p.direction)
		# Alternative stands keep existing connected compounds usable. Access
		# reservations choose two reachable, unoccupied tiles, never an item port.
		for x in range(size.x):
			for y in [-1,size.y]:
				var point:=tile+Vector2i(x,y)
				if point not in port_access: around.append(point)
		for y in range(size.y):
			for x in [-1,size.x]:
				var point:=tile+Vector2i(x,y)
				if point not in port_access: around.append(point)
		if kind=="heat_source":
			# The first two stands are in front of the lever of its coal lift.
			var lever:=[local_tile(5,7),local_tile(3,7)]
			for stand in lever: around.erase(stand)
			for i in 2: around.insert(i,lever[i])
		if kind=="furnace":
			# The first two are at the south yard, beside the casting shed.
			var yard:=[local_tile(4,12),local_tile(5,12)]
			for stand in yard: around.erase(stand)
			for i in 2: around.insert(i,yard[i])
		if under_construction and stats.has("yard"):
			# A repair crew is larger than the operating crew. The outer ring gives it room.
			var ring:=Rect2i(tile,size).grow(2)
			for x in range(ring.position.x,ring.end.x):
				for y in [ring.position.y,ring.end.y-1]: around.append(Vector2i(x,y))
			for y in range(ring.position.y+1,ring.end.y-1):
				for x in [ring.position.x,ring.end.x-1]: around.append(Vector2i(x,y))
		return around
	var result: Array[Vector2i]=[]
	var size:=footprint()
	var entries:=entry_tiles()
	if kind in Definitions.INDUSTRIAL_FARMS:
		return front_tiles([1,8])
	if kind in Definitions.GARDENS:
		# Keep crews on the two sides perpendicular to irrigation, even after rotation.
		var plan: Vector2i=Definitions.BUILDINGS[kind].size
		for x in plan.x:
			for y in [-1,plan.y]:
				var point:=tile+preload("res://scripts/industrial_modules.gd").rotate(Vector2i(x,y),quarter_turns,plan)
				if point not in entries: result.append(point)
		result.resize(mini(result.size(),worker_capacity()))
		return result
	if kind=="medical_station_g3": return front_tiles([3,2])
	if kind=="medical_station_g2": return front_tiles([1,0])
	# Work stands wrap around the work area; the entry apron remains clear.
	for x in range(size.x):
		for y in [-1,size.y]:
			var point:=tile+Vector2i(x,y)
			if point not in entries: result.append(point)
	for y in range(size.y):
		for x in [-1,size.x]:
			var point:=tile+Vector2i(x,y)
			if point not in entries: result.append(point)
	if kind=="digsite": # A crew of eight also needs the corners.
		for point in [Vector2i(-1,-1),Vector2i(size.x,-1),Vector2i(-1,size.y),size]:
			if tile+point not in entries: result.append(tile+point)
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
	b.display_name = DataSchema.string_value(d.get("name"), Definitions.BUILDINGS[b.kind].name)
	# Preserve the old type ID and custom names in existing saves.
	if b.kind=="latrine" and b.display_name=="Latrine": b.display_name=Definitions.BUILDINGS[b.kind].name
	if b.kind == "armoury" and b.display_name == "Armoury": b.display_name = Definitions.BUILDINGS[b.kind].name
	if b.kind=="exhaust_tower" and b.display_name in ["Exhaust Tower","Rudimentary Exhaust"]: b.display_name="Exhaust Chimney"
	if b.kind=="piston_chamber" and b.display_name=="Piston Chamber": b.display_name="Shaft: Straight"
	b.tile = DataSchema.vector2i_value(d.get("position", d.get("tile")))
	b.quarter_turns = posmod(record.rotation, 4)
	b.enabled = d.get("enabled") != false
	b.priority=clampi(int(DataSchema.number(d.get("priority"),5)),1,10)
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
	if b.kind=="trap" and not b.stats.has("compact_pit"):
		b.stats.compact_pit=true
		if b.display_name=="Trap": b.display_name=Definitions.BUILDINGS.trap.name
	b.progress = maxf(0, DataSchema.number(d.get("progress")))
	b.batches = maxi(0, int(DataSchema.number(d.get("batches"))))
	b.operation_batch = int(DataSchema.number(d.get("operation_batch"), b.batches if b.progress > 0 else -1))
	b.under_construction=d.get("under_construction")==true
	b.construction_progress=clampf(DataSchema.number(d.get("construction_progress")),0,preload("res://scripts/construction.gd").duration(b.kind))
	return b
