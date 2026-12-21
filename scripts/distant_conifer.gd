extends RefCounted
## Distant firs, pine and spruce use the same plan as the full tree.
## Replace thousands of branch and needle triangles with overlapping whorls.
const Trees=preload("res://scripts/tree_library.gd")
const SIDES:=14
const TIERS:=9

static func mesh(species:int) -> ArrayMesh:
	var plan:=Trees.plan(species,0,Trees.OPEN)
	var height:float=plan.height
	var width:float=plan.width
	var foot:float=plan.bole*(.94 if species==Trees.PINE else .69)
	var st:=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rng:=RandomNumberGenerator.new()
	rng.seed=547+species
	for i in TIERS:
		var t:=float(i)/TIERS
		var y:=lerpf(foot,height,t)
		var radius:=width*Trees.envelope(Trees.SPECIES[species].crown,t)
		var ring:=PackedVector3Array()
		for j in SIDES:
			var dir:=Vector2.from_angle(i*2.41+TAU*j/SIDES)
			var r:=radius*rng.randf_range(.84,1.16)*(.72 if j%2 else 1.)
			var drop:=rng.randf_range(.03,.24)*radius
			ring.append(Vector3(r*dir.x,y-drop,r*dir.y))
		var spire:=Vector3(0.,minf(height,y+radius*1.25+1.),0.)
		for j in SIDES:
			var a:=ring[j]
			var b:=ring[(j+1)%SIDES]
			var n:=Vector3(a.x+b.x,radius*.98,a.z+b.z).normalized()
			st.set_normal(n)
			st.set_color(Color(.6+.4*t,rng.randf(),0.))
			st.add_vertex(a)
			st.add_vertex(b)
			st.set_color(Color(.35+.58*t,.48,0.))
			st.add_vertex(spire)
	for i in 5:
		var a:=Vector3.RIGHT.rotated(Vector3.UP,-TAU*i/5.)*float(plan.base_radius)
		var b:=a.rotated(Vector3.UP,-TAU/5.)
		st.set_normal((a+b).normalized())
		st.set_color(Color(.5,.5,1.))
		for v in [a+Vector3.DOWN,b+Vector3.DOWN,Vector3.UP*(foot+height*.35)]:
			st.add_vertex(v)
	var result:=st.commit()
	var material:=ShaderMaterial.new()
	material.shader=preload("res://shaders/distant_conifer.gdshader")
	result.surface_set_material(0,material)
	return result
