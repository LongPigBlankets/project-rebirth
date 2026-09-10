extends RefCounted
## Milestone progress counts extraction, never starting stock or delivery twice.
const TOPICS := {
	"coal_mining": {"name": "Coal Mining", "good": "wood", "required": 20, "task": "Chop 20 wood", "unlocks": "coal"},
	"clay_digging": {"name": "Clay Digging", "good": "coal", "required": 10, "task": "Mine 10 coal", "unlocks": "clay"},
	"oven": {"name": "Oven", "good": "clay", "required": 10, "task": "Dig 10 clay", "unlocks": "oven", "effect": "Build an Oven to cook mushrooms, wild game and fish."},
	"digging_mining": {"name":"Digging and Mining","good":"tools_produced","required":5,"task":"Produce 5 tools","unlocks":"scrap","effect":"Recover scrap and broken glass with an equipped Basic Tool."},
	"glass_melting": {"name":"Basic Glass melting","good":"broken_glass","required":20,"task":"Gather 20 broken glass","unlocks":"melt_glass","effect":"Kiln: 3 broken glass → 1 Glass."},
	"scrap_smelting": {"name":"Basic scrap smelting","good":"kiln_seconds","required":259200,"task":"Run kilns for 3 cumulative days (seconds)","unlocks":"smelt_scrap","effect":"Kiln: 3 scrap → 1 Iron + 1 Waste Metal."}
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
		if unlocked(id) and id in ["coal_mining","clay_digging"]: result.append(TOPICS[id].unlocks)
	if unlocked("digging_mining"):
		result.append("scrap")
		result.append("broken_glass")
	return result

func restore(value: Variant) -> void:
	extracted.clear()
	for key in DataSchema.dictionary(value):
		extracted[str(key)] = maxi(0, int(DataSchema.number(value[key])))
