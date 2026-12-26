extends SceneTree
## Molten Metal Channels: laid like a conveyor, and an outlet and inlet joined by one work as if they touched.
const Route=preload("res://scripts/conveyor_route.gd")
const Channel=preload("res://scripts/molten_channel.gd")
const Modules=preload("res://scripts/industrial_modules.gd")
const Menu=preload("res://scripts/build_catalog.gd")
const Factory=preload("res://scripts/workshop_factory.gd")
const G1:="molten_channel_g1"
const AT:=Vector2i(60,112) # Clear, level ground for two chambers side by side.
const OUT:=AT+Vector2i(4,20) # just south of the chamber's molten outlet
const Line=preload("res://tests/steel_line.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func run() -> void:
	for part in [rules,models,steel,splitting,short_gap,clicks]:
		var began:=Time.get_ticks_msec(); await part.call(); print("TIME ",part.get_method()," ",Time.get_ticks_msec()-began," ms")
	print("MOLTEN_CHANNEL_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)

func rules() -> void:
	for good in ["molten_steel","molten_glass","molten_hematite"]: expect(Definitions.can_transport(good,Channel.METHOD),"Carries "+good)
	for good in ["hot_water","water","steam","steel","hot_cast_steel","diesel"]: expect(not Definitions.can_transport(good,Channel.METHOD),"Does not carry "+good)
	var menu:Array=Menu.grouped_buildings().transport
	expect(G1 in menu and G1+"_splitter" in menu and G1+"_corner" not in menu and G1+"_half" not in menu,"Straight and splitter are picked; bends come from the route")
	expect(Definitions.BUILDING_TYPES.keys().filter(func(k): return Channel.is_channel(k)).size()==4,"One grade only")
	for turn in 4:
		var b:=BuildingData.new(); b.kind=G1+"_splitter"; b.tile=Vector2i(5,5); b.quarter_turns=turn
		expect(Channel.openings(b).size()==3 and Channel.openings(b).all(func(o): return Channel.mouth(b,o)==b.tile),"Three ways out, turn %d"%turn)
		b.kind=G1+"_corner"; var bend:=Channel.openings(b)
		expect(bend.size()==2 and Route.corner_turn(-bend[0],bend[1])==turn,"The route and the channel agree on a bend, turn %d"%turn)

func models() -> void:
	for piece in ["","_half","_corner","_splitter"]:
		var model:Node3D=Factory.create(G1+piece); expect(model!=null,"Model "+piece)
		if model==null: continue
		var size:=Vector2(1,2 if piece=="" else 1)
		for level in ["near","medium","far"]:
			var body:MeshInstance3D=model.find_child("channel_"+level,true,false); var metal:MeshInstance3D=model.find_child("metal_"+level,true,false)
			expect(body!=null and metal!=null,"Trough and metal "+piece+level)
			var box:AABB=body.get_aabb(); var hot:AABB=metal.get_aabb()
			expect(box.position.x>=-1.001 and box.end.x<=1.001 and box.position.z>=-size.y-.001 and box.end.z<=size.y+.001 and box.position.y>-.001,"Stays on its tiles "+piece)
			expect(absf(box.position.z+size.y)<.002,"Meets the tile edge "+piece)
			expect(absf(hot.end.y-.8)<.001,"The metal stands at port height "+piece)
			if piece in ["","_half"]: expect(rim(body)<=1.03 and rim(body)>=.99,"One metre wide: %.3f"%rim(body))
		model.free()
func rim(body:MeshInstance3D) -> float:
	var lo:=9.; var hi:=-9.
	for i in body.mesh.get_surface_count():
		for v in body.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]: if v.y>.5: lo=minf(lo,v.x); hi=maxf(hi,v.x)
	return hi-lo

## The steel line of steel_integration_test.gd, with its moulds wherever they are asked for.
func works(moulds:Array) -> Dictionary:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	var n:Dictionary={"w":w,"mould":[],"cooling":[]}
	for part in [["process_chamber",Vector2i.ZERO],["heat_source",Vector2i(3,-10),3],["carbon_feeder",Vector2i(10,-6),3],["rudimentary_ventilation",Vector2i(20,0),2]]:
		n[part[0]]=w.place_building(part[0],AT+part[1],part[2] if part.size()>2 else 0,true); expect(n[part[0]]!=null,"Fixture "+part[0])
	n.furnace=Line.iron(w,AT,240.)
	for tile in moulds:
		n.mould.append(w.place_building("casting_mould",tile,1,true)) # Turned once: its inlet faces the chamber to the north.
		n.cooling.append(w.place_building("cooling",tile+Vector2i(-11,0),1,true))
		expect(n.mould[-1]!=null and n.cooling[-1]!=null,"Fixture mould at %s"%tile)
		expect(Line.coolant(w,tile-Vector2i(-10,20))!=null,"Fixture tank at %s"%tile)
	return n
func staff(n:Dictionary) -> void:
	var w:WorldState=n.w
	for b in [n.process_chamber,n.heat_source,n.carbon_feeder,n.rudimentary_ventilation]+n.mould+n.cooling:
		if b.kind=="rudimentary_ventilation": b.inventory_buffers.engine=1; continue # No electricity here.
		var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.position=Definitions.tile_center(Vector2i(65,55)); w.settlers.append(s)
		expect(w.assign(s,"Work",b.id),"Assign "+b.kind); s.path.clear(); s.position=Definitions.tile_center(s.work_tile)
	w.stock.coal=40; w.stock.charcoal=40; w.set_recipe(n.carbon_feeder,"carbon_charcoal")
func lay(w:WorldState,from:Vector2i,to:Vector2i) -> Array:
	var plan:=w.conveyor_plan(G1,[from],to); var ids:=w.build_conveyor(G1,plan.points,true)
	expect(not ids.is_empty(),"Channel from %s to %s: %s"%[from,to,Route.error(w,G1,plan.points,true)])
	return ids

func steel() -> void:
	var n:=works([AT+Vector2i(-2,27)]); var w:WorldState=n.w; var mould=n.mould[0]
	w.industry.rebuild(w); expect(w.industry.connected(w,n.process_chamber,"molten")==null,"Apart, they do not connect")
	staff(n); w.industry.tick(w); expect("Casting Mould" in n.process_chamber.status,"The chamber asks for a mould: "+n.process_chamber.status)
	var ids:=lay(w,OUT,AT+Vector2i(12,26)); w.industry.rebuild(w)
	var kinds:=ids.map(func(id): return w.get_building(id).kind)
	expect(kinds.count(G1+"_corner")==2,"It leaves the outlet squarely, bends twice and enters the mould squarely: %s"%[kinds])
	expect(w.industry.connected(w,n.process_chamber,"molten","casting_mould")==mould and w.industry.connected(w,mould,"molten","process_chamber")==n.process_chamber,"The channel joins them both ways")
	expect(Modules.port_matches(w,n.process_chamber).has("molten") and Modules.port_matches(w,mould).has("molten"),"Both ports show as matched")
	var middle=w.get_building(ids[ids.size()/2]); middle.under_construction=true
	expect(w.industry.connected(w,n.process_chamber,"molten")==null,"An unfinished piece carries nothing"); middle.under_construction=false
	var carried:=false; var flowed:=false
	for i in 2600:
		if carried and n.cooling[0].batches>0: break
		w.industry.tick(w)
		if not carried and middle.stats.get("flow","")=="molten_steel": carried=true; flowed="Molten Steel" in middle.status or "Steel" in middle.status
	expect(n.process_chamber.batches>0 and mould.batches>0 and n.cooling[0].batches>0,"Steel is made, cast and cooled through the channel: %d %d %d"%[n.process_chamber.batches,mould.batches,n.cooling[0].batches])
	expect(carried and flowed,"Its pieces say what they carry: "+middle.status)
	expect(int(n.process_chamber.stats.connections.get("molten",-1))==mould.id,"The chamber's panel names the mould")
	expect(w.remove_building(middle) if w.has_method("remove_building") else true,"Take a piece away")
	# Either way round, the same channel.
	var back:=works([AT+Vector2i(-2,27)]); lay(back.w,AT+Vector2i(12,26),OUT); back.w.industry.rebuild(back.w)
	expect(back.w.industry.connected(back.w,back.process_chamber,"molten")==back.mould[0],"Drawn from the mould to the chamber it works the same")
	# A belt does not dock with a molten port, nor a channel with a belt or a water pipe.
	expect(Route.joins(w.buildings,"flat_conveyor_g1_single",OUT,OUT).arriving==Vector2i.ZERO,"A belt ignores the outlet")
	var belt:=BuildingData.new(); belt.id=9001; belt.kind="flat_conveyor_g1_single"; belt.tile=Vector2i(60,60)
	expect(Route.joins([belt],G1,Vector2i(60,62),Vector2i(60,62)).arriving==Vector2i.ZERO,"A channel ignores a belt")
	for kind in ["water_pipe","hot_water_pipe","boiler","pump"]:
		var pipe:=BuildingData.new(); pipe.kind=kind; pipe.tile=Vector2i(60,60)
		expect(not Modules.ports(pipe).any(func(p): return Channel.takes(p)),"A channel ignores "+kind)

func splitting() -> void:
	var n:=works([AT+Vector2i(-10,27),AT+Vector2i(21,27)]); var w:WorldState=n.w
	var tee=w.place_building(G1+"_splitter",AT+Vector2i(4,23),0,true); expect(tee!=null,"A splitter below the outlet")
	lay(w,OUT,AT+Vector2i(4,22)); lay(w,AT+Vector2i(4,24),AT+Vector2i(4,26)); lay(w,AT+Vector2i(5,23),AT+Vector2i(35,26))
	w.industry.rebuild(w)
	expect(w.industry.reached(w,n.process_chamber,"molten","casting_mould").size()==2,"One chamber reaches both moulds")
	for mould in n.mould: expect(w.industry.connected(w,mould,"molten")==n.process_chamber,"And each mould reaches the chamber")
	staff(n)
	n.mould[0].mode="paused"
	for i in 2600: if n.cooling[1].batches==0: w.industry.tick(w)
	expect(n.mould[1].batches>0 and n.cooling[1].batches>0,"With one mould paused the other casts: %d"%n.mould[1].batches)
	n.mould[0].mode="production"; n.mould[1].mode="paused"
	for i in 2600: if n.mould[0].batches==0: w.industry.tick(w)
	expect(n.mould[0].batches>0,"And the other way about: %d"%n.mould[0].batches)
	n.mould[1].mode="production"
	# Two sources of one metal share a channel; two metals never do.
	var other=w.place_building("process_chamber",AT+Vector2i(35,0),0,true); expect(other!=null,"A second chamber")
	if other!=null:
		var cross=w.place_building(G1+"_splitter",AT+Vector2i(39,23),0,true); lay(w,AT+Vector2i(39,20),AT+Vector2i(39,22))
		expect(w.industry.reached(w,n.process_chamber,"molten").size()==2,"Apart, it changes nothing")
		w.industry.rebuild(w); expect(w.industry.connected(w,other,"molten")==null and cross!=null,"The second chamber reaches no mould")
		var a:=Channel.survey(w.buildings,everything(w)); expect(a.pieces[tee.id]=={"sources":1,"inlets":2},"One source, two moulds")
		tee.stats.flow=""
		var joined:=works([AT+Vector2i(-2,27)]); var v:WorldState=joined.w; v.place_building("process_chamber",AT+Vector2i(30,0),0,true)
		var merge=v.place_building(G1+"_splitter",AT+Vector2i(12,23),2,true); lay(v,OUT,AT+Vector2i(11,23)); lay(v,AT+Vector2i(12,24),AT+Vector2i(12,26))
		v.industry.rebuild(v); expect(v.industry.reached(v,joined.process_chamber,"molten").size()==1,"One chamber into the splitter's side")
		lay(v,AT+Vector2i(34,20),AT+Vector2i(12,22)); v.industry.rebuild(v); v.industry.tick(v)
		expect(v.industry.reached(v,joined.process_chamber,"molten").size()==1 and v.industry.reached(v,joined.mould[0],"molten","process_chamber").size()==2,"Two chambers pour into one mould: "+merge.status)
		var ports:=everything(v)
		for p in ports: if p.site_id==joined.process_chamber.id and p.id=="molten": p.transport="molten_iron"
		var mixed:=Channel.survey(v.buildings,ports)
		expect(mixed.pieces[merge.id].has("mixed") and not mixed.ends.get(joined.process_chamber.id,{}).has("molten"),"Iron and steel never mix")
		v.industry.channels=mixed; Channel.tick(v,v.industry); expect("Two metals" in merge.status,"And it says so: "+merge.status)
func everything(w:WorldState) -> Array:
	var all:Array=[]
	for b in w.buildings: for p in Modules.ports(b): p.site_id=b.id; all.append(p)
	return all

func short_gap() -> void:
	var n:=works([AT+Vector2i(-10,21)]); var w:WorldState=n.w
	var pieces:=w.conveyor_pieces(G1,[OUT]); expect(pieces.size()==1 and pieces[0].kind==G1+"_half","A gap of one tile takes one short section: %s"%[pieces])
	expect(w.build_conveyor(G1,[OUT],true).size()==1,"It can be built"); w.industry.rebuild(w)
	expect(w.industry.connected(w,n.process_chamber,"molten")==n.mould[0],"And it joins them")
	expect(w.conveyor_pieces(G1,[Vector2i(60,60)]).is_empty(),"In the open one click is an ordinary section")

func clicks() -> void:
	var app=load("res://scenes/main.tscn").instantiate(); root.add_child(app); app.speed=0
	var w:WorldState=app.simulation._world; w.research.cheat_unlock_all=true
	for s in w.settlers: s.position=Definitions.tile_center(w.depot)
	for r in w.resources: if Rect2i(20,20,80,60).has_point(r.cell): r.quantity=0
	for good in ["iron","brick","clay"]: w.stock[good]=5000.
	var at:=Vector2i(-1,-1)
	for y in range(20,60,3):
		for x in range(20,90,3):
			if at.x<0 and w.placement_error("process_chamber",Vector2i(x,y),0,-1,true).is_empty() and range(0,16,4).all(func(i): return range(20,28,4).all(func(j): return w.placement_error(G1,Vector2i(x+i,y+j),0,-1,true).is_empty())): at=Vector2i(x,y)
	expect(at.x>=0,"Open ground")
	w.place_building("process_chamber",at,0,true)
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); for i in 3: await process_frame
	app._set_build_panel(true); app._begin_build(G1); expect(app.routing(),"Channels are laid as routes")
	var start:=at+Vector2i(4,20); app._click_route(start); app._update_route_preview(start+Vector2i(7,4))
	expect(app.route_plan.error.is_empty() and app.route_plan.pieces.any(func(p): return p.kind==G1+"_corner"),"It bends by itself: "+app.route_plan.error)
	expect(app.route_plan.points[1].x==start.x,"It leaves the outlet straight on")
	expect(app.view.preview.find_children("metal_*","MeshInstance3D",true,false).all(func(m): return not m.visible),"The ghost is empty")
	app._click_route(start+Vector2i(7,4)); var count:int=app.state.buildings.size(); app._click_route(start+Vector2i(7,4))
	expect(app.state.buildings.size()>count+3 and app.build_kind.is_empty(),"The last click builds it")
	var one:BuildingData=null
	for b in w.buildings: if b.kind==G1: one=b; b.under_construction=false
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
	var node:Node3D=app.view.building_nodes[one.id]
	var metal:Array=node.find_children("metal_*","MeshInstance3D",true,false)
	expect(metal.size()==3 and metal.all(func(m): return not m.visible and m.get_active_material(0) is ShaderMaterial),"Empty until something flows")
	Channel.fill(node,true); expect(metal.all(func(m): return m.visible),"Then the metal shows")
