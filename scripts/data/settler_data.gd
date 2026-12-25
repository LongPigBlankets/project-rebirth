class_name SettlerData
extends Resource
const Rest:=preload("res://scripts/accommodation.gd")

# A session binds each actor to one slot until the roster changes. Store
# integer slots only, so a held snapshot cannot retain a live actor. The
# four native clock columns are published together, independently of this list.
var _view_slot:=-1
var _view_edits:Array[int]=[]
var _view_dirty:=false
# A negative mask requires a complete first row. Otherwise the detached
# native generation carries forward all columns untouched since publication.
enum Column { MOTION=1, WORK_TIME=2, FEAR=4, WARMTH=8, PROGRESS=16, UPHILL=32, LABEL=64, FLAGS=128, SOLVED=256, ROUTE=512 }
var _view_columns:=-1
var _view_label:=""
var _view_flags:=0
var _view_route:=false
var _view_data_dirty:=false
# Bound to this session's journal. Only mutable work containers enter it,
# never actors. Repeated edits within a step overwrite the same column.
var _view_work:Dictionary={}

func changed_history() -> void:
	if _view_slot>=0: _view_work[2*_view_slot]=work_history

func changed_practice() -> void:
	if _view_slot>=0: _view_work[2*_view_slot+1]=skill_practice

# In-place dictionary and array edits do not reliably invoke setters.
func changed_data() -> void:
	_view_data_dirty=true
	changed_view()

func changed_view(columns:int=0) -> void:
	_view_columns|=columns
	if _view_slot>=0 and not _view_dirty:
		_view_dirty=true
		_view_edits.append(_view_slot)

func clear_path() -> void:
	if not path.is_empty():
		changed_view()
		path.clear()

var _snapshot_revision:=0:
	set(value):
		_snapshot_revision=value
		_crew_facts_dirty=true
		changed_view()
# A hint only. Check the previous frame's owning instance before reuse.
var _motion_slot:=-1
# Separate from snapshot tracking. Jobs can change during an advance,
# even when the session does not publish a frame between minutes.
var _crew_facts_dirty:=true
var _crew_pose_dirty:=true
var _crew_slot:=-1
var _crew_edits:Array[int]=[]
# A meal, drink or scheduled needs update leaves identity and assignment intact.
var _needs_revision:=0:
	set(value):
		_needs_revision=value
		_crew_facts_dirty=true
		changed_view()
## Authoritative person record. Rendering nodes never own simulation state.

const CARRY_CAPACITY: int = 2
## A storekeeper takes as much as a Wheelbarrow holds. Provisional.
const KEEPER_LOAD: float = 6.0
const EMPTY_SPEED: float = 0.06
const CARRY_SPEED: float = 0.04
var manual_wait: bool = false:
	set(value):
		if manual_wait!=value: _snapshot_revision+=1
		manual_wait=value
var work_tile:=Vector2i(-1,-1):
	set(value):
		if work_tile!=value: _snapshot_revision+=1
		work_tile=value
var inside_building: int=-1:
	set(value):
		if inside_building!=value: _snapshot_revision+=1
		inside_building=value
var hold_seconds: float=0
var hold_arrived: bool=false:
	set(value):
		if hold_arrived!=value: _snapshot_revision+=1
		hold_arrived=value
var hold_target:=Vector2i.ZERO:
	set(value):
		if hold_target!=value: _snapshot_revision+=1
		hold_target=value
var loose_target: int = -1:
	set(value):
		if loose_target!=value: _snapshot_revision+=1
		loose_target=value
var auto_task: String = "":
	set(value):
		if auto_task!=value: _snapshot_revision+=1
		auto_task=value
var avoidance_retry: float = 0.0: # Transient local path-planning cooldown.
	set(value):
		if avoidance_retry!=value: changed_view(Column.MOTION)
		avoidance_retry=value
# Raise an alarm on depletion, including edits and uphill drain. Dispatch it
# at the original minute boundary, in the original daily rotation.
var _needs_due:=true
# Partial half-hour consumption survives saves, including a change of speed.
var water_credit:=0.0:
	set(value):
		if water_credit!=value: _needs_revision+=1
		water_credit=value
var need_drain:=0.0
var awake_drain:=0.0
var meal_good:="":
	set(value):
		if meal_good!=value: _snapshot_revision+=1
		meal_good=value
var pickup_units:=0:
	set(value):
		if pickup_units!=value: _snapshot_revision+=1
		pickup_units=value
var harvest_units:=0:
	set(value):
		if harvest_units!=value: _snapshot_revision+=1
		harvest_units=value
var incoming_units:=0:
	set(value):
		if incoming_units!=value: _snapshot_revision+=1
		incoming_units=value
var incoming_good:="":
	set(value):
		if incoming_good!=value: _snapshot_revision+=1
		incoming_good=value
var reserved_cart:=-1:
	set(value):
		if reserved_cart!=value: _snapshot_revision+=1
		reserved_cart=value
var water_retry_at:=0.0:
	set(value):
		if water_retry_at!=value: _snapshot_revision+=1
		water_retry_at=value
# Transient location tests are local to the current world and layout.
var _crew_heat_world:=-1
var _crew_heat_layout:=-1
var _crew_heat_revision:=-1
var _crew_heat_position:Vector3
var _crew_heat_still:=false
var _crew_stand_owner:=-1
var _crew_stand_revision:=-1
var _crew_stand_position:Vector3
var _crew_stand_walls:Array=[]
var _crew_stand_capacity:=-1
var _crew_at_stand:=false
var _heated:=false
var food_seconds: float = 86400.0:
	set(value):
		if food_seconds!=value: _needs_revision+=1
		food_seconds=value
		if value<=0: _needs_due=true
var sleep_seconds: float = 86400.0:
	set(value):
		if sleep_seconds!=value: _needs_revision+=1
		sleep_seconds=value
		if value<preload("res://scripts/settler_needs.gd").REST_THRESHOLD: _needs_due=true
var water_seconds: float = 21600.0:
	set(value):
		if water_seconds!=value: _needs_revision+=1
		water_seconds=value
		if value<=0: _needs_due=true
var water_capacity: float = 21600.0:
	set(value):
		if water_capacity!=value: _needs_revision+=1
		water_capacity=value
var fear: float = 0.0:
	set(value):
		if fear!=value: changed_view(Column.FEAR)
		fear=value
var combat: Dictionary=preload("res://scripts/combat_data.gd").normalize(null):
	set(value):
		changed_data()
		combat=value
var basic_tool: bool = false:
	set(value):
		if basic_tool!=value: _snapshot_revision+=1
		basic_tool=value
var tool_grade: int = 1:
	set(value):
		if tool_grade!=value: _snapshot_revision+=1
		tool_grade=value
var carried_grade: int = 1:
	set(value):
		if carried_grade!=value: _snapshot_revision+=1
		carried_grade=value
var bottle: String = "": # Empty, bottles, or bottled_water; independent of cargo.
	set(value):
		if bottle!=value: _snapshot_revision+=1
		bottle=value
var need_task: String = "":
	set(value):
		if need_task!=value: _snapshot_revision+=1
		need_task=value
var water_source: Dictionary = {}:
	set(value):
		changed_data()
		water_source=value
var need_target: Vector2i = Vector2i.ZERO:
	set(value):
		if need_target!=value: _snapshot_revision+=1
		need_target=value
var sleep_progress: float = 0.0
# The part of this sleep spent in a heated building.
var heated_seconds: float = 0.0:
	set(value):
		if heated_seconds!=value: _needs_revision+=1
		heated_seconds=value
# How new a tent or a house still feels, from 1 to 0. Everyone starts out
# used to the open ground (accommodation.gd).
var tent_novelty: float = 1.0:
	set(value):
		if tent_novelty!=value: _needs_revision+=1
		tent_novelty=value
var housing_novelty: float = 1.0:
	set(value):
		if housing_novelty!=value: _needs_revision+=1
		housing_novelty=value
# End of the bonus for waking on the right side of the bed, or -1.
var right_side_until: float = -1.0:
	set(value):
		if right_side_until!=value: _needs_revision+=1
		right_side_until=value
# When the last sleep of any quality ended. A missed night shows up here.
var slept_at: float = -86400.0:
	set(value):
		if slept_at!=value: _needs_revision+=1
		slept_at=value
var scheduled_wake_at: float = -1.0:
	set(value):
		if scheduled_wake_at!=value: _snapshot_revision+=1
		scheduled_wake_at=value
var suspended_task: Dictionary = {}:
	set(value):
		changed_data()
		suspended_task=value
var cart_id: int=-1:
	set(value):
		if cart_id!=value: _snapshot_revision+=1
		cart_id=value
var driving: bool=false:
	set(value):
		if driving!=value: changed_view(Column.FLAGS)
		driving=value
var pushing: bool=false: # Derived from the linked vehicle when the driver boards.
	set(value):
		if pushing!=value: changed_view(Column.FLAGS)
		pushing=value
var furnace_seconds: float=0.0:
	set(value):
		if furnace_seconds!=value: _snapshot_revision+=1
		furnace_seconds=value
var delivery_cart_id: int=-1:
	set(value):
		if delivery_cart_id!=value: _snapshot_revision+=1
		delivery_cart_id=value
var recovery_goods: Array[String] = []: # Derived from settlement research.
	set(value):
		changed_data()
		recovery_goods=value

@export var id: int = 0:
	set(value):
		if id!=value:
			_snapshot_revision+=1
			if _view_slot>=0: _view_edits.append(-1)
		id=value
@export var display_name: String = "Settler":
	set(value):
		if display_name!=value: _snapshot_revision+=1
		display_name=value
@export var position: Vector3 = Vector3.ZERO:
	set(value):
		if position!=value:
			_crew_pose_dirty=true
			changed_view(Column.MOTION)
		position=value
@export_range(-10, 10) var happiness: float = 3.0:
	set(value):
		if happiness!=value: _needs_revision+=1
		happiness=value
@export_range(-10, 10) var health: float = 6.0:
	set(value):
		if health!=value: _needs_revision+=1
		health=value
@export var carried_good: String = "wood":
	set(value):
		if carried_good!=value: _snapshot_revision+=1
		carried_good=value
@export var carried_amount: int = 0:
	set(value):
		if carried_amount!=value: _snapshot_revision+=1
		carried_amount=value
var cheat_cargo: bool=false:
	set(value):
		if cheat_cargo!=value: _snapshot_revision+=1
		cheat_cargo=value
var uphill_seconds: float=0.0: # Actual climbing time in the current fixed step only.
	set(value):
		if uphill_seconds!=value: changed_view(Column.UPHILL)
		uphill_seconds=value
@export_range(0, 1) var food_access: float = 0.8:
	set(value):
		if food_access!=value: _needs_revision+=1
		food_access=value
@export_range(0, 1) var hot_water_access: float = 0.0:
	set(value):
		if hot_water_access!=value: _needs_revision+=1
		hot_water_access=value
@export_range(0, 1) var entertainment_access: float = 0.35:
	set(value):
		if entertainment_access!=value: _needs_revision+=1
		entertainment_access=value
@export var workplace_id: int = -1:
	set(value):
		if workplace_id!=value:
			_snapshot_revision+=1
			if _crew_slot>=0:
				_crew_edits.append(_crew_slot)
				_crew_edits.append(value)
		workplace_id=value
@export var job: String = "Idle":
	set(value):
		if job!=value: _snapshot_revision+=1
		job=value
var path: PackedVector3Array = PackedVector3Array():
	set(value):
		changed_view()
		path=value
var activity: String = "Resting":
	set(value):
		if activity!=value: changed_view(Column.LABEL)
		activity=value
var task_progress: float = 0.0:
	set(value):
		if task_progress!=value: changed_view(Column.PROGRESS)
		task_progress=value
var resource_id: int = -1:
	set(value):
		if resource_id!=value: _snapshot_revision+=1
		resource_id=value
var preferred_resource_id: int = -1:
	set(value):
		if preferred_resource_id!=value: _snapshot_revision+=1
		preferred_resource_id=value
var returning: bool = false:
	set(value):
		if returning!=value: _snapshot_revision+=1
		returning=value
var work_history: Array = []:
	set(value):
		work_history=value
		changed_history()
const Fields=preload("res://scripts/skill_domains.gd")
var skills: Dictionary = {}:
	set(value):
		changed_data()
		skills=value
var skill_practice: Dictionary = {}:
	set(value):
		skill_practice=value
		changed_practice()
var practice_mode: Dictionary = {}:
	set(value):
		changed_data()
		practice_mode=value
var remembered_recipes: Array = []:
	set(value):
		changed_data()
		remembered_recipes=value
var loyalty: float = 0.0:
	set(value):
		if loyalty!=value: _snapshot_revision+=1
		loyalty=value
var stability: float = 0.0:
	set(value):
		if stability!=value: _snapshot_revision+=1
		stability=value
var home_cell: Vector2i = Vector2i.ZERO:
	set(value):
		if home_cell!=value: _snapshot_revision+=1
		home_cell=value
var health_components: Dictionary = {"food": 1.0, "warmth": 1.0, "water": 1.0, "sleep": 1.0, "pollution": 1.0, "disease": 1.0}:
	set(value):
		changed_data()
		health_components=value
var starving: bool = false:
	set(value):
		if starving!=value: _needs_revision+=1
		starving=value
var last_eaten_day: int = -1:
	set(value):
		if last_eaten_day!=value: _needs_revision+=1
		last_eaten_day=value
var needs_day: int = -1:
	set(value):
		if needs_day!=value: _needs_revision+=1
		needs_day=value
var warmth_seconds: float = 0.0:
	set(value):
		if warmth_seconds!=value: changed_view(Column.WARMTH)
		warmth_seconds=value
var eating_until: float = 0.0:
	set(value):
		if eating_until!=value: _needs_revision+=1
		eating_until=value
var resting_building_id: int = -1:
	set(value):
		if resting_building_id!=value: _snapshot_revision+=1
		resting_building_id=value
# Presentation/task state is derived each simulation tick.
var eating: bool = false:
	set(value):
		if eating!=value: _snapshot_revision+=1
		eating=value
var working: bool = false:
	set(value):
		if working!=value: changed_view(Column.FLAGS)
		working=value
var animation_distance: float = 0.0:
	set(value):
		if animation_distance!=value: changed_view(Column.MOTION)
		animation_distance=value
var work_animation_time: float = 0.0:
	set(value):
		if work_animation_time!=value: changed_view(Column.WORK_TIME)
		work_animation_time=value

var working_speed: float:
	get:
		# Health 6 is the existing baseline; zero health is 62.5% capacity.
		return clampf((health + 10.0) / 16.0, 0.25, 1.25) * (0.5 if starving else 1.0) * Rest.speed(self)

func health_target() -> float:
	var total := 0.0
	for component in health_components.values(): total += clampf(DataSchema.number(component, 1), 0, 1)
	return -10.0 + 20.0 * total / 6.0

func motor_vehicle() -> bool:
	return driving and not pushing

func walking_speed() -> float:
	if driving and need_task.is_empty(): return (CARRY_SPEED if pushing else EMPTY_SPEED*5.0)*(0.5 if starving else 1.0)*Fields.PRODUCTIVITY[clampi(int(DataSchema.number(skills.get("logistics"))),0,5)]
	return (CARRY_SPEED if carried_amount > 0 else EMPTY_SPEED) * (0.5 if starving else 1.0)

func carry_capacity(good: String, grade: int = 1) -> int:
	# Garage cans are portable. Stale diesel in bulk tanks needs a vehicle.
	if good=="diesel" and grade!=2: return 0
	return Definitions.units_that_fit(good,CARRY_CAPACITY) if _haulable(good) else 0

func _haulable(good: String) -> bool:
	if not Definitions.can_transport(good,"settler"): return false
	if Definitions.GOODS.has(good) and "haulable" in Definitions.GOODS[good].tags: return true
	if good=="hematite": return true
	if good in recovery_goods and good in ["coal", "clay", "scrap", "broken_glass"]: return true
	if good in ["broken_tools","bottles","bottled_water"]: return true
	if good in ["wood", "water"]: return true
	if Definitions.GOODS.has(good) and "food" in DataSchema.array(Definitions.GOODS[good].get("tags")): return true
	return false

func can_carry(good: String, grade: int = 1) -> bool:
	return carry_capacity(good,grade) > 0

func cargo_capacity() -> int:
	if not Definitions.can_transport(carried_good,"settler"): return 0
	if auto_task=="keep" or suspended_task.get("auto")=="keep": return maxi(1,Definitions.units_that_fit(carried_good,KEEPER_LOAD))
	# Only an explicitly supplied/spawned load bypasses normal hauling restrictions.
	return Definitions.units_that_fit(carried_good,CARRY_CAPACITY) if cheat_cargo and Definitions.GOODS.has(carried_good) else carry_capacity(carried_good,carried_grade)

func move_for(delta: float) -> void:
	if eating: return
	if working: work_animation_time += delta * working_speed
	var budget: float = walking_speed() * delta
	while budget > 0.0 and not path.is_empty():
		var distance: float = position.distance_to(path[0])
		if distance <= budget:
			position = path[0]
			path.remove_at(0)
			budget -= distance
			animation_distance += distance
		else:
			position = position.move_toward(path[0], budget)
			animation_distance += budget
			budget = 0.0

func work_hours(now: float) -> float:
	var cutoff: float = now - 7.0 * Definitions.DAY_SECONDS
	var seconds: float = 0.0
	for entry in work_history:
		var start: float = maxf(float(entry[0]), cutoff)
		seconds += maxf(0.0, float(entry[1]) - start)
	return seconds / Definitions.SECONDS_PER_HOUR

func record_work(start: float, end: float) -> void:
	changed_history()
	if not work_history.is_empty() and is_equal_approx(float(work_history[-1][1]), start):
		work_history[-1][1] = end
	else:
		work_history.append([start, end])

func to_dict() -> Dictionary:
	var route:=[]
	for point in path: route.append([point.x,point.y,point.z])
	return {"id": id, "name": display_name, "position": [position.x, position.y, position.z],
		"path":route,"resource_id":resource_id,"returning":returning,
		"cart_id":cart_id,"delivery_cart_id":delivery_cart_id,"furnace_seconds":furnace_seconds,"task_progress":task_progress,
		"water_source":water_source,
		"scheduled_wake_at":scheduled_wake_at,
		"work_tile":[work_tile.x,work_tile.y],"inside_building":inside_building,"hold_seconds":hold_seconds,"hold_arrived":hold_arrived,"hold_target":[hold_target.x,hold_target.y],
		"water_credit":water_credit,"need_drain":need_drain,"awake_drain":awake_drain,"meal_good":meal_good,"pickup_units":pickup_units,"harvest_units":harvest_units,
		"incoming_units":incoming_units,"incoming_good":incoming_good,"reserved_cart":reserved_cart,"water_retry_at":water_retry_at,
		"food_seconds":food_seconds,"sleep_seconds":sleep_seconds,"water_seconds":water_seconds,"water_capacity":water_capacity,"fear":0.0,"basic_tool":basic_tool,"bottle":bottle,"need_task":need_task,"need_target":[need_target.x,need_target.y],"sleep_progress":sleep_progress,"heated_seconds":heated_seconds,"slept_at":slept_at,"right_side_until":right_side_until,"tent_novelty":tent_novelty,"housing_novelty":housing_novelty,"suspended_task":suspended_task,
		"happiness": happiness, "health": health, "good": carried_good, "amount": carried_amount,"cheat_cargo":cheat_cargo,
		"tool_grade":tool_grade,"carried_grade":carried_grade,"combat":combat,
		"manual_wait": manual_wait, "loose_target": loose_target, "auto_task": auto_task,
		"food": food_access, "water": hot_water_access, "entertainment": entertainment_access,
		"workplace": workplace_id, "job": job, "preferred_resource_id": preferred_resource_id, "work_history": work_history,
		"skills": skills, "training_version":2,"skill_practice":skill_practice,"practice_mode":practice_mode,"remembered_recipes": remembered_recipes, "loyalty": loyalty, "stability": stability, "home_cell": [home_cell.x, home_cell.y],
		"health_components": health_components, "starving": starving, "last_eaten_day": last_eaten_day,
		"needs_day": needs_day, "warmth_seconds": warmth_seconds, "eating_until": eating_until, "resting_building_id": resting_building_id}

static func from_dict(source: Variant) -> SettlerData:
	var d := DataSchema.dictionary(source)
	var s := SettlerData.new()
	d = DataSchema._merge(s.to_dict(), d)
	var position_values := DataSchema.array(d.position)
	if position_values.size() != 3: position_values = [0, 0, 0]
	d.position = position_values.map(func(value: Variant) -> float: return DataSchema.number(value))
	s.id = int(d.id)
	s.display_name = str(d.name)
	s.position = Vector3(float(d.position[0]), float(d.position[1]), float(d.position[2]))
	for point in DataSchema.array(d.get("path")):
		if point is Array and point.size()==3: s.path.append(Vector3(DataSchema.number(point[0]),0,DataSchema.number(point[2])))
	s.resource_id=int(DataSchema.number(d.get("resource_id"),-1))
	s.returning=d.get("returning")==true
	s.happiness = clampf(float(d.happiness), -10, 10)
	s.health = clampf(float(d.health), -10, 10)
	s.combat=preload("res://scripts/combat_data.gd").normalize(d.get("combat"))
	s.carried_grade=maxi(1,int(DataSchema.number(d.get("carried_grade"),1)))
	s.carried_good = str(d.good)
	s.cheat_cargo=d.get("cheat_cargo")==true
	s.auto_task = DataSchema.string_value(d.get("auto_task"))
	s.suspended_task = DataSchema.dictionary(d.get("suspended_task"))
	s.carried_amount = clampi(int(d.amount), 0, s.cargo_capacity())
	s.food_access = clampf(float(d.food), 0, 1)
	s.hot_water_access = clampf(float(d.water), 0, 1)
	s.entertainment_access = clampf(float(d.entertainment), 0, 1)
	s.workplace_id = int(d.workplace)
	s.job = str(d.job)
	s.cart_id=int(DataSchema.number(d.get("cart_id"),-1))
	s.delivery_cart_id=int(DataSchema.number(d.get("delivery_cart_id"),-1))
	s.furnace_seconds=maxf(0,DataSchema.number(d.get("furnace_seconds")))
	s.task_progress=maxf(0,DataSchema.number(d.get("task_progress")))
	s.manual_wait = d.get("manual_wait") == true
	s.work_tile=DataSchema.vector2i_value(d.get("work_tile"),Vector2i(-1,-1))
	s.inside_building=int(DataSchema.number(d.get("inside_building"),-1))
	s.hold_seconds=clampf(DataSchema.number(d.get("hold_seconds")),0,21600)
	s.hold_arrived=d.get("hold_arrived")==true
	s.hold_target=DataSchema.vector2i_value(d.get("hold_target"))
	s.loose_target = int(DataSchema.number(d.get("loose_target"), -1))
	s.auto_task = DataSchema.string_value(d.get("auto_task"))
	for field in ["water_credit","need_drain","awake_drain","water_retry_at"]:
		s.set(field,maxf(0,DataSchema.number(d.get(field))))
	for field in ["pickup_units","harvest_units","incoming_units"]:
		s.set(field,maxi(0,int(DataSchema.number(d.get(field)))))
	s.meal_good=DataSchema.string_value(d.get("meal_good"))
	s.incoming_good=DataSchema.string_value(d.get("incoming_good"))
	s.reserved_cart=int(DataSchema.number(d.get("reserved_cart"),-1))
	s.food_seconds=clampf(DataSchema.number(d.get("food_seconds"),86400),0,86400)
	s.sleep_seconds=clampf(DataSchema.number(d.get("sleep_seconds"),86400),0,2*86400)
	s.water_capacity=86400.0 if DataSchema.number(d.get("water_capacity"),21600)>21600 else 21600.0
	s.water_seconds=clampf(DataSchema.number(d.get("water_seconds"),s.water_capacity),0,s.water_capacity)
	s.basic_tool=d.get("basic_tool")==true
	s.tool_grade=maxi(1,int(DataSchema.number(d.get("tool_grade"),1)))
	s.bottle=DataSchema.string_value(d.get("bottle"))
	if s.bottle not in ["bottles","bottled_water"]: s.bottle=""
	s.need_task=DataSchema.string_value(d.get("need_task"))
	s.water_source=DataSchema.dictionary(d.get("water_source"))
	if s.need_task not in ["food","water","sleep","tool","provision","latrine","medical","equip"]: s.need_task=""
	s.need_target=DataSchema.vector2i_value(d.get("need_target"))
	s.sleep_progress=maxf(0,DataSchema.number(d.get("sleep_progress")))
	s.heated_seconds=maxf(0,DataSchema.number(d.get("heated_seconds")))
	s.tent_novelty=clampf(DataSchema.number(d.get("tent_novelty"),1.0),0,1)
	s.housing_novelty=clampf(DataSchema.number(d.get("housing_novelty"),1.0),0,1)
	s.right_side_until=DataSchema.number(d.get("right_side_until"),-1.0)
	s.slept_at=DataSchema.number(d.get("slept_at"),-86400.0)
	s.scheduled_wake_at=DataSchema.number(d.get("scheduled_wake_at"),-1.0)
	s.suspended_task=DataSchema.dictionary(d.get("suspended_task"))
	s.preferred_resource_id = int(d.get("preferred_resource_id", -1))
	s.work_history = []
	for entry in DataSchema.array(d.get("work_history")):
		if entry is Array and entry.size() == 2 and entry[0] != null and entry[1] != null:
			s.work_history.append([DataSchema.number(entry[0]), DataSchema.number(entry[1])])
	var record := DataSchema.normalize("settler", d)
	s.skills = record.skills
	for domain in DataSchema.dictionary(d.get("skill_practice")):
		# Old saves kept the whole L0 log even after awarding L1.
		if not d.has("training_version") and DataSchema.number(s.skills.get(domain))>=1: continue
		var log:=DataSchema.dictionary(d.skill_practice[domain])
		if domain=="negotiation":
			s.skill_practice.negotiation={"successes":maxi(0,int(DataSchema.number(log.get("successes"))))}
			continue
		s.skill_practice[str(domain)]={}
		for mode in log:
			if mode in Fields.PRACTICE or mode=="credit": s.skill_practice[str(domain)][mode]=maxf(0,DataSchema.number(log[mode]))
	for domain in DataSchema.dictionary(d.get("practice_mode")):
		if d.practice_mode[domain] in Fields.PRACTICE: s.practice_mode[str(domain)]=d.practice_mode[domain]
	if not DataSchema.dictionary(source).has("skill_practice") and s.furnace_seconds>0: s.skill_practice.metallurgy={"solo":s.furnace_seconds/3600.0}
	s.remembered_recipes = record.remembered_recipes
	s.loyalty = record.loyalty
	s.stability = record.stability
	s.home_cell = DataSchema.vector2i_value(record.home_cell)
	s.health_components = record.health_components
	s.starving = record.starving
	s.last_eaten_day = record.last_eaten_day
	s.needs_day = record.needs_day
	s.warmth_seconds = record.warmth_seconds
	s.eating_until = record.eating_until
	s.resting_building_id = record.resting_building_id
	return s
