class_name WorldSnapshot
extends RefCounted
## Read-only presentation API. No source-world references or mutation methods.
const Record=preload("res://scripts/snapshot_record.gd")
const Frontier=preload("res://scripts/frontier.gd")
const Access=preload("res://scripts/site_access.gd")
const Water=preload("res://scripts/water_access.gd")
const Carts=preload("res://scripts/cart_logistics.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
const Industry=preload("res://scripts/industrial_modules.gd")
var _query:WorldState
var _fields:Dictionary={}
var _people:Dictionary={}
var _buildings:Dictionary={}
var _graded_decks: Array[Rect2i] = []
func _init(world:WorldState=null,nav=null) -> void:
	if world==null: return
	_query=WorldState.new(false)
	for name in Record.properties(world):
		if name in ["combat","support","industry","navigation","movement_index","movement_index_active","bridge_tiles","settlers","buildings","frontier","research","goods_history","goods_totals","practice_jobs"]: continue
		_query.set(name,Record.copy_value(world.get(name)))
	_query.navigation=nav
	_query.frontier=Record.clone(world.frontier)
	_query.research=Record.clone(world.research)
	for s in world.settlers:
		var copy:SettlerData=Record.clone(s)
		_query.settlers.append(copy)
		_people[s.id]=Record.new(copy)
	for b in world.buildings:
		var copy:BuildingData=Record.clone(b)
		_query.buildings.append(copy)
		_buildings[b.id]=Record.new(copy)
		if b.kind in ["bridge_g2","bridge_g3","bridge_g4"] and world.usable_building(b):
			_graded_decks.append(Rect2i(b.tile,b.footprint()))
	for name in ["stock","resources","ground_goods","caches","events","cells","water_tiles","water_surface","fixed_bridges","terrain_revision","elapsed","depot","pending_seconds","tick_remainder","foot_traffic","foot_traffic_revision","enclosures","enclosure_revision"]:
		_fields[name]=Record.frozen(_query.get(name))
	_fields.settlers=Record.frozen(_people.values())
	_fields.buildings=Record.frozen(_buildings.values())
	_fields.frontier=Record.new(_query.frontier)
	var enemies: Array=[]
	for enemy in world.combat.enemies: enemies.append(Record.new(Record.clone(enemy)))
	_fields.enemies=Record.frozen(enemies)
	_fields.combat_alert_revision=world.combat.alert_revision
	_fields.combat_alert_text=world.combat.alert_text
	_fields.refuge_seconds=world.combat.refuge_seconds
	_fields.last_refugees=world.combat.last_refugees
	_fields.research=Record.new(_query.research)
	_fields.terrain_heights=Record.frozen(_query.terrain_heights)
	# Publish only the small summary, never duplicate a day's event log per frame.
	_fields.goods_report=Record.frozen(world.GoodsAccounting.report(world))
	_fields.make_read_only()
func _get(name:StringName) -> Variant: return _fields.get(name)
func _set(name:StringName,_value:Variant) -> bool: return _fields.has(name)
func get_building(id:int): return _buildings.get(id)
func get_settler(id:int): return _people.get(id)
func day_index() -> int: return _query.day_index()
func enclosure_error(kind:String,rect:Rect2i) -> String: return _query.enclosure_error(kind,rect)
func poster_error(hall_id:int,poster:Dictionary) -> String: return _query.poster_error(hall_id,poster)
## The game's seed, which picks its days of rain (weather.gd).
func weather_seed() -> int: return _query.cache_seed
func hour_of_day() -> float: return _query.hour_of_day()
func walkable(tile:Vector2i) -> bool: return _query.walkable(tile)
func water_level(tile:Vector2i) -> float: return _query.water_level(tile)
func can_recover(good:String) -> bool: return _query.can_recover(good)
func food_total() -> float: return _query.food_total()
func recipe_unlocked(id:String) -> bool: return _query.recipe_unlocked(id)
func placement_error(kind:String,tile:Vector2i,rotation:int) -> String: return _query.placement_error(kind,tile,rotation)
func nearby_work_target(point:Vector3) -> Dictionary: return Record.frozen(_query.nearby_work_target(point))
func on_graded_deck(point: Vector3) -> bool:
	var tile := Definitions.world_tile(point)
	for deck in _graded_decks:
		if deck.has_point(tile): return true
	return false

func walking_surface_height(point:Vector3) -> float: return _query.walking_surface_height(point)
func carried_bottles() -> Vector2i: return _query.carried_bottles()
func assigned_to(s,building_id:int) -> bool: return s.workplace_id==building_id or int(s.suspended_task.get("workplace",-1))==building_id
func staff_counts(b) -> Vector2i: return _query.staff_counts(_query.get_building(b.id))
func usable_building(b) -> bool: return _query.usable_building(_query.get_building(b.id))
func recipe_progress(b) -> float: return _query.recipe_progress(_query.get_building(b.id))
