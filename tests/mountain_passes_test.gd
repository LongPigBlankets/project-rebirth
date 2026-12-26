extends SceneTree

const Land=preload("res://scripts/world_extent.gd")
const Spurs=preload("res://scripts/ridge_spurs.gd")
var checks:=0
var errors:=0

func check(ok:bool,label:String) -> void:
	checks+=1
	if ok: return
	if errors<20: push_error(label)
	errors+=1

func _init() -> void:
	run.call_deferred()

func outside(w:WorldState,tile:Vector2i) -> Vector2i:
	for step in [Vector2i.UP,Vector2i.DOWN,Vector2i.LEFT,Vector2i.RIGHT]:
		var other:Vector2i=tile+step
		if Land.trails.has(other) or not w.walkable(other): continue
		if w.terrain_edge_allowed(tile,other): return other
	return Vector2i.MAX

func run() -> void:
	var w:=WorldState.new()
	w.create_map(42)
	# Full network after salvage. The blocked start and reopening are
	# exercised separately in mountain_blockades_test.
	for id in Land.blockades:
		w.frontier.recovered_houses.append(id)
	w.rebuild_navigation()
	w.needs_enabled=false
	var nav:=w.navigation
	var mouths:={}
	var maximum:=0.
	for t:Vector2i in Land.trails:
		var item:=Land.trails[t]
		if not item.y&Land.PASS: continue
		var point:=Definitions.tile_center(t)
		var h:=Land.level(t)
		maximum=maxf(maximum,absf(Spurs.surface(point,h)-h))
		check(w.walkable(t) and Land.bank(point.x,point.z)>0.,"Wet or closed road "+str(t))
		if item.y&Land.MOUTH:
			var end:=Land.approach(t)
			var near:=outside(w,t)
			if near!=Vector2i.MAX and (not mouths.has(end) or near.distance_squared_to(end)<end.distance_squared_to(mouths[end])):
				mouths[end]=near
	check(maximum<.001,"Rendered road height error "+str(maximum))
	var network:={}
	var guided:=0
	for i in Land.passes.size():
		var road:Dictionary=Land.passes[i]
		var a:Vector2i=(road.start-Vector2i.ONE)/2
		var b:Vector2i=(road.goal-Vector2i.ONE)/2
		var crest:Vector2i=(road.crest-Vector2i.ONE)/2
		var key:=Vector2i(road.regions[0],road.regions[1])
		var label:="Pass %d %s "%[i,key]
		if not network.has(key): network[key]=[]
		network[key].append(int(road.fraction*100))
		check(Land.region_id(a)==key.x and Land.region_id(b)==key.y,label+"region")
		check(road.lanes in [1,2,4] and (road.lanes>1)==(road.fraction==.25),label+"lanes")
		check(absf(road.level-lerpf(road.base,road.peak,road.fraction))<.02 and absf(Land.level(crest)-road.level)<.04,label+"crest")
		check(Land.same_climb(a,b) and Land.same_climb(crest,b),label+"continuous")
		var drive:=nav.get_id_path(a,b,false,Land.Access.LIGHT)
		var back:=nav.get_id_path(b,a,false,Land.Access.LIGHT)
		var heavy:=nav.get_id_path(a,b,false,Land.Access.HEAVY)
		check(not drive.is_empty() and not back.is_empty(),label+"pickup")
		check(heavy.is_empty()==(road.lanes==1),label+"lorry")
		if road.lanes>1:
			var outbound:={}
			for point in drive: outbound[point]=true
			var overlaps:=0
			for point in back:
				if outbound.has(point): overlaps+=1
			check(overlaps<.06*drive.size(),label+"opposing lanes overlap "+str(overlaps))
		check(not nav.get_id_path(a,b).is_empty(),label+"foot")
		for j in range(1,drive.size()):
			check(Land.same_climb(a,drive[j]) and w.terrain_edge_allowed(drive[j-1],drive[j]),label+"grade")
		check(mouths.has(a) and mouths.has(b),label+"mouths")
		if not mouths.has(a) or not mouths.has(b): continue
		var first:Vector2i=mouths[a]
		var last:Vector2i=mouths[b]
		if nav.native_searches>0:
			var access:=Land.Access.LIGHT if road.lanes==1 else Land.Access.HEAVY
			var camp:=nav.get_id_path(w.depot,crest,false,access)
			check(not camp.is_empty() and camp.back()==crest,label+"reachable from camp")
		var through:=nav.get_id_path(first,last,false,Land.Access.LIGHT)
		check(not through.is_empty(),label+"regional route")
		if through.has(a) and through.has(b): guided+=1
		check(not nav.get_id_path(first,crest,false,Land.Access.LIGHT).is_empty(),label+"first approach")
		check(not nav.get_id_path(crest,last,false,Land.Access.LIGHT).is_empty(),label+"last exit")
		print(label,"signature ",hash([drive,back,heavy,through]))
		var driver:SettlerData=w.settlers[0]
		check(w.teleport(driver,Definitions.tile_center(a)),label+"teleport")
		var cart:=w.Carts.create(w,a,"lorry" if road.lanes>1 else "pickup")
		driver.cart_id=cart.id
		driver.driving=true
		cart.driver=driver.id
		cart.fuel_metres=5000.
		check(w.Carts.order(w,cart,b,false),label+"drive")
		var limit:=ceili(drive.size()*2.83/(driver.walking_speed()*.5*60.))+2
		for minute in limit:
			w.Movement.advance(w,60.)
			if driver.path.is_empty(): break
		check(Definitions.world_tile(driver.position)==b,label+"arrive "+str([driver.position,driver.path.size(),limit]))
		driver.driving=false
		driver.cart_id=-1
		w.frontier.carts.erase(cart)
	check(not network.is_empty() and not Land.passes.is_empty(),"Shared borders")
	for key in network:
		network[key].sort()
		check(network[key]==[25,50] or network[key]==[25,50,75],"Invalid distribution "+str(key))
	check(guided>0,"Regional guide used the elevated crossings")
	print("PASSES ",checks," checks, ",errors," failures, ",guided," guided crossings, ",maximum," m height error")
	quit(1 if errors else 0)
