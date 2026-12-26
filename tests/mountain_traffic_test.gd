extends SceneTree

const Land=preload("res://scripts/world_extent.gd")
var errors:=0
var encounters:=0

func check(ok:bool,label:String) -> void:
	if ok: return
	if errors<12: push_error(label)
	errors+=1

func _init() -> void:
	run.call_deferred()

func run() -> void:
	var w:=WorldState.new()
	w.create_map(42)
	w.needs_enabled=false
	for i in Land.passes.size():
		var road:Dictionary=Land.passes[i]
		if road.lanes>1:
			check(road.bays.is_empty(),"Unexpected turnout on a paved road")
			continue
		test_crossing(w,i,road)
	check(encounters==18,"Missing two-way crossings")
	print("PASS_TRAFFIC ",encounters," encounters, ",errors," failures")
	quit(1 if errors else 0)

func test_crossing(w:WorldState,i:int,road:Dictionary) -> void:
	var label:="Dirt road %d "%i
	check(road.bays.size()>=3,label+"insufficient bays")
	var ends:Array[Vector2i]=[(road.start-Vector2i.ONE)/2,(road.goal-Vector2i.ONE)/2]
	if i%2: ends.reverse()
	var a:SettlerData=w.settlers[0]
	var b:SettlerData=w.settlers[1]
	var drivers:Array[SettlerData]=[a,b]
	var carts:Array[Dictionary]=[]
	for j in 2:
		var driver:=drivers[j]
		check(w.teleport(driver,Definitions.tile_center(ends[j])),label+"setup")
		var cart:=w.Carts.create(w,ends[j],"pickup")
		carts.append(cart)
		driver.cart_id=cart.id
		driver.driving=true
		cart.driver=driver.id
		cart.fuel_metres=6000.
		check(w.Carts.order(w,cart,ends[1-j],false),label+"order")
	var elapsed:=0.
	var closest:=INF
	var meeting:=Vector2.INF
	var wait:=0.
	var limit:=float(road.metres)*15.
	var shared:=false
	while elapsed<limit and (not a.path.is_empty() or not b.path.is_empty()):
		var before_a:=a.position
		var before_b:=b.position
		var dt:=2. if a.position.distance_to(b.position)<48. else 60.
		w.Movement.advance(w,dt)
		elapsed+=dt
		if (a.position==before_a and not a.path.is_empty()) or (b.position==before_b and not b.path.is_empty()):
			wait+=dt
		var x:=Land.single_track(Definitions.world_tile(a.position))
		if x!=0 and x==Land.single_track(Definitions.world_tile(b.position)): shared=true
		var gap:=a.position.distance_to(b.position)
		if gap<closest:
			closest=gap
			meeting=Vector2(a.position.x+b.position.x,a.position.z+b.position.z)*.5
	var bay_distance:=INF
	for bay:Vector2 in road.bays: bay_distance=minf(bay_distance,bay.distance_to(meeting))
	check(not shared,label+"opposing vehicles shared a narrow stretch")
	check(closest>=2.45 and closest<7.,label+"lateral clearance "+str(closest))
	check(bay_distance<20.,label+"missed bay "+str(bay_distance))
	if not shared and bay_distance<20. and closest>=2.45: encounters+=1
	for j in 2:
		var driver:=drivers[j]
		check(driver.path.is_empty() and Definitions.world_tile(driver.position)==ends[1-j],label+"blocked "+str(driver.position))
		w.Carts.release(w,carts[j])
		w.frontier.carts.erase(carts[j])
	print(label,"gap %.2f bay %.2f wait %.0f signature "%[closest,bay_distance,wait],hash([elapsed,meeting,wait]))
