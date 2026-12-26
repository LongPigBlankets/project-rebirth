extends SceneTree
## The four Cutters as installed: they fill their plots, their ports are where goods leave, nothing moves off the plot, and they saw
## 12, 24, 36 and 48 Sawn Lumber an hour. The first one makes plain wooden goods only.
const Factory:=preload("res://scripts/power_factory.gd")
const Routes:=preload("res://scripts/module_routes.gd")
const Contract:=preload("res://scripts/asset_contract.gd")
const Lines:=preload("res://scripts/process_lines.gd")
const SAW:="order_sawn_lumber_1_24b04843bd00"
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func bounds(node:Node3D,root_node:Node3D,level:="_near") -> AABB:
	var out:=AABB(); var first:=true
	for m in ([node] if node is MeshInstance3D else [])+node.find_children("*"+level,"MeshInstance3D",true,false):
		if not visible_in(m,root_node): continue
		var to:=Transform3D.IDENTITY; var n:Node=m
		while n!=root_node: to=n.transform*to; n=n.get_parent()
		var box:AABB=to*m.get_aabb(); out=box if first else out.merge(box); first=false
	return out
func visible_in(node:Node,root_node:Node) -> bool:
	while node!=root_node:
		if not node.visible: return false
		node=node.get_parent()
	return true
func models() -> void:
	for kind in Definitions.CUTTERS:
		var row:=Routes.row(kind); var model:=Factory.create(kind); expect(model!=null and model.has_method("run"),kind+" moves")
		if model==null: continue
		for level in ["_near","_medium","_far"]:
			var box:=bounds(model,model,level); expect(box.size.x>15.7 and box.size.z>9.7 and box.end.y<=row.hit_height+.01 and box.end.y>row.hit_height-.8,"%s%s fills its plot, %.1f m tall"%[kind,level,box.end.y])
		for port in row.ports:
			var mark:=model.find_child("Port_"+port.id,true,false) as Node3D
			expect(mark!=null and mark.position.distance_to(Contract.position(port,row.footprint))<.01,kind+" "+port.id)
		var start:Vector3=model.node("Log" if model.parts.has("Log") else "Carriage").position; var far:=0.
		for i in 160:
			model.run(.25,true); var box:=bounds(model,model); far=maxf(far,model.node("Log" if model.parts.has("Log") else "Carriage").position.x-start.x)
			expect(box.position.x>=-8.02 and box.end.x<=8.02 and box.position.z>=-5.02 and box.end.z<=5.02 and box.end.y<=row.hit_height+.01,"%s stays on its plot at %.2f: %s"%[kind,i*.25,box])
		expect(far>7.,"%s: the log goes through, %.1f m"%[kind,far])
		var held:float=model.clock
		for i in 20: model.run(.25,false)
		var stopped:float=model.clock; model.run(1.,false)
		expect(stopped<held+2.5 and model.clock==stopped and model.speed==0.,kind+" comes to rest")
func pace() -> void:
	for i in 4:
		var kind:String=Definitions.CUTTERS[i]; var types:Dictionary=Definitions.BUILDING_TYPES[kind]; var w:=WorldState.new(false); w.research.cheat_unlock_all=true
		var b:=BuildingData.new(); b.kind=kind; b.id=1; w.buildings.append(b)
		expect(SAW in types.allowed_recipes and w.set_recipe(b,SAW),kind+" saws logs")
		var recipe:Dictionary=Definitions.RECIPES[SAW]; var hourly:float=Lines.rate(w,b,recipe.production)*3600./recipe.duration*recipe.produces[0].qty
		expect(hourly==12.*(i+1),"%s saws %s an hour"%[kind,hourly]); expect(types.tech_level==[1,3,4,5][i],kind+" Tech Level")
	for id in Definitions.BUILDING_TYPES.cutter_g1.allowed_recipes:
		var recipe:Dictionary=Definitions.RECIPES[id]
		expect(recipe.produces[0].grade==1 and recipe.consumes.all(func(c): return c.good in ["wood","sawn_lumber","forestry_waste"]),"The first Cutter takes wood only: "+id)
	for kind in Definitions.BUILDING_TYPES:
		if kind.begins_with("paper_"): expect(SAW not in Definitions.BUILDING_TYPES[kind].allowed_recipes,kind+" no longer saws logs")
	expect(SAW in Definitions.BUILDING_TYPES.workshop.allowed_recipes and SAW in Definitions.BUILDING_TYPES.workshop.half_speed,"A Workshop saws at half speed")
func _init() -> void:
	models(); pace()
	print("CUTTER_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
