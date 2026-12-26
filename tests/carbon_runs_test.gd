extends SceneTree
## Carbon openings that move to a shared edge, and the troughs laid to them (scripts/carbon_runs.gd, data/molten_ways.json).
const Runners=preload("res://scripts/molten_runners.gd")
const Runs=preload("res://scripts/carbon_runs.gd")
const Slide=preload("res://scripts/port_slide.gd")
const AT:=Vector2i(60,110)
var checks:=0; var failures:=0
func expect(ok:bool,text:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(text)
func made(id:int,kind:String,at:Vector2i,turn:=0) -> BuildingData:
	var b:=BuildingData.new(); b.id=id; b.kind=kind; b.tile=at; b.quarter_turns=turn; return b
func carbon(sites:Array) -> Array: return Slide.joints(sites).filter(func(j): return j.transport=="carbon")
func _init() -> void:
	for spec in [["process_chamber","carbon",40],["carbon_feeder","carbon",20],["injection_lance","carbon_in",15],["injection_lance","lance_out",1]]:
		var ways:=Runners.ways(spec[0],spec[1]); var half:=Vector2(Definitions.BUILDINGS[spec[0]].size); expect(ways.size()>=spec[2],"%s %s: %d places"%[spec[0],spec[1],ways.size()])
		expect(ways.filter(func(w): return w.has("home")).size()==1,"One of them is the port's set place")
		for way in ways:
			var line:=Runners.line(way); expect(Array(line).all(func(p): return absf(p.x)<=half.x+.01 and absf(p.y)<=half.y+.01),"Inside the plot"); expect(is_equal_approx(absf(line[0].x),half.x) or is_equal_approx(absf(line[0].y),half.y),"From the edge")
	# The Lance slides out through its sleeve, so the chamber's end comes to it, all along the free part of the north side.
	var found:=0
	for x in range(-5,20):
		var pair:=[made(1,"process_chamber",AT),made(2,"injection_lance",AT+Vector2i(x,-10))]; var joints:=carbon(pair)
		for j in joints:
			found+=1; expect(j.out=="lance_out" and j.closed and is_equal_approx(j.height,1.2),"Blown through a closed pipe"); expect(is_equal_approx(j.at.x,Definitions.tile_center(pair[1].tile).x),"The Lance's end stays put")
	expect(found>=8,"A Lance fits at %d places besides the set one"%found)
	expect(carbon([made(1,"process_chamber",AT),made(2,"injection_lance",AT+Vector2i(14,-10))]).is_empty(),"At the set place nothing has to move")
	expect(carbon([made(1,"process_chamber",AT),made(2,"injection_lance",AT+Vector2i(14,-10),2)]).is_empty(),"The wrong way round it reaches nothing")
	# A Carbon Source without a Lance, and one beside it a little off.
	var direct:=[made(1,"process_chamber",AT),made(2,"carbon_feeder",AT+Vector2i(15,-6),3)]; var one:=carbon(direct); expect(one.size()==1 and not one[0].closed,"Loose carbon in an open trough: %s"%[one])
	var beside:=[made(1,"injection_lance",AT),made(2,"carbon_feeder",AT+Vector2i(6,3))]; var two:=carbon(beside); expect(two.size()==1 and two[0]["in"]=="carbon_in" and not two[0].closed,"Source beside the Lance, 6 m off: %s"%[two])
	# With both at the chamber, the Lance has the inlet and the source feeds the Lance.
	var all:=[made(1,"process_chamber",AT),made(2,"injection_lance",AT+Vector2i(9,-10)),made(3,"carbon_feeder",AT+Vector2i(15,-10))]; var both:=carbon(all)
	expect(both.any(func(j): return j.from==2 and j.to==1) and not both.any(func(j): return j.from==3 and j.to==1),"The Lance comes first: %s"%[both])
	expect(carbon([made(1,"injection_lance",AT),made(2,"injection_lance",AT+Vector2i(0,10))]).is_empty(),"A Lance does not feed a Lance")
	# In the world they work as neighbours, and a belt at the inlet keeps it.
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	var chamber=w.place_building("process_chamber",AT,0,true); var lance=w.place_building("injection_lance",AT+Vector2i(9,-10),0,true); var source=w.place_building("carbon_feeder",AT+Vector2i(15,-12),0,true)
	expect(chamber!=null and lance!=null and source!=null,"They stand together"); w.industry.rebuild(w)
	expect(w.industry.connected(w,lance,"lance_out")==chamber and w.industry.connected(w,lance,"carbon_in")==source and w.industry.carbon_feed(w,chamber).by=="lance","Source, Lance, chamber: %s"%[w.industry.carbon_feed(w,chamber)])
	expect(w.industry.carbon_feed(w,chamber).sources==[source],"With carbon behind it")
	# What is drawn.
	var model:Node3D=preload("res://scripts/steel_factory.gd").create("process_chamber"); root.add_child(model)
	for case in [[one,direct,"bed"],[both,all,"pipe"]]:
		Runs.dress(model,case[1][0],case[0]); var laid:=model.get_node_or_null("MovedCarbon"); expect(laid!=null and laid.get_node_or_null(case[2])!=null,"Laid with a "+case[2]); if laid==null: continue
		for mesh in laid.get_children(): var box:AABB=mesh.get_aabb(); expect(box.position.y>.1 and box.end.y<1.6 and box.position.x>-20.1 and box.end.x<20.1 and box.position.z>-20.1 and mesh.material_override!=null,"%s stands on the plot: %s"%[mesh.name,box])
		preload("res://scripts/carbon_trough.gd").show_inlet(model,true,true); expect(not model.find_child("CarbonPipe_near",true,false).visible and not model.get_node("CarbonHopper").visible,"In place of the old pipe and hopper")
	Runs.dress(model,direct[0],one); Runs.run(model,true); expect(model.get_node("MovedCarbon/bed").material_override.get_shader_parameter("speed").x>0.,"The powder moves")
	Runs.dress(model,direct[0],[]); preload("res://scripts/carbon_trough.gd").show_inlet(model,true,false); expect(model.get_node_or_null("MovedCarbon")==null and model.find_child("CarbonPipe_near",true,false).visible,"And back again")
	model.free(); print("CARBON_RUNS_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
