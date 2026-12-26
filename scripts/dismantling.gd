extends RefCounted
## Installed equipment must be taken apart before anyone can carry it away.
## The best mechanic present decides how much survives. The rest is scrap.
## Rates and scrap shares are provisional.
const Inventory:=preload("res://scripts/graded_inventory.gd")
const RADIUS:=10.0
const INTACT:=[0.0,0.20,0.40,0.65,0.85,1.0]
# Share of the lost weight that becomes each scrap good.
const SCRAP:={
	"piping":{"scrap":1.0},
	"vessel":{"scrap":0.6,"alloy_scrap":0.4},
	"moving_parts":{"scrap":0.8,"alloy_scrap":0.2},
	"motor":{"scrap":0.6,"e_waste":0.2,"alloy_scrap":0.2},
	"engine":{"scrap":0.8,"alloy_scrap":0.2},
	"compressor":{"scrap":0.8,"alloy_scrap":0.2},
	"hydraulic_equipment":{"scrap":0.7,"alloy_scrap":0.2,"oil_waste":0.1},
	"transformer":{"scrap":0.5,"alloy_scrap":0.3,"e_waste":0.2},
	"wire":{"alloy_scrap":1.0},
	"electrical_components":{"e_waste":1.0},
	"printed_circuit_board":{"e_waste":1.0},
	"computers":{"e_waste":0.6,"salvaged_plastic":0.3,"broken_glass":0.1},
}
# These pipes are copper or alloy.
const ALLOY_PIPE_GRADE:=3

static func fitted(token:String) -> bool:
	return SCRAP.has(Inventory.good(token))

static func shares(token:String) -> Dictionary:
	if Inventory.good(token)=="piping" and Inventory.grade(token)>=ALLOY_PIPE_GRADE: return {"alloy_scrap":1.0}
	return SCRAP[Inventory.good(token)]

static func level(person) -> int:
	return clampi(int(DataSchema.number(person.skills.get("mechanical"))),0,INTACT.size()-1) if person!=null else 0

static func best(people:Array):
	var result=null
	for person in people:
		if person.combat.hp>0 and (result==null or level(person)>level(result)): result=person
	return result

static func crew(world,position:Vector3) -> Array:
	return world.settlers.filter(func(p): return p.position.distance_to(position)<=RADIUS)

static func intact(amount:int,rank:int) -> int:
	return roundi(amount*INTACT[rank])

# Every original token stays in the section, so depleted equipment reads as zero.
static func strip(stock:Dictionary,rank:int) -> Dictionary:
	var result:=stock.duplicate()
	var lost:={}
	for token in stock:
		if not fitted(token): continue
		result[token]=intact(stock[token],rank)
		var weight:float=(stock[token]-result[token])*Definitions.unit_weight(Inventory.good(token))
		var parts:=shares(token)
		for good in parts: lost[good]=lost.get(good,0.0)+weight*parts[good]
	for good in lost:
		var amount:=roundi(lost[good])
		if amount>0: result[good]=int(result.get(good,0))+amount
	return result

static func equipment(stock:Dictionary) -> int:
	var n:=0
	for token in stock:
		if fitted(token): n+=int(stock[token])
	return n
