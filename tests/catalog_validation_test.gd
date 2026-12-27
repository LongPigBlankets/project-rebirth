extends SceneTree
## Content validators for goods, grades and recipes. They keep production chains closed as new
## goods and recipes arrive: references resolve, grades exist, every input can be obtained,
## every selectable recipe can run from what the world provides, and every waste has a sink.
## KNOWN_GAPS is a ratchet: a new problem fails, and so does a listed gap that has been fixed.
const Catalog=preload("res://scripts/data/catalog.gd")

# Goods that enter the world outside recipes, beyond deposits, starting supplies and map caches.
const WORLD_SOURCES:={
	"vegetable_oil":"hypermarket bulk stores (hypermarket.gd)",
	"water":"river and pond collection",
	"rice":"supermarket dry groceries",
	"flour":"supermarket dry groceries",
	"hides":"hunting wild game (world_state.gd)",
	"forestry_waste":"felling trees (world_state.gd)",
	"agricultural_waste":"harvesting backyard plots (world_state.gd)",
	"brick":"seeded salvage caches (starting_supplies.gd)",
	"concrete_block":"seeded salvage caches (starting_supplies.gd)",
	"iron":"seeded salvage caches (starting_supplies.gd)",
	"glass":"seeded salvage caches (starting_supplies.gd)",
	"fabric":"seeded salvage caches (starting_supplies.gd)",
	"broken_tools":"seeded salvage caches (starting_supplies.gd)",
	"steel":"seeded salvage caches (starting_supplies.gd)",
	"chassis":"abandoned road vehicle salvage (neighbourhood.gd)",
	"car":"frontier ruin salvage (frontier.gd)",
	"diesel":"frontier ruin salvage (frontier.gd)",
}
# Waste that leaves play outside recipes.
const WORLD_SINKS:={
	"biowaste":"latrine pits collect it (settlement_support.gd)",
}
const KNOWN_GAPS:={
	"never_runnable":{},
	"unobtainable":{},
	"waste_without_sink":{},
}
var checks:=0
var failures:=0
var found:={"never_runnable":{},"unobtainable":{},"waste_without_sink":{}}
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func grade_count(good:String) -> int:
	var top:=0
	for row in Definitions.GOOD_GRADES:
		if row.get("good_id")==good: top=maxi(top,int(row.get("level",1)))
	return maxi(top,1)
func add(available:Dictionary,good:String,grade:int) -> bool:
	if not available.has(good): available[good]={}
	if available[good].has(grade): return false
	available[good][grade]=true
	return true
func satisfied(available:Dictionary,entry:Dictionary) -> bool:
	for grade in available.get(entry.good,{}):
		if grade>=int(entry.get("min_grade",1)) and (int(entry.get("max_grade",0))==0 or grade<=int(entry.max_grade)): return true
	return false
func selectable_recipes() -> Dictionary:
	# Recipes that at least one building can select, including inherited ones.
	var result:={}
	for kind in Definitions.BUILDING_TYPES:
		for id in Definitions.BUILDING_TYPES[kind].allowed_recipes:
			expect(Definitions.RECIPES.has(id),"Allowed recipe exists %s.%s"%[kind,id])
			if Definitions.recipe_for(kind,id).get("id","")==id: result[id]=true
	return result
func world_sources() -> Dictionary:
	var available:={}
	for good in Definitions.RESOURCE_TYPES: add(available,good,1)
	var supplies:Dictionary=Catalog.document("starting_supplies")
	for good in supplies: add(available,good,1)
	var caches=Catalog.document("map_features").get("cache",[])
	for cache in (caches if caches is Array else [caches]):
		for item in cache.get("contents",[]): add(available,str(item.good),int(item.get("grade",1)))
	for good in WORLD_SOURCES: add(available,good,1)
	return available
func references(recipes:Dictionary) -> void:
	for id in Definitions.RECIPES:
		var recipe:=DataSchema.normalize("recipe",Definitions.RECIPES[id])
		expect(Definitions.BUILDING_TYPES.has(recipe.building_type),"Recipe building exists %s"%id)
		expect(recipes.has(id),"Recipe selectable by a building %s"%id)
		for side in ["consumes","produces"]:
			for entry in recipe[side]:
				expect(Definitions.GOODS.has(entry.good),"Known good %s.%s %s"%[id,side,entry.good])
				var grade:=int(entry.get("min_grade" if side=="consumes" else "grade",1))
				expect(grade>=1 and grade<=grade_count(entry.good),"Grade G%d exists for %s in %s"%[grade,entry.good,id])
				if side=="consumes" and int(entry.get("max_grade",0))>0: expect(int(entry.max_grade)>=grade,"Grade window is not empty %s.%s"%[id,entry.good])
	for kind in Definitions.BUILDING_TYPES:
		for good in Definitions.BUILDING_TYPES[kind].construction_cost:
			expect(Definitions.GOODS.has(good),"Construction good exists %s.%s"%[kind,good])
func needs(recipe: Dictionary) -> Array:
	var terms:Array=recipe.consumes.duplicate()
	terms.append_array(recipe.production.get("installed",[]))
	if recipe.production.has("catalyst"): terms.append(recipe.production.catalyst)
	return terms

func reachability(recipes:Dictionary) -> void:
	var available:=world_sources()
	for site in Definitions.BUILDING_TYPES.values(): # Fumes come with the fire, not from a recipe.
		for medium in site.exhaust_profile: add(available,str(medium)+"_exhaust",1)
	var ran:={}
	var changed:=true
	while changed:
		changed=false
		for id in recipes:
			var recipe:=DataSchema.normalize("recipe",Definitions.RECIPES[id])
			if not ran.has(id) and needs(recipe).all(func(e): return e.get("optional")==true or satisfied(available,e)):
				ran[id]=true; changed=true
			if ran.has(id):
				for entry in recipe.produces:
					if add(available,entry.good,int(entry.get("grade",1))): changed=true
	for row in Definitions.GOOD_GRADES:
		if row.good_id in ["molten_copper","hot_cast_copper"] and int(row.level)==1: continue # Recovered copper is never cast; the row is there because every good has a grade 1.
		expect(available.get(row.good_id,{}).has(int(row.level)),"No route to %s G%d"%[row.good_id,row.level])
	var consumed:={}
	var produced:={}
	for id in Definitions.RECIPES:
		var recipe:=DataSchema.normalize("recipe",Definitions.RECIPES[id])
		for entry in needs(recipe):
			consumed[entry.good]=true
			if not available.has(entry.good): found.unobtainable[entry.good]="consumed by "+id
		for entry in recipe.produces: produced[entry.good]=true
		if recipes.has(id) and not ran.has(id):
			var missing:=PackedStringArray()
			for entry in needs(recipe):
				if entry.get("optional")!=true and not satisfied(available,entry): missing.append("%s G%d+"%[entry.good,int(entry.get("min_grade",1))])
			found.never_runnable[id]="missing "+", ".join(missing)
	for good in Definitions.GOODS:
		var tags:Array=DataSchema.array(Definitions.GOODS[good].get("tags"))
		if "waste" in tags and not consumed.has(good) and not WORLD_SINKS.has(good): found.waste_without_sink[good]="no recipe consumes it"
	var end_products:=PackedStringArray()
	for good in produced:
		if not consumed.has(good): end_products.append(good)
	end_products.sort()
	print("CATALOG_INFO: %d/%d recipes have input sources before building requirements (see production-dependencies.md); produced but not consumed by any recipe: %s"%[ran.size(),recipes.size(),", ".join(end_products)])
func _init() -> void:
	for retired in ["blunt_weapons","weapons","plastic"]:
		expect(not Definitions.GOODS.has(retired),"Retired goods stay out of the catalogue "+retired)
	expect(Definitions.GOODS.truck.name=="Lorry" and grade_count("truck")==1 and grade_count("pickup_truck")==2,"Distinct vehicle ladders")
	expect(Definitions.GOODS.coke.name=="Petroleum Coke" and Definitions.grade_name("coke",1)!="Charcoal","Petroleum coke is distinct from charcoal")
	var recipes:=selectable_recipes()
	references(recipes)
	reachability(recipes)
	for category in found:
		for key in found[category]: expect(KNOWN_GAPS[category].has(key),"New %s: %s (%s)"%[category,key,found[category][key]])
		for key in KNOWN_GAPS[category]: expect(found[category].has(key),"Fixed gap still listed in KNOWN_GAPS: %s %s"%[category,key])
	for good in WORLD_SOURCES: expect(Definitions.GOODS.has(good),"World source is a known good "+good)
	print("CATALOG_VALIDATION_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
