extends SceneTree
const C=preload("res://scripts/construction.gd")
var checks:=0
var failures:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func clean_world() -> WorldState:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	for token in w.stock: w.stock[token]=0
	return w
func person(w,tile:=Vector2i(40,40)) -> SettlerData:
	var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.position=Definitions.tile_center(tile); w.settlers.append(s); return s
func cache_signature(w) -> String:
	var rows: Array=[]
	for c in w.caches:
		if str(c.id).begins_with("seeded_salvage_"):
			var tile:=DataSchema.vector2i_value(c.location)
			rows.append([c.id,tile.x,tile.y,c.contents[0].good,int(c.contents[0].qty),int(c.contents[0].grade),c.discovered])
	return JSON.stringify(rows)
func _init() -> void:
	var exact: Dictionary={"furnace":{"brick":15},"improvised_kitchen":{"brick":15},"kiln":{"brick":15},"workshop":{"brick":5,"wood":10},"tent":{"salvaged_plastic":5,"leather":5},"latrine":{"wood":5},"pump":{"wood":10,"brick":5,"scrap":5},"armoury":{"brick":5,"iron":5,"wood":5,"roof_tiles":1},"watchtower":{"wood":10},"trap":{"wood":5,"scrap":2}}
	for id in exact: expect(C.cost(id)==exact[id],"Exact requested cost: "+id)
	# The original steelworks set shares a bill. Upgraded equipment has its own.
	var basic_modules := ["heat_source", "carbon_feeder", "process_chamber", "rudimentary_ventilation",
		"casting_mould", "cooling", "exhaust_tower", "exhaust_chimneys"]
	var fan_cost := {"electrical_components": 10, "concrete_block": 5, "steel": 10, "piping": 5,
		"moving_parts": 5, "motor": 1}
	for id in Definitions.BUILDING_TYPES:
		if id=="apartment_g1": continue # Repaired on its site, never built.
		expect(not C.cost(id).is_empty(),"All constructed buildings have materials: "+id)
		if Definitions.BUILDING_TYPES[id].module:
			var bill: Dictionary = Definitions.BUILDING_TYPES[id].construction_cost
			if id in basic_modules: bill = {"brick": 10, "iron": 10, "concrete_block": 10}
			if id == "heat_source": bill = {"brick": 20, "iron": 5} # Within reach before there is much iron: the furnace needs its heat.
			if id in ["ventilation_g2", "ventilation_g3"]: bill = fan_cost
			bill=bill.duplicate()
			for t in C.bill(id):
				if not t.get("assignment",false): bill[t.good]=maxi(bill.get(t.good,0),t.qty)
			var charged: Dictionary = C.cost(id)
			expect(charged.size() == bill.size() and bill.keys().all(func(g): return charged.get(g, 0) == bill[g]), "Module bill charged in full: " + id)
		if id!="tent": expect(not C.cost(id).has("salvaged_plastic") and not C.cost(id).has("leather"),"Only tents cost Salvaged Plastic/Leather: "+id)
	expect(C.cost("digsite").keys()==["wood"],"Wood-only digsite")
	expect(C.cost("storage")=={"wood":10,"roof_tiles":1},"Storage needs a roof set")
	var w:=clean_world(); var before:=w.next_id
	expect(w.place_building("kiln",Vector2i(20,20),0)==null,"Unfunded building rejected")
	expect(w.next_id==before and w.buildings.is_empty(),"Failed purchase creates nothing and consumes no ID")
	w.stock.brick=14
	expect(w.placement_error("kiln",Vector2i(20,20),0).contains("14/15"),"Preview reports available/required")
	w.stock.brick=15
	var b:=w.place_building("kiln",Vector2i(20,20),0)
	expect(b!=null and w.stock.brick==0,"Kiln costs exactly 15 bricks once")
	expect(w.GoodsAccounting.report(w).brick.consumed==15,"Construction is consumption in rolling ledger")
	w.stock.brick=15; before=w.next_id
	expect(w.place_building("improvised_kitchen",Vector2i(20,20),0)==null and w.stock.brick==15 and w.next_id==before,"Invalid footprint never consumes materials")
	expect(w.relocate_building(b,Vector2i(26,20),0)=="" and w.stock.brick==15,"Relocation does not charge construction twice")
	w=clean_world(); var s:=person(w); s.carried_good="wood"; s.carried_amount=2; w.stock.wood=8
	expect(not C.plan(w,"storage").ok,"Ten timber alone cannot bypass the roof set")
	w.stock.roof_tiles=1
	b=w.place_building("storage",Vector2i(20,20),0)
	expect(b!=null and s.carried_amount==0 and w.stock.wood==0,"Storage uses a roof set and stock plus carried wood")
	w=clean_world(); w.Inventory.add(w.stock,"wood",5,2)
	expect(w.place_building("latrine",Vector2i(20,20),0)!=null and w.Inventory.quantity(w.stock,"wood")==0,"Higher grades may meet minimum-grade construction costs")
	# New game: exactly the user's manifest, no invisible duplicate stock.
	w=WorldState.new(); w.create_map(12345)
	var manifest: Dictionary=preload("res://scripts/data/catalog.gd").document("starting_supplies")
	var found: Dictionary={}; var cargo:=0; var capacity:=0
	for p in w.settlers:
		capacity+=SettlerData.CARRY_CAPACITY; cargo+=p.carried_amount
		expect(p.carried_amount<=2,"Founder cargo within two slots")
		if p.carried_amount>0: found[p.carried_good]=found.get(p.carried_good,0)+p.carried_amount
	for pile in w.ground_goods:
		expect(w.walkable(pile.cell) and not w.navigation.get_id_path(w.depot,pile.cell).is_empty(),"Starter pile is reachable")
		found[pile.good]=found.get(pile.good,0)+pile.quantity
	expect(found.size()==manifest.size() and manifest.keys().all(func(good): return found.get(good,0)==int(manifest[good])) and cargo==40 and capacity==40,"Exact 90 starting items across carriers and piles: "+str(found))
	expect(w.stock.values().all(func(q): return q==0),"No extra communal starting stock")
	expect(w.buildings.filter(func(b): return not b.stats.has("yard")).size()==1 and w.buildings[0].kind=="bridge_g2","Scenario bridge remains; not charged to founders")
	expect(w.placement_error("tent",Vector2i(40,40),0)=="","Founders can afford first tent without Storage")
	expect(w.placement_error("storage",Vector2i(40,40),0).contains("Roof Tiles"),"Founders still need a G1 roof set")
	var carried:=C.available(w)
	b=w.place_building("tent",Vector2i(40,40),0)
	expect(b!=null and C.available(w).salvaged_plastic==carried.salvaged_plastic-5 and C.available(w).leather==carried.leather-5,"First tent consumes five of each carried material")
	# Seeded caches remain reproducible, physical, reachable and exactly ten each.
	var caches: Array=w.caches.filter(func(c): return str(c.id).begins_with("seeded_salvage_"))
	expect(caches.size()==24,"24 seeded salvage caches")
	var bricks:=0; var concrete:=0
	for cache in caches:
		var tile:=DataSchema.vector2i_value(cache.location)
		expect(cache.contents.size()==1 and cache.contents[0].qty==10,"Each cache holds ten of one resource")
		expect(not cache.discovered and w.walkable(tile) and not w.navigation.get_id_path(w.depot,tile).is_empty(),"Cache starts hidden on reachable dry land")
		expect(SettlerData.new().can_carry(cache.contents[0].good),"Cache contents can be hauled without unlocking extraction")
		if cache.contents[0].good=="brick": bricks+=10
		if cache.contents[0].good=="concrete_block": concrete+=10
	expect(bricks>=20 and concrete>=60,"Salvage can bootstrap a kiln and all six modules")
	var clone:=WorldState.new(); clone.create_map(12345)
	expect(cache_signature(w)==cache_signature(clone),"Same starting seed reproduces all caches")
	var different:=WorldState.new(); different.create_map(54321)
	expect(cache_signature(w)!=cache_signature(different),"Different seed changes salvage")
	var signature:=cache_signature(w); var original: Dictionary=C.available(w)
	w.save_to("/private/tmp/rebirth-construction-save.json")
	var loaded:=WorldState.load_from("/private/tmp/rebirth-construction-save.json")
	expect(loaded.cache_seed==12345 and cache_signature(loaded)==signature,"Cache seed and exact contents/locations survive load")
	expect(C.available(loaded)==original and loaded.ground_goods.size()==w.ground_goods.size(),"Loading retains supplies without duplicating starter piles")
	var cache: Dictionary=caches[0]
	var explorer: SettlerData=w.settlers[1]; explorer.position=Definitions.tile_center(DataSchema.vector2i_value(cache.location))
	w.Access.discover(w); var pile_count:=w.ground_goods.size(); w.Access.discover(w)
	expect(cache.discovered and pile_count>0 and w.ground_goods.size()==pile_count,"Seeded cache reveals physical salvage once")
	# One tent: six reservations, never a seventh occupant.
	w=clean_world(); w.stock.salvaged_plastic=5; w.stock.leather=5; b=w.place_building("tent",Vector2i(20,20),0)
	b.under_construction=false # Completed shelter fixture; build timing has its own suite.
	for i in range(7):
		s=person(w,Vector2i(40+i,40)); w.Needs.interrupt(w,s,"sleep")
		if i<6:
			expect(s.resting_building_id==b.id,"Reserve bed "+str(i+1))
			s.position=Definitions.tile_center(s.need_target); s.path.clear(); w.Needs.service(w,s)
			expect(s.inside_building==b.id,"Enter reserved bed")
		else: expect(s.resting_building_id<0 and s.inside_building<0,"Seventh sleeper cannot enter")
	expect(w.Access.beds_used(w,b)==6,"Tent capacity is six including reservations")
	var leaving: SettlerData=w.settlers[0]; leaving.sleep_progress=28800; w.Needs.service(w,leaving)
	expect(leaving.inside_building<0,"Completed sleeper exits")
	w.Needs.interrupt(w,s,"sleep"); expect(s.resting_building_id==b.id,"Freed bed becomes available")
	# Two-unit normal and special pickups preserve resource restrictions.
	expect(s.carry_capacity("wood")==2 and s.carry_capacity("medicine")==2,"Cargo capacity is two")
	expect(s.carry_capacity("heat")==0 and s.carry_capacity("carbon")==2,"Heat stays local and Carbon is haulable")
	w.drop_goods("wood",10,Vector2i(45,45)); s.carried_amount=0; s.need_task=""; s.inside_building=-1
	w.assign_pickup(s,w.ground_goods.size()-1); s.position=Definitions.tile_center(Vector2i(45,45)); s.path.clear(); w._loose_tick(s)
	expect(s.carried_amount==2 and w.ground_goods[-1].quantity==8,"Pickup transfers two, leaving eight")
	# Legacy overcrowded tents migrate without losing people or overlapping exits.
	w=clean_world(); b=w.place_building("tent",Vector2i(40,40),0,true)
	for i in range(8):
		s=person(w,Vector2i(50+i,50)); s.inside_building=b.id; s.resting_building_id=b.id; s.need_task="sleep"
	w.save_to("/private/tmp/rebirth-construction-overcrowded.json")
	loaded=WorldState.load_from("/private/tmp/rebirth-construction-overcrowded.json")
	expect(loaded.settlers.size()==8 and loaded.Access.beds_used(loaded,loaded.get_building(b.id))==6,"Legacy tent keeps six beds and preserves all eight people")
	var outside: Array=loaded.settlers.filter(func(p): return p.inside_building<0)
	expect(outside.size()==2 and outside[0].position.distance_to(outside[1].position)>=1,"Legacy overflow exits without overlapping")
	print("CONSTRUCTION_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
