extends SceneTree
## The five Machine Tools as installed: they fill their plots, their ports are where goods leave, nothing moves off the plot, and they saw
## 12, 24, 48, 96 and 192 Sawn Lumber an hour. The first one makes plain wooden goods only; the others also cut metal.
const Factory:=preload("res://scripts/power_factory.gd")
const Routes:=preload("res://scripts/module_routes.gd")
const Contract:=preload("res://scripts/asset_contract.gd")
const Lines:=preload("res://scripts/process_lines.gd")
const SAW:="order_sawn_lumber_1_24b04843bd00"
## The part that shows each one at work, and how far it must move or turn.
const WORKS:={"machine_tool_g1":["Carriage",7.],"machine_tool_g2":["Saddle",2.5],"machine_tool_g3":["Table",5.],"machine_tool_g4":["Turn",6.],"machine_tool_g5":["Log",7.]}
var outlines:={}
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
		# The outline itself, not its box: the box of a wheel grows as it turns.
		if not outlines.has(m.mesh): outlines[m.mesh]=m.mesh.create_convex_shape(true,false).points
		for p in to*outlines[m.mesh]:
			if first: out=AABB(p,Vector3.ZERO); first=false
			else: out=out.expand(p)
	return out
func visible_in(node:Node,root_node:Node) -> bool:
	while node!=root_node:
		if not node.visible: return false
		node=node.get_parent()
	return true
func models() -> void:
	for kind in Definitions.MACHINE_TOOLS:
		var row:=Routes.row(kind); var model:=Factory.create(kind); expect(model!=null and model.has_method("run"),kind+" moves")
		if model==null: continue
		for level in ["_near","_medium","_far"]:
			var box:=bounds(model,model,level); expect(box.size.x>15.7 and box.size.z>9.7 and box.end.y<=row.hit_height+.01 and box.end.y>row.hit_height-.8,"%s%s fills its plot, %.1f m tall"%[kind,level,box.end.y])
		for port in row.ports:
			var mark:=model.find_child("Port_"+port.id,true,false) as Node3D
			expect(mark!=null and mark.position.distance_to(Contract.position(port,row.footprint))<.01,kind+" "+port.id)
		var main:Array=WORKS[kind]; var part:Node3D=model.node(main[0]); var start:=part.position; var turned:=part.rotation; var far:=0.
		for i in 160:
			model.run(.25,true); var box:=bounds(model,model); far=maxf(far,maxf(absf(part.position.x-start.x),(part.rotation-turned).length()))
			expect(box.position.x>=-8.02 and box.end.x<=8.02 and box.position.z>=-5.02 and box.end.z<=5.02 and box.end.y<=row.hit_height+.01,"%s stays on its plot at %.2f: %s"%[kind,i*.25,box])
		expect(far>main[1],"%s: %s moves by %.1f"%[kind,main[0],far])
		if kind in ["machine_tool_g3","machine_tool_g4"]:
			# Wheels in mesh turn against each other, as fast as their teeth allow: the wheel that drives, the one it drives, and the teeth of both.
			for pair in ([["Gear0","Gear1",34,10,2],["Gear0","Gear2",14,19,2],["Gear3","Gear4",26,11,2],["Gear3","Gear5",26,10,2]] if kind=="machine_tool_g3" else [["Pump0","Pump1",24,11,0]]):
				var axis:int=pair[4]; var was:=[model.node(pair[0]).rotation[axis],model.node(pair[1]).rotation[axis]]; model.run(.1,true); var drives:float=angle_difference(was[0],model.node(pair[0]).rotation[axis]); var driven:float=angle_difference(was[1],model.node(pair[1]).rotation[axis])
				expect(absf(drives)>.01 and absf(drives*pair[2]+driven*pair[3])<.01,"%s and %s turn in mesh"%[pair[0],pair[1]])
		if kind=="machine_tool_g4":
			# The robot is with the arm while it grinds and at the closed body while it is up.
			model.pose(5.); var beside_arm:float=model.node("Tend").rotation.y; model.pose(18.); expect(is_zero_approx(beside_arm) and model.node("Tend").rotation.y<-1.5,"The robot fetches another head while the arm is up")
		var held:float=model.clock
		for i in 20: model.run(.25,false)
		var stopped:float=model.clock; model.run(1.,false)
		expect(stopped<held+2.5 and model.clock==stopped and model.speed==0.,kind+" comes to rest")
func pace() -> void:
	for i in 5:
		var kind:String=Definitions.MACHINE_TOOLS[i]; var types:Dictionary=Definitions.BUILDING_TYPES[kind]; var w:=WorldState.new(false); w.research.cheat_unlock_all=true
		var b:=BuildingData.new(); b.kind=kind; b.id=1; w.buildings.append(b)
		expect(SAW in types.allowed_recipes and w.set_recipe(b,SAW),kind+" saws logs")
		var recipe:Dictionary=Definitions.RECIPES[SAW]; var hourly:float=Lines.rate(w,b,recipe.production)*3600./recipe.duration*recipe.produces[0].qty
		expect(is_equal_approx(hourly,[12.,24.,48.,96.,192.][i]),"%s saws %s an hour"%[kind,hourly]); expect(types.tech_level==i+1 and types.grade==i+1,kind+" Tech Level")
	for id in Definitions.BUILDING_TYPES.machine_tool_g1.allowed_recipes:
		var recipe:Dictionary=Definitions.RECIPES[id]
		expect(recipe.produces[0].grade==1 and recipe.consumes.all(func(c): return c.good in ["wood","sawn_lumber","forestry_waste"]),"The first Machine Tool takes wood only: "+id)
	const TURN:="order_moving_parts_1_c2be39f89f2f"
	for kind in Definitions.MACHINE_TOOLS:
		var allowed:Array=Definitions.BUILDING_TYPES[kind].allowed_recipes; expect((TURN in allowed)==(kind!="machine_tool_g1"),kind+" turns metal only from grade 2")
		var at:int=Definitions.MACHINE_TOOLS.find(kind); if at>0: expect(Definitions.BUILDING_TYPES[Definitions.MACHINE_TOOLS[at-1]].allowed_recipes.filter(func(id): return id not in Definitions.BUILDING_TYPES[Definitions.MACHINE_TOOLS[at-1]].get("half_speed",[])).all(func(id): return id in allowed),kind+" does all its predecessor does")
	expect(not Definitions.BUILDING_TYPES.keys().any(func(k): return k.begins_with("cutter")),"No separate Cutter is left")
	expect(SAW not in Definitions.BUILDING_TYPES.machining_fabrication.allowed_recipes,"Machining and Fabrication saws no logs")
	for kind in Definitions.BUILDING_TYPES:
		if kind.begins_with("paper_"): expect(SAW not in Definitions.BUILDING_TYPES[kind].allowed_recipes,kind+" no longer saws logs")
	expect(SAW in Definitions.BUILDING_TYPES.workshop.allowed_recipes and SAW in Definitions.BUILDING_TYPES.workshop.half_speed,"A Workshop saws at half speed")
func _init() -> void:
	models(); pace()
	print("MACHINE_TOOL_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
