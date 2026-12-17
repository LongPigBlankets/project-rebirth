extends SceneTree
const Cheats=preload("res://scripts/cheats.gd")
var checks:=0
var failures:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)
func person(w: WorldState,id: int,tile: Vector2i) -> SettlerData:
	var s:=SettlerData.new()
	s.id=id
	s.position=Definitions.tile_center(tile)
	w.settlers.append(s)
	return s
func _init() -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	var workshop:=w.place_building("workshop",Vector2i(10,10),0,true)
	var storage:=w.place_building("storage",Vector2i(20,20),0,true)
	var worker:=person(w,100,workshop.work_tiles()[0])
	w.assign(worker,"Work",workshop.id)
	worker.path.clear()
	w.set_recipe(workshop,"make_bottles")
	w.stock.glass=63
	w.stock.water=200
	storage.inventory_buffers.water=200
	for i in range(20):
		workshop.progress=28800-60
		w._production_tick(workshop)
		expect(w.stock.bottles==1,"Workshop makes one small container before equipment uptake")
		var s:=person(w,200+i,storage.entrance_tile())
		expect(w.Needs.equip_water(w,s),"Settler takes and fills manufactured bottle")
		expect(w.stock.bottles==0 and w.carried_bottles().y==i+1,"Container remains accounted for when storage shows zero")
	workshop.progress=28800-60
	w._production_tick(workshop)
	expect(w.stock.glass==0 and w.stock.bottles==1 and workshop.stats.recipe_runs.make_bottles==21,"63 glass makes 21 small containers with no missing output")
	w.set_recipe(workshop,"bottle_water")
	workshop.progress=28800-60
	w._production_tick(workshop)
	expect(w.stock.bottles==0 and w.stock.bottled_water==1 and w.carried_bottles().y==20,"Bottling recipe fills the twenty-first container")
	workshop.progress=14400
	expect(is_equal_approx(w.recipe_progress(workshop),0.5),"Recipe progress reports fifty percent")
	workshop.progress=0
	expect(w.recipe_progress(workshop)==0,"Progress resets after completion or recipe change")
	# Focused excavation descends one selected square, then stops at two metres.
	var dig:=w.place_building("digsite",Vector2i(69,56),0,true)
	w.assign(worker,"Work",dig.id)
	worker.position=Definitions.tile_center(worker.work_tile)
	worker.path.clear()
	expect(w.frontier.focus_plot(37),"Can choose a specific one-metre plot")
	for i in range(3):
		dig.progress=28800-60
		w._production_tick(dig)
	expect(w.frontier.depths[37]==2,"Focused Dig stops at two metres")
	var other_volume:=0
	for i in range(100):
		if i!=37: other_volume+=w.frontier.depths[i]
	expect(other_volume==0,"Focused digging does not strip other plots")
	expect(not w.frontier.focus_plot(100),"Invalid plot selection is rejected")
	dig.progress=14400
	expect(w.recipe_progress(dig)==0.5,"Digsite meter uses shared shift progress")
	w.Needs.interrupt(w,worker,"sleep")
	expect(w.recipe_progress(dig)==0.5,"Progress remains visible while assigned worker sleeps")
	w.save_to("/private/tmp/rebirth-production-features-save.json")
	var loaded:=WorldState.load_from("/private/tmp/rebirth-production-features-save.json")
	expect(loaded.frontier.focused_plot==37,"Focused plot survives save/load")
	expect(loaded.carried_bottles().y==20 and loaded.stock.bottled_water==1,"Personal containers and bottled water survive save/load")
	# Simulate deposit recovery separately from the 20 settlers sharing one storage entrance.
	w=WorldState.new()
	w.needs_enabled=false
	w._add_resource("berries",Vector2i(30,30),5)
	w.rebuild_navigation()
	var r: Dictionary=w.resources[0]
	w.advance(86400)
	expect(r.quantity>5,"Active renewable deposit still replenishes before exhaustion")
	r.quantity=0.25
	w.advance(60)
	expect(r.exhausted and r.quantity==0 and w.walkable(r.cell),"Exhaustion latches and releases the occupied map tile")
	w.advance(86400)
	expect(r.quantity==0,"Renewable deposit does not reappear after exhaustion")
	w.save_to("/private/tmp/rebirth-production-features-save.json")
	loaded=WorldState.load_from("/private/tmp/rebirth-production-features-save.json")
	loaded.advance(86400)
	expect(loaded.resources[0].exhausted and loaded.resources[0].quantity==0,"Permanent depletion survives save/load")
	# Cheats are allowlisted and do not falsify earned milestone counters.
	w=WorldState.new()
	var stock:=w.stock.duplicate()
	expect(Cheats.execute(w,"unlock all; anything").begins_with("Unknown") and not w.research.cheat_unlock_all,"Terminal never executes arbitrary expressions or shell commands")
	expect(Cheats.execute(w,"  UNLOCK   ALL  ").begins_with("All research"),"Cheat accepts normalized spacing and case")
	for topic in w.Research.TOPICS: expect(w.research.unlocked(topic),"Every research topic is unlocked")
	expect(w.stock==stock and w.research.extracted.is_empty(),"Cheat grants no goods or fabricated progress")
	w.save_to("/private/tmp/rebirth-cheats-save.json")
	loaded=WorldState.load_from("/private/tmp/rebirth-cheats-save.json")
	expect(loaded.research.cheat_unlock_all and loaded.research.unlocked("basic_furnace"),"Research cheat persists with settlement")
	print("PRODUCTION_UI_FEATURES_TESTS: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
