extends SceneTree
const Ledger=preload("res://scripts/goods_accounting.gd")
var checks:=0
var failures:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)
func worker(w: WorldState,b: BuildingData) -> SettlerData:
	var s:=SettlerData.new()
	s.id=100+w.settlers.size()
	s.position=Definitions.tile_center(b.work_tiles()[0] if not b.work_tiles().is_empty() else b.entrance_tile())
	w.settlers.append(s)
	w.assign(s,"Work",b.id)
	s.path.clear()
	return s
func _init() -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	var dig:=w.place_building("digsite",Vector2i(69,56),0,true)
	var miner:=worker(w,dig)
	miner.basic_tool=true
	w.frontier.depths[0]=2
	w.set_recipe(dig,"mine_hematite")
	miner.task_progress=3600-60
	w._production_tick(dig)
	var report:=Ledger.report(w)
	expect(report.hematite.quantity==6 and report.hematite.produced==6 and report.hematite.locations["Loose on ground"]==6,"Mined hematite is immediately visible outside storage")
	expect(report.hematite.grades["1"].quantity==6,"Hematite has its own grade row")
	var store:=w.place_building("storage",Vector2i(20,20),0,true)
	var hauler:=worker(w,store)
	expect(w.assign_pickup(hauler,0),"Settlers can pick up mined hematite")
	hauler.path.clear()
	hauler.position=Definitions.tile_center(w.ground_goods[0].cell)
	w._loose_tick(hauler)
	report=Ledger.report(w)
	expect(hauler.carried_good=="hematite" and report.hematite.quantity==6 and report.hematite.produced==6,"Pickup conserves ore and never double counts extraction")
	var load:=hauler.carried_amount
	hauler.job="Haul"
	hauler.workplace_id=store.id
	hauler.position=Definitions.tile_center(store.entrance_tile())
	w._loose_tick(hauler)
	report=Ledger.report(w)
	expect(load>0 and w.stock.hematite==load and report.hematite.quantity==6 and report.hematite.produced==6,"Delivery conserves quantity and daily production")
	var workshop:=w.place_building("workshop",Vector2i(40,40),0,true)
	var mechanic:=worker(w,workshop)
	mechanic.skills.mechanical=1
	w.stock.broken_tools=6
	w.set_recipe(workshop,"repair_tools")
	workshop.progress=Definitions.RECIPES.repair_tools.duration-60
	w._production_tick(workshop)
	report=Ledger.report(w)
	expect(report.broken_tools.consumed==6 and report.tool.produced==3,"Repair counts six inputs and three outputs")
	w.stock.tool-=3
	mechanic.basic_tool=true
	expect(Ledger.report(w).tool.quantity==2 and Ledger.report(w).tool.consumed==0,"Equipped tools include miner and mechanic; uptake is not consumption")
	w.stock.glass=3
	w.set_recipe(workshop,"make_bottles")
	workshop.progress=28800-60
	w._production_tick(workshop)
	report=Ledger.report(w)
	expect(report.glass.consumed==3 and report.bottles.produced==1 and report.bottles.quantity==1,"Bottle manufacture recorded before settlers take output")
	store.inventory_buffers.water=4
	w.stock.water=4
	mechanic.position=Definitions.tile_center(store.entrance_tile())
	mechanic.path.clear()
	expect(w.Needs.equip_water(w,mechanic),"Settler fills a bottle at storage")
	report=Ledger.report(w)
	expect(report.water.quantity==3 and report.water.consumed==1,"Physical storage mirror not double counted")
	expect(report.bottled_water.quantity==1 and report.bottled_water.produced==1 and report.bottles.consumed==1,"Filling a bottle records conversion, preserves personal inventory")
	w.needs_enabled=true
	w.Needs.advance(w,mechanic,86400)
	report=Ledger.report(w)
	expect(report.bottled_water.consumed==1 and report.bottles.quantity==1 and report.bottles.produced==2,"Drinking returns an empty bottle and records actual use")
	# Extraction and eating are real flows; hauling/equipment are not.
	w=WorldState.new()
	w.needs_enabled=false
	w._add_resource("berries",Vector2i(10,10),6)
	var gatherer:=SettlerData.new()
	w.settlers.append(gatherer)
	gatherer.job="berries"
	gatherer.resource_id=0
	gatherer.work_tile=Vector2i(10,11)
	gatherer.position=Definitions.tile_center(gatherer.work_tile)
	gatherer.task_progress=Definitions.GATHER_CYCLE_SECONDS-60
	w._gather_tick(gatherer)
	expect(Ledger.report(w).berries.produced==SettlerData.CARRY_CAPACITY,"Gathered food records production at extraction")
	gatherer.carried_amount=0
	gatherer.position=Definitions.tile_center(w.depot)
	gatherer.need_task="food"
	gatherer.need_target=w.depot
	w.Needs.service(w,gatherer)
	expect(Ledger.report(w).berries.consumed==1,"Settler meal records food consumption")
	w.research.cheat_unlock_all=true
	w.stock.brick=50
	var furnace:=w.place_building("furnace",Vector2i(20,20),0)
	var second:=w.place_building("furnace",Vector2i(10,20),0)
	expect(Ledger.report(w).brick.consumed==30,"Furnace construction records brick use")
	furnace.under_construction=false
	second.under_construction=false
	for site in [furnace,second]: preload("res://tests/steel_line.gd").stoke(site)
	var metallurgist:=worker(w,furnace)
	metallurgist.skills.metallurgy=1
	w.stock.hematite=12
	w.set_recipe(furnace,"preheat_hematite")
	furnace.progress=3600-60
	w._production_tick(furnace)
	report=Ledger.report(w)
	expect(report.hematite.consumed==12 and report.molten_hematite.quantity==12 and report.molten_hematite.produced==12,"Furnace-local molten outputs are included")
	for i in range(60): w.frontier.tick(w)
	report=Ledger.report(w)
	expect(is_equal_approx(report.molten_hematite.quantity,12) and report.molten_hematite.produced==12 and report.molten_hematite.consumed==0,"Stored molten material does not add production or consumption")
	var cart: Dictionary=w.Carts.create(w,w.depot)
	metallurgist.position=Definitions.tile_center(w.depot)
	metallurgist.cart_id=cart.id
	w.stock["diesel@2"]=1
	w.Carts.driving_budget(w,metallurgist,10)
	w.Carts.driving_budget(w,metallurgist,10)
	expect(Ledger.report(w).diesel.consumed==1,"Fuel charged once when loaded, not on each driving update")
	cart.cargo.hematite=5
	expect(Ledger.report(w).hematite.quantity==5 and Ledger.report(w).motorised_cart.quantity==1,"Cart cargo and deployed cart remain visible")
	# Independent grade accounting and exact rolling cutoff, not a calendar-day reset.
	w=WorldState.new()
	w.elapsed=100
	Ledger.record(w,"hematite",2,0,1)
	Ledger.record(w,"hematite",4,1,2)
	Ledger.record(w,"hematite",1,0,2)
	expect(w.goods_history.size()==2,"Simultaneous workers coalesce per good/grade")
	report=Ledger.report(w)
	expect(report.hematite.produced==7 and report.hematite.grades["2"].produced==5,"Parent sums distinct grade activity")
	w.elapsed=86499
	Ledger.prune(w)
	expect(Ledger.report(w).hematite.produced==7,"Events remain until exactly 24 hours old")
	w.elapsed=86500
	Ledger.prune(w)
	expect(Ledger.report(w).hematite.produced==0 and w.goods_history.is_empty(),"24-hour cutoff expires events and releases history")
	Ledger.record(w,"iron",1.5,0.25)
	expect(w.save_to("/private/tmp/rebirth-goods-accounting.json")==OK,"Accounting save succeeds")
	var loaded:=WorldState.load_from("/private/tmp/rebirth-goods-accounting.json")
	expect(Ledger.report(loaded).iron.produced==1.5 and Ledger.report(loaded).iron.consumed==0.25,"Fractional ledger activity survives save/load")
	Ledger.restore(loaded,null)
	expect(loaded.goods_history.is_empty() and loaded.goods_totals.is_empty(),"Old/null save history starts safely at zero")
	Ledger.restore(loaded,[null,{},[],[INF,"iron:1",1,1],[0,"unknown:1",1,1]])
	expect(loaded.goods_history.is_empty(),"Malformed history is ignored")
	Ledger.record(w,"iron",NAN,0)
	expect(w.goods_history.size()==1,"Invalid numeric events cannot poison totals")
	var snapshot:=WorldSnapshot.new(w)
	expect(snapshot.goods_report.is_read_only() and snapshot.goods_report.iron.is_read_only(),"UI gets immutable summary")
	expect(snapshot._query.goods_history.is_empty(),"History is not cloned into presentation snapshots")
	var before: float=snapshot.goods_report.iron.produced
	Ledger.record(w,"iron",2,0)
	expect(snapshot.goods_report.iron.produced==before,"Published report cannot change behind the UI")
	print("GOODS_ACCOUNTING_TESTS: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
