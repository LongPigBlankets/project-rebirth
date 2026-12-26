extends RefCounted
## Local granite, split along a few tilted planes. Each patch reuses one
## variant per shape, with the same draw count as the original three meshes.
enum {BOULDER, LEDGE, SLAB}
const VARIANTS:=4

static func mesh(shape:int,variant:int) -> ArrayMesh:
	var rng:=RandomNumberGenerator.new()
	rng.seed=71831+shape*7919+variant*193
	var ledge:=shape==LEDGE
	var height:=.51 if shape==SLAB else (.97 if ledge else .83)
	var planes:Array[Plane]=[Plane(Vector3.DOWN,1.55 if ledge else .52),
		Plane(Vector3(rng.randf_range(-.3,.3),1.,rng.randf_range(-.12,.43)).normalized(),height)]
	var count:=6+variant%3
	var phase:=rng.randf()*TAU
	for j in count:
		var a:=phase+TAU*j/count+rng.randf_range(-.18,.18)
		var side:=Vector3(cos(a),0.,sin(a))
		planes.append(Plane((side+Vector3.UP*rng.randf_range(-.08,.19)).normalized(),rng.randf_range(.64,.89)))
		# Separate chipped shoulders from the steeper faces underneath.
		var cut:=(side.rotated(Vector3.UP,.29)+Vector3.UP*rng.randf_range(.65,1.48)).normalized()
		planes.append(Plane(cut,rng.randf_range(.69,.92)*(.76 if shape==SLAB else 1.)))
	var corners:=Geometry3D.compute_convex_mesh_points(planes)
	var distant:=PackedInt32Array()
	var tool:=SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var cursor:=0
	for plane in planes:
		var face:Array[Vector3]=[]
		var centre:=Vector3.ZERO
		for p in corners:
			if absf(plane.distance_to(p))<.0001:
				face.append(p)
				centre+=p
		if face.size()<3: continue
		centre/=face.size()
		var u:=(face[0]-centre).normalized()
		var v:=u.cross(plane.normal)
		face.sort_custom(func(a:Vector3,b:Vector3)->bool:
			return atan2((a-centre).dot(v),(a-centre).dot(u))<atan2((b-centre).dot(v),(b-centre).dot(u)))
		# A narrow worn edge shares normals with its neighbours. The broad
		# inner face keeps the actual fracture plane and catches the light.
		var start:=cursor
		cursor+=1+2*face.size()
		_vertex(tool,centre,plane.normal,0.)
		for p in face:
			var sum:=Vector3.ZERO
			for neighbour in planes:
				if absf(neighbour.distance_to(p))<.0001: sum+=neighbour.normal
			var wear:=rng.randf_range(.14,.29) if ledge else rng.randf_range(.28,.49)
			_vertex(tool,p.lerp(centre,wear),plane.normal,0.)
			_vertex(tool,p,sum.normalized(),1.)
		# Each pair is an inner point and a shared corner. The distant
		# triangles use the original corners alone, keeping the silhouette.
		for j in face.size():
			var a:=start+1+2*j
			var b:=start+1+2*((j+1)%face.size())
			for index in [start,a,b, a,a+1,b+1, a,b+1,b]:
				tool.add_index(index)
			if j>0 and j<face.size()-1:
				distant.append_array(PackedInt32Array([start+2,a+1,b+1]))
	var result:=ArrayMesh.new()
	result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,tool.commit_to_arrays(),[],{.095:distant})
	return result

static func _vertex(tool:SurfaceTool,p:Vector3,n:Vector3,edge:float) -> void:
	tool.set_normal(n)
	tool.set_color(Color(edge,0.,0.))
	tool.add_vertex(p)
