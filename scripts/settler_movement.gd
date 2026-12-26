extends RefCounted
const NativeMovement=preload("res://scripts/native_movement.gd")
const BridgeLayout = preload("res://scripts/bridge_layout.gd")
## Small, swept steps and deterministic side-stepping prevent tunnelling at the top speed.
const SEPARATION := 1.0 # Covers the cuboid settlers' shoulders and hands.
const LOOKAHEAD_SECONDS:=2.0 # Same horizon as the largest swept movement step.
const SAFETY_MARGIN:=0.25

static func detection_radius(speed:float,other_speed:float) -> float:
	return maxf(1.5,SEPARATION+SAFETY_MARGIN+(speed+other_speed)*LOOKAHEAD_SECONDS)

static func nearby(world,point:Vector3,radius:float,mover:SettlerData=null) -> Array[SettlerData]:
	# Outdoor people (including barrow users) only need to query vehicles.
	# External queries must also see any teleports or newly parked vehicles.
	if not world.movement_index_active:
		world.movement_index.rebuild(world.movement_people(),world)
	return world.movement_index.nearby(point,radius,mover!=null and not mover.motor_vehicle())

# Each vehicle reserves a full lane, each pedestrian half. Only check
# admission at the boundary so a full deck never blocks people leaving.
static func can_enter(world, person: SettlerData, point: Vector3) -> bool:
	var motor:=person.motor_vehicle()
	if not motor and world.bridge_tiles.is_empty(): return true
	var dest := Definitions.world_tile(point)
	var start := Definitions.world_tile(person.position)
	if start == dest: return true
	if motor:
		var section:=Definitions.Extent.single_track(dest)
		if section!=0 and section!=Definitions.Extent.single_track(start):
			if not world.movement_index_active:
				world.movement_index.rebuild(world.movement_people(),world)
			if world.movement_index.single_track_loads.get(section,0)>0: return false
	if world.bridge_tiles.is_empty(): return true
	var b = world.bridge_tiles.get(dest)
	if b == null or b == world.bridge_tiles.get(start): return true
	var free := int(BridgeLayout.spec(b.kind).pedestrian_capacity) - (2 if person.driving and not person.pushing else 1)
	if world.movement_index_active: return world.movement_index.loads.get(b,0)<=free
	var driven := {}
	for other in world.movement_people():
		if other.driving: driven[other.cart_id] = true
		if other == person or other.inside_building >= 0: continue
		if world.bridge_tiles.get(Definitions.world_tile(other.position)) == b:
			free -= 2 if other.driving and not other.pushing else 1
	for cart in world.frontier.carts:
		if not driven.has(int(cart.id)) and world.bridge_tiles.get(Definitions.world_tile(world.Carts.position(cart))) == b:
			free -= 1 if world.Carts.hand_pushed(cart) else 2
	return free >= 0

static func access(world,s:SettlerData) -> int:
	return world.Carts.access(world.get_cart(s.cart_id)) if s.motor_vehicle() else Definitions.Extent.Access.FOOT

static func clear_position(world, person: SettlerData, point: Vector3, separate_spawn:bool=false) -> bool:
	if not world.walkable(Definitions.world_tile(point)): return false
	if person.motor_vehicle() and not Definitions.Extent.permits(Definitions.world_tile(point),access(world,person)): return false
	if not can_enter(world,person,point): return false
	if not separate_spawn and not person.motor_vehicle() and world._core!=null and world._core.exit_grid:
		return world._core.clear_exit(point)
	for other in nearby(world,point,SEPARATION,null if separate_spawn else person):
		if other != person and other.inside_building<0 and point.distance_squared_to(other.position)<SEPARATION*SEPARATION: return false
	return true

static func clear_segment(world, start: Vector3, finish: Vector3,mode:int=0) -> bool:
	var samples := maxi(1,ceili(start.distance_to(finish)/0.2))
	var previous:=Definitions.world_tile(start)
	for index in range(samples+1):
		var tile:=Definitions.world_tile(start.lerp(finish,float(index)/samples))
		if not world.walkable(tile) or not Definitions.Extent.permits(tile,mode) or not world.terrain_edge_allowed(previous,tile): return false
		previous=tile
	return true

static func uphill(world,start: Vector3,finish: Vector3) -> bool:
	var probe: Vector3=start+(finish-start).limit_length(0.05)
	var deck = world.bridge_tiles.get(Definitions.world_tile(start))
	if deck != null:
		return BridgeLayout.height_at(deck,probe) > BridgeLayout.height_at(deck,start)+0.000001
	if world.terrain_heights.is_empty() and not world.navigation.expanded: return false
	return world.Elevation.height_at(world.terrain_heights,probe)>world.Elevation.height_at(world.terrain_heights,start)+0.000001

static func travel_speed(world,s: SettlerData,goal: Vector3) -> float:
	return s.walking_speed()*(0.5 if uphill(world,s.position,goal) else 1.0)

static func route_around_people(world, s: SettlerData) -> bool:
	if s.path.is_empty(): return false
	var start := Definitions.world_tile(s.position)
	var finish := Definitions.world_tile(s.path[-1])
	var blocked: Array[Vector2i] = []
	# Route planning sees two decision-minutes ahead; exact collision tests below
	# use the much shorter swept-step horizon.
	for other in nearby(world,s.position,SEPARATION+SAFETY_MARGIN+s.walking_speed()*120.0,s):
		if other==s or other.inside_building>=0 or (not other.path.is_empty() and not other.eating): continue
		var tile := Definitions.world_tile(other.position)
		if tile!=start and tile!=finish and world.walkable(tile):
			if tile not in blocked: blocked.append(tile)
	if blocked.is_empty(): return false
	var route:=detour_path(s.position,s.path[-1],access(world,s),blocked,world)
	if route.is_empty() or route==s.path: return false
	s.path=route
	return true

# Reference loop for flat grids and steps requiring live vehicle inventory.
static func detour_path(position:Vector3,goal:Vector3,mode:int,blocked:Array[Vector2i],world) -> PackedVector3Array:
	var start:=Definitions.world_tile(position)
	var finish:=Definitions.world_tile(goal)
	var cells:Array[Vector2i]=world.navigation.detour(start,finish,blocked,mode)
	var route:=PackedVector3Array()
	if cells.size()<2: return route
	if not clear_segment(world,position,Definitions.tile_center(cells[1]),mode): route.append(Definitions.tile_center(start))
	for i in range(1,cells.size()): route.append(Definitions.tile_center(cells[i]))
	if mode!=Definitions.Extent.Access.FOOT:
		BridgeLayout.align_vehicles(world.bridge_tiles,route,position)
		world.Frontier.District.Streets.align_vehicles(route,world)
	return route

# A foot traveller on flat open ground can traverse whole waypoints in one
# minute when even the fastest approaching vehicle cannot reach the segment.
# Check the complete prefix first. Near bridges, slopes or traffic keep the
# ordered swept loop, including its lane and fuel checks.
static func _open_walk(world,s:SettlerData,delta:float) -> bool:
	if s.driving or s.inside_building>=0 or s.combat.engaged: return false
	var speed:=s.walking_speed()
	var radius:float=SEPARATION+(speed+world.movement_index.max_speed)*delta
	for motor in world.movement_index.nearby(s.position,radius,true):
		if not motor.path.is_empty() or s.position.distance_to(motor.position)<=SEPARATION+speed*delta: return false
	var budget:=speed*delta
	var length:=0.0
	var at:=s.position
	for goal in s.path:
		var a:=Definitions.world_tile(at)
		var b:=Definitions.world_tile(goal)
		if world.bridge_tiles.has(a) or world.bridge_tiles.has(b): return false
		if not world.walkable(b) or not world.terrain_edge_allowed(a,b): return false
		if not world.walkable(Vector2i(a.x,b.y)) or not world.walkable(Vector2i(b.x,a.y)): return false
		if goal!=Definitions.tile_center(b) or at.distance_to(goal)>2.83: return false
		# Outside the valley heights come from the packed terrain, even when
		# the sparse edit dictionary is empty. Match native open_walk.
		if world.navigation.expanded and (not world.navigation.region.has_point(a) or not world.navigation.region.has_point(b)): return false
		# Any nonzero interpolation sample falls back to precise slope timing.
		for y in range(mini(a.y,b.y)-1,maxi(a.y,b.y)+2):
			for x in range(mini(a.x,b.x)-1,maxi(a.x,b.x)+2):
				if world.terrain_heights.has(Vector2i(x,y)): return false
		length+=at.distance_to(goal)
		if length>=budget: break
		at=goal
	var start:=s.position
	while not s.path.is_empty() and budget>0.000001:
		var distance:=s.position.distance_to(s.path[0])
		var before:=s.position
		s.position=s.position.move_toward(s.path[0],budget)
		var travelled:=before.distance_to(s.position)
		s.animation_distance+=travelled
		if travelled>0: world.tread(s,before,s.position)
		if distance<=budget+0.00001: s.path.remove_at(0)
		budget-=distance
	s.avoidance_retry=maxf(0,s.avoidance_retry-minf(delta,length/speed))
	world.movement_index.moved(s,start)
	return true

static func advance(world:WorldState, delta: float, now:float=-1.0) -> void:
	var people:Array[SettlerData]=world.settlers if world.combat.enemies.is_empty() else world.movement_people()
	if now<0:
		for s in people: s.uphill_seconds=0
	if NativeMovement.advance(world,people,delta,now): return
	if now>=0:
		for s in people: s.uphill_seconds=0
	# Unsupported steps still use the complete ordered script solver.
	world.movement_index.rebuild(people,world)
	world.movement_index_active=true
	if world._profile!=null: world._profile.mark(&"movement_overlap")
	# Repair overlaps in legacy saves or externally edited/debug person positions.
	for s in people:
		if s.inside_building>=0 or not world.movement_index.order.has(s): continue
		var overlaps := false
		for other in nearby(world,s.position,SEPARATION,s):
			if other!=s and other.inside_building<0 and s.position.distance_squared_to(other.position)<pow(SEPARATION-0.001,2): overlaps=true
		if not overlaps: continue
		var repaired := false
		for ring in range(1,8):
			for index in range(16):
				var angle := index*TAU/16.0
				var point: Vector3 = s.position+Vector3(cos(angle),0,sin(angle))*float(ring)*(SEPARATION+0.02)
				if clear_position(world,s,point) and clear_segment(world,s.position,point,access(world,s)):
					var previous:Vector3=s.position
					s.position=point
					world.movement_index.moved(s,previous)
					repaired=true
					break
			if repaired: break
	if world._core!=null:
		world._core.view_epoch+=1
		world._core.pose_offsets.clear()
		world._core.pose_rows=PackedFloat64Array()
	if world._profile!=null: world._profile.mark(&"movement_open")
	# Retain stationary people in the collision index, skip their travel loop.
	var active:Array[SettlerData]=[]
	for person in people:
		if person.path.is_empty() or person.eating: continue
		if not _open_walk(world,person,delta): active.append(person)
	if active.is_empty():
		world.movement_index_active=false
		return
	if world._profile!=null: world._profile.mark(&"movement_swept")
	var remaining := delta
	while remaining>0.000001:
		var slice:=minf(2.0,remaining)
		for s in active:
			var left:=slice
			while left>0.000001 and not s.path.is_empty():
				var distance:float=s.position.distance_to(s.path[0])
				if distance<0.00001:
					s.path.remove_at(0)
					continue
				var speed:=travel_speed(world,s,s.path[0])
				var step:=minf(left,distance/speed)
				left-=step
				var old:=s.position
				var count:=s.path.size()
				_travel(world,s,step,speed)
				# No fuel, blocked deck or an unrepresentable sub-pixel step.
				if s.position==old and s.path.size()==count: break
		remaining-=slice
	world.movement_index_active=false

static func _travel(world,s:SettlerData,step:float,speed:float) -> void:
	s.avoidance_retry=maxf(0,s.avoidance_retry-step)
	var goal: Vector3 = s.path[0]
	var distance: float = s.position.distance_to(goal)
	if distance<0.00001:
		s.path.remove_at(0)
		return
	var budget: float = minf(speed*step,distance)
	if s.driving: budget=world.Carts.driving_budget(world,s,budget)
	if budget<=0: return
	var direction: Vector3 = (goal-s.position).normalized()
	var next: Vector3 = goal if budget>=distance-0.000001 else s.position+direction*budget
	var neighbours:=nearby(world,s.position,detection_radius(s.walking_speed(),world.movement_index.max_speed),s)
	var shuffled:=false
	if not can_enter(world,s,next): return
	if not clear_move(world,s,next,neighbours):
		# A vehicle being boarded occupies its own arrival point. Do not
		# search for detours to the very obstacle we are trying to reach.
		if s.path.size()==1 and distance<1.1:
			s.path.clear()
			return
		if s.avoidance_retry<=0:
			s.avoidance_retry=20.0
			if route_around_people(world,s): return
		# Shared intermediate tile centres are guidance, not destinations.
		# Bypass a crowded waypoint only when the next segment stays on land.
		if s.path.size()>1 and distance<1.1 and clear_segment(world,s.position,s.path[1],access(world,s)):
			s.path.remove_at(0)
			return
		var side := Vector3(-direction.z,0,direction.x)
		var moved := false
		var repulsion := Vector3.ZERO
		for other in neighbours:
			if other==s or other.inside_building>=0: continue
			var away: Vector3 = s.position-other.position
			var gap: float = away.length()
			if gap>0.001 and gap<1.5: repulsion+=away/gap*(1.5-gap)*2.0
		for heading in [direction*0.15+side, direction*0.15-side, direction*0.35+repulsion, -direction*0.6+side, -direction*0.6-side]:
			if heading.length_squared()<0.001: continue
			var trial_budget: float=minf(travel_speed(world,s,s.position+heading)*step,distance)
			if s.driving: trial_budget=minf(trial_budget,budget)
			var trial: Vector3 = s.position+heading.normalized()*trial_budget
			if can_enter(world,s,trial) and clear_move(world,s,trial,neighbours):
				next = trial
				moved = true
				shuffled = true
				break
		if not moved: return
	# Guard cell boundaries on diagonal side steps too.
	if not world.walkable(Definitions.world_tile(Vector3(next.x,0,s.position.z))) or not world.walkable(Definitions.world_tile(Vector3(s.position.x,0,next.z))): return
	var travelled: float=s.position.distance_to(next)
	if uphill(world,s.position,next): s.uphill_seconds+=minf(step,travelled/(s.walking_speed()*0.5))
	s.animation_distance += travelled
	var previous:Vector3=s.position
	s.position = next
	world.movement_index.moved(s,previous)
	# Side-steps around others in a crowd do not wear the ground.
	if not shuffled: world.tread(s,previous,next)
	if s.driving: world.Carts.record_travel(world,s,travelled)
	if s.position.distance_to(goal)<0.00001: s.path.remove_at(0)


static func clear_move(world,s:SettlerData,point:Vector3,neighbours:Array[SettlerData]) -> bool:
	if not world.walkable(Definitions.world_tile(point)): return false
	if s.motor_vehicle() and not Definitions.Extent.permits(Definitions.world_tile(point),access(world,s)): return false
	if not world.terrain_edge_allowed(Definitions.world_tile(s.position),Definitions.world_tile(point)): return false
	for other in neighbours:
		# Callers can also supply an unfiltered neighbour list.
		if other==s or other.inside_building>=0 or not (s.motor_vehicle() or other.motor_vehicle()): continue
		if not world.movement_index_active and world.stationed_at_work(other): continue
		if s.position.distance_to(other.position)>detection_radius(s.walking_speed(),other.walking_speed()): continue
		# Check the whole imminent segment, not just its end, including fast carts.
		var closest:=Geometry3D.get_closest_point_to_segment(other.position,s.position,point)
		if closest.distance_squared_to(other.position)<SEPARATION*SEPARATION: return false
	return true
