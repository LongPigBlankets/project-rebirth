extends SceneTree
## Differential coverage for the systems that cross RebirthWorld.
const Native=preload("res://scripts/native_simulation.gd")
const Schedule=preload("res://scripts/production_schedule.gd")
var checks:=0
var failures:=0

# Exercise bridge paths absent from the peaceful day fixture.
class Observer:
	var calls:Dictionary={}
	func cross(key:StringName,_start:int,_sent:int,_received:int) -> void:
		calls[key]=calls.get(key,0)+1
	func mark(_name:StringName) -> void: pass

func check(ok:bool,context:String) -> void:
	checks+=1
	if ok: return
	failures+=1
	if failures<=12: push_error(context)

func _init() -> void:
	if not Native.enabled() or not WorldState.NativeWorld.available():
		printerr("Build the Rust extension before running native_core_test.")
		quit(2)
		return
	clock_and_services()
	bank_wave()
	mixed_water()
	deferred_views()
	column_generations()
	crew_generations()
	sleep_wave()
	snapshots()
	retained_snapshots()
	change_journal()
	work_generations()
	cached_production()
	movement_snapshot()
	retained_route()
	stalled_production()
	economy()
	resume_save()
	print("NATIVE_CORE_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)

func scene(count:int=4) -> WorldState:
	var w:=WorldState.new()
	w.elapsed=12*3600
	w.navigation.region=Rect2i(0,0,48,48)
	w.navigation.update()
	w.terrain_heights={Vector2i(4,8):0.5}
	w.navigation.configure(w.terrain_heights)
	for i in count:
		var s:=SettlerData.new()
		s.id=w.next_id
		w.next_id+=1
		s.manual_wait=true
		s.position=Definitions.tile_center(Vector2i(4+i%40,8+i/40))
		s.combat.last_latrine_day=0
		s.needs_day=0
		w.settlers.append(s)
	return w

func compare(a:WorldState,b:WorldState,dt:float) -> void:
	Native._enabled=false
	a.advance(dt)
	Native._enabled=true
	b.advance(dt)
	var label:=" at "+str(a.elapsed)
	check(a._core==null and b._core!=null,"Backends"+label)
	check([a.pending_seconds,a.elapsed,a.tick_remainder]==[b.pending_seconds,b.elapsed,b.tick_remainder],"Clock"+label)
	check(a.stock==b.stock and a.caches==b.caches and a.combat.to_dict()==b.combat.to_dict(),"Services"+label)
	check(a.settlers.size()==b.settlers.size(),"Roster"+label)
	for i in mini(a.settlers.size(),b.settlers.size()):
		var p:=a.settlers[i]
		var q:=b.settlers[i]
		check(p.to_dict()==q.to_dict() and p.path==q.path and p._needs_due==q._needs_due and p.working==q.working and p.animation_distance==q.animation_distance and p.avoidance_retry==q.avoidance_retry,"Actor "+str(p.id)+label)

func clock_and_services() -> void:
	var a:=scene()
	var b:=scene()
	for w in [a,b]:
		w.elapsed+=1720
		w.tick_remainder=40.0
		w.settlers[0].skills.exploration=1
		w.caches.append({"id":2,"discovered":false,"contents":[],"location":[4,8],"discovery_condition":{"radius":2}})
		var s:SettlerData=w.settlers[1]
		s.hold_seconds=100
		s.hold_arrived=true
		s.need_drain=101.0
		s.water_credit=23.0
		s.path=PackedVector3Array([s.position+Vector3.RIGHT*12])
	for dt in [1,12,7,10,50]: compare(a,b,dt)
	check(b.caches[0].discovered and b.navigation.native_steps>0,"Discovery and native movement exercised")
	for w in [a,b]:
		w.settlers[1].path[0]+=Vector3.FORWARD*2
		w.settlers[1].water_seconds=9123.5
		w.settlers[1].awake_drain=8.75
		w.settlers.reverse()
	compare(a,b,60)
	for w in [a,b]:
		w.settlers.remove_at(0)
		var enemy:=SettlerData.new()
		enemy.id=888
		enemy.position=w.settlers[-1].position+Vector3.RIGHT
		enemy.combat.seen=true
		w.combat.enemies.append(enemy)
	var observer:=Observer.new()
	b._profile=observer
	for dt in [7,13,20,40,60]: compare(a,b,dt)
	for key in [&"targets",&"cooldowns",&"hits"]:
		check(observer.calls.get(key,0)>0,"Combat audit records "+str(key))
	b._profile=null
	for w in [a,b]: w.combat.enemies.clear()
	for dt in [40,60,1800,3600]: compare(a,b,dt)

func bank_wave() -> void:
	var a:=scene(40)
	var b:=scene(40)
	for w in [a,b]:
		for s in w.settlers: s.water_seconds=0
		for x in 36: w.river_banks.append(Vector2i(x+4,20))
		w.navigation.set_point_solid(Vector2i(5,20),true)
	b.native_world()
	var nav=b.navigation
	nav.native_map()
	nav._label_components()
	b._lookup.begin_services()
	b._core.prepare_water(b,0)
	check(b._core.water_choices.size()==40 and nav._prefetched.size()==35,"Shared water choices and batched routes")
	check(nav._paths.is_empty(),"Speculation leaves the demand cache unchanged")
	b._core.finish_services(b)
	b._lookup.assigning=false
	compare(a,b,60)
	check(nav._prefetched.is_empty() and b._core.water_choices.is_empty(),"No stale reservations")
	check(b.settlers.filter(func(s):return s.water_source.is_empty()).size()==5,"Capacity, blocked bank and ordered claims")
	var pairs:Array[Vector2i]=[Vector2i(nav._id(Vector2i(4,8)),nav._id(Vector2i(42,23)))]
	nav.prefetch(pairs)
	nav.set_point_solid(Vector2i(42,23),true)
	check(nav._prefetched.is_empty() and nav.get_id_path(Vector2i(4,8),Vector2i(42,23)).is_empty(),"Terrain invalidates staged paths")

func mixed_water() -> void:
	var a:=scene(3)
	var b:=scene(3)
	for w in [a,b]:
		var store:=BuildingData.new()
		store.id=100
		store.kind="storage"
		store.tile=Vector2i(10,20)
		store.inventory_buffers.water=1
		w.buildings.append(store)
		w.stock.water=1
		w.river_banks.append(Vector2i(40,38))
		w._lookup.index_sites(w)
		w._lookup.begin_services()
		for s in w.settlers: s.need_task="water"
	b.native_world()
	b.navigation.native_map()
	b.navigation._label_components()
	for i in [0,0,1,2]:
		for w in [a,b]:
			if i==2: w.Needs.resume(w,w.settlers[0])
			check(w.Needs.route_water(w,w.settlers[i]),"Route to a live water choice")
		var s:=b.settlers[i]
		check(s.water_source==a.settlers[i].water_source and s.need_target==a.settlers[i].need_target,"Ordered mixed choice with a retry and release")
		check(s.water_source.kind==("river" if i==1 else "storage"),"An outstanding trip claims one whole unit")
	check(b._lookup.water_map!=0,"Native mixed index used")
	b._lookup.begin_services()
	check(b._lookup.water_map==0 and b._lookup.water_edits.is_empty(),"Storage claims cannot outlive their pass")

func deferred_views() -> void:
	var w:=scene(2)
	var b:=BuildingData.new()
	b.id=101
	b.tile=Vector2i(20,20)
	w.buildings.append(b)
	var session:=SimulationSession.new(w)
	session.advance_real_seconds(0.1,1)
	var base:=session.snapshot
	var s:=w.settlers[0]
	s.activity="Inspecting"
	s.position+=Vector3.RIGHT
	s.work_animation_time=1.75
	b.status="Testing"
	b.progress=21.25
	b.operation_batch=3
	session._step_publish=true
	session.publish()
	var held:=session.snapshot
	var position:=s.position
	s.activity="Finished"
	s.position+=Vector3.BACK
	b.progress=33.0
	b.stats.example={"changed":true}
	session.publish()
	session._step_publish=false
	check(held._view!=null and not held._projected and held._buildings.is_empty(),"Skipped projection for unread render and site rows")
	check(is_same(held._base_people[s.id],base._base_people[s.id]) and is_same(held._base_sites[b.id],base._base_sites[b.id]),"Hot edits reuse detached stable data")
	var pose=held.get_pose(s.id)
	check(pose.position==position and pose.work_animation_time==1.75 and not held._projected,"Single lazy pose reads the old generation")
	check(held.poses[0]==pose and held.get_settler(s.id).activity=="Inspecting","Bulk reads retain a previously requested pose")
	check(held.get_building(b.id).progress==21.25 and held.buildings[0].operation_batch==3 and not held.buildings[0].stats.has("example"),"Deferred production progress and operation fields are detached")
	check(session.snapshot.get_settler(s.id).position==s.position and session.snapshot.get_building(b.id).progress==33.0,"A later edit supersedes the previous frame")

func column_generations() -> void:
	var w:=scene(1)
	var session:=SimulationSession.new(w)
	session.advance_real_seconds(0.1,1)
	var s:=w.settlers[0]
	session._step_publish=true
	s.position=Vector3(11,2,9)
	s.animation_distance=12.5
	s.avoidance_retry=0.25
	s.working=true
	s.activity="Mining"
	session.publish()
	var first:=session.snapshot
	s.work_animation_time=4.0
	s.warmth_seconds=378.5
	s.activity="Paused"
	s.activity="Mining"
	s.working=false
	s.working=true
	session.publish()
	var second:=session.snapshot
	s.fear=1.5
	s.task_progress=0.75
	s.uphill_seconds=0.5
	s.pushing=true
	s.activity="Walking"
	session.publish()
	var third:=session.snapshot
	s.display_name="New name"
	s.position+=Vector3.RIGHT
	session.publish()
	s.activity="At camp"
	session.publish()
	session._step_publish=false
	var a=first.get_settler(s.id)
	var b=second.get_settler(s.id)
	var c=third.get_settler(s.id)
	check(a.position==Vector3(11,2,9) and a.animation_distance==12.5 and a.avoidance_retry==0.25 and a.work_animation_time!=4.0,"First view remains detached across sparse edits")
	check(b.position==a.position and b.working and b.activity=="Mining" and b.work_animation_time==4.0 and b.warmth_seconds==378.5,"Timer patch retains pose and final activity")
	check(c.activity=="Walking" and c.pushing and c.fear==1.5 and c.uphill_seconds==0.5 and c.task_progress==0.75 and c.position==b.position,"Independent activity and effort columns")
	var current=session.snapshot.get_settler(s.id)
	check(current.position==s.position and current.display_name==s.display_name and current.activity=="At camp","Base row replacement resets all projected columns")

func crew_generations() -> void:
	var w:=scene(4)
	var core=w.native_world()
	var a:=w.settlers[0]
	var b:=w.settlers[1]
	var c:=w.settlers[2]
	c.workplace_id=27
	a.workplace_id=27
	core.index_crews(w)
	check(w.workplace_candidates(27)==[a,c],"Initial roster order")
	b.workplace_id=19
	b.workplace_id=27
	c.workplace_id=-1
	core.index_crews(w)
	check(w.workplace_candidates(27)==[a,b] and w.workplace_candidates(19).is_empty(),"Coalesced transfers and removal")
	w.settlers.reverse()
	core.index_crews(w)
	check(w.workplace_candidates(27)==[b,a],"Reordered workers retain simulation order")
	var replacement:=SettlerData.new()
	replacement.id=a.id
	replacement.workplace_id=27
	w.settlers[3]=replacement
	core.index_crews(w)
	a.workplace_id=30
	core.index_crews(w)
	check(w.workplace_candidates(27)==[b,replacement] and w.workplace_candidates(30).is_empty(),"Old owner detached on replacement")
	w.settlers.clear()
	core.index_crews(w)
	check(w.workplace_candidates(27).is_empty(),"Empty roster clears all membership")

func sleep_wave() -> void:
	var a:=scene(44)
	var b:=scene(44)
	for w in [a,b]:
		w.elapsed=46*3600
		for x in [4,10,16,22,28,34,40]:
			var tent:=BuildingData.new()
			tent.id=100+x
			tent.kind="tent"
			tent.tile=Vector2i(x,22)
			w.buildings.append(tent)
		for s in w.settlers:
			s.water_seconds=86400
			s.food_seconds=86400
		var sleeper:SettlerData=w.settlers[0]
		sleeper.need_task="sleep"
		sleeper.resting_building_id=w.buildings[0].id
		sleeper.inside_building=sleeper.resting_building_id
		sleeper.scheduled_wake_at=w.elapsed+3600
		w.settlers[7].sleep_seconds=0
		w.settlers[7]._needs_due=true
	b.native_world()
	var nav=b.navigation
	nav.native_map()
	nav._label_components()
	b._lookup.begin_services()
	var ops:=WorldState.Decisions.plan(b,WorldState.Decisions.Phase.DISPATCH,true)
	b._core.prepare_sleep(b,7,ops)
	check(nav._prefetched.size()==41,"Reserve space for existing sleepers")
	check(not b._lookup._beds_ready and b._lookup.beds.is_empty(),"Staging cannot claim live beds")
	var first:=nav._id(Definitions.world_tile(b.settlers[7].position))
	var door:=nav._id(b.buildings[0].entry_tiles()[0])
	check(nav._prefetched.has(Vector2i(first,door)),"Rotated dispatch starts with recovery")
	b._core.finish_services(b)
	b._lookup.assigning=false
	compare(a,b,60)
	check(nav._prefetched.is_empty(),"No staged sleep paths after service")
	check(b.settlers[7].resting_building_id==b.buildings[0].id,"Recovery claims first available bed")
	check(b.settlers[5].need_task.is_empty() and b.settlers[6].need_task.is_empty(),"Excess sleepers keep their jobs")

func change_journal() -> void:
	var w:=scene(3)
	var session:=SimulationSession.new(w)
	session.advance_real_seconds(0.1,1)
	var first:=session.snapshot
	var s:=w.settlers[0]
	var id:=s.id
	var initial:=s.need_drain
	session.advance_real_seconds(0.1,1)
	var second:=session.snapshot
	check(is_same(first._people[id],second._people[id]),"Timers can advance without rebuilding the actor")
	check(second.get_settler(id).need_drain==initial+60 and first.get_settler(id).need_drain==initial,"Deferred time columns belong to each snapshot")
	s.display_name="Updated"
	s.position+=Vector3.RIGHT
	s.health=4.25
	s.changed_data()
	s.skills.mechanical=1
	s.changed_data()
	check(session._edits.size()==1,"Repeated actor mutations coalesce")
	session.advance_real_seconds(0.1,1)
	var changed=session.snapshot.get_settler(id)
	check(changed.position==s.position and changed.display_name=="Updated" and changed.skills.mechanical==1 and changed.health==4.25,"Journal updates movement, identity, needs and equipment")
	check(first.get_settler(id).skills.is_empty() and first.get_settler(id).display_name!="Updated","Published branches are detached")
	s.combat.hp=37
	s.health_components.food=0.1
	s.skill_practice={"mechanical":{"solo":0.25}}
	session.publish()
	check(session.snapshot.get_settler(id).combat.hp==37 and session.snapshot.get_settler(id).health_components.food==0.1,"Explicit publish validates raw object edits")
	s.skill_practice.mechanical.solo=0.5
	session.publish()
	check(session.snapshot.get_settler(id).skill_practice.mechanical.solo==0.5,"Nested paused edits detected")
	w.settlers.reverse()
	session.advance_real_seconds(0.1,1)
	check(session.snapshot.settlers[2].id==id and session.snapshot.get_settler(id).need_drain==s.need_drain,"Roster order and timer slots rebind")
	s.id=2001
	session.advance_real_seconds(0.1,1)
	check(not session.snapshot.has_settler(id) and session.snapshot.get_settler(2001).display_name=="Updated","Renumbering drops the old key")
	w.settlers.pop_back()
	session.advance_real_seconds(0.1,1)
	check(not session.snapshot.has_settler(2001) and second.has_settler(id),"Removal detaches the journal and preserves earlier generations")

func work_generations() -> void:
	var w:=scene(2)
	var session:=SimulationSession.new(w)
	var s:=w.settlers[0]
	session.advance_real_seconds(0.1,1)
	var a:=session.snapshot
	s.record_work(0,12)
	s.record_work(12,60)
	s.skill_practice={"cooking":{"solo":0.25}}
	check(session._work_edits.size()==2 and session._edits.is_empty(),"Repeated work changes coalesce independently")
	session.advance_real_seconds(0.1,1)
	var b:=session.snapshot
	check(is_same(a._people[s.id],b._people[s.id]),"Work-only changes reuse the person row")
	s.record_work(60,120)
	s.skill_practice.cooking.solo=0.5
	s.changed_practice()
	session.advance_real_seconds(0.1,1)
	var c:=session.snapshot
	w.settlers.reverse()
	session.advance_real_seconds(0.1,1)
	check(a.get_settler(s.id).work_history.is_empty(),"Work did not leak into an older generation")
	check(b.get_settler(s.id).work_history==[[0.0,60.0]] and b.get_settler(s.id).skill_practice.cooking.solo==0.25,"Delayed work read keeps both columns")
	check(c.get_settler(s.id).work_history==[[0.0,120.0]] and session.snapshot.get_settler(s.id).skill_practice.cooking.solo==0.5,"Reordering keeps work with the owner")
	check(b.get_settler(s.id).work_history[0].is_read_only() and b.get_settler(s.id).skill_practice.cooking.is_read_only(),"Published work columns are immutable")

func cached_production() -> void:
	var a:=scene(2)
	var b:=scene(2)
	b.native_world()
	for w in [a,b]:
		var kiln:=BuildingData.new()
		kiln.id=100
		kiln.kind="kiln"
		kiln.current_recipe="kiln"
		kiln.tile=Vector2i(14,14)
		w.buildings.append(kiln)
		w.stock.wood=100
		w.stock.clay=100
		for i in 2:
			var s:SettlerData=w.settlers[i]
			s.job="Work"
			s.workplace_id=kiln.id
			s.position=Definitions.tile_center(kiln.work_tiles()[i])
	for step in 21:
		for w in [a,b]:
			var site:BuildingData=w.buildings[0]
			var s:SettlerData=w.settlers[0]
			match step:
				2: s.path.append(s.position+Vector3.RIGHT)
				3: s.path.clear()
				4: s.health=3.0
				5: s.skills[Definitions.cached_recipe("kiln").knowledge_domain]=1
				6: s.combat.engaged=true
				7: s.combat.engaged=false
				8: site.walled_out.append(site.work_tiles()[0])
				9: site.walled_out.clear()
				10: site.mode="research"
				11: site.mode="production"; site.enabled=false
				12: site.enabled=true; s.eating=true
				13: s.eating=false; w.settlers.reverse()
				14: site.current_recipe="unknown"
				15: site.current_recipe="kiln"; s.workplace_id=-1
				16: site.progress=Definitions.cached_recipe("kiln").duration-1
				17,18,19,20:
					s.workplace_id=site.id
					s.skills[Definitions.cached_recipe("kiln").knowledge_domain]=step-15
			w.elapsed+=60
			for worker in w.settlers: worker.working=false
			w._lookup.index_crews(w.settlers)
			if w==a:
				w._schedule.begin(w.stock)
				w._production_tick(site)
				w._schedule.finish()
			else:
				w._core.factory.begin(w)
				w._core.factory.visit(w,site)
				w._core.factory.finish(w)
		check(a.buildings[0].to_dict()==b.buildings[0].to_dict() and a.stock==b.stock and a.settlers[0].working==b.settlers[0].working and a.settlers[1].working==b.settlers[1].working,"Cached production matches reference at step %d"%step)

func movement_snapshot() -> void:
	var w:=scene(2)
	var s:=w.settlers[1]
	s.path=PackedVector3Array([s.position+Vector3.RIGHT*12,s.position+Vector3.RIGHT*14])
	w.advance(60)
	var old_position:=s.position
	var old_distance:=s.animation_distance
	var old_path:=s.path.duplicate()
	var published:=WorldSnapshot.new(w)
	check(published._people[s.id][SnapshotRecord.Row.MOTION][0] is int,"Native movement frame was used")
	w.advance(60)
	s.path[0]+=Vector3.BACK
	s.position+=Vector3.LEFT
	s.animation_distance+=0.5
	var paused:=WorldSnapshot.new(w,null,published)
	check(published.get_pose(s.id).position==old_position and published.get_pose(s.id).animation_distance==old_distance,"Held movement generation")
	check(published.get_settler(s.id).path==old_path,"Held route mirror")
	check(paused.get_settler(s.id).path==s.path and paused.get_pose(s.id).position==s.position and paused.get_pose(s.id).animation_distance==s.animation_distance,"Post-step movement edits override the native frame")

func retained_route() -> void:
	var w:=scene(2)
	var session:=SimulationSession.new(w)
	var s:=w.settlers[1]
	s.position+=Vector3(0.25,0,0.1)
	var initial:=s.position
	var destination:=Vector2i(38,23)
	var cells:=w.navigation.get_id_path(Definitions.world_tile(initial),destination)
	var expected:=PackedVector3Array()
	var distance:=0.0
	for tile in cells:
		var p:=Definitions.tile_center(tile)
		distance+=initial.distance_to(p)
		initial=p
		expected.append(p)
	check(w.command_move(s,destination,false) and s.path==expected and w.trip_lengths[s.id]==distance,"Packed command path includes the fractional start and exact ordered length")
	session.advance_real_seconds(0.1,1)
	var base:=session.snapshot
	var base_path:=s.path.duplicate()
	session.advance_real_seconds(0.1,1)
	var held:=session.snapshot
	var held_path:=s.path.duplicate()
	var held_pos:=s.position
	check(held_path!=base_path and is_same(base._base_people[s.id],held._base_people[s.id]) and s._view_route,"Movement advances a retained path without rebuilding the base record")
	s.path=base_path.duplicate()
	session._step_publish=true
	session.publish()
	session._step_publish=false
	check(session.snapshot.get_settler(s.id).path==base_path,"Reverting to the base path clears the native cursor")
	w.settlers.reverse()
	s.path[0]=s.position+Vector3.LEFT
	session.advance_real_seconds(0.1,1)
	check(held.get_settler(s.id).path==held_path and held.get_pose(s.id).position==held_pos,"Delayed path read survives edits and reordering")
	check(base.get_settler(s.id).path==base_path,"A previous cursor stays detached")

func stalled_production() -> void:
	var w:=scene(1)
	var core=w.native_world()
	var site:=BuildingData.new()
	site.kind="kiln"
	site.current_recipe="kiln"
	site.tile=Vector2i(14,14)
	site.id=10
	w.buildings.append(site)
	site.inventory_buffers.heat=1.
	w.stock.clay=100
	var worker:=w.settlers[0]
	worker.position=Definitions.tile_center(site.work_tiles()[0])
	var status:=""
	for i in 4:
		if i==1: site.status="External change"
		if i==2:
			worker.job="Work"
			worker.workplace_id=site.id
		if i==3: worker.workplace_id=-1
		core.index_crews(w)
		core.factory.begin(w)
		core.factory.visit_all(w,[site])
		if i==0: status=site.status
		elif i==2: check(site.progress>0 and site.status!=status,"A qualified worker restarts a retained blocked order")
		else: check(site.status==status,"Waiting status restored on a repeated or newly blocked order")
	w._lookup.refresh_sites(w)
	var layout:=w._lookup.warm_revision
	site.enabled=false
	w._lookup.refresh_sites(w)
	check(w._lookup.warm_revision>layout and not w.at_building(worker,site),"Disabling a workplace invalidates its access and warmth")

func retained_snapshots() -> void:
	var w:=scene(1)
	w.advance(60)
	var s:=w.settlers[0]
	s.work_history=[[1.0,3.0]]
	s.skill_practice={"industry":{"units":2}}
	s.path=PackedVector3Array([s.position+Vector3.RIGHT,s.position+Vector3.RIGHT*2])
	s.suspended_task={"destination":[1,2,3]}
	s.health_components.food=0.25
	s.recovery_goods.append("scrap")
	var site:=BuildingData.new()
	site.id=12
	site.stats={"recipe_runs":{"abc":1}}
	site.inventory_buffers.water=4.5
	w.buildings.append(site)
	var first:=WorldSnapshot.new(w)
	var pose=first.get_pose(s.id)
	var same:=WorldSnapshot.new(w,null,first)
	check(is_same(first.get_building(site.id),same.get_building(site.id)) and is_same(pose,same.get_pose(s.id)),"Stable native site and pose")
	var expected:=SnapshotRecord.person(s)
	var original:=SnapshotRecord.building(site)
	s.suspended_task.destination[0]=9
	s.combat.hp=85
	s.health_components.food=1.0
	s.recovery_goods.clear()
	s.path[1]+=Vector3.UP
	s.work_history[0][1]=6
	s.skill_practice.industry.units=4
	site.stats.recipe_runs.abc=2
	site.inventory_buffers.water=1.0
	var changed:=WorldSnapshot.new(w,null,same)
	for pair in [[first,expected,original],[changed,SnapshotRecord.person(s),SnapshotRecord.building(site)]]:
		var person=pair[0].get_settler(s.id)
		var building=pair[0].get_building(site.id)
		for name in SnapshotRecord.properties(s):
			check(person.get(name)==pair[1].get(name),"Snapshot person "+str(name))
		for name in SnapshotRecord.properties(site):
			check(building.get(name)==pair[2].get(name),"Snapshot building "+str(name))
		check(person.suspended_task.destination.is_read_only() and building.stats.recipe_runs.is_read_only(),"Published nested containers sealed")
	check(pose.combat.hp==100 and changed.get_pose(s.id).combat.hp==85,"Detached render gear")
	var detached:PackedVector3Array=first.get_settler(s.id).path
	detached.clear()
	check(first.get_settler(s.id).path.size()==2,"Route cannot be mutated through a reader")
	var replacement:=SettlerData.new()
	replacement.id=s.id
	replacement.position=Vector3.ONE
	w.settlers[0]=replacement
	var new_site:=BuildingData.new()
	new_site.id=site.id
	w.buildings[0]=new_site
	var replaced:=WorldSnapshot.new(w,null,changed)
	check(replaced.get_pose(s.id).position==Vector3.ONE and replaced.get_building(site.id).stats.is_empty(),"Recycled entity ids")

func snapshots() -> void:
	var w:=scene()
	w.advance(60)
	var s:=w.settlers[0]
	var b:=BuildingData.new()
	b.id=49
	s.workplace_id=b.id
	s.working=true
	s.suspended_task={"workplace":b.id}
	var old:=WorldSnapshot.new(w)
	var initial:=s.need_drain
	var initial_hold:=s.hold_seconds
	check(old.staff_counts(b)==Vector2i(1,1),"Active and suspended claim counted once")
	w.advance(60)
	s.workplace_id=-1
	s.working=false
	s.hold_seconds=423.0
	s.sleep_progress=50.0
	var paused:=WorldSnapshot.new(w,null,old)
	check(paused.staff_counts(b)==Vector2i(1,0),"Suspended assignment retained")
	w.settlers.erase(s)
	var gone:=WorldSnapshot.new(w,null,paused)
	check(gone.staff_counts(b)==Vector2i.ZERO and old.staff_counts(b)==Vector2i(1,1),"Staff deltas survive erasure")
	check(old.get_settler(s.id).need_drain==initial and old.get_settler(s.id).hold_seconds==initial_hold,"Deferred read of old native timer frame")
	check(paused.get_settler(s.id).sleep_progress==50 and paused.get_settler(s.id).hold_seconds==423,"Between-step changes win over frame")
	var person:=w.settlers[0]
	person.loose_target=1
	person.pickup_units=2
	person.workplace_id=4
	var r:=WorldState.Priorities.Reservations.new()
	r.prepare_jobs(w,w.settlers[1])
	r.prepare(w,w.settlers[1])
	check(r.claims.get(1)==2 and r.staff.get(4)==1 and r.counts.get(Definitions.world_tile(person.position))==1,"Priority indexes")
	r.mark(person,-1)
	check(r.claims[1]==0 and r.staff[4]==0,"Release visible before choosing")

func economy() -> void:
	var recipe:=DataSchema.placeholder("recipe").duplicate(true)
	recipe.id="test"
	recipe.duration=60.0
	recipe.produces=[{"good":"wood","grade":1,"qty":1.0}]
	recipe.consumes=[{"good":"iron","min_grade":2,"max_grade":2,"qty":2,"optional":false},
		{"good":"iron","qty":3,"optional":true,"optional_penalty":0.75},
		{"good":"iron","min_grade":3,"qty":1,"optional":true,"optional_penalty":0.25}]
	for qty in [0,1,2,3,4,8]:
		var w:=scene(0)
		w.stock={"iron@3":1.0,"iron":1.0,"iron@2":float(qty),"wood":0.0}
		var stock:=w.stock.duplicate()
		var reference:=Schedule.new()
		reference.begin(stock)
		var factory=w.native_world().factory
		factory.begin(w)
		var sites:=[]
		var expected:=[]
		for i in 2:
			var b:=BuildingData.new()
			b.kind="garden_g4"
			b.id=i+1
			sites.append(b)
			factory.queue(w,b,recipe)
			var plan:=reference.inputs(stock,recipe,0,0)
			expected.append(int(plan.ok))
			if plan.ok:
				WorldState.Inventory.take(stock,plan.items)
				stock.wood+=plan.multiplier
		factory.finish(w)
		reference.finish()
		check(stock==w.stock,"Native transaction grade order and optional deductions "+str(qty))
		check([sites[0].batches,sites[1].batches]==expected,"Consumption affects next building "+str(qty))

func resume_save() -> void:
	var original:=scene()
	original.cache_seed=42
	original.elapsed+=20.0
	original.tick_remainder=20.0
	original.pending_seconds=7.0
	original.settlers[0].need_drain=200.0
	var file:="/private/tmp/rebirth-native-midminute-%d.json"%OS.get_process_id()
	check(original.save_to(file)==OK,"Partial save")
	var a:=WorldState.load_from(file)
	var b:=WorldState.load_from(file)
	check(a!=null and b!=null,"Partial reload")
	if a==null or b==null: return
	compare(a,b,33)
	check(b.tick_remainder==0 and b.pending_seconds==0,"Old partial minute finishes once")
