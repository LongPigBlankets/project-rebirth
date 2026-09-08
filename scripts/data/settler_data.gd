class_name SettlerData
extends Resource
## Authoritative person record. Rendering nodes never own simulation state.

const EMPTY_SPEED: float = 0.3
const CARRY_SPEED: float = 0.2

@export var id: int = 0
@export var display_name: String = "Settler"
@export var position: Vector3 = Vector3.ZERO
@export_range(-10, 10) var happiness: float = 3.0
@export_range(-10, 10) var health: float = 6.0
@export var carried_good: String = "wood"
@export var carried_amount: int = 0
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

func walking_speed() -> float:
	return CARRY_SPEED if carried_amount > 0 else EMPTY_SPEED

func move_for(delta: float) -> void:
	var budget: float = walking_speed() * delta
	while budget > 0.0 and not path.is_empty():
		var distance: float = position.distance_to(path[0])
		if distance <= budget:
			position = path[0]
			path.remove_at(0)
			budget -= distance
		else:
			position = position.move_toward(path[0], budget)
			budget = 0.0

func work_hours(now: float) -> float:
	var cutoff: float = now - 7.0 * 24.0 * 60.0
	var seconds: float = 0.0
	for entry in work_history:
		var start: float = maxf(float(entry[0]), cutoff)
		seconds += maxf(0.0, float(entry[1]) - start)
	return seconds / 60.0 # Prototype calendar: 60 simulated seconds = one game hour.

func record_work(start: float, end: float) -> void:
	if not work_history.is_empty() and is_equal_approx(float(work_history[-1][1]), start):
		work_history[-1][1] = end
	else:
		work_history.append([start, end])

func to_dict() -> Dictionary:
	return {"id": id, "name": display_name, "position": [position.x, position.y, position.z],
		"happiness": happiness, "health": health, "good": carried_good, "amount": carried_amount,
		"food": food_access, "water": hot_water_access, "entertainment": entertainment_access,
		"workplace": workplace_id, "job": job, "preferred_resource_id": preferred_resource_id, "work_history": work_history}

static func from_dict(d: Dictionary) -> SettlerData:
	var s := SettlerData.new()
	s.id = int(d.id)
	s.display_name = str(d.name)
	s.position = Vector3(float(d.position[0]), float(d.position[1]), float(d.position[2]))
	s.happiness = clampf(float(d.happiness), -10, 10)
	s.health = clampf(float(d.health), -10, 10)
	s.carried_good = str(d.good)
	s.carried_amount = maxi(0, int(d.amount))
	s.food_access = clampf(float(d.food), 0, 1)
	s.hot_water_access = clampf(float(d.water), 0, 1)
	s.entertainment_access = clampf(float(d.entertainment), 0, 1)
	s.workplace_id = int(d.workplace)
	s.job = str(d.job)
	s.preferred_resource_id = int(d.get("preferred_resource_id", -1))
	s.work_history = d.get("work_history", []).duplicate(true)
	return s
