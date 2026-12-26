extends RefCounted
## Physical return trips interrupt, then restore, the previous player/AI assignment.
const DAY:=86400.0
const DRINK:=21600.0
const SLEEP_DURATION:=28800.0
const REST_THRESHOLD:=DAY*0.20
const Water=preload("res://scripts/water_access.gd")
const Rest=preload("res://scripts/accommodation.gd")

## Below 20% someone who has gone a whole day without sleep drops everything
## to find a bed. A poor bed also leaves people below 20%, but another hour in
## it is no better, so they keep to the usual night. Changes on the half hour
## only, when the needs are recounted.
static func tired(world,s:SettlerData) -> bool:
	return s.sleep_seconds<REST_THRESHOLD and floorf(world.elapsed/Definitions.NEED_INTERVAL)*Definitions.NEED_INTERVAL-s.slept_at>=DAY

static func supply_tile(world, s: SettlerData) -> Vector2i:
	var destination: Dictionary=world._delivery_target(s)
	return destination.get("tile",world.depot)

static func at_supply(world,s: SettlerData) -> bool:
	return s.path.is_empty() and world.near_supply(s) and s.position.distance_to(Definitions.tile_center(supply_tile(world,s)))<1.5

static func equip_water(world,s: SettlerData) -> bool:
	if s.bottle=="bottled_water": return true
	if DataSchema.number(world.stock.get("bottled_water"))>=1:
		world.stock.bottled_water-=1
		if s.bottle=="bottles": world.stock.bottles+=1
	elif (s.bottle=="bottles" or DataSchema.number(world.stock.get("bottles"))>=1) and Water.consume_nearby(world,s):
		if s.bottle!="bottles": world.stock.bottles-=1
		world.GoodsAccounting.record(world,"bottles",0,1)
		world.GoodsAccounting.record(world,"bottled_water",1,0)
	else: return false
	s.bottle="bottled_water"
	s.water_capacity=DAY
	s.water_seconds=DAY
	s.water_credit=s.need_drain
	s.changed_data()
	s.health_components.water=1.0
	DebugLog.write("INFO","bottle_equipped",{"settler":s.id,"remaining_empty_stock":world.stock.bottles,"remaining_filled_stock":world.stock.bottled_water},world.elapsed)
	return true

# Unavailable to other consumers, but counted as reserved until arrival.
static func reserve_meal(world,s:SettlerData) -> bool:
	if not s.meal_good.is_empty(): return true
	var meal_options:Array[String]=[]
	if world._lookup.assigning: meal_options=world._lookup.meal_options
	if meal_options.is_empty():
		for prepared in [true,false]:
			for good in Definitions.GOODS:
				if (good in Definitions.PREPARED_FOODS)==prepared and "food" in Definitions.GOODS[good].tags:
					meal_options.append(good)
					if good in ["tinned_goods","cooked_food"]:
						for row in Definitions.GOOD_GRADES:
							if row.good_id==good and row.level>1: meal_options.append(world.Inventory.key(good,row.level))
	for good in meal_options:
		if world.stock.get(good,0)>=1:
			world.stock[good]-=1
			s.meal_good=good
			return true
	return false

static func return_meal(world,s:SettlerData) -> void:
	if not s.meal_good.is_empty():
		world.stock[s.meal_good]=world.stock.get(s.meal_good,0)+1
		s.meal_good=""

static func start_meal(world,s:SettlerData) -> void:
	world.GoodsAccounting.record(world,world.Inventory.good(s.meal_good),0,1,world.Inventory.grade(s.meal_good))
	s.meal_good=""
	s.eating=true
	s.activity="Eating"
	s.eating_until=(ceilf(world.elapsed/Definitions.EAT_DURATION)+1)*Definitions.EAT_DURATION

static func interrupt(world,s: SettlerData, task: String,requested_bed:BuildingData=null) -> void:
	if s.eating_until>world.elapsed: return
	if task!="food": return_meal(world,s)
	if s.need_task in world.support.TASKS and task!=s.need_task: world.support.cancel(world,s)
	if s.driving and world._core!=null: world._core.exit_grid=false
	s.driving=false
	s.pushing=false
	if task!="sleep" or s.need_task!="sleep": s.scheduled_wake_at=-1.0
	if s.need_task.is_empty():
		s.suspended_task={"job":s.job,"workplace":s.workplace_id,"rest":s.resting_building_id,"preferred":s.preferred_resource_id,"resource":s.resource_id,"auto":s.auto_task,"manual":s.manual_wait,"loose":s.loose_target,"progress":s.task_progress}
		if not s.path.is_empty():
			var end: Vector3=s.path[-1]
			s.suspended_task.destination=[end.x,end.y,end.z]
	if s.need_task=="water" and task!="water": world._lookup.claim_store(s,-1)
	s.need_task=task
	s.job="Needs"
	s.workplace_id=-1
	s.resting_building_id=-1
	s.working=false
	s.eating=false
	s.clear_path()
	if task=="water":
		route_water(world,s)
		return
	if task=="food" and not reserve_meal(world,s):
		s.starving=true
		s.changed_data()
		s.health_components.food=0
		s.activity="Waiting for food"
		return
	if task=="sleep":
		var home:BuildingData=requested_bed if requested_bed!=null else world.Restoration.home(world,s)
		var candidates:Array=[home] if home!=null else world._lookup.bed_candidates(world)
		for b in candidates:
			if world.Access.bed_available(world,b,s):
				var entry: Vector2i=world.Access.bed_entry(world,s,b)
				if entry==Vector2i(-1,-1): continue
				s.need_target=entry
				s.resting_building_id=b.id
				break
		if s.resting_building_id<0: return
	else: s.need_target=supply_tile(world,s)
	if not world.command_move(s,s.need_target,false):
		resume(world,s)
		return
	s.activity="Returning for "+task

static func route_water(world,s: SettlerData) -> bool:
	if world.elapsed<s.water_retry_at: return false
	var observer=world._profile
	if observer!=null: observer.begin_water()
	var source:=Water.choose(world,s)
	if observer!=null: observer.end_water(&"choose",source.get("kind","unavailable"))
	s.clear_path()
	world._lookup.claim_store(s,source.get("building",-1))
	if source.is_empty():
		s.water_retry_at=world.elapsed+Definitions.JOB_INTERVAL
		s.water_source={}
		s.activity="No reachable river or stocked water storage"
		return false
	s.water_source={"kind":source.kind,"building":source.building}
	s.need_target=source.tile
	if observer!=null: observer.begin_water()
	var routed:bool=world.command_move(s,s.need_target,false)
	if observer!=null: observer.end_water(&"route","routed" if routed else "failed")
	if not routed:
		world._lookup.claim_store(s,-1)
		s.water_source={}
		s.water_retry_at=world.elapsed+Definitions.JOB_INTERVAL
		return false
	s.activity="Going to river to drink" if source.kind=="river" else "Going to stored water"
	return true

static func drink(world,s: SettlerData) -> void:
	if not Water.valid(world,s) or not Water.free_access(world,s,s.need_target):
		if not route_water(world,s): return
	if s.position.distance_to(Definitions.tile_center(s.need_target))>=1.5:
		if s.path.is_empty(): world.command_move(s,s.need_target,false)
		return
	s.clear_path()
	# A manual river trip must not turn a carried day's supply into six hours.
	if s.bottle=="bottled_water" and s.water_seconds>0:
		resume(world,s)
		leave_access(world,s)
		return
	if s.water_source.kind=="storage":
		if equip_water(world,s):
			resume(world,s)
			leave_access(world,s)
			return
		if not Water.consume_at(world,world.get_building(int(s.water_source.building))):
			route_water(world,s)
			return
	elif s.water_source.kind=="river":
		for side in Water.SIDES:
			var tile:Vector2i=s.need_target+side
			if world.water_tiles.has(tile):
				world._rivers.withdraw(world,tile,.002)
				break
	s.water_capacity=DRINK
	s.water_seconds=DRINK
	s.water_credit=s.need_drain
	s.changed_data()
	s.health_components.water=1.0
	resume(world,s)
	leave_access(world,s)

static func leave_access(world,s: SettlerData,doors: Array=[]) -> void:
	if s.job!="Idle" or not s.path.is_empty() or s.manual_wait: return
	var offsets:Array=[Vector2i(2,0),Vector2i(-2,0),Vector2i(0,2),Vector2i(0,-2)]
	# A busy door needs more room than the four nearest spots.
	if not doors.is_empty():
		for radius in range(3,8):
			for y in range(-radius,radius+1):
				for x in range(-radius,radius+1):
					if maxi(absi(x),absi(y))==radius: offsets.append(Vector2i(x,y))
	for offset in offsets:
		var tile: Vector2i=s.need_target+offset
		if tile in doors: continue
		if tile not in world.river_banks and Water.free_access(world,s,tile) and world.command_move(s,tile,false): return

static func resume(world,s: SettlerData) -> void:
	return_meal(world,s)
	s.water_retry_at=0
	if s.need_task=="water": world._lookup.claim_store(s,-1)
	s.water_source={}
	var previous:=s.suspended_task
	s.need_task=""
	s.suspended_task={}
	s.eating=false
	s.job=DataSchema.string_value(previous.get("job"),"Idle")
	s.workplace_id=int(DataSchema.number(previous.get("workplace"),-1))
	s.resting_building_id=int(DataSchema.number(previous.get("rest"),-1))
	s.preferred_resource_id=int(DataSchema.number(previous.get("preferred"),-1))
	s.resource_id=int(DataSchema.number(previous.get("resource"),-1))
	s.auto_task=DataSchema.string_value(previous.get("auto"))
	s.manual_wait=previous.get("manual")==true
	s.loose_target=int(DataSchema.number(previous.get("loose"),-1))
	s.task_progress=DataSchema.number(previous.get("progress"))
	if s.cart_id>=0:
		var cart: Dictionary=world.Carts.get_cart(world,s.cart_id)
		if not cart.is_empty():
			s.job="Cart"
			world.command_move(s,Definitions.world_tile(world.Carts.position(cart)),false)
			return
	var destination: Array=DataSchema.array(previous.get("destination"))
	if destination.size()==3:
		if not world.command_move(s,Definitions.world_tile(Vector3(DataSchema.number(destination[0]),0,DataSchema.number(destination[2]))),false):
			world.assign(s,"Idle")
			return
	elif s.workplace_id>=0:
		var b=world.get_building(s.workplace_id)
		# Builders return to an open site too, not only to a finished building.
		if world.usable_building(b) or (b!=null and b.under_construction and b.enabled and b.condition>0 and b.hp>0):
			var slot:=s.work_tile
			if slot not in b.work_tiles() or not world.walkable(slot):
				slot=world.Access.available(world,s,b.work_tiles())
			if slot!=Vector2i(-1,-1):
				s.work_tile=slot
				world.command_move(s,slot,false)
	elif s.resting_building_id>=0:
		var b=world.get_building(s.resting_building_id)
		if world.usable_building(b): world.command_move(s,b.entrance_tile(),false)
	s.activity="Waiting for instructions" if s.manual_wait else "Resuming "+s.job

static func can_provision(world,s: SettlerData) -> bool:
	return s.bottle!="bottled_water" and (s.bottle=="bottles" or DataSchema.number(world.stock.get("bottles"))>=1 or DataSchema.number(world.stock.get("bottled_water"))>=1)

static func dispatch(world,s: SettlerData,night: bool) -> void:
	if s.eating_until>world.elapsed: return
	if s.need_task=="water" and not s.path.is_empty(): return
	if s.need_task=="sleep" and s.inside_building>=0 and s.scheduled_wake_at>world.elapsed and world.usable_building(world.get_building(s.inside_building)): return
	# Active services, holds and bedtime can need retries. A healthy worker
	# only wakes on a depletion alarm or an opportunity to provision.
	if s.need_task.is_empty() and not s.combat.engaged and s.inside_building<0 and s.hold_seconds<=0:
		s.fear=0
		if not world.needs_enabled: return
		if not s._needs_due and (not night or int(world.elapsed)%Definitions.JOB_INTERVAL!=0):
			if s.path.is_empty() and world.near_supply(s) and can_provision(world,s) and at_supply(world,s):
				equip_water(world,s)
			return
		s._needs_due=false
	begin(world,s)

static func begin(world,s: SettlerData) -> void:
	if s.need_task in world.support.TASKS or s.combat.engaged: return
	s.fear=0
	if s.inside_building>=0:
		service(world,s)
		return
	# A missed night triggers recovery before ordinary move-order holds.
	# Crews at a remote site camp there at nightfall instead.
	if world.needs_enabled and tired(world,s) and not world.Restoration.encamped(world,s):
		s.hold_seconds=0
		if s.need_task not in ["sleep","water"]:
			interrupt(world,s,"sleep")
			return
	if world.Access.hold(world,s): return
	if world.needs_enabled and s.water_seconds<=0 and not s.need_task.is_empty() and s.need_task!="water":
		s.eating=false
		interrupt(world,s,"water")
	if not s.need_task.is_empty():
		service(world,s)
		return
	if not world.needs_enabled: return
	if can_provision(world,s) and at_supply(world,s): equip_water(world,s)
	if s.water_seconds<=0: interrupt(world,s,"water")
	elif s.food_seconds<=0: interrupt(world,s,"food")
	elif world.hour_of_day()>=22.0 or world.hour_of_day()<6.0:
		if int(world.elapsed)%Definitions.JOB_INTERVAL!=0: return
		bedtime(world,s)

static func bedtime(world,s:SettlerData) -> void:
	var home:BuildingData=world.Restoration.home(world,s)
	if home==null and world.Restoration.encamped(world,s): return
	# No tent: keep existing work instead of trapping everyone at supplies.
	var available:=home!=null
	for building in ([] if available else world._lookup.bed_candidates(world)):
		if building.kind=="tent" and world.Access.bed_available(world,building,s):
			available=true
			break
	if not available: return
	interrupt(world,s,"sleep")
	if s.resting_building_id<0:
		resume(world,s)
		return
	s.scheduled_wake_at=(floorf(world.elapsed/DAY)+(1.0 if world.hour_of_day()>=22.0 else 0.0))*DAY+6.0*3600.0

static func finish_meal(world,s:SettlerData) -> void:
	s.eating_until=0
	s.food_seconds=DAY
	s.food_access=1.0
	s.changed_data()
	s.health_components.food=1.0
	s.last_eaten_day=world.day_index()
	s.starving=false
	resume(world,s)

static func wake(world,s:SettlerData) -> void:
	var bed:BuildingData=world.get_building(s.inside_building)
	if not world.Access.exit_tent(world,s): return
	s.sleep_seconds=Rest.refill(world,s,bed,s.sleep_progress,s.heated_seconds)
	if s.sleep_progress>0:
		Rest.rise(world,s)
		Rest.adjust(world,s,bed)
		s.slept_at=world.elapsed
	s.health_components.sleep=minf(1,s.sleep_seconds/DAY)
	s.sleep_progress=0
	s.heated_seconds=0
	s.scheduled_wake_at=-1
	if s.suspended_task.get("job")=="Rest": s.suspended_task={"job":"Idle"}
	resume(world,s)

static func service(world,s: SettlerData) -> void:
	if s.need_task in world.support.TASKS: return
	if s.eating_until>0:
		if world.elapsed<s.eating_until: return
		finish_meal(world,s)
		return
	if s.inside_building>=0:
		var finished: bool=world.elapsed>=s.scheduled_wake_at if s.scheduled_wake_at>=0 else s.sleep_progress>=SLEEP_DURATION
		if not finished and world.usable_building(world.get_building(s.inside_building)): return
		wake(world,s)
		return
	if s.need_task=="sleep" and s.scheduled_wake_at>=0 and world.elapsed>=s.scheduled_wake_at:
		s.scheduled_wake_at=-1
		resume(world,s)
		return
	if s.need_task=="water":
		if not s.path.is_empty(): return
		drink(world,s)
		return
	if not s.path.is_empty(): return
	if s.need_task=="sleep" and s.resting_building_id<0 and s.water_seconds<=0:
		interrupt(world,s,"water")
		return
	if s.need_task=="sleep" and s.resting_building_id<0:
		s.activity="Waiting for a bed"
		if int(world.elapsed)%Definitions.JOB_INTERVAL==0: interrupt(world,s,"sleep")
		return
	arrive(world,s)

static func arrive(world,s:SettlerData) -> void:
	if s.need_task=="food" and s.meal_good.is_empty():
		if not reserve_meal(world,s): return
		s.need_target=supply_tile(world,s)
	if s.position.distance_to(Definitions.tile_center(s.need_target))>=1.5:
		world.command_move(s,s.need_target,false)
		return
	# Anyone with work picks up a spare Tool while at Storage anyway. Only jobs that need one make the trip for it.
	if world.needs_enabled and not s.basic_tool and s.need_task!="tool" and int(DataSchema.number(s.suspended_task.get("workplace"),-1))>=0 and at_supply(world,s): world.Inventory.equip(world,s)
	if world.needs_enabled and s.need_task!="food" and s.food_seconds<=0 and at_supply(world,s) and reserve_meal(world,s):
		s.need_task="food"
		start_meal(world,s)
		return
	if world.needs_enabled and s.need_task!="water" and s.water_seconds<=0 and at_supply(world,s):
		if not equip_water(world,s) and Water.consume_nearby(world,s):
			s.water_credit=s.need_drain
			s.water_seconds=DRINK
			s.water_capacity=DRINK
			s.changed_data()
			s.health_components.water=1.0
	match s.need_task:
		"provision":
			equip_water(world,s)
			resume(world,s)
		"tool":
			if world.Inventory.equip(world,s):
				if world.needs_enabled: equip_water(world,s)
				resume(world,s)
			else: s.activity="Waiting for a Tool"
		"food":
			start_meal(world,s)
		"sleep":
			var shelter=world.get_building(s.resting_building_id)
			if shelter==null or not world.Access.bed_available(world,shelter,s):
				s.resting_building_id=-1
				s.activity="Needs a free tent bed (6 per tent)"
				for b in world._lookup.bed_candidates(world):
					if b.kind=="tent" and world.Access.bed_available(world,b,s):
						interrupt(world,s,"sleep")
						return
				return
			s.inside_building=s.resting_building_id
			s.clear_path()
			s.eating=true # Reuses the stationary animation flag; not a meal.
			s.activity="Sleeping"

static func advance(world,s: SettlerData,delta: float) -> void:
	var drain: float=delta+0.5*clampf(s.uphill_seconds,0,delta)
	s.uphill_seconds=0
	s.fear=0
	if s.hold_arrived: s.hold_seconds=maxf(0,s.hold_seconds-delta)
	if s.inside_building>=0 and not s.combat.in_latrine: s.sleep_progress+=delta
	if not world.needs_enabled: return
	s.need_drain+=drain
	if s.inside_building<0 or s.combat.in_latrine: s.awake_drain+=drain
	if int(world.elapsed+delta)%Definitions.NEED_INTERVAL!=0: return
	s.food_seconds=maxf(0,s.food_seconds-s.need_drain)
	s.water_seconds=maxf(0,s.water_seconds-(s.need_drain-s.water_credit))
	s.sleep_seconds=maxf(0,s.sleep_seconds-s.awake_drain)
	s.need_drain=0
	s.awake_drain=0
	s.water_credit=0
	finish_drain(world,s)

static func finish_drain(world,s:SettlerData) -> void:
	if s.water_seconds<=0 and s.bottle=="bottled_water":
		s.bottle="bottles"
		world.GoodsAccounting.record(world,"bottled_water",0,1)
		world.GoodsAccounting.record(world,"bottles",1,0)
	s.changed_data()
	s.health_components.food=s.food_seconds/DAY
	s.health_components.water=s.water_seconds/s.water_capacity
	s.changed_data()
	s.health_components.sleep=minf(1,s.sleep_seconds/DAY)
	# Time alone can make a low reserve urgent.
	if s.sleep_seconds<REST_THRESHOLD: s._crew_facts_dirty=true
	s.starving=s.food_seconds<=0
	s.food_access=s.health_components.food
