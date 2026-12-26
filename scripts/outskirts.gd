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

const Extent=preload("res://scripts/world_extent.gd")

static func _open(nav,tile:Vector2i,access:int,climb:int) -> bool:
	if climb>=0 and (not Extent.trails.has(tile) or Extent.trails[tile].z!=climb): return false
	return Extent.permits(tile,access) and not nav.is_point_solid(tile)

static func path(nav,from:Vector2i,to:Vector2i,access:int=0) -> Array[Vector2i]:
	var reverse:bool=nav.region.has_point(to)
	var a:=to if reverse else from
	var b:=from if reverse else to
	var result:Array[Vector2i]=[]
	var climb:=Extent.trails[a].z if Extent.same_climb(a,b) else -1
	if not _open(nav,a,access,climb) or not _open(nav,b,access,climb): return result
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
				if access!=Extent.Access.FOOT and Extent.trails.has(v):
					var flags:=Extent.trails[v].y
					if flags&(Extent.PAVED|Extent.BAY):
						# Prefer the lane centre in the direction of travel, allowing detours.
						var dot:=x*(((flags>>6)&3)-1)+z*(((flags>>8)&3)-1)
						var wrong_way:=dot>0 if reverse else dot<0
						g+=((flags>>10)&31)+(14 if wrong_way else 0)
				if cost.get(v,2147483647)<=g or not _open(nav,v,access,climb): continue
				if diagonal and (not _open(nav,Vector2i(p.x,v.y),access,climb) or not _open(nav,Vector2i(v.x,p.y),access,climb)): continue
				if nav.crosses_wall(p,v) or not Elevation.edge_allowed(nav.heights,p,v): continue
				var delta:=(b-v).abs()
				var h:=12*maxi(delta.x,delta.y)+5*mini(delta.x,delta.y)
				parent[v]=p
				cost[v]=g
				push(q,Vector4i(g+h,g,v.x,v.y))
	return result
