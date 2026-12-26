extends RefCounted
## Translate only saved inventory fields, never user names or arbitrary dictionary keys.
## Old saves did not record which food was frozen or which dairy product was stored.
const Inventory=preload("res://scripts/graded_inventory.gd")
const GOODS := {
	"blunt_weapons":"melee_weapons", "weapons":"melee_weapons", "plastic":"salvaged_plastic",
	"frozen_raw_food":"frozen_meat", "wild_game":"meat", "dairy_products":"cheese",
	"beeswax":"honey", "car_engine":"engine", "fuels":"diesel", "concrete":"concrete_block",
	"pig_iron":"iron", "iron_parts":"iron", "steel_parts":"steel", "basic_tools":"tool", "parts":"moving_parts",
}
const RENAMED_RECIPES := {
	"cook_wild_game":"cook_meat", "blunt_from_tools":"melee_from_tools",
	"blunt_from_scrap":"melee_from_scrap", "blunt_steel":"melee_steel",
}
const REMOVED_RECIPES := [
	"butcher_wild_game", "iron_parts_g1", "iron_parts_g2", "steel_parts_g1", "steel_parts_g2",
	"parts_tools_iron_g1", "parts_tools_iron_g2", "parts_tools_steel_g1", "parts_tools_steel_g2",
]

static func _replacement(old: String, level: int) -> String:
	# Only the old second truck grade denoted a pickup. The rest share the lorry entry.
	if old=="truck" and level>1: return "pickup_truck" if level==2 else "truck"
	return GOODS.get(old,"")

static func _grade(old: String, level: int) -> int:
	match old:
		"fuels": return 2 # Grade 1 is stale diesel.
		"truck", "dairy_products", "frozen_raw_food", "wild_game", "beeswax", "pig_iron": return 1
		_: return level

static func _inventory(items: Dictionary, graded: bool = true) -> void:
	for token in items.keys():
		var old:=Inventory.good(str(token))
		if old=="engine_knowledge":
			items.erase(token)
			continue
		var level:=Inventory.grade(str(token))
		var good:=_replacement(old,level)
		if good.is_empty(): continue
		var amount:=maxf(0,DataSchema.number(items[token]))
		items.erase(token)
		Inventory.add(items,good,amount,_grade(old,level) if graded else 1)

static func _record(item: Dictionary, grade_key: String = "grade") -> void:
	var old:=str(item.get("good",""))
	var level:=int(DataSchema.number(item.get(grade_key),1))
	var good:=_replacement(old,level)
	if good.is_empty(): return
	item.good=good
	item[grade_key]=_grade(old,level)

# Legacy portable hot water cools in place. Preserve both the quantity
# and the historical production entries, including across repeated loads.
static func _cool_water(items: Dictionary) -> void:
	for token in items.keys():
		if Inventory.good(str(token))!="hot_water": continue
		var litres:=DataSchema.number(items[token])
		if litres>0: Inventory.add(items,"water",litres)
		items.erase(token)

static func apply(data: Dictionary) -> void:
	var stock:=DataSchema.dictionary(data.get("stock"))
	data.stock=stock
	# Inspection progress lives in research. Older stocks may contain the retired key.
	var progress:=DataSchema.dictionary(data.get("research_extracted"))
	if DataSchema.number(stock.get("engine_knowledge"))>0 or DataSchema.number(progress.get("engine_knowledge"))>0:
		progress.engines_inspected=maxi(1,int(DataSchema.number(progress.get("engines_inspected"))))
		data.research_extracted=progress
	progress.erase("engine_knowledge")
	_inventory(stock)
	_cool_water(stock)
	_inventory(progress,false)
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
		_cool_water(cargo)
	for entry in DataSchema.array(data.get("buildings")):
		var building:=DataSchema.dictionary(entry)
		var buffers:=DataSchema.dictionary(building.get("inventory_buffers"))
		_inventory(buffers)
		var kind:=DataSchema.string_value(building.get("building_type"),DataSchema.string_value(building.get("kind")))
		if kind not in ["boiler","boiler_g2",Definitions.HEAT_RECOVERY,Definitions.STEAM_BLOCK] and kind not in Definitions.THERMAL_PIPES: _cool_water(buffers)
		if building.get("current_recipe") in RENAMED_RECIPES:
			building.current_recipe=RENAMED_RECIPES[building.current_recipe]
		elif building.get("current_recipe") in REMOVED_RECIPES:
			building.current_recipe=""
			building.progress=0
	for entry in DataSchema.array(data.get("resources")):
		_record(DataSchema.dictionary(entry))
	for entry in DataSchema.array(data.get("caches")):
		for item in DataSchema.array(DataSchema.dictionary(entry).get("contents")):
			_record(DataSchema.dictionary(item))
	var people:=DataSchema.array(data.get("settlers"))+DataSchema.array(DataSchema.dictionary(data.get("combat")).get("enemies"))
	for entry in people:
		var person:=DataSchema.dictionary(entry)
		var combat:=DataSchema.dictionary(person.get("combat"))
		if combat.get("weapon") in ["blunt_weapons","weapons"]: combat.weapon="melee_weapons"
		_record(DataSchema.dictionary(combat.get("equipment_request")))
		var recipes:=DataSchema.array(person.get("remembered_recipes"))
		for index in range(recipes.size()-1,-1,-1):
			if recipes[index] in REMOVED_RECIPES: recipes.remove_at(index)
			elif recipes[index] in RENAMED_RECIPES: recipes[index]=RENAMED_RECIPES[recipes[index]]
		for task in [person,DataSchema.dictionary(person.get("suspended_task"))]:
			if task.get("job")=="wild_game": task.job="meat"
		# The replacement engine weighs 20 and cannot be hand-carried.
		if person.get("good")=="car_engine":
			Inventory.add(stock,"engine",maxf(0,DataSchema.number(person.get("amount"))))
			person.good="wood"
			person.amount=0
			person.carried_grade=1
		if person.get("good")=="hot_water":
			person.good="water"
			person.carried_grade=1
		_record(person,"carried_grade")
	for entry in DataSchema.array(data.get("ground_goods")):
		var pile:=DataSchema.dictionary(entry)
		if pile.get("good")=="car_engine":
			Inventory.add(stock,"engine",maxf(0,DataSchema.number(pile.get("quantity"))))
			# Preserve pile indices for other settlers' pickup orders.
			pile.quantity=0
			pile.cheat_spawned=true
		if pile.get("good")=="hot_water":
			pile.good="water"
			pile.grade=1
		_record(pile)
	for event in DataSchema.array(data.get("goods_history")):
		if not event is Array or event.size()!=4 or not event[1] is String: continue
		var old:=str(event[1]).get_slice(":",0)
		var level:=maxi(1,int(str(event[1]).get_slice(":",1)))
		var good:=_replacement(old,level)
		if not good.is_empty(): event[1]=good+":"+str(_grade(old,level))
