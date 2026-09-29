extends RefCounted
## The meadow's kinds of grass. Each variant is a tuft, or a patch of low sward, built
## once from strips (blades, stems, seed heads, petals, leaves) and cached. A tuft on the
## map carries only its variant id (grass_field.gd); the shader fetches that variant's
## strips from one atlas texture, so a cell draws every variant in a single call.
##
## Every variant has the same strip layout at each level of detail, so one template mesh
## per level serves them all. Level 1 is the first 32 strips of level 0 with the same
## vertices; level 2 re-samples the first 12 strips at two segments and level 3 the first
## four at one. Strips are ordered by the coarsest level that keeps them, so a coarser
## level is always the front of a finer one: the shader shrinks the strips a level drops
## before a cell switches to it, and nothing pops.

const VARIANTS:=[
	{"id":0,"name":"meadow_fine","label":"Fine meadow grass"},
	{"id":1,"name":"meadow_mixed","label":"Meadow grass with ryegrass spikes"},
	{"id":2,"name":"tussock","label":"Tufted hair-grass tussock"},
	{"id":3,"name":"dry_straw","label":"Dry, lodged straw"},
	{"id":4,"name":"seed_heads","label":"Seeding grass (Yorkshire fog)"},
	{"id":5,"name":"buttercup","label":"Buttercups in grass"},
	{"id":6,"name":"knapweed","label":"Knapweed in grass"},
	{"id":7,"name":"clover_sward","label":"Clover sward"},
	{"id":8,"name":"short_sward","label":"Short sward with plantain"},
	{"id":9,"name":"rush","label":"Soft rush"},
	# Wild flowers in grass (grass_field.gd grows them in patches and single sprigs).
	{"id":10,"name":"oxeye_daisy","label":"Oxeye daisies"},
	{"id":11,"name":"red_campion","label":"Red campion"},
	{"id":12,"name":"harebell","label":"Harebells"},
	{"id":13,"name":"yarrow","label":"Yarrow"},
	{"id":14,"name":"birdsfoot_trefoil","label":"Bird's-foot trefoil"},
	{"id":15,"name":"poppy","label":"Field poppies"},
	# Tall flowers standing above the grass, and yellow ones scattered through it.
	{"id":16,"name":"willowherb","label":"Rosebay willowherb"},
	{"id":17,"name":"wild_carrot","label":"Wild carrot"},
	{"id":18,"name":"ragwort","label":"Ragwort"},
	{"id":19,"name":"hawkbit","label":"Autumn hawkbit"},
]
## The grass itself is the first ten variants; the rest are wild flowers.
const GRASSES:=10
const LOD_COUNT:=4
## Strips per tuft and segments per strip at each level.
const STRIPS:=[64,32,12,4]
const SEGMENTS:=[4,4,2,1]
## Atlas block each level reads: levels 0 and 1 share one.
const BLOCK:=[0,0,1,2]
const BLOCKS:=3
const TEXELS:=4
const ATLAS_WIDTH:=4096
## Strip kinds; the shader reads them for sheen and translucency.
enum {BLADE,DRY,STEM,HEAD,PETAL,LEAF,RUSH,BRACT}
## Width profiles along a strip.
enum {P_BLADE,P_STEM,P_SPINDLE,P_PETAL,P_LEAF,P_OVATE,P_LEAFLET}
const SAMPLES:=17

## Linear albedo. Fresh blades are olive-green with yellower tips, as in the meadow
## references (docs/concepts/rapids/); straw and seed heads carry the pale tones.
const C_ROOT:=Color(0.045,0.060,0.018)
const C_GREEN:=Color(0.120,0.160,0.040)
const C_GREEN_TIP:=Color(0.220,0.250,0.070)
const C_YELLOW_TIP:=Color(0.330,0.300,0.095)
const C_DARK:=Color(0.070,0.100,0.035)
const C_DARK_TIP:=Color(0.150,0.190,0.065)
const C_FRESH:=Color(0.100,0.170,0.040)
const C_FRESH_TIP:=Color(0.200,0.270,0.070)
const C_STRAW:=Color(0.400,0.330,0.170)
const C_STRAW_TIP:=Color(0.580,0.500,0.300)
const C_DEAD_ROOT:=Color(0.180,0.140,0.075)
const C_SEED:=Color(0.330,0.260,0.215)
const C_PANICLE:=Color(0.200,0.165,0.170)
const C_BUTTERCUP:=Color(0.780,0.540,0.010)
const C_KNAPWEED:=Color(0.270,0.050,0.230)
const C_BRACT:=Color(0.085,0.070,0.035)
const C_CLOVER:=Color(0.065,0.125,0.040)
const C_CLOVER_FLOWER:=Color(0.720,0.690,0.620)
const C_PLANTAIN:=Color(0.070,0.115,0.035)
const C_PLANTAIN_HEAD:=Color(0.120,0.090,0.050)
const C_RUSH:=Color(0.055,0.095,0.030)
const C_RUSH_TIP:=Color(0.110,0.160,0.050)
const C_RUSH_FLOWER:=Color(0.180,0.120,0.060)
const C_DAISY:=Color(0.760,0.750,0.700)
const C_DAISY_DISC:=Color(0.750,0.470,0.020)
const C_CAMPION:=Color(0.620,0.100,0.280)
const C_CALYX:=Color(0.180,0.090,0.070)
const C_HAREBELL:=Color(0.340,0.280,0.800)
const C_YARROW:=Color(0.700,0.680,0.610)
const C_FERN_LEAF:=Color(0.060,0.110,0.035)
const C_TREFOIL:=Color(0.850,0.520,0.020)
const C_POPPY:=Color(0.780,0.018,0.030)
const C_POPPY_EYE:=Color(0.030,0.020,0.030)
const C_BUD:=Color(0.090,0.140,0.050)
const C_WILLOWHERB:=Color(0.540,0.050,0.280)
const C_UMBEL:=Color(0.780,0.770,0.720)
const C_RAGWORT:=Color(0.820,0.580,0.020)
const C_HAWKBIT:=Color(0.850,0.600,0.020)

## One strip: a ribbon along a spine, sampled finely here and re-sampled per level.
class Strip:
	var kind:int
	var keep:int
	var phase:float
	var length:float
	var spine:=PackedVector3Array()
	var side:=PackedVector3Array() # unit, across the strip
	var width:=PackedFloat32Array() # half width (m)
	var normal:=PackedVector3Array()
	var color:=PackedColorArray()
	var occl:=PackedFloat32Array()
	var bend:=PackedFloat32Array()

static var _strips:Dictionary={} # variant id -> Array[Strip], ordered by keep
static var _atlas:ImageTexture
static var _first:=PackedInt32Array() # (variant*BLOCKS+block) -> first vertex in the atlas
static var _templates:Array[ArrayMesh]=[]
static var _meshes:Dictionary={} # Vector2i(variant, lod) -> standalone ArrayMesh
static var _bounds:=AABB()

## The strips of a variant, generated once and ordered by the coarsest level keeping them.
static func strips(variant:int) -> Array:
	if not _strips.has(variant):
		var built:Array=_build(variant)
		# Stable: equal levels keep their generation order.
		var ordered:Array=[]
		for level in [3,2,1,0]:
			for strip in built:
				if strip.keep==level: ordered.append(strip)
		_strips[variant]=ordered
	return _strips[variant]

## Strips kept at each level (for budgets and tests): [all, >=1, >=2, >=3].
static func kept(variant:int) -> PackedInt32Array:
	var counts:=PackedInt32Array([0,0,0,0])
	for strip in strips(variant):
		for level in range(strip.keep+1): counts[level]+=1
	return counts

static func triangles(lod:int) -> int:
	return STRIPS[lod]*(2*SEGMENTS[lod]-1)

static func vertices_per_strip(lod:int) -> int:
	return 2*SEGMENTS[lod]+1

## Largest extent of any variant, for instance culling bounds.
static func bounds() -> AABB:
	if _atlas==null: atlas()
	return _bounds

## One RGBA float atlas: four texels per vertex (position and wind weight; normal and
## phase; colour and packed attributes; side direction and half width). Rows hold the
## blocks of every variant back to back.
static func atlas() -> ImageTexture:
	if _atlas!=null: return _atlas
	var data:=PackedFloat32Array()
	_first.resize(VARIANTS.size()*BLOCKS)
	var first_bounds:=true
	for variant in range(VARIANTS.size()):
		var list:Array=strips(variant)
		for block in range(BLOCKS):
			var lod:int=[0,2,3][block]
			_first[variant*BLOCKS+block]=data.size()/(TEXELS*4)
			var records:=_records(list,lod)
			data.append_array(records)
			if block==0:
				for i in range(0,records.size(),TEXELS*4):
					var p:=Vector3(records[i],records[i+1],records[i+2])
					if first_bounds: _bounds=AABB(p,Vector3.ZERO); first_bounds=false
					else: _bounds=_bounds.expand(p)
	var texels:int=data.size()/4
	var rows:int=ceili(float(texels)/ATLAS_WIDTH)
	data.resize(rows*ATLAS_WIDTH*4)
	var image:=Image.create_from_data(ATLAS_WIDTH,rows,false,Image.FORMAT_RGBAF,data.to_byte_array())
	_atlas=ImageTexture.create_from_image(image)
	return _atlas

## First atlas vertex of every (variant, block), for the shader's variant_first array.
static func first_vertices() -> PackedInt32Array:
	if _atlas==null: atlas()
	return _first

## Template for a level: vertex i carries (i, block) in UV; the shader looks up the rest.
static func template(lod:int) -> ArrayMesh:
	if _templates.is_empty():
		for level in range(LOD_COUNT):
			var count:int=STRIPS[level]*vertices_per_strip(level)
			var positions:=PackedVector3Array()
			var uvs:=PackedVector2Array()
			positions.resize(count)
			uvs.resize(count)
			var reach:=bounds()
			for i in range(count):
				# Real extent, so the mesh's own bounds match what the shader draws.
				positions[i]=reach.position if i%2==0 else reach.end
				uvs[i]=Vector2(i,BLOCK[level])
			var arrays:=[]
			arrays.resize(Mesh.ARRAY_MAX)
			arrays[Mesh.ARRAY_VERTEX]=positions
			arrays[Mesh.ARRAY_TEX_UV]=uvs
			arrays[Mesh.ARRAY_INDEX]=_indices(level)
			var mesh:=ArrayMesh.new()
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
			mesh.resource_name="GrassTemplateLOD%d"%level
			_templates.append(mesh)
	return _templates[lod]

static func _indices(lod:int) -> PackedInt32Array:
	var n:int=SEGMENTS[lod]
	var per:int=vertices_per_strip(lod)
	var indices:=PackedInt32Array()
	for s in range(STRIPS[lod]):
		var o:int=s*per
		for r in range(n-1):
			var l0:=o+r*2; var r0:=l0+1; var l1:=l0+2; var r1:=l0+3
			indices.append_array([l0,r0,r1,l0,r1,l1])
		var last:=o+(n-1)*2
		indices.append_array([last,last+1,o+2*n])
	return indices

## A variant at one level as an ordinary mesh with real attributes (for specimens,
## checks and tools). The game draws templates and the atlas instead.
static func variant_mesh(variant:int,lod:int) -> ArrayMesh:
	var key:=Vector2i(variant,lod)
	if _meshes.has(key): return _meshes[key]
	var records:=_records(strips(variant),lod)
	var count:int=records.size()/(TEXELS*4)
	var positions:=PackedVector3Array(); positions.resize(count)
	var normals:=PackedVector3Array(); normals.resize(count)
	var colors:=PackedColorArray(); colors.resize(count)
	for i in range(count):
		var o:=i*TEXELS*4
		positions[i]=Vector3(records[o],records[o+1],records[o+2])
		normals[i]=Vector3(records[o+4],records[o+5],records[o+6])
		colors[i]=Color(records[o+8],records[o+9],records[o+10])
	var arrays:=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=positions
	arrays[Mesh.ARRAY_NORMAL]=normals
	arrays[Mesh.ARRAY_COLOR]=colors
	arrays[Mesh.ARRAY_INDEX]=_indices(lod)
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	_meshes[key]=mesh
	return mesh

## Vertex records of a level: STRIPS[lod] strips, the missing ones collapsed to a point.
static func _records(list:Array,lod:int) -> PackedFloat32Array:
	var n:int=SEGMENTS[lod]
	var per:int=vertices_per_strip(lod)
	var out:=PackedFloat32Array()
	out.resize(STRIPS[lod]*per*TEXELS*4)
	for s in range(mini(STRIPS[lod],list.size())):
		var strip:Strip=list[s]
		var v:=s*per
		for r in range(n):
			var t:=float(r)/n
			_write(out,v+r*2,strip,t,-1)
			_write(out,v+r*2+1,strip,t,1)
		_write(out,v+2*n,strip,1.0,0)
	return out

static func _write(out:PackedFloat32Array,vertex:int,strip:Strip,t:float,across:int) -> void:
	var f:=t*(SAMPLES-1)
	var i:=mini(floori(f),SAMPLES-2)
	var k:=f-i
	var spine:=strip.spine[i].lerp(strip.spine[i+1],k)
	var side:=strip.side[i].slerp(strip.side[i+1],k).normalized()
	var half:=lerpf(strip.width[i],strip.width[i+1],k)
	var p:=spine+side*half*across
	var normal:=strip.normal[i].slerp(strip.normal[i+1],k).normalized()
	var color:=strip.color[i].lerp(strip.color[i+1],k)
	var occl:=lerpf(strip.occl[i],strip.occl[i+1],k)
	var bend:=lerpf(strip.bend[i],strip.bend[i+1],k)
	var attr:=strip.keep|(strip.kind<<2)|((across+1)<<5)|(clampi(roundi(occl*255.0),0,255)<<7)
	var o:=vertex*TEXELS*4
	out[o]=p.x; out[o+1]=p.y; out[o+2]=p.z; out[o+3]=bend
	out[o+4]=normal.x; out[o+5]=normal.y; out[o+6]=normal.z; out[o+7]=strip.phase
	out[o+8]=color.r; out[o+9]=color.g; out[o+10]=color.b; out[o+11]=float(attr)
	out[o+12]=side.x; out[o+13]=side.y; out[o+14]=side.z; out[o+15]=half

static func _profile(profile:int,t:float) -> float:
	match profile:
		P_BLADE: return (1.0-pow(t,2.2))*lerpf(0.7,1.0,smoothstep(0.0,0.15,t))
		P_STEM: return lerpf(1.0,0.65,t)
		P_SPINDLE: return pow(sin(PI*lerpf(0.06,1.0,t)),0.8)
		P_PETAL: return pow(sin(PI*t*0.97),0.55)*lerpf(0.55,1.0,t)
		P_LEAF: return pow(sin(PI*t),0.9)
		P_OVATE: return sin(PI*pow(t,0.7))
		P_LEAFLET: return pow(t,0.55)*sqrt(maxf(0.0,1.0-pow(t,5.0)))
	return 1.0

## A strip grows from root along axis, leaning lean radians toward heading and curving
## further (droop) toward the tip; twist turns its face along its length.
static func _strip(kind:int,keep:int,root:Vector3,axis:Vector3,heading:Vector3,length:float,lean:float,droop:float,twist:float,half_width:float,profile:int,base:Color,tip:Color,occl_root:float,occl_height:float,flex:float,rng:RandomNumberGenerator) -> Strip:
	var s:=Strip.new()
	s.kind=kind
	s.keep=keep
	s.phase=rng.randf()
	s.length=length
	axis=axis.normalized()
	heading=(heading-axis*heading.dot(axis)).normalized()
	var side0:=axis.cross(heading).normalized()
	var p:=root
	var step:=length/(SAMPLES-1)
	var lift:=clampf(length/0.6,0.25,1.4)
	for i in range(SAMPLES):
		var t:=float(i)/(SAMPLES-1)
		var theta:=lean+droop*pow(t,1.6)
		var dir:=(heading*sin(theta)+axis*cos(theta)).normalized()
		if i>0:
			var tm:=(float(i)-0.5)/(SAMPLES-1)
			var thm:=lean+droop*pow(tm,1.6)
			p+=(heading*sin(thm)+axis*cos(thm)).normalized()*step
		var sd:=side0.rotated(dir,twist*t)
		sd=(sd-dir*sd.dot(dir)).normalized()
		s.spine.append(p)
		s.side.append(sd)
		s.width.append(half_width*_profile(profile,t))
		var n:=sd.cross(dir).normalized()
		s.normal.append(n)
		s.color.append(base.lerp(tip,smoothstep(0.0,1.0,pow(t,0.8))))
		s.occl.append(lerpf(occl_root,1.0,smoothstep(0.0,1.0,clampf(p.y/maxf(occl_height,0.01),0.0,1.0))))
		s.bend.append(flex*pow(t,1.5)*lift)
	return s

## A head or flower part that rides on a stem tip: its wind weight is the stem's.
static func _riding(s:Strip,host_bend:float) -> Strip:
	for i in range(SAMPLES): s.bend[i]=host_bend+s.bend[i]*0.3
	return s

static func _golden(i:int,rng:RandomNumberGenerator) -> Vector3:
	var a:=i*2.39996+rng.randf_range(-0.25,0.25)
	return Vector3(cos(a),0,sin(a))

static func _jitter(c:Color,rng:RandomNumberGenerator,amount:float) -> Color:
	var k:=rng.randf_range(1.0-amount,1.0+amount)
	return Color(c.r*k*rng.randf_range(0.95,1.05),c.g*k,c.b*k*rng.randf_range(0.9,1.1))

## Blades of a clump: prominent blades first, spread by the golden angle so any prefix
## covers every direction. keep_plan gives each blade's level (defaults to 0).
static func _clump(out:Array,rng:RandomNumberGenerator,count:int,keep_plan:Array,radius:float,length:Vector2,lean:Vector2,droop:Vector2,half_width:Vector2,palette:Callable,occl_root:float,flex:float,start:int=0) -> void:
	for i in range(count):
		var heading:=_golden(i+start,rng)
		var r:=radius*sqrt(rng.randf())
		var root:=heading*r+Vector3(rng.randf_range(-0.01,0.01),-0.01,rng.randf_range(-0.01,0.01))
		var rank:=float(i)/maxf(count-1,1)
		var l:=lerpf(length.y,length.x,rank*0.7+rng.randf()*0.3)
		var outer:=r/maxf(radius,0.001)
		var le:=lerpf(lean.x,lean.y,clampf(outer*0.6+rng.randf()*0.4,0.0,1.0))
		var colors:Array=palette.call(rng,rank)
		var kind:int=colors[2]
		heading=heading.rotated(Vector3.UP,rng.randf_range(-0.5,0.5))
		out.append(_strip(kind,keep_plan[i] if i<keep_plan.size() else 0,root,Vector3.UP,heading,l,le,rng.randf_range(droop.x,droop.y),rng.randf_range(-1.2,1.2),rng.randf_range(half_width.x,half_width.y),P_BLADE,colors[0],colors[1],occl_root*lerpf(0.8,1.2,outer),0.22,flex,rng))

## Low blades spread across the tuft's half-metre spot, so the ground between tufts is
## covered: the sward.
static func _sward(out:Array,rng:RandomNumberGenerator,count:int,keep_plan:Array,inner:float,outer:float,length:Vector2,palette:Callable) -> void:
	for i in range(count):
		var a:=rng.randf()*TAU
		var r:=sqrt(lerpf(inner*inner,outer*outer,rng.randf()))
		var root:=Vector3(cos(a)*r,-0.01,sin(a)*r)
		var colors:Array=palette.call(rng,rng.randf())
		out.append(_strip(colors[2],keep_plan[i] if i<keep_plan.size() else 0,root,Vector3.UP,Vector3(cos(a+rng.randf_range(-1.2,1.2)),0,sin(a+rng.randf_range(-1.2,1.2))),rng.randf_range(length.x,length.y),rng.randf_range(0.25,0.85),rng.randf_range(0.3,0.9),rng.randf_range(-1.0,1.0),rng.randf_range(0.0035,0.0055),P_BLADE,colors[0],colors[1],0.45,0.1,0.55,rng))

## Blades rooted across a patch of meadow, gathered loosely into a few clumps. Each
## level's blades are their own even spread over the patch (a sunflower spiral, turned
## per level), so a coarse level still covers the whole spot; its blades are the bigger.
## groups: blades kept to levels [3, 2, 1, 0].
static func _patch(out:Array,rng:RandomNumberGenerator,groups:Array,radius:float,length:Vector2,lean:Vector2,droop:Vector2,half_width:Vector2,palette:Callable,occl_root:float,flex:float,clumps:int=3) -> void:
	var centres:Array[Vector3]=[]
	for c in range(clumps):
		var a:=rng.randf()*TAU
		centres.append(Vector3(cos(a),0,sin(a))*radius*rng.randf_range(0.15,0.6))
	for g in range(4):
		var n:int=groups[g]
		var turn:=rng.randf()*TAU
		var prominence:float=[1.0,0.9,0.8,0.7][g]
		for i in range(n):
			var r:=radius*sqrt((i+0.5)/n)
			var a:=turn+i*2.39996
			var root:=Vector3(cos(a)*r,0,sin(a)*r)
			var centre:Vector3=centres[rng.randi()%clumps]
			root=root.lerp(centre,rng.randf_range(0.15,0.55))
			root.y=-0.01
			# Blades fan out of their clump, some across it: meadows are tangled.
			var out_dir:=root-centre
			var heading:=Vector3(rng.randf_range(-1,1),0,rng.randf_range(-1,1))
			if out_dir.length()>0.02: heading=heading.normalized().lerp(out_dir.normalized(),0.55)
			if heading.length()<0.05: heading=Vector3.RIGHT
			var colors:Array=palette.call(rng,1.0-prominence)
			var l:=rng.randf_range(length.x,length.y)*lerpf(0.8,1.05,prominence)
			var le:=rng.randf_range(lean.x,lean.y)
			out.append(_strip(colors[2],3-g,root,Vector3.UP,heading,l,le,rng.randf_range(droop.x,droop.y),rng.randf_range(-1.2,1.2),rng.randf_range(half_width.x,half_width.y)*lerpf(0.85,1.1,prominence),P_BLADE,colors[0],colors[1],occl_root*rng.randf_range(0.8,1.2),0.24,flex,rng))

## Dead blades lying flat under the canopy: dark litter that hides the soil near the camera.
static func _thatch(out:Array,rng:RandomNumberGenerator,count:int,radius:float) -> void:
	for i in range(count):
		var a:=rng.randf()*TAU
		var r:=radius*sqrt(rng.randf())
		var h:=rng.randf()*TAU
		var base:=_jitter(C_DEAD_ROOT,rng,0.2)
		out.append(_strip(DRY,0,Vector3(cos(a)*r,-0.005,sin(a)*r),Vector3.UP,Vector3(cos(h),0,sin(h)),rng.randf_range(0.12,0.28),rng.randf_range(1.32,1.5),0.1,rng.randf_range(-0.6,0.6),rng.randf_range(0.006,0.01),P_BLADE,base,base.lerp(C_STRAW,rng.randf_range(0.2,0.6)),0.3,0.3,0.1,rng))

## A stem with a head: returns the stem and the tip's wind weight, heads added by caller.
static func _stem(out:Array,rng:RandomNumberGenerator,keep:int,root:Vector3,height:float,lean:float,half_width:float,base:Color,tip:Color,kind:int=STEM) -> Strip:
	var heading:=Vector3(rng.randf_range(-1,1),0,rng.randf_range(-1,1))
	if heading.length()<0.1: heading=Vector3.RIGHT
	var s:=_strip(kind,keep,root,Vector3.UP,heading,height,lean,rng.randf_range(0.05,0.35),rng.randf_range(-0.5,0.5),half_width,P_STEM,base,tip,0.5,0.25,1.1,rng)
	out.append(s)
	return s

static func _tip_frame(stem:Strip) -> Array:
	var n:=stem.spine.size()
	var tip:=stem.spine[n-1]
	var axis:=(stem.spine[n-1]-stem.spine[n-3]).normalized()
	return [tip,axis,stem.bend[n-1]]

## Two crossed spindles along the stem's top: a spike, panicle or knob.
static func _spindle_head(out:Array,rng:RandomNumberGenerator,keeps:Array,stem:Strip,length:float,half_width:float,base:Color,tip:Color,kind:int=HEAD,droop:float=0.15) -> void:
	var frame:=_tip_frame(stem)
	var axis:Vector3=frame[1]
	var side:=axis.cross(Vector3.UP if absf(axis.y)<0.95 else Vector3.RIGHT).normalized()
	for c in range(2):
		var heading:=side.rotated(axis,c*PI*0.5+rng.randf_range(-0.2,0.2))
		var root:Vector3=frame[0]-axis*length*0.15
		# Leaning ~0 along the axis; the heading only fixes the droop's direction.
		var s:=_strip(kind,keeps[c],root,axis,heading,length,0.0,droop*rng.randf_range(0.5,1.2),0.0,half_width,P_SPINDLE,base,tip,0.9,0.1,0.2,rng)
		out.append(_riding(s,frame[2]))

## Petals round a flower's axis; the first petal may be kept to a coarser level.
static func _flower(out:Array,rng:RandomNumberGenerator,keeps:Array,center:Vector3,axis:Vector3,petals:int,length:float,half_width:float,cup:float,color:Color,host_bend:float,kind:int=PETAL) -> void:
	var ref:=axis.cross(Vector3.RIGHT if absf(axis.x)<0.9 else Vector3.FORWARD).normalized()
	var turn:=rng.randf()*TAU
	for k in range(petals):
		var heading:=ref.rotated(axis,turn+k*TAU/petals+rng.randf_range(-0.12,0.12))
		var s:=_strip(kind,keeps[k] if k<keeps.size() else 0,center,axis,heading,length*rng.randf_range(0.9,1.1),cup,rng.randf_range(0.1,0.35),rng.randf_range(-0.3,0.3),half_width,P_PETAL,_jitter(color,rng,0.05)*0.75,_jitter(color,rng,0.05),0.85,0.05,0.2,rng)
		out.append(_riding(s,host_bend))

static func _keeps(counts:Array) -> Array:
	## [n3, n2, n1] -> a plan: n3 threes, n2 twos, n1 ones.
	var plan:=[]
	for level in [3,2,1]:
		for i in range(counts[3-level]): plan.append(level)
	return plan

static func _green_palette(dry_share:float,yellow_share:float) -> Callable:
	return func(rng:RandomNumberGenerator,rank:float) -> Array:
		var roll:=rng.randf()
		if roll<dry_share: return [_jitter(C_DEAD_ROOT,rng,0.15),_jitter(C_STRAW_TIP,rng,0.12),DRY]
		if roll<dry_share+yellow_share: return [_jitter(C_GREEN,rng,0.12),_jitter(C_YELLOW_TIP,rng,0.12),BLADE]
		return [_jitter(C_ROOT.lerp(C_GREEN,0.55),rng,0.12),_jitter(C_GREEN_TIP.lerp(C_GREEN,rng.randf()*0.4),rng,0.1),BLADE]

static func _build(variant:int) -> Array:
	var rng:=RandomNumberGenerator.new()
	rng.seed=0x6752415353+variant*7919
	var out:Array=[]
	# Tufts stand a third of a metre apart (grass_field.gd), so each covers a patch about
	# half a metre across and its neighbours fill the rest.
	var r:=0.27
	match variant:
		0: # Fine meadow grass: a tangled patch of arching blades over dead litter.
			_patch(out,rng,[4,8,20,20],r,Vector2(0.16,0.46),Vector2(0.15,0.95),Vector2(0.3,1.3),Vector2(0.006,0.009),_green_palette(0.08,0.2),0.3,1.0)
			_thatch(out,rng,6,r)
			_sward(out,rng,6,[],0.08,r+0.04,Vector2(0.07,0.15),_green_palette(0.06,0.12))
		1: # Mixed meadow: more yellowing and dry blades, a few ryegrass spikes.
			_patch(out,rng,[4,6,15,19],r,Vector2(0.15,0.42),Vector2(0.2,1.05),Vector2(0.35,1.4),Vector2(0.006,0.009),_green_palette(0.18,0.3),0.32,1.0)
			for k in range(3):
				var stem:=_stem(out,rng,2 if k<1 else 1,_golden(k,rng)*0.1,rng.randf_range(0.36,0.55),rng.randf_range(0.05,0.3),0.0024,C_GREEN,C_STRAW.lerp(C_GREEN,0.5))
				_spindle_head(out,rng,[2,1] if k<1 else [1,0],stem,rng.randf_range(0.08,0.12),0.006,C_GREEN.lerp(C_STRAW,0.4),C_STRAW_TIP.lerp(C_GREEN_TIP,0.5))
			_thatch(out,rng,6,r)
			_sward(out,rng,5,[],0.08,r+0.04,Vector2(0.06,0.14),_green_palette(0.12,0.2))
		2: # Tussock: long, fine, arching blades over a skirt of dead straw; airy panicles.
			var dark:=func(rng2:RandomNumberGenerator,rank:float) -> Array:
				if rng2.randf()<lerpf(0.12,0.45,rank): return [_jitter(C_DEAD_ROOT,rng2,0.15),_jitter(C_STRAW,rng2,0.15),DRY]
				return [_jitter(C_ROOT,rng2,0.1),_jitter(C_DARK_TIP.lerp(C_DARK,rng2.randf()*0.5),rng2,0.1),BLADE]
			_clump(out,rng,52,_keeps([4,7,15]),0.09,Vector2(0.30,0.66),Vector2(0.2,0.9),Vector2(0.7,1.8),Vector2(0.0045,0.0065),dark,0.22,1.1)
			for k in range(4):
				var stem:=_stem(out,rng,2 if k<1 else 1,_golden(k,rng)*0.04,rng.randf_range(0.55,0.82),rng.randf_range(0.08,0.35),0.0018,C_DARK,C_PANICLE)
				_spindle_head(out,rng,[1 if k<2 else 0,0],stem,rng.randf_range(0.12,0.18),0.012,C_PANICLE,C_PANICLE.lightened(0.15),HEAD,0.3)
		3: # Dry straw: pale blades, many lodged flat, green shoots coming through.
			var straw:=func(rng2:RandomNumberGenerator,rank:float) -> Array:
				if rng2.randf()<0.68: return [_jitter(C_STRAW,rng2,0.15),_jitter(C_STRAW_TIP,rng2,0.12),DRY]
				return [_jitter(C_GREEN,rng2,0.12),_jitter(C_YELLOW_TIP,rng2,0.12),BLADE]
			_patch(out,rng,[4,8,20,16],r+0.02,Vector2(0.18,0.48),Vector2(0.4,1.35),Vector2(0.3,1.2),Vector2(0.006,0.009),straw,0.35,0.8)
			for k in range(3):
				_stem(out,rng,0,_golden(k,rng)*0.1,rng.randf_range(0.3,0.5),rng.randf_range(0.5,1.2),0.0025,C_STRAW,C_STRAW_TIP,DRY)
			_thatch(out,rng,8,r)
			_sward(out,rng,5,[],0.08,r+0.04,Vector2(0.05,0.12),_green_palette(0.45,0.2))
		4: # Seeding grass: soft blades under many stems of pinkish-buff panicles.
			_patch(out,rng,[4,6,11,11],r,Vector2(0.16,0.40),Vector2(0.2,0.95),Vector2(0.4,1.3),Vector2(0.006,0.009),_green_palette(0.10,0.25),0.32,1.0)
			for k in range(7):
				var level:=2 if k<1 else (1 if k<4 else 0)
				var stem:=_stem(out,rng,level,_golden(k,rng)*0.09,rng.randf_range(0.48,0.82),rng.randf_range(0.05,0.35),0.0022,C_GREEN,C_STRAW)
				_spindle_head(out,rng,[level,1 if k<3 else 0],stem,rng.randf_range(0.07,0.11),0.0105,C_SEED.darkened(0.15),C_SEED,HEAD,0.25)
			_thatch(out,rng,5,r)
			_sward(out,rng,6,[],0.08,r+0.03,Vector2(0.05,0.13),_green_palette(0.08,0.15))
		5: # Buttercups: glossy yellow cups on stems above the grass, lobed leaves below.
			_patch(out,rng,[4,4,10,12],r,Vector2(0.15,0.38),Vector2(0.15,0.9),Vector2(0.3,1.2),Vector2(0.006,0.009),_green_palette(0.06,0.15),0.3,1.0)
			for k in range(4):
				var leaf_heading:=_golden(k+3,rng)
				out.append(_strip(LEAF,0,leaf_heading*0.05,Vector3.UP,leaf_heading,rng.randf_range(0.06,0.09),rng.randf_range(0.9,1.25),0.3,rng.randf_range(-0.4,0.4),rng.randf_range(0.014,0.02),P_OVATE,_jitter(C_DARK,rng,0.1),_jitter(C_DARK_TIP,rng,0.1),0.6,0.08,0.4,rng))
			for k in range(4):
				var stem:=_stem(out,rng,2 if k<2 else 1,_golden(k,rng)*0.1,rng.randf_range(0.26,0.48),rng.randf_range(0.05,0.35),0.0024,C_GREEN,C_GREEN_TIP)
				var frame:=_tip_frame(stem)
				_flower(out,rng,[2,1,1,0,0] if k<2 else [1,1,0,0,0],frame[0],frame[1].lerp(Vector3.UP,0.5).normalized(),5,rng.randf_range(0.014,0.018),0.009,rng.randf_range(0.7,0.95),C_BUTTERCUP,frame[2])
			_thatch(out,rng,4,r)
			_sward(out,rng,2,[],0.08,r+0.03,Vector2(0.05,0.12),_green_palette(0.05,0.1))
		6: # Knapweed: stiff stems, dark knobs crowned with purple florets.
			_patch(out,rng,[4,4,11,11],r,Vector2(0.15,0.40),Vector2(0.15,0.9),Vector2(0.3,1.2),Vector2(0.006,0.009),_green_palette(0.12,0.2),0.3,1.0)
			for k in range(3):
				var stem:=_stem(out,rng,2 if k<2 else 1,_golden(k,rng)*0.09,rng.randf_range(0.34,0.58),rng.randf_range(0.03,0.25),0.003,C_DARK,C_BRACT)
				_spindle_head(out,rng,[1 if k<2 else 0,0],stem,0.022,0.009,C_BRACT,C_BRACT.lightened(0.1),BRACT,0.0)
				var frame:=_tip_frame(stem)
				_flower(out,rng,[2,1,1,0,0] if k<2 else [1,1,0,0,0],frame[0]+frame[1]*0.012,frame[1],5,rng.randf_range(0.018,0.025),0.0036,rng.randf_range(0.2,0.55),C_KNAPWEED,frame[2])
			for k in range(4):
				var h:=_golden(k+5,rng)
				out.append(_strip(LEAF,0,h*0.05,Vector3.UP,h,rng.randf_range(0.08,0.13),rng.randf_range(0.5,0.9),0.5,0.3,0.006,P_LEAF,_jitter(C_DARK,rng,0.1),_jitter(C_DARK_TIP,rng,0.1),0.6,0.12,0.6,rng))
			_thatch(out,rng,3,r)
			_sward(out,rng,3,[],0.08,r+0.03,Vector2(0.05,0.12),_green_palette(0.1,0.15))
		7: # Clover sward: short grass, trefoil leaves and white flower heads, low.
			_patch(out,rng,[2,4,8,10],r+0.03,Vector2(0.06,0.14),Vector2(0.25,0.9),Vector2(0.3,0.9),Vector2(0.005,0.007),_green_palette(0.04,0.1),0.45,0.55)
			for k in range(7):
				var a:=rng.randf()*TAU
				var d:=sqrt(rng.randf())*0.24
				var top:=Vector3(cos(a)*d,rng.randf_range(0.03,0.07),sin(a)*d)
				var turn:=rng.randf()*TAU
				for f in range(3):
					var h:=Vector3(cos(turn+f*TAU/3),0,sin(turn+f*TAU/3))
					var level:=(2 if k<2 and f==0 else (1 if k<4 else 0))
					out.append(_strip(LEAF,level,top,Vector3.UP,h,rng.randf_range(0.016,0.021),rng.randf_range(1.25,1.45),-0.2,0.0,0.0105,P_LEAFLET,_jitter(C_CLOVER,rng,0.12),_jitter(C_CLOVER.lightened(0.12),rng,0.12),0.7,0.06,0.25,rng))
			for k in range(3):
				var stem:=_stem(out,rng,2 if k<1 else 1,Vector3(rng.randf_range(-0.2,0.2),0,rng.randf_range(-0.2,0.2)),rng.randf_range(0.08,0.14),rng.randf_range(0.0,0.3),0.0016,C_CLOVER,C_CLOVER)
				var frame:=_tip_frame(stem)
				for c in range(3):
					var side:=Vector3(cos(c*PI/3),0,sin(c*PI/3))
					var s:=_strip(PETAL,(2 if k<1 and c==0 else (1 if c==0 else 0)),frame[0]-Vector3(0,0.008,0),Vector3.UP,side,0.017,0.0,0.0,0.0,0.0085,P_SPINDLE,C_CLOVER_FLOWER.darkened(0.25),C_CLOVER_FLOWER,0.9,0.05,0.2,rng)
					out.append(_riding(s,frame[2]))
		8: # Short sward: dense grazed turf with ribwort plantain rosettes and a spike.
			_patch(out,rng,[4,8,15,25],r+0.03,Vector2(0.07,0.18),Vector2(0.2,0.9),Vector2(0.3,0.9),Vector2(0.005,0.0075),func(rng2:RandomNumberGenerator,rank:float) -> Array:
				if rng2.randf()<0.06: return [_jitter(C_DEAD_ROOT,rng2,0.1),_jitter(C_STRAW,rng2,0.1),DRY]
				return [_jitter(C_ROOT.lerp(C_FRESH,0.5),rng2,0.1),_jitter(C_FRESH_TIP,rng2,0.12),BLADE],0.45,0.55)
			for k in range(3):
				var h:=_golden(k,rng)
				out.append(_strip(LEAF,1,h*0.03,Vector3.UP,h,rng.randf_range(0.11,0.18),rng.randf_range(0.9,1.25),0.3,rng.randf_range(-0.3,0.3),rng.randf_range(0.009,0.012),P_LEAF,_jitter(C_PLANTAIN,rng,0.1),_jitter(C_PLANTAIN.lightened(0.15),rng,0.1),0.55,0.06,0.3,rng))
			var spike:=_stem(out,rng,1,_golden(4,rng)*0.04,rng.randf_range(0.2,0.34),rng.randf_range(0.05,0.3),0.0016,C_PLANTAIN,C_PLANTAIN)
			_spindle_head(out,rng,[1,0],spike,0.024,0.0065,C_PLANTAIN_HEAD,C_PLANTAIN_HEAD.lightened(0.1),HEAD,0.0)
			_thatch(out,rng,6,r)
		9: # Soft rush: stiff, upright, dark stems with brown flower clusters.
			for i in range(58):
				var heading:=_golden(i,rng)
				var d:=0.09*sqrt(rng.randf())
				var level:=3 if i<4 else (2 if i<11 else (1 if i<29 else 0))
				var dead:=rng.randf()<0.12
				var tip:=_jitter(C_STRAW if dead else C_RUSH_TIP,rng,0.1)
				out.append(_strip(RUSH,level,heading*d+Vector3(0,-0.01,0),Vector3.UP,heading,rng.randf_range(0.45,0.92)*lerpf(1.0,0.75,float(i)/58.0),rng.randf_range(0.0,0.28)+d*1.5,rng.randf_range(0.05,0.35),0.0,rng.randf_range(0.0032,0.0042),P_STEM,_jitter(C_RUSH,rng,0.1),tip,0.3,0.25,0.55,rng))
			for k in range(4):
				var host:Strip=out[k*5+2]
				var at:=host.spine[11]
				var h:=Vector3(host.side[11].x,0.6,host.side[11].z).normalized()
				var s:=_strip(HEAD,2 if k<1 else (1 if k<2 else 0),at,h,h.cross(Vector3.UP),0.028,0.0,0.3,0.0,0.009,P_SPINDLE,C_RUSH_FLOWER.darkened(0.2),C_RUSH_FLOWER,0.8,0.05,0.2,rng)
				out.append(_riding(s,host.bend[11]))
		10: # Oxeye daisies: white rays round a yellow disc, on tall stems above the grass.
			_patch(out,rng,[2,2,5,6],r,Vector2(0.15,0.4),Vector2(0.15,0.9),Vector2(0.3,1.2),Vector2(0.006,0.009),_green_palette(0.06,0.15),0.3,1.0)
			_basal_leaves(out,rng,2,Vector2(0.06,0.09),0.012,P_OVATE)
			for k in range(4):
				var stem:=_stem(out,rng,maxi(3-k,0),_golden(k,rng)*0.12,rng.randf_range(0.34,0.6),rng.randf_range(0.05,0.3),0.0022,C_GREEN,C_GREEN_TIP)
				var frame:=_tip_frame(stem)
				var face:Vector3=frame[1].lerp(Vector3.UP,0.6).normalized()
				_flower(out,rng,[[3,2,2,1,1,0,0],[2,1,1,1,0,0,0],[1,1,0,0,0,0,0],[1,0,0,0,0,0,0]][k],frame[0],face,7,rng.randf_range(0.03,0.045),0.011,rng.randf_range(1.3,1.45),C_DAISY,frame[2])
				_spindle_head(out,rng,[1 if k==0 else 0,0],stem,0.012,0.011,C_DAISY_DISC.darkened(0.25),C_DAISY_DISC,HEAD,0.0)
		11: # Red campion: five notched pink-magenta petals above a dark calyx.
			_patch(out,rng,[1,2,4,4],r,Vector2(0.15,0.42),Vector2(0.15,0.9),Vector2(0.3,1.2),Vector2(0.006,0.009),_green_palette(0.05,0.12),0.3,1.0)
			_basal_leaves(out,rng,2,Vector2(0.07,0.11),0.014,P_OVATE)
			for k in range(5):
				var stem:=_stem(out,rng,maxi(3-k,0),_golden(k,rng)*0.12,rng.randf_range(0.4,0.62),rng.randf_range(0.05,0.35),0.0024,C_DARK,C_CALYX.lerp(C_DARK,0.5))
				_spindle_head(out,rng,[1 if k==0 else 0,0],stem,0.016,0.0055,C_CALYX.darkened(0.2),C_CALYX,BRACT,0.0)
				var frame:=_tip_frame(stem)
				_flower(out,rng,[[3,2,1,1,0],[2,1,1,0,0],[1,1,0,0,0],[1,0,0,0,0],[0,0,0,0,0]][k],frame[0]+frame[1]*0.012,frame[1].lerp(Vector3.UP,0.4).normalized(),5,rng.randf_range(0.022,0.027),0.013,rng.randf_range(1.1,1.3),C_CAMPION,frame[2])
		12: # Harebells: pale blue bells nodding from wiry stems in fine grass.
			_patch(out,rng,[2,3,8,12],r,Vector2(0.13,0.36),Vector2(0.15,0.9),Vector2(0.3,1.2),Vector2(0.005,0.008),_green_palette(0.1,0.2),0.3,1.0)
			_thatch(out,rng,2,r)
			for k in range(4):
				var stem:=_stem(out,rng,maxi(3-k,0),_golden(k,rng)*0.11,rng.randf_range(0.22,0.38),rng.randf_range(0.1,0.4),0.0012,C_GREEN,C_GREEN_TIP)
				var frame:=_tip_frame(stem)
				var tip_axis:Vector3=frame[1]
				var out_dir:=Vector3(tip_axis.x,0,tip_axis.z)
				var hang:=(out_dir.normalized()*0.4+Vector3.DOWN).normalized() if out_dir.length()>0.01 else Vector3.DOWN
				_flower(out,rng,[[3,2,1,1,0],[2,1,1,0,0],[1,1,0,0,0],[0,0,0,0,0]][k],frame[0],hang,5,rng.randf_range(0.019,0.026),0.0085,rng.randf_range(1.05,1.25),C_HAREBELL,frame[2])
		13: # Yarrow: flat off-white heads over feathery leaves.
			_patch(out,rng,[2,3,8,10],r,Vector2(0.14,0.38),Vector2(0.15,0.9),Vector2(0.3,1.2),Vector2(0.006,0.009),_green_palette(0.12,0.2),0.3,1.0)
			for k in range(4):
				var h:=_golden(k+4,rng)
				out.append(_strip(LEAF,0,h*0.04,Vector3.UP,h,rng.randf_range(0.1,0.15),rng.randf_range(0.5,0.9),0.4,0.2,0.0045,P_LEAF,_jitter(C_FERN_LEAF,rng,0.1),_jitter(C_FERN_LEAF.lightened(0.2),rng,0.1),0.6,0.1,0.5,rng))
			for k in range(3):
				var stem:=_stem(out,rng,3-k,_golden(k,rng)*0.1,rng.randf_range(0.32,0.52),rng.randf_range(0.05,0.3),0.0024,C_GREEN,C_GREEN.lerp(C_STRAW,0.3))
				var frame:=_tip_frame(stem)
				_flower(out,rng,[[3,2,1,1,1,0,0],[2,1,1,1,0,0,0],[1,1,0,0,0,0,0]][k],frame[0],Vector3.UP,7,rng.randf_range(0.028,0.034),0.018,rng.randf_range(1.4,1.52),C_YARROW,frame[2])
		14: # Bird's-foot trefoil: low sprawl of small yellow pea-flowers in short turf.
			_patch(out,rng,[2,4,8,12],r+0.02,Vector2(0.07,0.2),Vector2(0.2,0.9),Vector2(0.3,1.0),Vector2(0.005,0.0075),_green_palette(0.05,0.12),0.4,0.7)
			for k in range(4):
				var h:=_golden(k+6,rng)
				out.append(_strip(LEAF,0,h*0.06,Vector3.UP,h,rng.randf_range(0.04,0.07),rng.randf_range(1.0,1.3),0.2,0.0,0.007,P_LEAFLET,_jitter(C_CLOVER,rng,0.12),_jitter(C_CLOVER.lightened(0.12),rng,0.12),0.7,0.06,0.3,rng))
			for k in range(4):
				var stem:=_stem(out,rng,[3,2,1,1][k],_golden(k,rng)*0.13,rng.randf_range(0.16,0.24),rng.randf_range(0.2,0.5),0.0016,C_CLOVER,C_CLOVER)
				var frame:=_tip_frame(stem)
				_flower(out,rng,[[3,2,1,0],[2,1,0,0],[1,1,0,0],[1,0,0,0]][k],frame[0],frame[1].lerp(Vector3.UP,0.5).normalized(),4,rng.randf_range(0.017,0.02),0.011,rng.randf_range(0.6,0.9),C_TREFOIL,frame[2])
		15: # Field poppies: wide scarlet cups with dark eyes, and a nodding bud.
			_patch(out,rng,[2,3,6,8],r,Vector2(0.15,0.4),Vector2(0.15,0.9),Vector2(0.3,1.2),Vector2(0.006,0.009),_green_palette(0.1,0.2),0.3,1.0)
			_thatch(out,rng,3,r)
			_sward(out,rng,3,[],0.08,r+0.03,Vector2(0.05,0.12),_green_palette(0.08,0.12))
			_basal_leaves(out,rng,2,Vector2(0.07,0.1),0.012,P_LEAF)
			for k in range(3):
				var stem:=_stem(out,rng,3-k,_golden(k,rng)*0.12,rng.randf_range(0.34,0.6),rng.randf_range(0.05,0.3),0.0022,C_GREEN,C_GREEN_TIP)
				var frame:=_tip_frame(stem)
				_flower(out,rng,[[3,2,1,1],[2,1,1,0],[1,1,0,0]][k],frame[0],frame[1].lerp(Vector3.UP,0.6).normalized(),4,rng.randf_range(0.045,0.065),0.036,rng.randf_range(0.75,0.95),C_POPPY,frame[2])
				_spindle_head(out,rng,[1 if k==0 else 0,0],stem,0.012,0.008,C_POPPY_EYE,C_POPPY_EYE.lightened(0.1),HEAD,0.0)
			var bud:=_stem(out,rng,1,_golden(2,rng)*0.1,rng.randf_range(0.28,0.42),rng.randf_range(0.2,0.5),0.002,C_GREEN,C_GREEN_TIP)
			_spindle_head(out,rng,[1,0],bud,0.02,0.008,C_BUD,C_BUD.lightened(0.15),BRACT,0.9)
		16: # Rosebay willowherb: a stand of tall stems, little grass between them. The top of
			# each is a spike of magenta flowers, each on its own side of the stem and facing
			# out, dark buds above them, narrow leaves up the stem. (Three petals a flower: at
			# a few pixels it is a dot either way, and the strips go to a denser spike.)
			_patch(out,rng,[1,1,1,1],r,Vector2(0.15,0.4),Vector2(0.15,0.9),Vector2(0.3,1.2),Vector2(0.006,0.009),_green_palette(0.08,0.15),0.3,1.0)
			# Levels kept, by stem and flower (lowest first): the open flowers low on the spike
			# last longest, so far off a drift is still magenta points on stalks.
			var spikes:=[[[3,2,1],[3,2,1],[2,1,1],[1,1,0],[1,0,0]],[[2,2,1],[2,1,1],[1,1,0],[1,0,0],[0,0,0]],[[1,1,1],[1,0,0],[1,0,0],[0,0,0],[0,0,0]]]
			for k in range(3):
				var stem:=_stem(out,rng,[3,2,1][k],_golden(k,rng)*0.1,rng.randf_range(0.8,1.1),rng.randf_range(0.02,0.1),0.004,C_GREEN,C_GREEN.lerp(C_WILLOWHERB,0.4))
				var frame:=_tip_frame(stem)
				var axis:Vector3=frame[1]
				var side:=axis.cross(Vector3.RIGHT if absf(axis.x)<0.9 else Vector3.FORWARD).normalized()
				var turn:=rng.randf()*TAU
				for f in range(5):
					var out_dir:=side.rotated(axis,turn+f*2.39996)
					var at:Vector3=frame[0]-axis*(0.3-f*0.05)+out_dir*0.015
					var tone:=C_WILLOWHERB.lerp(C_WILLOWHERB.darkened(0.2),float(f)/4.0)*rng.randf_range(0.9,1.1)
					_flower(out,rng,spikes[k][f],at,(axis*0.55+out_dir*0.8).normalized(),3,rng.randf_range(0.017,0.021)*lerpf(1.0,0.75,float(f)/4.0),0.011,rng.randf_range(0.8,1.15),tone,frame[2])
				_spindle_head(out,rng,[0,0],stem,0.07,0.006,C_WILLOWHERB.darkened(0.55),C_WILLOWHERB.darkened(0.3),BRACT,0.1)
				for l in range(2):
					var h:=_golden(k*2+l+7,rng)
					out.append(_strip(LEAF,0,stem.spine[3+l*3],h.lerp(Vector3.UP,0.35).normalized(),h,rng.randf_range(0.1,0.14),rng.randf_range(0.6,1.0),0.4,0.2,0.007,P_LEAF,_jitter(C_DARK,rng,0.1),_jitter(C_DARK_TIP,rng,0.1),0.6,0.1,0.5,rng))
		17: # Wild carrot: flat, lacy white umbels on tall stems over feathery leaves.
			_patch(out,rng,[1,2,5,6],r,Vector2(0.15,0.4),Vector2(0.15,0.9),Vector2(0.3,1.2),Vector2(0.006,0.009),_green_palette(0.06,0.15),0.3,1.0)
			var umbels:=[[3,2,1,1,0,0,0,0,0],[2,1,1,0,0,0,0,0,0],[1,1,0,0,0,0,0,0,0]]
			for k in range(3):
				var stem:=_stem(out,rng,[3,2,1][k],_golden(k,rng)*0.1,rng.randf_range(0.6,0.95),rng.randf_range(0.05,0.25),0.0028,C_GREEN,C_GREEN_TIP)
				var frame:=_tip_frame(stem)
				_flower(out,rng,umbels[k],frame[0],Vector3.UP,9,rng.randf_range(0.03,0.042),0.02,rng.randf_range(1.45,1.55),C_UMBEL,frame[2])
			for k in range(4):
				var h:=_golden(k+4,rng)
				out.append(_strip(LEAF,0,h*0.04,Vector3.UP,h,rng.randf_range(0.12,0.18),rng.randf_range(0.5,0.9),0.5,0.2,0.005,P_LEAF,_jitter(C_FERN_LEAF,rng,0.1),_jitter(C_FERN_LEAF.lightened(0.2),rng,0.1),0.6,0.1,0.5,rng))
		18: # Ragwort: flat-topped clusters, a hand across, of small golden daisies on stiff stems.
			_patch(out,rng,[1,2,3,4],r,Vector2(0.15,0.4),Vector2(0.15,0.9),Vector2(0.3,1.2),Vector2(0.006,0.009),_green_palette(0.1,0.18),0.3,1.0)
			var heads:=[[[3,3,1,1],[2,2,1,0],[2,1,1,0],[1,1,0,0],[1,1,0,0],[1,0,0,0]],[[2,2,1,0],[1,1,0,0],[1,0,0,0],[1,0,0,0],[0,0,0,0],[0,0,0,0]]]
			for k in range(2):
				var stem:=_stem(out,rng,[3,2][k],_golden(k,rng)*0.1,rng.randf_range(0.6,0.95),rng.randf_range(0.03,0.2),0.0045,C_DARK,C_GREEN)
				var frame:=_tip_frame(stem)
				var turn:=rng.randf()*TAU
				for h in range(6):
					var a:=turn+h*2.39996
					var spread:=Vector3(cos(a),0.0,sin(a))
					var off:=spread*0.055*sqrt((h+0.5)/6.0)+Vector3(0.0,rng.randf_range(-0.015,0.01),0.0)
					# The outer heads tip outward, so from the side a corymb shows faces, not edges.
					var face:=Vector3.UP.lerp(spread,rng.randf_range(0.15,0.4)*sqrt((h+0.5)/6.0)*2.0).normalized()
					_flower(out,rng,heads[k][h],frame[0]+off,face,4,rng.randf_range(0.017,0.02),0.009,rng.randf_range(1.3,1.45),C_RAGWORT*rng.randf_range(0.92,1.06),frame[2])
			_basal_leaves(out,rng,2,Vector2(0.07,0.1),0.012,P_LEAF)
		19: # Autumn hawkbit: single yellow heads on thin, wiry stems, a rosette below.
			_patch(out,rng,[2,3,8,10],r,Vector2(0.14,0.38),Vector2(0.15,0.9),Vector2(0.3,1.2),Vector2(0.005,0.008),_green_palette(0.08,0.15),0.3,1.0)
			_basal_leaves(out,rng,3,Vector2(0.05,0.08),0.01,P_LEAF)
			for k in range(2):
				var stem:=_stem(out,rng,[3,1][k],_golden(k,rng)*0.12,rng.randf_range(0.25,0.45),rng.randf_range(0.1,0.4),0.0018,C_DARK,C_GREEN)
				var frame:=_tip_frame(stem)
				_flower(out,rng,[[3,2,1,1,0,0,0,0,0,0],[1,1,0,0,0,0,0,0,0,0]][k],frame[0],frame[1].lerp(Vector3.UP,0.6).normalized(),10,rng.randf_range(0.014,0.017),0.0035,rng.randf_range(1.3,1.45),C_HAWKBIT,frame[2])
	return out

## Leaves at a flower's foot, lying out low from the centre.
static func _basal_leaves(out:Array,rng:RandomNumberGenerator,count:int,length:Vector2,half_width:float,profile:int) -> void:
	for k in range(count):
		var h:=_golden(k+3,rng)
		out.append(_strip(LEAF,0,h*0.04,Vector3.UP,h,rng.randf_range(length.x,length.y),rng.randf_range(0.9,1.25),0.3,rng.randf_range(-0.4,0.4),half_width,profile,_jitter(C_DARK,rng,0.1),_jitter(C_DARK_TIP,rng,0.1),0.6,0.08,0.4,rng))
