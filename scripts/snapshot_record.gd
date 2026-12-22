class_name SnapshotRecord
extends RefCounted
## Detached record. Public properties are getter-only; nested containers are frozen.
var _source:Object
var _fields:Dictionary={}
static var _properties:Dictionary={}
static func properties(source:Object) -> Array:
	var script:Script=source.get_script()
	if not _properties.has(script):
		var names:=[]
		for p in script.get_script_property_list():
			if not (p.usage & PROPERTY_USAGE_SCRIPT_VARIABLE): continue
			if p.name in ["working_speed","_lookup","_schedule","_needs_due","_heated","_snapshot_revision","_motion_slot","_needs_revision","_profile","_core"]: continue
			if not str(p.name).begins_with("_layout_") and not str(p.name).begins_with("_view_") and not str(p.name).begins_with("_crew_"): names.append(p.name)
		_properties[script]=names
	return _properties[script]
# Copy only changed branches. Packed arrays are mutable even inside read-only
# dictionaries, so never retain the live path or traffic buffer.
static func frozen(value:Variant, old:Variant=null) -> Variant:
	if typeof(old)==typeof(value) and old==value: return old
	if value is Dictionary:
		var result:Dictionary=value.duplicate()
		for key in result: result[key]=frozen(result[key],old.get(key) if old is Dictionary else null)
		result.make_read_only()
		return result
	if value is Array:
		var result:Array=value.duplicate()
		for i in range(result.size()): result[i]=frozen(result[i],old[i] if old is Array and i<old.size() else null)
		result.make_read_only()
		return result
	if typeof(value)>=TYPE_PACKED_BYTE_ARRAY: return value.duplicate()
	return value

var _script:Script
var _identity:int=0
var _revision:int=-1
var _indices:Dictionary={}
var _motion:Array=[]
var _containers:Array=[]

# A shared name table for compact typed reads. Positive slots are scalar
# samples and negative slots are containers which can be mutated in place.
static func _slots(frame:Array,mutable:Array) -> Dictionary:
	var slots:={}
	for i in frame.size(): slots[frame[i]]=i+1
	for i in mutable.size(): slots[mutable[i]]=-i-1
	slots.make_read_only()
	return slots

# Keep the render packet independent of changing timers and long routes.
# Its next point is null when stationary. No live model or path is retained.
class Pose:
	var _motion:Array
	var _fields:Dictionary
	var _needs:Dictionary
	var _gear:Dictionary
	var _skills:Dictionary
	var _capacity:int

	# A dynamic _get returning null signals an unknown property in Godot.
	# Declare the nullable waypoint explicitly for stationary people.
	var next_point:Variant:
		get: return _motion[7]
		set(_value): pass
	var moving:bool:
		get: return _motion[7]!=null
		set(_value): pass

	func _get(name:StringName) -> Variant:
		match name:
			&"position": return _motion[0]
			&"working": return _motion[1]
			&"work_animation_time": return _motion[2]
			&"animation_distance": return _motion[3]
			&"driving": return _motion[4]
			&"pushing": return _motion[5]
			&"fear": return _motion[6]
			&"combat": return _gear
			&"skills": return _skills
		return _fields.get(name) if _fields.has(name) else _needs.get(name)

	func _set(_name:StringName,_value:Variant) -> bool: return true
	func cargo_capacity() -> int: return _capacity

# A private row holds immutable pose data, exact historical values and two
# lazy views. Reuse the row for unchanged publications, including first reads
# made after the next snapshot. A cached view must never point back to its row.
enum Row { OWNER, REVISION, NEEDS_REVISION, FIELDS, NEEDS, MOTION, TIMERS, RARE,
	HISTORY, PRACTICE, ROUTE, CAPACITY, GEAR, POSE, DETAIL }
const NO_PERSON:Array=[]
static var _person_slots:=_slots([
		&"position",&"working",&"work_animation_time",&"animation_distance",&"driving",&"pushing",&"fear",
		&"activity",&"avoidance_retry",&"need_drain",&"awake_drain",&"warmth_seconds",
		&"sleep_progress",&"task_progress",&"hold_seconds",&"uphill_seconds"],[
		&"combat",&"water_source",&"suspended_task",&"recovery_goods",&"skills",&"practice_mode",
		&"remembered_recipes",&"path",&"work_history",&"skill_practice"])
const NEED_NAMES:=[
	&"food_seconds",&"water_seconds",&"water_capacity",&"sleep_seconds",&"food_access",
	&"hot_water_access",&"entertainment_access",&"water_credit",&"health",&"happiness",
	&"starving",&"last_eaten_day",&"needs_day",&"eating_until",&"slept_at",&"right_side_until",&"heated_seconds",&"tent_novelty",&"housing_novelty"]
static var _cold_names:Array=[]
var _needs:Dictionary
var _standalone_row:Array

static func _identity_fields(s:SettlerData) -> Dictionary:
	if _cold_names.is_empty():
		for name in properties(SettlerData.new()):
			if not _person_slots.has(name) and name!=&"health_components" and name not in NEED_NAMES:
				_cold_names.append(name)
	var fields:={}
	for name in _cold_names: fields[name]=s.get(name)
	fields.make_read_only()
	return fields

static func _needs_fields(s:SettlerData,prior:Variant) -> Dictionary:
	var needs:={}
	for name in NEED_NAMES: needs[name]=s.get(name)
	needs.working_speed=s.working_speed
	needs.health_components=frozen(s.health_components,prior)
	needs.make_read_only()
	return needs

static func _gear(combat:Dictionary) -> Dictionary:
	var gear:={"in_latrine":combat.in_latrine,"engaged":combat.engaged,
		"hp":combat.hp,"weapon":combat.weapon,"weapon_grade":combat.weapon_grade,
		"armour_grade":combat.armour_grade}
	gear.make_read_only()
	return gear

# One detached frame per publication. Packed arrays use copy-on-write.
# Commands, service arrivals and loads can supersede the last native row.
# In that case the snapshot takes the exact script values instead.
class TimerFrame:
	var values:PackedFloat64Array
	func _init(buffer:PackedFloat64Array) -> void:
		values=buffer
	func matches(offset:int,s:SettlerData) -> bool:
		return offset+3<values.size() and values[offset]==s.need_drain and values[offset+1]==s.awake_drain \
			and values[offset+2]==s.sleep_progress and values[offset+3]==s.hold_seconds

# Temporary during one synchronous publication. A row with a dirty bit
# must pass through Rust before it is observable, even on a paused frame.
class Changes:
	const Mirror=preload("res://scripts/native_movement.gd").Mirror
	var people:Array=[]
	var masks:=PackedInt32Array()
	var sites:Array=[]
	var keys:=PackedInt64Array()
	var updates:=PackedFloat64Array()
	var activities:=PackedStringArray()
	var operations:Array=[]
	var progress_ids:=PackedInt64Array()
	var factory:RefCounted
	var poses:PackedFloat64Array
	var offsets:PackedInt32Array
	var tracked:=false
	var actors:Array
	func _init(core:RefCounted) -> void:
		factory=core.factory
		poses=core.pose_rows
		offsets=core.pose_offsets
		actors=core.motion

# The stable part of an actor can outlive many render and activity frames.
# Direct commands, new ownership, nested edits and changed routes still
# produce ordinary detached rows. A timer override lasts one publication.
static func stage_actor(s:SettlerData,old:Array,tick:TimerFrame,slot:int,changes:Changes) -> bool:
	if old.is_empty() or s._view_data_dirty or old[Row.OWNER]!=s.get_instance_id() or old[Row.REVISION]!=s._snapshot_revision or old[Row.NEEDS_REVISION]!=s._needs_revision or not tick.matches(slot*4,s):
		return false
	const Col=SettlerData.Column
	var mask:=s._view_columns
	var route_slot:=-1
	# A solver-owned path is immutable. Check actor ownership and the full
	# remaining route to catch a post-solver redirect or in-place edit.
	if old[Row.ROUTE]!=s.path:
		route_slot=s._motion_slot
		if route_slot<0 or route_slot>=changes.actors.size(): return false
		var actor:Array=changes.actors[route_slot]
		if actor[Changes.Mirror.OWNER]!=s.get_instance_id() or actor[Changes.Mirror.PATH]!=s.path: return false
	if mask<0:
		mask=255
		s._view_flags=int(s.working)|(int(s.driving)<<1)|(int(s.pushing)<<2)
		s._view_label=s.activity
	else:
		# Work and service effects can change twice within one advance.
		if mask&Col.FLAGS:
			var flags:=int(s.working)|(int(s.driving)<<1)|(int(s.pushing)<<2)
			if s._view_flags==flags: mask&=~Col.FLAGS
			else: s._view_flags=flags
		if mask&Col.LABEL:
			if s._view_label==s.activity: mask&=~Col.LABEL
			else: s._view_label=s.activity
	if route_slot>=0 or s._view_route:
		mask|=Col.ROUTE
		s._view_route=route_slot>=0
	s._view_columns=0
	if mask==0: return true
	var data:=changes.updates
	if mask&Col.WORK_TIME: data.append(s.work_animation_time)
	if mask&Col.FEAR: data.append(s.fear)
	if mask&Col.WARMTH: data.append(s.warmth_seconds)
	if mask&Col.PROGRESS: data.append(s.task_progress)
	if mask&Col.UPHILL: data.append(s.uphill_seconds)
	if mask&Col.LABEL: changes.activities.append(s.activity)
	if mask&Col.MOTION:
		var p:=changes.offsets[slot] if slot<changes.offsets.size() else -1
		var poses:=changes.poses
		if p>=0 and s.position==Vector3(poses[p+1],0,poses[p+2]) and s.animation_distance==poses[p+4] and s.avoidance_retry==poses[p+3]:
			mask|=Col.SOLVED
		else:
			data.append(s.position.x)
			data.append(s.position.y)
			data.append(s.position.z)
			data.append(s.animation_distance)
			data.append(s.avoidance_retry)
	if mask&Col.ROUTE: data.append(route_slot)
	changes.keys.append(s.id)
	changes.keys.append((slot<<13)|(s._view_flags<<10)|mask)
	return true

static func sample(s:SettlerData,old:Array,tick:TimerFrame=null,slot:int=0,changes:Changes=null) -> Array:
	var identity:=s.get_instance_id()
	var reuse:bool=not old.is_empty() and old[Row.OWNER]==identity
	var standard:bool=s.get_script()==SettlerData
	var same:bool=standard and reuse and old[Row.REVISION]==s._snapshot_revision
	var unchanged_data:bool=reuse and changes!=null and changes.tracked and not s._view_data_dirty
	var same_needs:bool=reuse and old[Row.NEEDS_REVISION]==s._needs_revision and (unchanged_data or old[Row.NEEDS].health_components==s.health_components)
	var motion:=[s.position,s.working,s.work_animation_time,s.animation_distance,s.driving,s.pushing,s.fear,
		null if s.path.is_empty() else s.path[0]]
	var timers:Array
	if tick!=null and tick.matches(slot*4,s):
		timers=[slot*4,s.activity,s.avoidance_retry,s.warmth_seconds,s.task_progress,s.uphill_seconds]
	else:
		timers=[s.activity,s.avoidance_retry,s.need_drain,s.awake_drain,s.warmth_seconds,
			s.sleep_progress,s.task_progress,s.hold_seconds,s.uphill_seconds]
	var rare:Array
	var same_rare:=unchanged_data
	if not same_rare:
		rare=[s.combat,s.water_source,s.suspended_task,s.recovery_goods,s.skills,s.practice_mode,s.remembered_recipes]
		same_rare=reuse and old[Row.RARE]==rare
	if same_rare: rare=old[Row.RARE]
	elif changes==null: rare=frozen(rare,old[Row.RARE] if reuse else null)
	var same_motion:bool=reuse and old[Row.MOTION]==motion
	# Native generations store only a roster slot in the row. A work
	# update need not replace a render pose or any general actor fields.
	var separate:=changes!=null and standard
	var same_history:bool=reuse and ((old[Row.HISTORY] is int and old[Row.HISTORY]==slot) if separate else (old[Row.HISTORY] is Array and old[Row.HISTORY]==s.work_history))
	var same_practice:bool=separate or (reuse and old[Row.PRACTICE] is Dictionary and old[Row.PRACTICE]==s.skill_practice)
	var same_path:bool=reuse and old[Row.ROUTE]==s.path
	if same and same_needs and same_motion and same_history and same_practice and same_path and same_rare and old[Row.TIMERS]==timers:
		return old
	var fields:Dictionary=old[Row.FIELDS] if same else _identity_fields(s)
	var needs:Dictionary=old[Row.NEEDS] if same_needs else _needs_fields(s,old[Row.NEEDS].health_components if reuse else null)
	var capacity:=0
	if same and (same_rare or rare[3]==old[Row.RARE][3]): capacity=old[Row.CAPACITY]
	elif s.carried_amount>0: capacity=s.cargo_capacity()
	var pose:Pose
	if same and same_needs and same_motion and capacity==old[Row.CAPACITY] and (same_rare or (rare[0]==old[Row.RARE][0] and rare[4]==old[Row.RARE][4])):
		pose=old[Row.POSE]
	# Only store a native offset if all projected values still agree.
	# Commands, a teleport or arrival can override output before publication.
	var route:PackedVector3Array=old[Row.ROUTE] if same_path else s.path
	var copy_path:=not same_path
	if changes!=null and slot<changes.offsets.size():
		var p:=changes.offsets[slot]
		if p>=0:
			var moves:=changes.poses
			if not same_motion and s.position==Vector3(moves[p+1],0,moves[p+2]) and s.animation_distance==moves[p+4]:
				motion[0]=p
				motion[3]=moves
			if copy_path:
				# The adapter replaces, never edits, its detached route mirror.
				var saved:PackedVector3Array=changes.actors[int(moves[p])][Changes.Mirror.PATH]
				if saved==s.path:
					route=saved
					copy_path=false
	if same_motion: motion=old[Row.MOTION]
	else: motion.make_read_only()
	var row:=[identity,s._snapshot_revision,s._needs_revision,fields,needs,motion,timers,rare,
		slot if separate else (old[Row.HISTORY] if same_history else s.work_history),
		null if separate else (old[Row.PRACTICE] if same_practice else s.skill_practice),
		route,capacity,
		old[Row.GEAR] if same_rare else null,pose,null]
	if changes!=null and (copy_path or not same_rare):
		var mask:=0
		if not same_rare: mask|=1<<Row.RARE
		if copy_path: mask|=1<<Row.ROUTE
		changes.people.append(row)
		changes.masks.append(mask)
	elif changes==null and not same_path: row[Row.ROUTE]=s.path.duplicate()
	if not separate:
		if not same_history: row[Row.HISTORY]=s.work_history.duplicate(true)
		if not same_practice: row[Row.PRACTICE]=s.skill_practice.duplicate(true)
	if not standard: row[Row.DETAIL]=capture(s,old[Row.DETAIL] if reuse else null)
	return row

# Materialise only the requested viewport or detail rows. A rendered pose
# never pins a complete movement generation when it survives into another.
static func _pose_fields(row:Array) -> Array:
	var motion:Array=row[Row.MOTION]
	if motion[0] is int:
		var i:int=motion[0]
		var values:PackedFloat64Array=motion[3]
		motion=[Vector3(values[i+1],0,values[i+2]),motion[1],motion[2],values[i+4],
			motion[4],motion[5],motion[6],motion[7]]
		motion.make_read_only()
		row[Row.MOTION]=motion
	return motion

static func render(row:Array) -> Pose:
	if row[Row.POSE]==null:
		var pose:=Pose.new()
		pose._motion=_pose_fields(row)
		pose._fields=row[Row.FIELDS]
		pose._needs=row[Row.NEEDS]
		if row[Row.GEAR]==null: row[Row.GEAR]=_gear(row[Row.RARE][0])
		pose._gear=row[Row.GEAR]
		pose._skills=row[Row.RARE][4]
		pose._capacity=row[Row.CAPACITY]
		row[Row.POSE]=pose
	return row[Row.POSE]

static func detail(row:Array,tick:TimerFrame=null,work:RefCounted=null,audit:RefCounted=null) -> SnapshotRecord:
	var record:=SnapshotRecord.new()
	record._fields=row[Row.FIELDS]
	record._needs=row[Row.NEEDS]
	record._script=SettlerData
	record._indices=_person_slots
	var timers:Array=row[Row.TIMERS]
	if timers[0] is int:
		var values:PackedFloat64Array=tick.values
		var offset:int=timers[0]
		timers=[timers[1],timers[2],values[offset],values[offset+1],timers[3],
			values[offset+2],timers[4],values[offset+3],timers[5]]
	record._motion=_pose_fields(row).slice(0,7)+timers
	record._motion.make_read_only()
	var pair:Array
	if row[Row.HISTORY] is int:
		var t:=Time.get_ticks_usec() if audit!=null else 0
		pair=work.read_work(row[Row.HISTORY])
		if audit!=null:
			audit.cross(&"read_work",t,4,0)
			if audit.has_method("records"): audit.records(&"read_work",2)
	else: pair=[frozen(row[Row.HISTORY]),frozen(row[Row.PRACTICE])]
	record._containers=row[Row.RARE]+[row[Row.ROUTE]]+pair
	record._containers.make_read_only()
	return record

# Standalone records (including enemies) own their samples directly. Their
# rows have no cached detail view.
static func person(s:SettlerData,old:SnapshotRecord=null) -> SnapshotRecord:
	if s.get_script()!=SettlerData: return capture(s,old)
	var row:=sample(s,old._standalone_row if old!=null else NO_PERSON)
	if old!=null and is_same(old._standalone_row,row): return old
	var record:=detail(row)
	record._standalone_row=row
	return record

static var _building_slots:=_slots([
		&"progress",&"status",&"batches",&"construction_progress",&"operation_working",
		&"operation_starts",&"operation_batch",&"operation_floor",&"operation_plot"],[
		&"staff_assigned",&"inventory_buffers",&"stats",&"walled_out"])

static func building(s:BuildingData,old:SnapshotRecord=null,changes:Changes=null) -> SnapshotRecord:
	if s.get_script()!=BuildingData: return capture(s,old)
	var identity:=s.get_instance_id()
	if old!=null and old._identity!=identity: old=null
	var same:=old!=null and old._revision==s._snapshot_revision
	# Always compare nested containers. Mods, industry and commands can
	# mutate them without assigning a new outer dictionary or array.
	var containers:Array
	var retained:=false
	if old!=null:
		containers=old._containers
		retained=containers[0]==s.staff_assigned and containers[1]==s.inventory_buffers and containers[2]==s.stats and containers[3]==s.walled_out
	if same and retained:
		var prior:=old._motion
		if prior[1]==s.status and prior[2]==s.batches and prior[3]==s.construction_progress and prior[4]==s.operation_working and prior[5]==s.operation_starts and prior[6]==s.operation_batch and prior[7]==s.operation_floor and prior[8]==s.operation_plot:
			if prior[0]==s.progress: return old
			if changes!=null and changes.tracked and changes.factory.owns_progress(identity,s.progress) and not WorldState.BridgeLayout.supports(s.kind):
				changes.progress_ids.append(s.id)
				changes.progress_ids.append(identity)
				return old
	var frame:=[s.progress,s.status,s.batches,s.construction_progress,s.operation_working,
		s.operation_starts,s.operation_batch,s.operation_floor,s.operation_plot]
	if same and retained and changes!=null and changes.tracked and not WorldState.BridgeLayout.supports(s.kind):
		if changes.factory.owns_progress(identity,s.progress): frame[0]=null
		changes.operations.append([s.id,identity,frame])
		return old
	if not retained:
		var mutable:=[s.staff_assigned,s.inventory_buffers,s.stats,s.walled_out]
		if changes!=null:
			containers=mutable
			changes.sites.append(containers)
		else: containers=frozen(mutable,old._containers if old!=null else null)
	return _assemble(s,old,identity,s._snapshot_revision,_building_slots,frame,containers,same)

static func operation(base:SnapshotRecord,frame:Array) -> SnapshotRecord:
	var result:=SnapshotRecord.new()
	result._identity=base._identity
	result._indices=base._indices
	result._script=base._script
	result._containers=base._containers
	result._revision=base._revision
	result._fields=base._fields
	frame.make_read_only()
	result._motion=frame
	return result

static func _assemble(source:Object,old:SnapshotRecord,identity:int,revision:int,slots:Dictionary,frame:Array,containers:Array,same:bool) -> SnapshotRecord:
	var record:=SnapshotRecord.new()
	record._identity=identity
	record._revision=revision
	record._indices=slots
	record._script=source.get_script()
	record._containers=containers
	if not frame.is_read_only(): frame.make_read_only()
	record._motion=frame
	if same:
		record._fields=old._fields
	else:
		for name in properties(source):
			if not slots.has(name): record._fields[name]=frozen(source.get(name))
		record._fields.make_read_only()
	return record

func _init(source:Object=null) -> void:
	if source==null: return
	var record:=capture(source)
	_script=record._script
	_fields=record._fields

static func capture(source:Object, old:SnapshotRecord=null) -> SnapshotRecord:
	var script:Script=source.get_script()
	if old!=null and (old._script!=script or old._identity!=0 or not old._standalone_row.is_empty()): old=null
	var fields:Dictionary={} if old==null else old._fields
	for name in properties(source):
		var value:Variant=source.get(name)
		var before:Variant=fields.get(name)
		if old!=null and typeof(value)==typeof(before) and value==before: continue
		if fields.is_read_only(): fields=fields.duplicate()
		fields[name]=frozen(value,before)
	if fields.is_read_only(): return old
	if source is SettlerData: fields.working_speed=source.working_speed
	fields.make_read_only()
	var record:=ResearchRecord.new() if source.has_method(&"progress") else SnapshotRecord.new()
	record._script=script
	record._fields=fields
	return record

# Typed simulation helpers read this detached copy. Only instantiate it if
# the view actually requests a query (e.g. a selected person's work history).
func _model() -> Object:
	if _source==null:
		_source=_script.new()
		for name in properties(_source): _source.set(name,_get(name))
	return _source

func _get(name:StringName) -> Variant:
	var slot:int=_indices.get(name,0)
	if slot>0: return _motion[slot-1]
	if _needs.has(name): return _needs[name]
	var value:Variant=_containers[-slot-1] if slot<0 else _fields.get(name)
	return value.duplicate() if typeof(value)>=TYPE_PACKED_BYTE_ARRAY else value
func _set(name:StringName,_value:Variant) -> bool: return _fields.has(name) or _indices.has(name) or _needs.has(name)
func walking_speed() -> float: return _model().walking_speed()
func can_carry(good:String,grade:int=1) -> bool: return _model().can_carry(good,grade)
func cargo_capacity() -> int: return _model().cargo_capacity()
func carry_capacity(good:String,grade:int=1) -> int: return _model().carry_capacity(good,grade)
func work_hours(now:float) -> float: return _model().work_hours(now)
func footprint() -> Vector2i: return _model().footprint()
func valve_tile(column:int,row:int) -> Vector2i: return _model().valve_tile(column,row)
func bridge_span() -> int: return _model().bridge_span()
func world_position() -> Vector3: return _model().world_position()
func entrance_tile() -> Vector2i: return _model().entrance_tile()
func entry_tiles() -> Array[Vector2i]: return _model().entry_tiles()
func work_tiles() -> Array[Vector2i]: return _model().work_tiles()
func worker_capacity() -> int: return _model().worker_capacity()
# Only research has a progress() method. A building exposes a numeric
# progress field, which a method on the base record would hide.
class ResearchRecord extends SnapshotRecord:
	func progress(good:String) -> int: return _model().progress(good)

func ore_remaining(index:int) -> int: return _model().ore_remaining(index)
func unlocked(topic:String) -> bool: return _model().unlocked(topic)
func goods() -> Array[String]:
	var result:Array[String]=_model().goods()
	result.make_read_only()
	return result
