extends RefCounted
## A cart keeps its cargo and assignment while its linked driver meets needs.
const Tyres := preload("res://scripts/tyre_loads.gd")
const Joinery := preload("res://scripts/joinery_loads.gd")
const Staples := preload("res://scripts/staple_loads.gd")
const Textiles := preload("res://scripts/textile_loads.gd")
const Machinery := preload("res://scripts/machinery_loads.gd")
const Inventory := preload("res://scripts/graded_inventory.gd")
# Full-size transformers stand upright in a single layer on the flatbed.
const LORRY_TRANSFORMERS := Vector2i(2,7)
const TRANSFORMER_LIMIT := LORRY_TRANSFORMERS.x*LORRY_TRANSFORMERS.y
const UNLOAD_FIRST := "Pickups and lorries carry one good at a time. Unload before switching goods."

# Goods that leave the workshop as a vehicle. Salvaged G1 pickups and cars
# still need work, so they stay in Storage.
const BUILT := {"wheelbarrow":"wheelbarrow","motorised_cart":"cart","truck":"lorry",
	"pickup_truck@2":"pickup","car@2":"car","car@3":"car","car@4":"car"}
const FLEET := ["wheelbarrow","motorised_cart","truck","pickup_truck","car"]
# Fuel units a full tank holds, and metres driven on each. Load has no effect.
const TANKS := {"cart":[5,1000.0],"pickup":[30,3000.0],"car":[20,4000.0],"lorry":[70,2000.0]}
# MWh an electric car uses per metre.
const CHARGE := 0.0000002

static func get_cart(world,id: int) -> Dictionary:
	return world.get_cart(id)

static func position(cart: Dictionary) -> Vector3:
	var p:=DataSchema.array(cart.get("position"))
	return Vector3(DataSchema.number(p[0]),0,DataSchema.number(p[2])) if p.size()==3 else Vector3.ZERO

static func count(cart: Dictionary) -> int:
	var total:=0
	for amount in DataSchema.dictionary(cart.get("cargo")).values(): total+=int(DataSchema.number(amount))
	return total

## Inventory quantities stay in units. Only transport limits use weight.
static func weight(cart: Dictionary) -> float:
	var total:=0.0
	var cargo:=DataSchema.dictionary(cart.get("cargo"))
	for token in cargo:
		total+=int(DataSchema.number(cargo[token]))*Definitions.unit_weight(Inventory.good(token))
	return total

static func deck_limit(cart:Dictionary,good:String) -> int:
	if not single_good(cart): return -1
	if good=="tyre": return Tyres.limit(cart.vehicle_kind)
	if good in Joinery.WINDOWS: return Joinery.frame_limit(cart.vehicle_kind)
	if good=="transformer" and cart.vehicle_kind=="lorry": return TRANSFORMER_LIMIT
	if good in Machinery.PICKUP: return Machinery.limit(good,cart.vehicle_kind)
	if good in Staples.SACKS: return Staples.sack_slots(good,cart.vehicle_kind)*Staples.SACK_KG
	if good in Textiles.PACK: return Textiles.limit(good,cart.vehicle_kind)
	return -1

static func room_for(cart: Dictionary,good: String) -> int:
	if cart.is_empty() or cart.get("broken",false) or not compatible(cart,good): return 0
	var room:=Definitions.units_that_fit(good,capacity(cart)-weight(cart))
	var limit:=deck_limit(cart,good)
	return room if limit<0 else mini(room,maxi(0,limit-count(cart)))

static func deck_full(cart: Dictionary) -> bool:
	if not single_good(cart): return false
	for token in cart.cargo:
		if cart.cargo[token]<=0: continue
		var good:=Inventory.good(token)
		var limit:=deck_limit(cart,good)
		if limit>=0 and Inventory.quantity(cart.cargo,good)>=limit: return true
	return false

static func full(cart: Dictionary) -> bool:
	# A single-good truck can run out of deck space or lack room for another
	# whole unit before it reaches its weight rating.
	if single_good(cart):
		for token in cart.cargo:
			if cart.cargo[token]>0: return room_for(cart,Inventory.good(token))==0
	return weight(cart)>=capacity(cart)

static func capacity(cart: Dictionary) -> int:
	match cart.get("vehicle_kind"):
		"wheelbarrow": return 6
		"pickup": return 60
		"car": return 20
		"lorry": return 1000
		_: return 20

static func hand_pushed(cart: Dictionary) -> bool:
	return cart.get("vehicle_kind")=="wheelbarrow"

static func single_good(cart: Dictionary) -> bool:
	return cart.get("vehicle_kind") in ["pickup","lorry"]

## Compare base IDs so grades keep their own quantities. An older mixed
## save can unload normally, but cannot add to the mixed load.
static func compatible(cart: Dictionary,good: String) -> bool:
	if not Definitions.can_transport(good,str(cart.get("vehicle_kind","cart"))): return false
	if not single_good(cart): return true
	for token in cart.cargo:
		if cart.cargo[token]>0 and Inventory.good(token)!=good: return false
	return true

static func load_cargo(cart: Dictionary,token:String,available:int) -> int:
	if cart.is_empty() or cart.get("broken",false) or available<=0: return 0
	var amount:=mini(available,room_for(cart,Inventory.good(token)))
	if amount>0:
		cart.cargo[token]=int(cart.cargo.get(token,0))+amount
		if cart.get("vehicle_kind")=="lorry": cart.body_good=token
	return amount

static func create(world,tile: Vector2i,kind: String = "cart") -> Dictionary:
	var p:=Definitions.tile_center(tile)
	var cart: Dictionary={"id":world.next_id,"vehicle_kind":kind,"driver":-1,"position":[p.x,0,p.z],"site":[tile.x,tile.y],"mode":"manual","cargo":{},"fuel_metres":0.0,"distance_driven":0.0}
	world.next_id+=1
	world.frontier.carts.append(cart)
	return cart

static func fleet_good(cart: Dictionary) -> String:
	return {"pickup":"pickup_truck","lorry":"truck","wheelbarrow":"wheelbarrow","car":"car"}.get(cart.get("vehicle_kind"),"motorised_cart")

static func fleet_token(cart: Dictionary) -> String:
	return Inventory.key(fleet_good(cart),maxi(1,int(cart.get("grade",1))))

static func electric(cart: Dictionary) -> bool:
	return cart.get("vehicle_kind")=="car" and int(cart.get("grade",1))>=4

## What a settler can carry to a vehicle that has run dry.
static func fuel_token(cart: Dictionary) -> String:
	return "battery" if electric(cart) else "diesel@2"

static func tank_units(cart: Dictionary) -> int:
	return TANKS.get(cart.get("vehicle_kind"),TANKS.cart)[0]

static func unit_metres(cart: Dictionary) -> float:
	return TANKS.get(cart.get("vehicle_kind"),TANKS.cart)[1]

static func tank_metres(cart: Dictionary) -> float:
	return tank_units(cart)*unit_metres(cart)

## Whole units of diesel that fit now. A Battery replaces a flat one, so an
## electric car takes one only when it has run out.
static func tank_room(cart: Dictionary) -> int:
	if hand_pushed(cart) or cart.get("broken",false): return 0
	var left:=DataSchema.number(cart.get("fuel_metres"))
	if electric(cart): return 1 if left<=0.0001 else 0
	return floori((tank_metres(cart)-left)/unit_metres(cart)+0.0001)

static func refuel(world,cart: Dictionary,units: int) -> void:
	if units<=0: return
	cart.fuel_metres=tank_metres(cart) if electric(cart) else minf(tank_metres(cart),DataSchema.number(cart.get("fuel_metres"))+units*unit_metres(cart))
	var fuel:=fuel_token(cart)
	world.GoodsAccounting.record(world,Inventory.good(fuel),0,units,Inventory.grade(fuel))

## A vehicle with a driver fills up when it passes Storage or a Workshop.
static func fill_up(world,cart: Dictionary,at: Vector3) -> void:
	var fuel:=fuel_token(cart)
	var units:=mini(tank_room(cart),floori(DataSchema.number(world.stock.get(fuel))))
	if units<=0 or not near_supply(world,at): return
	world.stock[fuel]-=units
	refuel(world,cart,units)

static func takes_fuel(cart: Dictionary,good: String,grade: int) -> bool:
	return tank_room(cart)>0 and Inventory.key(good,grade)==fuel_token(cart)

## Parked, empty and unclaimed. A recipe that starts from a finished vehicle
## can take one of these.
static func spare(world,cart: Dictionary) -> bool:
	if cart.get("broken",false) or int(cart.driver)>=0 or count(cart)>0: return false
	return not world.settlers.any(func(s): return s.delivery_cart_id==int(cart.id) or s.reserved_cart==int(cart.id))

## Finished vehicles leave with a full tank or battery.
static func build(world,b,token: String,amount: float) -> void:
	# Robots add part of a vehicle to each batch. Carry the parts over.
	var owed:=DataSchema.dictionary(b.stats.get("part_built"))
	var total:=DataSchema.number(owed.get(token))+amount
	for i in floori(total+0.0001):
		var kind:String=BUILT[token]
		var cart:=create(world,parking(world,b,kind),kind)
		cart.grade=Inventory.grade(token)
		if not hand_pushed(cart): cart.fuel_metres=tank_metres(cart)
		DebugLog.write("INFO","vehicle_built",{"cart":cart.id,"kind":kind,"building":b.id},world.elapsed)
	var left:=total-floori(total+0.0001)
	if left>0.0001: owed[token]=left
	else: owed.erase(token)
	if owed.is_empty(): b.stats.erase("part_built")
	else: b.stats.part_built=owed

## Clear ground near the building's entrance that the vehicle can drive from.
static func parking(world,b,kind: String) -> Vector2i:
	var start:Vector2i=b.entrance_tile()
	var half:Vector2i={"lorry":Vector2i(1,4),"pickup":Vector2i.ONE,"car":Vector2i.ONE}.get(kind,Vector2i.ZERO)
	var others:Array=world.frontier.carts.map(func(c): return [Definitions.world_tile(position(c)),4 if "lorry" in [kind,c.get("vehicle_kind")] else 1])
	for radius in range(0 if half==Vector2i.ZERO else 1,17):
		for y in range(-radius,radius+1):
			for x in range(-radius,radius+1):
				if maxi(absi(x),absi(y))!=radius: continue
				var tile:=start+Vector2i(x,y)
				var area:=Rect2i(tile-half,2*half+Vector2i.ONE)
				if others.any(func(o): return area.grow(o[1]).has_point(o[0])): continue
				if not _clear(world,area,tile,half!=Vector2i.ZERO): continue
				if tile!=start and world.navigation.get_id_path(start,tile,false,access({"vehicle_kind":kind})).is_empty(): continue
				return tile
	return start

static func _clear(world,area: Rect2i,tile: Vector2i,large: bool) -> bool:
	var level:float=world.Elevation.level(world.terrain_heights,tile)
	for y in range(area.position.y,area.end.y):
		for x in range(area.position.x,area.end.x):
			var cell:=Vector2i(x,y)
			if not world.walkable(cell) or world.water_tiles.has(cell): return false
			if large and absf(world.Elevation.level(world.terrain_heights,cell)-level)>0.5: return false
	if large:
		for b in world.buildings:
			for entry in b.entry_tiles():
				if area.has_point(entry): return false
	return true

static func display_name(cart: Dictionary) -> String:
	if hand_pushed(cart): return "Wheelbarrow"
	if cart.get("vehicle_kind")=="car": return {3:"Hybrid Car",4:"Electric Car"}.get(int(cart.get("grade",1)),"Car")
	if cart.get("vehicle_kind") == "lorry": return "Lorry"
	return ("Broken Pickup Truck" if cart.get("broken",false) else "Pickup Truck") if cart.get("vehicle_kind")=="pickup" else "Motorised Cart"

static func create_arrival_trucks(world) -> void:
	for record in [[Vector2i(44,48),true],[Vector2i(44,51),false]]:
		var cart:=create(world,record[0],"pickup")
		cart.broken=record[1]
		# Both arrived here; usable pickup starts completely empty of fuel/cargo.

static func assign_salvage(world,cart: Dictionary,s: SettlerData) -> bool:
	if not cart.get("broken",false) or cart.get("vehicle_kind")!="pickup": return false
	if world.settlers.any(func(p): return p.job=="SalvageTruck" and p.delivery_cart_id==int(cart.id)): return false
	if not world.assign(s,"SalvageTruck"): return false
	if not world.command_move(s,Definitions.world_tile(position(cart)),false):
		world.assign(s,"Idle"); return false
	s.delivery_cart_id=int(cart.id); s.activity="Going to salvage broken pickup"
	return true

static func assign_driver(world,cart: Dictionary,s: SettlerData) -> bool:
	if cart.get("broken",false) or int(cart.driver)>=0 or s.cart_id>=0: return false
	if not world.assign(s,"Cart"): return false
	if not world.command_move(s,Definitions.world_tile(position(cart)),false):
		world.assign(s,"Idle")
		return false
	cart.driver=s.id
	cart.auto_haul=true
	s.cart_id=int(cart.id)
	return true

# Only a boarded driver can accept a transport job. The physical load stays
# at its source until the driver arrives. Cargo switches never mix base goods.
static func assign_load(world,s:SettlerData,id:int,manual:bool) -> bool:
	var cart:Dictionary=world.get_cart(s.cart_id)
	if cart.is_empty() or int(cart.driver)!=s.id or not s.driving or not s.need_task.is_empty(): return false
	if s.combat.engaged or s.loose_target>=0 or s.carried_amount>0: return false
	if id<0 or id>=world.ground_goods.size(): return false
	var pile:Dictionary=world.ground_goods[id]
	if not compatible(cart,pile.good): return false
	var units:=mini(world.Orders.available_pile(world,id,s),world.Orders.room(world,cart,pile.good,s))
	if units<=0: return false
	if not manual and world._delivery_target(s).get("mode")!="storage": return false
	if not world.command_move(s,pile.cell,false): return false
	world.Orders.reserve(world,s,cart,pile.good,units)
	s.pickup_units=units
	s.loose_target=id
	cart.auto_haul=not manual
	cart.mode="collect"
	cart.body_good=Inventory.key(pile.good,int(pile.get("grade",1)))
	s.activity="Collecting "+str(pile.good)
	return true

static func choose_load(world,s:SettlerData) -> void:
	if not s.driving or not s.path.is_empty() or s.loose_target>=0 or world.ground_goods.is_empty(): return
	var cart:Dictionary=world.get_cart(s.cart_id)
	if not cart.get("auto_haul",false) or cart.mode!="manual" or (not s.pushing and cart.fuel_metres<=0): return
	var candidates:Array=[]
	for pile in world.ground_goods:
		if pile.quantity>=1 and room_for(cart,pile.good)>0: candidates.append(pile)
	var ranks:Array=world.Priorities.urgent(world)
	candidates.sort_custom(func(a,b):
		var one:int=world.Priorities.pile_rank(ranks,a); var two:int=world.Priorities.pile_rank(ranks,b)
		return one<two if one!=two else s.position.distance_squared_to(Definitions.tile_center(a.cell))<s.position.distance_squared_to(Definitions.tile_center(b.cell)))
	for pile in candidates:
		if assign_load(world,s,pile.id,false): return

static func cancel_load(world,cart:Dictionary) -> void:
	world.Orders.release_incoming(world,cart)
	if cart.mode=="collect":
		var driver=world.get_settler(int(cart.driver))
		if driver!=null:
			world.Orders.release_delivery(driver)
			driver.loose_target=-1
			driver.pickup_units=0
			driver.changed_data()
			driver.clear_path()
			if not driver.suspended_task.is_empty(): driver.suspended_task.loose=-1
		cart.mode="manual"

static func collect(world,cart:Dictionary,s:SettlerData) -> void:
	if not s.path.is_empty(): return
	if s.loose_target<0 or s.loose_target>=world.ground_goods.size():
		cancel_load(world,cart)
		return
	var pile:Dictionary=world.ground_goods[s.loose_target]
	if s.position.distance_to(Definitions.tile_center(pile.cell))>=1.5:
		if not world.command_move(s,pile.cell,false): cancel_load(world,cart)
		return
	var amount:=load_cargo(cart,Inventory.key(pile.good,int(pile.get("grade",1))),mini(int(pile.quantity),s.pickup_units))
	pile.quantity-=amount
	world.sync_pile(pile)
	world.Orders.release_delivery(s)
	s.loose_target=-1
	s.pickup_units=0
	cart.mode="unload" if cart.get("auto_haul",false) and amount>0 else "manual"
	cart.site=[pile.cell.x,pile.cell.y]

static func release(world,cart: Dictionary) -> void:
	cancel_load(world,cart)
	cart.auto_haul=false
	var s=world.get_settler(int(cart.driver))
	if s!=null:
		s.cart_id=-1
		s.driving=false
		s.pushing=false
		if s.need_task.is_empty(): world.assign(s,"Idle")
		else: s.suspended_task={"job":"Idle"}
	cart.driver=-1
	cart.mode="manual"

static func access(cart:Dictionary) -> int:
	if hand_pushed(cart): return Definitions.Extent.Access.FOOT
	return Definitions.Extent.Access.HEAVY if cart.get("vehicle_kind")=="lorry" else Definitions.Extent.Access.LIGHT

static func order(world,cart: Dictionary,tile: Vector2i,site: bool) -> bool:
	if cart.get("broken",false) or int(cart.driver)<0 or not world.walkable(tile): return false
	if world.navigation.get_id_path(Definitions.world_tile(position(cart)),tile,false,access(cart)).is_empty(): return false
	cancel_load(world,cart)
	cart.auto_haul=false
	cart.site=[tile.x,tile.y]
	cart.mode="site" if site else "manual"
	var s=world.get_settler(int(cart.driver))
	if s!=null and s.driving and s.need_task.is_empty(): world.command_move(s,tile,false)
	return true

static func delivery_target(world,s: SettlerData,prospective:String="") -> Dictionary:
	var good:=s.carried_good if prospective.is_empty() else prospective
	if prospective.is_empty() and s.reserved_cart>=0 and s.incoming_good==s.carried_good:
		var held:Dictionary=world.get_cart(s.reserved_cart)
		if not held.is_empty() and not held.get("broken",false) and room_for(held,s.carried_good)>0:
			return {"mode":"cart","tile":Definitions.world_tile(position(held)),"cart":s.reserved_cart}
		world.Orders.release_delivery(s)
	var nearest: Dictionary={}
	var distance:float=world._lookup.DELIVERY_RADIUS
	for cart in world._lookup.delivery_carts(world,s.position):
		if int(cart.driver)<0 or cart.mode!="site" or cart.get("broken",false): continue
		var p:=position(cart)
		var gap:=s.position.distance_to(p)
		if gap>=distance: continue
		if p.distance_to(Definitions.tile_center(DataSchema.vector2i_value(cart.site)))>1.5: continue
		if world.Orders.room(world,cart,good,s)==0: continue
		var tile:=Definitions.world_tile(p)
		if world.navigation.can_reach(Definitions.world_tile(s.position),tile):
			nearest={"mode":"cart","tile":tile,"cart":int(cart.id)}
			distance=gap
	if prospective.is_empty() and not nearest.is_empty() and s.carried_amount>0:
		world.Orders.reserve(world,s,world.get_cart(nearest.cart),s.carried_good,s.carried_amount)
	return nearest

## A driver sets down whatever they carry as they board: with full hands they would never fetch a load, and a vehicle takes
## one good at a time, so a handful of something else in it would keep it from any other.
static func set_down(world,s: SettlerData) -> void:
	if s.carried_amount<=0: return
	world.drop_goods(s.carried_good,s.carried_amount,Definitions.world_tile(s.position),s.cheat_cargo,s.carried_grade)
	world._empty_hands(s)

static func deposit(world,s: SettlerData,target: Dictionary) -> void:
	var cart:=get_cart(world,int(target.cart))
	if cart.is_empty() or cart.get("broken",false): return
	var token: String=world.Inventory.key(s.carried_good,s.carried_grade)
	var amount:=load_cargo(cart,token,mini(s.carried_amount,world.Orders.room(world,cart,s.carried_good,s)))
	world.Orders.release_delivery(s)
	s.carried_amount-=amount
	if s.carried_amount==0: world._empty_hands(s)

static func assign_delivery(world,cart: Dictionary,s: SettlerData) -> bool:
	if cart.is_empty() or cart.get("broken",false): return false
	if not Definitions.can_transport(s.carried_good,cart.get("vehicle_kind","cart")): return false
	# Fuel goes straight into a tank with room, even when the cargo bed is full.
	var fuelling := takes_fuel(cart,s.carried_good,s.carried_grade)
	if fuelling:
		var room:=tank_room(cart)
		for other in world.settlers:
			if other!=s and other.delivery_cart_id==int(cart.id) and takes_fuel(cart,other.carried_good,other.carried_grade):
				room-=other.carried_amount
		if room<=0: return false
	if not fuelling and world.Orders.room(world,cart,s.carried_good,s)==0: return false
	if not world.navigation.can_reach(Definitions.world_tile(s.position),Definitions.world_tile(position(cart))): return false
	if s.carried_amount<=0 or not world.assign(s,"DeliverCart"): return false
	s.delivery_cart_id=int(cart.id)
	if not fuelling: world.Orders.reserve(world,s,cart,s.carried_good,s.carried_amount)
	if not s.need_task.is_empty(): return true
	if world.command_move(s,Definitions.world_tile(position(cart)),false): return true
	world.assign(s,"Idle")
	return false

static func near_supply(world,at: Vector3) -> bool:
	if at.distance_to(Definitions.tile_center(world.depot))<=5: return true
	for b in world.buildings:
		if (Definitions.general_store(b.kind) or b.kind in ["workshop","advanced_workshop"]) and world.usable_building(b) and at.distance_to(Definitions.tile_center(b.entrance_tile()))<=5: return true
	return false

## MWh this vehicle would draw now. Only electric cars standing near Storage
## or a Workshop charge.
static func charge_demand(world,cart: Dictionary) -> float:
	if not electric(cart) or cart.get("broken",false): return 0.0
	var short:=tank_metres(cart)-DataSchema.number(cart.get("fuel_metres"))
	return CHARGE*short if short>1.0 and near_supply(world,position(cart)) else 0.0

static func charge(world,cart: Dictionary) -> void:
	var amount:=minf(charge_demand(world,cart),DataSchema.number(world.production_state.get("electricity")))
	if amount<=0: return
	world.production_state.electricity-=amount
	cart.fuel_metres=minf(tank_metres(cart),DataSchema.number(cart.get("fuel_metres"))+amount/CHARGE)
	world.GoodsAccounting.record(world,"electricity",0,amount)

static func driving_budget(world,s: SettlerData,wanted: float) -> float:
	var cart:=get_cart(world,s.cart_id)
	if cart.is_empty() or cart.get("broken",false): return 0.0
	if hand_pushed(cart): return wanted
	if DataSchema.number(cart.get("fuel_metres"))<=0.0001: # Float32 world positions can leave sub-millimetre residue.
		fill_up(world,cart,s.position)
	if DataSchema.number(cart.get("fuel_metres"))<=0.0001:
		# Away from Storage, burn one unit of a fuel load at a time.
		var fuel:=fuel_token(cart)
		if int(cart.cargo.get(fuel,0))<=0:
			s.activity=_dry(cart)
			s.working=false
			return 0.0
		cart.cargo[fuel]-=1
		if cart.cargo[fuel]==0: cart.cargo.erase(fuel)
		refuel(world,cart,1)
	return minf(wanted,DataSchema.number(cart.get("fuel_metres")))

static func _dry(cart: Dictionary) -> String:
	return "Out of charge — deliver a Battery to the car" if electric(cart) else "Out of fuel — deliver Diesel G2 to cart"

static func record_travel(world,s: SettlerData,distance: float) -> void:
	var cart:=get_cart(world,s.cart_id)
	if cart.is_empty(): return
	cart.fuel_metres=maxf(0,DataSchema.number(cart.get("fuel_metres"))-distance)
	cart.distance_driven=DataSchema.number(cart.get("distance_driven"))+distance
	cart.position=[s.position.x,0,s.position.z]

static func tick(world:WorldState) -> void:
	for s in world.settlers:
		if s.job!="SalvageTruck" or not s.need_task.is_empty() or s.combat.engaged: continue
		var wreck:=get_cart(world,s.delivery_cart_id)
		if wreck.is_empty() or not wreck.get("broken",false): world.assign(s,"Idle"); continue
		if s.position.distance_to(position(wreck))>=1.5:
			if s.path.is_empty(): world.command_move(s,Definitions.world_tile(position(wreck)),false)
			continue
		world.drop_goods("scrap",30,Definitions.world_tile(position(wreck)),true)
		world.GoodsAccounting.record(world,"scrap",30,0)
		world.frontier.carts.erase(wreck)
		world.assign(s,"Idle")
		s.activity="Salvaged broken pickup · collect 30 Metal Scrap"
		DebugLog.write("INFO","pickup_salvaged",{"settler":s.id,"scrap":30},world.elapsed)
	for s in world.settlers:
		if s.job!="DeliverCart" or not s.need_task.is_empty(): continue
		var target:=get_cart(world,s.delivery_cart_id)
		if target.is_empty() or target.get("broken",false):
			world.assign(s,"Idle")
			continue
		if s.position.distance_to(position(target))>=1.5:
			if s.path.is_empty() and not world.command_move(s,Definitions.world_tile(position(target)),false):
				world.assign(s,"Idle")
			continue
		if s.carried_amount>0 and takes_fuel(target,s.carried_good,s.carried_grade):
			var units:=mini(s.carried_amount,tank_room(target))
			s.carried_amount-=units
			refuel(world,target,units)
		deposit(world,s,{"cart":int(target.id)})
		world.assign(s,"Idle")
		s.manual_wait=true
	for cart in world.frontier.carts:
		if cart.get("broken",false): continue
		if electric(cart): charge(world,cart)
		var s:=world.get_settler(int(cart.driver))
		if s==null: continue
		if not s.need_task.is_empty() or s.inside_building>=0:
			s.driving=false
			s.pushing=false
			continue
		if not s.driving:
			if s.position.distance_to(position(cart))>1.2:
				if s.path.is_empty(): world.command_move(s,Definitions.world_tile(position(cart)),false)
				continue
			s.driving=true
			set_down(world,s)
		s.pushing=hand_pushed(cart)
		var p: Vector3=s.position
		cart.position=[p.x,0,p.z]
		if not electric(cart): fill_up(world,cart,p)
		s.working=not s.path.is_empty()
		s.activity=(("Pushing " if s.pushing else "Driving ") if s.working else "Waiting with ")+display_name(cart)
		if not s.pushing and not s.path.is_empty() and driving_budget(world,s,0)<=0 and DataSchema.number(cart.get("fuel_metres"))<=0.0001:
			s.activity=_dry(cart)
			s.working=false
		if cart.mode=="collect":
			collect(world,cart,s)
			continue
		if cart.mode=="substation":
			var bay:Vector2i=world.Frontier.Station.dock(world.frontier.station)
			if p.distance_to(Definitions.tile_center(bay))<1.5:
				world.Frontier.Station.transfer(world,cart)
				cart.mode="manual"
			elif s.path.is_empty(): world.command_move(s,bay,false)
			continue
		if cart.mode=="yard":
			var gate:Vector2i=world.Restoration.dock(cart.yard)
			if p.distance_to(Definitions.tile_center(gate))<1.5:
				world.Restoration.unload(world,cart.yard,cart)
				cart.mode="manual"
			elif s.path.is_empty(): world.command_move(s,gate,false)
			continue
		if cart.mode=="loading":
			world.Industry.Loose.tick(world,cart,s)
			continue
		if cart.get("keep",false) and count(cart)==0: cart.erase("keep")
		# A load taken on at a Loose Store is going somewhere: it does not turn back to Storage by itself.
		if full(cart) and not cart.get("keep",false): cart.mode="unload"
		if cart.mode=="unload":
			var target: Dictionary=world._delivery_target(s)
			if target.get("mode")!="storage":
				s.activity="Cart full — needs reachable Storage"
				continue
			if p.distance_to(Definitions.tile_center(target.tile))<1.5:
				for good in cart.cargo:
					world.stock[good]=DataSchema.number(world.stock.get(good))+cart.cargo[good]
					if good=="water":
						var store: BuildingData=world.get_building(int(target.building))
						store.inventory_buffers.water=world.Water.stored(store)+cart.cargo[good]
				cart.cargo.clear()
				cart.erase("keep")
				cart.mode="manual" if cart.get("auto_haul",false) else "site"
				if cart.mode=="manual":
					cart.site=[target.tile.x,target.tile.y]
					continue
			elif s.path.is_empty() or Definitions.world_tile(s.path[-1])!=target.tile:
				world.command_move(s,target.tile,false)
		if cart.mode in ["site","manual"] and s.path.is_empty():
			var tile:=DataSchema.vector2i_value(cart.site)
			if p.distance_to(Definitions.tile_center(tile))>=1.2: world.command_move(s,tile,false)
