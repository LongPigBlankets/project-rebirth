extends RefCounted
## Grid-compatible facade. Flat fixtures keep native grid speed and tie-breaking.
const Elevation=preload("res://scripts/terrain_elevation.gd")
const Streets=preload("res://scripts/street_plan.gd")
const Graph=preload("res://scripts/terrain_graph.gd")
const Native=preload("res://scripts/native_simulation.gd")
var _native:RefCounted
var audit:WeakRef
var _prefetched:Dictionary={}

func _observer() -> RefCounted:
	return audit.get_ref() if audit!=null else null

# Staging is transient. Only get_id_path touches hit counts and FIFO order.
func prefetch(pairs:Array[Vector2i]) -> void:
	_prefetched.clear()
	if _native==null or not _overlay.is_empty(): return
	var packed:=PackedInt32Array()
	var requests:={}
	for pair in pairs:
		if requests.has(pair): continue
		requests[pair]=requests.size()
		packed.append(pair.x)
		packed.append(pair.y)
	stage_routes(packed)

func routing_threshold() -> int:
	return maxi(1,int(ProjectSettings.get_setting("simulation/routing/parallel_threshold",32)))

# Both callers provide distinct pairs in request order.
func stage_routes(packed:PackedInt32Array) -> void:
	if packed.is_empty(): return
	var threshold:=routing_threshold()
	var observer:=_observer()
	var t:=Time.get_ticks_usec() if observer!=null else 0
	var staged:PackedInt32Array=_native.routes(packed,threshold)
	if observer!=null: observer.cross(&"routes",t,packed.size()*4+4,staged.size()*4)
	for index in staged: _prefetched[Vector2i(packed[index*2],packed[index*2+1])]=true

func finish_batch() -> void:
	if _prefetched.is_empty(): return
	var observer:=_observer()
	var t:=Time.get_ticks_usec() if observer!=null else 0
	_native.discard_routes()
	if observer!=null: observer.cross(&"discard_routes",t,0,0)
	_prefetched.clear()

func record_detours(stats:PackedInt64Array) -> void:
	cache_hits+=stats[1]
	detour_hits+=stats[1]
	searches+=stats[2]
	native_searches+=stats[2]
	component_hits+=stats[3]

const Extent=preload("res://scripts/world_extent.gd")
const Outskirts=preload("res://scripts/outskirts.gd")
const Guide=preload("res://scripts/regional_guide.gd")
var _guide:Guide
var expanded:=false
var exterior:Dictionary={}
var apron:Dictionary={}
var exterior_sites:=false
var grid:=AStarGrid2D.new()

func bounds() -> Rect2i:
	return Extent.REGION if expanded else region

# Keep visual river continuations solid without turning them into fresh
# water sources or changing the original connected river catchments.
func reset_exterior() -> void:
	_guide=null
	exterior.clear()
	exterior_sites=false
	if apron.is_empty():
		preload("res://scripts/outer_rivers.gd").channels(apron,true,true)
		var river=preload("res://scripts/river_course.gd")
		for z in range(-80,180):
			if z>=100:
				var span:Vector2i=river.main_span(z)
				for x in range(span.x,span.y+1): apron[Vector2i(x,z)]=true
			if z<50:
				var west:Vector2i=river.west_span(z)
				for x in range(west.x,west.y+1): apron[Vector2i(x,z)]=true
	for tile in apron: _set_solid(tile,true)

func _outside(engine:RefCounted) -> bool:
	var occupied:=PackedInt32Array()
	for tile in exterior:
		if tile not in _overlay: occupied.append_array([tile.x,tile.y])
	var changes:=PackedFloat64Array()
	for tile in heights:
		if not region.has_point(tile): changes.append_array([tile.x,tile.y,heights[tile]])
	var edges:=PackedInt32Array()
	for k in walls:
		if not region.has_point(Vector2i(k.x,k.y)) or not region.has_point(Vector2i(k.z,k.w)):
			edges.append_array([k.x,k.y,k.z,k.w])
	return engine.set_regional_terrain(Extent.samples,occupied,changes,edges) and engine.set_mountain_trails(Extent.trail_data)

func _entrance(tile:Vector2i,toward:Vector2i) -> Vector2i:
	# A worker approaching a wreck must enter from their side of the cut.
	if Extent.trails.has(tile) and Extent.trails[tile].y&Extent.PAVED:
		var road:Dictionary=Extent.passes[Extent.trails[tile].z-Extent.heads.size()]
		var gate:Dictionary=Extent.blockades[road.gate]
		if exterior.has(gate.tiles[0]):
			var delta:=Vector2(tile)*2.+Vector2.ONE-Vector2(gate.centre)
			return ((road.start if delta.dot(gate.direction)<0 else road.goal)-Vector2i.ONE)/2
	return Extent.approach(tile,toward)

func _world_path(a:Vector2i,b:Vector2i,access:int=0) -> Array[Vector2i]:
	var result:Array[Vector2i]=[]
	if not expanded or is_point_solid(a) or is_point_solid(b): return result
	if not Extent.permits(a,access) or not Extent.permits(b,access): return result
	searches+=1
	if Extent.same_climb(a,b): return _fine_route(a,b,access)
	# Guide nodes are 20 m apart. Route to the entrance first so the
	# guide cannot jump across switchbacks or target the wrong mountainside.
	var start:=_entrance(a,b)
	var end:=_entrance(b,a)
	var via:Array[Vector2i]=[]
	if a!=start: via.append(start)
	if start.distance_squared_to(end)>120*120:
		if _guide==null: _guide=Guide.new(exterior)
		via.append_array(_guide.via(self,start,end,access))
	if end!=b: via.append(end)
	if via.is_empty(): return _fine_route(a,b,access)
	via.append(b)
	var previous:=a
	for point in via:
		if point==previous: continue
		var part:=_fine_route(previous,point,access)
		if part.is_empty(): return _fine_route(a,b,access)
		if not result.is_empty(): result.pop_back()
		result.append_array(part)
		previous=point
	return result

func _fine_route(a:Vector2i,b:Vector2i,access:int) -> Array[Vector2i]:
	var result:Array[Vector2i]=[]
	if native_map()==null: return Outskirts.path(self,a,b,access)
	var avoid:=PackedInt32Array()
	for p in _overlay: avoid.append_array([p.x,p.y])
	var pairs:PackedInt32Array=_native.world_path(a,b,avoid,access)
	native_searches+=1
	for i in range(0,pairs.size(),2): result.append(Vector2i(pairs[i],pairs[i+1]))
	return result

## What the ground alone decides: how high each tile lies and which neighbours a person can step to. It is worked out once and shared by every
## settlement and snapshot on the same ground, so a new game, a load or a test does not go over the whole map again.
class Ground extends RefCounted:
	const KEPT:=4
	static var kept:Array=[]
	var region:Rect2i
	var heights:Dictionary
	var levels:=PackedFloat32Array()
	var _steps:=PackedInt32Array()
	static func of(ground:Dictionary,area:Rect2i) -> Ground:
		for i in kept.size():
			var known:Ground=kept[i]
			if known.region!=area or known.heights!=ground: continue
			if i>0: kept.remove_at(i); kept.push_front(known)
			return known
		var fresh:=Ground.new(); fresh.region=area; fresh.heights=ground.duplicate(); fresh.levels.resize(area.get_area())
		var id:=0
		for z in range(area.position.y,area.end.y):
			for x in range(area.position.x,area.end.x): fresh.levels[id]=Elevation.level(ground,Vector2i(x,z)); id+=1
		kept.push_front(fresh)
		if kept.size()>KEPT: kept.pop_back()
		return fresh
	## Pairs of tile ids, in the order the graph has always joined them: ties between equal paths depend on it.
	func steps() -> PackedInt32Array:
		if not _steps.is_empty(): return _steps
		var width:=region.size.x
		for z in range(region.position.y,region.end.y):
			for x in range(region.position.x,region.end.x):
				var tile:=Vector2i(x,z)
				for delta in [Vector2i.RIGHT,Vector2i.DOWN,Vector2i(1,1),Vector2i(-1,1)]:
					var next:Vector2i=tile+delta
					if region.has_point(next) and Elevation.edge_allowed(heights,tile,next):
						_steps.append((z-region.position.y)*width+x-region.position.x); _steps.append((next.y-region.position.y)*width+next.x-region.position.x)
		return _steps
var ground:Ground
## Whether slopes or walls matter here. The path graph itself is only built when a search in script needs it: the compiled core has its own.
var sloped:bool:
	get: return ground!=null
var _graph:Graph
var graph:Graph:
	get:
		if _graph==null and ground!=null: _build_graph()
		return _graph
var heights: Dictionary={}
# Sparse connected regions learned from successful delivery searches.
# All edges are bidirectional. Slope changes cost, never connectivity.
var _links:Dictionary={}
# Only share whole routes with the same start, goal and temporary blockers.
# A reversed route can have a different uphill cost or tie-break.
const ROUTE_LIMIT:=4096
const COMPILE_AFTER:=64
var _paths:Dictionary={}
var _eviction:Array=[]
var _cursor:=0
var _searches:=0
var _shared:Graph
var _overlay:Array=[]
var cache_hits:=0
var detour_hits:=0
var searches:=0
var native_steps:=0
var native_searches:=0
var component_hits:=0
var _components:=PackedInt32Array()

func _invalidate() -> void:
	finish_batch()
	_links.clear()
	_paths.clear()
	_eviction.clear()
	_cursor=0
	_searches=0
	_shared=null
	_native=null
	_components=PackedInt32Array()
var region: Rect2i:
	get: return grid.region
	set(value):
		_invalidate()
		grid.region=value
var cell_size: Vector2:
	get: return grid.cell_size
	set(value):
		_invalidate()
		grid.cell_size=value
var diagonal_mode: int:
	get: return grid.diagonal_mode
	set(value):
		_invalidate()
		grid.diagonal_mode=value
var default_compute_heuristic: int:
	get: return grid.default_compute_heuristic
	set(value):
		_invalidate()
		grid.default_compute_heuristic=value
var default_estimate_heuristic: int:
	get: return grid.default_estimate_heuristic
	set(value):
		_invalidate()
		grid.default_estimate_heuristic=value
var built_region:=Rect2i()
## Hall walls (enclosures.gd): the edges between side-by-side tiles no one may cross,
## keyed by Enclosures.edge_key. Only the graph can block an edge, so walls on a flat map
## build one.
var walls: Dictionary={}
func set_walls(value: Dictionary) -> void:
	_invalidate()
	walls=value.duplicate()
	if ground==null and not walls.is_empty(): configure(heights,true)
	elif ground!=null and walls.is_empty() and heights.is_empty(): ground=null; _graph=null
	if _graph!=null: _graph.walls=_local_walls()
func _local_walls() -> Dictionary:
	var local:={}
	for key in walls:
		var a:=Vector2i(key.x,key.y)
		var b:=Vector2i(key.z,key.w)
		if region.has_point(a) and region.has_point(b):
			var p:=_id(a)
			var q:=_id(b)
			local[Vector2i(mini(p,q),maxi(p,q))]=true
	return local
## Whether a step from one tile to the next crosses a wall (a diagonal step: any wall at
## the corner it passes).
func crosses_wall(a: Vector2i,b: Vector2i) -> bool:
	if walls.is_empty() or a==b: return false
	var d:=b-a
	if absi(d.x)+absi(d.y)==1: return walls.has(_edge(a,b))
	if absi(d.x)==1 and absi(d.y)==1:
		var c1:=Vector2i(b.x,a.y)
		var c2:=Vector2i(a.x,b.y)
		return walls.has(_edge(a,c1)) or walls.has(_edge(c1,b)) or walls.has(_edge(a,c2)) or walls.has(_edge(c2,b))
	return false
static func _edge(a: Vector2i,b: Vector2i) -> Vector4i:
	return Vector4i(a.x,a.y,b.x,b.y) if a.x<b.x or (a.x==b.x and a.y<b.y) else Vector4i(b.x,b.y,a.x,a.y)
func update() -> void:
	_invalidate()
	grid.update()
	if ground!=null and built_region!=region: configure(heights,true)
func configure(value: Dictionary,force: bool=false) -> void:
	if not force and heights==value and built_region==region: return
	_invalidate()
	heights=value.duplicate()
	built_region=region
	_graph=null
	ground=null
	if heights.is_empty() and walls.is_empty(): return
	ground=Ground.of(heights,region)
func _build_graph() -> void:
	_graph=Graph.new()
	_graph.width=region.size.x
	_graph.straight=cell_size.x
	_graph.vertical=cell_size.y
	_graph.diagonal=cell_size.length()
	_graph.neighbor_filter_enabled=true
	_graph.reserve_space(region.get_area())
	_graph.elevations=ground.levels
	for z in range(region.position.y,region.end.y):
		for x in range(region.position.x,region.end.x):
			var tile:=Vector2i(x,z)
			var id:=_id(tile)
			_graph.add_point(id,Vector2(tile)*cell_size)
			if grid.is_point_solid(tile): _graph.set_point_disabled(id)
	var steps:=ground.steps()
	for i in range(0,steps.size(),2): _graph.connect_points(steps[i],steps[i+1])
	_graph.walls=_local_walls()
func _id(tile: Vector2i) -> int: return (tile.y-region.position.y)*region.size.x+tile.x-region.position.x
func is_in_boundsv(tile: Vector2i) -> bool: return bounds().has_point(tile)
func is_point_solid(tile: Vector2i) -> bool:
	if region.has_point(tile): return grid.is_point_solid(tile)
	return not expanded or exterior.has(tile) or not Extent.usable(tile)
func set_point_solid(tile: Vector2i,solid: bool=true) -> void:
	if not _paths.is_empty() or not _links.is_empty() or not _components.is_empty() or _shared!=null or _native!=null: _invalidate()
	_set_solid(tile,solid)

func _set_solid(tile:Vector2i,solid:bool) -> void:
	if not region.has_point(tile):
		if expanded and Extent.REGION.has_point(tile):
			if solid: exterior[tile]=true
			else: exterior.erase(tile)
		return
	grid.set_point_solid(tile,solid)
	if _graph!=null: _graph.set_point_disabled(_id(tile),solid)
func fill_solid_region(rect: Rect2i,solid: bool=true) -> void:
	_invalidate()
	if expanded and not region.encloses(rect):
		exterior_sites=true
		var area:=rect.intersection(Extent.REGION)
		for y in range(area.position.y,area.end.y):
			for x in range(area.position.x,area.end.x):
				var t:=Vector2i(x,y)
				if not region.has_point(t): _set_solid(t,solid)
	var clipped:=rect.intersection(region)
	if not clipped.has_area(): return
	grid.fill_solid_region(clipped,solid)
	if _graph==null: return
	for z in range(clipped.position.y,clipped.end.y):
		for x in range(clipped.position.x,clipped.end.x): _graph.set_point_disabled(_id(Vector2i(x,z)),solid)
func _root(id:int) -> int:
	while _links.has(id):
		var parent:int=_links[id]
		if _links.has(parent): _links[id]=_links[parent]
		id=parent
	return id

func can_reach(a:Vector2i,b:Vector2i) -> bool:
	if is_point_solid(a) or is_point_solid(b): return false
	if not region.has_point(a) or not region.has_point(b): return not _world_path(a,b).is_empty()
	if not _components.is_empty():
		component_hits+=1
		return _components[_id(a)]==_components[_id(b)]
	var root:=_root(_id(a))
	if root==_root(_id(b)): return true
	# Different roots mean unknown. Only a successful full path joins them.
	# Keep actual path requests independent so waypoints and ties never change.
	var cells:=get_id_path(a,b)
	if cells.is_empty():
		if ground!=null and _components.is_empty(): _label_components()
		return false
	for cell in cells:
		var other:=_root(_id(cell))
		if other!=root: _links[other]=root
	return true

# Repeated trips share a static graph and connectivity labels. Keep the
# original edge order, heuristic and directional costs. A reverse tree would
# choose different waypoints on ties. Build only after sustained demand.
func native_map() -> RefCounted:
	if _native!=null or ground==null or not Native.enabled(): return _native
	var solid:=PackedByteArray()
	solid.resize(region.get_area())
	var width:=region.size.x
	for i in solid.size(): solid[i]=int(grid.is_point_solid(region.position+Vector2i(i%width,i/width)))
	# The first request may itself be a detour. Only save permanent solids.
	for tile in _overlay:
		if region.has_point(tile): solid[_id(tile)]=0
	var edges:=PackedInt32Array()
	for edge in _local_walls():
		edges.append(edge.x)
		edges.append(edge.y)
	var streets:=PackedInt32Array()
	for run in Streets.RUNS:
		var rect:=Streets.area(run)
		streets.append_array(PackedInt32Array([rect.position.x,rect.position.y,rect.size.x,rect.size.y,int(run.z>0)]))
	var engine:RefCounted=ClassDB.instantiate(&"RebirthNavigation")
	var observer:=_observer()
	var t:=Time.get_ticks_usec() if observer!=null else 0
	if engine.configure(region,cell_size,solid,ground.levels,edges,streets) and (not expanded or _outside(engine)):
		_native=engine
	if observer!=null: observer.cross(&"terrain",t,24+solid.size()+4*(ground.levels.size()+edges.size()+streets.size()),1)
	return _native

func _compile_routes() -> void:
	var result:=Graph.new()
	result.width=graph.width
	result.straight=graph.straight
	result.vertical=graph.vertical
	result.diagonal=graph.diagonal
	result.elevations=graph.elevations
	result.reserve_space(region.get_area())
	for id in region.get_area():
		if not graph.is_point_disabled(id): result.add_point(id,graph.get_point_position(id))
	for id in region.get_area():
		if graph.is_point_disabled(id): continue
		for next in graph.get_point_connections(id):
			if graph.is_point_disabled(next) or graph._filter_neighbor(id,next): continue
			result.connect_points(id,next,false)
	_shared=result
	if _components.is_empty(): _label_components()

func _label_components() -> void:
	if _native!=null:
		var observer:=_observer()
		var t:=Time.get_ticks_usec() if observer!=null else 0
		_components=_native.components()
		if observer!=null: observer.cross(&"components",t,0,_components.size()*4)
		return
	_components.resize(region.get_area())
	var network:Graph=_shared if _shared!=null else graph
	for id in _components.size():
		if _components[id]!=0 or graph.is_point_disabled(id): continue
		var stack:Array[int]=[id]
		_components[id]=id+1
		while not stack.is_empty():
			var cur:int=stack.pop_back()
			for next in network.get_point_connections(cur):
				if _components[next]!=0: continue
				if _shared==null and (graph.is_point_disabled(next) or graph._filter_neighbor(cur,next)): continue
				_components[next]=id+1
				stack.append(next)

# Apply an overlay only to the editable graph. The canonical list is part
# of the route key and never changes once inserted in the cache.
func detour(a:Vector2i,b:Vector2i,blocked:Array[Vector2i],access:int=0) -> Array[Vector2i]:
	var cells:Array[Vector2i]=[]
	for tile in blocked:
		if is_point_solid(tile): continue
		_set_solid(tile,true)
		cells.append(tile)
	cells.sort()
	_overlay=cells
	var result:=get_id_path(a,b,false,access)
	for tile in cells: _set_solid(tile,false)
	_overlay=[]
	return result

func connected_if_known(a:Vector2i,b:Vector2i) -> bool:
	return _components.is_empty() or not region.has_point(a) or not region.has_point(b) or _components[_id(a)]==_components[_id(b)]

func _remember(key:Variant,cells:Array[Vector2i]) -> void:
	# Evict one entry at a time so a busy change of shift cannot flush
	# all the routes back to workplaces and parked vehicles at once.
	if _eviction.size()==ROUTE_LIMIT:
		_paths.erase(_eviction[_cursor])
		_eviction[_cursor]=key
		_cursor=(_cursor+1)%ROUTE_LIMIT
	else: _eviction.append(key)
	_paths[key]=cells.duplicate()

func _record_route(status:int,stable:bool) -> void:
	match status:
		0:
			searches+=1
			native_searches+=1
			if stable:
				_searches+=1
				if _components.is_empty() and _searches>=COMPILE_AFTER: _label_components()
		1:
			cache_hits+=1
			if not stable: detour_hits+=1
		2: component_hits+=1

# Commands need a packed world path and its exact trip length. Keep tile
# queries for the editor, partial routes and calls with temporary obstacles.
func trip(a:Vector2i,b:Vector2i,at:Vector3,access:int=0) -> Array:
	if ground!=null and region.has_point(a) and region.has_point(b) and _overlay.is_empty() and not is_point_solid(a) and not is_point_solid(b) and native_map()!=null:
		return _native_trip(a,b,at)
	var points:=PackedVector3Array()
	var length:=0.0
	for cell in get_id_path(a,b,false,access):
		var point:=Definitions.tile_center(cell)
		points.append(point)
		length+=at.distance_to(point)
		at=point
	return [0,length,points]

func _native_trip(a:Vector2i,b:Vector2i,at:Vector3) -> Array:
	var observer:=_observer()
	var t:=Time.get_ticks_usec() if observer!=null else 0
	var result:Array=_native.trip(_id(a),_id(b),at,Definitions.TILE_SIZE)
	if observer!=null: observer.cross(&"trip",t,28,12+12*result[2].size())
	_record_route(result[0],true)
	return result

func get_id_path(from:Vector2i,to:Vector2i,allow_partial:bool=false,access:int=0) -> Array[Vector2i]:
	var result:Array[Vector2i]=[]
	if not region.has_point(from) or not region.has_point(to): return _world_path(from,to,access)
	if ground!=null and (is_point_solid(from) or is_point_solid(to)): return result
	var pair:=Vector2i(_id(from),_id(to))
	if not allow_partial and ground!=null and native_map()!=null:
		var stable:=_overlay.is_empty()
		var blocked:=PackedInt32Array()
		for tile in _overlay:
			if region.has_point(tile): blocked.append(_id(tile))
		var observer:=_observer()
		var t:=Time.get_ticks_usec() if observer!=null else 0
		var ids:PackedInt32Array=_native.route(pair.x,pair.y,blocked)
		if observer!=null: observer.cross(&"route" if stable else &"detour",t,8+blocked.size()*4,ids.size()*4)
		_record_route(ids[0],stable)
		for i in range(1,ids.size()):
			result.append(region.position+Vector2i(ids[i]%region.size.x,ids[i]/region.size.x))
		return result
	var key:Variant=pair if _overlay.is_empty() else [pair,_overlay]
	if not allow_partial:
		if _paths.has(key):
			cache_hits+=1
			if not _overlay.is_empty(): detour_hits+=1
			return _paths[key].duplicate()
		if not _components.is_empty() and _components[pair.x]!=_components[pair.y]:
			component_hits+=1
			return result
	searches+=1
	if ground==null:
		result=grid.get_id_path(from,to,allow_partial)
	else:
		var network:Graph=graph
		if _overlay.is_empty() and not allow_partial:
			_searches+=1
			if _shared==null and _searches>=COMPILE_AFTER: _compile_routes()
			if _shared!=null: network=_shared
		for id in network.get_id_path(pair.x,pair.y,allow_partial):
			result.append(region.position+Vector2i(id%region.size.x,id/region.size.x))
	if not allow_partial: _remember(key,result)
	return result
