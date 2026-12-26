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
const Restoration=preload("res://scripts/restoration.gd")
var _query:WorldState
var river_frame:Dictionary={}
var _report:Dictionary={}
var goods_report:Dictionary:
	get:
		if _report.is_empty():
			_ensure_people()
			_ensure_buildings()
			_report=Record.frozen(_query.GoodsAccounting.report(_query))
		return _report
var _fields:Dictionary={}
# ID lookup and iteration follow the authoritative order, even after removal.
var _base_people:Dictionary={}
var _view:RefCounted
var _trace:WeakRef
var _selected:Dictionary={}
var _projected:=false
var _people:Dictionary:
	get:
		if not _projected:
			_projected=true
			if _view==null: _people=_base_people
			else:
				var audit=_trace.get_ref() if _trace!=null else null
				var t:=Time.get_ticks_usec() if audit!=null else 0
				_people=_view.actor_rows(_base_people)
				if audit!=null:
					audit.cross(&"read_actors",t,0,0)
					if audit.has_method("records"): audit.records(&"read_actors",_people.size())
				_people.merge(_selected,true)
		return _people

func _row(id:int) -> Variant:
	if _projected: return _people.get(id)
	var base:Variant=_base_people.get(id)
	if base==null or _view==null: return base
	if not _selected.has(id):
		var audit=_trace.get_ref() if _trace!=null else null
		var t:=Time.get_ticks_usec() if audit!=null else 0
		_selected[id]=_view.actor_row(id,base)
		if audit!=null:
			audit.cross(&"read_actor",t,8,0)
			if audit.has_method("records"): audit.records(&"read_actor",1)
	return _selected[id]
# One timer generation per snapshot, independent of reusable actor rows.
# A detail query must read this generation, even if the row is shared.
var _tick:Record.TimerFrame
var _work:RefCounted
var _details:Dictionary={}
var _timer_overrides:Array[int]=[]
var _poses:Array=[]
var _settlers:Array=[]
var poses:Array:
	get:
		if not _poses.is_read_only():
			for row in _people.values(): _poses.append(Record.render(row))
			_poses.make_read_only()
		return _poses
var settlers:Array:
	get:
		if not _settlers.is_read_only():
			for id in _people: _settlers.append(get_settler(id))
			_settlers.make_read_only()
		return _settlers
var _base_sites:Dictionary={}
var _buildings:Dictionary={}
var _site_list:Array=[]
var buildings:Array:
	get:
		if not _site_list.is_read_only():
			_resolve_sites()
			_site_list=_buildings.values()
			_site_list.make_read_only()
		return _site_list
	set(_value): pass

func _resolve_sites() -> void:
	if not _buildings.is_empty() or _base_sites.is_empty(): return
	if _view==null:
		_buildings=_base_sites
		return
	_buildings=_base_sites.duplicate()
	var audit=_trace.get_ref() if _trace!=null else null
	var t:=Time.get_ticks_usec() if audit!=null else 0
	var frames:Dictionary=_view.site_rows()
	if audit!=null:
		audit.cross(&"read_sites",t,0,0)
		if audit.has_method("records"): audit.records(&"read_sites",frames.size())
	for id in frames:
		var frame:Variant=frames[id]
		if frame is float:
			var progress:float=frame
			frame=_base_sites[id]._motion.duplicate()
			frame[0]=progress
		_buildings[id]=Record.operation(_base_sites[id],frame)
var _staff:Dictionary={}
var _carts:Dictionary={}
var _enemies:Dictionary={}
var _all_buildings:=false

func _init(world:WorldState=null,nav=null,prior:WorldSnapshot=null,edited:Variant=null,work_edits:Variant=null) -> void:
	if world==null: return
	var trace:bool=world._profile!=null and world._profile.has_method("capture")
	var detail:RefCounted=world._profile.get("detail") if trace else null
	if trace: _trace=weakref(world._profile)
	var t0:=Time.get_ticks_usec() if trace else 0
	_query=WorldState.new(false,true)
	river_frame=world._rivers.frame()
	for name in Record.properties(world):
		if name in ["_rivers","combat","support","industry","navigation","movement_index","movement_index_active","bridge_tiles","settlers","buildings","frontier","research","goods_history","practice_jobs","_driver_metres","hour_wear","hour_cells","worn_cells","trip_lengths","river_banks"]: continue
		var old:Variant=prior._query.get(name) if prior!=null else null
		if name=="foot_traffic" and prior!=null and world.foot_traffic_revision==prior.foot_traffic_revision:
			_query.foot_traffic=old
			continue
		var start:=Time.get_ticks_usec() if detail!=null else 0
		_query.set(name,Record.frozen(world.get(name),old))
		if detail!=null: detail.field(name,start)
	if trace: t0=world._profile.capture(&"world",t0)
	_query.navigation=nav
	_fields.frontier=Record.capture(world.frontier,prior.frontier if prior!=null else null)
	_fields.research=Record.capture(world.research,prior.research if prior!=null else null)
	_query.frontier=_fields.frontier._model()
	_query.research=_fields.research._model()
	for cart in _query.frontier.carts: _carts[int(cart.id)]=cart
	if trace: t0=world._profile.capture(&"frontier_and_research",t0)
	var started:=Time.get_ticks_usec() if world._profile!=null else 0
	var core:WorldState.NativeWorld=world._core
	var changes:Record.Changes
	if core!=null:
		changes=Record.Changes.new(core)
		core.begin_staff(world.settlers.size())
		if not core._prior.is_empty(): _tick=Record.TimerFrame.new(core._prior)
	var incremental:=edited!=null and prior!=null and core!=null and _tick!=null
	if core!=null:
		# Explicit publication, a changed roster or an unsupported step
		# must capture every slot, including direct nested edits.
		var reuse_work:bool=incremental and work_edits!=null and prior._work!=null
		var journal:Dictionary=work_edits if reuse_work else {}
		if not reuse_work:
			for i in world.settlers.size():
				var actor:=world.settlers[i]
				journal[2*i]=actor.work_history
				journal[2*i+1]=actor.skill_practice
		var start_work:=Time.get_ticks_usec() if trace else 0
		_work=core.engine.publish_work(prior._work if reuse_work else null,world.settlers.size(),journal)
		if trace:
			world._profile.cross(&"publish_work",start_work,4+8*journal.size(),0)
			if world._profile.has_method("records"): world._profile.records(&"publish_work",journal.size())
	if incremental:
		changes.tracked=true
		_base_people=prior._base_people
	var count:int=edited.size() if incremental else world.settlers.size()
	if trace and world._profile.has_method("sampled"): world._profile.sampled(count,world.settlers.size())
	var sample_start:=Time.get_ticks_usec() if detail!=null else 0
	for index in count:
		var slot:int=edited[index] if incremental else index
		var s:=world.settlers[slot]
		var previous:Array=prior._base_people.get(s.id,Record.NO_PERSON) if prior!=null else Record.NO_PERSON
		if incremental:
			var old_flags:=s._view_flags
			if Record.stage_actor(s,previous,_tick,slot,changes):
				# Assignments and suspended tasks require a full sample. Among
				# the projected columns only the working bit affects staffing.
				if (old_flags^s._view_flags)&1:
					core.sample_staff(slot,s,int(s.suspended_task.get("workplace",-1)))
				continue
			if s._view_columns>=0:
				changes.keys.append(s.id)
				changes.keys.append(-1)
			if is_same(_base_people,prior._base_people): _base_people=_base_people.duplicate()
		s._view_columns=-1
		s._view_route=false
		s._view_flags=int(s.working)|(int(s.driving)<<1)|(int(s.pushing)<<2)
		var row:=Record.sample(s,previous,_tick,slot,changes)
		_base_people[s.id]=row
		if _tick!=null and not row[Record.Row.TIMERS][0] is int:
			_timer_overrides.append(slot)
		var saved:=int(s.suspended_task.get("workplace",-1))
		if core!=null:
			core.sample_staff(slot,s,saved)
			continue
		if s.workplace_id>=0:
			_staff[s.workplace_id]=_staff.get(s.workplace_id,Vector2i.ZERO)+Vector2i(1,int(s.working))
		if saved>=0 and saved!=s.workplace_id: _staff[saved]=_staff.get(saved,Vector2i.ZERO)+Vector2i(1,0)
	if detail!=null: detail.script_time(&"people_and_staff",sample_start)
	if core!=null:
		_staff=core.publish_staff()
		if not changes.people.is_empty():
			var t:=Time.get_ticks_usec() if world._profile!=null else 0
			core.engine.publish_person_changes(changes.people,changes.masks)
			if world._profile!=null:
				world._profile.cross(&"publish_people",t,changes.masks.size()*4,0)
				if world._profile.has_method("records"): world._profile.records(&"publish_people",changes.people.size())
	if world._profile!=null: world._profile.people_usec+=Time.get_ticks_usec()-started
	if trace: t0=world._profile.capture(&"people",t0)
	if detail!=null: sample_start=Time.get_ticks_usec()
	var bridges:Array=[]
	for b in world.buildings:
		var old=prior._base_sites.get(b.id) if prior!=null else null
		var record:=Record.building(b,old,changes)
		# Terrain helpers only need bridges. Materialize other building
		# models on demand from the detached records, never from the world.
		if WorldState.BridgeLayout.supports(b.kind): bridges.append(record)
		_base_sites[b.id]=record
	if detail!=null: detail.script_time(&"building_rows",sample_start)
	if changes!=null and not changes.sites.is_empty():
		var t:=Time.get_ticks_usec() if world._profile!=null else 0
		core.engine.publish_building_changes(changes.sites)
		if world._profile!=null:
			world._profile.cross(&"publish_buildings",t,0,0)
			if world._profile.has_method("records"): world._profile.records(&"publish_buildings",changes.sites.size())
	if incremental:
		var t:=Time.get_ticks_usec() if trace else 0
		_view=core.engine.publish_routes(prior._view,changes.keys,changes.updates,changes.activities,changes.operations,changes.progress_ids)
		if trace:
			world._profile.cross(&"publish_view",t,8*(changes.keys.size()+changes.updates.size()+changes.progress_ids.size()),0)
			if world._profile.has_method("records"): world._profile.records(&"publish_view",changes.activities.size()+changes.operations.size())
			if detail!=null: detail.projections(changes.keys,changes.activities.size(),changes.operations.size(),changes.progress_ids.size()>>1)
	if trace: t0=world._profile.capture(&"buildings",t0)
	# No model may retain a live branch while the batch is being sealed.
	for bridge in bridges: _query.buildings.append(bridge._model())
	_query._lookup.index_sites(_query)
	for name in ["stock","production_state","cache_seed","resources","ground_goods","caches","events","cells","water_tiles","water_surface","fixed_bridges","terrain_revision","elapsed","depot","pending_seconds","tick_remainder","foot_traffic","foot_traffic_revision","enclosures","enclosure_revision","terrain_heights"]:
		_fields[name]=_query.get(name)
	for enemy in world.combat.enemies:
		_enemies[enemy.id]=Record.person(enemy,prior._enemies.get(enemy.id) if prior!=null else null)
	_fields.enemies=Record.frozen(_enemies.values())
	_fields.combat_alert_revision=world.combat.alert_revision
	_fields.combat_alert_text=world.combat.alert_text
	_fields.refuge_seconds=world.combat.refuge_seconds
	_fields.last_refugees=world.combat.last_refugees
	_fields.make_read_only()
	if trace: world._profile.capture(&"indexes_and_fields",t0)

func _ensure_buildings() -> void:
	if _all_buildings: return
	_all_buildings=true
	_query.buildings.clear()
	for record in buildings: _query.buildings.append(record._model())
	_query._lookup.index_sites(_query)

func _ensure_people() -> void:
	if _query.settlers.is_empty():
		for record in settlers: _query.settlers.append(record._model())

func get_cart(id:int) -> Dictionary: return _carts.get(id,{})
func _get(name:StringName) -> Variant:
	if name=="foot_traffic": return _fields.foot_traffic.duplicate()
	return _fields.get(name)
func _set(name:StringName,_value:Variant) -> bool: return _fields.has(name)
func get_building(id:int):
	_resolve_sites()
	return _buildings.get(id)
func has_settler(id:int) -> bool: return _base_people.has(id)
func get_pose(id:int):
	var row:Variant=_row(id)
	return Record.render(row) if row!=null else null
func get_settler(id:int):
	var row:Variant=_row(id)
	if row==null: return null
	if (row[Record.Row.HISTORY] is int or row[Record.Row.TIMERS][0] is int) and row[Record.Row.DETAIL]==null:
		if not _details.has(id):
			_details[id]=Record.detail(row,_tick,_work,_trace.get_ref() if _trace!=null else null)
		return _details[id]
	if row[Record.Row.DETAIL]==null: row[Record.Row.DETAIL]=Record.detail(row)
	return row[Record.Row.DETAIL]
func day_index() -> int: return _query.day_index()
func enclosure_error(kind:String,rect:Rect2i) -> String:
	_ensure_people()
	_ensure_buildings()
	return _query.enclosure_error(kind,rect)
func poster_error(hall_id:int,poster:Dictionary) -> String:
	_ensure_people()
	_ensure_buildings()
	return _query.poster_error(hall_id,poster)
## The game's seed, which picks its days of rain (weather.gd).
func weather_seed() -> int: return _query.cache_seed
func hour_of_day() -> float: return _query.hour_of_day()
func walkable(tile:Vector2i) -> bool: return _query.walkable(tile)
func water_level(tile:Vector2i) -> float: return _query.water_level(tile)
func can_recover(good:String) -> bool: return _query.can_recover(good)
func food_total() -> float: return _query.food_total()
func recipe_unlocked(id:String) -> bool: return _query.recipe_unlocked(id)
func placement_error(kind:String,tile:Vector2i,rotation:int) -> String:
	_ensure_people()
	_ensure_buildings()
	return _query.placement_error(kind,tile,rotation)
func conveyor_plan(kind:String,points:Array,to:Vector2i,other:bool=false) -> Dictionary:
	_ensure_people()
	_ensure_buildings()
	return _query.conveyor_plan(kind,points,to,other)
func conveyor_pieces(kind:String,points:Array) -> Array:
	_ensure_buildings()
	return _query.conveyor_pieces(kind,points)
func nearby_work_target(point:Vector3) -> Dictionary:
	_ensure_buildings()
	return Record.frozen(_query.nearby_work_target(point))
func on_graded_deck(point: Vector3) -> bool:
	var tile := Definitions.world_tile(point)
	for b in _query._lookup.bridges.get(tile,[]):
		if b.kind in ["bridge_g2","bridge_g3","bridge_g4"] and _query.usable_building(b): return true
	return false

func walking_surface_height(point:Vector3) -> float: return _query.walking_surface_height(point)
func carried_bottles() -> Vector2i:
	_ensure_people()
	return _query.carried_bottles()
func assigned_to(s,building_id:int) -> bool: return s.workplace_id==building_id or int(s.suspended_task.get("workplace",-1))==building_id
func staff_counts(b) -> Vector2i: return _staff.get(b.id,Vector2i.ZERO)
func usable_building(b) -> bool:
	var record:SnapshotRecord=get_building(b.id)
	return record!=null and _query.usable_building(record._model())
func recipe_progress(b) -> float:
	if b.kind=="digsite": _ensure_people()
	return _query.recipe_progress(get_building(b.id)._model())
