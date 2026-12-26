extends SceneTree
## Liquid metal that moves to a shared edge at ground level (scripts/molten_runners.gd, data/molten_ways.json).
const Runners=preload("res://scripts/molten_runners.gd")
const Slide=preload("res://scripts/port_slide.gd")
const AT:=Vector2i(60,110)
var checks:=0; var failures:=0
func expect(ok:bool,text:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(text)
func made(id:int,kind:String,at:Vector2i,turn:=0) -> BuildingData:
	var b:=BuildingData.new(); b.id=id; b.kind=kind; b.tile=at; b.quarter_turns=turn; return b
func metal(sites:Array) -> Array: return Slide.joints(sites).filter(func(j): return j.transport in Slide.MOLTEN)
func ends(sites:Array,joint:Dictionary) -> void: ## Both runners come to the very same place on the shared edge.
	for side in [[joint.from,joint.out,joint.way],[joint.to,joint["in"],-joint.way]]:
		var b=sites.filter(func(q): return q.id==side[0])[0]
		expect(Runners.places(b,side[1]).has([Runners.spot(joint.at),side[2]]),"%s has a runner to %s"%[b.kind,joint.at])
		var r:=Rect2(Vector2(Definitions.tile_center(b.tile).x-1.,Definitions.tile_center(b.tile).z-1.),Vector2(b.footprint())*2.)
		expect(r.grow(.01).has_point(joint.at) and not r.grow(-.01).has_point(joint.at),"It is on the edge of %s"%b.kind)
func _init() -> void:
	# Every way stays on its plot, begins at the edge and ends at its machine.
	for spec in [["furnace","molten_iron",20],["process_chamber","molten_iron",100],["process_chamber","molten",150],["casting_mould","molten",15]]:
		var ways:=Runners.ways(spec[0],spec[1]); var half:=Vector2(Definitions.BUILDINGS[spec[0]].size); expect(ways.size()>=spec[2],"%s %s: %d places"%[spec[0],spec[1],ways.size()])
		expect(ways.filter(func(w): return w.has("home")).size()==1,"One of them is the port's set place")
		for way in ways:
			var line:=Runners.line(way); expect(Array(line).all(func(p): return absf(p.x)<=half.x+.01 and absf(p.y)<=half.y+.01),"Inside the plot"); expect(is_equal_approx(absf(line[0].x),half.x) or is_equal_approx(absf(line[0].y),half.y),"From the edge")
	# A furnace against any part of a chamber's west side pours into it, some way round.
	var found:=0
	for row in range(-11,20):
		var turns:=range(4).filter(func(turn):
			var pair:=[made(1,"process_chamber",AT),made(2,"furnace",AT+Vector2i(-10 if turn%2==0 else -12,row),turn)]; var joints:=metal(pair)
			for j in joints: ends(pair,j)
			return joints.size()==1 or w_fixed(pair))
		if not turns.is_empty(): found+=1
	expect(found==31,"All along the west side: %d of 31 rows"%found)
	# The same whichever way the pair is turned.
	for turn in 4:
		var offset:Vector2i=[Vector2i(-10,4),Vector2i(4,-10),Vector2i(20,4),Vector2i(4,20)][turn]
		var pair:=[made(1,"process_chamber",AT,turn),made(2,"furnace",AT+offset,turn)]; var joints:=metal(pair)
		expect(joints.size()==1,"Turned %d: %s"%[turn,joints]); for j in joints: ends(pair,j)
	# Two furnaces share the chamber's inlet, and its steel goes the other way to the casting wheel.
	var works:=[made(1,"process_chamber",AT),made(2,"furnace",AT+Vector2i(-10,-10)),made(3,"furnace",AT+Vector2i(-10,18)),made(4,"casting_mould",AT+Vector2i(20,0))]; var joints:=metal(works)
	expect(joints.size()==3 and joints.filter(func(j): return j.to==1).size()==2 and joints.any(func(j): return j.from==1 and j.to==4),"Two furnaces, one chamber, one wheel: %s"%[joints])
	for j in joints: ends(works,j); expect(is_equal_approx(j.height,.8),"At ground level")
	# Iron and steel never cross in one yard.
	for row in range(0,8):
		var yard:=[made(1,"process_chamber",AT),made(2,"furnace",AT+Vector2i(-10,18)),made(3,"casting_mould",AT+Vector2i(-10,-7+row),2)]
		var runs:={}
		for j in metal(yard):
			for port in [j.out,j["in"]]:
				if (j.from if port==j.out else j.to)==1: runs[port]=Runners.used(yard[0],port,[j],false)[0]
		if runs.size()==2: expect(not Runners.cross(runs.values()[0],runs.values()[1]),"The metals keep apart")
	# Steel does not take iron, and hot castings stay where they are.
	expect(metal([made(1,"furnace",AT),made(2,"casting_mould",AT+Vector2i(5,0))]).is_empty(),"No iron into the wheel for steel")
	expect(not Slide.moves({"transport":"hot_cast_steel","kind":"out","height":.8}) and Slide.moves({"transport":"molten_iron","kind":"out","height":.8}),"What moves")
	# In the world: they work as neighbours, and the chamber's air comes before a furnace's.
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	var chamber=w.place_building("process_chamber",AT,0,true); var one=w.place_building("furnace",AT+Vector2i(-10,-10),0,true); var two=w.place_building("furnace",AT+Vector2i(-10,18),0,true); var wheel=w.place_building("casting_mould",AT+Vector2i(20,0),0,true); var vent=w.place_building("rudimentary_ventilation",AT+Vector2i(-10,8),0,true)
	expect(chamber!=null and one!=null and two!=null and wheel!=null and vent!=null,"They stand together"); w.industry.rebuild(w)
	expect(w.industry.reached(w,chamber,"molten_iron","furnace").size()==2 and w.industry.reached(w,one,"molten_iron")==[chamber] and w.industry.reached(w,two,"molten_iron")==[chamber],"Both furnaces reach the chamber")
	expect(w.industry.connected(w,wheel,"molten")==chamber and w.industry.connected(w,chamber,"air")==vent,"The wheel and the Ventilation too"); expect(w.Industry.port_matches(w,chamber).has("molten"),"The panel says so")
	# A channel at the port keeps it in its place.
	w=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true; chamber=w.place_building("process_chamber",AT,0,true); one=w.place_building("furnace",AT+Vector2i(-12,0),1,true); w.place_building("molten_channel_g1_half",w.Industry.outlet(one,"molten_iron"),0,true); w.industry.rebuild(w)
	expect(w.industry.moved_ports.all(func(j): return j.transport!="molten_iron"),"A channel at the tap holds it")
	# The two furnaces of the plan mirror each other: the north one pours south-east, the south one north-east, and each keeps slag at the other tap.
	for f in [works[1],works[2]]:
		var tall:Node3D=preload("res://scripts/steel_factory.gd").create("furnace"); root.add_child(tall); Runners.dress(tall,f,joints,{}); var south:bool=f.id==2
		expect(tall.get_meta("tap")==(1. if south else -1.) and tall.find_child("Yard_slag_se",true,false).visible!=south and tall.find_child("Yard_slag_ne",true,false).visible==south,"Furnace %d uses its nearer tap"%f.id); tall.free()
	# What is drawn: the new runner in place of the old, and loose stock out of its way.
	var model:Node3D=preload("res://scripts/steel_factory.gd").create("process_chamber"); root.add_child(model); Runners.dress(model,works[0],joints,{})
	expect(not model.find_child("IronRunner",true,false).visible and not model.find_child("SteelRunner",true,false).visible and model.find_child("MovedRunners",true,false).get_child_count()>=8,"New runners replace the old")
	expect(not model.find_child("Yard_bricks_west",true,false).visible and model.find_child("Yard_heap",true,false).visible,"Only what is in the way steps aside")
	for mesh in model.find_child("MovedRunners",true,false).get_children():
		var box:AABB=mesh.get_aabb(); expect(box.position.y>=-.01 and box.end.y<2.3 and box.position.x>-20.6 and box.end.x<20.6 and mesh.material_override!=null,"%s lies on the ground: %s"%[mesh.name,box])
		if mesh.name=="runner_clay": # The bed of the trough faces up.
			var data:Array=mesh.mesh.surface_get_arrays(0); var up:=0; var down:=0
			for n in data[Mesh.ARRAY_NORMAL]:
				if n.y>.99: up+=1
				elif n.y<-.99: down+=1
			expect(up>0 and down==0,"Its bed faces up: %d, %d"%[up,down])
	Runners.dress(model,works[0],[],{}); expect(model.find_child("IronRunner",true,false).visible and model.find_child("Yard_bricks_west",true,false).visible and model.find_child("MovedRunners",true,false)==null,"And back again")
	model.free(); print("MOLTEN_RUNNERS_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
func w_fixed(pair:Array) -> bool:
	var Modules=load("res://scripts/industrial_modules.gd")
	return Modules.ports(pair[0]).any(func(p): return p.transport=="molten_iron" and Modules.ports(pair[1]).any(func(q): return Modules.ports_match(p,q)))
