extends SceneTree
## Repeatable jointed rock for the outer ranges. Two sets of split planes,
## broad weathering and smaller chips baked once, like the meadow surfaces.
## RG encodes normal tilt, B cavity shade, A the relief used for snow and turf.
const SIZE:=768
const CELLS:=12
const DEST:="res://assets/terrain/"
var centres:=PackedVector2Array()
var tilt:=PackedVector3Array()

func _init() -> void:
	var rng:=RandomNumberGenerator.new()
	rng.seed=9832
	for i in CELLS*CELLS:
		centres.append(Vector2(rng.randf_range(.12,.88),rng.randf_range(.12,.88)))
		tilt.append(Vector3(rng.randf_range(-.6,.6),rng.randf_range(-.45,.65),rng.randf_range(-.23,.23)))
	var noise:=FastNoiseLite.new()
	noise.seed=3647
	noise.frequency=.029
	noise.fractal_octaves=4
	var minerals:=FastNoiseLite.new()
	minerals.seed=1574
	minerals.frequency=.012
	minerals.fractal_octaves=5
	var colour:=Image.create(SIZE,SIZE,false,Image.FORMAT_RGB8)
	var height:=PackedFloat32Array()
	height.resize(SIZE*SIZE)
	var cavity:=PackedFloat32Array()
	cavity.resize(SIZE*SIZE)
	for y in SIZE:
		for x in SIZE:
			var i:=y*SIZE+x
			var a:=periodic(noise,x,y)
			var b:=periodic(noise,SIZE-y,x)
			# A second set of inclined mineral bands breaks across the joints.
			# Integer shears keep the same phase on both edges of the tile.
			var warp:=a*7.+b*2.
			var seam:=periodic(minerals,fposmod(5*x+2*y+warp,SIZE),y)
			var vein:=periodic(noise,fposmod(6*x+3*y+warp,SIZE),fposmod(y+warp,SIZE))
			var crack:=1.-smoothstep(.0,.093,absf(seam+.14*b))
			var quartz:=smoothstep(.32,.65,vein+.27*a)
			var grain:=rng.randf_range(-.087,.087)
			var stone:=Color("85858a").lerp(Color("ac977a"),smoothstep(.06,.59,b+.35*seam))
			var tone:=1.+.4*a+.39*vein+.33*seam+grain+.29*quartz
			colour.set_pixel(x,y,stone*tone*(1.-crack*(.36+.27*b)))
			var p:=Vector2(x,y)*(float(CELLS)/SIZE)+Vector2(a,b)*.17
			var block:=split(p)
			var chip:=split(Vector2(3*p.x+p.y,3*p.y-p.x))
			var flake:=absf(a*.65+b*.5)
			height[i]=block.x+.2*chip.x+.15*flake+.033*vein-.044*crack
			cavity[i]=(.34+.66*block.y)*(.66+.34*chip.y)+.09*b+.12*block.x
	var surface:=Image.create(SIZE,SIZE,false,Image.FORMAT_RGBA8)
	for y in SIZE:
		for x in SIZE:
			var i:=y*SIZE+x
			var dx:=height[y*SIZE+(x+1)%SIZE]-height[y*SIZE+posmod(x-1,SIZE)]
			var dy:=height[((y+1)%SIZE)*SIZE+x]-height[posmod(y-1,SIZE)*SIZE+x]
			var n:=Vector3(-dx,-dy,.045).normalized()
			surface.set_pixel(x,y,Color(.5+.5*n.x,.5+.5*n.y,clampf(.86*cavity[i],.05,1.),clampf(.5+.65*height[i],.01,1.)))
	var error:=colour.save_png(DEST+"cliff_color.png")
	if error==OK: error=surface.save_png(DEST+"cliff_surface.png")
	quit(error)

func periodic(field:FastNoiseLite,x:int,y:int) -> float:
	var u:=smoothstep(0,SIZE,x)
	var v:=smoothstep(0,SIZE,y)
	return lerpf(lerpf(field.get_noise_2d(x,y),field.get_noise_2d(x-SIZE,y),u),
		lerpf(field.get_noise_2d(x,y-SIZE),field.get_noise_2d(x-SIZE,y-SIZE),u),v)

# Adjacent blocks meet along the bisector between their centres. Bevel each
# edge, split a narrow seam inside it and give each face a different pitch.
func split(p:Vector2) -> Vector2:
	var base:=Vector2i(p.floor())
	var first:=INF
	var second:=INF
	var plane:=0.0
	for y in range(base.y-1,base.y+2):
		for x in range(base.x-1,base.x+2):
			var id:=posmod(y,CELLS)*CELLS+posmod(x,CELLS)
			var d:=p-Vector2(x,y)-centres[id]
			var distance:=d.length_squared()
			if distance<first:
				second=first
				first=distance
				plane=tilt[id].dot(Vector3(d.x,d.y,1.))
			elif distance<second:
				second=distance
	var edge:=sqrt(second)-sqrt(first)
	var bevel:=smoothstep(.0,.30,edge)
	var joint:=smoothstep(.0,.09,edge)
	return Vector2(plane*bevel-.2*(1.-bevel)-.16*(1.-joint),.46*bevel+.54*joint)
