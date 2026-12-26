extends RefCounted
## The durable claim lives with its owner. No second copy to restore or leave
## behind on death. Order acceptance is serial, with no movement until it ends.
static func vehicle_only(good:String) -> bool:
	# Oversized machinery can wait at a dispatch point even when a worker
	# cannot lift it. The same check validates ground goods on save restore.
	if Definitions.can_transport(good,"settler") and Definitions.GOODS[good].transport_class!="oversize": return false
	for method in ["cart","pickup","lorry","wheelbarrow"]:
		if Definitions.can_transport(good,method): return true
	return false

# Work and shelter orders can also be suspended while the owner is away.
static func destroyed(world,id:int) -> void:
	for s in world.settlers:
		if s.workplace_id==id or s.resting_building_id==id:
			if s.need_task=="sleep":
				if s.inside_building>=0 and not world.Access.exit_tent(world,s): continue
				s.clear_path()
				world.Needs.resume(world,s)
			elif s.cart_id<0: world.assign(s,"Idle")
		if s.suspended_task.get("workplace",-1)==id or s.suspended_task.get("rest",-1)==id:
			s.suspended_task={"job":"Idle"}
			s.work_tile=Vector2i(-1,-1)
		if s.water_source.get("building",-1)==id:
			s.water_source={}
			if s.need_task=="water": s.clear_path()

static func release_delivery(s:SettlerData) -> void:
	s.reserved_cart=-1
	s.incoming_good=""
	s.incoming_units=0

static func cancel(world,s:SettlerData) -> void:
	release_delivery(s)
	s.pickup_units=0
	s.harvest_units=0
	s.loose_target=-1
	s.delivery_cart_id=-1
	world.Needs.return_meal(world,s)
	s.eating_until=0

static func available_pile(world,id:int,exclude:SettlerData=null) -> int:
	var free:=int(world.ground_goods[id].quantity)
	for other in world.settlers:
		if other!=exclude and other.loose_target==id: free-=other.pickup_units
	return maxi(0,free)

static func available_deposit(world,id:int,s:SettlerData) -> int:
	var free:=int(world.resources[id].quantity)
	for other in world.settlers:
		if other!=s and other.resource_id==id: free-=other.harvest_units
	return maxi(0,free)

# Physical capacity, one-good restrictions and deck limits apply to incoming
# cargo together with the load already present. All grades share the deck.
static func room(world,cart:Dictionary,good:String,exclude:SettlerData=null) -> int:
	if world.Carts.room_for(cart,good)<=0: return 0
	var pending:=cart.duplicate()
	pending.cargo=cart.cargo.duplicate()
	for other in world.settlers:
		if other==exclude or other.reserved_cart!=int(cart.id) or other.incoming_units<=0: continue
		var base:String=other.incoming_good
		pending.cargo[base]=int(pending.cargo.get(base,0))+other.incoming_units
	return world.Carts.room_for(pending,good)

static func reserve(world,s:SettlerData,cart:Dictionary,good:String,amount:int) -> int:
	var units:=mini(amount,room(world,cart,good,s))
	if units<=0: return 0
	s.reserved_cart=int(cart.id)
	s.incoming_good=good
	s.incoming_units=units
	if cart.get("vehicle_kind")=="lorry" and world.Carts.count(cart)==0:
		cart.body_good=good
	return units

static func release_incoming(world,cart:Dictionary) -> void:
	for s in world.settlers:
		if s.reserved_cart!=int(cart.id): continue
		release_delivery(s)
		if s.job=="DeliverCart":
			s.clear_path()
			world.assign(s,"Idle")
		elif s.suspended_task.get("job")=="DeliverCart":
			s.suspended_task={"job":"Idle"}
			s.delivery_cart_id=-1
		elif s.job=="Haul": s.clear_path()
