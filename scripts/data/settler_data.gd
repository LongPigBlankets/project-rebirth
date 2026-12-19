class_name SettlerData
extends Resource
## Authoritative person record. Rendering nodes never own simulation state.

const CARRY_CAPACITY: int = 2
const EMPTY_SPEED: float = 0.06
const CARRY_SPEED: float = 0.04
var manual_wait: bool = false
var work_tile:=Vector2i(-1,-1)
var inside_building: int=-1
var hold_seconds: float=0
var hold_arrived: bool=false
var hold_target:=Vector2i.ZERO
var loose_target: int = -1
var auto_task: String = ""
var avoidance_retry: float = 0.0 # Transient local path-planning cooldown.
var food_seconds: float = 86400.0
var sleep_seconds: float = 86400.0
var water_seconds: float = 21600.0
var water_capacity: float = 21600.0
var fear: float = 0.0
var combat: Dictionary=preload("res://scripts/combat_data.gd").normalize(null)
var basic_tool: bool = false
var tool_grade: int = 1
var carried_grade: int = 1
var bottle: String = "" # Empty, bottles, or bottled_water; independent of cargo.
var need_task: String = ""
var water_source: Dictionary = {}
var need_target: Vector2i = Vector2i.ZERO
var sleep_progress: float = 0.0
var scheduled_wake_at: float = -1.0
var suspended_task: Dictionary = {}
var cart_id: int=-1
var driving: bool=false
var pushing: bool=false # Derived from the linked vehicle when the driver boards.
var furnace_seconds: float=0.0
var delivery_cart_id: int=-1
var recovery_goods: Array[String] = [] # Derived from settlement research.

@export var id: int = 0
@export var display_name: String = "Settler"
@export var position: Vector3 = Vector3.ZERO
@export_range(-10, 10) var happiness: float = 3.0
@export_range(-10, 10) var health: float = 6.0
@export var carried_good: String = "wood"
@export var carried_amount: int = 0
var cheat_cargo: bool=false
var uphill_seconds: float=0.0 # Actual climbing time in the current fixed step only.
@export_range(0, 1) var food_access: float = 0.8
@export_range(0, 1) var hot_water_access: float = 0.0
@export_range(0, 1) var entertainment_access: float = 0.35
@export var workplace_id: int = -1
@export var job: String = "Idle"
var path: PackedVector3Array = PackedVector3Array()
var activity: String = "Resting"
var task_progress: float = 0.0
var resource_id: int = -1
var preferred_resource_id: int = -1
var returning: bool = false
var work_history: Array = []
var skills: Dictionary = {}
var skill_practice: Dictionary = {}
var practice_mode: Dictionary = {}
var remembered_recipes: Array = []
var loyalty: float = 0.0
var stability: float = 0.0
var home_cell: Vector2i = Vector2i.ZERO
var health_components: Dictionary = {"food": 1.0, "warmth": 1.0, "water": 1.0, "sleep": 1.0, "pollution": 1.0, "disease": 1.0}
var starving: bool = false
var last_eaten_day: int = -1
var needs_day: int = -1
var warmth_seconds: float = 0.0
var eating_until: float = 0.0
var resting_building_id: int = -1
# Presentation/task state is derived each simulation tick.
var eating: bool = false
var working: bool = false
var animation_distance: float = 0.0
var work_animation_time: float = 0.0

var working_speed: float:
	get:
		# Health 6 is the existing baseline; zero health is 62.5% capacity.
		return clampf((health + 10.0) / 16.0, 0.25, 1.25) * (0.5 if starving else 1.0)

func health_target() -> float:
	var total := 0.0
	for component in health_components.values(): total += clampf(DataSchema.number(component, 1), 0, 1)
	return -10.0 + 20.0 * total / 6.0

func walking_speed() -> float:
	if driving and need_task.is_empty(): return (CARRY_SPEED if pushing else EMPTY_SPEED*5.0)*(0.5 if starving else 1.0)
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
		"food_seconds":food_seconds,"sleep_seconds":sleep_seconds,"water_seconds":water_seconds,"water_capacity":water_capacity,"fear":0.0,"basic_tool":basic_tool,"bottle":bottle,"need_task":need_task,"need_target":[need_target.x,need_target.y],"sleep_progress":sleep_progress,"suspended_task":suspended_task,
		"happiness": happiness, "health": health, "good": carried_good, "amount": carried_amount,"cheat_cargo":cheat_cargo,
		"tool_grade":tool_grade,"carried_grade":carried_grade,"combat":combat,
		"manual_wait": manual_wait, "loose_target": loose_target, "auto_task": auto_task,
		"food": food_access, "water": hot_water_access, "entertainment": entertainment_access,
		"workplace": workplace_id, "job": job, "preferred_resource_id": preferred_resource_id, "work_history": work_history,
		"skills": skills, "skill_practice":skill_practice,"practice_mode":practice_mode,"remembered_recipes": remembered_recipes, "loyalty": loyalty, "stability": stability, "home_cell": [home_cell.x, home_cell.y],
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
	s.food_seconds=clampf(DataSchema.number(d.get("food_seconds"),86400),0,86400)
	s.sleep_seconds=clampf(DataSchema.number(d.get("sleep_seconds"),86400),0,86400)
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
		var log:=DataSchema.dictionary(d.skill_practice[domain])
		s.skill_practice[str(domain)]={}
		for mode in ["solo","peer","mentor"]: s.skill_practice[str(domain)][mode]=maxf(0,DataSchema.number(log.get(mode)))
	for domain in DataSchema.dictionary(d.get("practice_mode")):
		if d.practice_mode[domain] in ["solo","peer","mentor"]: s.practice_mode[str(domain)]=d.practice_mode[domain]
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
