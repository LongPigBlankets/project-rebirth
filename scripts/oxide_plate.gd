extends StyleBox
## A steel plate painted with dark red primer: one cut corner, rivets, a lit upper edge, a soft shadow,
## and patches where the paint has worn to blue-grey steel. Drawn as polygons, so it is sharp at any
## size; the same `variant` always wears the same way.
const RED:=Color("3f1a14")
const STEEL:=Color("434d56")
const CUT:=11.0
const RIVET:=8.0
var variant:=1
## Vector4(x share, y share, width px, height px) for each patch; empty picks corners by variant.
var patches: Array=[]
var rivets:=true
static var grain: ImageTexture
static var shade: StyleBoxFlat
var _made_for:=Vector2.ZERO
var _outline: PackedVector2Array
var _bare: Array[PackedVector2Array]=[]

static func texture() -> ImageTexture:
	if grain!=null: return grain
	var broad:=FastNoiseLite.new()
	broad.seed=7; broad.frequency=0.012; broad.fractal_octaves=5; broad.fractal_gain=0.62
	var image:=Image.create_empty(512,256,false,Image.FORMAT_RGB8)
	for y in 256:
		for x in 512:
			var v:=0.87+0.16*broad.get_noise_2d(x,y)
			image.set_pixel(x,y,Color(v,v,v))
	grain=ImageTexture.create_from_image(image)
	return grain

func _worn(centre: Vector2,reach: Vector2,rng: RandomNumberGenerator,points: int=44) -> PackedVector2Array:
	# Torn, not round: a slow wobble with a finer one on top.
	var waves:=[]
	for i in 5: waves.append([rng.randi_range(2,4+i*3),rng.randf()*TAU,rng.randf_range(0.05,0.17)/(1.0+i*0.25)])
	var ring:=PackedVector2Array()
	for i in points:
		var angle:=TAU*i/points
		var r:=1.0+rng.randf_range(-0.05,0.05)
		for wave in waves: r+=wave[2]*sin(angle*wave[0]+wave[1])
		ring.append(centre+Vector2(cos(angle),sin(angle))*reach*r)
	return ring

func _prepare(size: Vector2) -> void:
	_made_for=size
	_outline=PackedVector2Array([Vector2.ZERO,Vector2(size.x-CUT,0),Vector2(size.x,CUT),size,Vector2(0,size.y)])
	_bare.clear()
	var rng:=RandomNumberGenerator.new(); rng.seed=variant*7919+11
	var wear:=patches
	if wear.is_empty():
		var corners:=[Vector2(1,1),Vector2(0,1),Vector2(1,0),Vector2(0,0)]
		var first:=variant%4
		var reach:=Vector2(clampf(size.x*0.16,18,70),clampf(size.y*0.34,12,46))
		wear=[Vector4(corners[first].x,corners[first].y,reach.x,reach.y)]
		if variant%3!=0:
			var other: Vector2=corners[(first+3)%4]
			wear.append(Vector4(other.x,other.y,reach.x*0.7,reach.y*0.6))
	for patch in wear:
		var centre:=Vector2(patch.x,patch.y)*size
		var reach:=Vector2(patch.z,patch.w)
		var shapes:=[_worn(centre,reach,rng)]
		for i in 6:
			var angle:=rng.randf()*TAU
			shapes.append(_worn(centre+Vector2(cos(angle),sin(angle))*reach*rng.randf_range(1.12,1.45),Vector2.ONE*rng.randf_range(1.0,3.6),rng,9))
		for shape in shapes:
			for piece in Geometry2D.intersect_polygons(shape,_outline): _bare.append(piece)

func _fill(canvas: RID,origin: Vector2,shape: PackedVector2Array,color: Color) -> void:
	var points:=PackedVector2Array(); var uv:=PackedVector2Array()
	var shift:=Vector2(fmod(variant*0.137,0.3),fmod(variant*0.211,0.3))
	for p in shape:
		points.append(origin+p)
		uv.append((shift+p/Vector2(2600,1300)*1.6).clamp(Vector2.ZERO,Vector2.ONE))
	RenderingServer.canvas_item_add_polygon(canvas,points,PackedColorArray([color]),uv,texture().get_rid())

func _edge(canvas: RID,origin: Vector2,points: PackedVector2Array,color: Color,width: float) -> void:
	var moved:=PackedVector2Array()
	for p in points: moved.append(origin+p)
	RenderingServer.canvas_item_add_polyline(canvas,moved,PackedColorArray([color]),width,true)

func _draw(canvas: RID,rect: Rect2) -> void:
	if rect.size.x<CUT*2 or rect.size.y<CUT*2: return
	if shade==null:
		shade=StyleBoxFlat.new(); shade.draw_center=false
		shade.shadow_color=Color(0.03,0.04,0.02,0.42); shade.shadow_size=7; shade.shadow_offset=Vector2(1,3)
		shade.set_corner_radius_all(4)
	shade.draw(canvas,rect)
	if _made_for!=rect.size: _prepare(rect.size)
	_fill(canvas,rect.position,_outline,RED*1.16)
	for piece in _bare:
		if piece.size()<3 or Geometry2D.triangulate_polygon(piece).is_empty(): continue
		_fill(canvas,rect.position,piece,STEEL*1.16)
		var rim:=piece.duplicate(); rim.append(piece[0])
		_edge(canvas,rect.position,rim,Color(0.09,0.04,0.035,0.55),1.4)
	var s:=rect.size
	_edge(canvas,rect.position,PackedVector2Array([Vector2(0.5,s.y-1),Vector2(0.5,0.5),Vector2(s.x-CUT,0.5),Vector2(s.x-0.5,CUT)]),Color(0.68,0.44,0.38,0.5),1.2)
	_edge(canvas,rect.position,PackedVector2Array([Vector2(0.5,s.y-0.5),Vector2(s.x-0.5,s.y-0.5),Vector2(s.x-0.5,CUT)]),Color(0.07,0.03,0.025,0.85),1.6)
	if not rivets or s.y<34: return
	for at in [Vector2(RIVET-1,RIVET-1),Vector2(RIVET-1,s.y-RIVET),Vector2(s.x-RIVET,s.y-RIVET)]:
		RenderingServer.canvas_item_add_circle(canvas,rect.position+at+Vector2(0.4,0.8),2.9,Color(0.06,0.03,0.025,0.75),true)
		RenderingServer.canvas_item_add_circle(canvas,rect.position+at,2.1,Color(0.45,0.36,0.34),true)
		RenderingServer.canvas_item_add_circle(canvas,rect.position+at-Vector2(0.6,0.7),0.8,Color(0.74,0.66,0.62),true)
