extends SceneTree
## Every connection declares its physical height, and that height matches the model's Port_*
## marker, so two-way pieces such as pipes and cables can only join at real openings.
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func model_for(kind:String) -> Node3D:
	for factory in ["res://scripts/power_factory.gd","res://scripts/steel_factory.gd","res://scripts/retort_factory.gd"]:
		var script=load(factory)
		if kind in script.SUPPORTED: return script.create(kind)
	# Modules installed by asset-promote --new are routed by their catalog entry (scripts/module_routes.gd).
	var routed:String=preload("res://scripts/module_routes.gd").factory(kind)
	if routed in ["power","retort","workshop"]: return load("res://scripts/"+routed+"_factory.gd").create(kind)
	if kind in Definitions.INDUSTRIAL_FARMS:
		var farm:=Node3D.new()
		preload("res://scripts/industrial_farm_view.gd").build(farm,{"kind":kind,"current_recipe":Definitions.recipe_for(kind).id})
		return farm
	if kind in Definitions.WELLHEADS or kind in Definitions.PROCESS_EQUIPMENT or kind in Definitions.WATER_TREATMENT or kind in Definitions.WASTE_TREATMENT:
		var craft:=Node3D.new()
		preload("res://scripts/craft_works_view.gd").build(craft,{"kind":kind,"id":0})
		return craft
	if kind=="pump": return preload("res://scripts/pump_factory.gd").create()
	if kind in Definitions.GARDENS or kind in Definitions.WATER_PIPES:
		var model:=Node3D.new()
		var garden=preload("res://scripts/garden_view.gd")
		if kind in Definitions.GARDENS:
			garden.new().build(model,{"kind":kind,"id":0})
		else:
			garden.pipe(model,kind)
		return model
	if kind=="boiler": return load("res://scripts/boiler_factory.gd").create()
	if kind=="digsite": return load("res://scripts/digsite_factory.gd").create()
	return null
func marker_height(anchor:Node3D,root:Node3D) -> float:
	var t:=anchor.transform; var parent:=anchor.get_parent()
	while parent!=null and parent!=root:
		if parent is Node3D: t=(parent as Node3D).transform*t
		parent=parent.get_parent()
	return t.origin.y
func _init() -> void:
	for kind in Definitions.BUILDING_TYPES:
		var ports:Array=preload("res://scripts/asset_contract.gd").ports(Definitions.BUILDING_TYPES[kind])
		if ports.is_empty(): continue
		var model:=model_for(kind)
		expect(model!=null,"Connectable building has a detailed model "+kind)
		for port in ports:
			expect(float(port.height)>=0.0,"Port declares a height %s.%s"%[kind,port.id])
			if model==null: continue
			var anchor=model.find_child("Port_"+str(port.id),true,false)
			expect(anchor!=null,"Port marker exists %s.%s"%[kind,port.id])
			if anchor!=null: expect(absf(marker_height(anchor,model)-float(port.height))<.005,"Catalog height matches marker %s.%s"%[kind,port.id])
		if model!=null: model.free()
	print("PORT_HEIGHTS_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
