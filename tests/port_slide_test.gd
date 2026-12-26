extends SceneTree
## Ports that move to a shared edge, and modules that pass a good on (scripts/port_slide.gd).
const Slide=preload("res://scripts/port_slide.gd")
const AT:=Vector2i(50,104)
var checks:=0; var failures:=0
func expect(ok:bool,text:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(text)
func near(a:float,b:float) -> bool: return absf(a-b)<.01
func fresh() -> WorldState:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true; w.stock.clear(); return w
func put(w:WorldState,kind:String,at:Vector2i,turn:=0) -> BuildingData:
	var b=w.place_building(kind,at,turn,true); expect(b!=null,"Placed %s at %s: %s"%[kind,at,w.placement_error(kind,at,turn,-1,true)]); return b
func run(w:WorldState,hours:float) -> void:
	for i in roundi(hours*3600./Definitions.TICK): w.elapsed+=Definitions.TICK; w.industry.tick(w)
func _init() -> void:
	# A Coolant Tank anywhere along any side of the Cooling Station, whichever way it is turned, feeds it.
	var moved:=0
	for turn in 4:
		for side in 4:
			var w:=fresh(); var a:=put(w,"cooling",AT); var size:=a.footprint(); var probe:=BuildingData.new(); probe.kind="coolant_tank_g1"; probe.quarter_turns=turn; var own:=probe.footprint()
			var at:Vector2i=AT+[Vector2i(size.x,1),Vector2i(-own.x,2),Vector2i(3,size.y),Vector2i(1,-own.y)][side]
			if w.placement_error("coolant_tank_g1",at,turn,-1,true)!="": continue
			var tank:=put(w,"coolant_tank_g1",at,turn); tank.inventory_buffers.water=100.; w.industry.rebuild(w)
			expect(w.industry.connected(w,a,"coolant_in")==tank and w.industry.connected(w,tank,"coolant_out")==a,"Tank on side %d, turned %d, feeds the station"%[side,turn])
			expect(w.Industry.port_matches(w,a).has("coolant_in"),"The panel says so")
			for joint in w.industry.moved_ports:
				moved+=1; var r:=Rect2i(AT,size); var one:Vector2i=joint.cell; var two:Vector2i=one+joint.way
				if joint.from!=a.id: var t:=one; one=two; two=t
				expect(r.has_point(one) and Rect2i(tank.tile,tank.footprint()).has_point(two),"The port is on the edge they share: %s"%[joint])
				expect(joint.height<=1.3 and joint["in"]=="coolant_in","And it is the coolant that moved: %s"%[joint])
			expect(w.industry.moved_ports.size()<=1,"One joint for one good: %s"%[w.industry.moved_ports])
	expect(moved>=8,"%d layouts needed the port to move"%moved)
	# A corner is not an edge, and neither is a gap.
	for offset in [Vector2i(7,11),Vector2i(8,0)]:
		var w:=fresh(); var a:=put(w,"cooling",AT); put(w,"coolant_tank_g1",AT+offset,3); w.industry.rebuild(w); expect(w.industry.connected(w,a,"coolant_in")==null,"No shared edge, no joint: %s"%offset)
	# Two stations against each other: the first passes coolant on. The tank touches only the first.
	var w:=fresh(); var one:=put(w,"cooling",AT); var two:=put(w,"cooling",AT+Vector2i(7,0)); var tank:=put(w,"coolant_tank_g1",AT+Vector2i(-6,4)); tank.inventory_buffers.water=100.; w.industry.rebuild(w)
	expect(preload("res://scripts/coolant.gd").source(w,one)==tank and preload("res://scripts/coolant.gd").source(w,two)==tank,"Coolant passes through a station to the next")
	# Heat passes through a Process Chamber to the one behind it, only while the first stands.
	w=fresh(); one=put(w,"process_chamber",Vector2i(50,120)); two=put(w,"process_chamber",Vector2i(70,120)); var heat:=put(w,"heat_source",Vector2i(43,122),1); w.industry.rebuild(w)
	expect(w.industry.connected(w,one,"heat")==heat and w.industry.connected(w,two,"heat")==heat,"Heat goes through one chamber to the next: %s"%[w.industry.moved_ports])
	expect(w.industry.reached(w,heat,"heat_w").size()==2,"One source, two chambers")
	one.hp=0; expect(w.industry.connected(w,two,"heat")==null,"A ruined chamber passes nothing on")
	# Finished steel: a Palletised Storage against any side of the Cooling Station takes it without a belt.
	w=fresh(); one=put(w,"cooling",AT); var store:=put(w,"pallet_store_g1",AT+Vector2i(7,2)); w.industry.rebuild(w)
	expect(w.industry.goods.lines.size()==1 and w.industry.goods.lines[0].to==store.id,"The steel outlet moves to the store: %s"%[w.industry.moved_ports])
	one.inventory_buffers.steel=50.; run(w,1.); expect(near(w.stock.get("steel",0.),30.),"30 an hour: %s"%w.stock.get("steel",0.))
	# Coal through one Heat Source to another.
	w=fresh(); store=put(w,"loose_store_g1",Vector2i(50,120)); one=put(w,"heat_source",Vector2i(55,120)); two=put(w,"heat_source",Vector2i(65,120)); w.industry.rebuild(w)
	expect(w.industry.goods.lines.any(func(l): return l.from==store.id and l.to==one.id) and w.industry.goods.lines.any(func(l): return l.from==store.id and l.to==two.id and l.get("through",[])==[one.id]),"A coal store feeds one Heat Source through another: %s"%[w.industry.goods.lines])
	# A store piped to a tank also fills the tank behind it.
	w=fresh(); one=put(w,"coolant_tank_g3",AT+Vector2i(10,2),3); store=put(w,"liquid_storage_g4",AT+Vector2i(10,-4),3); for i in 2: put(w,"water_pipe",AT+Vector2i(11,i),1)
	two=put(w,"coolant_tank_g1",AT+Vector2i(10+one.footprint().x,2)); store.inventory_buffers.water=100.; w.industry.dirty=true; w.industry.tick(w)
	expect(near(one.inventory_buffers.get("water",0.),.5) and near(two.inventory_buffers.get("water",0.),.5),"Water passes through one tank to the next: %s, %s"%[one.inventory_buffers,two.inventory_buffers])
	# Machinery stays where it is: hot castings, shafts and cables never move.
	for transport in ["hot_cast_steel","mechanical","electricity"]: expect(not Slide.moves({"transport":transport,"kind":"in"}),transport+" stays put")
	# A port with a belt or a pipe on it stays too.
	w=fresh(); one=put(w,"cooling",AT); put(w,"flat_conveyor_g1_single",w.Industry.outlet(one,"steel")); put(w,"pallet_store_g1",AT+Vector2i(7,2)); w.industry.rebuild(w)
	expect(w.industry.goods.lines.is_empty(),"A belt at the outlet keeps it in its place")
	# Every pair of kinds side by side: like joins like, once.
	var kinds:=Definitions.BUILDING_TYPES.keys().filter(func(k): var b:=BuildingData.new(); b.kind=k; return not Slide.sites([b]).is_empty())
	var formed:=0
	for a_kind in kinds:
		var a:=BuildingData.new(); a.id=1; a.kind=a_kind; a.tile=AT
		for b_kind in kinds:
			var b:=BuildingData.new(); b.id=2; b.kind=b_kind; b.quarter_turns=(a_kind.length()+b_kind.length())%4; b.tile=AT+Vector2i(a.footprint().x,0)
			var made:=Slide.joints([a,b]); formed+=made.size(); var used:={}
			for joint in made:
				var ends:=[[joint.from,joint.out],[joint.to,joint["in"]]]
				if ends.any(func(e): return used.has(e)): expect(false,"%s and %s use a port twice"%[a_kind,b_kind])
				for e in ends: used[e]=true
			if made.size()!=Slide.joints([b,a]).size(): expect(false,"The same whichever is built first: %s, %s"%[a_kind,b_kind])
	expect(formed>200,"%d joints over %d kinds"%[formed,kinds.size()])
	for transport in ["liquid","palletized"]:
		var node:=Slide.draw({"transport":transport,"cell":AT,"way":Vector2i(1,0),"height":.65},0.); expect(node!=null and not (node.find_children("*","MeshInstance3D",true,false)+([node] if node is MeshInstance3D else [])).is_empty(),"The fitting is drawn"); node.free()
	print("PORT_SLIDE_TEST: %d checks, %d failures · %d joints, %d kinds"%[checks,failures,formed,kinds.size()]); quit(1 if failures else 0)
