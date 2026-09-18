extends RefCounted
## Milestone progress counts extraction, never starting stock or delivery twice.
const Catalog = preload("res://scripts/data/catalog.gd")
static var TOPICS: Dictionary = Catalog.index("research")
static var DEPENDENCIES: Dictionary = dependencies()
var extracted: Dictionary = {}
static func dependencies() -> Dictionary:
	var result := {}
	for id in TOPICS: result[id] = TOPICS[id].get("dependencies",[])
	return result
var cheat_unlock_all: bool=false

func record(good: String, amount: int) -> void:
	if amount > 0: extracted[good] = progress(good) + amount

func progress(good: String) -> int:
	return maxi(0, int(DataSchema.number(extracted.get(good))))

func unlocked(topic: String) -> bool:
	if not TOPICS.has(topic): return false
	if cheat_unlock_all: return true
	if progress(TOPICS[topic].good)<TOPICS[topic].required: return false
	for parent in DEPENDENCIES.get(topic,[]):
		if not unlocked(parent): return false
	return true

func goods() -> Array[String]:
	var result: Array[String] = []
	for id in TOPICS:
		if unlocked(id) and id in ["coal_mining","clay_digging"]: result.append(TOPICS[id].unlocks)
	if unlocked("digging_mining"):
		result.append("scrap")
		result.append("broken_glass")
	return result

func restore(value: Variant) -> void:
	extracted.clear()
	for key in DataSchema.dictionary(value):
		extracted[str(key)] = maxi(0, int(DataSchema.number(value[key])))
