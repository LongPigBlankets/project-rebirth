extends SceneTree
## Goods of G2+ made one building grade lower, and vehicles that leave the
## workshop ready to drive.
const Orders=preload("res://scripts/production_orders.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
const Ledger=preload("res://scripts/goods_accounting.gd")
const Catalog=preload("res://scripts/data/catalog.gd")
var checks:=0
var failures:=0
func check(ok:bool,label:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)

func _init() -> void:
	hosts()
	pace()
	vehicle_bills()
	built()
	electric()
	refit()
	tanks()
	weapons()
	print("LOWER_GRADE_AND_VEHICLES_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)

func world() -> WorldState:
	var w:=WorldState.new()
	w.research.cheat_unlock_all=true
	w.needs_enabled=false
	return w

func staff(w:WorldState,b) -> SettlerData:
	var s:=SettlerData.new()
	s.id=w.next_id
	w.next_id+=1
	s.position=Definitions.tile_center(b.work_tiles()[0])
	w.settlers.append(s)
	check(w.assign(s,"Work",b.id),"Assign operator to "+b.kind)
	s.position=Definitions.tile_center(s.work_tile)
	s.path.clear()
	return s

func order(good:String,grade:int,label:String) -> Dictionary:
	for r in Catalog.document("production").recipes:
		if r.product_family==good and int(r.produces[0].grade)==grade and r.production.label==label: return r
	check(false,"Missing order %s G%d %s"%[good,grade,label])
	return {}

func hosts() -> void:
	var orders:={}
	for r in Catalog.document("production").recipes: orders[r.id]=r
	var lent:=0
	for kind in Definitions.BUILDING_TYPES:
		var type:Dictionary=Definitions.BUILDING_TYPES[kind]
		for id in type.half_speed:
			lent+=1
			var r:Dictionary=orders[id]
			check(id in type.allowed_recipes and kind not in r.hosts,"%s only borrows %s"%[kind,id])
			var rung:int=Catalog.LINES.workshop.find(kind)
			check(int(r.produces[0].grade)>=2 or rung>=0,"G1 goods keep their own buildings, except at a Workshop · "+r.name)
			if rung>=0 and not r.hosts.any(func(host):return host in Catalog.LINES.workshop): check(int(r.produces[0].grade)<=rung+1,"A Workshop stays at its own grade · "+r.name)
			check(Definitions.cached_recipe(kind,id).id==id,"Borrowed order resolves · "+r.name)
	check(lent>300,"The rule reaches the whole catalogue · %d"%lent)
	var tool6:String=order("tool",6,"Workshop / machine tool").id
	check(tool6 in Definitions.BUILDING_TYPES.machine_tool_g3.half_speed,"G3 machine tools make G6 tools")
	check(tool6 not in Definitions.BUILDING_TYPES.machine_tool_g2.allowed_recipes,"The rule reaches one grade down, no further")
	check(tool6 in Definitions.BUILDING_TYPES.modern_workshop.half_speed,"Workshops follow their own line")
	for good in ["concrete","concrete_block","fastener","frame","piping","vessel","moving_parts"]:
		check(Definitions.BUILDING_TYPES.workshop.half_speed.any(func(id):return orders[id].produces[0].good==good),"The first Workshop makes %s slowly"%good)
	for good in ["molten_steel","iron","acid","bread","medicine"]:
		check(not Definitions.BUILDING_TYPES.advanced_workshop_g4.half_speed.any(func(id):return orders[id].produces[0].good==good),"No %s at a Workshop"%good)
	var seen:={}
	for id in Definitions.BUILDING_TYPES.assembly_g1.allowed_recipes: seen[id]=true
	check(seen.size()==Definitions.BUILDING_TYPES.assembly_g1.allowed_recipes.size(),"No order is listed twice")

func minutes(w:WorldState,b) -> int:
	var before:int=b.batches
	for i in 400:
		w.advance(Definitions.TICK)
		if b.batches>before: return i+1
	return -1

func pace() -> void:
	var w:=world()
	var own:=w.place_building("machine_tool_g3",Vector2i(20,30),0,true)
	var lower:=w.place_building("machine_tool_g2",Vector2i(34,30),0,true)
	check(own!=null and lower!=null,"Place both machine tools")
	if own==null or lower==null: return
	var r:Dictionary={}
	for id in Definitions.BUILDING_TYPES.machine_tool_g2.half_speed:
		var o:Dictionary=Definitions.RECIPES[id]
		if id in Definitions.BUILDING_TYPES.machine_tool_g3.allowed_recipes and not o.production.has("finite"): r=o; break
	check(Orders.pace("machine_tool_g3",r.id)==1.0 and Orders.pace("machine_tool_g2",r.id)==0.5,"Half pace one grade down")
	for t in r.consumes:
		Inventory.add(w.production_state if t.good in Orders.FLOWS else w.stock,t.good,2*t.qty,int(t.min_grade))
	var made:=Inventory.key(r.produces[0].good,int(r.produces[0].grade))
	var start:=DataSchema.number(w.stock.get(made))
	staff(w,own)
	check(w.set_recipe(own,r.id),"Own order")
	var full:=minutes(w,own)
	own.enabled=false
	staff(w,lower)
	check(w.set_recipe(lower,r.id),"Borrowed order")
	var half:=minutes(w,lower)
	lower.enabled=false
	check(full>0 and absi(half-2*full)<=1,"A borrowed batch takes twice as long · %d and %d min"%[full,half])
	check(is_equal_approx(DataSchema.number(w.stock.get(made))-start,2*r.produces[0].qty),"Each batch gives the full output")
	for t in r.consumes:
		check(Inventory.quantity(w.production_state if t.good in Orders.FLOWS else w.stock,t.good,int(t.min_grade),int(t.get("max_grade",0)))<=0.001,"Each batch takes the full input · "+t.good)

func vehicle_bills() -> void:
	var fuelled:=0
	for id in Definitions.RECIPES:
		var r:Dictionary=Definitions.RECIPES[id]
		if r.consumes.is_empty() or r.produces.is_empty(): continue
		var token:=Inventory.key(r.produces[0].good,int(r.produces[0].grade))
		if not WorldState.Carts.BUILT.has(token) or token=="wheelbarrow": continue
		fuelled+=1
		var goods:Array=r.consumes.map(func(t): return t.good)
		check(("diesel" in goods)!=("electricity" in goods),"Diesel or power, not both · "+r.name)
		check("chassis" in goods or r.produces[0].good=="motorised_cart","Has a chassis · "+r.name)
		for t in r.consumes:
			if t.good=="diesel": check(int(t.min_grade)==2,"Stale diesel cannot fill a tank · "+r.name)
	check(fuelled==8,"Every powered vehicle order is covered · %d"%fuelled)

func make(w:WorldState,b,r:Dictionary) -> void:
	for t in r.consumes:
		if t.good in WorldState.Carts.FLEET and b.stats.has("test_parked"): continue
		Inventory.add(w.production_state if t.good in Orders.FLOWS else w.stock,t.good,t.qty,int(t.min_grade))
	check(w.set_recipe(b,r.id),"Select "+r.name)
	var before:int=b.batches
	b.progress=r.duration-1
	w.advance(Definitions.TICK)
	if b.batches==before: w.advance(Definitions.TICK)
	check(b.batches==before+1,"Build "+r.name+" · "+b.status)

func built() -> void:
	var w:=world()
	var b:=w.place_building("garage_g2",Vector2i(24,30),0,true)
	check(b!=null,"Place assembly")
	if b==null: return
	staff(w,b)
	for spec in [["pickup_truck",2,"Garage","pickup"],["truck",1,"Assembly","lorry"],["car",2,"Garage","car"],["car",3,"Garage","car"]]:
		var before:int=w.frontier.carts.size()
		make(w,b,order(spec[0],spec[1],spec[2]))
		var token:=Inventory.key(spec[0],spec[1])
		check(w.frontier.carts.size()==before+1 and DataSchema.number(w.stock.get(token))==0,"%s becomes a vehicle, not stock"%token)
		var cart:Dictionary=w.frontier.carts.back()
		check(cart.vehicle_kind==spec[3] and cart.grade==spec[1] and cart.fuel_metres==w.Carts.tank_metres(cart),"%s leaves with a full tank"%token)
		var at:=Definitions.world_tile(w.Carts.position(cart))
		check(w.walkable(at),"%s stands on open ground"%token)
		for other in w.frontier.carts:
			if other!=cart: check(w.Carts.position(other).distance_to(w.Carts.position(cart))>3.9,"%s does not overlap another vehicle"%token)
		check(Ledger.report(w)[spec[0]].grades[str(spec[1])].quantity==1,"%s counts in the goods list"%token)
	var shop:=w.place_building("workshop",Vector2i(24,44),0,true)
	check(shop!=null,"Place workshop")
	if shop!=null:
		staff(w,shop)
		make(w,shop,order("motorised_cart",1,"Cart assembly"))
		check(w.frontier.carts.back().vehicle_kind=="cart" and w.frontier.carts.back().fuel_metres==5000,"Motorised cart leaves with a full tank")
		make(w,shop,order("wheelbarrow",1,"Workshop assembly"))
		check(w.frontier.carts.back().vehicle_kind=="wheelbarrow" and w.frontier.carts.back().fuel_metres==0,"Wheelbarrows need no fuel")
	# A built vehicle drives away on its own tank.
	var car:Dictionary=w.frontier.carts.filter(func(c): return c.vehicle_kind=="car")[0]
	var s:=SettlerData.new()
	s.id=w.next_id; w.next_id+=1
	s.position=w.Carts.position(car)
	w.settlers.append(s)
	check(w.Carts.assign_driver(w,car,s),"A car takes a driver")
	s.path.clear()
	w.Carts.tick(w)
	var from:=w.Carts.position(car)
	var to:=Definitions.world_tile(from)+Vector2i(8,0)
	if w.walkable(to):
		check(w.Carts.order(w,car,to,false),"Send the car")
		w.advance(Definitions.TICK)
		check(w.Carts.position(car).distance_to(from)>1 and car.fuel_metres<80000,"The car drives and burns fuel")
	car.cargo={"wood":5}
	check(w.Carts.room_for(car,"wood")>0 and w.Carts.capacity(car)==20,"A car carries small loads")
	var path:="res://test-results/built-vehicles.json"
	check(w.save_to(path)==OK,"Save fleet")
	var loaded:=WorldState.load_from(path)
	var again:Dictionary=loaded.get_cart(int(car.id))
	check(again.vehicle_kind=="car" and again.grade==car.grade and is_equal_approx(again.fuel_metres,car.fuel_metres),"Cars keep kind, grade and fuel in a save")
	# Robots add part of a vehicle per batch.
	var count:int=w.frontier.carts.size()
	for i in 4: w.Carts.build(w,b,"car@2",1.25)
	check(w.frontier.carts.size()==count+5 and not b.stats.has("part_built"),"Part-built vehicles carry over between batches")

func electric() -> void:
	var w:=world()
	var b:=w.place_building("garage_g3",Vector2i(24,30),0,true)
	if b==null: check(false,"Place assembly G3"); return
	staff(w,b)
	make(w,b,order("car",4,"Garage"))
	var car:Dictionary=w.frontier.carts.back()
	check(w.Carts.electric(car) and car.fuel_metres==80000 and w.Carts.display_name(car)=="Electric Car","Electric cars leave charged")
	var home:=Definitions.tile_center(w.depot)
	car.position=[home.x,0,home.z]
	car.fuel_metres=40000.
	w.production_state.electricity=0.0
	b.enabled=false
	var asked:=w.Carts.charge_demand(w,car)
	check(is_equal_approx(asked,w.Carts.CHARGE*40000),"Half a charge is half the power")
	check(is_equal_approx(Orders.supply_power(w,1.0),asked),"Generators supply a charging car")
	w.Carts.tick(w)
	check(is_equal_approx(car.fuel_metres,80000) and absf(w.production_state.electricity)<1e-9,"Charging spends the power")
	car.fuel_metres=0
	car.position=[home.x+200,0,home.z+200]
	check(w.Carts.charge_demand(w,car)==0,"No charge away from the settlement")
	check(w.Carts.takes_fuel(car,"battery",1) and not w.Carts.takes_fuel(car,"diesel",2),"A stranded electric car takes a battery, not diesel")

func refit() -> void:
	var w:=world()
	var b:=w.place_building("garage_g2",Vector2i(24,30),0,true)
	if b==null: check(false,"Place assembly G2"); return
	staff(w,b)
	var r:=order("military_vehicles",1,"Fleet conversion")
	var pickup:=w.Carts.create(w,Vector2i(40,40),"pickup")
	pickup.grade=2
	pickup.cargo={"wood":1}
	var broken:=w.Carts.create(w,Vector2i(44,44),"pickup")
	broken.broken=true
	b.current_recipe=r.id
	check(Inventory.quantity(Orders.pool_for(w,b),"pickup_truck")==0,"Loaded and broken pickups are left alone")
	pickup.cargo={}
	check(Inventory.quantity(Orders.pool_for(w,b),"pickup_truck",2)==1,"A parked, empty pickup can be converted")
	b.stats.test_parked=true
	make(w,b,r)
	check(w.get_cart(int(pickup.id)).is_empty() and not w.get_cart(int(broken.id)).is_empty(),"The conversion takes the parked pickup")
	check(w.stock.get("military_vehicles")==1,"Military vehicles still go to Storage")

## Owner's tanks: units held, and kilometres on each unit, loaded or empty.
func tanks() -> void:
	for spec in [["cart",5,1],["pickup",30,3],["car",20,4],["lorry",70,2]]:
		var w:=world()
		var home:=w.depot
		var cart:=w.Carts.create(w,home,spec[0])
		check(w.Carts.tank_units(cart)==spec[1] and w.Carts.unit_metres(cart)==1000*spec[2],"%s holds %d and drives %d km on each"%spec)
		var s:=SettlerData.new()
		s.id=w.next_id; w.next_id+=1
		s.position=w.Carts.position(cart)
		w.settlers.append(s)
		# The fill takes what is there, then stops at a full tank.
		w.stock["diesel@2"]=3
		w.Carts.tick(w)
		check(w.stock["diesel@2"]==3,"A parked %s without a driver takes nothing"%spec[0])
		check(w.Carts.assign_driver(w,cart,s),"Driver for "+spec[0])
		s.path.clear()
		w.Carts.tick(w)
		check(w.stock["diesel@2"]==0 and cart.fuel_metres==3000*spec[2],"%s takes the last of the diesel"%spec[0])
		w.stock["diesel@2"]=100
		w.Carts.tick(w)
		check(w.stock["diesel@2"]==103-spec[1] and cart.fuel_metres==w.Carts.tank_metres(cart),"%s fills to %d"%[spec[0],spec[1]])
		w.Carts.tick(w)
		check(w.stock["diesel@2"]==103-spec[1],"A full %s takes no more"%spec[0])
		# Distance burns fuel, load does not change it.
		w.Carts.load_cargo(cart,"wood",20)
		w.Carts.record_travel(w,s,1000.0*spec[2])
		check(is_equal_approx(cart.fuel_metres/w.Carts.unit_metres(cart),spec[1]-1),"One unit gone after %d km in a loaded %s"%[spec[2],spec[0]])
		check(w.save_to("res://test-results/tank.json")==OK,"Save tank")
		var again:Dictionary=WorldState.load_from("res://test-results/tank.json").get_cart(int(cart.id))
		check(is_equal_approx(again.fuel_metres,cart.fuel_metres),"The %s tank survives a save"%spec[0])
	# Diesel carried as cargo is burnt one unit at a time away from Storage.
	var w:=world()
	var cart:=w.Carts.create(w,Vector2i(60,60),"lorry")
	var s:=SettlerData.new()
	s.id=w.next_id; w.next_id+=1
	s.position=w.Carts.position(cart)+Vector3(200,0,200)
	s.cart_id=int(cart.id)
	w.settlers.append(s)
	cart.driver=s.id
	cart.cargo={"diesel@2":4}
	check(w.Carts.driving_budget(w,s,5)==5 and cart.cargo["diesel@2"]==3 and cart.fuel_metres==2000,"A fuel load feeds the tank one unit at a time")

func weapons() -> void:
	var r:=order("ranged_weapons",2,"Armoury production")
	var goods:Array=r.consumes.map(func(t): return t.good)
	check(goods==["wood","steel","lead","munitions"],"Ranged Weapons G2 from new materials")
	check("armoury_g2" in r.hosts and r.id in Definitions.BUILDING_TYPES.armoury.half_speed,"Made at the G2 Armoury, or slowly at G1")
	var refit_route:=order("ranged_weapons",2,"Armoury refit")
	check(refit_route.consumes.any(func(t): return t.good=="broken_ranged_weapons"),"The refit recipe stays")
	var w:=world()
	var b:=w.place_building("armoury_g2",Vector2i(24,30),0,true)
	check(b!=null,"Place armoury")
	if b==null: return
	staff(w,b)
	make(w,b,r)
	check(w.stock.get("ranged_weapons@2")==1,"The Armoury makes a weapon")
