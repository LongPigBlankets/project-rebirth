extends Node3D
## Projecting faces for the steep sides of the ridges and plateau rims.
## A few split slabs share one batch per sector, independent of the trees.
const Land=preload("res://scripts/world_extent.gd")
const RELIEF:Image=preload("res://data/ridge_relief.res")
## One seamless square of peaks that repeats past the borders of the map (tools/terrain/border.py).
const BORDER:Image=preload("res://data/border_mountains.res")
static var border_bytes:=BORDER.get_data()
const SIZE:=320
const RADIUS:=5
const VARIANTS:=12
var sites:Dictionary=RELIEF.get_meta("spurs")
var material:=ShaderMaterial.new()
var forms:Array[ArrayMesh]=[]
var patches:Dictionary={}
var last:=Vector2i.MAX
var centre:=Vector2.INF

const Trails=preload("res://scripts/mountain_trails.gd")

# Match the displaced rock and the higher resolution cuts for ground picks.
static func surface(point:Vector3,base:float) -> float:
	if Land.past_border(point.x,point.z)>0.: return border_surface(point.x,point.z)
	var p:=Vector2(point.x,point.z)
	var site:=Trails.index_at(p)
	if site>=0:
		var cut:=Trails.field(p,site)
		if cut.a>0.:
			return cut_height(p,cut)
	var road:=Trails.road_field(p)
	if road.a>0.: return cut_height(p,road)
	if base<22.: return base
	if Land.mountain(p.x,p.y)<=.004: return base
	return Land.ground(p.x,p.y)+offset(p)

# The land past the borders, the same as surface_level in ridge.gdshaderinc.
static func border_surface(x:float,z:float) -> float:
	# The place on the border is where the land inside it is mirrored.
	var edge:=Vector2(clampf(x,Land.CORNER.x,Land.CORNER.x+10000.),minf(z-Land.coast_shift(x)*(1.-smoothstep(2000.,3000.,z-Land.CORNER.y)),Land.CORNER.y+22600.))
	var rim:=Land.ground(edge.x,edge.y)+offset(edge)
	var rise:=rim-Land.ground(x,z)-offset(Vector2(x,z))
	var level:=maxf(rim+rise/(1.+maxf(0.,rise)/70.),-16.)
	var share:=border_share(x,z)
	return lerpf(level,border_height(x,z),share) if share>0. else level

static func border_share(x:float,z:float) -> float:
	var start:=9.+6.*sin(.019*(x+z))+3.*sin(.047*(x+z))
	var share:=smoothstep(start,start+85.,Land.past_border(x,z))
	if z<Land.CORNER.y+2500.: share*=smoothstep(35.,300.,z-Land.shore(x))
	return share

static func border_height(x:float,z:float) -> float:
	var size:=BORDER.get_width()
	var u:=(x-Land.CORNER.x)*.2
	var v:=(z-Land.CORNER.y)*.2
	var i:=floori(u)
	var j:=floori(v)
	var corners:=[0.,0.,0.,0.]
	for k in 4: corners[k]=border_bytes.decode_u16((posmod(j+k/2,size)*size+posmod(i+k%2,size))*3)
	return lerpf(lerpf(corners[0],corners[1],u-i),lerpf(corners[2],corners[3],u-i),v-j)*.01-16.

static func cut_height(p:Vector2,cut:Color) -> float:
	return lerpf(Land.ground(p.x,p.y)+offset(p),(cut.r+256.*cut.g)*2.55,cut.a)

static func offset(p:Vector2) -> float:
	# Keep the arithmetic in scalar floats. Vector2 rounds the southern
	# coordinates before interpolation, visible on near-vertical slopes.
	if Land.past_border(p.x,p.y)>0.: p=Land.folded(p.x,p.y)
	var u:=clampf((p.x-Land.CORNER.x)*.2,0.,2000.)
	var v:=clampf((p.y-Land.CORNER.y)*.2,0.,4520.)
	var x:=mini(1999,floori(u))
	var z:=mini(4519,floori(v))
	var a:=lerpf(RELIEF.get_pixel(x,z).r,RELIEF.get_pixel(x+1,z).r,u-x)
	var b:=lerpf(RELIEF.get_pixel(x,z+1).r,RELIEF.get_pixel(x+1,z+1).r,u-x)
	return (lerpf(a,b,v-z)*255.-128.)*.5

func _init() -> void:
	material.shader=preload("res://shaders/ridge_spur.gdshader")
	material.set_shader_parameter("cliff_color",preload("res://assets/terrain/cliff_color.png"))
	material.set_shader_parameter("fracture",preload("res://assets/terrain/cliff_surface.png"))
	for variant in VARIANTS: forms.append(_form(variant))

func follow(focus:Vector3) -> void:
	var p:=Vector2(focus.x,focus.z)
	if p!=centre:
		centre=p
		material.set_shader_parameter("focus",p)
	var at:=Vector2i((p/SIZE).floor())
	if at==last: return
	last=at
	var area:=Rect2i(at,Vector2i.ONE).grow(RADIUS)
	for key in patches.keys():
		if area.has_point(key): continue
		if patches[key]!=null: patches[key].queue_free()
		patches.erase(key)
	for z in range(area.position.y,area.end.y):
		for x in range(area.position.x,area.end.x):
			var key:=Vector2i(x,z)
			if not patches.has(key): patches[key]=_grow(key)

func _grow(key:Vector2i) -> MultiMeshInstance3D:
	if not sites.has(key): return null
	var buffer:PackedFloat32Array=sites[key]
	var area:=Rect2i(key*SIZE,Vector2i.ONE*SIZE).grow(25)
	var cuts:=false
	for site in Trails.sites:
		if area.intersects(Rect2i(site.origin,Vector2i.ONE*Trails.SPAN)): cuts=true
	var blocks:=Rect2i(Vector2i.ZERO,Trails.lookup.get_size())
	var origin:=-Land.CORNER
	for z in range((area.position.y+origin.y)/64,(area.end.y+origin.y)/64+1):
		for x in range((area.position.x+origin.x)/64,(area.end.x+origin.x)/64+1):
			if blocks.has_point(Vector2i(x,z)) and Trails.lookup.get_pixel(x,z).a>0.: cuts=true
	if cuts:
		var kept:=PackedFloat32Array()
		for i in range(0,buffer.size(),12):
			var p:=Vector2(buffer[i+3],buffer[i+11])
			var clear:=not Trails.cut(p)
			for j in 12:
				if not clear: break
				clear=not Trails.cut(p+Vector2.from_angle(TAU*j/12.)*20.)
			if clear: kept.append_array(buffer.slice(i,i+12))
		buffer=kept
	if buffer.is_empty(): return null
	var batch:=MultiMesh.new()
	batch.mesh=forms[posmod(hash(key),VARIANTS)]
	batch.transform_format=MultiMesh.TRANSFORM_3D
	batch.instance_count=buffer.size()/12
	batch.buffer=buffer
	var node:=MultiMeshInstance3D.new()
	node.multimesh=batch
	node.material_override=material
	add_child(node)
	return node

# The split follows one dominant tilt across each group of pillars. Chamfer
# the corners and chip the upper shoulders back towards a broken crown.
static func _form(variant:int) -> ArrayMesh:
	var rng:=RandomNumberGenerator.new()
	rng.seed=80777+169*variant
	var tool:=SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var tilt:=rng.randf_range(-.21,.21)
	var count:=rng.randi_range(3,5)
	for j in count:
		var x:=(j+.5)/count-.5
		var width:=rng.randf_range(1.07,1.6)/count
		var nose:=rng.randf_range(.33,.84)
		var high:=rng.randf_range(.17,.44)-.28*absf(x)
		var rake:=rng.randf_range(.09,.34)
		var tint:=rng.randf_range(.12,.88)
		var outline:=[Vector2(-.53,-.53),Vector2(-.49,.27),Vector2(-.31,.49),
			Vector2(.29,.52),Vector2(.48,.32),Vector2(.52,-.27),Vector2(.18,-.56)]
		var lower:Array[Vector3]=[]
		for tier in 4:
			var upper:Array[Vector3]=[]
			var y:float=[-.97,-.35,high-.15,high][tier]
			var side:float=[1.37,1.15,.98,.67][tier]
			var front:float=[.28,.13,-rake*.21,-rake][tier]
			for o:Vector2 in outline:
				var a:=x+width*(o.x*side+rng.randf_range(-.066,.066))+tilt*y
				var b:=o.y*nose*side+front+rng.randf_range(-.052,.052)
				upper.append(Vector3(a,y-.19*b+rng.randf_range(-.04,.04),b))
			if tier>0:
				for i in upper.size():
					var k:=(i+1)%upper.size()
					_tri(tool,lower[i],upper[k],lower[k],tint)
					_tri(tool,lower[i],upper[i],upper[k],tint)
			lower=upper
		for i in range(1,lower.size()-1):
			_tri(tool,lower[0],lower[i+1],lower[i],tint)
	return tool.commit()

static func _tri(tool:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,tint:float) -> void:
	var normal:=(c-a).cross(b-a).normalized()
	for p:Vector3 in [a,b,c]:
		tool.set_normal(normal)
		tool.set_color(Color(tint,smoothstep(-.82,.04,p.y),0.))
		tool.add_vertex(p)
