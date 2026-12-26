extends SceneTree
## Loose carbon on a conveyor: which way it runs, the climb into the hopper, and the chamber's two kinds of inlet.
const T:=preload("res://scripts/carbon_trough.gd")
const Channel:=preload("res://scripts/molten_channel.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func world() -> WorldState:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true; return w
func put(w:WorldState,kind:String,at:Vector2i,turn:=0):
	var b=w.place_building(kind,at,turn,true); expect(b!=null,"Placed "+kind+" "+w.placement_error(kind,at,turn,-1,true)); return b
## The highest point of a model's belt within 6 cm of a tile edge.
func top(node:Node3D,edge:Vector3) -> float:
	var high:=-1.
	for mesh in node.find_children("*","MeshInstance3D",true,false):
		if mesh.mesh==null or str(mesh.name).begins_with("boards_") or str(mesh.name).begins_with("bed_") or str(mesh.name).begins_with("fall_"): continue
		for i in mesh.mesh.get_surface_count():
			if not mesh.mesh.surface_get_material(i).resource_name.begins_with("Conveyor_") or "Orange" in mesh.mesh.surface_get_material(i).resource_name or "Guard" in mesh.mesh.surface_get_material(i).resource_name: continue
			for v in mesh.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]:
				if absf(v.dot(edge)-edge.length_squared())<.26*edge.length() and Vector3(v.x,0,v.z).cross(edge).length()<.45*edge.length(): high=maxf(high,v.y)
	return high
func _init() -> void:
	# A Carbon Source, a bend, a straight belt and a chamber. The conveyor runs either way round.
	for turned in [false,true]:
		var w:=world(); var chamber=put(w,"process_chamber",Vector2i(50,114)); var source=put(w,"carbon_feeder",Vector2i(62,105),3)
		var bend=put(w,"flat_conveyor_g1_single_corner",Vector2i(66,111),1)
		var run=null; var last=null
		for turn in 4: # Whichever quarter turn opens towards the source and the west.
			bend.quarter_turns=turn
			if Channel.openings(bend).has(Vector2i(0,-1)) and Channel.openings(bend).has(Vector2i(-1,0)): break
		run=put(w,"flat_conveyor_g1_single_half",Vector2i(65,111),3 if turned else 1)
		var second=put(w,"flat_conveyor_g1_single_corner",Vector2i(64,111),0)
		for turn in 4:
			second.quarter_turns=turn
			if Channel.openings(second).has(Vector2i(1,0)) and Channel.openings(second).has(Vector2i(0,1)): break
		last=put(w,"flat_conveyor_g1_single",Vector2i(64,112),2 if turned else 0)
		w.industry.dirty=true; w.industry.rebuild(w); source.inventory_buffers.carbon=5.
		expect(w.industry.reached(w,chamber,"carbon","carbon_feeder")==[source],"The conveyor joins them")
		Channel.tick(w,w.industry)
		expect(bend.stats.trough.has("source") and bend.stats.trough.has("belt") and run.stats.trough==["belt","belt"],"Each end knows what it meets: %s"%[bend.stats.trough])
		expect(last.stats.trough==(["belt","inlet"] if turned else ["inlet","belt"]),"The last belt meets the inlet: %s"%[last.stats.trough])
		expect(last.stats.flow=="carbon" and last.stats.trough_way[0]==(-1 if turned else 1),"Carbon runs towards the chamber: %s"%[last.stats.trough_way])
		expect(run.stats.trough_way[0]==(-1 if turned else 1),"And along the middle: %s"%[run.stats.trough_way])
		for b in [bend,second]:
			var ways:Array[Vector2i]=Channel.openings(b); var out:Vector2i=ways[1] if b.stats.trough_way[0]==1 else ways[0]
			expect(out==(Vector2i(-1,0) if b==bend else Vector2i(0,1)),"And round each bend")
		w.industry.tick(w); expect(not chamber.stats.feeds.touching,"A belt leaves the open hopper in use")
		w.buildings.erase(source); w.industry.dirty=true; w.industry.rebuild(w); Channel.tick(w,w.industry)
		expect(bend.stats.trough.has("") and bend.stats.flow=="","Without a source the end is closed and the belt empty")
	# A merge cannot climb into a hopper.
	var v:=world(); var target=put(v,"process_chamber",Vector2i(50,114)); var tee=put(v,"flat_conveyor_g1_single_merge",Vector2i(64,113))
	v.industry.dirty=true; v.industry.rebuild(v); Channel.tick(v,v.industry)
	expect(tee.status==Channel.BLUNT and not v.industry.connections(target).has("carbon"),"A merge does not feed an inlet: "+tee.status)
	# Touching, a source uses the closed pipe.
	v=world(); target=put(v,"process_chamber",Vector2i(50,114)); put(v,"carbon_feeder",Vector2i(60,108),3); v.industry.dirty=true; v.industry.tick(v)
	expect(target.stats.feeds.touching,"A Carbon Source at the inlet uses the pipe")
	var model=preload("res://scripts/steel_factory.gd").create("process_chamber")
	for touching in [false,true]:
		T.show_inlet(model,touching,true)
		expect(model.get_node("CarbonHopper").visible!=touching and model.find_child("CarbonPipe_near",true,false).visible==touching,"Hopper or pipe, never both")
	model.free()
	# Every shape and grade: level at the belt end, over the rim at the hopper, and flat again afterwards.
	for grade in [1,2,3,4]:
		for form in ["","_half","_corner"]:
			var kind:="flat_conveyor_g%d_single%s"%[grade,form]; var outs:Array=T.OUT[T.shape(kind)]; var half:=T.reach(kind)
			for end in 2:
				var belt:=preload("res://scripts/conveyor_runs.gd").create(kind,""); var b:=BuildingData.new(); b.kind=kind
				var ends:=["belt","belt"]; ends[end]="inlet"; b.stats={"trough":ends,"trough_way":[1,0],"flow":"carbon"}
				var before:=top(belt,outs[end]*half); T.sync(belt,b); var high:=top(belt,outs[end]*half); var low:=top(belt,outs[1-end]*half)
				if form=="_corner": # Rollers on the lower grades, so the climb itself is checked, and that the model took it.
					expect(is_equal_approx(T.climb(outs[end]*half,"corner",half,end),1.) and is_zero_approx(T.climb(outs[1-end]*half,"corner",half,end)),kind+" climbs all the way round")
					expect(belt.find_children("*","MeshInstance3D",true,false).all(func(m): return m.has_meta("level_mesh")),kind+" is bent up whole")
					belt.free(); continue
				expect(absf(before-.8)<.02 and high>1.2 and high<1.32,"%s tips over the rim: %.2f to %.2f"%[kind,before,high])
				expect(low<.88,"%s stays level with the next belt: %.2f"%[kind,low])
				b.stats.trough=[]; T.sync(belt,b)
				expect(is_equal_approx(top(belt,outs[end]*half),before) and belt.get_node_or_null("CarbonTrough")==null,kind+" goes back to a plain belt")
				belt.free()
	print("CARBON_TROUGH_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
