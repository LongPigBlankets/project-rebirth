extends SceneTree
const Cheats=preload("res://scripts/cheats.gd")
var checks:=0
var failures:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)
func _init() -> void:
	var w:=WorldState.new()
	expect(Cheats.execute(w,"add wood 5").begins_with("Error:") and w.ground_goods.is_empty(),"Missing tent/bridge fails without spawning at an arbitrary location")
	w.create_map()
	w.needs_enabled=false
	var start_stock:=w.stock.duplicate()
	expect(Cheats.execute(w,"add hematite").begins_with("Added 1 Hematite"),"Omitted quantity defaults to one")
	var bridge_pile: Dictionary=w.ground_goods[-1]
	expect(bridge_pile.good=="hematite" and bridge_pile.quantity==1 and bridge_pile.cheat_spawned,"Hematite spawns as an explicitly marked pickup pile")
	expect(w.walkable(bridge_pile.cell) and not w.water_tiles.has(bridge_pile.cell) and bridge_pile.cell.distance_to(Vector2i(24,50))<5,"No tent: spawn on accessible dry ground beside bridge")
	var tent:=w.place_building("tent",Vector2i(42,40),0,true)
	expect(tent!=null,"Tent fixture places successfully")
	expect(Cheats.execute(w,"  ADD\tWOOD   5 ").begins_with("Added 5 Wood"),"Case and repeated whitespace normalize")
	var pile: Dictionary=w.ground_goods[-1]
	expect(pile.good=="wood" and pile.quantity==5 and pile.cell==tent.entrance_tile()+Vector2i.DOWN,"Explicit quantity spawns one pile in front of tent")
	var count:=w.ground_goods.size()
	Cheats.execute(w,"add wood 5")
	expect(w.ground_goods.size()==count and pile.quantity==10,"Repeated grants merge into one pile at the default spot")
	for input in ["basic_tools","basic tools",'"Basic Tools"',"basic-tools"]:
		expect(Cheats.execute(w,"add "+input+" 2").begins_with("Added 2 "+Definitions.GOODS.basic_tools.name),"ID/name alias: "+input)
	var old_name: String=Definitions.GOODS.hematite.name
	Definitions.GOODS.hematite.name="Red Ore"
	expect(Cheats.resolve_good("red ore")=="hematite" and Cheats.resolve_good("hematite")=="hematite","Internal ID and actual catalogue name resolve separately")
	Definitions.GOODS.hematite.name=old_name
	for input in ["add","add wood 0","add wood -1","add wood 1.5","add wood many","add wood 1000001","add wood 9999999999999999999999","add missing_good 5","add wood 5; unlock all","add wood 5 6","add 5"]:
		var before:=JSON.stringify(w.ground_goods)
		expect(Cheats.execute(w,input).begins_with("Error:"),"Invalid command rejected: "+input)
		expect(JSON.stringify(w.ground_goods)==before,"Failed command does not mutate piles")
	expect(not w.research.cheat_unlock_all and w.stock==start_stock and w.goods_history.is_empty(),"Grants do not unlock research, change stored stock or fabricate production")
	expect(Cheats.execute(w,"help").contains("add <good ID or name> [quantity]"),"Help documents the new syntax")
	# All catalogue goods, including normally uncarryable inputs, are pickable.
	for good in Definitions.GOODS:
		if Definitions.building_only(good):
			expect(Cheats.execute(w,"add "+good+" 5").begins_with("Error:"),"Building-only good cannot become a cheat pile: "+good)
			continue
		expect(Cheats.execute(w,"add "+good+" 5").begins_with("Added 5"),"Every known good can be spawned: "+good)
		var found:=false
		for p in w.ground_goods:
			if p.good==good and p.cell==pile.cell and p.cheat_spawned: found=true
		expect(found,"Spawn exists for "+good)
	var iron: Dictionary={}
	for p in w.ground_goods:
		if p.good=="iron": iron=p
	var s: SettlerData=w.settlers[0]
	w._empty_hands(s)
	expect(s.can_carry("iron"),"Iron is haulable in the graded-tools catalogue")
	expect(w.assign_pickup(s,iron.id),"Settler can be ordered to pick cheat iron")
	s.position=Definitions.tile_center(iron.cell)
	s.path.clear()
	w._loose_tick(s)
	expect(s.carried_good=="iron" and s.carried_amount==2 and s.cheat_cargo and iron.quantity==3,"Pickup respects two-unit capacity and leaves remainder")
	expect(s.manual_wait and s.job=="Idle","Manual pickup waits for further instructions")
	expect(not w.can_recover("coal") and not w.assign(s,"coal"),"Cheat cargo does not enable locked resource extraction")
	var save_path: String="/private/tmp/rebirth-add-cheat-save.json"
	expect(w.save_to(save_path)==OK,"Spawned piles save")
	var loaded:=WorldState.load_from(save_path)
	var restored: SettlerData=loaded.settlers[0]
	expect(restored.cheat_cargo and restored.carried_good=="iron" and restored.carried_amount==2,"Cheat cargo survives loading without disappearing")
	expect(loaded.ground_goods[iron.id].cheat_spawned and loaded.ground_goods[iron.id].quantity==3,"Unsupported loose cheat goods survive loading")
	var storage:=w.place_building("storage",Vector2i(43,54),0,true)
	expect(w.assign(s,"Work",storage.id),"Carried cheat goods can be delivered to storage")
	s.path.clear()
	s.position=Definitions.tile_center(storage.entrance_tile())
	w._loose_tick(s)
	expect(w.stock.iron==2 and s.carried_amount==0 and not s.cheat_cargo,"Delivery conserves items and clears temporary cheat cargo flag")
	expect(w.goods_history.is_empty(),"Cheat pickup/delivery never counts as production")
	for other in w.settlers: other.manual_wait=true
	s.manual_wait=false
	s.job="Idle"
	w.Priorities.update(w,s)
	expect(s.job=="Pickup","Idle hauling sees spawned piles")
	var session:=SimulationSession.new(w)
	expect(not session.submit("cheat",{"command":"add wood nope"}).ok,"Command boundary reports validation failure")
	expect(session.submit("cheat",{"command":"add hematite 2"}).ok,"Command boundary publishes successful add")
	expect(session.snapshot.goods_report.hematite.quantity==w.GoodsAccounting.report(w).hematite.quantity,"Spawn is immediately present in the published inventory")
	# All four tent orientations select the front, not a blocked footprint.
	for rotation in range(4):
		var small:=WorldState.new()
		var shelter:=small.place_building("tent",Vector2i(50,50),rotation,true)
		var outward: Vector2i=[Vector2i.DOWN,Vector2i.RIGHT,Vector2i.UP,Vector2i.LEFT][rotation]
		expect(Cheats.spawn_location(small).tile==shelter.entrance_tile()+outward,"Spawn follows rotated tent entrance")
		var first: Vector2i=Cheats.spawn_location(small).tile
		small.navigation.set_point_solid(first,true)
		expect(Cheats.spawn_location(small).tile!=first,"Blocked front tile uses nearby walkable ground")
	print("ADD_CHEAT_TESTS: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
