extends RefCounted
const BridgeLayout = preload("res://scripts/bridge_layout.gd")
## Small, swept steps and deterministic side-stepping prevent tunnelling at the top speed.
const SEPARATION := 1.0 # Covers the cuboid settlers' shoulders and hands.
const LOOKAHEAD_SECONDS:=2.0 # Same horizon as the largest swept movement step.
const SAFETY_MARGIN:=0.25

static func detection_radius(speed:float,other_speed:float) -> float:
	return maxf(1.5,SEPARATION+SAFETY_MARGIN+(speed+other_speed)*LOOKAHEAD_SECONDS)

static func nearby(world,point:Vector3,radius:float) -> Array[SettlerData]:
	if world.movement_index_active: return world.movement_index.nearby(point,radius)
	# External queries must not use the transient index after a teleport/need tick.
	var result:Array[SettlerData]=[]
	for s in world.movement_people():
		if s.inside_building<0 and point.distance_squared_to(s.position)<=radius*radius: result.append(s)
	return result

# Each vehicle reserves a full lane, each pedestrian half. Only check
# admission at the boundary so a full deck never blocks people leaving.
static func can_enter(world, person: SettlerData, point: Vector3) -> bool:
	if world.bridge_tiles.is_empty(): return true
	var dest := Definitions.world_tile(point)
	var start := Definitions.world_tile(person.position)
	if start == dest: return true
	var b = world.bridge_tiles.get(dest)
	if b == null or b == world.bridge_tiles.get(start): return true
	var free := int(BridgeLayout.spec(b.kind).pedestrian_capacity) - (2 if person.driving and not person.pushing else 1)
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

static func clear_position(world, person: SettlerData, point: Vector3) -> bool:
	if not world.walkable(Definitions.world_tile(point)): return false
	if not can_enter(world,person,point): return false
	for other in nearby(world,point,SEPARATION):
		if other != person and other.inside_building<0 and point.distance_squared_to(other.position)<SEPARATION*SEPARATION: return false
	return true

static func clear_segment(world, start: Vector3, finish: Vector3) -> bool:
	var samples := maxi(1,ceili(start.distance_to(finish)/0.2))
	var previous:=Definitions.world_tile(start)
	for index in range(samples+1):
		var tile:=Definitions.world_tile(start.lerp(finish,float(index)/samples))
		if not world.walkable(tile) or not world.terrain_edge_allowed(previous,tile): return false
		previous=tile
	return true

static func uphill(world,start: Vector3,finish: Vector3) -> bool:
	var probe: Vector3=start+(finish-start).limit_length(0.05)
	var deck = world.bridge_tiles.get(Definitions.world_tile(start))
	if deck != null:
		return BridgeLayout.height_at(deck,probe) > BridgeLayout.height_at(deck,start)+0.000001
	if world.terrain_heights.is_empty(): return false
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
	for other in nearby(world,s.position,SEPARATION+SAFETY_MARGIN+s.walking_speed()*120.0):
		if other==s or other.inside_building>=0 or (not other.path.is_empty() and not other.eating): continue
		var tile := Definitions.world_tile(other.position)
		if tile!=start and tile!=finish and world.walkable(tile):
			world.navigation.set_point_solid(tile,true)
			blocked.append(tile)
	if blocked.is_empty(): return false
	var cells: Array[Vector2i] = world.navigation.get_id_path(start,finish)
	for tile in blocked: world.navigation.set_point_solid(tile,false)
	if cells.size()<2: return false
	var route := PackedVector3Array()
	if not clear_segment(world,s.position,Definitions.tile_center(cells[1])): route.append(Definitions.tile_center(start))
	for i in range(1,cells.size()): route.append(Definitions.tile_center(cells[i]))
	if s.driving and not s.pushing:
		BridgeLayout.align_vehicles(world.bridge_tiles, route, s.position)
		world.Frontier.District.Streets.align_vehicles(route,world)
	if route==s.path: return false
	s.path=route
	return true

static func advance(world, delta: float) -> void:
	var people: Array[SettlerData]=world.movement_people()
	for s in people: s.uphill_seconds=0
	world.movement_index.rebuild(people)
	world.movement_index_active=true
	# Repair overlaps in legacy saves or externally edited/debug person positions.
	for s in people:
		if s.inside_building>=0: continue
		var overlaps := false
		for other in nearby(world,s.position,SEPARATION):
			if other!=s and other.inside_building<0 and s.position.distance_squared_to(other.position)<pow(SEPARATION-0.001,2): overlaps=true
		if not overlaps: continue
		var repaired := false
		for ring in range(1,8):
			for index in range(16):
				var angle := index*TAU/16.0
				var point: Vector3 = s.position+Vector3(cos(angle),0,sin(angle))*float(ring)*(SEPARATION+0.02)
				if clear_position(world,s,point) and clear_segment(world,s.position,point):
					var previous:Vector3=s.position
					s.position=point
					world.movement_index.moved(s,previous)
					repaired=true
					break
			if repaired: break
	var active := false
	for person in people:
		if not person.path.is_empty() and not person.eating: active=true
	if not active:
		world.movement_index_active=false
		return
	var remaining := delta
	while remaining>0.000001:
		var step := minf(2.0,remaining)
		# End a shared substep exactly at the next waypoint, preserving speed across
		# many short grid segments instead of discarding their remaining time budget.
		for person in people:
			while not person.path.is_empty() and person.position.distance_to(person.path[0])<0.00001:
				person.path.remove_at(0)
			if not person.path.is_empty() and not person.eating:
				step=minf(step,maxf(0.00001,person.position.distance_to(person.path[0])/travel_speed(world,person,person.path[0])))
		for s in people:
			if s.path.is_empty() or s.eating: continue
			s.avoidance_retry=maxf(0,s.avoidance_retry-step)
			var goal: Vector3 = s.path[0]
			var distance: float = s.position.distance_to(goal)
			if distance<0.00001:
				s.path.remove_at(0)
				continue
			var budget: float = minf(travel_speed(world,s,goal)*step,distance)
			if s.driving: budget=world.Carts.driving_budget(world,s,budget)
			if budget<=0: continue
			var direction: Vector3 = (goal-s.position).normalized()
			var next: Vector3 = s.position+direction*budget
			var neighbours:=nearby(world,s.position,detection_radius(s.walking_speed(),world.movement_index.max_speed))
			var shuffled:=false
			if not can_enter(world,s,next): continue
			if not clear_move(world,s,next,neighbours):
				if s.avoidance_retry<=0:
					s.avoidance_retry=20.0
					if route_around_people(world,s): continue
				# Shared intermediate tile centres are guidance, not destinations.
				# Bypass a crowded waypoint only when the next segment stays on land.
				if s.path.size()>1 and distance<1.1 and clear_segment(world,s.position,s.path[1]):
					s.path.remove_at(0)
					continue
				# An occupied shared entrance is reached from its edge, not its centre.
				if s.path.size()==1 and distance<1.1:
					s.path.clear()
					continue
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
				if not moved: continue
			# Guard cell boundaries on diagonal side steps too.
			if not world.walkable(Definitions.world_tile(Vector3(next.x,0,s.position.z))) or not world.walkable(Definitions.world_tile(Vector3(s.position.x,0,next.z))): continue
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
		remaining -= step
	world.movement_index_active=false

static func clear_move(world,s:SettlerData,point:Vector3,neighbours:Array[SettlerData]) -> bool:
	if not world.walkable(Definitions.world_tile(point)): return false
	if not world.terrain_edge_allowed(Definitions.world_tile(s.position),Definitions.world_tile(point)): return false
	for other in neighbours:
		if other==s: continue
		if s.position.distance_to(other.position)>detection_radius(s.walking_speed(),other.walking_speed()): continue
		# Check the whole imminent segment, not just its end, including fast carts.
		var closest:=Geometry3D.get_closest_point_to_segment(other.position,s.position,point)
		if closest.distance_squared_to(other.position)<SEPARATION*SEPARATION: return false
	return true
