extends SceneTree
## Export the reconciled runtime catalogue for the dependency audit.
const Frontier=preload("res://scripts/frontier.gd")
const Factory=preload("res://scripts/factory_salvage.gd")
const Construction=preload("res://scripts/construction.gd")
const Restoration=preload("res://scripts/restoration.gd")
const Catalog=preload("res://scripts/data/catalog.gd")

func _init() -> void:
	var sites:={}
	var salvage:={}
	for kind in Definitions.BUILDING_TYPES:
		var b:Dictionary=Definitions.BUILDING_TYPES[kind]
		if not b.placeable: continue
		var requirements:=Construction.requirements(kind)
		var grade:=Construction.equipment_grade(kind)
		if grade>1: requirements.append({"good":"construction_equipment","min_grade":grade,"qty":1})
		sites[kind]={"name":b.name,"inputs":requirements,"orders":b.allowed_recipes}
	# A derelict module can be repaired without the parts to build a new one.
	var repairs:={}
	for site in Restoration.SITES.values():
		for spec in site.modules:
			repairs[spec.kind]={"site":site.title,"inputs":Restoration.lines(spec.bill)+Restoration.lines(Restoration.equipment(spec))}
		for good in site.get("shed",{}).get("goods",{}):
			var key:="%s@%d"%[Restoration.Inventory.good(good),Restoration.Inventory.grade(good)]
			if not salvage.has(key): salvage[key]={}
			salvage[key][site.title+" shed"]=site.shed.goods[good]
	for id in Frontier.RUINS:
		var site:Dictionary=Frontier.RUINS[id]
		for good in site.get("goods",{}):
			var key:=str(good,"@",int(site.get("grades",{}).get(good,1)))
			if not salvage.has(key): salvage[key]={}
			salvage[key][str(site.name," #",id)]=site.goods[good]
	var salvage_sites:=Frontier.SALVAGE_SITES.values()
	salvage_sites.append(Frontier.Station.lorry_site(Frontier.Station.fresh()))
	for site in salvage_sites:
		var name:=str(site.title," #",site.id)
		for section in site.stock.values():
			for good in section:
				var key:String="%s@%d"%[Factory.Inventory.good(good),Factory.Inventory.grade(good)]
				if not salvage.has(key): salvage[key]={}
				salvage[key][name]=salvage[key].get(name,0)+section[good]
	var start:Array=Catalog.document("starting_supplies").keys()
	start.append_array(Definitions.RESOURCE_TYPES.keys())
	start.append_array(["hides","water","forestry_waste","agricultural_waste","brick","concrete_block","iron","glass","fabric","steel","broken_tools"])
	var caches:Variant=Catalog.document("map_features").get("cache",[])
	for cache in (caches if caches is Array else [caches]):
		for entry in cache.get("contents",[]):
			var key:=str(entry.good,"@",int(entry.get("grade",1)))
			if not salvage.has(key): salvage[key]={}
			salvage[key]["Map cache"]=entry.qty
	var file:=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE)
	file.store_string(JSON.stringify({"sites":sites,"repairs":repairs,"salvage":salvage,"start":start,
		"orders":Definitions.RECIPES,"grades":Definitions.GOOD_GRADES,"goods":Definitions.GOODS}))
	file.close()
	quit()
