extends SceneTree
## Owner, 26 December 2026: heat passes to a neighbour through a covered brick channel that forms by itself and leads to its heat inlet.
## Vinegar is its own good, and acid has three grades.
const Heat:=preload("res://scripts/furnace_heat.gd")
const Channel:=preload("res://scripts/heat_channel.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func make(id:int,kind:String,tile:Vector2i,turn:=0) -> BuildingData:
	var b:=BuildingData.new(); b.id=id; b.kind=kind; b.tile=tile; b.quarter_turns=turn; b.under_construction=false; return b
func _init() -> void:
	learn_all(); every_neighbour(); inlets(); rules(); drawn(); acid()
	print("HEAT_CHANNEL_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
## A plain body a metre inside its plot stands in for each model; the real ones are learnt from the view.
func learn_all() -> void:
	for kind in ["kiln","basic_oven","kitchen","boiler"]:
		var visual:=Node3D.new(); var mesh:=MeshInstance3D.new(); var box:=BoxMesh.new(); var size:Vector2i=Definitions.BUILDINGS[kind].size
		box.size=Vector3(size.x*2.-2.,3.,size.y*2.-2.); mesh.mesh=box; mesh.position.y=1.5; visual.add_child(mesh); Channel.learn(kind,visual); visual.free()
## Wherever an oven touches a kiln there is one channel, across their shared edge, from wall to wall.
func every_neighbour() -> void:
	var kiln:=make(1,"kiln",Vector2i(60,60)); var seen:=0
	for turn in 4:
		for x in range(56,60+kiln.footprint().x+1):
			for y in range(56,60+kiln.footprint().y+1):
				var oven:=make(2,"basic_oven",Vector2i(x,y),turn)
				if Rect2i(oven.tile,oven.footprint()).intersects(Rect2i(kiln.tile,kiln.footprint())): continue
				var made:=Channel.routes([kiln,oven])
				if not Heat.touching(oven,kiln): expect(made.is_empty(),"No channel without touching: %s"%oven.tile); continue
				seen+=1; expect(made.size()==1,"One channel at %s, turned %d: %s"%[oven.tile,turn,made])
				if made.size()!=1: continue
				var r:Dictionary=made[0]
				expect(r.from==2 and r.to==1 and Rect2i(oven.tile,oven.footprint()).has_point(r.cell) and Rect2i(kiln.tile,kiln.footprint()).has_point(r.cell+r.way),"From the oven across the edge to the kiln: %s"%r)
				expect(is_equal_approx(r.back,1.12) and is_equal_approx(r.on,1.12) and r.sunk==[false,false],"It meets both walls: %s"%r)
	expect(seen>20,"Placements tried: %d"%seen)
## Every module with a heat inlet gets the channel at that inlet when a heat maker lies along that side.
func inlets() -> void:
	var tried:=0
	for kind in Definitions.BUILDING_TYPES:
		var ports:=DataSchema.array(Definitions.BUILDING_TYPES[kind].get("ports")).filter(func(p): return p.get("transport_class")=="heat" and p.kind=="in")
		if ports.is_empty() or not Definitions.BUILDINGS.has(kind): continue
		for turn in 4:
			var b:=make(1,kind,Vector2i(60,60),turn)
			for port in Channel._ports(b).filter(func(p): return p.kind=="in"):
				var oven:=make(2,"basic_oven",Vector2i.ZERO); var size:=oven.footprint(); var beyond:Vector2i=port.cell+port.direction
				oven.tile=beyond-Vector2i(size.x-1 if port.direction.x<0 else 0,size.y-1 if port.direction.y<0 else 0)
				var made:=Channel.routes([b,oven]); tried+=1
				expect(made.size()==1 and made[0].cell+made[0].way==port.cell and made[0].size==Channel.PORT and not made[0].sunk[1],"%s turned %d: at its inlet: %s"%[kind,turn,made])
	expect(tried>=20,"Inlets tried: %d"%tried)
func rules() -> void:
	var kiln:=make(1,"kiln",Vector2i(60,60)); var oven:=make(2,"basic_oven",Vector2i(60+kiln.footprint().x,60)); var tent:=make(3,"tent",Vector2i(60,60+kiln.footprint().y))
	expect(Channel.routes([kiln,oven,tent]).size()==1,"A tent takes no heat")
	oven.under_construction=true; expect(Channel.routes([kiln,oven]).is_empty(),"Not while one is being built"); oven.under_construction=false
	var second:=make(4,"basic_oven",Vector2i(60-oven.footprint().x,60)); expect(Channel.routes([kiln,oven,second]).size()==2,"One from each oven")
	expect(Channel.routes([kiln,oven,second],4).size()==1 and Channel.routes([kiln,oven,second],1).size()==2 and Channel.routes([kiln,oven],9).is_empty(),"While placing, only its own")
	var pair:=make(5,"basic_oven",Vector2i(80,60)); expect(Channel.routes([pair,make(6,"basic_oven",Vector2i(80+pair.footprint().x,60))]).is_empty(),"An oven does not heat an oven")
func drawn() -> void:
	var kiln:=make(1,"kiln",Vector2i(60,60)); var oven:=make(2,"basic_oven",Vector2i(60+kiln.footprint().x,60)); var r:Dictionary=Channel.routes([kiln,oven])[0]
	var node:=Channel.draw(r,2.,1.5); var ends:Array=[0,0]
	for part in ["Brick","Cap","Iron","Ember"]: expect(node.has_node(part),"It has "+part)
	var box:AABB=node.get_node("Brick").mesh.get_aabb(); ends=[box.position.z,box.end.z]
	expect(is_equal_approx(ends[0],-r.back) and is_equal_approx(ends[1],r.on) and box.position.y+node.position.y<1.5,"Wall to wall, and down to the lower of the two sites: %s"%box)
	expect((node.transform.basis*Vector3.BACK).distance_to(Vector3(r.way.x,0,r.way.y))<.001,"It points at the taker")
	expect(node.get_node("Cap").mesh.get_aabb().end.y>box.end.y,"It is covered")
	oven.status="Idle"; Channel.warm(node,oven); expect(not node.get_node("Ember").visible,"Dark while cold")
	oven.inventory_buffers["heat"]=1.; Channel.warm(node,oven); expect(node.get_node("Ember").visible,"It glows with heat waiting")
	oven.inventory_buffers["heat"]=0.; Channel.warm(node,oven); expect(not node.get_node("Ember").visible,"Dark once that is gone")
	node.free()
func acid() -> void:
	var grades:Array=Definitions._grades().filter(func(g): return g.good_id=="acid")
	expect(grades.map(func(g): return g.name)==["Sulfuric","Hydrochloric","Hydrofluoric"],"Three acids: %s"%[grades])
	var made:={}
	for id in Definitions.RECIPES:
		var recipe:Dictionary=Definitions.RECIPES[id]
		for entry in DataSchema.array(recipe.get("produces")):
			if entry.good!="acid": continue
			made[int(entry.get("grade",1))]=true
			expect(not recipe.consumes.any(func(t): return t.good=="vinegar"),"Vinegar makes no acid: "+id)
		for entry in DataSchema.array(recipe.get("consumes")): expect(entry.good!="acid" or maxi(int(entry.get("min_grade",1)),int(entry.get("max_grade",1)))<=3,"No fourth grade: "+id)
	expect(made.keys().size()==3 and made.has(1) and made.has(2) and made.has(3),"All three can be made: %s"%[made.keys()])
	# Copper G3 belongs to Tech Level 2, so its acid does too.
	var early:=Definitions.BUILDING_TYPES.values().filter(func(b): return int(b.get("tech_level",9))<=2 and DataSchema.array(b.get("allowed_recipes")).any(func(id): return Definitions.RECIPES.has(id) and DataSchema.array(Definitions.RECIPES[id].get("produces")).any(func(t): return t.good=="acid")))
	expect(early.map(func(b): return b.id)==["process_column_g1"],"Sulfuric acid at Tech Level 2: %s"%[early.map(func(b): return b.id)])
