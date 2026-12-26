extends SceneTree
## Pipes that form by themselves between modules standing side by side (scripts/snap_pipes.gd).
const Snap=preload("res://scripts/snap_pipes.gd")
const AT:=Vector2i(50,104) # Clear, level ground.
var checks:=0; var failures:=0
func expect(ok:bool,text:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(text)
func fresh() -> WorldState:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	return w
func hand(w,b) -> void:
	var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; w.settlers.append(s); s.position=Definitions.tile_center(b.tile-Vector2i.ONE)
	expect(w.assign(s,"Work",b.id),"Assign"); s.path.clear(); s.position=Definitions.tile_center(s.work_tile)
## Two modules, the second at an offset from the first.
func pair(first:String,second:String,offset:Vector2i,turn:=0) -> Dictionary:
	var w:=fresh(); var a:=w.place_building(first,AT,0,true); var b:=w.place_building(second,AT+offset,turn,true)
	expect(a!=null and b!=null,"%s and %s fit at %s"%[first,second,offset])
	w.industry.rebuild(w)
	return {"w":w,"a":a,"b":b}
func ground(_b) -> float: return 0.
func _init() -> void:
	# A Coolant Tank slid along the Cooling Station's east wall. The aligned place is (7,0).
	for slide in range(-7,9):
		var t:=pair("cooling","coolant_tank_g1",Vector2i(7,slide),3)
		var joined:bool=t.w.industry.connected(t.w,t.a,"coolant_in")==t.b
		# Where both ports open onto the other module (both are 3 tiles down) a pipe joins them. Where one does not, it moves
		# to the shared edge (port_slide.gd), so the two join wherever they touch.
		var wanted:bool=3-slide>=0 and 3-slide<6 and slide+3>=0 and slide+3<11
		var touching:bool=slide>-6 and slide<11
		expect(joined==touching and t.w.industry.moved_ports.size()==int(touching and not wanted),"Slid to %d: %s, wanted %s, %s"%[slide,joined,touching,t.w.industry.moved_ports])
		expect(t.w.Industry.port_matches(t.w,t.a).has("coolant_in")==touching and t.w.Industry.port_matches(t.w,t.b).has("coolant_out")==touching,"The panel says the same from both sides, %d"%slide)
		var drawn:=Snap.routes(t.a,t.b,ground)
		expect(drawn.size()==(1 if wanted and slide!=0 else 0),"A pipe is drawn only where the ports do not meet, %d: %d"%[slide,drawn.size()])
		if drawn.size()==1:
			var points:PackedVector3Array=drawn[0].points
			expect(is_equal_approx(points[0].distance_to(points[-1]),2.*absf(slide)) and points.size()==2 and is_equal_approx(points[0].y,.65),"It runs along the wall at port height: %s"%points)
			var node:=Snap.draw(drawn[0]); expect(node.mesh.get_surface_count()==3 and node.mesh.surface_get_material(0)!=null,"Pipe, rings and stands"); node.free()
	# And it carries: the station cools with the tank one tile off.
	var t:=pair("cooling","coolant_tank_g1",Vector2i(7,1),3)
	t.b.inventory_buffers.water=100.; t.w.industry.tick(t.w)
	expect(preload("res://scripts/coolant.gd").source(t.w,t.a)==t.b,"The station draws from the tank")
	# Heat, air and exhaust.
	for case in [["process_chamber","heat_source",Vector2i(2,-10),"heat",3],["process_chamber","rudimentary_ventilation",Vector2i(20,1),"air",2],["rudimentary_ventilation","exhaust_tower",Vector2i(8,-3),"exhaust"]]:
		var c:=pair(case[0],case[1],case[2],case[4] if case.size()>4 else 0)
		expect(c.w.industry.connected(c.w,c.a,case[3])==c.b,"%s joins %s with its port a tile off"%[case[0],case[1]])
		expect(Snap.routes(c.a,c.b,ground).size()==1,"With one pipe")
	# Loose carbon has no pipe that bends along the wall: its port moves instead (port_slide.gd).
	var carbon:=pair("process_chamber","carbon_feeder",Vector2i(9,-6),3)
	expect(carbon.w.industry.connected(carbon.w,carbon.a,"carbon")==carbon.b and Snap.pairs(carbon.a,carbon.b).is_empty(),"Loose carbon goes by trough")
	expect(not Snap.same_good({"transport":"gas"},{"transport":"gas","carries":["oxygen"]}) and not Snap.same_good({"transport":"liquid","carries":["water"]},{"transport":"liquid","carries":["acid"]}) and Snap.same_good({"transport":"liquid","carries":["water","acid"]},{"transport":"liquid","carries":["acid"]}),"Different or unnamed gases and liquids never join")
	# Two modules with a gap between them.
	var apart:=pair("process_chamber","heat_source",Vector2i(2,-11),3); expect(apart.w.industry.connected(apart.w,apart.a,"heat")==null,"A gap joins nothing")
	# Every pair of modules in the catalogue, side by side: never two pipes on one port, never an unlike pair.
	var kinds:=Definitions.BUILDING_TYPES.keys().filter(func(k): return Definitions.BUILDING_TYPES[k].get("ports",[]).any(func(p): return p.transport_class in Snap.CLASSES))
	var formed:=0; var tall:=0; var dropped:=0
	for one in kinds:
		var a:=BuildingData.new(); a.id=1; a.kind=one; a.tile=AT
		for two in kinds:
			for turn in 4:
				var b:=BuildingData.new(); b.id=2; b.kind=two; b.quarter_turns=turn; b.tile=AT+Vector2i(a.footprint().x,0)
				var found:=Snap.pairs(a,b); formed+=found.size()
				for route in Snap.routes(a,b,ground):
					var ends:float=maxf(route.points[0].y,route.points[-1].y); var seam:float=a.world_position().x+a.footprint().x
					for point in route.points:
						if point.y>maxf(ends,Snap.TOP) or absf(point.x-seam)>1.01: expect(false,"%s and %s: the pipe leaves the wall between them, %s"%[one,two,route.points])
					if route.points.size()>2 and ends>Snap.LOW_PORT: tall+=1; dropped+=int(route.points[1].y<1.)
				var used:Dictionary={}
				for p in found:
					if used.has(["a",p[0].id]) or used.has(["b",p[1].id]) or p[0].transport!=p[1].transport or p[0].kind==p[1].kind and p[0].kind!="two_way": expect(false,"%s and %s: %s"%[one,two,p])
					used[["a",p[0].id]]=true; used[["b",p[1].id]]=true
				if found.size()!=Snap.pairs(b,a).size(): expect(false,"The same from either side: %s, %s"%[one,two])
	expect(formed>100,"%d pipes form over all pairs"%formed)
	expect(tall>0 and dropped>=tall*.8,"Of %d pipes from high ports, %d run within a metre of the ground"%[tall,dropped])
	print("%d kinds, %d pipes, %d from high ports, %d of them low"%[kinds.size(),formed,tall,dropped])
	print("SNAP_PIPES_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
