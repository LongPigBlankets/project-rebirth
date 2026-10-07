extends RefCounted
## The valley's stones, grown by rule from a subdivided icosahedron: water-worn boulders,
## blocky granite, flat slabs and fractured field stones. Each shape comes in variants
## (seeded) at three levels of detail for detail_batch.gd (near, medium, far). Vertex
## colour carries what the rock shader needs: R how sunken the surface is (crevices
## darken and hold moss), G a per-vertex grain, B how far up the rock (0 foot, 1 crown).
enum {ROUND,BLOCK,SLAB,FRACTURED,BOULDER}
const NAMES:=["round","block","slab","fractured","boulder"]
const VARIANTS:=3
## Icosphere subdivisions for near, medium and far levels: boulders and outcrops take
## LARGE, meadow stones SMALL, pebbles PEBBLE.
const LARGE:=[3,2,1]
const SMALL:=[2,1,0]
const PEBBLE:=[1,0,0]

static var _meshes:={}

## A stone's mesh at a subdivision (see LARGE, SMALL, PEBBLE). Its foot below
## y = -0.3 of its height is flattened, so it beds into the ground when its origin sits
## at the surface.
static func mesh(shape:int,variant:int,subdivisions:int) -> ArrayMesh:
	var key:=Vector3i(shape,variant,subdivisions)
	if not _meshes.has(key): _meshes[key]=_grow(shape,variant,subdivisions)
	return _meshes[key]

## How high a shape's crown stands above its origin, in its own units (placements that
## set a stone's height divide by this).
static func top(shape:int,variant:int) -> float:
	return mesh(shape,variant,1).get_aabb().end.y

## Near, medium and far meshes for a detail batch.
static func levels(shape:int,variant:int,detail:Array) -> Array[ArrayMesh]:
	return [mesh(shape,variant,detail[0]),mesh(shape,variant,detail[1]),mesh(shape,variant,detail[2])]

## An icosphere of unit radius: vertices and triangles.
static func _icosphere(subdivisions:int) -> Array:
	var t:=(1.0+sqrt(5.0))/2.0
	var verts:=PackedVector3Array([Vector3(-1,t,0),Vector3(1,t,0),Vector3(-1,-t,0),Vector3(1,-t,0),Vector3(0,-1,t),Vector3(0,1,t),Vector3(0,-1,-t),Vector3(0,1,-t),Vector3(t,0,-1),Vector3(t,0,1),Vector3(-t,0,-1),Vector3(-t,0,1)])
	for i in range(verts.size()): verts[i]=verts[i].normalized()
	var faces:=PackedInt32Array([0,11,5,0,5,1,0,1,7,0,7,10,0,10,11,1,5,9,5,11,4,11,10,2,10,7,6,7,1,8,3,9,4,3,4,2,3,2,6,3,6,8,3,8,9,4,9,5,2,4,11,6,2,10,8,6,7,9,8,1])
	for s in range(subdivisions):
		var cache:={}
		var next:=PackedInt32Array()
		for f in range(0,faces.size(),3):
			var a:=faces[f]
			var b:=faces[f+1]
			var c:=faces[f+2]
			var ab:=_midpoint(verts,cache,a,b)
			var bc:=_midpoint(verts,cache,b,c)
			var ca:=_midpoint(verts,cache,c,a)
			next.append_array([a,ab,ca,b,bc,ab,c,ca,bc,ab,bc,ca])
		faces=next
	return [verts,faces]

static func _midpoint(verts:PackedVector3Array,cache:Dictionary,a:int,b:int) -> int:
	var key:=Vector2i(mini(a,b),maxi(a,b))
	if cache.has(key): return cache[key]
	verts.append(((verts[a]+verts[b])*0.5).normalized())
	cache[key]=verts.size()-1
	return verts.size()-1

static func _grow(shape:int,variant:int,subdivisions:int) -> ArrayMesh:
	var rng:=RandomNumberGenerator.new()
	rng.seed=88211+shape*104729+variant*7919
	var noise:=FastNoiseLite.new()
	noise.seed=rng.randi()
	noise.noise_type=FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	noise.fractal_type=FastNoiseLite.FRACTAL_FBM
	noise.fractal_octaves=4
	noise.frequency=0.9
	var sphere:=_icosphere(subdivisions)
	var verts:PackedVector3Array=sphere[0]
	var faces:PackedInt32Array=sphere[1]
	# Fracture planes: flat faces where the rock split (few for water-worn boulders).
	var cuts:=[]
	var cut_count:int=[2,5,4,7,0][shape]
	for c in range(cut_count):
		var n:=Vector3(rng.randf_range(-1,1),rng.randf_range(-0.6,1),rng.randf_range(-1,1)).normalized()
		cuts.append([n,rng.randf_range(0.55,0.8) if shape!=ROUND else 0.85])
	# A river boulder is rounded all over: water wears off every edge, and its dome
	# breaks the surface as a dome, not a flat sliver.
	var squash:Vector3=[Vector3(1.0,0.72,0.9),Vector3(1.0,0.85,0.82),Vector3(1.0,0.38,0.8),Vector3(0.95,0.7,0.85),Vector3(1.0,0.9,0.92)][shape]
	# Surface relief as a share of the radius: weathered stone is lumpy, water-worn
	# boulders smoother.
	var rough:float=[0.11,0.13,0.1,0.14,0.07][shape]
	var sunken:=PackedFloat32Array()
	# Vertices a split plane cut keep its face's normal, so a fracture reads as a flat
	# face with an edge, not a smooth shoulder.
	var cut_normal:=PackedVector3Array()
	cut_normal.resize(verts.size())
	for i in range(verts.size()):
		var p:=verts[i]
		var bump:=noise.get_noise_3dv(p*1.3)*rough*2.0+noise.get_noise_3dv(p*4.0)*rough*0.5
		var r:=1.0+bump
		p*=r
		for cut in cuts:
			var n:Vector3=cut[0]
			var d:float=float(cut[1])+noise.get_noise_3dv(p*6.0)*0.03
			var over:=p.dot(n)-d
			# Soften the split's edge a little: water and frost round every corner.
			if over>0.0:
				p-=n*over*(0.95 if shape!=ROUND else 0.6)
				if shape!=ROUND: cut_normal[i]=n
		p*=squash
		verts[i]=p
		sunken.append(clampf(-bump/(rough*2.0),-1.0,1.0))
	# The rock's foot sits a little below its centre, so it beds into the ground.
	var low:=INF
	var high:=-INF
	for p in verts:
		low=minf(low,p.y)
		high=maxf(high,p.y)
	var floor_y:=lerpf(low,high,0.12)
	for i in range(verts.size()):
		if verts[i].y<floor_y: verts[i].y=lerpf(floor_y,verts[i].y,0.15)
	low=floor_y
	# A third of the stone lies below its origin, so it sits bedded into the ground.
	var sink:=(high-low)*0.33+low
	for i in range(verts.size()): verts[i].y-=sink
	high-=sink
	low-=sink
	# Smooth normals from the shared vertices first: each face's area-weighted normal
	# summed at its corners. (SurfaceTool.generate_normals re-indexes the vertices, so its
	# normals would not line up with these.) The icosphere is wound counter-clockwise
	# seen from outside.
	var normals:=PackedVector3Array()
	normals.resize(verts.size())
	for f in range(0,faces.size(),3):
		var a:=verts[faces[f]]
		var b:=verts[faces[f+1]]
		var c:=verts[faces[f+2]]
		var face:=(b-a).cross(c-a)
		for k in range(3): normals[faces[f+k]]+=face
	for i in range(normals.size()): normals[i]=normals[i].normalized()
	# Then each triangle, reversed (Godot's front faces are clockwise): one lying wholly on
	# a split plane shades flat with the plane's normal, so a fracture is a flat face with
	# a clean edge; the rest stay smooth.
	var st:=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for f in range(0,faces.size(),3):
		var tri:=[faces[f],faces[f+2],faces[f+1]]
		var plane:Vector3=cut_normal[tri[0]]
		var flat:=plane!=Vector3.ZERO and cut_normal[tri[1]]==plane and cut_normal[tri[2]]==plane
		var face_normal:=(plane/squash).normalized() if flat else Vector3.ZERO
		# Pressing lumps flat onto a split plane (or the foot) can fold a sliver over its
		# neighbours; they cover it, so a folded sliver is left out.
		var facing:=face_normal if flat else normals[tri[0]]+normals[tri[1]]+normals[tri[2]]
		if (verts[tri[2]]-verts[tri[0]]).cross(verts[tri[1]]-verts[tri[0]]).dot(facing)<0.0: continue
		for i in tri:
			var p:=verts[i]
			st.set_color(Color(sunken[i]*0.5+0.5,fposmod(p.x*7.3+p.z*3.1+p.y*5.7,1.0),(p.y-low)/maxf(high-low,0.001),1.0))
			st.set_normal(face_normal if flat else normals[i])
			st.add_vertex(p)
	st.index()
	var result:=st.commit()
	result.resource_name="rock_%s_%d_l%d"%[NAMES[shape],variant,subdivisions]
	return result
