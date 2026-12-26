extends SceneTree
## Conveyors are laid from anchor to anchor: they reach every tile, bend only where they must, and go round things.
const Route=preload("res://scripts/conveyor_route.gd")
const Menu=preload("res://scripts/build_catalog.gd")
const G1:="flat_conveyor_g1_single"
const G2D:="flat_conveyor_g2_double"
const N:=Vector2i(0,-1)
const E:=Vector2i(1,0)
const S:=Vector2i(0,1)
const W:=Vector2i(-1,0)
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func run() -> void:
	finder()
	world_rules()
	await clicks()
	print("CONVEYOR_ROUTE_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
func nothing(_tile:Vector2i) -> bool: return false

## Walks the finished pieces from mouth to mouth: each must hand on to the next, and together they cover the way once.
func sound(kind:String,points:Array,arriving:=Vector2i.ZERO,leaving:=Vector2i.ZERO) -> bool:
	var wide:=Route.width(kind); var pieces:=Route.pieces(kind,points,arriving,leaving); var covered:Dictionary={}
	if pieces.is_empty(): return false
	var at:Vector2i=points[0]; var way:Vector2i=arriving if arriving!=Vector2i.ZERO else (points[1]-points[0]).sign()
	for piece in pieces:
		var r:=Route.rect(piece)
		for x in range(r.position.x,r.end.x):
			for y in range(r.position.y,r.end.y):
				if covered.has(Vector2i(x,y)): return false
				covered[Vector2i(x,y)]=true
		var mouths:Array=Route._mouths(Route.data(piece))
		# The piece must take goods travelling `way` through the edge that faces them.
		if not mouths.any(func(m): return m.takes and m.edge==-way): return false
		if at not in [r.position if way.x+way.y>0 else r.end-Vector2i.ONE*wide]: return false
		var out:Array=mouths.filter(func(m): return m.gives and m.edge!=-way)
		if out.size()!=1: return false
		way=out[0].edge
		at=Route._outside(r,way,wide)[0]
	return at==points[-1]+way*wide

func finder() -> void:
	for kind in [G1,G2D]:
		var wide:=Route.width(kind)
		var from:=Vector2i(50,50)
		for x in range(-9,10):
			for y in range(-9,10):
				if x==0 and y==0: continue
				var to:=from+Vector2i(x,y); var way:=Route.find(from,to,wide,nothing)
				if way.is_empty(): expect(false,"%s reaches %s"%[kind,to-from]); continue
				expect(way[0]==from and way[-1]==to and way.size()==(2 if x==0 or y==0 else 3),"%s goes to %s with as few bends as it can: %s"%[kind,to-from,way])
				expect(sound(kind,way),"%s to %s joins up end to end"%[kind,to-from])
		# The other way round, and the ways goods already travel at each end.
		expect(Route.find(from,from+Vector2i(8,5),wide,nothing)[1]==from+Vector2i(8,0),"The longer leg comes first")
		expect(Route.find(from,from+Vector2i(8,5),wide,nothing,Vector2i.ZERO,Vector2i.ZERO,true)[1]==from+Vector2i(0,5),"R takes the other way")
		expect(Route.find(from,from+Vector2i(8,5),wide,nothing,S)[1]==from+Vector2i(0,5),"A belt that arrives going south carries on south first")
		for a in [N,E,S,W]:
			for l in [N,E,S,W]:
				for to in [from+Vector2i(7,6),from+Vector2i(-6,7),from+Vector2i(0,9),from+Vector2i(-8,0)]:
					var way:=Route.find(from,to,wide,nothing,a,l)
					expect(not way.is_empty() and sound(kind,way,a,l),"%s from %s to %s leaving %s: %s"%[kind,a,to-from,l,way])
		# A wall with one gap, and a wall with none.
		var wall:=func(tile:Vector2i) -> bool: return tile.x==55 and tile.y>42 and tile.y<62
		var round_it:=Route.find(from,Vector2i(60,50),wide,wall)
		expect(not round_it.is_empty() and sound(kind,round_it) and Route._open(round_it,wide,wall),"%s goes round a wall: %s"%[kind,round_it])
		var closed:=func(tile:Vector2i) -> bool: return tile.x==55
		var began:=Time.get_ticks_msec()
		expect(Route.find(from,Vector2i(60,50),wide,closed).is_empty(),"There is no way through a closed wall")
		expect(Time.get_ticks_msec()-began<400,"It gives up quickly (%d ms)"%(Time.get_ticks_msec()-began))
	expect(Route.pieces(G2D,[Vector2i(0,0),Vector2i(5,0),Vector2i(5,1),Vector2i(9,1)]).is_empty(),"A double belt has no room to bend twice in one tile")
	expect(Route.pieces(G1,[Vector2i(0,0),Vector2i(5,0),Vector2i(2,0)]).is_empty(),"A belt does not double back")

## Level empty ground, the nearest to the camp there is.
func open_ground(w:WorldState,size:Vector2i) -> Vector2i:
	for ring in range(0,120,3):
		for y in range(-ring,ring+1,3):
			for x in range(-ring,ring+1,3):
				var area:=Rect2i(w.depot+Vector2i(x,y),size)
				if maxi(absi(x),absi(y))==ring and w.navigation.region.grow(-3).encloses(area) and clear(w,area): return area.position
	return Vector2i(-1,-1)
func clear(w:WorldState,area:Rect2i) -> bool:
	for r in w.resources: if int(r.quantity)>0 and area.has_point(r.cell): return false
	for b in w.buildings: if area.intersects(Rect2i(b.tile,b.footprint()).grow(2)): return false
	for x in range(area.position.x,area.end.x):
		for y in range(area.position.y,area.end.y):
			if not w.walkable(Vector2i(x,y)) or w.terrain_heights.has(Vector2i(x,y)): return false
	for x in range(area.position.x,area.end.x,2):
		for y in range(area.position.y,area.end.y,2):
			if not w.placement_error(G1,Vector2i(x,y),0,-1,true).is_empty(): return false
	return true

func world_rules() -> void:
	var w:=WorldState.new(); w.create_map(); w.research.cheat_unlock_all=true
	for s in w.settlers: s.position=Definitions.tile_center(w.depot)
	# Felled, so that there is somewhere to lay a belt.
	for r in w.resources: r.quantity=0
	var at:=open_ground(w,Vector2i(22,18)); expect(at.x>=0,"Open ground for the test"); print("GROUND ",at," ",Time.get_ticks_msec()); at+=Vector2i(3,3)
	var count:=w.buildings.size()
	var plan:=w.conveyor_plan(G1,[at],at+Vector2i(7,4))
	expect("materials" in plan.error,"The whole route is paid for: "+plan.error)
	expect(w.build_conveyor(G1,plan.points).is_empty() and w.buildings.size()==count,"Without the materials nothing is built")
	var bill:=Route.cost(w.conveyor_pieces(G1,plan.points))
	for good in bill: w.stock[good]=bill[good]
	plan=w.conveyor_plan(G1,[at],at+Vector2i(7,4)); expect(plan.error.is_empty(),"Exactly enough is enough: "+plan.error)
	var ids:=w.build_conveyor(G1,plan.points)
	expect(ids.size()==w.conveyor_pieces(G1,plan.points).size() or ids.size()>4,"Every section stands")
	expect(bill.keys().all(func(good): return w.stock[good]==0),"The stores paid for each of them once")
	expect(ids.all(func(id): return w.get_building(id).under_construction),"They still have to be built")
	expect(w.get_building(ids[0]).tile==at,"It starts at the anchor")
	var levels:Dictionary={}
	for id in ids: levels[w.Elevation.level(w.terrain_heights,w.get_building(id).tile)]=true
	expect(levels.size()==1,"The whole belt lies on one level")
	# Carrying on from its end: straight on needs no bend, and turning off starts with one.
	var end:=at+Vector2i(7,4)+S
	expect(Route.joins(w.buildings,G1,end,Vector2i.ZERO).arriving==S,"The next tile knows which way goods arrive")
	var on:=w.conveyor_plan(G1,[end],end+Vector2i(5,0)); var laid:=w.conveyor_pieces(G1,on.points)
	expect(laid[0].kind==G1+"_corner" and laid[0].tile==end,"A belt that turns off an existing one begins with a bend")
	# Ending beside a merge's table feeds it squarely.
	var merge:=w.place_building(G1+"_merge",at+Vector2i(14,9),0,true); expect(merge!=null,"A merge to feed")
	var into:=w.conveyor_plan(G1,[at+Vector2i(17,3)],at+Vector2i(15,9))
	var last:Dictionary=w.conveyor_pieces(G1,into.points)[-1]
	expect(last.kind==G1+"_corner" or last.turn==1,"A belt that ends at a merge runs into its side: %s"%last)
	# Anchors in between, and going round a building.
	var hut:=w.place_building("tent",at+Vector2i(2,8),0,true)
	if hut!=null:
		var r:=Rect2i(hut.tile,hut.footprint()); var y:=r.position.y
		var by:=w.conveyor_plan(G1,[Vector2i(r.position.x-3,y)],Vector2i(r.end.x+2,y))
		expect(by.points.size()>2,"It goes round a building: %s"%[by.points])
		expect(w.conveyor_pieces(G1,by.points).all(func(p): return not r.intersects(Route.rect(p))),"Without touching it")
	var first:Array=w.conveyor_plan(G1,[at+Vector2i(9,0)],at+Vector2i(13,0)).points
	var second:Array=w.conveyor_plan(G1,first,at+Vector2i(13,5)).points
	expect(second==[at+Vector2i(9,0),at+Vector2i(13,0),at+Vector2i(13,5)],"A second anchor carries the same belt on: %s"%[second])
	var back:Dictionary=w.conveyor_plan(G1,second,at+Vector2i(11,0))
	expect(not back.error.is_empty() or Route.bends(back.points,1)>1,"It does not run back over itself")
	var began:=Time.get_ticks_usec(); w.conveyor_plan(G1,[at],at+Vector2i(16,12)); print("PLAN %.1f ms"%((Time.get_ticks_usec()-began)/1000.))
	w.stock["iron"]=0
	for section in Menu.grouped_buildings().values():
		for kind in section: expect(not Definitions.BUILDING_TYPES[kind].get("routed",false),"Not in the menu: "+kind)

func clicks() -> void:
	var app=preload("res://tests/ready_town.gd").open(); root.add_child(app); app.speed=0
	var w:WorldState=app.simulation._world; w.research.cheat_unlock_all=true
	for s in w.settlers: s.position=Definitions.tile_center(w.depot)
	for r in w.resources: r.quantity=0
	for good in ["iron","wood","moving_parts"]: w.stock[good]=5000.
	app.simulation.publish(); app._sync_snapshot()
	for i in 4: await process_frame
	var at:=open_ground(w,Vector2i(22,18))+Vector2i(3,3)
	print("CLICKS ",at," ",Time.get_ticks_msec())
	app._set_build_panel(true); app._begin_build(G1); expect(app.routing(),"Conveyors are laid as routes")
	var count:int=app.state.buildings.size()
	app._click_route(at); expect(app.route==[[at]] and app.state.buildings.size()==count,"The first click sets the start")
	app._update_route_preview(at+Vector2i(6,0)); expect(app.route_plan.pieces.size()==4 and app.view.preview.get_child_count()==4,"Seven tiles straight: three sections and a short one")
	var straight:Dictionary=app.site_cost()
	app._update_route_preview(at+Vector2i(6,5)); expect(app.route_plan.pieces.any(func(p): return p.kind.ends_with("_corner")),"Off the row it bends")
	expect(app.site_cost().iron>straight.iron,"The price follows the route")
	var one:Array=app.route_plan.points; app.rotate_site(); app._update_route_preview(at+Vector2i(6,5)); expect(app.route_plan.points[1]!=one[1],"R bends it the other way")
	app.rotate_site()
	app._click_route(at+Vector2i(6,5)); expect(app.route.size()==2,"The second click fixes the way so far")
	app._click_route(at+Vector2i(12,5)); expect(app.route.size()==3 and app.state.buildings.size()==count,"A third carries it on")
	app.step_back_route(); expect(app.route.size()==2 and app.site_tile==at+Vector2i(6,5),"The right button takes one back")
	await process_frame; await process_frame
	expect(app.plates.find_child("ConfirmSite",true,false)!=null,"The plate offers to build")
	app._click_route(at+Vector2i(6,5))
	expect(app.state.buildings.size()>count+4 and app.build_kind.is_empty() and app.route.is_empty(),"Clicking the last anchor again builds it")
	app._set_build_panel(true); app._begin_build(G1); count=app.state.buildings.size()
	var free:=at+Vector2i(0,12); app._click_route(free); app._click_route(free)
	expect(app.state.buildings.size()==count+1,"One tile alone is still one section")
	# The same with the mouse itself: click, click, double click, and the right button.
	app._set_build_panel(true); app._begin_build(G1); count=app.state.buildings.size()
	app.camera_controller.survey(Vector2(at+Vector2i(8,8))*2.,.6,1.1,60); await process_frame; await process_frame
	press(app,at+Vector2i(9,10)); press(app,at+Vector2i(12,13)); expect(app.route.size()==2 and app.route[0]==[at+Vector2i(9,10)] and app.route[1][-1]==at+Vector2i(12,13),"Two clicks set two anchors: %s"%[app.route])
	press(app,at+Vector2i(12,13),MOUSE_BUTTON_RIGHT); expect(app.route.size()==1,"The right button takes the last one back")
	press(app,at+Vector2i(12,13)); press(app,at+Vector2i(12,13),MOUSE_BUTTON_LEFT,true); expect(app.state.buildings.size()>count+2,"A double click builds the belt")
	# A section that cannot stand turns the route red, and it stays red.
	app._set_build_panel(true); app._begin_build(G1); app._click_route(at+Vector2i(-2,9))
	w.settlers[0].position=Definitions.tile_center(at+Vector2i(2,9)); app.simulation.publish(); app._sync_snapshot()
	for i in 12: app._update_route_preview(at+Vector2i(6,9))
	expect("settler" in app.route_plan.error,"Someone in the way is found: "+app.route_plan.error)
	OS.delay_msec(550); app._update_route_preview(at+Vector2i(6,9)); expect(not app.route_plan.error.is_empty(),"And is not forgotten when the plan is made again")
	count=app.state.buildings.size(); app._click_route(at+Vector2i(6,9)); expect(app.route.size()==1 and app.state.buildings.size()==count,"No anchor is set through them")
	app._cancel_build()
	app._set_build_panel(true); app._begin_build(G1); app._click_route(at+Vector2i(14,12)); app._begin_build("tent")
	expect(app.route.is_empty() and app.site_tile==null,"Picking something else drops the route")
func press(app,tile:Vector2i,button:=MOUSE_BUTTON_LEFT,twice:=false) -> void:
	var event:=InputEventMouseButton.new(); event.button_index=button; event.pressed=true; event.double_click=twice
	var point:=Definitions.tile_center(tile); point.y=app.state.walking_surface_height(point)
	event.position=app.camera.unproject_position(point); app._unhandled_input(event)
