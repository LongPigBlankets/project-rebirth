extends SceneTree
## Headless, seed-42 full-day replay. Run from the game root with
## godot --headless --script tests/benchmark_day.gd -- 1
## Use -- 5 24 --expanded-map to exercise the expanded world with the valley workload.
## Repeat with 5 and compare HOUR digests. Setup and hashing are untimed.
## Run --profile-stalls, --profile-work and --verify-publication separately.

const KINDS := ["tent","storage","workshop","garden_g1","kiln","pump","fortification","workshop","tent","garden_g1",
	"kiln","campfire","fortification","workshop","garden_g1","pump","fortification","kiln","workshop","fortification"]

# Include the initial shift and river burst as well as overnight services.
# Each value is the start time of the measured advance.
const STALL_STARTS:=[44100,64800,79200,107940,108000,111600,113400]

# Only installed on the selected advances. Each path
# belongs to the current ordered service or the surrounding phase.
class StallProfile:
	const Decisions=preload("res://scripts/native_dispatch.gd")
	var phase:StringName
	var service:=""
	var started:=0
	var services:={}
	var paths:={}
	var calls:={}
	var capture:={}
	var release_us:=0
	var staged:=0
	var used:={}
	var detours:={"requests":0,"hits":0,"searches":0,"disconnected":0,"us":0}

	func begin_service(op:int) -> void:
		service=Decisions.Action.keys()[op&255]
		if op&Decisions.Effect.INTERRUPT: service+="+WATER"
		if op&Decisions.Effect.IF_WATER: service+="+IF_WATER"
		if not services.has(service): services[service]={"actors":0,"inclusive_us":0,"tasks":{}}
		started=Time.get_ticks_usec()

	func end_service(s:SettlerData) -> void:
		var info:Dictionary=services[service]
		info.inclusive_us+=Time.get_ticks_usec()-started
		info.actors+=1
		var task:=s.job if s.need_task.is_empty() else s.need_task
		info.tasks[task]=info.tasks.get(task,0)+1
		service=""

	func route(a:Vector2i,b:Vector2i,n:int,us:int,searched:int,hit:int,component:int) -> void:
		var label:=service if not service.is_empty() else str(phase)
		if not paths.has(label):
			paths[label]={"requests":0,"searches":0,"hits":0,"disconnected":0,"empty":0,
				"cells":0,"longest":0,"us":0,"max_us":0,"goals":{},"pairs":{}}
		var p:Dictionary=paths[label]
		p.requests+=1
		p.searches+=searched
		p.hits+=hit
		p.disconnected+=component
		p.empty+=int(n==0)
		p.cells+=n
		p.longest=maxi(p.longest,n)
		p.us+=us
		p.max_us=maxi(p.max_us,us)
		p.goals[b]=p.goals.get(b,0)+1
		p.pairs[Vector4i(a.x,a.y,b.x,b.y)]=true

	func report(elapsed:float) -> void:
		for p in paths.values():
			p.most_requested=p.goals.values().max()
			p.goals=p.goals.size()
			p.pairs=p.pairs.size()
		print("STALL ",JSON.stringify({"elapsed":elapsed,"services":services,"paths":paths,
			"capture_us":capture,"release_us":release_us,"native_us":calls,
			"staged":staged,"used":used.size(),"movement_routes":detours}))

class TimedNav extends "res://scripts/terrain_navigation.gd":
	var probe:StallProfile
	var route_trace:HashingContext
	func finish_batch() -> void:
		if probe!=null: probe.staged+=_prefetched.size()
		super.finish_batch()
	var requests := 0
	var search_usec := 0
	func record_detours(stats:PackedInt64Array) -> void:
		super.record_detours(stats)
		if probe!=null:
			probe.detours.requests+=stats[0]
			probe.detours.hits+=stats[1]
			probe.detours.searches+=stats[2]
			probe.detours.disconnected+=stats[3]
			probe.detours.us+=stats[4]
		requests+=stats[0]
		search_usec+=stats[4]

	func reset_counts():
		requests = 0
		search_usec = 0
		cache_hits=0
		detour_hits=0
		component_hits=0
		searches=0
		native_searches=0
		native_steps=0
	func _native_trip(a:Vector2i,b:Vector2i,at:Vector3) -> Array:
		var prior:=searches
		var hits:=cache_hits
		var components:=component_hits
		var started:=Time.get_ticks_usec()
		var result:=super._native_trip(a,b,at)
		var cost:=Time.get_ticks_usec()-started
		search_usec+=cost
		requests+=1
		if route_trace!=null:
			var cells:Array[Vector2i]=[]
			for point in result[2]: cells.append(Definitions.world_tile(point))
			route_trace.update(var_to_bytes([a,b,false,cells,searches-prior,cache_hits-hits,component_hits-components]))
		if probe!=null:
			probe.route(a,b,result[2].size(),cost,searches-prior,cache_hits-hits,component_hits-components)
			if searches>prior:
				var pair:=Vector2i(_id(a),_id(b))
				if _prefetched.has(pair): probe.used[pair]=true
		return result

	func get_id_path(a: Vector2i,b: Vector2i,partial: bool=false) -> Array[Vector2i]:
		var prior:=searches
		var hits:=cache_hits
		var components:=component_hits
		var started := Time.get_ticks_usec()
		var result := super.get_id_path(a,b,partial)
		var cost:=Time.get_ticks_usec()-started
		search_usec+=cost
		if route_trace!=null:
			# Include order, every waypoint and cache result. Vehicle detours
			# inside the movement solver have separate counters.
			route_trace.update(var_to_bytes([a,b,partial,result,searches-prior,cache_hits-hits,component_hits-components]))
		if probe!=null:
			probe.route(a,b,result.size(),cost,searches-prior,cache_hits-hits,component_hits-components)
			if not partial and _overlay.is_empty() and searches>prior:
				var pair:=Vector2i(_id(a),_id(b))
				if _prefetched.has(pair): probe.used[pair]=true
		requests += 1
		return result

# Only the replay installs the observer. Attribute nested A* time to the
# search bucket once, even when a detour is requested inside a movement step.
# Only used by --profile-work. Diagnostic timings include observer cost.
# Compare detached generations after publication without touching their
# lazy pose/detail caches or traversing live actor data a second time.
class WorkProfile:
	const Row=SnapshotRecord.Row
	var phase:StringName=&""
	var started:=0
	var production_us:={}
	var fields_us:={}
	var script_us:={}

	func script_time(key:StringName,start:int) -> void:
		script_us[key]=script_us.get(key,0)+Time.get_ticks_usec()-start
	var visits:=0
	var queued:=0
	var candidates:=0
	var reused_workers:=0
	var changed_orders:=0
	var header_edits:=0
	var native_people:=0
	var native_sites:=0

	var progress_only:=0
	var labels:=0
	var solved:=0
	var explicit_poses:=0
	var reused_poses:=0

	func projections(keys:PackedInt64Array,activities:int,sites:int,progress:int) -> void:
		for i in range(1,keys.size(),2):
			var mask:=keys[i]
			if mask<0: continue
			native_people+=1
			if mask&SettlerData.Column.SOLVED: solved+=1
			elif mask&SettlerData.Column.MOTION: explicit_poses+=1
			else: reused_poses+=1
		labels+=activities
		progress_only+=progress
		native_sites+=sites+progress
	var completions:=0
	var actors:={}
	var buildings:={}

	func production(next:StringName) -> void:
		var now:=Time.get_ticks_usec()
		if not phase.is_empty():
			production_us[phase]=production_us.get(phase,0)+now-started
		phase=next
		started=now

	func field(key:StringName,start:int) -> void:
		fields_us[key]=fields_us.get(key,0)+Time.get_ticks_usec()-start

	# A packed pose offset is local to its own captured movement frame.
	# Decode into a temporary array and leave the original row unchanged.
	func pose(row:Array) -> Array:
		var m:Array=row[Row.MOTION]
		if not m[0] is int: return m
		var offset:int=m[0]
		var data:PackedFloat64Array=m[3]
		return [Vector3(data[offset+1],0,data[offset+2]),m[1],m[2],data[offset+4],m[4],m[5],m[6],m[7]]

	func count(target:Dictionary,key:String) -> void:
		target[key]=target.get(key,0)+1

	func work_pair(snapshot:WorldSnapshot,row:Array) -> Array:
		if row[Row.HISTORY] is int: return snapshot._work.read_work(row[Row.HISTORY])
		return [row[Row.HISTORY],row[Row.PRACTICE]]

	func observe(before:WorldSnapshot,after:WorldSnapshot) -> void:
		var work:=PackedByteArray()
		if after._work!=null and before._work!=null: work=after._work.work_differences(before._work)
		for id in after._people:
			var row:Array=after._people[id]
			var old:Array=before._people.get(id,[])
			if old.is_empty() or row[Row.OWNER]!=old[Row.OWNER]:
				count(actors,"new")
				continue
			var flags:=0
			if row[Row.HISTORY] is int and old[Row.HISTORY] is int and row[Row.HISTORY]==old[Row.HISTORY]:
				flags=work[row[Row.HISTORY]]
			else:
				# The first advance can switch from inline values to a
				# native frame. A change of representation is not an edit.
				var x:=work_pair(before,old)
				var y:=work_pair(after,row)
				if x[0]!=y[0]: flags|=1
				if x[1]!=y[1]: flags|=2
			if is_same(row,old) and flags==0:
				count(actors,"same_row")
				continue
			var labels:=PackedStringArray()
			if row[Row.FIELDS]!=old[Row.FIELDS]: labels.append("identity")
			if row[Row.NEEDS]!=old[Row.NEEDS]: labels.append("needs")
			if not is_same(row[Row.MOTION],old[Row.MOTION]) and pose(row)!=pose(old): labels.append("pose")
			if row[Row.TIMERS]!=old[Row.TIMERS]: labels.append("activity_timers")
			if row[Row.RARE]!=old[Row.RARE]: labels.append("other_data")
			if flags&1: labels.append("history")
			if flags&2: labels.append("practice")
			if row[Row.ROUTE]!=old[Row.ROUTE]: labels.append("route")
			if row[Row.CAPACITY]!=old[Row.CAPACITY]: labels.append("capacity")
			count(actors,"same_values" if labels.is_empty() else "+".join(labels))
		before._resolve_sites()
		after._resolve_sites()
		for id in after._buildings:
			var row:SnapshotRecord=after._buildings[id]
			var old:SnapshotRecord=before._buildings.get(id)
			if old==null or row._identity!=old._identity: count(buildings,"new")
			elif is_same(row,old): count(buildings,"same_row")
			else:
				var labels:=PackedStringArray()
				if row._fields!=old._fields: labels.append("identity")
				if row._motion!=old._motion: labels.append("operation")
				if row._containers!=old._containers: labels.append("containers")
				count(buildings,"same_values" if labels.is_empty() else "+".join(labels))

	func report() -> Dictionary:
		return {"production_us":production_us,"world_fields_us":fields_us,"script_us":script_us,
			"visits":visits,"queued":queued,"changed_orders":changed_orders,"header_only":header_edits,"native_people":native_people,"native_sites":native_sites,
			"progress_only":progress_only,"labels":labels,"solved_poses":solved,"explicit_poses":explicit_poses,"reused_poses":reused_poses,
			"crew_candidates":candidates,"reused_workers":reused_workers,"completed_orders":completions,
			"people_changes":actors,"building_changes":buildings}

class Profile extends RefCounted:
	var stall:StallProfile
	var detail:WorkProfile
	var verify_workers:=false
	var nav:TimedNav
	var section:StringName=&""
	var start_usec:=0
	var start_search:=0
	var totals:Dictionary={}
	var checkpoint:Dictionary={}

	# Numeric payload sizes count logical fields, excluding container headers,
	# reference handles and allocation overhead. Inclusive timers may overlap.
	var crossings:Dictionary={}
	# Only the route trace run groups requests by initiating phase. A
	# cache hit still crosses the boundary, a native vehicle detour does not.
	var route_origins:Dictionary={}
	func cross(key:StringName,started:int,sent:int,received:int) -> void:
		if not crossings.has(key): crossings[key]={"calls":0,"in_bytes":0,"out_bytes":0,"inclusive_us":0}
		var row:Dictionary=crossings[key]
		row.calls+=1
		row.in_bytes+=sent
		row.out_bytes+=received
		var cost:=Time.get_ticks_usec()-started
		row.inclusive_us+=cost
		if stall!=null: stall.calls[key]=stall.calls.get(key,0)+cost
		if nav.route_trace!=null and (key==&"route" or key==&"trip"):
			var origin:=str(section)
			if water_start!=0: origin+="/water"
			if not route_origins.has(origin): route_origins[origin]={"calls":0,"inclusive_us":0,"out_bytes":0}
			var source:Dictionary=route_origins[origin]
			source.calls+=1
			source.inclusive_us+=cost
			source.out_bytes+=received

	# Reference-backed rows have variable-size nested containers. Count
	# records separately so numeric byte totals never imply a deep copy.
	func records(key:StringName,n:int) -> void:
		var row:Dictionary=crossings[key]
		row.records=row.get("records",0)+n

	var publication:Dictionary={}
	var actor_rows:=0
	var reused_rows:=0
	func sampled(count:int,population:int) -> void:
		actor_rows+=count
		reused_rows+=population-count
	func capture(key:StringName,started:int) -> int:
		var now:=Time.get_ticks_usec()
		publication[key]=publication.get(key,0)+now-started
		if stall!=null: stall.capture[key]=stall.capture.get(key,0)+now-started
		return now

	var people_usec:=0
	var water:Dictionary={}
	var water_start:=0
	var water_last:=0
	var water_search:=0
	var water_requests:=0
	var water_hits:=0
	var water_searches:=0

	# Nested timings explain the water burst. These overlap phase totals.
	func begin_water() -> void:
		water_start=Time.get_ticks_usec()
		water_last=water_start
		water_search=nav.search_usec
		water_requests=nav.requests
		water_hits=nav.cache_hits
		water_searches=nav.searches

	func water_stage(stage:StringName) -> void:
		var now:=Time.get_ticks_usec()
		var key:=str(stage)+"_us"
		water[key]=water.get(key,0)+now-water_last
		water_last=now

	func end_water(stage:StringName,outcome:String) -> void:
		var key:=str(stage)
		water[key+"_us"]=water.get(key+"_us",0)+Time.get_ticks_usec()-water_start
		water[key+"_path_us"]=water.get(key+"_path_us",0)+nav.search_usec-water_search
		water[key+"_requests"]=water.get(key+"_requests",0)+nav.requests-water_requests
		water[key+"_cache_hits"]=water.get(key+"_cache_hits",0)+nav.cache_hits-water_hits
		water[key+"_searches"]=water.get(key+"_searches",0)+nav.searches-water_searches
		water[outcome]=water.get(outcome,0)+1
		water_start=0

	var minute_totals:Dictionary={}
	var minute_publish:=0
	var minute_people:=0
	var minute_search:=0
	var minute_requests:=0
	var minute_searches:=0
	var minute_hits:=0
	var minute_components:=0

	func log_minute(w:WorldState,pub:int,dt:int) -> void:
		var phases:={}
		for key in totals: phases[key]=(totals[key]-minute_totals.get(key,0))/1000.0
		var data:={"elapsed":w.elapsed,"advance_ms":dt/1000.0,"profile_ms":phases,
			"publish_ms":(pub-minute_publish)/1000.0,"people_ms":(people_usec-minute_people)/1000.0,
			"search_ms":(nav.search_usec-minute_search)/1000.0,"paths":nav.requests-minute_requests,
			"searches":nav.searches-minute_searches,"cache_hits":nav.cache_hits-minute_hits,
			"component_hits":nav.component_hits-minute_components,"water":water}
		if w.elapsed>=64740 and w.elapsed<=64980:
			data.thirsty=w.settlers.filter(func(s): return s.water_seconds<=0).size()
			data.fetching=w.settlers.filter(func(s): return s.need_task=="water").size()
			data.travelling=w.settlers.filter(func(s): return not s.path.is_empty()).size()
			data.stationed=w.settlers.filter(w.stationed_at_work).size()
			var targets:={}
			for s in w.settlers:
				if s.need_task=="water" and not s.water_source.is_empty(): targets[s.need_target]=true
			data.distinct_targets=targets.size()
			data.banks=w.river_banks.size()
		print("MINUTE ",JSON.stringify(data))
		water.clear()
		minute_totals=totals.duplicate()
		minute_publish=pub
		minute_people=people_usec
		minute_search=nav.search_usec
		minute_requests=nav.requests
		minute_searches=nav.searches
		minute_hits=nav.cache_hits
		minute_components=nav.component_hits

	func mark(next:StringName) -> void:
		var now:=Time.get_ticks_usec()
		if not section.is_empty():
			var exclusive:=now-start_usec-(nav.search_usec-start_search)
			totals[section]=totals.get(section,0)+exclusive
		section=next
		if stall!=null: stall.phase=next
		start_usec=now
		start_search=nav.search_usec

	func milliseconds(hourly:bool) -> Dictionary:
		var result:={}
		for key in totals:
			var prior:int=checkpoint.get(key,0) if hourly else 0
			result[key]=(totals[key]-prior)/1000.0
		if hourly: checkpoint=totals.duplicate()
		return result

class TimedSession extends SimulationSession:
	var stall:StallProfile
	var publish_usec:=0
	var publishes:=0
	func publish() -> void:
		var t:=Time.get_ticks_usec()
		if stall==null:
			super.publish()
		else:
			var _held:=snapshot
			super.publish()
			var release:=Time.get_ticks_usec()
			_held=null
			stall.release_us=Time.get_ticks_usec()-release
		publish_usec+=Time.get_ticks_usec()-t
		publishes+=1

var w: WorldState
var nav: TimedNav
var n: int
var drivers: int
var travelling: int
var first_poses: Array[Vector3] = []
var valid := true

# Optional exhaustive check, run separately from performance trials.
# Compare with a fresh capture that cannot reuse a stale revision. Resolve
# the lazy pose offset before comparing values and ignore derived caches.
func verify_publication(snapshot:WorldSnapshot) -> bool:
	var counts:={}
	for i in w.settlers.size():
		var s:=w.settlers[i]
		var row:Array=snapshot._people[s.id]
		SnapshotRecord._pose_fields(row)
		if row[SnapshotRecord.Row.HISTORY] is int:
			var slot:int=row[SnapshotRecord.Row.HISTORY]
			if slot!=i:
				push_error("Wrong work slot for actor %s"%s.id)
				return false
			var pair:Array=snapshot._work.read_work(slot)
			row=row.duplicate()
			row[SnapshotRecord.Row.HISTORY]=pair[0]
			row[SnapshotRecord.Row.PRACTICE]=pair[1]
		var check:=SnapshotRecord.sample(s,[],snapshot._tick,i)
		if check.slice(0,SnapshotRecord.Row.GEAR)!=row.slice(0,SnapshotRecord.Row.GEAR):
			var slots:=[]
			for k in SnapshotRecord.Row.GEAR:
				if check[k]!=row[k]: slots.append(SnapshotRecord.Row.keys()[k])
			push_error("Stale snapshot at %s, actor %s, fields %s"%[w.elapsed,s.id,slots])
			return false
		if s.workplace_id>=0:
			counts[s.workplace_id]=counts.get(s.workplace_id,Vector2i.ZERO)+Vector2i(1,int(s.working))
		var saved:=int(s.suspended_task.get("workplace",-1))
		if saved>=0 and saved!=s.workplace_id: counts[saved]=counts.get(saved,Vector2i.ZERO)+Vector2i(1,0)
	for b in w.buildings:
		var row:SnapshotRecord=snapshot.get_building(b.id)
		var fresh:=SnapshotRecord.building(b)
		if row==null or row._identity!=fresh._identity or row._fields!=fresh._fields or row._motion!=fresh._motion or row._containers!=fresh._containers:
			push_error("Stale building at %s, site %s"%[w.elapsed,b.id])
			return false
	if counts!=snapshot._staff:
		push_error("Stale staff counts at %s"%w.elapsed)
		return false
	return true

func _init():
	var args:=OS.get_cmdline_user_args()
	var verify:=args.has("--verify-publication")
	var stalls:=args.has("--profile-stalls")
	assert(int(verify)+int(stalls)+int(args.has("--profile-work"))<=1)
	var speed:=int(args[0]) if not args.is_empty() else 1
	var duration:=int(args[1]) if args.size()>1 else 24
	assert(speed in [1,5] and duration>=1 and duration<=24)
	fixture(1000)
	var fleet:Array=w.frontier.carts
	assert(valid and w.settlers.size()==1000 and w.buildings.size()==520)
	assert(fleet.filter(func(c): return c.vehicle_kind=="pickup").size()==200)
	assert(fleet.size()==230 and fleet.filter(func(c): return c.vehicle_kind=="lorry").size()==30)
	var profile:=Profile.new()
	profile.nav=nav
	profile.verify_workers=verify
	w._profile=profile
	var session:=TimedSession.new(w)
	session.publish()
	profile.publication.clear()
	profile.actor_rows=0
	profile.reused_rows=0
	profile.people_usec=0
	session.publish_usec=0
	session.publishes=0
	if args.has("--profile-work"): profile.detail=WorkProfile.new()
	if stalls:
		nav.route_trace=HashingContext.new()
		nav.route_trace.start(HashingContext.HASH_SHA256)
	var total:=0
	var peak:=0
	var previous:=0
	var previous_paths:=0
	var previous_pub:=0
	var previous_search:=0
	var prior_hits:=0
	var prior_searches:=0
	var prior_detours:=0
	for h in duration:
		for i in range(360/speed):
			var before:=w.elapsed
			if stalls and profile.stall==null and int(before) in STALL_STARTS:
				profile.stall=StallProfile.new()
				session.stall=profile.stall
				nav.probe=profile.stall
			var previous_snapshot:WorldSnapshot=session.snapshot if profile.detail!=null else null
			var t:=Time.get_ticks_usec()
			session.advance_real_seconds(1.0/60.0,speed)
			var dt:=Time.get_ticks_usec()-t
			total+=dt
			peak=maxi(peak,dt)
			if w.elapsed!=before:
				profile.log_minute(w,session.publish_usec,dt)
				if profile.stall!=null:
					profile.stall.report(w.elapsed)
					profile.stall=null
					session.stall=null
					nav.probe=null
				if profile.detail!=null: profile.detail.observe(previous_snapshot,session.snapshot)
				if verify and not verify_publication(session.snapshot):
					quit(1)
					return
		var state:=state_record()
		state.append([w.foot_traffic_hour,w.foot_traffic_day,w.foot_traffic_changed,w.cache_seed,w.needs_enabled,w.settlers.map(func(s):return s._needs_due)])
		var hash_ctx:=HashingContext.new()
		hash_ctx.start(HashingContext.HASH_SHA256)
		hash_ctx.update(var_to_bytes(state))
		var digest:=hash_ctx.finish().hex_encode()
		valid=valid and w.elapsed==43200+(h+1)*3600 and w.pending_seconds==0 and w.tick_remainder==0 and session.snapshot.elapsed==w.elapsed
		print("HOUR ",JSON.stringify({"undiscovered":w.caches.filter(func(c):return not c.discovered).size(),"speed":speed,"hour":h+1,"elapsed":w.elapsed,"digest":digest,"profile_ms":profile.milliseconds(true),
			"cache_hits":nav.cache_hits-prior_hits,"detour_hits":nav.detour_hits-prior_detours,"searches":nav.searches-prior_searches,
			"ms":(total-previous)/1000.0,"paths":nav.requests-previous_paths,"search_ms":(nav.search_usec-previous_search)/1000.0,
			"publish_ms":(session.publish_usec-previous_pub)/1000.0,"moving":w.settlers.filter(func(s):return not s.path.is_empty()).size(),
			"sleeping":w.settlers.filter(func(s):return s.inside_building>=0).size(),"drinking":w.settlers.filter(func(s):return s.need_task=="water").size(),
			"producing":w.buildings.filter(func(b):return b.operation_working).size(),"people":w.settlers.size()}))
		previous=total
		previous_paths=nav.requests
		previous_search=nav.search_usec
		prior_hits=nav.cache_hits
		prior_detours=nav.detour_hits
		prior_searches=nav.searches
		previous_pub=session.publish_usec
	if stalls:
		print("ROUTE_ORIGINS ",JSON.stringify(profile.route_origins))
		print("ROUTE_TRACE ",nav.route_trace.finish().hex_encode())
	if profile.detail!=null: print("WORK ",JSON.stringify(profile.detail.report()))
	print("DAY ",JSON.stringify({"speed":speed,"hours":duration,"ms":total/1000.0,"peak_ms":peak/1000.0,"profile_ms":profile.milliseconds(false),
		"sampled_people":profile.actor_rows,"reused_people":profile.reused_rows,"boundary":profile.crossings,"capture_us":profile.publication,"people_ms":profile.people_usec/1000.0,"native_steps":nav.native_steps,"native_searches":nav.native_searches,
		"cache_hits":nav.cache_hits,"component_hits":nav.component_hits,"searches":nav.searches,"detour_hits":nav.detour_hits,"publishes":session.publishes,
		"publish_ms":session.publish_usec/1000.0,"search_ms":nav.search_usec/1000.0,"paths":nav.requests,"valid":valid,"pending":w.pending_seconds}))
	quit(0 if valid else 1)

func make_population(size:int):
	n = size
	drivers = roundi(n*.23)
	travelling = roundi(n*.43)
	first_poses.clear()
	w = WorldState.new(false)
	w.elapsed = 12*3600
	nav = TimedNav.new()
	nav.region = Definitions.valley_region()
	nav.cell_size = Vector2.ONE*Definitions.TILE_SIZE
	nav.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	nav.update()
	w.navigation = nav
	# Same size and height-aware graph as the game. Open lanes, no town ruins.
	w.terrain_heights = {Vector2i(123,-74):0.5}
	nav.configure(w.terrain_heights)
	nav.fill_solid_region(Definitions.NORTHWEST_GAP,true)
	nav.fill_solid_region(Definitions.SOUTHEAST_GAP,true)
	var slots := []
	for i in range(roundi(n*.52)):
		var b: BuildingData = BuildingData.new()
		b.id = w.next_id
		w.next_id += 1
		b.kind = KINDS[i % KINDS.size()]
		b.tile = Vector2i(-128+8*(i%16),56+6*(i/16))
		b.current_recipe = Definitions.recipe_for(b.kind).id
		w.buildings.append(b)
		nav.fill_solid_region(Rect2i(b.tile,b.footprint()),true)
		if b.worker_capacity()>=2:
			var stands := b.work_tiles()
			for j in range(2): slots.append([b.id,stands[j]])
	var used := {}
	for i in range(n):
		var s := SettlerData.new()
		s.id = w.next_id
		w.next_id += 1
		s.combat.last_latrine_day = 0
		s.needs_day = 0
		var tile := Vector2i(2+8*(i%15),-73+4*(i/15))
		if i>=travelling:
			var work = slots[i-travelling]
			tile = work[1]
			s.job = "Work"
			s.workplace_id = work[0]
			s.work_tile = tile
			s.working = true
		if not w.walkable(tile) or used.has(tile) or not Definitions.in_valley(tile):
			push_error("Bad fixture tile %s" % tile)
			valid = false
		used[tile] = true
		s.position = Definitions.tile_center(tile)
		first_poses.append(s.position)
		w.settlers.append(s)
		if i<drivers:
			var cart = w.Carts.create(w,tile,"pickup" if i<roundi(n*.2) else "lorry")
			cart.driver = s.id
			cart.fuel_metres = 1000.0
			s.job = "Cart"
			s.cart_id = cart.id
			s.driving = true
	for good in ["wood","clay","coal","water","scrap","brick"]:
		w.stock[good] = 10000.0
	w.industry.rebuild(w)
	set_routes(1,travelling)
	print("Fixture ",n," ready")

func set_routes(phases:int, active_count:int):
	for i in range(travelling):
		var s := w.settlers[i]
		s.position = first_poses[i]
		s.path.clear()
		if i<active_count:
			for step in range(1,7): s.path.append(s.position+Vector3.RIGHT*2.0*step)
			s.position.x += 2.0 * float(i%phases)/phases
		if s.driving:
			var cart:Dictionary = w.frontier.carts[i]
			cart.position = [s.position.x,0,s.position.z]
			var site := Definitions.world_tile(s.position if s.path.is_empty() else s.path[-1])
			cart.site = [site.x,site.y]
			cart.fuel_metres = 1000.0
			cart.distance_driven = 0.0

## Reuse the population mix and route lengths on the generated map. This is
## a load fixture, so spawn directly without construction costs or zoning.
func fixture(size:int):
	make_population(size)
	var population:=w
	seed(42)
	w=WorldState.new()
	nav=TimedNav.new()
	nav.region=Definitions.valley_region()
	nav.expanded=OS.get_cmdline_user_args().has("--expanded-map")
	nav.cell_size=Vector2.ONE*Definitions.TILE_SIZE
	nav.diagonal_mode=AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	nav.update()
	w.navigation=nav
	w.create_map(42)
	w.settlers=population.settlers
	w.frontier.carts=population.frontier.carts
	w.next_id=population.next_id
	w.elapsed=population.elapsed
	w.stock=population.stock
	var banned: Dictionary={}
	for bridge in w.buildings:
		bridge.id=w.next_id
		w.next_id+=1
		for tile in bridge.work_tiles(): banned[tile]=true
	for tile in w.bridge_tiles: banned[tile]=true
	# Anchor initial placements to the historical footprint even when travel
	# can leave it. A change to an outer river should not move the whole fleet.
	var region:=nav.region
	var movers:=0
	for y in range(region.position.y+1,region.end.y-1,2):
		for x in range(region.position.x+1,region.end.x-7,8):
			var tile:=Vector2i(x,y)
			var free:=true
			for d in range(7):
				var p:=tile+Vector2i.RIGHT*d
				if not Definitions.in_valley(p) or not w.walkable(p) or banned.has(p) or (d>0 and not w.terrain_edge_allowed(p-Vector2i.RIGHT,p)):
					free=false
					break
			if not free: continue
			for d in range(7): banned[tile+Vector2i.RIGHT*d]=true
			first_poses[movers]=Definitions.tile_center(tile)
			movers+=1
			if movers==travelling: break
		if movers==travelling: break
	var remaining:=population.buildings.duplicate()
	for bridge in w.buildings:
		for b in remaining:
			if b.kind=="fortification":
				remaining.erase(b)
				break
	var slots: Dictionary={}
	var cursor:=0
	for y in range(region.end.y-6,region.position.y,-1):
		for x in range(region.position.x+1,region.end.x-5):
			var b:BuildingData=remaining[cursor]
			var tile:=Vector2i(x,y)
			if banned.has(tile) or not w.walkable(tile): continue
			var area:=Rect2i(tile,b.footprint()).grow(0 if b.kind=="fortification" else 1)
			var free:=true
			for py in range(area.position.y,area.end.y):
				for px in range(area.position.x,area.end.x):
					var p:=Vector2i(px,py)
					if not Definitions.in_valley(p) or not w.walkable(p) or banned.has(p):
						free=false
						break
				if not free: break
			if not free: continue
			for py in range(area.position.y,area.end.y):
				for px in range(area.position.x,area.end.x): banned[Vector2i(px,py)]=true
			b.tile=tile
			w.buildings.append(b)
			if b.worker_capacity()>=2: slots[b.id]=b.work_tiles()
			cursor+=1
			if cursor==remaining.size(): break
		if cursor==remaining.size(): break
	if movers!=travelling or w.buildings.size()!=520:
		push_error("Incomplete generated layout %s %s"%[movers,w.buildings.size()])
		valid=false
		return
	w.rebuild_navigation()
	for i in range(travelling,n):
		var s:=w.settlers[i]
		s.work_tile=slots[s.workplace_id].pop_front()
		if not w.walkable(s.work_tile): valid=false
		s.position=Definitions.tile_center(s.work_tile)
		first_poses[i]=s.position
	w.industry.rebuild(w)
	set_routes(1,travelling)
	nav.reset_counts()
	print("Generated map ",w.buildings.size()," buildings, ",w.settlers.size()," settlers, ",w.frontier.carts.size()," vehicles, ",w.resources.size()," deposits")

func state_record() -> Array:
	var people := []
	for s in w.settlers:
		people.append([s.to_dict(),s.position,s.path,s.working,s.driving,s.pushing,s.activity,s.eating,
			s.avoidance_retry,s.animation_distance,s.work_animation_time,s.uphill_seconds,s.recovery_goods])
	var buildings := []
	for b in w.buildings:
		buildings.append([b.to_dict(),b.operation_working,b.operation_starts,b.operation_floor,b.operation_plot,b.walled_out])
	return [w.elapsed,w.pending_seconds,w.tick_remainder,people,buildings,w.stock,w.frontier.to_dict(),w.combat.to_dict(),
		w.research.extracted,w.resources,w.caches,w.events,w.ground_goods,w.goods_history,w.goods_totals,w.cells,
		w.terrain_heights,w.water_tiles,w.water_surface,w.fixed_bridges,w.foot_traffic,w.worn_cells,w.hour_wear,w.hour_cells,
		w.foot_traffic_revision,w.enclosures,w.next_id,w.trip_lengths]
