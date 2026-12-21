extends SceneTree
## Differential tests against direct property reads and the editable A* graph.
const Navigation=preload("res://scripts/terrain_navigation.gd")
var failures:=0
var checks:=0

func check(ok:bool,label:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		if failures<10: push_error(label)

func _init() -> void:
	records()
	render_and_details()
	routes()
	water()
	print("PUBLICATION_ROUTES_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)

func project(source,old):
	if source is SettlerData: return SnapshotRecord.person(source,old)
	return SnapshotRecord.building(source,old)

func records() -> void:
	# Exercise every scalar independently so adding a new property without
	# a revision setter or a live slot cannot silently publish stale state.
	for source in [SettlerData.new(),BuildingData.new()]:
		var last:SnapshotRecord=project(source,null)
		check(project(source,last)==last,"Unchanged record shared")
		for name in SnapshotRecord.properties(source):
			var original:Variant=source.get(name)
			var value:Variant
			match typeof(original):
				TYPE_INT,TYPE_FLOAT: value=original+1
				TYPE_BOOL: value=not original
				TYPE_STRING: value=original+" edited"
				TYPE_VECTOR2I: value=original+Vector2i.ONE
				TYPE_VECTOR3: value=original+Vector3.ONE
				_: continue
			source.set(name,value)
			var next:SnapshotRecord=project(source,last)
			check(next.get(name)==source.get(name) and last.get(name)==original,"Scalar "+str(name))
			last=next
		for name in SnapshotRecord.properties(source):
			check(last._model().get(name)==source.get(name),"Detached helper "+str(name))
	var w:=WorldState.new()
	var s:=SettlerData.new()
	var b:=BuildingData.new()
	s.id=1
	b.id=2
	w.settlers.append(s)
	w.buildings.append(b)
	s.work_history=[[1,2]]
	s.path=PackedVector3Array([Vector3.ONE])
	b.stats.data={"amount":3}
	w.research.record("wood",12)
	var old:=WorldSnapshot.new(w,w.navigation)
	w.research.record("wood",4)
	check(old._query.buildings.is_empty(),"Lazy building models")
	s.position=Vector3.ONE
	b.progress=5
	var frame:=WorldSnapshot.new(w,w.navigation,old)
	check(is_same(old.get_settler(1)._fields,frame.get_settler(1)._fields),"Motion shares cold settler data")
	check(is_same(old.get_building(2)._fields,frame.get_building(2)._fields),"Progress shares cold building data")
	s.path[0]=Vector3.RIGHT
	s.work_history[0][1]=3
	b.stats.data.amount=7
	var changed:=WorldSnapshot.new(w,w.navigation,frame)
	check(old.research.progress("wood")==12 and changed.research.progress("wood")==16,"Research retains callable progress")
	check(changed.get_building(2).progress==5 and old.get_building(2).progress==0,"Building retains numeric progress")
	check(old.get_settler(1).work_history[0][1]==2 and changed.get_settler(1).work_history[0][1]==3,"Nested array edits")
	check(old.get_building(2).stats.data.amount==3 and changed.get_building(2).stats.data.amount==7,"Nested dictionary edits")
	var copy:PackedVector3Array=changed.get_settler(1).path
	copy.clear()
	check(changed.get_settler(1).path==s.path and old.get_settler(1).path[0]==Vector3.ONE,"Path isolation")
	old.nearby_work_target(Vector3.ZERO)
	check(old._query.get_building(2).stats.data.amount==3,"Delayed queries use retained snapshot")
	s.starving=true
	var hungry:=WorldSnapshot.new(w,w.navigation,changed)
	check(hungry.get_settler(1).working_speed==s.working_speed and changed.get_settler(1).working_speed==s.working_speed*2.0,"Derived speed follows its inputs")
	var replacement:=SettlerData.new()
	replacement.id=1
	replacement.display_name="New"
	w.settlers[0]=replacement
	check(WorldSnapshot.new(w,w.navigation,changed).get_settler(1).display_name=="New","Recycled entity ID")

func render_and_details() -> void:
	var w:=WorldState.new()
	var s:=SettlerData.new()
	s.id=72
	s.carried_amount=1
	s.path=PackedVector3Array([Vector3.ONE,Vector3.RIGHT])
	s.work_history=[[1.0,2.0]]
	s.skill_practice={"cooking":{"solo":4.0}}
	s.combat.resume_destination=[2,0,7]
	w.settlers.append(s)
	var second:=SettlerData.new()
	second.id=73
	w.settlers.append(second)
	var first:=WorldSnapshot.new(w)
	var pose=first.get_pose(s.id)
	check(first.poses.is_read_only() and first.poses[0]==pose and first.get_pose(-1)==null,"Stable pose index and immutable roster")
	check(pose.moving and pose.next_point==s.path[0] and pose.cargo_capacity()==s.cargo_capacity(),"First waypoint and carried load")
	check(pose.combat.is_read_only() and not pose.combat.has("resume_destination"),"Only visible combat state in pose")
	check(first._people[72][SnapshotRecord.Row.DETAIL]==null and first._people[73][SnapshotRecord.Row.DETAIL]==null,"Drawing and HUD do not project detailed records")
	pose.position=Vector3.UP
	check(pose.position==s.position,"Pose cannot edit simulation or snapshot")
	s.need_drain=60.0
	s.warmth_seconds=60.0
	s.path[1]=Vector3.UP
	s.work_history[0][1]=10.0
	s.skill_practice.cooking.solo=8.0
	s.combat.resume_destination[0]=6
	var second_frame:=WorldSnapshot.new(w,null,first)
	# Historical details are first requested after all corresponding live data changed.
	var old=first.get_settler(72)
	var next=second_frame.get_settler(72)
	check(old.need_drain==0 and next.need_drain==60 and next.warmth_seconds==60,"Exact drain and warmth retained")
	check(old.path[1]==Vector3.RIGHT and next.path[1]==Vector3.UP,"Changed route tail retained")
	check(old.work_history[0][1]==2 and next.work_history[0][1]==10 and old.work_history[0].is_read_only(),"History detached before first read")
	check(old.skill_practice.cooking.solo==4 and next.skill_practice.cooking.solo==8 and old.skill_practice.cooking.is_read_only(),"Practice detached before first read")
	check(old.combat.resume_destination[0]==2 and next.combat.resume_destination[0]==6,"Combat edits retained")
	check(first._people[73][SnapshotRecord.Row.DETAIL]==null and first.get_settler(72)==old,"Selecting one person caches only one detail")
	var moving=second_frame.get_pose(72)
	s.need_drain=120
	var timers:=WorldSnapshot.new(w,null,second_frame)
	check(timers.get_pose(72)==moving and timers.get_settler(72).need_drain==120,"Drain alone reuses pose")
	s.food_seconds=100
	s.sleep_seconds=200
	s.water_seconds=300
	s.health_components.warmth=0
	s.health=5
	s.happiness=4
	var needs:=WorldSnapshot.new(w,null,timers)
	var hud=needs.get_pose(72)
	check(hud.food_seconds==100 and hud.sleep_seconds==200 and hud.water_seconds==300 and hud.health==5 and hud.happiness==4,"Same-minute needs and HUD values")
	check(hud.health_components.warmth==0 and moving.health_components.warmth==1,"Warmth update isolated")
	check(is_same(old._fields,needs.get_settler(72)._fields),"Needs updates leave identity and assignments shared")
	s.path.clear()
	s.carried_amount=0
	s.combat.in_latrine=true
	w.settlers.reverse()
	var stopped:=WorldSnapshot.new(w,null,needs)
	check(stopped.poses[0].id==73 and stopped.get_pose(72).combat.in_latrine and not hud.combat.in_latrine,"Reordered actors retain correct gear")
	check(not stopped.get_pose(72).moving and stopped.get_pose(72).next_point==null,"Stationary pose has no target")
	w.settlers.erase(s)
	var gone:=WorldSnapshot.new(w,null,stopped)
	check(not gone.has_settler(72) and gone.get_pose(72)==null and gone.get_settler(72)==null and first.has_settler(72),"Removed person retained only by old snapshots")

func routes() -> void:
	var nav:=Navigation.new()
	nav.region=Rect2i(-2,-2,15,15)
	nav.cell_size=Vector2(2,2)
	nav.update()
	nav.configure({Vector2i(3,3):0.5,Vector2i(4,3):1.0})
	nav.set_walls({Navigation._edge(Vector2i(1,4),Vector2i(1,5)):true})
	for y in range(-1,11):
		if y!=6: nav.set_point_solid(Vector2i(5,y),true)
	for y in range(-2,13):
		for x in range(-2,13):
			var start:=Vector2i(x,y)
			if nav.is_point_solid(start): continue
			for end in [Vector2i(7,4),Vector2i(0,8),Vector2i(12,11),Vector2i(-2,-2)]:
				var direct:PackedInt64Array=nav.graph.get_id_path(nav._id(start),nav._id(end))
				var actual:=nav.get_id_path(start,end)
				var ids:=PackedInt64Array()
				for tile in actual: ids.append(nav._id(tile))
				check(direct==ids,"Exact route %s to %s"%[start,end])
	check(nav._shared!=null or nav._native!=null,"Compile on sustained traffic")
	if OS.get_environment("REBIRTH_SIM")=="rust": check(nav._native!=null,"Rust pathfinder loaded")
	var a:=Vector2i(0,1)
	var b:=Vector2i(4,1)
	var original:=nav.get_id_path(a,b)
	var another:Array[Vector2i]=[Vector2i(1,0)]
	var blocked:Array[Vector2i]=[Vector2i(1,1),Vector2i(2,1)]
	var diverted:=nav.detour(a,b,blocked)
	blocked.reverse()
	var repeated:=nav.detour(a,b,blocked)
	check(diverted!=original and diverted==repeated and nav.detour_hits==1,"Order-independent local detours")
	check(nav.detour(a,b,another)==original,"Distinct roadblocks have independent routes")
	repeated.clear()
	check(nav.detour(a,b,blocked)==diverted and nav.get_id_path(a,b)==original,"Independent baseline and detour caches")
	nav.set_point_solid(Vector2i(2,1))
	check(nav._shared==null and nav.get_id_path(a,b)!=original,"Map edit expires compiled topology")
	nav.set_point_solid(Vector2i(2,1),false)
	check(nav.get_id_path(a,b)==original,"Reopening an edge")
	nav.fill_solid_region(Rect2i(2,-2,1,15))
	check(not nav.can_reach(a,b) and not nav.can_reach(b,a),"Connectivity on disconnected terrain")
	check(not nav.get_id_path(a,b,true).is_empty() and nav.get_id_path(a,b).is_empty(),"Partial routes stay independent")
	nav.fill_solid_region(Rect2i(2,-2,1,15),false)
	check(nav.can_reach(a,b),"Permanent edits invalidate disconnected regions")
	# Exercise the bounded queue through the public interface on a flat grid.
	var flat:=Navigation.new()
	flat.region=Rect2i(0,0,9,9)
	flat.update()
	for i in Navigation.ROUTE_LIMIT+1:
		var start:=Vector2i((i/81)%9,i/(81*9))
		var end:=Vector2i(i%9,(i/9)%9)
		flat.get_id_path(start,end)
	check(flat._paths.size()==Navigation.ROUTE_LIMIT and flat.cache_hits==0,"Bounded cache")
	flat.get_id_path(Vector2i.ZERO,Vector2i.RIGHT)
	flat.get_id_path(Vector2i.ZERO,Vector2i.ZERO)
	check(flat.cache_hits==1 and flat._paths.size()==Navigation.ROUTE_LIMIT,"Only the oldest route expires")

func water() -> void:
	var w:=WorldState.new()
	# The first and third sites share a bin. Sites two and three tie.
	w.river_banks.assign([Vector2i(31,5),Vector2i(15,5),Vector2i(16,5)])
	for i in 4:
		var s:=SettlerData.new()
		s.id=i+1
		s.position=Vector3(32,0,11)
		w.settlers.append(s)
	w._lookup.begin_services()
	for i in 4:
		var choice:Dictionary=w.Water.choose(w,w.settlers[i])
		if i==3: check(choice.is_empty(),"Exclusive water claims")
		else: check(choice.tile==w.river_banks[[1,2,0][i]],"Water reservations preserve distance and original order")
	var store:=BuildingData.new()
	store.id=5
	store.kind="storage"
	store.tile=Vector2i(16,6)
	store.inventory_buffers.water=1
	w.stock.water=1
	w.buildings.append(store)
	w._lookup.begin_services()
	var first:=w.settlers[0]
	var source:Dictionary=w.Water.choose(w,first)
	check(source.kind=="storage" and source.tile==Vector2i(15,5),"Storage wins a tie with the bank")
	store.inventory_buffers.water=0
	w._lookup.begin_services()
	w.navigation.set_point_solid(Vector2i(15,5))
	var fallback:Dictionary=w.Water.choose(w,first)
	check(fallback.kind=="river" and fallback.tile==Vector2i(16,5),"New passes see depleted storage and blocked banks")
