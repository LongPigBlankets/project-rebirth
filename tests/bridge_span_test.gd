extends SceneTree
const Layout = preload("res://scripts/bridge_layout.gd")
const Rivers = preload("res://scripts/outer_rivers.gd")
const Movement = preload("res://scripts/settler_movement.gd")
const Construction = preload("res://scripts/construction.gd")
var failures := 0
var checks := 0

func expect(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		push_error(what)
		failures += 1

func _init() -> void:
	for data in [["bridge",5,1],["bridge_g2",20,2],["bridge_g3",50,4],["bridge_g4",100,6]]:
		for turn in [0,1]:
			check_grade(data[0],data[1],data[2],turn)
	check_narrow("bridge_g2",4.0,0.5)
	check_narrow("bridge_g3",7.5,0.9375)
	check_narrow("bridge_g4",12.5,1.5625)
	check_obstruction()
	check_map()
	print("bridge_span_test: %d checks, %d failures" % [checks,failures])
	quit(1 if failures else 0)

func check_grade(kind: String, metres: int, lanes: int, turn: int) -> void:
	var w := WorldState.new()
	# The artificial river crosses the hypermarket plot.
	w.frontier.omitted_houses.append(w.Frontier.Hypermarket.ID)
	var origin := Vector2i(14,13)
	var along := Vector2i.RIGHT if turn == 0 else Vector2i.DOWN
	var across := Vector2i.DOWN if turn == 0 else Vector2i.RIGHT
	var span := floori(metres/2.0)
	var plan := Layout.spec(kind)
	expect(plan.max_span_m == metres and plan.lanes == lanes and plan.pedestrian_capacity == lanes*2,kind+" specs")
	for x in range(1,span+1):
		for y in lanes*2: w.water_tiles[origin+along*x+across*y] = true
	w.water_tiles[origin+along*(span+1)] = true
	expect(Layout.span_at(w,origin,turn,kind) == 0,kind+" over limit")
	w.water_tiles.erase(origin+along*(span+1))
	expect(Layout.span_at(w,origin,turn,kind) == span,kind+" maximum")
	if span > 3:
		w.water_tiles.erase(origin+along*2)
		expect(Layout.span_at(w,origin,turn,kind) == 0,kind+" rejects island")
		w.water_tiles[origin+along*2] = true
	w.rebuild_navigation()
	var b := w.place_building(kind,origin,turn,true)
	expect(b!=null,kind+" placement")
	if b==null: return
	var reach: float = {1:1,2:3,4:10,6:20}[lanes]
	var bank_tiles := ceili(reach/2.0)
	var total := span+bank_tiles*2
	expect(b.footprint()==along*total+across*(2*lanes),kind+" reserved dimensions")
	expect(b.tile==origin-along*(bank_tiles-1),kind+" landward anchor")
	expect(Layout.bank_reach(b)==reach,kind+" dry bank reach")
	var foot := span + (0.0 if lanes==1 else reach*0.5)
	expect(Layout.ramp_foot(b)==foot,kind+" ramp starts halfway up the bank")
	var model = preload("res://scripts/bridge_view.gd").create(b)
	expect(model.find_children("*","MeshInstance3D",true,false).size()==(9 if kind=="bridge" else 15),kind+" detail levels")
	for side in [-1,1]:
		var landing = model.find_child("LandingA" if side<0 else "LandingB",true,false)
		expect(landing.position.x==foot*side,kind+" landing at ramp foot")
		for suffix in ["near","medium","far"]:
			var part = landing.find_child("*_"+suffix,true,false)
			var bound: AABB = landing.transform * part.get_aabb()
			var outside: float = -bound.position.x if side<0 else bound.end.x
			expect(absf(outside-span-reach)<0.015,kind+" mesh bank reach "+suffix)
	if kind!="bridge":
		var run: float = {2:8,4:16,6:40}[lanes]
		var rise: float = {2:1.0,4:2.0,6:5.0}[lanes]
		check_profile(w,b,run,rise)
		check_mesh(model,kind,foot,run,rise)
	model.free()
	var entry := Definitions.tile_center(b.tile)
	var waiting := SettlerData.new()
	waiting.position = Definitions.tile_center(b.tile-along)
	for i in lanes*2:
		var p := SettlerData.new()
		p.position = Definitions.tile_center(origin+along+across*i)
		w.settlers.append(p)
	expect(not Movement.can_enter(w,waiting,entry),kind+" pedestrian capacity")
	w.settlers.pop_back()
	expect(Movement.can_enter(w,waiting,entry),kind+" one space open")
	waiting.driving=true
	expect(not Movement.can_enter(w,waiting,entry),kind+" vehicles need two spaces")
	w.settlers.clear()
	for i in lanes:
		var from := b.tile-along*2+across*2*i
		var driver := SettlerData.new()
		driver.id = w.next_id
		w.next_id += 1
		driver.position = Definitions.tile_center(from)
		var cart := w.Carts.create(w,from,"pickup" if i%2==0 else "lorry")
		cart.driver = driver.id
		cart.fuel_metres = 500
		driver.driving = true
		driver.cart_id = cart.id
		w.settlers.append(driver)
		expect(w.command_move(driver,from+along*(total+3),false),kind+" vehicle route")
	Movement.advance(w,25.0)
	for driver in w.settlers:
		expect(w.bridge_tiles.has(Definitions.world_tile(driver.position)),kind+" lane in use")
	w._replan_paths()
	for driver in w.settlers:
		var next: Vector3 = driver.path[0]-driver.position
		expect(next.dot(Vector3(along.x,0,along.y))>0 and absf(next.dot(Vector3(across.x,0,across.y)))<0.001,kind+" replans along the current lane")
	expect(not Movement.can_enter(w,waiting,entry),kind+" full deck")
	# The uphill run takes twice the level travel time.
	Movement.advance(w,(2.0*(total+3)+Layout.ramp_run(b))/(5*SettlerData.EMPTY_SPEED))
	for driver in w.settlers: expect(driver.path.is_empty() and not w.bridge_tiles.has(Definitions.world_tile(driver.position)),kind+" arrived")
	expect(Movement.can_enter(w,waiting,entry),kind+" released")
	b.hp=0
	w.rebuild_navigation()
	expect(not w.walkable(origin+along),kind+" destroyed deck closes")

func check_mesh(model, kind: String, foot: float, run: float, rise: float) -> void:
	var lanes := int(Layout.spec(kind).lanes)
	for suffix in ["near","medium","far"]:
		for side in ["A","B"]:
			var ramp = model.find_child("Ramp"+side,true,false)
			var mesh = ramp.find_child("Ramp"+side+"_"+suffix,true,false)
			var vertices: PackedVector3Array = mesh.mesh.get_faces()
			var toe := false
			var crest := false
			for v in vertices:
				var point: Vector3 = model.transform*ramp.transform*mesh.transform*v
				if absf(point.z)>lanes*2-0.2: continue
				if absf(absf(point.x)-foot)<0.01 and absf(point.y)<0.01: toe=true
				if absf(absf(point.x)-foot+run)<0.01 and absf(point.y-rise)<0.01: crest=true
			expect(toe and crest,kind+" ramp endpoints "+side+" "+suffix)
		var span = model.find_child("Span_"+suffix,true,false)
		var ends := 0
		for v in span.mesh.get_faces():
			var point: Vector3 = model.transform*span.transform*v
			if absf(point.y-rise)<0.001 and absf(absf(point.x)-(foot-run))<0.001:
				ends |= 1 if point.x<0 else 2
		expect(ends==3,kind+" flat road meets both crests "+suffix)

func check_profile(w, b, run: float, rise: float) -> void:
	var along := Vector3.RIGHT if b.quarter_turns%2 == 0 else Vector3.BACK
	var centre: Vector3 = b.world_position()
	var half := Layout.ramp_foot(b)
	var reach: float = {"bridge_g2":3.0,"bridge_g3":10.0,"bridge_g4":20.0}[b.kind]
	expect(Layout.outer_edge(b)==b.bridge_span()+reach,b.kind+" level landing length")
	expect(half==b.bridge_span()+reach/2,b.kind+" ramp start on dry ground")
	var snapshot := WorldSnapshot.new(w)
	expect(Layout.ramp_run(b)==run and Layout.ramp_rise(b)==rise,b.kind+" ramp dimensions")
	expect(Layout.ramp_rise(b)*8==Layout.ramp_run(b),b.kind+" maintains 1 in 8")
	expect(half-run>=0.5,b.kind+" has a level middle")
	for sign in [-1,1]:
		var bank: Vector3 = centre+along*half*sign
		for sample in [[half-Layout.outer_edge(b)+0.05,0.0],[-1.0,0.0],[0.0,0.0],[run*0.25,rise*0.25],[run*0.75,rise*0.75],[run,rise],[half,rise]]:
			var p: Vector3 = bank-along*sign*sample[0]
			expect(is_equal_approx(w.walking_surface_height(p),sample[1]),b.kind+" deck at "+str(p))
			expect(is_equal_approx(snapshot.walking_surface_height(p),sample[1]),b.kind+" visible deck at "+str(p))
		var mid: Vector3 = bank-along*sign*run*0.5
		expect(Movement.uphill(w,mid,centre) and not Movement.uphill(w,mid,bank),b.kind+" uphill towards middle")
		expect(not Movement.uphill(w,centre,bank),b.kind+" no climbing penalty on level deck")

func check_narrow(kind: String, run: float, rise: float) -> void:
	var w := WorldState.new()
	var anchor := Vector2i(20,10)
	for y in int(Layout.spec(kind).lanes)*2:
		for x in range(21,24): w.water_tiles[Vector2i(x,10+y)] = true
	w.rebuild_navigation()
	var b := w.place_building(kind,anchor,2,true)
	expect(b!=null,kind+" narrow river")
	if b==null: return
	expect(b.tile.x < anchor.x and b.bridge_span()==3,kind+" reserves land on both banks")
	expect(b.world_position().x==45.0,kind+" stays centred on the river")
	check_profile(w,b,run,rise)
	var model = preload("res://scripts/bridge_view.gd").create(b)
	check_mesh(model,kind,Layout.ramp_foot(b),run,rise)
	model.free()
	expect(not w.placement_error("storage",b.tile,0,-1,true).is_empty(),kind+" ramp occupies approach")

func check_obstruction() -> void:
	var w := WorldState.new()
	# The artificial river crosses the hypermarket plot.
	w.frontier.omitted_houses.append(w.Frontier.Hypermarket.ID)
	for x in range(40,55):
		for y in range(20,28): w.water_tiles[Vector2i(x,y)] = true
	w.terrain_heights[Vector2i(36,22)] = 1.0
	w.rebuild_navigation()
	var b := w.place_building("bridge_g3",Vector2i(39,20),0,true)
	expect(b!=null and Layout.bank_reach(b)==6.0,"Hills shorten the approaches symmetrically")
	if b==null: return
	expect(Layout.ramp_foot(b)==18.0 and Layout.ramp_run(b)==16.0,"Halfway start on shorter bank retains gradient")
	expect(b.tile==Vector2i(37,20) and b.footprint()==Vector2i(21,8),"No land taken from hill")
	expect(w.walking_surface_height(Vector3(80,0,44))==0.375,"Three metres of ascent by the waterline")

func check_map() -> void:
	var w := WorldState.new()
	w.create_map(505)
	expect(w.buildings[0].kind=="bridge_g2" and w.buildings[0].bridge_span()==4,"8 m starting crossing")
	var gap:=Vector2i(-3,-30)
	expect(w.walkable(gap),"The expanded map opens the old NW boundary")
	var compact:=WorldState.new()
	compact.navigation.expanded=false
	compact.rebuild_navigation()
	expect(not compact.walkable(gap),"NW gap stays closed on the compact map")
	check_profile(w,w.buildings[0],5.0,0.625)
	for data in [["bridge_g3",Rivers.NORTH,3,15,"bridge_g2"],["bridge_g4",Rivers.WEST,2,40,"bridge_g3"]]:
		var k: String = data[0]
		var anchor: Vector2i = data[1]
		var turn: int = data[2]
		var along := Vector2i.RIGHT if turn==2 else Vector2i.DOWN
		expect(Layout.span_at(w,anchor,turn,k)==data[3],k+" real river width")
		expect(Layout.span_at(w,anchor,turn,data[4])==0,k+" lower grade rejected")
		for good in Construction.cost(k): w.stock[good] = 1000
		var loan:=Construction.Inventory.key("construction_equipment",Construction.equipment_grade(k))
		w.stock[loan]=1
		var b := w.place_building(k,anchor,turn)
		expect(b!=null,k+" paid placement "+w.placement_error(k,anchor,turn))
		if b==null: continue
		expect(b.stats.get("equipment_loan")==loan and w.stock[loan]==0,k+" reserves graded equipment")
		expect(not w.walkable(anchor+along),k+" construction closed")
		for i in 2:
			var s := w.settlers[i]
			var stand := b.work_tiles()[i]
			expect(not w.navigation.get_id_path(w.depot,stand).is_empty(),k+" reachable from camp")
			s.position = Definitions.tile_center(stand)
			s.work_tile = stand
			s.workplace_id = b.id
			s.job = "Work"
		Construction.tick(w,b,Construction.duration(k))
		expect(w.walkable(anchor+along) and not b.under_construction,k+" built and opened")
		expect(w.stock[loan]==1 and not b.stats.has("equipment_loan"),k+" returns equipment")
		check_profile(w,b,16.0 if turn==3 else 40.0,2.0 if turn==3 else 5.0)
	var path := "res://test-results/bridge_grades.json"
	DirAccess.make_dir_recursive_absolute("res://test-results")
	expect(w.save_to(path)==OK,"save")
	var saved := WorldState.load_from(path)
	expect(saved!=null and saved.walkable(Rivers.NORTH+Vector2i.DOWN) and saved.walkable(Rivers.WEST+Vector2i.RIGHT),"restored both decks")
	if saved!=null and saved.buildings.size()==3:
		check_profile(saved,saved.buildings[1],16.0,2.0)
		check_profile(saved,saved.buildings[2],40.0,5.0)
