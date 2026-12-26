extends RefCounted
## Route long trips through ridge roads, low saddles and fords before spending
## the fine search budget. A guide is local to the requesting simulation or view.
const Land=preload("res://scripts/world_extent.gd")
const STRIDE:=10 # 20 metres per guide cell
var grid:=AStarGrid2D.new()

# Connected lowland components with every saddle closed. The baked labels
# are shared, but the open connections belong to this navigation revision.
var groups:PackedByteArray=Land.FIELD.get_meta("pass_groups").duplicate()
var connected:=range(256)
var roads:Array[Dictionary]=[]

func _init(exterior:Dictionary) -> void:
	grid.region=Rect2i(Vector2i.ZERO,Land.REGION.size/STRIDE)
	grid.diagonal_mode=AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	grid.default_estimate_heuristic=AStarGrid2D.HEURISTIC_OCTILE
	grid.update()
	var runs:PackedInt32Array=Land.FIELD.get_meta("blocked")
	for i in range(0,runs.size(),3):
		grid.fill_solid_region(Rect2i(runs[i],runs[i+1],runs[i+2],1))

	for site in Land.blockades.values():
		if site.road>=0: continue
		var key:=(Vector2i(site.centre)/2-Land.REGION.position)/STRIDE
		if exterior.has(site.tiles[0]):
			grid.set_point_solid(key)
			continue
		var step:=Vector2i(site.direction)
		var left:=_group(key-step)
		var right:=_group(key+step)
		groups[key.y*grid.region.size.x+key.x]=left
		if left!=right:
			for i in connected.size():
				if connected[i]==right: connected[i]=left
	for road in Land.passes:
		if road.gate!=-1 and exterior.has(Land.blockades[road.gate].tiles[0]): continue
		var u:Vector2i=(road.start-Vector2i.ONE)/2
		var v:Vector2i=(road.goal-Vector2i.ONE)/2
		roads.append({"u":u,"v":v,"a":_group(_nearest(u)),"b":_group(_nearest(v)),"road":road})

func _group(key:Vector2i) -> int:
	if key.x<0: return 0
	return connected[groups[key.y*grid.region.size.x+key.x]]

func _nearest(tile:Vector2i) -> Vector2i:
	var key:=(tile-Land.REGION.position)/STRIDE
	if not grid.is_point_solid(key): return key
	var best:=Vector2i(-1,-1)
	var distance:=INF
	for x in range(-7,8):
		for y in range(-7,8):
			var p:=key+Vector2i(x,y)
			if not grid.region.has_point(p) or grid.is_point_solid(p): continue
			var d:=_tile(p).distance_squared_to(tile)
			if d<distance:
				distance=d
				best=p
	return best

func _tile(key:Vector2i) -> Vector2i:
	return Land.REGION.position+key*STRIDE+Vector2i(5,5)

func _clear(a:Vector2i,b:Vector2i) -> bool:
	var span:=(b-a).abs()
	var n:=maxi(span.x,span.y)
	var prev:=a
	for i in range(1,n+1):
		var p:=Vector2i(Vector2(a).lerp(Vector2(b),float(i)/n).round())
		if grid.is_point_solid(p): return false
		if prev.x!=p.x and prev.y!=p.y:
			if grid.is_point_solid(Vector2i(prev.x,p.y)) or grid.is_point_solid(Vector2i(p.x,prev.y)): return false
		prev=p
	return true

# Only three lowland components on this map. A lorry may need two
# previously cleared roads if the direct link is still blocked.
func _crossings(nav,start:Vector2i,goal:Vector2i,access:int,a:int,b:int,visited:Array,best:Dictionary,cost:float,legs:Array) -> void:
	for link in roads:
		var road:Dictionary=link.road
		if access==Land.Access.HEAVY and road.lanes==1: continue
		if a!=link.a and a!=link.b: continue
		var next:int=link.b if a==link.a else link.a
		if next in visited: continue
		var u:Vector2i=link.u
		var v:Vector2i=link.v
		if a!=link.a or (a==next and start.distance_to(v)+u.distance_to(goal)<start.distance_to(u)+v.distance_to(goal)):
			u=link.v
			v=link.u
		var distance:float=cost+start.distance_to(u)+road.metres*.5
		var estimate:=distance+v.distance_to(goal)
		if estimate>=best.length or nav.is_point_solid(u) or nav.is_point_solid(v): continue
		if next==b:
			best.length=estimate
			best.legs=legs+[u,v]
		elif a!=b and next!=a:
			_crossings(nav,v,goal,access,next,b,visited+[next],best,distance,legs+[u,v])

func via(nav,start:Vector2i,goal:Vector2i,access:int) -> Array[Vector2i]:
	var a:=_group(_nearest(start))
	var b:=_group(_nearest(goal))
	var direct:Array[Vector2i]=[]
	if a==0 or b==0: return direct
	var best:={"length":INF,"legs":[]}
	if a==b:
		direct=_low_route(nav,start,goal)
		if Land.region_id(start)==Land.region_id(goal): return direct
		var last:=start
		best.length=0.
		for point in direct:
			best.length+=last.distance_to(point)
			last=point
		best.length+=last.distance_to(goal)
	_crossings(nav,start,goal,access,a,b,[] if a==b else [a],best,0.,[])
	if best.legs.is_empty(): return direct
	var result:Array[Vector2i]=[]
	var previous:=start
	for i in range(0,best.legs.size(),2):
		var entry:Vector2i=best.legs[i]
		result.append_array(_low_route(nav,previous,entry))
		result.append(entry)
		previous=best.legs[i+1]
		result.append(previous)
	result.append_array(_low_route(nav,previous,goal))
	return result

func _low_route(nav,start:Vector2i,goal:Vector2i) -> Array[Vector2i]:
	var result:Array[Vector2i]=[]
	var a:=_nearest(start)
	var b:=_nearest(goal)
	if a.x<0 or b.x<0: return result
	var path:=grid.get_id_path(a,b)
	var i:=0
	while i<path.size()-1:
		var j:=mini(path.size()-1,i+32)
		while j>i+1 and not _clear(path[i],path[j]): j-=1
		var point:=_tile(path[j])
		# Never select intermediate points inside the detailed settlement or in
		# buildings. The final tile-level searches retain authority over every step.
		if j<path.size()-1 and not Land.CORE.has_point(point) and not Land.trails.has(point) and not nav.is_point_solid(point):
			result.append(point)
		i=j
	return result
