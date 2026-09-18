extends RefCounted
## Small, swept steps and deterministic side-stepping prevent tunnelling at 10x.
const SEPARATION := 1.0 # Covers the cuboid settlers' shoulders and hands.

static func clear_position(world, person: SettlerData, point: Vector3) -> bool:
	if not world.walkable(Definitions.world_tile(point)): return false
	for other in world.settlers:
		if other != person and other.inside_building<0 and point.distance_squared_to(other.position)<SEPARATION*SEPARATION: return false
	return true

static func clear_segment(world, start: Vector3, finish: Vector3) -> bool:
	var samples := maxi(1,ceili(start.distance_to(finish)/0.2))
	for index in range(samples+1):
		if not world.walkable(Definitions.world_tile(start.lerp(finish,float(index)/samples))): return false
	return true

static func route_around_people(world, s: SettlerData) -> bool:
	if s.path.is_empty(): return false
	var start := Definitions.world_tile(s.position)
	var finish := Definitions.world_tile(s.path[-1])
	var blocked: Array[Vector2i] = []
	for other in world.settlers:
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
	if route==s.path: return false
	s.path=route
	return true

static func advance(world, delta: float) -> void:
	# Repair overlaps in legacy saves or externally edited/debug person positions.
	for s in world.settlers:
		if s.inside_building>=0: continue
		var overlaps := false
		for other in world.settlers:
			if other!=s and other.inside_building<0 and s.position.distance_squared_to(other.position)<pow(SEPARATION-0.001,2): overlaps=true
		if not overlaps: continue
		var repaired := false
		for ring in range(1,8):
			for index in range(16):
				var angle := index*TAU/16.0
				var point: Vector3 = s.position+Vector3(cos(angle),0,sin(angle))*float(ring)*(SEPARATION+0.02)
				if clear_position(world,s,point):
					s.position=point
					repaired=true
					break
			if repaired: break
	var active := false
	for person in world.settlers:
		if not person.path.is_empty() and not person.eating: active=true
	if not active: return
	var remaining := delta
	while remaining>0.000001:
		var step := minf(2.0,remaining)
		# End a shared substep exactly at the next waypoint, preserving speed across
		# many short grid segments instead of discarding their remaining time budget.
		for person in world.settlers:
			while not person.path.is_empty() and person.position.distance_to(person.path[0])<0.00001:
				person.path.remove_at(0)
			if not person.path.is_empty() and not person.eating:
				step=minf(step,maxf(0.00001,person.position.distance_to(person.path[0])/person.walking_speed()))
		for s in world.settlers:
			if s.path.is_empty() or s.eating: continue
			s.avoidance_retry=maxf(0,s.avoidance_retry-step)
			var goal: Vector3 = s.path[0]
			var distance: float = s.position.distance_to(goal)
			if distance<0.00001:
				s.path.remove_at(0)
				continue
			var budget: float = minf(s.walking_speed()*step,distance)
			var direction: Vector3 = (goal-s.position).normalized()
			var next: Vector3 = s.position+direction*budget
			if not clear_position(world,s,next):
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
				for other in world.settlers:
					if other==s or other.inside_building>=0: continue
					var away: Vector3 = s.position-other.position
					var gap: float = away.length()
					if gap>0.001 and gap<1.5: repulsion+=away/gap*(1.5-gap)*2.0
				for heading in [direction*0.15+side, direction*0.15-side, direction*0.35+repulsion, -direction*0.6+side, -direction*0.6-side]:
					if heading.length_squared()<0.001: continue
					var trial: Vector3 = s.position+heading.normalized()*budget
					if clear_position(world,s,trial):
						next = trial
						moved = true
						break
				if not moved: continue
			# Guard cell boundaries on diagonal side steps too.
			if not world.walkable(Definitions.world_tile(Vector3(next.x,0,s.position.z))) or not world.walkable(Definitions.world_tile(Vector3(s.position.x,0,next.z))): continue
			s.animation_distance += s.position.distance_to(next)
			s.position = next
			if s.position.distance_to(goal)<0.00001: s.path.remove_at(0)
		remaining -= step
