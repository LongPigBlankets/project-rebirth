extends RefCounted
## Heat for the Basic Furnace (owner, 2026-12-25). Each recipe names the heat it needs: Medium to turn ore into iron and keep
## it liquid, High to melt scrap or refine iron. A Heat Source against the furnace gives it: Firewood and Solid Biofuel burn
## at Medium heat, Metallurgical Coal and Charcoal at High heat, which also does for Medium. The furnace takes what one batch
## needs before it starts and has used it up when the batch is done.
## Owner, 2026-12-26: heat goes without steam only from a module to one that touches it. Through a pipe it travels with steam
## (scripts/thermal_pipes.gd). So every machine keeps the heat it makes, and the ones against it draw on it.
const Inventory=preload("res://scripts/graded_inventory.gd")
const Thermal=preload("res://scripts/thermal_pipes.gd")
## A machine that holds this many batches' worth stops burning fuel until somebody takes the heat.
const FULL:=4.
static var makers:={}

static func makes(kind:String) -> bool:
	if not makers.has(kind):
		makers[kind]=DataSchema.array(Definitions.BUILDING_TYPES.get(kind,{}).get("allowed_recipes")).any(func(id):
			return Definitions.RECIPES.has(id) and Definitions.RECIPES[id].produces.any(func(e): return e.good=="heat"))
	return makers[kind]
static func touching(a,b) -> bool:
	var one:=Rect2i(a.tile,a.footprint()); var two:=Rect2i(b.tile,b.footprint())
	return one.grow_individual(1,0,1,0).intersects(two) or one.grow_individual(0,1,0,1).intersects(two)
## The machines that can give this one heat: any that touches it, or touches another machine of its line.
static func near(world,b) -> Array:
	var links=world.get("industry")
	if links!=null and links.dirty: links.rebuild(world)
	var found:Array=links.heat_near.get(b.id,[]) if links!=null else []
	if links==null or not links.heat_near.has(b.id):
		found=world.buildings.filter(func(other): return other.id!=b.id and makes(other.kind) and touching(other,b)).map(func(other): return other.id)
		if links!=null: links.heat_near[b.id]=found
	return found.map(func(id): return world.get_building(id)).filter(func(other):
		return other!=null and world.usable_building(other) and other.mode=="production")
static func sources(world,b) -> Array:
	var out:=near(world,b)
	if world.get("industry")!=null:
		var more:Array=[]
		for port in ["heat","heat_in"]: more.append_array(world.industry.reached(world,b,port))
		if Definitions.RECIPES.get(b.current_recipe,{}).get("production",{}).has("line"):
			for id in preload("res://scripts/process_lines.gd").reservation(world,b).get("members",[]):
				if id!=b.id: more.append_array(near(world,world.get_building(id)))
		for other in more:
			if other not in out and makes(other.kind): out.append(other)
	return out
## All the heat within reach: its own, that of the machines against it, and what the steam in its pipe end carries.
static func pool(world,b) -> Dictionary:
	var out:={}
	for from in [b]+sources(world,b):
		for token in from.inventory_buffers:
			if Inventory.good(token)=="heat": out[token]=float(out.get(token,0.))+float(from.inventory_buffers[token])
	if Thermal.steam_demand(b).has("heat"):
		var carried:=Thermal.hot_steam(b)
		for grade in carried: Inventory.add(out,"heat",carried[grade],grade)
	return out
static func draw(world,b,token:String,amount:float) -> void:
	for from in [b]+sources(world,b):
		var share:=minf(amount,float(from.inventory_buffers.get(token,0.)))
		if share>0.: Inventory.take(from.inventory_buffers,{token:share}); amount-=share
		if amount<=.000001: return
	Thermal.take_hot(world,b,Inventory.grade(token),amount)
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
	var plan:=Inventory.plan(pool(world,b),[{"good":"heat","qty":e.qty,"min_grade":grade}])
	if plan.ok:
		for token in plan.items:
			var fetched:=float(plan.items[token])-float(b.inventory_buffers.get(token,0.))
			if fetched<=.0001: continue
			var own:=float(b.inventory_buffers.get(token,0.))
			b.inventory_buffers[token]=0.
			draw(world,b,token,fetched)
			b.inventory_buffers[token]=own+fetched
		return ""
	var fires:=sources(world,b)
	if b.kind!="furnace":
		if fires.is_empty(): return "Needs %s · place a %s against it"%[title(grade),"Basic Oven" if grade==1 else "Heat Source"]
		return "Waiting for %s from the %s"%[title(grade),Definitions.BUILDINGS[fires[0].kind].name]
	if fires.is_empty(): return "Needs %s · place a Heat Source against the furnace"%title(grade)
	if fires.all(func(f): return gives(f)<grade): return "Needs %s · burn Metallurgical Coal or Charcoal in the Heat Source"%title(grade)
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
