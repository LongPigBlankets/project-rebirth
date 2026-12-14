extends SceneTree

const Menu = preload("res://scripts/build_catalog.gd")
const Factory = preload("res://scripts/latrine_factory.gd")
const SLOTS := {"latrine": 2, "public_toilets": 10, "public_toilets_g3": 30}
var checks := 0
var failures := 0

func expect(ok: bool, label: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		push_error(label)

func person(w: WorldState, i: int) -> SettlerData:
	var s := SettlerData.new()
	s.id = w.next_id
	w.next_id += 1
	s.position = Definitions.tile_center(Vector2i(39 + i%8, 48 + i/8))
	w.settlers.append(s)
	return s

func fixture() -> WorldState:
	var w := WorldState.new()
	w.needs_enabled = false
	w.research.cheat_unlock_all = true
	w.rebuild_navigation()
	return w

func placements(kind: String) -> void:
	var row: Dictionary = Definitions.BUILDING_TYPES[kind]
	expect(Menu.grouped_buildings().amenities.count(kind)==1, kind + " in Amenities")
	expect(Definitions.visitor_slots(kind)==SLOTS[kind] and row.worker_slots==0, kind + " capacity independent of workers")
	var model := Factory.create(kind)
	expect(model.scene_file_path==row.asset, kind + " correct scene")
	for level in ["near","medium","far"]:
		var part := model.find_child("*_"+level,true,false) as MeshInstance3D
		expect(part!=null, kind+" "+level)
		if part==null: continue
		var bounds := part.get_aabb()
		var limit := Vector3(row.footprint[0],row.hit_height,row.footprint[1])
		expect(AABB(Vector3(-limit.x,0,-limit.z),Vector3(2*limit.x,limit.y,2*limit.z)).grow(.001).encloses(bounds), kind+" "+level+" fits")
		expect(absf(bounds.position.y)<.001 and part.mesh.get_surface_count()<=2,kind+" grounded, two surfaces max")
	model.free()
	for turn in 4:
		var w := fixture()
		var b := w.place_building(kind,Vector2i(40,40),turn,true)
		expect(b!=null, kind+" placement "+str(turn))
		if b==null: continue
		var rect := Rect2i(b.tile,b.footprint())
		for t in b.entry_tiles():
			expect(w.walkable(t) and not rect.has_point(t) and rect.grow(1).has_point(t),kind+" clear access "+str(turn))

func construction(kind: String) -> void:
	var w := fixture()
	for good in w.Construction.cost(kind):
		w.stock[good] = w.Construction.cost(kind)[good]
	var b := w.place_building(kind,Vector2i(40,40),0)
	expect(b!=null and b.under_construction,kind+" paid placement")
	if b==null: return
	var guest := person(w,0)
	expect(not w.support.visit(w,guest,b,"latrine"),kind+" unavailable during construction")
	for i in [1,2]:
		var worker := person(w,i)
		expect(w.assign(worker,"Work",b.id),kind+" construction worker")
		worker.path.clear()
		worker.position = Definitions.tile_center(worker.work_tile)
	w.Construction.tick(w,b,w.Construction.duration(kind))
	expect(not b.under_construction and b.worker_capacity()==0,kind+" finishes without operating crew")
	expect(w.support.visit(w,guest,b,"latrine"),kind+" opens for service")

func capacity(kind: String) -> void:
	var w := fixture()
	var b := w.place_building(kind,Vector2i(40,40),0,true)
	var count: int = SLOTS[kind]
	for i in count:
		var s := person(w,i)
		expect(w.support.visit(w,s,b,"latrine"),kind+" reserve slot "+str(i+1))
	var overflow := person(w,count)
	expect(not w.support.visit(w,overflow,b,"latrine"),kind+" overflow refused")
	# Exercise real movement, including a full queue at each entrance.
	# Allow ten simulated minutes at 0.06 m/s, well under one 30-minute visit.
	for step in 300:
		w.advance(2)
		if w.settlers.filter(func(s):return s.inside_building==b.id).size()==count: break
	var inside := w.settlers.filter(func(s):return s.inside_building==b.id and s.combat.in_latrine).size()
	print(kind, " inside ", inside, "/", count, " after ", w.elapsed, " seconds")
	expect(inside==count,kind+" all stalls used concurrently")
	expect(w.support.reserved(WorldSnapshot.new(w),b)==count,kind+" inspector count")
	expect(w.command_move(w.settlers[0],Vector2i(36,48)),kind+" interrupt visit")
	expect(w.support.visit(w,overflow,b,"latrine"),kind+" reuse freed slot")
	overflow.position=Definitions.tile_center(overflow.need_target)
	w.support.service(w,overflow,20)
	var path := "/private/tmp/rebirth-sanitation-%d.json" % OS.get_process_id()
	expect(w.save_to(path)==OK,kind+" save")
	var loaded := WorldState.load_from(path)
	var restored := loaded.get_building(b.id)
	expect(loaded.support.reserved(loaded,restored)==count,kind+" load reservations")
	for s in loaded.settlers:
		if s.need_task!="latrine": continue
		expect(s.inside_building==b.id and s.combat.in_latrine and s.combat.visit_seconds>0,kind+" load visit in progress")
		loaded.support.service(loaded,s,1799.0-float(s.combat.visit_seconds))
		expect(s.combat.in_latrine,kind+" 30 minute timer")
	expect(restored.inventory_buffers.get("biowaste",0)==0,kind+" no early waste")
	for s in loaded.settlers:
		if s.need_task!="latrine": continue
		loaded.support.service(loaded,s,1)
		expect(s.inside_building<0 and not s.combat.in_latrine and s.need_task=="",kind+" leaves")
		expect(not loaded.support.visit(loaded,s,restored,"latrine"),kind+" one daily visit")
	expect(restored.inventory_buffers.get("biowaste",0)==count and loaded.support.reserved(loaded,restored)==0,kind+" waste and slot accounting")
	expect(loaded.settlers.all(func(s):return s.sleep_progress==0),kind+" visits do not count as sleep")
	w=fixture()
	b=w.place_building(kind,Vector2i(40,40),0,true)
	b.inventory_buffers.biowaste=999
	w.needs_enabled=true
	var first := person(w,1)
	w.support.auto_visit(w,first)
	expect(first.need_task=="latrine" and not w.support.visit(w,person(w,2),b,"latrine"),kind+" automatic visit reserves last waste unit")
	first.position=Definitions.tile_center(first.need_target)
	w.support.service(w,first,1800)
	expect(b.inventory_buffers.biowaste==1000 and not w.support.available(w,b),kind+" full local storage")

func _init() -> void:
	for kind in SLOTS:
		placements(kind)
		construction(kind)
		capacity(kind)
	print("SANITATION_TEST: %d checks, %d failures" % [checks,failures])
	quit(1 if failures else 0)
