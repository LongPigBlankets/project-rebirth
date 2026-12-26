extends SceneTree
const Needs=preload("res://scripts/settler_needs.gd")
var checks:=0
var failures:=0
func expect(ok: bool,message: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(message)
func _init() -> void:
	var w:=WorldState.new()
	w.create_map()
	expect(not w.ground_goods.any(func(p): return p.cell==Vector2i(2,2)) and w.caches[0].contents[0].qty==20,"NW cache contains 20 hidden broken tools")
	expect(w.settlers[0].skills.mechanical==1,"Ada has Mechanical skill")
	w=WorldState.new()
	var s:=SettlerData.new()
	w.settlers.append(s)
	s.manual_wait=true
	Needs.advance(w,s,10800)
	expect(is_equal_approx(s.food_seconds/86400.0,0.875),"Food decreases linearly over 24h")
	expect(is_equal_approx(s.water_seconds/21600.0,0.5),"Water decreases linearly over 6h")
	expect(is_equal_approx(s.sleep_seconds/86400.0,0.875) and s.fear==0,"Sleep decreases over 24h; fear stays zero")
	w.stock.bottles=1
	var water_store:=w.place_building("storage",Vector2i(10,10),0,true)
	water_store.inventory_buffers.water=20
	s.position=Definitions.tile_center(water_store.entrance_tile())
	expect(Needs.equip_water(w,s),"Automatically fills bottle from water")
	expect(w.stock.bottles==0 and w.stock.water==19 and s.water_seconds==86400,"Bottle hydration lasts 24h and consumes stock")
	Needs.advance(w,s,84600)
	w.elapsed=84600
	Needs.advance(w,s,1799)
	expect(s.bottle=="bottled_water" and s.water_seconds==1800 and s.need_drain==1799,"Bottle lasts until the last half-hour boundary")
	w.elapsed=86399
	Needs.advance(w,s,1)
	w.elapsed=86400
	expect(s.bottle=="bottles" and s.water_seconds==0,"Bottle becomes empty at expiry")
	expect(Needs.equip_water(w,s) and w.stock.water==18 and w.stock.bottles==0,"Empty bottle refills without duplicating bottle")
	s.position=Definitions.tile_center(w.depot)+Vector3(20,0,0)
	s.job="wood"
	s.food_seconds=0
	s.sleep_seconds=86400 # Isolate hunger from the earlier bottle-expiry clock.
	Needs.begin(w,s)
	expect(s.need_task=="food" and s.job=="Needs" and w.stock.berries==49 and s.meal_good=="berries" and w.GoodsAccounting.report(w).berries.consumed==0,"Hunger reserves food but consumption waits for arrival")
	s.position=Definitions.tile_center(s.need_target)
	s.path.clear()
	Needs.service(w,s)
	expect(s.eating and s.food_seconds==0 and s.eating_until==88200,"Meal lasts thirty minutes on a half-hour start")
	w.elapsed=s.eating_until
	Needs.service(w,s)
	expect(s.job=="wood" and s.need_task.is_empty() and w.stock.berries==49 and s.food_seconds==86400,"Meal consumes exactly one unit and restores assignment")
	w.needs_enabled=false
	w.research.record("tools_produced",5)
	w.stock.tool=1
	w._add_resource("scrap",Vector2i(55,53),3)
	w.rebuild_navigation()
	expect(w.assign_resource(s,0) and s.need_task=="tool","Mining assignment first fetches a Basic Tool")
	w.save_to("/tmp/rebirth-pending-tool.json")
	var tool_loaded:=WorldState.load_from("/tmp/rebirth-pending-tool.json")
	expect(tool_loaded.settlers[0].need_task=="tool" and tool_loaded.settlers[0].suspended_task.preferred==0 and not tool_loaded.settlers[0].path.is_empty(),"Pending tool trip and exact deposit target survive reload")
	s.position=Definitions.tile_center(s.need_target)
	s.path.clear()
	Needs.service(w,s)
	expect(s.basic_tool and w.stock.tool==0 and s.job=="scrap" and s.preferred_resource_id==0,"Tool equipped once and exact deposit assignment restored")
	w=WorldState.new()
	w.needs_enabled=false
	var b:=w.place_building("workshop",Vector2i(10,10),0,true)
	s=SettlerData.new()
	s.id=1
	s.position=Definitions.tile_center(b.work_tiles()[0])
	w.settlers.append(s)
	w.stock.broken_tools=12
	expect(w.set_recipe(b,"repair_tools"),"Workshop exposes repairs")
	w.assign(s,"Work",b.id)
	s.path.clear()
	w._production_tick(b)
	expect(b.progress==0,"Unskilled settlers cannot repair tools")
	s.skills.mechanical=1
	for run in range(2):
		b.progress=Definitions.WORK_CYCLE_SECONDS-Definitions.TICK
		w._production_tick(b)
	expect(w.stock.tool==6 and w.stock.broken_tools==0,"Two repairs turn 12 broken tools into 6 tools")
	expect(w.research.unlocked("digging_mining") and w.can_recover("broken_glass"),"Producing five tools unlocks both recovery jobs")
	var kiln:=w.place_building("kiln",Vector2i(20,20),0,true)
	const MELT:="order_molten_glass_1_0a7a2563fb97"
	const POUR:="order_glass_1_bc28ee1eceed"
	expect(not w.set_recipe(kiln,MELT),"Glass recipe locked before milestone")
	w.research.record("broken_glass",20)
	expect(w.set_recipe(kiln,MELT),"Gathering twenty shards unlocks glass")
	expect(not w.recipe_unlocked("order_molten_glass_1_ab070c896ea6"),"Sand makes no glass at the start")
	w.assign(s,"Work",kiln.id)
	s.position=Definitions.tile_center(kiln.work_tiles()[0])
	s.path.clear()
	w.stock.broken_glass=12
	kiln.progress=3600-Definitions.TICK
	w._production_tick(kiln)
	expect(w.stock.broken_glass==12 and kiln.batches==0,"A cold kiln melts nothing: "+kiln.status)
	kiln.inventory_buffers["heat@2"]=1.
	kiln.progress=3600-Definitions.TICK
	w._production_tick(kiln)
	expect(w.stock.broken_glass==0 and w.production_state.get("molten_glass",0)==2,"Twelve shards and Medium heat melt into two: "+kiln.status)
	expect(w.set_recipe(kiln,POUR),"The kiln pours it")
	kiln.progress=3600-Definitions.TICK
	w._production_tick(kiln)
	expect(w.stock.glass==2 and w.production_state.molten_glass==0,"Two molten make two Glass: "+kiln.status)
	w.record_product("glass",7); expect(not w.recipe_unlocked("order_molten_glass_1_ab070c896ea6"),"Nine Glass are not enough")
	w.record_product("glass",1); expect(w.recipe_unlocked("order_molten_glass_1_ab070c896ea6"),"Ten Glass open the way to sand")
	w.stock.glass=0
	var elapsed_kiln:=w.research.progress("kiln_seconds")
	w._production_tick(kiln)
	expect(w.research.progress("kiln_seconds")==elapsed_kiln,"Input-starved kiln adds no research time")
	w.research.record("kiln_seconds",259200-elapsed_kiln)
	expect(w.set_recipe(kiln,"smelt_scrap"),"Three operating days unlock scrap smelting")
	w.stock.scrap=3
	kiln.progress=Definitions.WORK_CYCLE_SECONDS-Definitions.TICK
	w._production_tick(kiln)
	expect(w.stock.scrap==0 and w.stock.iron==1 and w.stock.waste_metal==1,"Scrap produces iron and stored waste at requested ratio")
	expect(not s.can_carry("waste_metal"),"Waste is storage-only")
	w.assign(s,"Work",b.id)
	s.position=Definitions.tile_center(b.work_tiles()[0])
	s.path.clear()
	w.stock.scrap=8; w.stock.wood=2
	for id in ["scrap_tools","make_bottles","bottle_water"]:
		w.stock.glass=3
		w.set_recipe(b,id)
		b.progress=Definitions.RECIPES[id].duration-Definitions.TICK
		w._production_tick(b)
	expect(w.stock.tool==10 and w.stock.scrap==0 and w.stock.iron==1,"Eight scrap and two wood make four Tools")
	expect(w.stock.bottled_water==1 and w.stock.bottles==0,"Workshop produces bottle then bottled water")
	w.needs_enabled=true
	s.sleep_seconds=0
	s.water_seconds=86400
	var tent:=w.place_building("tent",Vector2i(30,30),0,true)
	Needs.begin(w,s)
	s.position=Definitions.tile_center(tent.entrance_tile())
	s.path.clear()
	Needs.service(w,s)
	expect(s.activity=="Sleeping" and w.is_warm(s),"Exhaustion returns to a warm tent")
	Needs.advance(w,s,28800)
	Needs.service(w,s)
	expect(s.sleep_seconds==86400 and s.workplace_id==b.id,"Eight-hour sleep restores sleep meter and workplace")
	var path:="/tmp/rebirth-tools-needs-save.json"
	w.save_to(path)
	var loaded:=WorldState.load_from(path)
	expect(loaded!=null and loaded.stock.waste_metal==1 and loaded.research.unlocked("scrap_smelting"),"New economy survives save/load")
	var null_person:=SettlerData.from_dict({"food_seconds":null,"water_capacity":null,"bottle":null,"skills":null,"suspended_task":null})
	expect(null_person.food_seconds==86400 and null_person.water_capacity>0,"Null new fields remain safe")
	w=WorldState.new()
	w.create_map()
	w.needs_enabled=false
	w.settlers.resize(1)
	s=w.settlers[0]
	w._empty_hands(s)
	s.position=Definitions.tile_center(Vector2i(2,2))
	s.skills.exploration=1
	w.Access.discover(w)
	var tools:=w.ground_goods.filter(func(p): return p.cell==Vector2i(2,2) and p.good=="broken_tools")
	expect(tools.size()==1 and w.assign_pickup(s,tools[0].id),"NW cache can be picked up")
	w.advance(60)
	expect(s.carried_good=="broken_tools" and s.carried_amount==2 and w.caches[0].contents[0].qty==18,"Cache pickup keeps authoritative contents synchronized")
	w.save_to("/tmp/rebirth-cache-save.json")
	loaded=WorldState.load_from("/tmp/rebirth-cache-save.json")
	expect(loaded.ground_goods.size()==w.ground_goods.size() and loaded.ground_goods[tools[0].id].quantity==18 and loaded.caches.size()==w.caches.size(),"Loading neither duplicates nor refills the cache")
	print("TOOLS_NEEDS_TESTS: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
