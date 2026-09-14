extends RefCounted
## Milestone progress counts extraction, never starting stock or delivery twice.
const TOPICS := {
	"coal_mining": {"name": "Coal Mining", "good": "wood", "required": 20, "task": "Chop 20 wood", "unlocks": "coal"},
	"clay_digging": {"name": "Clay Digging", "good": "coal", "required": 10, "task": "Mine 10 coal", "unlocks": "clay"},
	"oven": {"name": "Oven", "good": "clay", "required": 10, "task": "Dig 10 clay", "unlocks": "oven", "effect": "Build an Oven to cook mushrooms, wild game and fish."}
}
var extracted: Dictionary = {}

func record(good: String, amount: int) -> void:
	if amount > 0: extracted[good] = progress(good) + amount

func progress(good: String) -> int:
	return maxi(0, int(DataSchema.number(extracted.get(good))))

func unlocked(topic: String) -> bool:
	return TOPICS.has(topic) and progress(TOPICS[topic].good) >= TOPICS[topic].required

func goods() -> Array[String]:
	var result: Array[String] = []
	for id in TOPICS:
		if unlocked(id) and id != "oven": result.append(TOPICS[id].unlocks)
	return result

func restore(value: Variant) -> void:
	extracted.clear()
	for key in DataSchema.dictionary(value):
		extracted[str(key)] = maxi(0, int(DataSchema.number(value[key])))
