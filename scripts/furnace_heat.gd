extends RefCounted
## Heat for the Basic Furnace (owner, 2026-12-25). Each recipe names the heat it needs: Medium to turn ore into iron and keep
## it liquid, High to melt scrap or refine iron. A Heat Source against the furnace gives it: Firewood and Solid Biofuel burn
## at Medium heat, Metallurgical Coal and Charcoal at High heat, which also does for Medium. The furnace takes what one batch
## needs before it starts and has used it up when the batch is done.
const Inventory=preload("res://scripts/graded_inventory.gd")
static var plain:={}

static func need(recipe:Dictionary) -> Dictionary:
	for e in recipe.consumes:
		if e.good=="heat": return e
	return {}
static func level(recipe:Dictionary) -> int: return int(need(recipe).get("min_grade",1))
static func title(grade:int) -> String: return Definitions.grade_name("heat",grade)
## The same recipe without its heat, for the common production loop, which only knows the settlement's stock.
static func without(recipe:Dictionary) -> Dictionary:
	if not plain.has(recipe.id) or not is_same(plain[recipe.id][0],recipe):
		var copy:=recipe.duplicate(true)
		copy.consumes=copy.consumes.filter(func(e): return e.good!="heat")
		plain[recipe.id]=[recipe,copy]
	return plain[recipe.id][1]
static func held(b,grade:int) -> float: return Inventory.quantity(b.inventory_buffers,"heat",grade)
static func _take(from:Dictionary,grade:int,amount:float) -> Dictionary:
	var plan:=Inventory.plan(from,[{"good":"heat","qty":amount,"min_grade":grade}])
	if not plan.ok: return {}
	Inventory.take(from,plan.items)
	return plan.items

## Fetches the heat of one batch. Returns why the furnace stays cold, or nothing when it is hot enough.
static func stoke(world,b,recipe:Dictionary) -> String:
	var e:=need(recipe)
	if e.is_empty(): return ""
	var grade:=level(recipe); var short:=float(e.qty)-held(b,grade)
	if short<=.0001: return ""
	if world.industry.dirty: world.industry.rebuild(world)
	var sources:Array=world.industry.reached(world,b,"heat","heat_source")
	for source in sources:
		var share:=minf(short,Inventory.quantity(source.inventory_buffers,"heat",grade))
		if share<=.0001: continue
		var items:=_take(source.inventory_buffers,grade,share)
		for token in items: Inventory.add(b.inventory_buffers,"heat",items[token],Inventory.grade(token)); short-=items[token]
		if short<=.0001: return ""
	if sources.is_empty(): return "Needs %s · place a Heat Source against the furnace"%title(grade)
	if sources.all(func(s): return gives(s)<grade): return "Needs %s · burn Metallurgical Coal or Charcoal in the Heat Source"%title(grade)
	return "Waiting for %s from the Heat Source"%title(grade)
## The heat a Heat Source makes from the fuel it is set to.
static func gives(source) -> int:
	for e in Definitions.recipe_for(source.kind,source.current_recipe).produces:
		if e.good=="heat": return int(e.grade)
	return 0
## The batch is done: its heat is gone.
static func spend(world,b,recipe_id:String) -> void:
	var e:=need(Definitions.cached_recipe(b.kind,recipe_id))
	if e.is_empty(): return
	var items:=_take(b.inventory_buffers,int(e.get("min_grade",1)),minf(float(e.qty),held(b,int(e.get("min_grade",1)))))
	for token in items: world.GoodsAccounting.record(world,"heat",0,items[token],Inventory.grade(token))
## What the recipe panel counts as at hand: the furnace's own heat and that of the Heat Sources it reaches.
static func at_hand(world,b) -> Dictionary:
	var out:={}
	var from:=[b]; var match:Dictionary=world.Industry.port_matches(world,b)
	for id in [int(DataSchema.dictionary(b.stats.get("connections")).get("heat",-1)),int(match.heat.building) if match.has("heat") else -1]:
		var source=world.get_building(id) if id>=0 else null
		if source!=null and source.kind=="heat_source" and source not in from: from.append(source)
	for b2 in from:
		for token in b2.inventory_buffers:
			if Inventory.good(token)=="heat": out[token]=float(out.get(token,0.))+float(b2.inventory_buffers[token])
	return out
