extends RefCounted
## Schema shared with native/src/dispatch.rs. Decision inputs are actor-local.
## Every live resource claim is applied before processing the next actor.
const Needs=preload("res://scripts/settler_needs.gd")
const Priority=preload("res://scripts/settler_priorities.gd")
enum Phase { DISPATCH, ARRIVAL, PRIORITY }
enum Action { NONE, RECOVER, SEEK_FOOD, BEDTIME, FINISH_MEAL, EXIT, RESUME,
	DRINK, WAIT_BED, ARRIVE, LOOSE, GATHER, AT_WORK, CART, DELIVER, TENT, SEEK_WATER, REPATH, FIRE }
enum Effect { CLEAR=256, ACK=512, RELEASE=1024, PROVISION=2048, CHECK_HOLD=4096,
	INTERRUPT=8192, VISIT=16384, CHECK_COOK=32768, REST_TO_IDLE=65536, TRIM=131072,
	RECORD=262144, IF_WATER=524288, AT_SUPPLY=1048576, TRY_PICKUP=2097152, TRY_COOK=4194304 }
const TASK:={"":0,"water":1,"food":2,"sleep":3,"latrine":4,"medical":4,"equip":4,"tool":5,"provision":6}
const PACKING:=[&"dispatch_flags",&"arrival_flags",&"priority_flags"]
const KEYS:=[&"dispatch",&"arrivals",&"priorities"]

static func _stable(w,s:SettlerData) -> int:
	var bits:int=TASK.get(s.need_task,7)
	if s.inside_building>=0: bits|=1<<5
	if s.eating: bits|=1<<29
	if s.sleep_seconds<Needs.REST_THRESHOLD: bits|=1<<8
	if s.water_seconds<=0: bits|=1<<9
	if s.food_seconds<=0: bits|=1<<10
	if s.inside_building>=0 or s.need_task=="sleep":
		if s.scheduled_wake_at<0: bits|=1<<30
		if s.resting_building_id<0: bits|=1<<15
	if s.need_task=="food" and s.meal_good.is_empty(): bits|=1<<16
	if s.job in ["Pickup","Haul"]: bits|=1<<19
	if s.job=="Idle": bits|=1<<20
	if s.job=="Rest": bits|=1<<21
	if s.job==w.Frontier.Station.REPAIR or s.job==w.Frontier.Station.DELIVERY or s.job in w.Restoration.JOBS: bits|=1<<22
	if s.workplace_id<0: bits|=1<<23
	if s.carried_amount>0: bits|=1<<18
	if s.job=="Cart": bits|=1<<24
	if s.manual_wait: bits|=1<<25
	if s.auto_task=="cook": bits|=1<<26
	if s.auto_task in ["fire","tent"]: bits|=1<<27
	if not s.auto_task.is_empty(): bits|=1<<28
	return bits

static func patch(w:WorldState,s:SettlerData,i:int,changes:PackedFloat64Array) -> void:
	var target:=Definitions.tile_center(s.need_target)
	changes.append_array(PackedFloat64Array([i,_stable(w,s),s.eating_until,s.scheduled_wake_at,target.x,target.y,target.z]))

static func plan(w:WorldState,phase:int,bedtime:bool=false) -> PackedInt32Array:
	var detail:RefCounted=w._profile.get("detail") if w._profile!=null else null
	var started:=Time.get_ticks_usec() if detail!=null else 0
	var core=w._core
	core.bind_roster(w)
	var live:=PackedByteArray()
	var changes:=PackedFloat64Array()
	var positions:=PackedFloat64Array()
	var n:=w.settlers.size()
	live.resize(n)
	for i in n:
		var s:=w.settlers[i]
		if s._crew_facts_dirty:
			patch(w,s,i,changes)
			s._crew_facts_dirty=false
		if s._crew_pose_dirty and s.path.is_empty() and not s.need_task.is_empty():
			positions.append_array(PackedFloat64Array([i,s.position.x,s.position.y,s.position.z]))
			s._crew_pose_dirty=false
		var flags:=32
		if not s.path.is_empty(): flags|=1
		if s.combat.engaged: flags|=2
		if s._needs_due: flags|=4
		if s.inside_building>=0 and w.usable_building(w.get_building(s.inside_building)): flags|=8
		if phase==Phase.PRIORITY and DataSchema.number(s.health_components.get("warmth"),1)<1: flags|=16
		if s.hold_seconds>0: flags|=64
		if s.sleep_progress>=Needs.SLEEP_DURATION: flags|=128
		live[i]=flags
	var policy:=int(w.needs_enabled)|(int(bedtime)<<1)|(int(not w.ground_goods.is_empty())<<2)
	if detail!=null: detail.script_time(PACKING[phase],started)
	var t:=Time.get_ticks_usec() if w._profile!=null else 0
	var decisions:PackedInt32Array=core.engine.actor_actions(phase,policy,w.elapsed,Needs.SLEEP_DURATION,live,changes,positions)
	if w._profile!=null:
		w._profile.cross(KEYS[phase],t,24+n+8*(changes.size()+positions.size()),decisions.size()*4)
		if w._profile.get("verify_workers")==true:
			assert(decisions==reference_actions(w,phase,bedtime),"Stale decision inputs at %s phase %s"%[w.elapsed,phase])
	return decisions

# Exhaustive reference for the verification replay only.
static func reference_actions(w,phase:int,bedtime:bool) -> PackedInt32Array:
	var flags:=PackedInt32Array()
	flags.resize(w.settlers.size())
	var piles:bool=phase==Phase.PRIORITY and not w.ground_goods.is_empty()
	for i in flags.size():
		var s:SettlerData=w.settlers[i]
		var bits:int=TASK.get(s.need_task,7)
		if not s.path.is_empty(): bits|=1<<3
		if s.combat.engaged: bits|=1<<4
		if s.inside_building>=0: bits|=1<<5
		if s.hold_seconds>0: bits|=1<<6
		if s.eating: bits|=1<<29
		if phase==Phase.DISPATCH:
			if s._needs_due: bits|=1<<7
			if s.sleep_seconds<Needs.REST_THRESHOLD: bits|=1<<8
			if s.food_seconds<=0: bits|=1<<10
		if phase!=Phase.PRIORITY and (phase==Phase.DISPATCH or not s.need_task.is_empty()):
			if s.water_seconds<=0: bits|=1<<9
			if s.eating_until>w.elapsed: bits|=1<<11
			elif s.eating_until>0: bits|=1<<12
			if s.inside_building>=0 or s.need_task=="sleep":
				if s.scheduled_wake_at<0:
					bits|=1<<30
					if s.sleep_progress>=Needs.SLEEP_DURATION: bits|=1<<13
				elif w.elapsed>=s.scheduled_wake_at: bits|=1<<13
				if s.inside_building>=0 and w.usable_building(w.get_building(s.inside_building)): bits|=1<<14
				if s.resting_building_id<0: bits|=1<<15
			if s.need_task=="food" and s.meal_good.is_empty(): bits|=1<<16
			if not s.need_task.is_empty() and s.path.is_empty() and s.position.distance_to(Definitions.tile_center(s.need_target))>=1.5: bits|=1<<17
		if phase==Phase.ARRIVAL and s.need_task.is_empty():
			if s.job in ["Pickup","Haul"]: bits|=1<<19
			if s.job=="Rest": bits|=1<<21
			if s.job==w.Frontier.Station.REPAIR or s.job==w.Frontier.Station.DELIVERY or s.job in w.Restoration.JOBS: bits|=1<<22
			if s.workplace_id<0: bits|=1<<23
		if phase!=Phase.DISPATCH and s.job=="Idle": bits|=1<<20
		if phase==Phase.PRIORITY:
			if piles: bits|=1<<9
			if DataSchema.number(s.health_components.get("warmth"),1)<1: bits|=1<<8
			if s.carried_amount>0: bits|=1<<18
			if s.job=="Cart": bits|=1<<24
			if s.manual_wait: bits|=1<<25
			if s.auto_task=="cook": bits|=1<<26
			if s.auto_task in ["fire","tent"]: bits|=1<<27
			if not s.auto_task.is_empty(): bits|=1<<28
		flags[i]=bits
	var t:=Time.get_ticks_usec()
	var result:PackedInt32Array=w._core.engine.actions(phase,w.needs_enabled,bedtime,flags)
	w._profile.cross(&"verify_decisions",t,6+4*flags.size(),4*result.size())
	return result

static func apply_service(w:WorldState,s:SettlerData,op:int) -> void:
	if op&Effect.CLEAR: s.fear=0
	if op&Effect.ACK: s._needs_due=false
	if op&Effect.RELEASE and s.hold_seconds>0:
		s.changed_view()
		s.hold_seconds=0
	if op&Effect.CHECK_HOLD and w.Access.hold(w,s): return
	if op&Effect.INTERRUPT:
		s.eating=false
		Needs.interrupt(w,s,"water")
		if (op&255)==Action.FINISH_MEAL: Needs.finish_meal(w,s)
		elif s.path.is_empty(): Needs.drink(w,s)
		return
	if op&(Effect.PROVISION|Effect.AT_SUPPLY):
		if (op&Effect.AT_SUPPLY or w.near_supply(s)) and Needs.can_provision(w,s) and Needs.at_supply(w,s): Needs.equip_water(w,s)
		if op&Effect.IF_WATER and s.water_seconds<=0:
			Needs.interrupt(w,s,"water")
			return
	match op&255:
		Action.RECOVER: Needs.interrupt(w,s,"sleep")
		Action.SEEK_FOOD: Needs.interrupt(w,s,"food")
		Action.BEDTIME: Needs.bedtime(w,s)
		Action.FINISH_MEAL: Needs.finish_meal(w,s)
		Action.EXIT: Needs.wake(w,s)
		Action.RESUME:
			s.scheduled_wake_at=-1
			Needs.resume(w,s)
		Action.DRINK: Needs.drink(w,s)
		Action.WAIT_BED:
			s.activity="Waiting for a bed"
			if int(w.elapsed)%Definitions.JOB_INTERVAL==0: Needs.interrupt(w,s,"sleep")
		Action.ARRIVE: Needs.arrive(w,s)
		Action.REPATH: w.command_move(s,s.need_target,false)
		Action.SEEK_WATER: Needs.interrupt(w,s,"water")

static func arrivals(w:WorldState) -> void:
	var decisions:PackedInt32Array=w._core.arrivals
	w._core.arrivals=PackedInt32Array()
	if decisions.is_empty() or decisions.size()!=w.settlers.size():
		decisions=plan(w,Phase.ARRIVAL)
	elif w._profile!=null and w._profile.get("verify_workers")==true:
		assert(decisions==reference_actions(w,Phase.ARRIVAL,false),"Stale fused arrival plan at %s"%w.elapsed)
	# Ordinary tent exits do not move vehicles. Only borrow the final grid
	# for this pass, and stop if a service could disembark a driver.
	var core:WorldState.NativeWorld=w._core
	core.exit_grid=decisions.has(Action.EXIT) and core.matching_vehicles(w)
	for i in decisions.size():
		var s:SettlerData=w.settlers[i]
		if s.working: s.working=false
		var op:=decisions[i]
		if op==0: continue
		if (op&Effect.TRIM)==0:
			if s.driving: core.exit_grid=false
			apply_service(w,s,op)
			continue
		while not s.work_history.is_empty() and float(s.work_history[0][1])<w.elapsed-7*Definitions.DAY_SECONDS:
			s.work_history.pop_front()
			s.changed_history()
		if op&Effect.RECORD: s.record_work(w.elapsed-Definitions.TICK,w.elapsed)
		match op&255:
			Action.LOOSE: w._loose_tick(s)
			Action.GATHER: w._gather_tick(s)
			Action.AT_WORK: s.activity="Resting at workplace"
	core.exit_grid=false

# Stage path searches for a group of newly idle people. Reuse exactly the
# same tile selection as live rest. Never commit an actor or admit a route
# into the FIFO until the real ordered action asks for it.
static func prepare_priority(w:WorldState,decisions:PackedInt32Array,start:int) -> bool:
	var nav:=w.navigation
	if nav._native==null or not nav._overlay.is_empty() or not nav._prefetched.is_empty(): return false
	var threshold:=nav.routing_threshold()
	var candidates:=PackedInt32Array()
	for i in range(start,decisions.size()):
		var action:=decisions[i]&255
		if action!=Action.FIRE and action!=Action.TENT: continue
		var s:=w.settlers[i]
		if s.auto_task.is_empty() and s.path.is_empty() and s.hold_seconds<=0: candidates.append(i)
	if candidates.size()<threshold: return false
	var preview:=Priority.Reservations.new()
	preview.prepare(w,null)
	var pairs:Array[Vector2i]=[]
	for i in candidates:
		var s:=w.settlers[i]
		if not w.walkable(Definitions.world_tile(s.position)): continue
		preview.mark(s,-1)
		Priority.rest(w,s,preview,"fire" if (decisions[i]&255)==Action.FIRE else "tent",pairs)
		preview.mark(s,1)
	if pairs.size()<threshold: return false
	if w._profile!=null: w._profile.mark(&"batch_routes")
	nav.prefetch(pairs)
	if w._profile!=null: w._profile.mark(&"priorities")
	return true

static func apply_priority(w,s:SettlerData,op:int,reservations) -> void:
	if op&Effect.VISIT:
		w.support.auto_visit(w,s)
		if not s.need_task.is_empty(): return
	if op&Effect.CHECK_HOLD and w.Access.hold(w,s): return
	if op&Effect.CHECK_COOK:
		if not Priority.release_cook(w,s) or s.job!="Idle" or (not s.path.is_empty() and s.auto_task.is_empty()): return
	if op&Effect.REST_TO_IDLE: s.job="Idle"
	match op&255:
		Action.CART: w.Carts.choose_load(w,s)
		Action.DELIVER: Priority.deliver(w,s)
		Action.FIRE,Action.TENT:
			if op&Effect.TRY_PICKUP and Priority.try_pickup(w,s,reservations): return
			if op&Effect.TRY_COOK and Priority.try_cook(w,s,reservations): return
			# Let the first actual rest request trigger the batch. Earlier
			# pickups have already reserved their goods and destinations.
			if not reservations.remaining.is_empty() and s._crew_slot>=0:
				reservations.staged=prepare_priority(w,reservations.remaining,s._crew_slot)
				reservations.remaining=PackedInt32Array()
			Priority.rest(w,s,reservations,"fire" if (op&255)==Action.FIRE else "tent")
