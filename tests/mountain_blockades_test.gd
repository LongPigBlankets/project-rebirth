extends SceneTree
## Verify both faces, all travel modes, persistent salvage and snapshot navigation.
const Land=preload("res://scripts/world_extent.gd")
const Factory=preload("res://scripts/factory_salvage.gd")
const SAVE:="res://test-results/mountain-blockade.json"
var errors:=0
var checks:=0

func check(ok:bool,label:String) -> void:
	checks+=1
	if not ok:
		if errors<30: push_error(label)
		errors+=1

func _init() -> void:
	run.call_deferred()

func inspect_network(w:WorldState) -> void:
	var nav:=w.navigation
	var high:=0
	var low:=0
	var saddles:=0
	for road in Land.passes:
		var a:Vector2i=(road.start-Vector2i.ONE)/2
		var b:Vector2i=(road.goal-Vector2i.ONE)/2
		var label:="Road %s at %.2f"%[road.regions,road.fraction]
		var closed:bool=road.fraction==.25
		if closed: low+=1
		else: high+=1
		check(closed==Land.blockades.has(road.gate),label+" gate")
		for mode in [Land.Access.FOOT,Land.Access.LIGHT,Land.Access.HEAVY]:
			var path:=nav.get_id_path(a,b,false,mode)
			check(path.is_empty()==(closed or mode==Land.Access.HEAVY),label+" mode "+str(mode))
	for gate in Land.blockades.values():
		var label:="Gate %d "%gate.id
		var site:Dictionary=w.Frontier.RUINS[gate.id]
		var count:int=gate.vehicles.size()
		check(count>=30 and count<=50 and site.destroyed>0 and site.destroyed<count,label+"condition mix")
		var types:={}
		var metal:=0
		var diesel:=0
		var flanks:={}
		var boulders:=0
		for item in gate.debris:
			if item.w>0: boulders+=1
			check(not w.walkable(Vector2i(floori(item.x/2.),floori(item.y/2.))),label+"debris")
		check(boulders>0 and boulders<gate.debris.size(),label+"rock and concrete")
		var index:=0
		var heavy:={"engine":0,"motor":0,"battery":0,"tyre":0}
		for vehicle in gate.vehicles:
			if vehicle.verge:
				check(vehicle.kind=="car",label+"angled shoulder car")
				var delta:Vector2=vehicle.point-gate.centre
				flanks[signf(delta.cross(gate.direction))]=true
			types[vehicle.kind]=true
			var parts:Dictionary=w.Frontier.District.vehicle_parts(vehicle.kind,site.id,index)
			index+=1
			metal+=parts.scrap
			if not vehicle.destroyed:
				diesel+=parts.get("diesel",0)
				for good in heavy: heavy[good]+=parts.get(good,0)
			var cell:=Vector2i((vehicle.point/2.).floor())
			check(not w.walkable(cell),label+"vehicle footprint "+str(cell))
		check(flanks.size()==2,label+"both verges")
		check(types.size()==3 and site.stock.vehicle.scrap==metal and site.stock.vehicle.diesel==diesel,label+"salvage content")
		for good in heavy: check(site.stock.vehicle.get(good,0)==heavy[good],label+"recoverable "+good)
		for p in gate.tiles: check(not w.walkable(p),label+"leak "+str(p))
		if gate.road<0:
			saddles+=1
			# The entire cross section at the neck must be solid, including
			# both shoulders where a pedestrian might skirt the wrecks.
			var across:=Vector2i(gate.direction.y,gate.direction.x)
			for i in range(-15,16):
				var p:=Vector2i(gate.centre)/2+across*i
				check(not w.walkable(p),label+"shoulder "+str(p))
		for side in 2:
			var door:Vector2i=gate.doors[side]
			var dock:Vector2i=gate.docks[side]
			check(w.walkable(door) and w.walkable(dock),label+"positions")
			check(not nav.get_id_path(dock,door).is_empty(),label+"access")
			if gate.road>=0:
				var road:Dictionary=Land.passes[gate.road]
				var entry:Vector2i=((road.start if side==0 else road.goal)-Vector2i.ONE)/2
				check(nav._entrance(dock,w.depot)==entry,label+"correct approach")
				check(not nav.get_id_path(entry,dock,false,Land.Access.HEAVY).is_empty(),label+"vehicle access")
			if nav.native_searches>0:
				check(not nav.get_id_path(w.depot,door).is_empty(),label+"from settlement "+str(side))
				check(not nav.get_id_path(w.depot,dock,false,Land.Access.LIGHT).is_empty(),label+"pickup from settlement "+str(side))
	check(high>0 and low>0 and saddles>0 and not Land.blockades.is_empty(),"The mountains have high, paved and low crossings")
	print("Network ",high," high, ",low," paved, ",saddles," saddles")

func salvage(session:SimulationSession,id:int,side:int) -> void:
	var w:=session._world
	var site:Dictionary=w.Frontier.RUINS[id]
	var gate:Dictionary=site.blockade
	var worker:=w.settlers[2]
	var driver:=w.settlers[0]
	var label:="Salvage %d "%id
	var blocked:=Vector2i((gate.centre/2.).floor())
	w._empty_hands(worker)
	worker.position=Definitions.tile_center(gate.doors[side])
	var cart:=w.Carts.create(w,gate.docks[1-side],"pickup")
	driver.position=w.Carts.position(cart)
	check(w.Carts.assign_driver(w,cart,driver),label+"driver")
	driver.path.clear()
	driver.driving=true
	cart.fuel_metres=6000.
	var args:={"cart":cart.id,"ruin":id,"section":"vehicle","all":true}
	check(not session.submit("factory_collect",args).ok,label+"survey required")
	check(session.submit("recover_ruin",{"settler":worker.id,"ruin":id}).ok,label+"survey order")
	w.Movement.advance(w,5.)
	w.frontier.tick(w)
	check(Factory.surveys(site,w.frontier)==["vehicle"],label+"survey")
	worker.skills.mechanical=2
	check(session.submit("factory_dismantle",{"settler":worker.id,"ruin":id,"section":"vehicle"}).ok,label+"dismantle")
	var stock:=Factory.total(Factory.available(site,w.frontier))
	for i in 64:
		cart.cargo.clear()
		var result:=session.submit("factory_collect",args)
		check(result.ok,label+"load "+str(result))
		if not result.ok: break
		stock-=result.amount
		check(Factory.total(Factory.available(site,w.frontier))==stock,label+"inventory")
		check(w.walkable(blocked)==(stock==0) and session.snapshot.walkable(blocked)==(stock==0),label+"navigation")
		if i==0 or stock==0:
			check(session.save_to(SAVE)==OK and session.load_from(SAVE),label+"reload")
			w=session._world
			cart=w.Carts.get_cart(w,args.cart)
			check(Factory.total(Factory.available(site,w.frontier))==stock,label+"saved stock")
			check(w.walkable(blocked)==(stock==0),label+"saved navigation")
		if stock==0: break
	check(stock==0 and id in w.frontier.recovered_houses,label+"cleared")
	check(not session.submit("factory_collect",args).ok,label+"no respawn")
	for p in gate.tiles: check(w.walkable(p)==Land.usable(p),label+"restored road or bedrock "+str(p))
	for mode in [Land.Access.FOOT,Land.Access.LIGHT,Land.Access.HEAVY]:
		var path:=w.navigation.get_id_path(gate.docks[0],gate.docks[1],false,mode)
		check(not path.is_empty() and path.any(func(p):return p in gate.tiles),label+"through route")
		print(label,"mode ",mode," signature ",hash(path))
	w.Carts.release(w,cart)

func run() -> void:
	DirAccess.make_dir_recursive_absolute("res://test-results")
	var w:=WorldState.new()
	w.create_map(42)
	w.needs_enabled=false
	inspect_network(w)
	var session:=SimulationSession.new(w)
	salvage(session,200,0)
	salvage(session,312,1)
	salvage(session,323,0)
	check(not session._world.walkable(Land.blockades[201].tiles[0]),"Independent blockades")
	DirAccess.remove_absolute(SAVE)
	print("BLOCKADES ",checks," checks, ",errors," failures")
	quit(1 if errors else 0)
