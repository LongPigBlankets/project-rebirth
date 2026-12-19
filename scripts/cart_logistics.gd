extends RefCounted
## A cart keeps its cargo and assignment while its linked driver meets needs.
const Joinery := preload("res://scripts/joinery_loads.gd")
const Staples := preload("res://scripts/staple_loads.gd")
const Textiles := preload("res://scripts/textile_loads.gd")
const Machinery := preload("res://scripts/machinery_loads.gd")
const Inventory := preload("res://scripts/graded_inventory.gd")
# Full-size transformers stand upright in a single layer on the flatbed.
const LORRY_TRANSFORMERS := Vector2i(2,7)
const TRANSFORMER_LIMIT := LORRY_TRANSFORMERS.x*LORRY_TRANSFORMERS.y
const UNLOAD_FIRST := "Pickups and lorries carry one good at a time. Unload before switching goods."

static func get_cart(world,id: int) -> Dictionary:
	for cart in world.frontier.carts:
		if int(cart.id)==id: return cart
	return {}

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
		"lorry": return 1000
		_: return 20

static func hand_pushed(cart: Dictionary) -> bool:
	return cart.get("vehicle_kind")=="wheelbarrow"

static func single_good(cart: Dictionary) -> bool:
	return cart.get("vehicle_kind") in ["pickup","lorry"]

## Compare base IDs so grades keep their own quantities. An older mixed
## save can unload normally, but cannot add to the mixed load.
static func compatible(cart: Dictionary,good: String) -> bool:
	if not Definitions.can_transport(good,"cart"): return false
	if not single_good(cart): return true
	for token in cart.cargo:
		if cart.cargo[token]>0 and Inventory.good(token)!=good: return false
	return true

static func load_cargo(cart: Dictionary,token:String,available:int) -> int:
	if cart.is_empty() or cart.get("broken",false) or available<=0: return 0
	var amount:=mini(available,room_for(cart,Inventory.good(token)))
	if amount>0:cart.cargo[token]=int(cart.cargo.get(token,0))+amount
	return amount

static func create(world,tile: Vector2i,kind: String = "cart") -> Dictionary:
	var p:=Definitions.tile_center(tile)
	var cart: Dictionary={"id":world.next_id,"vehicle_kind":kind,"driver":-1,"position":[p.x,0,p.z],"site":[tile.x,tile.y],"mode":"manual","cargo":{},"fuel_metres":0.0,"distance_driven":0.0}
	world.next_id+=1
	world.frontier.carts.append(cart)
	return cart

static func display_name(cart: Dictionary) -> String:
	if hand_pushed(cart): return "Wheelbarrow"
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
	s.cart_id=int(cart.id)
	return true

static func release(world,cart: Dictionary) -> void:
	for s in world.settlers:
		if s.id!=int(cart.driver): continue
		s.cart_id=-1
		s.driving=false
		s.pushing=false
		if s.need_task.is_empty(): world.assign(s,"Idle")
		else: s.suspended_task={"job":"Idle"}
	cart.driver=-1
	cart.mode="manual"

static func order(world,cart: Dictionary,tile: Vector2i,site: bool) -> bool:
	if cart.get("broken",false) or int(cart.driver)<0 or not world.walkable(tile): return false
	if world.navigation.get_id_path(Definitions.world_tile(position(cart)),tile).is_empty(): return false
	cart.site=[tile.x,tile.y]
	cart.mode="site" if site else "manual"
	for s in world.settlers:
		if s.id==int(cart.driver) and s.driving and s.need_task.is_empty(): world.command_move(s,tile,false)
	return true

static func delivery_target(world,s: SettlerData) -> Dictionary:
	if not Definitions.can_transport(s.carried_good,"cart"): return {}
	var nearest: Dictionary={}
	var distance:=12.0
	for cart in world.frontier.carts:
		if int(cart.driver)<0 or cart.mode!="site" or cart.get("broken",false) or room_for(cart,s.carried_good)==0: continue
		var p:=position(cart)
		if p.distance_to(Definitions.tile_center(DataSchema.vector2i_value(cart.site)))>1.5: continue
		var gap:=s.position.distance_to(p)
		var tile:=Definitions.world_tile(p)
		if gap<distance and not world.navigation.get_id_path(Definitions.world_tile(s.position),tile).is_empty():
			nearest={"mode":"cart","tile":tile,"cart":int(cart.id)}
			distance=gap
	return nearest

static func deposit(world,s: SettlerData,target: Dictionary) -> void:
	if not Definitions.can_transport(s.carried_good,"cart"): return
	var cart:=get_cart(world,int(target.cart))
	if cart.is_empty() or cart.get("broken",false): return
	var token: String=world.Inventory.key(s.carried_good,s.carried_grade)
	var amount:=load_cargo(cart,token,s.carried_amount)
	s.carried_amount-=amount
	if s.carried_amount==0: world._empty_hands(s)

static func assign_delivery(world,cart: Dictionary,s: SettlerData) -> bool:
	if cart.is_empty() or cart.get("broken",false): return false
	if not Definitions.can_transport(s.carried_good,"cart"): return false
	# A stranded truck can always receive one unit directly into its tank.
	var refuel := not hand_pushed(cart) and s.carried_good=="diesel" and s.carried_grade==2 and DataSchema.number(cart.get("fuel_metres"))<=0.0001
	if not refuel and room_for(cart,s.carried_good)==0: return false
	if s.carried_amount<=0 or not world.assign(s,"DeliverCart"): return false
	s.delivery_cart_id=int(cart.id)
	return world.command_move(s,Definitions.world_tile(position(cart)),false)

static func driving_budget(world,s: SettlerData,wanted: float) -> float:
	var cart:=get_cart(world,s.cart_id)
	if cart.is_empty() or cart.get("broken",false): return 0.0
	if hand_pushed(cart): return wanted
	var remaining:=DataSchema.number(cart.get("fuel_metres"))
	if remaining<=0.0001: # Float32 world positions can leave sub-millimetre residue.
		var near_supply: bool=s.position.distance_to(Definitions.tile_center(world.depot))<=5
		for b in world.buildings:
			if b.kind in ["storage","workshop","advanced_workshop"] and world.usable_building(b) and s.position.distance_to(Definitions.tile_center(b.entrance_tile()))<=5: near_supply=true
		if int(cart.cargo.get("diesel@2",0))>0:
			cart.cargo["diesel@2"]-=1
			if cart.cargo["diesel@2"]==0: cart.cargo.erase("diesel@2")
			remaining=1000.0
		elif near_supply and DataSchema.number(world.stock.get("diesel@2"))>=1:
			world.stock["diesel@2"]-=1
			remaining=1000.0
		else:
			s.activity="Out of fuel — deliver Diesel G2 to cart"
			s.working=false
			return 0.0
		cart.fuel_metres=remaining
		world.GoodsAccounting.record(world,"diesel",0,1,2)
	return minf(wanted,remaining)

static func record_travel(world,s: SettlerData,distance: float) -> void:
	var cart:=get_cart(world,s.cart_id)
	if cart.is_empty(): return
	cart.fuel_metres=maxf(0,DataSchema.number(cart.get("fuel_metres"))-distance)
	cart.distance_driven=DataSchema.number(cart.get("distance_driven"))+distance
	cart.position=[s.position.x,0,s.position.z]

static func tick(world) -> void:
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
		if target.is_empty():
			world.assign(s,"Idle")
			continue
		if s.position.distance_to(position(target))>=1.5:
			if s.path.is_empty(): world.command_move(s,Definitions.world_tile(position(target)),false)
			continue
		if not hand_pushed(target) and s.carried_good=="diesel" and s.carried_grade==2 and s.carried_amount>0 and DataSchema.number(target.get("fuel_metres"))<=0.0001:
			s.carried_amount-=1
			target.fuel_metres=1000.0
			world.GoodsAccounting.record(world,"diesel",0,1,2)
		deposit(world,s,{"cart":int(target.id)})
		world.assign(s,"Idle")
		s.manual_wait=true
	for cart in world.frontier.carts:
		if cart.get("broken",false): continue
		for s in world.settlers:
			if s.id!=int(cart.driver): continue
			if not s.need_task.is_empty() or s.inside_building>=0:
				s.driving=false
				s.pushing=false
				continue
			if not s.driving:
				if s.position.distance_to(position(cart))>1.2:
					if s.path.is_empty(): world.command_move(s,Definitions.world_tile(position(cart)),false)
					continue
				s.driving=true
			s.pushing=hand_pushed(cart)
			var p: Vector3=s.position
			cart.position=[p.x,0,p.z]
			s.working=not s.path.is_empty()
			s.activity=(("Pushing " if s.pushing else "Driving ") if s.working else "Waiting with ")+display_name(cart)
			if not s.pushing and not s.path.is_empty() and driving_budget(world,s,0)<=0 and DataSchema.number(cart.get("fuel_metres"))<=0.0001:
				s.activity="Out of fuel — deliver Diesel G2 to cart"
				s.working=false
			if cart.mode=="substation":
				var bay:Vector2i=world.Frontier.Station.dock(world.frontier.station)
				if p.distance_to(Definitions.tile_center(bay))<1.5:
					world.Frontier.Station.transfer(world,cart)
					cart.mode="manual"
				elif s.path.is_empty(): world.command_move(s,bay,false)
				continue
			if full(cart): cart.mode="unload"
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
					cart.mode="site"
				elif s.path.is_empty() or Definitions.world_tile(s.path[-1])!=target.tile:
					world.command_move(s,target.tile,false)
			if cart.mode in ["site","manual"] and s.path.is_empty():
				var tile:=DataSchema.vector2i_value(cart.site)
				if p.distance_to(Definitions.tile_center(tile))>=1.2: world.command_move(s,tile,false)
