extends RefCounted
## Storekeepers (owner, 2026-12-25): people assigned to a store either keep it full or give out what it holds. A keeper of a
## Liquid Storage or a Coolant Tank fetches water from the river, or carries it out to Coolant Tanks, gardens and Storage.
## A keeper of any other store brings in the goods lying about that it takes, or carries its goods to vehicles parked
## beside it and to repair sites nearby. Production still draws on the settlement's stock without anyone carrying it.
## Who is where follows from what each keeper holds and where they stand, so nothing needs to be planned or saved.
const Coolant=preload("res://scripts/coolant.gd")
const Loose=preload("res://scripts/loose_store.gd")
const Pallets=preload("res://scripts/pallet_store.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
const Water=preload("res://scripts/water_access.gd")
const FILL:="fill"
const GIVE:="give"
const TASK:="keep"
## Drinking water a keeper brings to a Storage, or keeps topped up there, in litres. Provisional.
const DRINKING:=100.
## How far a keeper carries goods to a parked vehicle or a repair site, in metres. Provisional.
const VEHICLES:=30.
const SITES:=500.
const CLOSE:=1.2

static func keeps(kind:String) -> bool: return Definitions.keeper_slots(kind)>0
static func duty(b) -> String: return str(b.stats.get("duty",FILL))
## The good to give out. A Loose Store has only the one; elsewhere "" tops up what a vehicle already carries.
static func gives(b) -> String: return Loose.good(b) if Loose.is_store(b.kind) else str(b.stats.get("give",""))
static func set_duty(b,to:String,good:String="") -> bool:
	if b==null or not keeps(b.kind) or to not in [FILL,GIVE] or not (good.is_empty() or takes(b,good)): return false
	b.stats.duty=to; b.stats.give=good; b._snapshot_revision+=1
	return true
static func takes(b,good:String) -> bool:
	if not Definitions.GOODS.has(good): return false
	if Coolant.vessel(b.kind): return good=="water"
	if Loose.is_store(b.kind): return good==Loose.good(b)
	return Pallets.takes(good) if Pallets.is_store(b.kind) else not Definitions.building_only(good)
## The goods this store could give out now, for the player to choose from.
static func choices(world,b) -> Array:
	var out:=[]
	for token in world.stock:
		var good:=Inventory.good(token)
		if world.stock[token]>=1. and good not in out and takes(b,good) and good!="water" and SettlerData.new().can_carry(good,Inventory.grade(token)): out.append(good)
	if not gives(b).is_empty() and gives(b) not in out: out.append(gives(b))
	return out

static func tick(world) -> void:
	for s in world.settlers:
		if s.job!="Work" or s.workplace_id<0 or not s.need_task.is_empty() or s.eating or s.driving or s.combat.engaged or s.hold_seconds>0: continue
		var b=world.get_building(s.workplace_id)
		if b==null or b.under_construction or not keeps(b.kind): continue
		s.auto_task=TASK
		if not world.usable_building(b): s.activity="Resting at workplace"; continue
		if not s.path.is_empty():
			world.Skills.record(world,s,"logistics",Definitions.TICK)
			continue
		if duty(b)==GIVE: _give(world,b,s)
		else: _fill(world,b,s)

static func _fill(world,b,s) -> void:
	if s.carried_amount>0:
		if not takes(b,s.carried_good): world.Carts.set_down(world,s); return
		_say(s,"Bringing %s to %s"%[_name(s.carried_good),b.display_name])
		if _home(world,b,s): _put_in(world,b,s)
		return
	if not Coolant.vessel(b.kind):
		var pile:=_pile(world,b,s)
		if not pile.is_empty():
			_say(s,"Fetching %s"%_name(pile.good))
			if _go(world,s,pile.cell): _pick_up(world,s,pile)
			return
		if not Definitions.general_store(b.kind) or Water.stored(b)>DRINKING-1.: _wait(world,b,s,"Nothing to fetch"); return
	elif Coolant.capacity(b.kind)-Coolant.stored(b)<1.: _wait(world,b,s,"It is full"); return
	var bank:=_bank(world,s)
	if bank==NOWHERE: _wait(world,b,s,"No way to the river"); return
	_say(s,"Fetching water")
	if not _go(world,s,bank): return
	var room:=Coolant.capacity(b.kind)-Coolant.stored(b) if Coolant.vessel(b.kind) else DRINKING-Water.stored(b)
	_take(s,"water",1,mini(_load("water"),ceili(room)))
	world.GoodsAccounting.record(world,"water",s.carried_amount,0)

static func _give(world,b,s) -> void:
	var good:String=s.carried_good if s.carried_amount>0 else "water" if Coolant.vessel(b.kind) else gives(b)
	if s.carried_amount>0 and not takes(b,good): world.Carts.set_down(world,s); return
	var grade:int=s.carried_grade if s.carried_amount>0 else 0
	var to:=_wanting(world,b,s,good,grade)
	if s.carried_amount>0:
		if to.is_empty():
			_say(s,"Taking %s back"%_name(good))
			if _home(world,b,s): _put_in(world,b,s)
			return
		_say(s,"Carrying %s to %s"%[_name(good),to.name])
		if _go(world,s,to.tile): _hand_over(world,s,to)
		return
	if to.is_empty(): _wait(world,b,s,"Nobody needs anything from here"); return
	_say(s,"Loading %s"%_name(to.good))
	if not _home(world,b,s): return
	if Coolant.vessel(b.kind):
		var n:=mini(mini(_load("water"),int(to.room)),int(Coolant.stored(b)))
		b.inventory_buffers.water=Coolant.stored(b)-n; _take(s,"water",1,n); return
	var token:String=to.token
	var n:=mini(mini(_load(to.good),int(to.room)),int(world.stock[token]))
	world.stock[token]-=n; _take(s,to.good,Inventory.grade(token),n)

## Where this keeper should carry goods next: the most important place first, then the nearest. Empty when nobody is waiting.
static func _wanting(world,b,s,good:String,grade:int) -> Dictionary:
	var found:=[]
	if Coolant.vessel(b.kind):
		if s.carried_amount<=0 and Coolant.stored(b)<1.: return {}
		for other in world.buildings:
			if other==b or not world.usable_building(other): continue
			var room:=0.
			if other.kind in Coolant.TANKS and b.kind in Coolant.STORES: room=Coolant.capacity(other.kind)-Coolant.stored(other)
			elif Coolant.basin(other.kind)>0. and (other.kind!="heat_source" or world.Industry.boils(other)): room=Coolant.basin(other.kind)-Coolant.stored(other)
			elif Definitions.general_store(other.kind): room=DRINKING-Water.stored(other)
			if room>=1.: found.append({"to":"building","id":other.id,"name":other.display_name,"good":"water","room":room,"rank":other.priority,"at":other.world_position()})
	else:
		var here:Vector3=b.world_position()
		for cart in world.frontier.carts:
			var at:Vector3=world.Carts.position(cart)
			if cart.mode!="manual" or cart.get("broken",false) or not cart.get("path",[]).is_empty() or here.distance_to(at)>VEHICLES: continue
			var token:=_token(world,b,s,good,grade)
			if good.is_empty():
				for t in cart.cargo:
					if cart.cargo[t]>0 and takes(b,Inventory.good(t)): token=_token(world,b,s,Inventory.good(t),0); break
			if token.is_empty(): continue
			var room:int=world.Carts.room_for(cart,Inventory.good(token))
			if room>0: found.append({"to":"cart","id":int(cart.id),"name":"the vehicle","good":Inventory.good(token),"token":token,"room":room,"rank":b.priority,"at":at})
		for key in world.Restoration.SITES:
			var tile:Vector2i=world.Restoration.dock(key)+Vector2i.LEFT; var at:=Definitions.tile_center(tile)
			if here.distance_to(at)>SITES: continue
			for line in world.Restoration.shortfall(world,key):
				if not good.is_empty() and line.good!=good: continue
				var token:=_token(world,b,s,line.good,grade,int(line.min_grade))
				if not token.is_empty(): found.append({"to":"site","id":key,"name":"the "+str(world.Restoration.SITES[key].title).to_lower(),"good":line.good,"token":token,"room":int(line.qty),"rank":b.priority,"at":at,"tile":tile}); break
	found.sort_custom(func(one,two):
		if one.rank!=two.rank: return one.rank<two.rank
		return s.position.distance_squared_to(one.at)<s.position.distance_squared_to(two.at))
	for to in found:
		if not to.has("tile"): to.tile=Definitions.world_tile(to.at) if to.to=="cart" else _door(world,world.get_building(to.id),s)
		if to.tile!=NOWHERE and world.navigation.can_reach(Definitions.world_tile(s.position),to.tile): return to
	return {}
## The stock entry to take this good from: what the keeper already holds, or the grade there is most of.
static func _token(world,b,s,good:String,grade:int,least:int=1) -> String:
	if good.is_empty() or not takes(b,good): return ""
	if grade>0: return Inventory.key(good,grade) if good==s.carried_good and grade>=least else ""
	var best:=""
	for t in world.stock:
		if Inventory.good(t)==good and Inventory.grade(t)>=least and world.stock[t]>=1. and s.can_carry(good,Inventory.grade(t)) and (best.is_empty() or world.stock[t]>world.stock[best]): best=t
	return best
static func _hand_over(world,s,to:Dictionary) -> void:
	var token:String=Inventory.key(s.carried_good,s.carried_grade); var given:=0
	match to.to:
		"cart": given=world.Carts.load_cargo(world.get_cart(to.id),token,s.carried_amount)
		"site": given=world.Restoration.accept(world,to.id,token,s.carried_amount)
		"building":
			var other=world.get_building(to.id); given=mini(s.carried_amount,ceili(to.room))
			if Definitions.general_store(other.kind): Inventory.add(world.stock,"water",given,1)
			other.inventory_buffers.water=minf(Coolant.stored(other)+given,Coolant.stored(other)+to.room)
	_set_down(world,s,given)

static func _put_in(world,b,s) -> void:
	if Coolant.vessel(b.kind):
		var room:=Coolant.capacity(b.kind)-Coolant.stored(b)
		if room<=Coolant.NONE: _say(s,"Waiting: %s is full"%b.display_name); return
		var n:=mini(s.carried_amount,ceili(room)); Coolant.fill(b,n); _set_down(world,s,n); return
	Inventory.add(world.stock,s.carried_good,s.carried_amount,s.carried_grade)
	if s.carried_good=="water": b.inventory_buffers.water=Water.stored(b)+s.carried_amount
	_set_down(world,s,s.carried_amount)

## The pile to fetch next: beside the most important building first, then the nearest one.
static func _pile(world,b,s) -> Dictionary:
	if s.loose_target>=0 and s.loose_target<world.ground_goods.size():
		var kept:Dictionary=world.ground_goods[s.loose_target]
		if kept.quantity>=1 and takes(b,kept.good) and world.navigation.can_reach(Definitions.world_tile(s.position),kept.cell): return kept
	s.loose_target=-1; s.pickup_units=0
	var ranks:Array=world.Priorities.urgent(world)
	var found:Array=world.ground_goods.filter(func(p): return p.quantity>=1 and takes(b,p.good) and world.pickup_capacity(s,p)>0 and world.Orders.available_pile(world,p.id,s)>0)
	found.sort_custom(func(one,two):
		var urgent:=[world.Priorities.pile_rank(ranks,one),world.Priorities.pile_rank(ranks,two)]
		return urgent[0]<urgent[1] if urgent[0]!=urgent[1] else s.position.distance_squared_to(Definitions.tile_center(one.cell))<s.position.distance_squared_to(Definitions.tile_center(two.cell)))
	for pile in found:
		if not world.navigation.can_reach(Definitions.world_tile(s.position),pile.cell): continue
		s.loose_target=pile.id; s.pickup_units=mini(_load(pile.good),world.Orders.available_pile(world,pile.id,s))
		return pile
	return {}
static func _pick_up(world,s,pile:Dictionary) -> void:
	var n:=mini(int(pile.quantity),mini(_load(pile.good),maxi(1,s.pickup_units)))
	s.cheat_cargo=pile.get("cheat_spawned")==true
	_take(s,pile.good,int(pile.get("grade",1)),n); pile.quantity-=n; world.sync_pile(pile)
	s.loose_target=-1; s.pickup_units=0

const NOWHERE:=Vector2i(-1,-1)
static func _bank(world,s) -> Vector2i:
	var near:=[]
	for tile in world.river_banks: near.append([s.position.distance_squared_to(Definitions.tile_center(tile)),tile])
	near.sort()
	for i in mini(60,near.size()):
		if near[i][0]<CLOSE*CLOSE or Water.free_access(world,s,near[i][1]) and world.navigation.can_reach(Definitions.world_tile(s.position),near[i][1]): return near[i][1]
	return NOWHERE
static func _door(world,b,s) -> Vector2i:
	var from:=Definitions.world_tile(s.position)
	for tile in [b.entrance_tile()]+b.stands():
		if world.walkable(tile) and world.navigation.can_reach(from,tile): return tile
	return NOWHERE
## True once the keeper stands at the place; otherwise sends them there.
static func _go(world,s,tile:Vector2i) -> bool:
	if s.position.distance_to(Definitions.tile_center(tile))<CLOSE: s.working=true; return true
	var words:=s.activity as String
	s.activity=words if world.command_move(s,tile,false) else "No way there"
	return false
static func _home(world,b,s) -> bool:
	if s.work_tile not in b.work_tiles() or not world.walkable(s.work_tile): s.work_tile=world.Access.available(world,s,b.work_tiles())
	if s.work_tile==NOWHERE: s.activity="No way to %s"%b.display_name; return false
	return _go(world,s,s.work_tile)
static func _wait(world,b,s,why:String) -> void:
	if _home(world,b,s): s.working=false
	_say(s,"Keeping %s · %s"%[b.display_name,why])
static func _say(s,words:String) -> void: s.activity=words
static func _name(good:String) -> String: return str(Definitions.GOODS[good].name).to_lower()
static func _load(good:String) -> int: return maxi(1,Definitions.units_that_fit(good,SettlerData.KEEPER_LOAD))
static func _take(s,good:String,grade:int,n:int) -> void:
	if n<=0: return
	s.carried_good=good; s.carried_grade=grade; s.carried_amount=n
static func _set_down(world,s,n:int) -> void:
	s.carried_amount-=n
	if s.carried_amount<=0: world._empty_hands(s)

## What the inspector says about its keepers now.
static func report(world,b) -> String:
	var here:Array=world.settlers.filter(func(s): return world.assigned_to(s,b.id))
	if here.is_empty(): return "No storekeeper. Assign one to %s"%("keep it full" if duty(b)==FILL else "give out what it holds")
	return "\n".join(here.map(func(s): return "%s · %s"%[s.display_name,s.activity]))
static func hint(b) -> String:
	if Coolant.vessel(b.kind): return "A storekeeper keeps it full with river water, %d L a trip, or carries its water out: to Coolant Tanks, gardens and Storage."%_load("water")
	return "A storekeeper brings in goods lying on the ground that belong here, or carries goods out to vehicles parked within %.0f m and to repair sites. %d kg a trip."%[VEHICLES,int(SettlerData.KEEPER_LOAD)]
