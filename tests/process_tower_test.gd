extends SceneTree
## The four Process Towers as installed: a 40 x 40 m plot at every grade, the owner's heights, ports where goods pass, nothing that moves leaves the
## plot, the lift stops level with the walkways, and each grade still makes what the grade before it makes.
const Factory:=preload("res://scripts/power_factory.gd")
const Routes:=preload("res://scripts/module_routes.gd")
const Contract:=preload("res://scripts/asset_contract.gd")
const HEIGHTS:=[50.,60.,80.,80.]
const FANS:=[0,10,20,11]
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func bounds(root_node:Node3D,level:String) -> AABB:
	var out:=AABB(); var first:=true
	for m in root_node.find_children("*"+level,"MeshInstance3D",true,false):
		var to:=Transform3D.IDENTITY; var n:Node=m
		while n!=root_node: to=n.transform*to; n=n.get_parent()
		var box:AABB=to*m.mesh.get_aabb()
		if first: out=box; first=false
		else: out=out.merge(box)
	return out
func triangles(model:Node3D,level:String) -> int:
	var n:=0
	for m in model.find_children("*"+level,"MeshInstance3D",true,false):
		for s in m.mesh.get_surface_count(): n+=m.mesh.surface_get_array_index_len(s)/3
	return n
func models() -> void:
	for g in Definitions.PROCESS_TOWERS.size():
		var kind:String=Definitions.PROCESS_TOWERS[g]; var row:=Routes.row(kind); var model:=Factory.create(kind); expect(model!=null and model.has_method("run"),kind+" has a model")
		if model==null: continue
		expect(int(row.footprint[0])==20 and int(row.footprint[1])==20,kind+" stands on 40 x 40 m")
		for level in ["_near","_medium","_far"]:
			var box:=bounds(model,level); expect(box.size.x>39.5 and box.size.z>39.5 and box.position.x>=-20.01 and box.end.x<=20.01 and box.position.z>=-20.01 and box.end.z<=20.01,"%s%s fills its plot and stays on it: %s"%[kind,level,box])
			expect(absf(box.end.y-HEIGHTS[g])<.3 and box.end.y<=row.hit_height,"%s%s is %.1f m tall"%[kind,level,box.end.y])
		var count:=["_near","_medium","_far"].map(func(l): return triangles(model,l)); print(kind," triangles ",count)
		# Sixteen times the ground of a Machine Tool and five times the height, for three times the triangles.
		expect(count[0]<=270000 and count[1]<=90000 and count[2]<=30000 and count[0]>count[1] and count[1]>count[2],"%s has bounded levels of detail: %s"%[kind,count])
		for port in row.ports:
			var mark:=model.find_child("Port_"+port.id,true,false) as Node3D
			expect(mark!=null and mark.position.distance_to(Contract.position(port,row.footprint))<.001,kind+" "+port.id)
		expect(model.parts.keys().filter(func(id): return id.begins_with("Fan")).size()==FANS[g],kind+" has %d fans"%FANS[g])
		expect(model.parts.has("Lift")==(g>1) and model.parts.has("RobotA")==(g>2) and model.parts.has("RobotB")==(g>2),kind+" has a lift from grade 3 and robots at grade 4")
		if g==0: model.free(); continue
		var angle:float=model.node("Fan0").rotation.y; var seen:={}
		for i in 480:
			model.run(.5,true)
			if g>1: seen[snappedf(model.node("Lift").position.y,.01)]=true
			if i%40==0: var box:=bounds(model,"_near"); expect(box.position.x>=-20.01 and box.end.x<=20.01 and box.position.z>=-20.01 and box.end.z<=20.01 and box.end.y<=row.hit_height,"%s stays on its plot at %.0f s: %s"%[kind,i*.5,box])
		expect(model.node("Fan0").rotation.y!=angle,kind+" turns its fans")
		if g>1:
			for stop in model.STOPS: expect(seen.has(snappedf(stop,.01)),"%s: the lift comes to %.1f m"%[kind,stop])
		for i in 12: model.run(.5,false)
		var stopped:float=model.clock; model.run(1.,false)
		expect(model.clock==stopped and model.speed==0.,kind+" comes to rest")
		model.free()
	expect(not Definitions.BUILDING_TYPES.has("process_column_g5"),"There is no fifth Process Tower")
func work() -> void:
	var before:=[]
	for kind in Definitions.PROCESS_TOWERS:
		var types:Dictionary=Definitions.BUILDING_TYPES[kind]; var made:Array=types.allowed_recipes.filter(func(id): return id not in types.get("half_speed",[]))
		expect(types.grade==Definitions.PROCESS_TOWERS.find(kind)+1 and made.size()>0,kind+" has work to do")
		expect(before.all(func(id): return id in types.allowed_recipes),kind+" makes all that the grade before it makes")
		before=made
func _init() -> void:
	models(); work()
	print("PROCESS_TOWER_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
