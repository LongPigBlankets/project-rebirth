extends RefCounted
## A continuous masonry mesh per scenery patch. Each survey row stores a
## point on the coping, foundation height, uphill direction and fill height.
const STRIDE:=7
const STONE:=Color.BLACK
const CAP:=Color.RED
const PIER:=Color.GREEN
const FILL:=Color.BLUE

static func material() -> ShaderMaterial:
	var result:=ShaderMaterial.new()
	result.shader=preload("res://shaders/pass_wall.gdshader")
	result.set_shader_parameter("granite",preload("res://assets/terrain/rock_color.png"))
	result.set_shader_parameter("gravel",preload("res://assets/terrain/cliff_color.png"))
	return result

static func _quad(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,d:Vector3,kind:Color,u:=0.) -> void:
	var normal:=(c-a).cross(b-a).normalized()
	var width:=a.distance_to(b)
	st.set_normal(normal)
	st.set_color(kind)
	for p:Vector3 in [a,b,c,a,c,d]:
		var left:=p==a or p==d
		st.set_uv(Vector2(u if left else u+width,p.distance_to(a if left else b)))
		st.add_vertex(p)

static func _pier(st:SurfaceTool,top:Vector3,uphill:Vector3,depth:float) -> void:
	var across:=uphill.cross(Vector3.UP)
	var last:=PackedVector3Array()
	# Offset below the coping, half width, projection towards the road.
	# Broad foundations, a battered shaft and a projecting two-part cap.
	var profile:=[Vector3(-.19,.65,1.21),Vector3(.02,.65,1.21),
			Vector3(.12,.53,1.08),Vector3(depth-.47,.71,1.56),
			Vector3(depth-.47,.79,1.67),Vector3(depth+.12,.79,1.67)]
	for i in profile.size():
		var q:Vector3=profile[i]
		var p:=top-Vector3.UP*q.x
		var a:=across*q.y
		var front:=p-uphill*q.z
		var ring:=PackedVector3Array([p+a,front+a,front-a,p-a])
		if i==0:
			_quad(st,ring[0],ring[1],ring[2],ring[3],CAP)
		else:
			for j in 3:
				_quad(st,last[j],last[j+1],ring[j+1],ring[j],CAP if i<=2 else PIER)
		last=ring

static func _run(st:SurfaceTool,rows:PackedFloat32Array) -> void:
	var last:=PackedVector3Array()
	var u:=0.
	var next_pier:=3.5
	for i in range(0,rows.size(),STRIDE):
		var top:=Vector3(rows[i],rows[i+1],rows[i+2])
		var depth:=rows[i+1]-rows[i+3]
		var side:=Vector3(rows[i+4],0.,rows[i+5])
		var bottom:=top-Vector3.UP*depth
		# The upper bench holds fallen rock. Its rear edge is embedded
		# in the measured hillside rather than bridging a hollow.
		var back:=top+side*4.8
		back.y=rows[i+6]
		var r:=PackedVector3Array([bottom-side*.69,top-side*.35-Vector3.UP*.28,
			top-side*.49-Vector3.UP*.24,top-side*.49,top+side*.49,
			top+side*.49-Vector3.UP*.34,top+side*2.45-Vector3.UP*.34,back])
		if i==0 or i+STRIDE==rows.size():
			_quad(st,r[3],r[4],bottom+side*.49,r[0],PIER)
			_quad(st,r[5],r[6],bottom+side*2.45,bottom+side*.49,FILL)
		if i>0:
			for j in 7:
				var kind:=STONE if j==0 else CAP if j<5 else FILL
				_quad(st,last[j],r[j],r[j+1],last[j+1],kind,u)
			u+=last[3].distance_to(r[3])
		if u>=next_pier and depth>2.15:
			_pier(st,top,side,depth)
			next_pier=u+6.6
		last=r

static func mesh(runs:Array) -> ArrayMesh:
	var st:=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for wall in runs: _run(st,wall.rows)
	st.index()
	return st.commit()
