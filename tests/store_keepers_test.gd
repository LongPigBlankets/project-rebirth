extends SceneTree
## Storekeepers: a Liquid Storage kept full from the river, water carried out, goods brought in and given out.
const HOUR:=60
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func fresh(map:=false) -> WorldState:
	var w:=WorldState.new()
	if map: w.create_map(7)
	w.needs_enabled=false; w.research.cheat_unlock_all=true
	for token in w.stock: w.stock[token]=0.
	w.ground_goods.clear(); return w
func person(w,tile:Vector2i) -> SettlerData:
	var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.position=Definitions.tile_center(tile); w.settlers.append(s); return s
func run_for(w,hours:float,each:=Callable()) -> void:
	for i in roundi(hours*HOUR):
		w.advance(60.)
		if each.is_valid(): each.call()
func _init() -> void: run.call_deferred()
func run() -> void:
	create_timer(65.).timeout.connect(func(): print("STOPPED"); quit(1))
	rules(); river(); water_out(); bring_in(); give_out(); sites(); needs()
	print("STORE_KEEPERS_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
func rules() -> void:
	var w:=fresh(); var K=w.Keepers
	for kind in Definitions.KEPT_STORES:
		expect(Definitions.BUILDING_TYPES.has(kind) and Definitions.worker_slots(kind)==0 and K.keeps(kind),kind+" works by itself and may have keepers")
	var store:=w.place_building("liquid_storage_g1",Vector2i(60,114),0,true); expect(store.worker_capacity()==2 and K.duty(store)==K.FILL,"Two places, to keep it full")
	expect(K.set_duty(store,"give") and not K.set_duty(store,"burn") and not K.set_duty(store,"give","coal"),"Only its own duties and goods")
	var heap:=w.place_building("loose_store_g1",Vector2i(70,114),0,true); heap.stats.loose_good="slag"; expect(K.takes(heap,"slag") and not K.takes(heap,"coal"),"A Loose Store takes its good")
	var a:=person(w,Vector2i(60,120)); var b:=person(w,Vector2i(61,120)); var c:=person(w,Vector2i(62,120))
	var session=preload("res://scripts/simulation_session.gd")
	expect(w.assign(a,"Keep",store.id) and w.assign(b,"Work",store.id) and not w.assign(c,"Keep",store.id),"Two may, a third may not"); expect(a.job=="Work" and a.workplace_id==store.id,"It is ordinary work")
	c.carried_good="slag"; c.carried_amount=2; expect(w.assign(c,"Work",heap.id) and c.job=="Haul","With goods in hand, a store is where they go"); expect(w.assign(c,"Keep",heap.id) and c.job=="Work","Unless it is to be their job")
	run_for(w,.3); expect(w.stock.slag==2. and c.carried_amount==0 and c.workplace_id==heap.id,"Then they put it in and stay")
	expect("Nothing to fetch" in c.activity,"And wait: "+c.activity)
func bank_place(w,kind:String) -> BuildingData:
	var banks:Array=w.river_banks.duplicate(); banks.sort_custom(func(p,q): return p.distance_squared_to(Vector2i(60,108))<q.distance_squared_to(Vector2i(60,108)))
	for bank in banks.slice(0,400):
		for off in [Vector2i(25,0),Vector2i(-25,0),Vector2i(0,25),Vector2i(0,-25),Vector2i(12,0),Vector2i(-12,0)]:
			if w.placement_error(kind,bank+off,0,-1,true).is_empty():
				var b:BuildingData=w.place_building(kind,bank+off,0,true)
				if b!=null and w.navigation.can_reach(bank,b.entrance_tile()): return b
				w.buildings.erase(b); w.rebuild_navigation()
	return null
func river() -> void:
	var w:=fresh(true); w.settlers.clear(); var store:=bank_place(w,"liquid_storage_g1"); expect(store!=null,"A place by the river")
	if store==null: return
	run_for(w,1.); expect(float(store.inventory_buffers.get("water",0))==0.,"Alone it stays empty")
	var s:=person(w,store.entrance_tile()); expect(w.assign(s,"Keep",store.id),"A keeper"); var seen:={}; var most:=[0]
	run_for(w,6.,func(): seen[s.activity.get_slice(" ",0)]=true; most[0]=maxi(most[0],s.carried_amount))
	var held:=float(store.inventory_buffers.water); expect(held>=12.,"Water from the river: %.0f in 6 h"%held); expect(most[0]==6,"A barrow's load each time")
	expect(seen.has("Fetching") and seen.has("Bringing"),str(seen.keys())); expect(is_equal_approx(w.GoodsAccounting.report(w).water.produced,held+s.carried_amount),"The ledger shows it")
	print("river keeper: %.1f L an hour"%(held/6.))
	store.inventory_buffers.water=496.; s.carried_amount=0; run_for(w,5.); expect(float(store.inventory_buffers.water)==500. and s.carried_amount<=2,"Never over the brim: %s"%store.inventory_buffers.water); expect("full" in s.activity,s.activity)
	# Their load survives saving.
	s.carried_good="water"; s.carried_amount=6; var again:=SettlerData.from_dict(s.to_dict()); expect(again.carried_amount==6 and again.workplace_id==store.id,"Saved with a full load"); w.assign(s,"Idle"); expect(s.auto_task=="","Off duty")
func water_out() -> void:
	var w:=fresh(); var store:=w.place_building("liquid_storage_g1",Vector2i(60,114),0,true); var tank:=w.place_building("coolant_tank_g1",Vector2i(75,114),0,true); var house:=w.place_building("storage",Vector2i(60,125),0,true)
	store.inventory_buffers.water=300.; tank.inventory_buffers.water=490.; var s:=person(w,store.entrance_tile()); w.Keepers.set_duty(store,"give"); tank.priority=1; w.assign(s,"Keep",store.id)
	run_for(w,2.); expect(float(tank.inventory_buffers.water)==500.,"The urgent tank first: %s"%tank.inventory_buffers.water)
	run_for(w,8.); expect(w.stock.water==100. and float(house.inventory_buffers.water)==100.,"Then drinking water: %s"%w.stock.water)
	expect(is_equal_approx(float(store.inventory_buffers.water)+s.carried_amount,190.),"None is lost: %s"%store.inventory_buffers.water); expect("Nobody needs" in s.activity,s.activity)
func bring_in() -> void:
	var w:=fresh(); var heap:=w.place_building("loose_store_g1",Vector2i(60,114),0,true); w.Industry.Loose.set_good(heap,"coal")
	w.drop_goods("coal",9,Vector2i(70,116)); w.drop_goods("coal",6,Vector2i(76,125)); w.drop_goods("wood",5,Vector2i(66,116)); var kiln:=w.place_building("kiln",Vector2i(78,125),0,true); kiln.priority=1
	var s:=person(w,heap.entrance_tile()); w.assign(s,"Keep",heap.id); var first:=[Vector2i.ZERO]
	run_for(w,2.,func(): if first[0]==Vector2i.ZERO and s.loose_target>=0: first[0]=w.ground_goods[s.loose_target].cell)
	expect(first[0]==Vector2i(76,125),"The pile beside the priority 1 building goes first: %s"%first[0]); expect(w.stock.coal==15.,"All the coal is in: %s"%w.stock.coal); expect(w.stock.wood==0.,"The wood is not its business")
	expect("Nothing" in s.activity and s.position.distance_to(Definitions.tile_center(s.work_tile))<1.2,"Then they wait at the store")
	var yard:=w.place_building("mixed_store_g1",Vector2i(60,125),0,true); var t:=person(w,yard.entrance_tile()); w.assign(t,"Keep",yard.id); run_for(w,1.); expect(w.stock.wood==5.,"A Mixed Storage takes the wood")
func give_out() -> void:
	var w:=fresh(); var heap:=w.place_building("loose_store_g1",Vector2i(60,114),0,true); w.Industry.Loose.set_good(heap,"coal"); w.stock.coal=100.; w.Keepers.set_duty(heap,"give")
	var s:=person(w,heap.entrance_tile()); w.assign(s,"Keep",heap.id); run_for(w,.2); expect("Nobody" in s.activity,s.activity)
	var cart:Dictionary=w.Carts.create(w,Vector2i(63,121),"pickup"); cart.mode="manual"; var far:Dictionary=w.Carts.create(w,Vector2i(85,140),"pickup"); far.mode="manual"
	run_for(w,4.); var got:=int(cart.cargo.get("coal",0)); expect(got==w.Industry.Loose.full_load(w,cart,"coal"),"The parked pickup is filled: %d"%got); expect(far.cargo.is_empty(),"A far one is not"); expect(is_equal_approx(w.stock.coal+got+s.carried_amount,100.),"No coal lost or made")
	var pallets:=w.place_building("pallet_store_g1",Vector2i(60,125),0,true); w.stock.brick=50.; w.Keepers.set_duty(pallets,"give"); var t:=person(w,pallets.entrance_tile()); w.assign(t,"Keep",pallets.id)
	var other:Dictionary=w.Carts.create(w,Vector2i(63,132),"cart"); other.mode="manual"; run_for(w,1.); expect(other.cargo.is_empty(),"Nothing is guessed for an empty one")
	var good:String=w.Keepers.choices(w,pallets)[0] if not w.Keepers.choices(w,pallets).is_empty() else ""; print("pallet choices ",w.Keepers.choices(w,pallets))
	if not good.is_empty(): expect(w.Keepers.set_duty(pallets,"give",good),"The player picks"); run_for(w,1.); expect(int(other.cargo.get(good,0))>0,"And it is loaded: %s"%other.cargo)
func sites() -> void:
	var w:=fresh(true); w.settlers.clear(); var key:=""; var token:=""
	for k in w.Restoration.SITES:
		for line in w.Restoration.shortfall(w,k):
			if key.is_empty() and SettlerData.new().can_carry(line.good) and w.Keepers.Pallets.takes(line.good) or key.is_empty() and SettlerData.new().can_carry(line.good) and not Definitions.building_only(line.good): key=k; token=line.good
	if key.is_empty(): print("no site wants anything a person can carry"); return
	var dock:Vector2i=w.Restoration.dock(key); var yard:BuildingData=null
	for x in range(-40,41,5):
		for y in range(-40,41,5):
			if yard==null and w.placement_error("mixed_store_g1",dock+Vector2i(x,y),0,-1,true).is_empty():
				yard=w.place_building("mixed_store_g1",dock+Vector2i(x,y),0,true)
				if yard!=null and not w.navigation.can_reach(yard.entrance_tile(),dock+Vector2i.LEFT): w.buildings.erase(yard); w.rebuild_navigation(); yard=null
	expect(yard!=null,"A store near the site"); if yard==null: return
	w.stock[token]=20.; w.Keepers.set_duty(yard,"give"); var s:=person(w,yard.entrance_tile()); expect(w.assign(s,"Keep",yard.id),"Keeper"); run_for(w,3.)
	expect(int(w.frontier.yards[key].stores.get(token,0))>0,"The %s gets its %s: %s"%[key,token,s.activity])
func needs() -> void:
	# A keeper who goes off to eat, drink and sleep comes back to the job.
	var w:=fresh(true); w.needs_enabled=true; w.stock.berries=500.; w.stock.water=0.; w.settlers.resize(1); var s:=w.settlers[0]; var store:=bank_place(w,"liquid_storage_g1"); if store==null: return
	s.position=Definitions.tile_center(store.entrance_tile()); expect(w.assign(s,"Keep",store.id),"Keeper"); run_for(w,48.); expect(w.assigned_to(s,store.id),"Still the keeper after two days: %s, %s"%[s.job,s.activity]); expect(float(store.inventory_buffers.water)>=50.,"Water after two days: %s"%store.inventory_buffers.water)
