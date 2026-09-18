extends RefCounted
## Broad phase in metres. Stable settler order keeps avoidance deterministic.
const CELL_SIZE:=4.0
var buckets:Dictionary={}
var order:Dictionary={}
var max_speed:=0.0
var candidate_checks:=0
func cell(point:Vector3) -> Vector2i:
	return Vector2i(floori(point.x/CELL_SIZE),floori(point.z/CELL_SIZE))
func rebuild(people:Array[SettlerData]) -> void:
	buckets.clear()
	order.clear()
	max_speed=0
	candidate_checks=0
	for i in range(people.size()):
		var s:=people[i]
		order[s]=i
		if s.inside_building>=0: continue
		max_speed=maxf(max_speed,s.walking_speed())
		var key:=cell(s.position)
		if not buckets.has(key): buckets[key]=[]
		buckets[key].append(s)
func moved(s:SettlerData,previous:Vector3) -> void:
	var old:=cell(previous)
	var next:=cell(s.position)
	if old==next: return
	if buckets.has(old): buckets[old].erase(s)
	if not buckets.has(next): buckets[next]=[]
	buckets[next].append(s)
func nearby(point:Vector3,radius:float) -> Array[SettlerData]:
	var result:Array[SettlerData]=[]
	var start:=cell(point-Vector3(radius,0,radius))
	var finish:=cell(point+Vector3(radius,0,radius))
	for z in range(start.y,finish.y+1):
		for x in range(start.x,finish.x+1):
			for s in buckets.get(Vector2i(x,z),[]):
				candidate_checks+=1
				if point.distance_squared_to(s.position)<=radius*radius: result.append(s)
	result.sort_custom(func(a,b): return order[a]<order[b])
	return result
