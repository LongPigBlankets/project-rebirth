extends RefCounted
## One per live world. Never attached to the detached UI query model.
## Keys are local to this instance, so load/restart creates clean arenas.
const Native=preload("res://scripts/native_simulation.gd")
var engine:RefCounted
var audit:RefCounted
var motion:Array=[]
var view_epoch:=0
# Latest active rows from the ordered movement solver, indexed back to the
# simulation roster (which can include people missing from the spatial index).
var pose_rows:=PackedFloat64Array()
var pose_offsets:=PackedInt32Array()
var factory:=preload("res://scripts/native_factory.gd").new()
var _ids:=PackedInt64Array()
var _revisions:=PackedInt64Array()
var _prior:=PackedFloat64Array()
var water_choices:Dictionary={}
# Revisions guard the script-owned fields that can supersede native state.
var arrivals:=PackedInt32Array()
var stepped:=false

# Only valid during ordered arrivals, after movement. Combat, frontier
# events or a script fallback might have changed the vehicles meanwhile.
var exit_grid:=false

func matching_vehicles(w) -> bool:
	var live:=PackedVector3Array()
	var driven:={}
	for s:SettlerData in w.movement_people():
		if not s.driving: continue
		driven[s.cart_id]=true
		if s.motor_vehicle() and s.inside_building<0:
			if s.position.y!=0: return false
			live.append(s.position)
	for cart in w.frontier.carts:
		if not driven.has(int(cart.id)) and not w.Carts.hand_pushed(cart):
			live.append(w.Carts.position(cart))
	var t:=Time.get_ticks_usec() if audit!=null else 0
	var matches:bool=engine.matching_vehicles(live)
	if audit!=null: audit.cross(&"exit_vehicles",t,live.size()*12,1)
	return matches

func clear_exit(point:Vector3) -> bool:
	var t:=Time.get_ticks_usec() if audit!=null else 0
	var clear:bool=engine.clear_pedestrian_exit(point)
	if audit!=null: audit.cross(&"exit_clear",t,12,1)
	return clear

# Active crews are ordered by the current population, never by assignment
# time. Only changed workplaces need their actor references reassembled.
var _crew_roster:Array[SettlerData]=[]
var _crew_edits:Array[int]=[]
var _crews:Dictionary={}

var _crew_reset:=false

func bind_roster(w:WorldState) -> void:
	var reset:bool=_crew_roster!=w.settlers or _crew_edits.size()%2!=0
	if reset:
		for s in _crew_roster:
			if is_same(s._crew_edits,_crew_edits): s._crew_slot=-1
		_crew_roster=w.settlers.duplicate()
		_crew_edits=[]
		_crews.clear()
		_crew_reset=true
		for i in _crew_roster.size():
			var s:=_crew_roster[i]
			# A transfer to another world invalidates the old binding.
			if s._crew_slot>=0 and s._crew_edits.size()%2==0: s._crew_edits.append(-1)
			s._crew_facts_dirty=true
			s._crew_pose_dirty=true
			s._crew_slot=i
			s._crew_edits=_crew_edits
			if s.workplace_id>=0:
				_crew_edits.append(i)
				_crew_edits.append(s.workplace_id)

func index_crews(w:WorldState) -> void:
	bind_roster(w)
	var reset:=_crew_reset
	_crew_reset=false
	if reset or not _crew_edits.is_empty():
		var edits:=PackedInt64Array(_crew_edits)
		_crew_edits.clear()
		var t:=Time.get_ticks_usec() if audit!=null else 0
		var changed:PackedInt64Array=engine.crew_changes(_crew_roster.size(),reset,edits)
		if audit!=null: audit.cross(&"crew_changes",t,5+8*edits.size(),8*changed.size())
		var at:=0
		while at<changed.size():
			var id:=changed[at]
			var count:=changed[at+1]
			at+=2
			if count==0:
				_crews.erase(id)
				continue
			var workers:=[]
			for i in count: workers.append(_crew_roster[changed[at+i]])
			at+=count
			_crews[id]=workers
	if audit!=null and audit.get("verify_workers")==true:
		w._lookup.index_crews(w.settlers)
		assert(w._lookup.crews==_crews,"Stale crew assignments at %s"%w.elapsed)
	w._lookup.crews=_crews
	w._lookup.crews_ready=true

# UI staff totals include suspended jobs. Send changes by slot, not the full
# population. Older publications never share a dictionary that can mutate.
var _staff_inputs:=PackedInt64Array()
var _staff_edits:=PackedInt64Array()
var _staff:Dictionary={}
var _staff_count:=0
var _staff_size:=0
func begin_staff(n:int) -> void:
	_staff_size=n
	_staff_inputs.resize(n*3)

func sample_staff(i:int,s:SettlerData,saved:int) -> void:
	var offset:=i*3
	var active:=int(s.working)
	if i<_staff_count and _staff_inputs[offset]==s.workplace_id and _staff_inputs[offset+1]==saved and _staff_inputs[offset+2]==active: return
	_staff_inputs[offset]=s.workplace_id
	_staff_inputs[offset+1]=saved
	_staff_inputs[offset+2]=active
	_staff_edits.append(i)
	_staff_edits.append(s.workplace_id)
	_staff_edits.append(saved)
	_staff_edits.append(active)

func publish_staff() -> Dictionary:
	if _staff_count==_staff_size and _staff_edits.is_empty(): return _staff
	_staff_count=_staff_size
	var t:=Time.get_ticks_usec() if audit!=null else 0
	var changes:PackedInt64Array=engine.publish_staff(_staff_count,_staff_edits)
	if audit!=null: audit.cross(&"publish_staff",t,4+_staff_edits.size()*8,changes.size()*8)
	_staff_edits.clear()
	if changes.is_empty(): return _staff
	var updated:=_staff.duplicate()
	for i in range(0,changes.size(),3):
		if changes[i+1]==0: updated.erase(changes[i])
		else: updated[changes[i]]=Vector2i(changes[i+1],changes[i+2])
	updated.make_read_only()
	_staff=updated
	return _staff

func index_jobs(w,current:SettlerData,reservations) -> void:
	var entries:=PackedInt64Array()
	for s:SettlerData in w.settlers:
		if s==current: continue
		var post:=int(s.suspended_task.get("workplace",s.workplace_id))
		if s.loose_target<0 and post<0: continue
		entries.append(s.loose_target)
		entries.append(s.pickup_units)
		entries.append(post)
	var t:=Time.get_ticks_usec() if audit!=null else 0
	var totals:PackedInt64Array=engine.job_claims(entries)
	if audit!=null: audit.cross(&"job_claims",t,entries.size()*8,totals.size()*8)
	for i in range(0,totals.size(),3):
		var target:Dictionary=reservations.claims if totals[i]==0 else reservations.staff
		target[totals[i+1]]=totals[i+2]

func index_space(w,current:SettlerData,counts:Dictionary) -> void:
	var points:=PackedVector3Array()
	for s:SettlerData in w.settlers:
		if s==current or s.inside_building>=0: continue
		points.append(s.position)
		if not s.path.is_empty(): points.append(s.path[-1])
	var t:=Time.get_ticks_usec() if audit!=null else 0
	var totals:PackedInt32Array=engine.occupancy(points,Definitions.TILE_SIZE)
	if audit!=null: audit.cross(&"occupancy",t,points.size()*12+4,totals.size()*4)
	for i in range(0,totals.size(),3): counts[Vector2i(totals[i],totals[i+1])]=totals[i+2]

# Only independent arrivals can be solved ahead of dispatch. Mixed supplies,
# interrupted services, reserved banks and unknown reachability stay ordered.
func prepare_water(w,start:int) -> void:
	if not w.needs_enabled or int(w.elapsed)%Definitions.NEED_INTERVAL!=0: return
	var nav=w.navigation
	if nav._native==null or nav._components.is_empty() or w.river_banks.is_empty(): return
	if w.stock.water>=1:
		for b in w._lookup.stores:
			if DataSchema.number(b.inventory_buffers.get("water"))>=1: return
	var actors:Array[SettlerData]=[]
	var people:=PackedVector3Array()
	var groups:=PackedInt32Array()
	var n:int=w.settlers.size()
	for i in n:
		var s:SettlerData=w.settlers[(start+i)%n]
		if not s.need_task.is_empty() or s.inside_building>=0: return
		if s.water_seconds>0 or s.combat.engaged or s.eating_until>w.elapsed: continue
		if not s._needs_due or s.hold_seconds>0 or s.sleep_seconds<w.Needs.REST_THRESHOLD: return
		if s.water_retry_at>w.elapsed: continue
		if DataSchema.number(w.stock.get("bottled_water"))>=1 and w.Needs.at_supply(w,s): return
		var tile:=Definitions.world_tile(s.position)
		if not nav.region.has_point(tile) or not w.walkable(tile): return
		actors.append(s)
		people.append(s.position)
		groups.append(nav._components[nav._id(tile)])
	if people.is_empty(): return
	if audit!=null: audit.mark(&"river_reservations")
	w._lookup.index_water(w)
	var banks:=PackedVector3Array()
	var zones:=PackedInt32Array()
	for tile in w.river_banks:
		banks.append(Definitions.tile_center(tile))
		zones.append(nav._components[nav._id(tile)] if w.walkable(tile) else 0)
	var t:=Time.get_ticks_usec() if audit!=null else 0
	var chosen:PackedInt32Array=engine.reserve_banks(people,groups,banks,zones)
	if audit!=null: audit.cross(&"reserve_banks",t,16*(people.size()+banks.size()),chosen.size()*4)
	var pairs:Array[Vector2i]=[]
	for i in chosen.size():
		water_choices[actors[i]]=chosen[i]
		if chosen[i]<0: continue
		pairs.append(Vector2i(nav._id(Definitions.world_tile(people[i])),nav._id(w.river_banks[chosen[i]])))
	if audit!=null: audit.mark(&"batch_routes")
	nav.prefetch(pairs)
	if audit!=null: audit.mark(&"dispatch")

func take_water(w,s:SettlerData) -> Dictionary:
	var index:int=water_choices[s]
	water_choices.erase(s)
	if index<0: return {}
	var tile:Vector2i=w.river_banks[index]
	if not w.navigation.can_reach(Definitions.world_tile(s.position),tile): return {}
	w._lookup.water_map=0
	w._lookup.water[tile]=s.id
	return {"kind":"river","building":-1,"tile":tile}

# Predict endpoints from a private occupancy count. Live reservations stay
# lazy, since earlier services can release beds or redirect a thirsty actor.
func prepare_sleep(w,start:int,decisions:PackedInt32Array) -> void:
	var retry:=int(w.elapsed)%Definitions.JOB_INTERVAL==0
	if not retry and int(w.elapsed)%Definitions.NEED_INTERVAL!=0: return
	var nav=w.navigation
	if nav._native==null or nav._components.is_empty() or not water_choices.is_empty(): return
	if not nav._overlay.is_empty() or not nav._prefetched.is_empty(): return
	if not engine.has_method(&"sleep_requests") or not nav._native.has_method(&"bed_routes"): return
	var threshold:int=nav.routing_threshold()
	var t:=Time.get_ticks_usec() if audit!=null else 0
	var slots:PackedInt32Array=engine.sleep_requests(decisions,start,retry,threshold)
	if audit!=null: audit.cross(&"sleep_requests",t,decisions.size()*4+9,slots.size()*4)
	if slots.is_empty(): return
	if audit!=null: audit.mark(&"sleep_plan")
	var pairs:=_sleep_pairs(w,slots)
	if audit!=null: audit.mark(&"batch_routes")
	if pairs.size()>=2*threshold: nav.stage_routes(pairs)
	if audit!=null: audit.mark(&"dispatch")

func _sleep_pairs(w,slots:PackedInt32Array) -> PackedInt32Array:
	var counts:={}
	w._lookup.count_beds(w,counts)
	var nav=w.navigation
	var tents:=PackedInt32Array()
	for b in w.tent_candidates():
		if b.kind!="tent" or not w.usable_building(b): continue
		var free:int=w.Access.sleep_capacity(b)-counts.get(b.id,0)
		if free<=0: continue
		tents.append(free)
		var index:=tents.size()
		tents.append(0)
		for tile in b.entry_tiles():
			if not nav.region.has_point(tile): return PackedInt32Array()
			if w.walkable(tile): tents.append(nav._id(tile))
		tents[index]=tents.size()-index-1
	if tents.is_empty(): return PackedInt32Array()
	var origins:=PackedInt32Array()
	for i in slots:
		var tile:=Definitions.world_tile(w.settlers[i].position)
		if not nav.region.has_point(tile): return PackedInt32Array()
		if w.walkable(tile): origins.append(nav._id(tile))
	var t:=Time.get_ticks_usec() if audit!=null else 0
	var pairs:PackedInt32Array=nav._native.bed_routes(origins,tents)
	if audit!=null: audit.cross(&"bed_routes",t,4*(origins.size()+tents.size()),pairs.size()*4)
	return pairs

func finish_services(w) -> void:
	water_choices.clear()
	w.navigation.finish_batch()


static func available() -> bool:
	return Native.enabled() and OS.get_environment("REBIRTH_SIM")!="routing" and ClassDB.class_exists(&"RebirthWorld")

func _init() -> void:
	engine=ClassDB.instantiate(&"RebirthWorld")

func drive(w,delta:float) -> void:
	if audit!=null and (w.navigation.audit==null or w.navigation.audit.get_ref()!=audit):
		w.navigation.audit=weakref(audit)
	var extra:=delta
	while true:
		var fighting:bool=not w.combat.enemies.is_empty()
		if fighting or w.combat._fighting: view_epoch+=1
		var args:=PackedFloat64Array([w.elapsed,w.pending_seconds,w.tick_remainder,extra,
			Definitions.TICK,Definitions.SIMULATION_STEP,Definitions.COMBAT_STEP])
		var t:=Time.get_ticks_usec() if audit!=null else 0
		var plan:PackedFloat64Array=engine.drive(args,fighting)
		if audit!=null: audit.cross(&"drive",t,57,plan.size()*8)
		w.pending_seconds=plan[0]
		extra=0.0
		var complete:=true
		for i in range(1,plan.size(),4):
			var active:bool=w._fixed_step(plan[i],plan[i+1],plan[i+2],plan[i+3])
			if active!=fighting:
				view_epoch+=1
				complete=false
				break
		if complete and plan.size()<1+64*4: return

func discover(w) -> void:
	var skills:={}
	var sites:=PackedVector3Array()
	var rules:=PackedFloat64Array()
	var pending:=[]
	for cache in w.caches:
		if cache.discovered: continue
		var condition:Dictionary=cache.discovery_condition
		var name:String=condition.get("skill","exploration")
		if not skills.has(name): skills[name]=skills.size()
		sites.append(Definitions.tile_center(DataSchema.vector2i_value(cache.location)))
		rules.append(skills[name])
		rules.append(DataSchema.number(condition.get("radius"),10.0))
		pending.append(cache)
	if pending.is_empty(): return
	# Filter each requested skill once, retaining original order within it.
	var people:=PackedVector3Array()
	var owners:=PackedInt64Array()
	var eligible:=PackedInt32Array()
	for s:SettlerData in w.settlers:
		if s.inside_building>=0 or s.skills.is_empty(): continue
		for skill in skills:
			if DataSchema.number(s.skills.get(skill))<=0: continue
			eligible.append(skills[skill])
			eligible.append(people.size())
			owners.append(s.id)
			people.append(s.position)
	var t:=Time.get_ticks_usec() if audit!=null else 0
	var found:PackedInt32Array=engine.discover(people,eligible,sites,rules)
	if audit!=null: audit.cross(&"discovery",t,people.size()*12+eligible.size()*4+sites.size()*28,found.size()*4)
	for i in range(0,found.size(),2): w.Access.reveal(w,pending[found[i]],owners[found[i+1]])

# Full updates only for new slots, edits (including a drink or return from
# sleep), and reordering. Never rely on a reusable simulation ID by itself.
func advance_needs(w:WorldState,dt:float) -> PackedFloat64Array:
	if stepped:
		stepped=false
		return _prior
	var n:int=w.settlers.size()
	if not w.needs_enabled or n==0:
		_ids.clear()
		_prior=PackedFloat64Array()
		return PackedFloat64Array()
	var packet:=clock_inputs(w,w.elapsed+dt,false)
	var flags:PackedByteArray=packet[0]
	var edits:PackedFloat64Array=packet[1]
	var due:bool=packet[4]
	var effort:=PackedFloat64Array()
	effort.resize(n)
	for i in n: effort[i]=w.settlers[i].uphill_seconds
	var t:=Time.get_ticks_usec() if audit!=null else 0
	var out:PackedFloat64Array=engine.vitals(dt,due,effort,flags,edits)
	if audit!=null: audit.cross(&"vitals",t,9+n+8*(edits.size()+n),out.size()*8)
	if out.size()!=n*(7 if due else 4):
		_ids.clear()
		_prior=PackedFloat64Array()
		return PackedFloat64Array()
	_prior=out
	return out

# Final arrival decisions can share the solver only if no intervening service
# can change the task, destination, or roster. Keep ordered commits in _tick.
func clock_inputs(w:WorldState,now:float,plan:bool) -> Array:
	var detail:RefCounted=audit.get("detail") if audit!=null else null
	var started:=Time.get_ticks_usec() if detail!=null else 0
	var due:=int(now)%Definitions.NEED_INTERVAL==0
	plan=plan and not due
	if plan: bind_roster(w)
	var n:=w.settlers.size()
	var flags:=PackedByteArray()
	flags.resize(n)
	var edits:=PackedFloat64Array()
	var facts:=PackedFloat64Array()
	var count:=_ids.size()
	_ids.resize(n)
	_revisions.resize(n)
	for i in n:
		var s:=w.settlers[i]
		var status:=int(s.inside_building>=0 and not s.combat.in_latrine) | (int(s.hold_arrived)<<1)
		if plan:
			if s.job=="ExploreRuin" or s.combat.hp<=0 or s.need_task in w.support.TASKS:
				plan=false
			else:
				if s.combat.engaged: status|=4
				if s.inside_building>=0 and w.usable_building(w.get_building(s.inside_building)): status|=8
				if s._crew_facts_dirty: w.Decisions.patch(w,s,i,facts)
		flags[i]=status
		if i<count and _ids[i]==s.get_instance_id() and _revisions[i]==s._needs_revision \
				and _prior[4*i]==s.need_drain and _prior[4*i+1]==s.awake_drain \
				and _prior[4*i+2]==s.sleep_progress and _prior[4*i+3]==s.hold_seconds: continue
		_ids[i]=s.get_instance_id()
		_revisions[i]=s._needs_revision
		edits.append_array(PackedFloat64Array([i,s.food_seconds,s.water_seconds,s.sleep_seconds,s.water_credit,s.need_drain,s.awake_drain,s.sleep_progress,s.hold_seconds]))
	if detail!=null: detail.script_time(&"vitals_input",started)
	return [flags,edits,facts,now,due,plan,w.Needs.SLEEP_DURATION]

func wellbeing(w) -> void:
	if w.settlers.is_empty(): return
	var days:=clampf(w.elapsed/Definitions.DAY_SECONDS,1.0/24.0,7.0)
	var step:=2.0*Definitions.SECONDS_PER_HOUR/Definitions.DAY_SECONDS
	var rows:=PackedFloat64Array()
	for s:SettlerData in w.settlers:
		rows.append_array(PackedFloat64Array([s.work_hours(w.elapsed),s.food_access,s.hot_water_access,
			s.entertainment_access,s.happiness,s.health,s.health_target()]))
	var t:=Time.get_ticks_usec() if audit!=null else 0
	var changes:PackedFloat64Array=engine.wellbeing(days,step,rows)
	if audit!=null: audit.cross(&"wellbeing",t,16+rows.size()*8,changes.size()*8)
	for i in w.settlers.size():
		w.settlers[i].happiness=changes[2*i]
		w.settlers[i].health=changes[2*i+1]

func applied_needs(i:int,s:SettlerData) -> void:
	_revisions[i]=s._needs_revision

func practice(w:WorldState,skills) -> void:
	# The native proximity kernel handles beginner field parties. Skilled
	# learners, workplace crews and study radii need the full rank resolver.
	if not skills.Manuals.library(w).is_empty():
		skills.finish_tick(w)
		return
	var actors:Array[SettlerData]=[]
	var positions:=PackedVector3Array()
	var jobs:=PackedInt32Array()
	var domains:={}
	for s:SettlerData in w.settlers:
		if not w.practice_jobs.has(s.id): continue
		var domain:String=w.practice_jobs[s.id].domain
		if s.workplace_id>=0 or skills.level(s,domain)>0:
			skills.finish_tick(w)
			return
		if not domains.has(domain): domains[domain]=domains.size()
		jobs.append(domains[domain])
		jobs.append(0)
		actors.append(s)
		positions.append(s.position)
	var t:=Time.get_ticks_usec() if audit!=null else 0
	var result:PackedInt32Array=engine.practice(positions,jobs)
	if audit!=null: audit.cross(&"practice",t,actors.size()*20,result.size()*4)
	for i in actors.size():
		if result[i]<0: continue
		var s:=actors[i]
		skills.credit(s,w.practice_jobs[s.id],["solo","peer","mentor"][result[i]])
	w.practice_jobs.clear()

func enemy_targets(w,enemies) -> Array:
	var actors:Array[SettlerData]=[]
	var positions:=PackedVector3Array()
	var attackers:=PackedVector3Array()
	for s:SettlerData in w.settlers:
		if s.inside_building>=0 or s.combat.in_latrine: continue
		actors.append(s)
		positions.append(s.position)
	for enemy:SettlerData in enemies: attackers.append(enemy.position)
	var t:=Time.get_ticks_usec() if audit!=null else 0
	var slots:PackedInt32Array=engine.targets(positions,attackers)
	if audit!=null: audit.cross(&"targets",t,12*(positions.size()+attackers.size()),slots.size()*4)
	var result:=[]
	for slot in slots: result.append(actors[slot] if slot>=0 else null)
	return result

func cooldowns(actors,dt:float) -> PackedFloat64Array:
	var times:=PackedFloat64Array()
	for s:SettlerData in actors: times.append(s.combat.cooldown)
	var t:=Time.get_ticks_usec() if audit!=null else 0
	var result:PackedFloat64Array=engine.cooldowns(dt,times)
	if audit!=null: audit.cross(&"cooldowns",t,8+times.size()*8,result.size()*8)
	return result

func resolve_hits(hits:Array) -> PackedFloat64Array:
	var slots:={}
	var health:=PackedFloat64Array()
	var strikes:=PackedFloat64Array()
	for hit in hits:
		var target:SettlerData=hit[1]
		if not slots.has(target):
			slots[target]=health.size()
			health.append(target.combat.hp)
		strikes.append(slots[target])
		strikes.append(hit[2])
	var t:=Time.get_ticks_usec() if audit!=null else 0
	var result:PackedFloat64Array=engine.hits(health,strikes)
	if audit!=null: audit.cross(&"hits",t,8*(health.size()+strikes.size()),result.size()*8)
	return result
