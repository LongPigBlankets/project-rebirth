extends RefCounted
## Translate only saved inventory fields, never user names or arbitrary dictionary keys.
## Old saves did not record which food was frozen or which dairy product was stored.
const Inventory=preload("res://scripts/graded_inventory.gd")
const GOODS := {
	"frozen_raw_food":"frozen_meat", "wild_game":"meat", "dairy_products":"cheese",
	"beeswax":"honey", "car_engine":"engine", "fuels":"diesel", "concrete":"concrete_block",
	"iron_parts":"iron", "steel_parts":"steel", "basic_tools":"tool", "parts":"moving_parts",
}
const REMOVED_RECIPES := [
	"butcher_wild_game", "iron_parts_g1", "iron_parts_g2", "steel_parts_g1", "steel_parts_g2",
	"parts_tools_iron_g1", "parts_tools_iron_g2", "parts_tools_steel_g1", "parts_tools_steel_g2",
]

static func _grade(old: String, level: int) -> int:
	match old:
		"fuels": return 2 # Grade 1 is stale diesel.
		"dairy_products", "frozen_raw_food", "wild_game", "beeswax": return 1
		_: return level

static func _inventory(items: Dictionary, graded: bool = true) -> void:
	for token in items.keys():
		var old:=Inventory.good(str(token))
		if not GOODS.has(old): continue
		var amount:=maxf(0,DataSchema.number(items[token]))
		items.erase(token)
		Inventory.add(items,GOODS[old],amount,_grade(old,Inventory.grade(str(token))) if graded else 1)

static func _record(item: Dictionary, grade_key: String = "grade") -> void:
	var old:=str(item.get("good",""))
	if not GOODS.has(old): return
	item.good=GOODS[old]
	item[grade_key]=_grade(old,int(DataSchema.number(item.get(grade_key),1)))

static func apply(data: Dictionary) -> void:
	var stock:=DataSchema.dictionary(data.get("stock"))
	data.stock=stock
	_inventory(stock)
	_inventory(DataSchema.dictionary(data.get("research_extracted")),false)
	var frontier:=DataSchema.dictionary(data.get("frontier"))
	for key in frontier:
		if str(key).ends_with("_stock"):
			for section in DataSchema.dictionary(frontier[key]).values():
				_inventory(DataSchema.dictionary(section),false)
	var station:=DataSchema.dictionary(frontier.get("station"))
	_inventory(DataSchema.dictionary(station.get("delivered")),false)
	for entry in DataSchema.array(frontier.get("carts")):
		var cargo:=DataSchema.dictionary(DataSchema.dictionary(entry).get("cargo"))
		_inventory(cargo)
	for entry in DataSchema.array(data.get("buildings")):
		var building:=DataSchema.dictionary(entry)
		_inventory(DataSchema.dictionary(building.get("inventory_buffers")))
		if building.get("current_recipe")=="cook_wild_game":
			building.current_recipe="cook_meat"
		elif building.get("current_recipe") in REMOVED_RECIPES:
			building.current_recipe=""
			building.progress=0
	for entry in DataSchema.array(data.get("resources")):
		_record(DataSchema.dictionary(entry))
	for entry in DataSchema.array(data.get("caches")):
		for item in DataSchema.array(DataSchema.dictionary(entry).get("contents")):
			_record(DataSchema.dictionary(item))
	for entry in DataSchema.array(data.get("settlers")):
		var person:=DataSchema.dictionary(entry)
		var recipes:=DataSchema.array(person.get("remembered_recipes"))
		for index in range(recipes.size()-1,-1,-1):
			if recipes[index] in REMOVED_RECIPES: recipes.remove_at(index)
			elif recipes[index]=="cook_wild_game": recipes[index]="cook_meat"
		for task in [person,DataSchema.dictionary(person.get("suspended_task"))]:
			if task.get("job")=="wild_game": task.job="meat"
		# The replacement engine weighs 20 and cannot be hand-carried.
		if person.get("good")=="car_engine":
			Inventory.add(stock,"engine",maxf(0,DataSchema.number(person.get("amount"))))
			person.good="wood"
			person.amount=0
			person.carried_grade=1
		_record(person,"carried_grade")
	for entry in DataSchema.array(data.get("ground_goods")):
		var pile:=DataSchema.dictionary(entry)
		if pile.get("good")=="car_engine":
			Inventory.add(stock,"engine",maxf(0,DataSchema.number(pile.get("quantity"))))
			# Preserve pile indices for other settlers' pickup orders.
			pile.quantity=0
			pile.cheat_spawned=true
		_record(pile)
	for event in DataSchema.array(data.get("goods_history")):
		if not event is Array or event.size()!=4 or not event[1] is String: continue
		var old:=str(event[1]).get_slice(":",0)
		if GOODS.has(old):
			event[1]=GOODS[old]+":"+str(_grade(old,maxi(1,int(str(event[1]).get_slice(":",1)))))
