extends RefCounted
## Data adapters for excavation, engines and metallurgy.
const RECIPES = [
	["dig", "digsite", {}, {"dirt":1}],
	["mine_hematite", "digsite", {}, {"hematite":1}],
	["dismantle_car", "workshop", {"car":1}, {"engine":1}],
	["inspect_engine", "workshop", {"engine":1}, {"engine":1,"engine_knowledge":1}],
	["build_cart", "workshop", {"engine":1}, {"motorised_cart":1}],
	["melt_scrap", "furnace", {"scrap":3}, {"iron":1,"waste_metal":1}],
	["melt_hematite", "furnace", {"hematite":5}, {"iron":1,"waste_metal":2}],
	["preheat_hematite", "furnace", {"hematite":3}, {"molten_hematite":3}],
	["cast_hematite", "furnace", {"molten_hematite":3}, {"iron":1}]
]
static func recipes(result: Dictionary) -> Dictionary:
	for row in RECIPES:
		var inputs:=[]
		var outputs:=[]
		for good in row[2]: inputs.append({"good":good,"qty":row[2][good]})
		for good in row[3]: outputs.append({"good":good,"qty":row[3][good]})
		result[row[0]]=DataSchema.normalize("recipe",{"id":row[0],"name":str(row[0]).capitalize(),"building_type":row[1],"duration":28800,"labour_profile":{"general":1},"consumes":inputs,"produces":outputs})
	result.inspect_engine.name="Inspect Engine"
	result.build_cart.name="Build Motorised Cart"
	return result
static func buildings(result: Dictionary) -> Dictionary:
	result.workshop.allowed_recipes.append_array(["dismantle_car","inspect_engine","build_cart"])
	for row in [["digsite","Digsite",[2,2],["dig","mine_hematite"]],["furnace","Basic Furnace",[3,3],["melt_scrap","melt_hematite","preheat_hematite","cast_hematite"]]]:
		result[row[0]]=DataSchema.normalize("building_type",{"id":row[0],"name":row[1],"footprint":row[2],"allowed_recipes":row[3]})
	return result
static func goods(result: Dictionary) -> Dictionary:
	for id in ["hematite","molten_hematite","engine","diesel","motorised_cart","engine_knowledge","dirt"]:
		result[id]=DataSchema.normalize("good",{"id":id,"name":id.capitalize(),"category":"count" if id in ["engine","motorised_cart","engine_knowledge"] else "mass"})
	return result
