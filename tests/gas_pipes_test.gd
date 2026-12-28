extends SceneTree
## Gas Pipes: laid like a conveyor, and an outlet and an inlet joined by one work as if the two modules touched.
const Route=preload("res://scripts/conveyor_route.gd")
const Gas=preload("res://scripts/gas_pipes.gd")
const Channel=preload("res://scripts/molten_channel.gd")
const Modules=preload("res://scripts/industrial_modules.gd")
const Orders=preload("res://scripts/production_orders.gd")
const Menu=preload("res://scripts/build_catalog.gd")
const G:="gas_pipe"
const AT:=Vector2i(60,112) # Clear, level ground.
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	create_timer(100).timeout.connect(func(): push_error("Out of time"); quit(1))
	run.call_deferred()
func run() -> void:
	var only:=OS.get_cmdline_user_args() # Names of parts, to run just those.
	for part in [rules,models,fumes,handed_on,tee,fuel,lines,panel,clicks]:
		if not only.is_empty() and part.get_method() not in only: continue
		var began:=Time.get_ticks_msec(); await part.call(); print("TIME ",part.get_method()," ",Time.get_ticks_msec()-began," ms")
	print("GAS_PIPES_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
func world() -> WorldState:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true; return w
func put(w:WorldState,kind:String,tile:Vector2i,turn:=0) -> BuildingData:
	var b:=w.place_building(kind,tile,turn,true); expect(b!=null,"Room for %s at %s: %s"%[kind,tile,w.placement_error(kind,tile,turn,-1,true)]); return b
func lay(w:WorldState,from:Vector2i,to:Vector2i) -> Array:
	var plan:=w.conveyor_plan(G,[from],to); var ids:=w.build_conveyor(G,plan.points,true)
	expect(not ids.is_empty(),"Pipe from %s to %s: %s"%[from,to,Route.error(w,G,plan.points,true)]); w.industry.rebuild(w); return ids
func outlet(b,transport:="exhaust") -> Vector2i:
	for p in Modules.ports(b):
		if p.transport==transport and p.kind=="out": return p.cell+p.direction
	return b.tile

func rules() -> void:
	var menu:Array=Menu.grouped_buildings().transport
	expect(G in menu and G+"_splitter" in menu and G+"_corner" not in menu and G+"_half" not in menu,"The pipe and the tee are picked; bends come from the route")
	expect(Route.supports(G) and Route.noun(G)=="pipe" and not Route.supports(G+"_splitter"),"Laid from anchor to anchor")
	expect(not Channel.is_channel(G) and not Gas.is_pipe("water_pipe"),"Neither a channel nor a Water Pipe")
	for turn in 4:
		var b:=BuildingData.new(); b.kind=G+"_corner"; b.tile=Vector2i(5,5); b.quarter_turns=turn; var bend:=Channel.openings(b)
		expect(bend.size()==2 and Route.corner_turn(-bend[0],bend[1])==turn,"The route and the pipe agree on a bend, turn %d"%turn)
	var gas:={"transport":"gas","carries":["coal_gas"],"height":.45}; var other:={"transport":"gas","carries":["oxygen"],"height":.45}
	expect(not Gas.same(gas,other) and Gas.same(gas,gas) and Gas.same(gas,{"transport":"gas","height":.45}) and not Gas.same(gas,{"transport":"gas","height":1.05}),"One gas to a pipe")
	expect(not Gas.same(gas,{"transport":"exhaust","height":3.2}),"Fumes never go to something that burns gas")

func models() -> void:
	for piece in ["","_half","_corner","_splitter"]:
		var model:Node3D=preload("res://scripts/workshop_factory.gd").create(G+piece); expect(model!=null,"Model "+piece)
		if model==null: continue
		var long:=2. if piece=="" else 1.
		for level in ["near","medium","far"]:
			var pipe:MeshInstance3D=model.find_child("pipe_"+level,true,false); expect(pipe!=null,"Mesh "+piece+level)
			var box:=pipe.get_aabb()
			expect(absf(box.position.z+long)<.002 and box.end.z<=long+.002 and box.position.x>-1.002 and box.end.x<1.002 and box.position.y>-.002 and box.end.y<.8,"On its tiles and near the ground %s%s: %s"%[piece,level,box])
		model.free()

## A furnace whose fumes go by pipe, round two bends, to a chimney that touches nothing.
func fumes() -> void:
	var w:=world(); var furnace:=put(w,"furnace",AT); var chimney:=put(w,"exhaust_chimneys",AT+Vector2i(14,-4))
	w.industry.rebuild(w); expect(Modules.Exhaust.stack(w,furnace,w.industry)==null,"Apart, the fumes escape")
	var start:=outlet(furnace); var goal:=chimney.tile+Vector2i(-1,1) # Its west side, where it has no port of its own.
	var ids:=lay(w,start,goal); var kinds:=ids.map(func(id): return w.get_building(id).kind)
	expect(kinds.any(func(k): return k==G+"_corner"),"It leaves the outlet squarely and bends by itself: %s"%[kinds])
	expect(Modules.Exhaust.stack(w,furnace,w.industry)==chimney,"The pipe joins the furnace to the chimney, on a side without a port")
	expect(w.industry.reached(w,chimney,"exhaust_in")==[furnace],"And the chimney to the furnace")
	expect(Modules.port_matches(w,furnace).has("exhaust"),"The outlet shows as joined")
	var middle=w.get_building(ids[ids.size()/2])
	w.industry.tick(w); expect(middle.status=="Connected · no fumes now",middle.status)
	middle.under_construction=true; expect(Modules.Exhaust.stack(w,furnace,w.industry)==null,"An unfinished pipe carries nothing"); middle.under_construction=false
	# Every joint is drawn: up to the outlet, and in through the wall.
	var docks:Array=Gas.survey(w.buildings).docks; expect(docks.size()==2,"Two ends")
	for dock in docks:
		var climb:=Gas.fitting(dock,0.); expect(not climb.is_empty(),"A fitting at each end")
		var top:=0.; for point in climb.points: top=maxf(top,point.y)
		expect(absf(top-(.45 if dock.get("wall",false) else 3.2))<.01,"It climbs only to the furnace's outlet: %.2f"%top)
	# Burning, it counts against what the chimney can take.
	var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.workplace_id=furnace.id; s.working=true; w.settlers.append(s)
	Modules.Exhaust.tick(w,w.industry); expect(is_equal_approx(chimney.stats.exhaust_received_per_hour,75.),"75 an hour arrive: %s"%chimney.stats.exhaust_received_per_hour)
	expect(Gas.status(w,w.industry,middle)=="Carrying fumes · 75 an hour",Gas.status(w,w.industry,middle))
	# Drawn the other way it is the same pipe.
	var v:=world(); var f:=put(v,"furnace",AT); var c:=put(v,"exhaust_chimneys",AT+Vector2i(14,-4)); lay(v,goal,start)
	expect(Modules.Exhaust.stack(v,f,v.industry)==c,"Laid from the chimney to the furnace it works the same")
	# On every side, but not through the ash door.
	for turn in 4:
		c.quarter_turns=turn; var sides:=0
		for x in 5:
			for spot in [[Vector2i(x,0),Vector2i.UP],[Vector2i(x,4),Vector2i.DOWN],[Vector2i(0,x),Vector2i.LEFT],[Vector2i(4,x),Vector2i.RIGHT]]:
				if not Gas.wall(c,c.tile+spot[0],spot[1]).is_empty(): sides+=1
		expect(sides==19 and Gas.wall(c,c.tile+Modules.rotate(Vector2i(1,4),turn,Vector2i(5,5)),Modules.rotate(Vector2i.DOWN,turn)).is_empty(),"Everywhere but the ash door, turn %d: %d"%[turn,sides])
	c.quarter_turns=0
	# To the chimney's own inlet as well.
	var u:=world(); f=put(u,"furnace",AT); c=put(u,"exhaust_chimneys",AT+Vector2i(14,-9))
	var inlet:=Vector2i.ZERO
	for p in Modules.ports(c): if p.kind=="in": inlet=p.cell+p.direction
	lay(u,outlet(f),inlet); expect(Modules.Exhaust.stack(u,f,u.industry)==c and not Gas.survey(u.buildings).docks.any(func(d): return d.get("wall",false)),"Its own inlet comes first")

## A Heat Source that touches a furnace with a pipe hands it its fumes.
func handed_on() -> void:
	var w:=world(); var furnace:=put(w,"furnace",AT); var fire:=put(w,"heat_source",AT+Vector2i(10,0)); var chimney:=put(w,"exhaust_chimneys",AT+Vector2i(-14,-6))
	w.industry.rebuild(w); expect(Modules.Exhaust.stack(w,fire,w.industry)==null,"Nothing to take it")
	var ids:=lay(w,outlet(furnace),chimney.tile+Vector2i(5,2))
	expect(Modules.Exhaust.stack(w,fire,w.industry)==chimney and Modules.Exhaust.stack(w,furnace,w.industry)==chimney,"Both go by one pipe")
	expect(w.industry.flues.map(func(f): return [f.from,f.to])==[[fire.id,furnace.id]],"The Heat Source hands its own to the furnace: %s"%[w.industry.flues])
	expect(Gas._givers(w,w.industry,w.industry.gases.pieces[ids[0]].joined).size()==2,"And the pipe knows both")

func tee() -> void:
	var w:=world(); var one:=put(w,"furnace",AT); var two:=put(w,"furnace",AT+Vector2i(12,0)); var chimney:=put(w,"exhaust_chimneys",AT+Vector2i(6,-14))
	var middle:=AT+Vector2i(8,-3); put(w,G+"_splitter",middle,3) # Open west, east and north.
	var tee_b=w.buildings[-1]; expect(Channel.openings(tee_b).size()==3 and Vector2i(0,-1) in Channel.openings(tee_b),"It opens north: %s"%[Channel.openings(tee_b)])
	var left:=lay(w,outlet(one),middle+Vector2i(-1,0)); var right:=lay(w,outlet(two),middle+Vector2i(1,0)); lay(w,middle+Vector2i(0,-1),chimney.tile+Vector2i(2,5))
	expect(Modules.Exhaust.stack(w,one,w.industry)==chimney and Modules.Exhaust.stack(w,two,w.industry)==chimney,"A tee joins two furnaces to one chimney")
	expect(w.industry.gases.pieces[tee_b.id].sources==2 and not w.industry.gases.pieces[tee_b.id].mixed,"Fumes are one gas, whoever makes them")
	one.stats.exhaust_flow={"toxic":75.}
	expect(["75 an hour","no fumes","75 an hour"]==[Gas.status(w,w.industry,w.get_building(left[0])).right(10),"no fumes" if "no fumes" in Gas.status(w,w.industry,w.get_building(right[0])) else "",Gas.status(w,w.industry,tee_b).right(10)],"Each length says what goes through it, not what the whole line carries")

## Fuel gas: a retort at one end and a condenser at the other, and never the wrong thing.
func fuel() -> void:
	var w:=world(); var retort:=put(w,"retort",AT); var condenser:=put(w,"condenser",AT+Vector2i(14,0))
	var into:=Vector2i.ZERO
	for p in Modules.ports(condenser): if p.id=="gas_in": into=p.cell+p.direction
	w.industry.rebuild(w); expect(w.industry.connected(w,condenser,"gas_in")==null,"Apart, no gas")
	var ids:=lay(w,outlet(retort,"gas"),into)
	expect(w.industry.connected(w,condenser,"gas_in")==retort,"The pipe brings the retort's gas to the condenser")
	expect(Gas.survey(w.buildings).docks.all(func(d): return Gas.fitting(d,0.).is_empty()),"Gas ports stand as high as the pipe, so nothing climbs")
	w.industry.tick(w); expect(w.get_building(ids[0]).status=="Connected · carries gas, up to 6 an hour",w.get_building(ids[0]).status)
	# A gas line that ends at a chimney's wall gives it nothing.
	var v:=world(); retort=put(v,"retort",AT); var chimney:=put(v,"exhaust_chimneys",AT+Vector2i(14,0)); ids=lay(v,outlet(retort,"gas"),chimney.tile+Vector2i(-1,2))
	expect(v.industry.reached(v,chimney,"exhaust_in").is_empty() and v.industry.gases.pieces[ids[0]].joined.is_empty(),"Fuel gas does not go up the chimney")
	# And fumes that meet gas are told apart.
	var u:=world(); retort=put(u,"retort",AT); var furnace:=put(u,"furnace",AT+Vector2i(20,8)); ids=lay(u,outlet(retort,"gas"),outlet(furnace)); u.industry.tick(u)
	expect(u.get_building(ids[0]).status==Gas.MIXED,"Two gases in one pipe: "+u.get_building(ids[0]).status)

## A production line runs through a Gas Pipe as if its machines touched, at up to 6 of gas an hour a pipe.
const PHOSGENE:="order_phosgene_1_c364e48dd3d4" # Two of gas a batch, an hour a batch.
func crew(w:WorldState,b) -> SettlerData:
	var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.position=Definitions.tile_center(b.work_tiles()[0]); w.settlers.append(s)
	expect(w.assign(s,"Work",b.id),"Staff "+b.kind); s.position=Definitions.tile_center(s.work_tile); s.path.clear(); return s
## The quickest a hand can be: two and a half times the pace.
func expert(s:SettlerData) -> void: s.skills[Definitions.RECIPES[PHOSGENE].knowledge_domain]=5; s.health=10.
func reactor(w:WorldState,tile:Vector2i) -> BuildingData:
	var b:=put(w,"gas_reactor_g1",tile); expect(w.set_recipe(b,PHOSGENE),"Order phosgene"); return b
func into(b) -> Vector2i:
	for p in Modules.ports(b): if p.id=="gas_in": return p.cell+p.direction
	return b.tile
func supplies(w:WorldState) -> void:
	for good in ["carbon_monoxide","chlorine"]: w.stock[good]=500.
	w.production_state.electricity=500.
func gain(w:WorldState,b) -> float:
	supplies(w); var before:float=b.progress+3600.*b.batches; w.advance(Definitions.TICK); return (b.progress+3600.*b.batches-before)/Definitions.TICK
func lines() -> void:
	var w:=world(); var make:=reactor(w,AT); var wash:=put(w,"contactor_g2",AT+Vector2i(14,0)); var worker:=crew(w,make); supplies(w)
	expect(gain(w,make)==0. and make.status.begins_with("Connect "),"Apart, the line stands: "+make.status)
	var ids:=lay(w,outlet(make,"gas"),into(wash)); var pace:=gain(w,make)
	expect(pace>0. and "full" not in make.status,"By pipe it runs, %s: %s"%[pace,make.status])
	expect(wash.stats.get("process_owner")==make.id and wash.operation_working,"The contactor works with it")
	var says:String=w.get_building(ids[0]).status; expect(says=="Carrying gas for Phosgene · %.1f of 6 an hour"%(2.*pace),"The pipe says so: "+says)
	make.progress=3599.; w.advance(Definitions.TICK); expect(make.batches==1 and w.stock.get("phosgene",0.)>=1.,"And delivers: %s %s"%[make.batches,make.status])
	expert(worker); expect(is_equal_approx(gain(w,make),2.5) and "full" not in make.status,"The best crew sends 5 an hour, and one pipe holds that: "+make.status)
	w.get_building(ids[0]).under_construction=true; expect(gain(w,make)==0. and make.status.begins_with("Connect "),"An unfinished pipe carries nothing"); w.get_building(ids[0]).under_construction=false
	# Side by side the hop is a pipe too, as good as the lesser machine.
	var t:=world(); var near:=reactor(t,AT); put(t,"contactor_g2",AT+Vector2i(9,0)); crew(t,near); gain(t,near)
	var pipes:Array=Orders.Lines.reservation(t,near).pipes; expect(pipes.size()==1 and pipes[0][1]==6.,"Touching, 6 an hour as well: %s"%[pipes])
	t.industry.gas_used={}; t.industry.reservations=Orders.Lines.plan(t,t.prioritized_buildings()); expect(is_equal_approx(Orders.Lines.gas_share(t,near,Definitions.RECIPES[PHOSGENE],6.),.5) and Orders.Lines.gas_share(t,near,Definitions.RECIPES[PHOSGENE],1.)==0.,"Twelve asked for, six given, and then none is left")
	# Two lines share one trunk between two tees. The first in priority takes its gas first.
	var u:=world(); var one:=reactor(u,AT); var two:=reactor(u,AT+Vector2i(0,10)); var a:=put(u,"contactor_g2",AT+Vector2i(24,5)); var z:=put(u,"contactor_g2",AT+Vector2i(24,15))
	put(u,G+"_splitter",AT+Vector2i(12,6),1); put(u,G+"_splitter",AT+Vector2i(17,6),1)
	lay(u,outlet(one,"gas"),AT+Vector2i(11,6)); lay(u,outlet(two,"gas"),AT+Vector2i(12,7)); lay(u,AT+Vector2i(13,6),AT+Vector2i(16,6)); lay(u,AT+Vector2i(18,6),into(a)); lay(u,AT+Vector2i(17,7),into(z))
	var c1:=crew(u,one); var c2:=crew(u,two); supplies(u); u.advance(Definitions.TICK)
	expect(one.status.begins_with("Producing") and two.status.begins_with("Producing") and a.stats.process_owner!=z.stats.process_owner,"Two lines, one trunk, a contactor each: %s / %s"%[one.status,two.status])
	expert(c1); expert(c2); two.priority=one.priority-1; var lead:=two; var rest:=one; u.industry.dirty=true; u._lookup.sites_ready=false
	supplies(u); var before:=[lead.progress+3600.*lead.batches,rest.progress+3600.*rest.batches]; u.advance(Definitions.TICK)
	var got:Array=[lead.progress+3600.*lead.batches-before[0],rest.progress+3600.*rest.batches-before[1]].map(func(x): return x/Definitions.TICK)
	expect(is_equal_approx(got[0],2.5) and is_equal_approx(got[1],.5) and "Gas Pipe full, 20%" in rest.status,"Together still 6 an hour, the first served first: %s, %s / %s"%[got,lead.status,rest.status])
	# Another gas on the same trunk waits.
	expect(u.set_recipe(rest,"order_acid_2_b4b40ef60dfa"),"Order acid"); for good in ["hydrogen","water"]: u.stock[good]=500.
	supplies(u); u.advance(Definitions.TICK); expect(rest.status==Gas.MIXED and lead.status.begins_with("Producing"),"One gas to a pipe: %s / %s"%[rest.status,lead.status])

func panel() -> void:
	expect(Definitions.BUILDING_TYPES[G].construction_cost=={"piping":2} or int(Definitions.BUILDING_TYPES[G].construction_cost.piping)==2,"One Piping a tile")
	var w:=world(); var furnace:=put(w,"furnace",AT); furnace.stats.exhaust_destination=-1
	expect("Gas Pipe" in Modules.Exhaust.report(w,furnace),"The furnace says what to do: "+Modules.Exhaust.report(w,furnace))

## Pipes drawn straight into the scene, by what they are made of: a second node of one name gets another.
func fittings(parent:Node) -> int:
	return parent.get_children().filter(func(n): return n is MeshInstance3D and n.mesh is ArrayMesh and n.mesh.get_surface_count()==2 and n.visibility_range_end==160.).size()

## With the mouse, paid for, and without any research.
func clicks() -> void:
	var app=preload("res://tests/ready_town.gd").open(); root.add_child(app); app.speed=0
	var w:WorldState=app.simulation._world
	for s in w.settlers: s.position=Definitions.tile_center(w.depot)
	w.research.cheat_unlock_all=true; w.resources.clear(); var at:=AT
	expect(w.placement_error("furnace",at,0,-1,true).is_empty(),"Open ground: "+w.placement_error("furnace",at,0,-1,true))
	var furnace:=w.place_building("furnace",at,0,true); var chimney:=w.place_building("exhaust_chimneys",at+Vector2i(14,-4),0,true); expect(furnace!=null and chimney!=null,"Fixtures"); w.research.cheat_unlock_all=false
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); for i in 3: await process_frame
	app._set_build_panel(true); app._begin_build(G); expect(app.routing(),"Pipes are laid as routes")
	var start:=outlet(furnace); var goal:=chimney.tile+Vector2i(-1,2); w.stock.piping=0.; app.simulation.publish(); app._sync_snapshot()
	app._click_route(start); app._update_route_preview(goal); expect("Piping" in app.route_plan.error,"It asks for Piping: "+app.route_plan.error)
	w.stock.piping=100.; app.simulation.publish(); app._sync_snapshot(); app.route_plan={}; var began:=Time.get_ticks_msec(); app._update_route_preview(goal); print("PREVIEW ",Time.get_ticks_msec()-began," ms")
	expect(app.route_plan.error.is_empty() and fittings(app.view.preview)==2,"The preview shows how both ends join: "+app.route_plan.error)
	var tiles:=0
	for piece in app.route_plan.pieces: tiles+=Route.rect(piece).get_area()
	app._click_route(goal); app._click_route(goal)
	var laid:=w.buildings.filter(func(b): return Gas.is_pipe(b.kind))
	expect(not laid.is_empty() and app.build_kind.is_empty(),"The last click builds it"); expect(is_equal_approx(w.stock.piping,100.-tiles),"One Piping a tile: %s for %d"%[100.-w.stock.piping,tiles])
	for b in laid: b.under_construction=false
	w.industry.rebuild(w); expect(Modules.Exhaust.stack(w,furnace,w.industry)==chimney,"And it carries the fumes")
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
	expect(fittings(app.view.buildings_root)==2,"Both joints are drawn")
	app._select("building",laid[0].id); await process_frame
	app.queue_free()
