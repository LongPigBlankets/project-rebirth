extends RefCounted
## Arrays still define simulation order. ID maps store slots, so replacing a
## record (even with the same ID) cannot leave a reference to a retired entity.
const BridgeLayout=preload("res://scripts/bridge_layout.gd")

class Slots:
	var slots: Dictionary={}
	var count := -1

	func find(records: Array,id: int) -> Variant:
		if id<0: return null
		var slot: int=slots.get(id,-1)
		if count==records.size() and slot>=0 and int(records[slot].id)==id:
			return records[slot]
		# Loading, erasure, reordering, or an ID assigned after insertion.
		slots.clear()
		count=records.size()
		for i in count:
			var key:=int(records[i].id)
			if not slots.has(key): slots[key]=i
		return records[slots[id]] if slots.has(id) else null

var people:=Slots.new()
var buildings:=Slots.new()
var carts:=Slots.new()
var bridges: Dictionary={}
var stores: Array[BuildingData]=[]
var tents: Array[BuildingData]=[]
var supplies: Dictionary={}
var fires: Dictionary={}
var sanitation: Array[BuildingData]=[]
var ordered: Array=[]
var campfires: Array[BuildingData]=[]
# Drivers can change mode between ticks. These bins only live for one
# ordered priority pass, during which no vehicles move or unload.
const DELIVERY_RADIUS:=12.0
var choosing_jobs:=false
var _delivery_bins: Dictionary={}
var _delivery_ready:=false
var sites_ready:=false
var crews: Dictionary={}
var crews_ready:=false
var assigning:=false
var water:Dictionary={}
var water_map:=0
var water_edits:=PackedInt64Array()

func claim_store(s:SettlerData,store:int) -> void:
	if assigning and water_map!=0:
		water_edits.append(s.id)
		water_edits.append(store)
# One service pass can send hundreds of people to the same stretch of river.
# Share geometry, but check claims and terrain live for each decision.
class BankGroup:
	var low:=Vector3.INF
	var high:=-Vector3.INF
	var centers:=PackedVector3Array()
	var indices:=PackedInt32Array()

var bank_groups:Array[BankGroup]=[]

func index_banks(world) -> Array[BankGroup]:
	if not bank_groups.is_empty(): return bank_groups
	var cells:={}
	for i in world.river_banks.size():
		var center:=Definitions.tile_center(world.river_banks[i])
		var key:=Vector2i(floori(center.x/32.0),floori(center.z/32.0))
		var group:BankGroup=cells.get(key)
		if group==null:
			group=BankGroup.new()
			cells[key]=group
			bank_groups.append(group)
		group.low=group.low.min(center)
		group.high=group.high.max(center)
		group.centers.append(center)
		group.indices.append(i)
	return bank_groups

var beds:Dictionary={}
var meal_options:Array[String]=[]
var open_tents:Array[BuildingData]=[]
var _beds_ready:=false
var _water_ready:=false
var warm_revision:=0
var site_count:=-1
var _indexed_sites:Array[BuildingData]=[]
var _site_revisions:=PackedInt64Array()
var _indexed_depot:Vector2i

# An identity check catches replacement or reordering. BuildingData's scalar
# revision covers location, orientation, priority and usability. Check mutable
# bridge spans separately, since a dictionary edit does not call a setter.
var _spans:Dictionary={}

func refresh_sites(world:WorldState) -> void:
	if sites_ready and site_count==world.buildings.size() and _indexed_depot==world.depot:
		for i in site_count:
			var b:=world.buildings[i]
			if b!=_indexed_sites[i] or b._snapshot_revision!=_site_revisions[i]:
				index_sites(world)
				return
		for bridge:BuildingData in _spans:
			if _spans[bridge]!=BridgeLayout.deck_tiles(bridge):
				index_sites(world)
				return
	else: index_sites(world)

func begin_services() -> void:
	assigning=true
	meal_options.clear()
	open_tents.clear()
	_beds_ready=false
	_water_ready=false
	water.clear()
	water_map=0
	water_edits.clear()
	bank_groups.clear()
	beds.clear()

func count_beds(world,counts:Dictionary) -> void:
	for s in world.settlers:
		var id:int=s.inside_building if s.inside_building>=0 else s.resting_building_id if s.need_task=="sleep" else -1
		if id>=0: counts[id]=counts.get(id,0)+1

func index_beds(world) -> void:
	if _beds_ready: return
	_beds_ready=true
	count_beds(world,beds)
	for b in world.tent_candidates():
		if b.kind=="tent" and world.usable_building(b) and beds.get(b.id,0)<world.Access.sleep_capacity(b):
			open_tents.append(b)

func bed_candidates(world) -> Array:
	if not assigning: return world.tent_candidates()
	index_beds(world)
	return open_tents

func index_water(world) -> void:
	if _water_ready: return
	_water_ready=true
	for s in world.settlers:
		if s.need_task=="water" and not s.water_source.is_empty(): water[s.need_target]=s.id


func index_sites(world) -> void:
	water_map=0
	site_count=world.buildings.size()
	_indexed_sites=world.buildings.duplicate()
	_indexed_depot=world.depot
	_site_revisions.clear()
	_spans.clear()
	warm_revision+=1
	bridges.clear()
	sanitation.clear()
	campfires.clear()
	# A navigation rebuild can occur while the previous order is being iterated.
	ordered=[]
	stores.clear()
	tents.clear()
	supplies.clear()
	fires.clear()
	_mark_supply(world.depot)
	for b in world.buildings:
		_site_revisions.append(b._snapshot_revision)
		if Definitions.visitor_slots(b.kind)>0: sanitation.append(b)
		if BridgeLayout.supports(b.kind):
			_spans[b]=BridgeLayout.deck_tiles(b)
			var deck:=Rect2i(b.tile,b.footprint())
			for x in range(deck.position.x,deck.end.x):
				for y in range(deck.position.y,deck.end.y):
					var tile:=Vector2i(x,y)
					if not bridges.has(tile): bridges[tile]=[]
					bridges[tile].append(b)
		elif b.kind=="tent" or Definitions.general_store(b.kind):
			if Definitions.general_store(b.kind): stores.append(b)
			else: tents.append(b)
			_mark_supply(b.entrance_tile())
		elif b.kind=="campfire":
			campfires.append(b)
			var center:=fire_cell(b.world_position())
			for x in range(-1,2):
				for y in range(-1,2):
					var cell:=center+Vector2i(x,y)
					if not fires.has(cell): fires[cell]=[]
					fires[cell].append(b)
	sites_ready=true

func finish_jobs() -> void:
	choosing_jobs=false
	_delivery_bins.clear()
	_delivery_ready=false

static func _delivery_cell(point:Vector3) -> Vector2i:
	return Vector2i(floori(point.x/DELIVERY_RADIUS),floori(point.z/DELIVERY_RADIUS))

func delivery_carts(world,point:Vector3) -> Array:
	if not choosing_jobs: return world.frontier.carts
	if not _delivery_ready:
		_delivery_ready=true
		for cart in world.frontier.carts:
			if int(cart.driver)<0 or cart.mode!="site" or cart.get("broken",false): continue
			var center:=_delivery_cell(world.Carts.position(cart))
			# Insert in fleet order so two equally close carts keep their tie-break.
			for y in range(center.y-1,center.y+2):
				for x in range(center.x-1,center.x+2):
					var key:=Vector2i(x,y)
					if not _delivery_bins.has(key): _delivery_bins[key]=[]
					_delivery_bins[key].append(cart)
	return _delivery_bins.get(_delivery_cell(point),[])

static func fire_cell(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x/Definitions.CAMPFIRE_RADIUS),floori(p.z/Definitions.CAMPFIRE_RADIUS))

func _mark_supply(tile: Vector2i) -> void:
	# Include points across tile boundaries. The final distance, store priority
	# and path tests still decide which supply (if any) can actually be used.
	var radius:=ceili(1.5/Definitions.TILE_SIZE)
	for x in range(-radius,radius+1):
		for y in range(-radius,radius+1): supplies[tile+Vector2i(x,y)]=true

func index_crews(settlers: Array) -> void:
	# Do not mutate a retained native index when using the reference path.
	crews={}
	for s in settlers:
		if s.workplace_id<0: continue
		if not crews.has(s.workplace_id): crews[s.workplace_id]=[]
		crews[s.workplace_id].append(s)
	crews_ready=true
