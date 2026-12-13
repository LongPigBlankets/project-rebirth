extends SceneTree
var checks:=0
var failures:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)
func person(w: WorldState,tile: Vector2i) -> SettlerData:
	var s:=SettlerData.new()
	s.id=w.settlers.size()+1
	s.position=Definitions.tile_center(tile)
	w.settlers.append(s)
	return s
func _init() -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	# Scenario fixtures should bypass live construction costs; this test is about
	# entry/work-slot reservation and movement, not whether the player can fund a
	# workshop. Passing scenario=true keeps it valid as construction costs evolve.
	var b:=w.place_building("workshop",Vector2i(20,20),0,true)
	var slots:=[]
	for i in range(5):
		var s:=person(w,Vector2i(15+i,16))
		expect(w.assign(s,"Work",b.id)==(i<4),"Workshop accepts exactly four workers")
		if i<4:
			expect(s.work_tile not in slots and s.work_tile not in b.entry_tiles(),"Unique work slot outside entry apron")
			slots.append(s.work_tile)
	w.advance(1800)
	for s in w.settlers.slice(0,4): expect(w.at_building(s,b),"Every assigned worker arrives at a distinct stand")
	for kind in ["kiln","pump","oven","boiler"]: expect(Definitions.worker_slots(kind)==2,"Two slots for "+kind)
	# Six deposit reservations, including workers still travelling.
	w=WorldState.new()
	w.needs_enabled=false
	w._add_resource("wood",Vector2i(20,20),100)
	w.rebuild_navigation()
	for i in range(7):
		var s:=person(w,Vector2i(12+i,15))
		expect(w.assign_resource(s,0)==(i<6),"Deposit accepts six workers")
	w.advance(1800)
	slots.clear()
	for s in w.settlers.slice(0,6):
		expect(s.working and s.work_tile not in slots,"Six gatherers occupy unique active slots")
		slots.append(s.work_tile)
	# Check reservations at each installed grade’s bed capacity.
	for housing_kind in ["tent","housing_g2","housing_g3","housing_g4","housing_g5","dense_housing_g1","dense_housing_g2","dense_housing_g3"]:
		var capacity := 150 if housing_kind=="dense_housing_g3" else 100 if housing_kind=="dense_housing_g2" else 50 if housing_kind=="dense_housing_g1" else 15 if housing_kind in ["housing_g3","housing_g4","housing_g5"] else 10
		w=WorldState.new()
		w.needs_enabled=false
		# Bypass construction costs for this fixture; the test exercises sleep
		# occupancy and save/load rather than construction funding.
		b=w.place_building(housing_kind,Vector2i(20,20),0,true)
		expect(w.Access.sleep_capacity(b)==capacity,"Correct bed capacity in "+housing_kind)
		for i in range(capacity):
			var s:=person(w,Vector2i(12+i%10,b.tile.y+b.footprint().y+1+i/10))
			w.Needs.interrupt(w,s,"sleep")
		w.advance(1800)
		for s in w.settlers: expect(s.inside_building==b.id,"All sleepers enter without blocking the entrance")
		var visitor:=SettlerData.new()
		visitor.id=1001
		expect(not w.Access.bed_available(w,b,visitor),"Full housing declines one more sleeper")
		w.save_to("/private/tmp/rebirth-sleep-site-save.json")
		var sleeping_save:=WorldState.load_from("/private/tmp/rebirth-sleep-site-save.json")
		expect(sleeping_save.settlers[0].inside_building==b.id and sleeping_save.settlers[0].path.is_empty(),"Sleep remains indoors across save/load")
		expect(sleeping_save.settlers[0].sleep_progress==w.settlers[0].sleep_progress,"Sleep duration survives load")
		w.advance(8*3600)
		for s in w.settlers: expect(s.inside_building<0 and s.sleep_seconds==86400,"Sleepers leave after eight hours")
	# Explicit move holds begin at arrival; critical rest overrides them.
	w=WorldState.new()
	var s:=person(w,Vector2i(10,10))
	expect(w.command_move(s,Vector2i(12,10)),"Move accepted")
	w.advance(120)
	expect(s.hold_arrived and s.hold_seconds>21500,"Six-hour timer starts after arrival")
	s.water_seconds=0
	w.advance(3600)
	expect(s.need_task.is_empty() and s.position.distance_to(Definitions.tile_center(Vector2i(12,10)))<1.5,"One empty need does not override hold")
	w.save_to("/private/tmp/rebirth-site-save.json")
	var restored:=WorldState.load_from("/private/tmp/rebirth-site-save.json")
	expect(restored.settlers[0].hold_seconds==s.hold_seconds,"Hold survives save/load")
	restored.advance(21600)
	expect(restored.settlers[0].hold_seconds==0 and (restored.settlers[0].need_task=="water" or restored.settlers[0].water_seconds>0),"Expired hold restores automatic needs")
	s.food_seconds=0
	s.sleep_seconds=0
	w.Needs.begin(w,s)
	expect(s.hold_seconds==0 and s.need_task=="sleep","Critical rest overrides hold for recovery sleep")
	# Cache is genuinely absent until an explorer is within 10m.
	w=WorldState.new()
	w.create_map()
	var tools_cache: Dictionary=w.caches.filter(func(c): return c.id=="northwest_tools")[0]
	expect(w.ground_goods.is_empty() and not tools_cache.discovered,"Tools cache starts hidden")
	s=w.settlers[0]
	s.position=Definitions.tile_center(Vector2i(2,2))
	w.Access.discover(w)
	expect(not tools_cache.discovered,"Non-explorer cannot reveal cache")
	s=w.settlers[1]
	s.position=Definitions.tile_center(Vector2i(8,2))
	w.Access.discover(w)
	expect(not tools_cache.discovered,"Explorer outside 10m cannot reveal cache")
	s.position=Definitions.tile_center(Vector2i(7,2))
	w.Access.discover(w)
	w.Access.discover(w)
	expect(tools_cache.discovered and w.ground_goods.size()==1 and w.ground_goods[0].quantity==20,"Explorer reveals twenty tools exactly once at 10m")
	var empty:=SettlerData.from_dict({"work_tile":null,"inside_building":null,"hold_seconds":null,"hold_target":null})
	expect(empty.inside_building==-1 and empty.hold_seconds==0,"Optional access fields are null-safe")
	print("SITE_ACCESS_TESTS: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
