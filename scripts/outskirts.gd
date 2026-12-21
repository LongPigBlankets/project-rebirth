extends RefCounted
## Sparse fallback for a route that crosses the edge of the dense valley graph.
## Same integer priorities and coordinate tie-break as native/src/outskirts.rs.
const Elevation=preload("res://scripts/terrain_elevation.gd")

static func less(a:Vector4i,b:Vector4i) -> bool:
	if a.x!=b.x: return a.x<b.x
	if a.y!=b.y: return a.y<b.y
	return a.z<b.z or (a.z==b.z and a.w<b.w)

static func push(q:Array[Vector4i],node:Vector4i) -> void:
	var i:=q.size()
	q.append(node)
	while i>0:
		var parent:=(i-1)/2
		if not less(node,q[parent]): break
		q[i]=q[parent]
		i=parent
	q[i]=node

static func pop(q:Array[Vector4i]) -> Vector4i:
	var item:=q[0]
	var last:Vector4i=q.pop_back()
	if not q.is_empty():
		var i:=0
		while 2*i+1<q.size():
			var k:=2*i+1
			if k+1<q.size() and less(q[k+1],q[k]): k+=1
			if not less(q[k],last): break
			q[i]=q[k]
			i=k
		q[i]=last
	return item

static func path(nav,from:Vector2i,to:Vector2i) -> Array[Vector2i]:
	var reverse:bool=nav.region.has_point(to)
	var a:=to if reverse else from
	var b:=from if reverse else to
	var result:Array[Vector2i]=[]
	var parent:={a:a}
	var cost:={a:0}
	var q:Array[Vector4i]=[Vector4i(0,0,a.x,a.y)]
	while not q.is_empty() and parent.size()<=180000:
		var item:=pop(q)
		var p:=Vector2i(item.z,item.w)
		if p==b:
			while p!=a:
				result.append(p)
				p=parent[p]
			result.append(a)
			if not reverse: result.reverse()
			return result
		if cost[p]!=item.y: continue
		for x in range(-1,2):
			for z in range(-1,2):
				var v:=p+Vector2i(x,z)
				var diagonal:=x!=0 and z!=0
				var g:=item.y+(14 if diagonal else 10)
				if cost.get(v,2147483647)<=g or nav.is_point_solid(v): continue
				if diagonal and (nav.is_point_solid(Vector2i(p.x,v.y)) or nav.is_point_solid(Vector2i(v.x,p.y))): continue
				if nav.crosses_wall(p,v) or not Elevation.edge_allowed(nav.heights,p,v): continue
				var delta:=(b-v).abs()
				var h:=12*maxi(delta.x,delta.y)+5*mini(delta.x,delta.y)
				parent[v]=p
				cost[v]=g
				push(q,Vector4i(g+h,g,v.x,v.y))
	return result
