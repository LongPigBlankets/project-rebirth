extends Node3D
## One detailed patch follows the closest mountain approach. The six sites
## are far enough apart that only one can be within detailed camera range.
const ATLAS:Image=preload("res://data/mountain_trails.res")
const ROADS:Image=preload("res://data/pass_roads.res")
static var lookup:Image=ROADS.get_meta("lookup")
const Land=preload("res://scripts/world_extent.gd")
const SIDE:=641
const SPAN:=320
static var sites:Array=ATLAS.get_meta("sites")
var material:ShaderMaterial
var masonry:=MeshInstance3D.new()
var active:=-1

static func index_at(p:Vector2) -> int:
	for i in sites.size():
		if Rect2(Vector2(sites[i].origin),Vector2.ONE*SPAN).has_point(p): return i
	return -1

static func field(p:Vector2,i:int) -> Color:
	var uv:=(p-Vector2(sites[i].origin))*2.
	var x:=floori(uv.x)
	var z:=floori(uv.y)+i*SIDE
	var a:=ATLAS.get_pixel(x,z).lerp(ATLAS.get_pixel(x+1,z),uv.x-x)
	var b:=ATLAS.get_pixel(x,z+1).lerp(ATLAS.get_pixel(x+1,z+1),uv.x-x)
	return a.lerp(b,uv.y-floorf(uv.y))

# Sparse 64 m blocks, each with a shared border sample on two sides.
static func road_field(p:Vector2) -> Color:
	var q:=p-Vector2(Land.CORNER)
	var block:=Vector2i((q/64.).floor())
	if block.x<0 or block.y<0 or block.x>=lookup.get_width() or block.y>=lookup.get_height(): return Color.TRANSPARENT
	var cell:=lookup.get_pixelv(block)
	if cell.a==0.: return Color.TRANSPARENT
	var local:=q-Vector2(block)*64.
	var x:=cell.r8*65+floori(local.x)
	var z:=cell.g8*65+floori(local.y)
	var a:=ROADS.get_pixel(x,z).lerp(ROADS.get_pixel(x+1,z),local.x-floorf(local.x))
	var b:=ROADS.get_pixel(x,z+1).lerp(ROADS.get_pixel(x+1,z+1),local.x-floorf(local.x))
	return a.lerp(b,local.y-floorf(local.y))

static func cut(p:Vector2) -> bool:
	var i:=index_at(p)
	return (i!=-1 and field(p,i).a>.02) or road_field(p).a>.02

static func bearing(site:Dictionary) -> float:
	var down:=Vector2(site.start-site.goal)
	return atan2(down.x,down.y)+.23

func build(land:ShaderMaterial) -> void:
	material=land
	land.set_shader_parameter("road_table",ImageTexture.create_from_image(lookup))
	land.set_shader_parameter("road_atlas",ImageTexture.create_from_image(ROADS))
	land.set_shader_parameter("trail_atlas",ImageTexture.create_from_image(ATLAS))
	var patch:=MeshInstance3D.new()
	var mesh:=PlaneMesh.new()
	mesh.size=Vector2.ONE*SPAN
	mesh.center_offset=Vector3.UP # distinguish from the main grid in vertex()
	mesh.subdivide_width=SIDE-2
	mesh.subdivide_depth=SIDE-2
	patch.mesh=mesh
	patch.material_override=land
	patch.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	patch.custom_aabb=AABB(Vector3(Land.CORNER.x,-32,Land.CORNER.y),Vector3(10000,650,22600))
	add_child(patch)
	var stone:=ShaderMaterial.new()
	stone.shader=preload("res://shaders/retaining_wall.gdshader")
	stone.set_shader_parameter("granite",preload("res://assets/terrain/rock_color.png"))
	masonry.material_override=stone
	add_child(masonry)
	visible=false

func follow(focus:Vector3) -> void:
	var closest:=-1
	var best:=1050.*1050.
	for i in sites.size():
		var d:=(Vector2(sites[i].origin)+Vector2.ONE*160.).distance_squared_to(Vector2(focus.x,focus.z))
		if d<best:
			best=d
			closest=i
	if closest==active: return
	active=closest
	visible=active>=0
	if not visible:
		material.set_shader_parameter("trail_rect",Vector3(0,0,-1))
		return
	var site:Dictionary=sites[active]
	material.set_shader_parameter("trail_rect",Vector3(site.origin.x,site.origin.y,active))
	masonry.mesh=_wall(site.walls)

static func _face(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,d:Vector3,u:float,cap:bool=false) -> void:
	var normal:=(c-a).cross(b-a).normalized()
	var span:=a.distance_to(b)
	var v:=a.distance_to(d)
	for p:Vector3 in [a,b,c,a,c,d]:
		st.set_normal(normal)
		st.set_uv(Vector2(u if p==a or p==d else u+span,0. if p==a or p==b else v))
		st.set_color(Color.WHITE if cap else Color.BLACK)
		st.add_vertex(p)

static func _wall(data:PackedFloat32Array) -> ArrayMesh:
	# Average the offsets at shared corners so the coping meets around bends.
	var st:=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var sides:Dictionary[Vector3,Vector3]={}
	var points:=PackedVector3Array()
	for i in range(0,data.size(),8):
		var a:=Vector3(data[i],data[i+4],data[i+1])
		var b:=Vector3(data[i+2],data[i+5],data[i+3])
		var side:=(b-a).cross(Vector3.UP).normalized()
		for p in [a,b]:
			sides[p]=sides.get(p,Vector3.ZERO)+side
			points.append(p)
	var u:=0.
	for i in range(0,data.size(),8):
		var a:=points[i/4]
		var b:=points[i/4+1]
		var x:=sides[a].normalized()*.20
		var y:=sides[b].normalized()*.20
		# The stonework widens at the foot of each retaining face.
		var toe:=3.5 if a.y-data[i+6]>4. else 1.6
		var c:=Vector3(b.x,data[i+7],b.z)
		var d:=Vector3(a.x,data[i+6],a.z)
		_face(st,a+x,b+y,c+y*toe,d+x*toe,u)
		_face(st,b-y,a-x,d-x*toe,c-y*toe,u)
		_face(st,a-x,b-y,b+y,a+x,u,true)
		if i==0 or points[i/4-1]!=a: _face(st,a-x,a+x,d+x*toe,d-x*toe,u)
		if i+8==data.size() or points[i/4+2]!=b: _face(st,b+y,b-y,c-y*toe,c+y*toe,u)
		u+=a.distance_to(b)
	return st.commit()
