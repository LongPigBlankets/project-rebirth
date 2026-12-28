extends SceneTree
## Every grade of alloy has several routes, and the Process Chamber of that grade runs every one of them (owner, 28 December 2026).
const Orders:=preload("res://scripts/production_orders.gd")
const Inventory:=preload("res://scripts/graded_inventory.gd")
const CHAMBERS:=["process_chamber","process_chamber_g2","process_chamber_g3","process_chamber_g4"]
const ADDED:={"order_durable_alloy_1_white_cast_iron":"durable_alloy","order_durable_alloy_2_chrome_vanadium":"durable_alloy@2","order_flexible_alloy_2_aluminium_bronze":"flexible_alloy@2"}
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func put(w:WorldState,kind:String,tile:Vector2i) -> BuildingData:
	var b:=BuildingData.new(); b.id=w.next_id; w.next_id+=1; b.kind=kind; b.tile=tile; b.current_recipe=Definitions.recipe_for(kind).id; w.buildings.append(b)
	var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.job="Work"; s.workplace_id=b.id; s.inside_building=b.id; w.settlers.append(s); return b
func alloy(r:Dictionary) -> bool: return str(r.id).begins_with("order_") and r.product_family.ends_with("_alloy") and r.produces.size()==1
## Runs one batch from exactly what the recipe asks for and gives back what came out.
func run(kind:String,id:String) -> Dictionary:
	var w:=WorldState.new(false); w.needs_enabled=false; w.research.cheat_unlock_all=true; w.stock={}
	var b:=put(w,kind,Vector2i(40,40)); w.industry.rebuild(w); expect(w.set_recipe(b,id),kind+" offers "+id)
	for term in Definitions.RECIPES[id].consumes: Inventory.add(b.inventory_buffers if term.good=="heat" else w.production_state if term.good in Orders.FLOWS else w.stock,term.good,term.qty,term.min_grade)
	b.progress=Definitions.RECIPES[id].duration-1.; w._production_tick(b); expect(b.batches==1,"%s runs %s: %s"%[kind,id,b.status])
	var made:=w.stock.duplicate(); made.merge(w.production_state); return made
func _init() -> void:
	create_timer(25).timeout.connect(func(): push_error("Out of time"); quit(1))
	var routes:={}
	for id in Definitions.RECIPES:
		var r:Dictionary=Definitions.RECIPES[id]
		if not alloy(r) or r.consumes.all(func(c): return Inventory.good(c.good).begins_with("molten_") or c.good.begins_with("hot_cast_") or c.good=="water"): continue
		var level:=int(r.produces[0].grade); var chamber:String=CHAMBERS[level-1]
		var offered:Array=Definitions.BUILDING_TYPES[chamber].allowed_recipes; expect(id in offered,"%s is made at the %s"%[r.name,chamber]); if id not in offered: continue
		expect(id in Definitions.BUILDING_TYPES.steelmaking.allowed_recipes,"The refinery's alloying bay runs it too: "+id)
		expect(id not in Definitions.BUILDING_TYPES[chamber].get("half_speed",[]),r.name+" runs at full speed in the chamber of its grade")
		var made:=run(chamber,id); expect(made.get(Inventory.key(r.produces[0].good,level),0)==r.produces[0].qty,"%s gives its alloy: %s"%[id,made])
		var key:=Inventory.key(r.product_family,level); var metals:Array=r.consumes.map(func(c): return Inventory.key(c.good,int(c.min_grade))); metals.sort()
		if not routes.has(key): routes[key]=[]
		expect(metals not in routes[key],"No two routes to %s take the same metals: %s"%[key,metals]); routes[key].append(metals)
		if not r.produces[0].good.begins_with("molten_"): continue
		expect(Definitions.RECIPES.values().any(func(c): return c.produces.size()==1 and c.produces[0].good=="hot_cast_"+r.product_family and int(c.produces[0].grade)==level),r.name+" can be cast")
	for row in Definitions.GOOD_GRADES:
		if row.good_id.ends_with("_alloy") and not row.good_id.begins_with("molten_") and not row.good_id.begins_with("hot_cast_"):
			var key:=Inventory.key(row.good_id,int(row.level)); expect(routes.get(key,[]).size()>=2,"%s has several routes: %s"%[key,routes.get(key,[])])
	for id in ADDED: expect(Definitions.RECIPES.has(id) and routes[ADDED[id]].size()>=3,id+" is one route of several")
	expect("order_durable_alloy_2_chrome_vanadium" in Definitions.BUILDING_TYPES.process_chamber.half_speed,"The first chamber makes the next grade at half speed")
	for key in routes: print(key," ",routes[key].size())
	print("ALLOY_ROUTES_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
