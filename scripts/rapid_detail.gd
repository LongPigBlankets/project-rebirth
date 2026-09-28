extends RefCounted
## A quarter-metre water surface over one rapid of the western river, drawn over the
## 2 m water field (docs/western-river.md, "The detailed rapid"). The field can only tilt
## the water down a drop. This carries what makes a rapid read as one: the surface
## drawing down to a glassy lip, a tongue of fast water through the deepest line, the
## steep face, a white band where the drop lands in the pool below, standing waves that
## shrink downstream, and water heaping up on each boulder's upstream face with a dip
## and a wake behind it. Whitewater is tied to those shapes rather than painted on.
## Presentation only: gameplay keeps the field's levels.
const RiverCourse=preload("res://scripts/river_course.gd")
const WaterField=preload("res://scripts/water_field.gd")
const CELL:=0.25
const G:=9.81
## Speed (m/s) where the standing waves stand: they sit 2πv²/g apart, 3.1 m here.
const WAVE_SPEED:=2.2
## How far the surface draws down before the brink (about 30% of the critical depth).
const DRAWDOWN:=0.14

var rect:Rect2
var texels:Vector2i
var height:=PackedFloat32Array()
var aeration:=PackedFloat32Array()
var flow:=PackedVector2Array()
var texture:ImageTexture
var boulders:Array[Vector4]=[]
## The rapid: start z, length and drop (m); the foot (z) where the drop meets the pool.
var rapid:Vector3
var foot:=0.0
## The deepest line through the lip (world x), which the tongue follows.
var thalweg_x:=0.0
var wavelength:=0.0
var _noise:=FastNoiseLite.new()

## Bakes the surface over `for_rapid` (start z, length, drop) from the terrain's bed,
## boulders and water field.
static func build(terrain,for_rapid:Vector3):
	var detail=load("res://scripts/rapid_detail.gd").new()
	detail._bake(terrain,for_rapid)
	return detail

func _bake(terrain,for_rapid:Vector3) -> void:
	rapid=for_rapid
	foot=rapid.x+rapid.y
	wavelength=TAU*WAVE_SPEED*WAVE_SPEED/G
	_noise.seed=41903
	_noise.frequency=0.9
	_noise.fractal_octaves=3
	# The patch: from a few metres above the lip to the end of the wave train, three
	# metres past each bank, on whole metres so it meets the 1 m water mesh.
	var z0:=floorf(rapid.x-5.0)
	var z1:=ceilf(foot+13.0)
	var x0:=INF
	var x1:=-INF
	var z:=z0
	while z<=z1:
		var centre:=RiverCourse.west_centre(z)
		var half:=RiverCourse.west_half_width(z)
		x0=minf(x0,centre-half-3.0)
		x1=maxf(x1,centre+half+3.0)
		z+=1.0
	rect=Rect2(floorf(x0),z0,ceilf(x1)-floorf(x0),z1-z0)
	texels=Vector2i(roundi(rect.size.x/CELL)+1,roundi(rect.size.y/CELL)+1)
	thalweg_x=terrain.west_tongue_x(rapid.x+0.5)
	for boulder in terrain.west_boulders:
		if rect.grow(1.0).has_point(Vector2(boulder.x,boulder.y)): boulders.append(boulder)
	height.resize(texels.x*texels.y)
	aeration.resize(texels.x*texels.y)
	flow.resize(texels.x*texels.y)
	for j in range(texels.y):
		for i in range(texels.x):
			var p:=rect.position+Vector2(i,j)*CELL
			var k:=j*texels.x+i
			var sample:=_surface(p)
			height[k]=sample.x
			aeration[k]=sample.y
			flow[k]=Vector2(sample.z,sample.w)
	var image:=Image.create(texels.x,texels.y,false,Image.FORMAT_RGBAH)
	for j in range(texels.y):
		for i in range(texels.x):
			var k:=j*texels.x+i
			image.set_pixel(i,j,Color(height[k],aeration[k],flow[k].x,flow[k].y))
	texture=ImageTexture.create_from_image(image)

## Height (m), aeration (0-1) and current (m/s, x and z) at a world point.
func _surface(p:Vector2) -> Vector4:
	var x:=p.x
	var z:=p.y
	var centre:=RiverCourse.west_centre(z)
	var half:=RiverCourse.west_half_width(z)
	var across:=(x-centre)/half
	var top:=RiverCourse.west_level(rapid.x)
	var drop:=top-RiverCourse.west_level(foot)
	var lip:=rapid.x+0.4
	var bank:=1.0-smoothstep(0.8,1.02,absf(across))
	var rough:=_noise.get_noise_2d(x*1.1,z*1.1)*0.5+0.5
	# The tongue: fast, unbroken water along the deepest line, narrowing into a V down
	# the face and opening out again into the wave train.
	var tongue_width:=lerpf(2.6,1.1,smoothstep(rapid.x-1.0,foot,z))
	tongue_width=lerpf(tongue_width,1.8,smoothstep(foot,foot+6.0,z))
	var tongue:=exp(-pow((x-thalweg_x)/tongue_width,2.0))
	# The profile: pool, a drawdown to the brink, a face that steepens toward the foot,
	# then the pool below.
	var h:=RiverCourse.west_level(z)
	var descent:=0.0
	if z>rapid.x-2.5 and z<foot:
		var fall:=clampf((z-lip)/(foot-lip),0.0,1.0)
		h=top-DRAWDOWN*smoothstep(rapid.x-2.5,lip,z)-(drop-DRAWDOWN)*pow(fall,1.8)
		h-=0.07*tongue*smoothstep(rapid.x-2.0,rapid.x+0.5,z)*(1.0-smoothstep(rapid.x+rapid.y*0.6,foot,z))
		descent=top-h
	# Where the drop lands: a dip at the toe, a boil just below, then standing waves
	# whose crests bend back toward the banks and shrink downstream.
	var after:=z-foot
	var relief:=-0.10*exp(-pow(after/0.45,2.0))+0.16*exp(-pow((after-1.5)/0.9,2.0))
	var wave_line:=exp(-pow((x-thalweg_x)/2.4,2.0))
	var amplitude:=0.15*exp(-maxf(after-2.4,0.0)/5.0)*smoothstep(1.6,2.8,after)*(1.0-smoothstep(12.0,15.0,after))*(0.45+0.55*wave_line)
	var bend:=0.9*pow((x-thalweg_x)/half,2.0)*half*0.5
	var crest_phase:=TAU*(after-2.4-bend+0.25*_noise.get_noise_1d(x*0.7+40.0))/wavelength
	var wave:=amplitude*sin(crest_phase)
	relief+=wave
	# Eddies along the banks below the drop: slack water turning back upstream.
	var eddy:=smoothstep(0.62,0.85,absf(across))*smoothstep(0.3,1.2,after)*(1.0-smoothstep(7.0,10.0,after))
	relief-=0.04*eddy
	h+=relief*bank
	# Current along the channel: slow in the pool, accelerating to the lip, faster still
	# down the face, slowed through the white band, then easing into the pool.
	var pool_speed:=0.6
	var speed:=lerpf(pool_speed,2.0,smoothstep(rapid.x-3.0,lip,z))
	# Down the face the water gains most of the speed of its fall (friction takes the rest).
	if descent>0.0: speed=minf(sqrt(4.0+2.0*G*maxf(descent-DRAWDOWN,0.0)*0.6),4.0)
	if after>=0.0: speed=lerpf(lerpf(3.4,1.8,smoothstep(0.0,3.0,after)),pool_speed,smoothstep(3.0,14.0,after))
	speed*=lerpf(0.7,1.15,tongue)*lerpf(0.5,1.0,bank)
	var direction:=Vector2((RiverCourse.west_centre(z+1.0)-RiverCourse.west_centre(z-1.0))*0.5,1.0).normalized()
	# Water converges into the tongue above the lip and spreads out below the foot.
	var converge:=clampf((thalweg_x-x)*0.12,-0.35,0.35)*smoothstep(rapid.x-3.0,rapid.x,z)*(1.0-smoothstep(rapid.x+0.5,foot,z))
	converge-=clampf((thalweg_x-x)*0.06,-0.2,0.2)*smoothstep(0.0,2.0,after)*(1.0-smoothstep(4.0,9.0,after))
	var velocity:=(direction+Vector2(converge,0.0)).normalized()*speed
	velocity=velocity.lerp(-direction*0.3,eddy)
	# Whitewater: on the face except the glassy tongue, solid in the band where the drop
	# lands, capping the first steep crests, and along the eddy lines.
	var white:=0.0
	# Water slides over the lip glassy and breaks some way down the face.
	var face:=smoothstep(lip,lerpf(lip,foot,0.45),z)*(1.0-smoothstep(foot-0.3,foot+0.2,z))
	white=maxf(white,face*(0.45+0.55*rough)*(1.0-0.95*tongue))
	var band_end:=2.2+0.9*_noise.get_noise_1d(x*0.8+120.0)
	var band:=smoothstep(-0.4,0.1,after)*(1.0-smoothstep(band_end,band_end+1.4,after))
	white=maxf(white,band*(1.0-0.3*tongue))
	if amplitude>0.02:
		var cap:=clampf((wave/amplitude-0.45)/0.55,0.0,1.0)*clampf(amplitude/0.11,0.0,1.0)
		white=maxf(white,cap*0.85)
	var eddy_line:=exp(-pow((absf(across)-0.72)/0.07,2.0))*smoothstep(0.0,1.0,after)*(1.0-smoothstep(6.0,10.0,after))
	white=maxf(white,eddy_line*0.35)
	# Boulders: water heaps up on the upstream face of each and breaks white around it,
	# dips behind, and trails a V-shaped wake; one just under the surface pours over into
	# a hole with a white band behind it.
	for boulder in boulders:
		var rel:=Vector2(x-boulder.x,z-boulder.y)
		var radius:=boulder.z
		if rel.length()>radius*6.0+4.0: continue
		var d:=rel.length()
		var base:=_base_level(boulder.y)
		var above:=boulder.w-base
		var local:=clampf(speed,0.6,4.0)
		var behind:=rel.y
		if above>0.03:
			var pillow:=clampf(0.35*local*local/(2.0*G),0.05,0.22)
			var ring:=exp(-pow((d-radius*1.02)/0.35,2.0))
			h+=pillow*ring*smoothstep(0.4*radius,-0.2*radius,behind)
			white=maxf(white,0.9*exp(-pow((d-radius*1.05)/0.3,2.0))*smoothstep(0.5*radius,-0.2*radius,behind))
			var hollow:=exp(-pow(rel.x/(radius*0.9),2.0))*exp(-pow((behind-radius*1.4)/(radius*1.2),2.0))*smoothstep(0.0,radius,behind)
			h-=0.09*hollow
			white=maxf(white,0.3*hollow)
			# The V-shaped wake: only fast water raises one, and it fades within a few metres.
			var spread:=tan(deg_to_rad(24.0))
			var off:=absf(rel.x)-(radius*0.85+maxf(behind,0.0)*spread)
			var reach:=1.0+local*1.2
			var wake:=exp(-pow(off/0.25,2.0))*smoothstep(0.3*radius,radius,behind)*exp(-maxf(behind,0.0)/reach)*(1.0-smoothstep(reach,reach*1.6,behind))*smoothstep(1.0,2.5,local)
			h+=0.04*wake
			white=maxf(white,0.55*wake)
			# Flow splits round the rock (potential flow past a cylinder, added as a change
			# to the current) and goes slack behind it.
			if d>radius*0.9:
				var r2:=radius*radius/(d*d)
				var angle:=atan2(rel.x,rel.y)
				var change:=Vector2(-r2*sin(2.0*angle),-r2*cos(2.0*angle))*speed
				velocity+=Vector2(change.x*direction.y+change.y*direction.x,change.y*direction.y-change.x*direction.x)
			velocity*=1.0-0.7*hollow
		elif above>-0.35:
			var cover:=1.0-(-above)/0.35
			h+=0.08*cover*exp(-pow(Vector2(rel.x,rel.y-radius*0.3).length()/(radius*1.1),2.0))
			var hole:=exp(-pow(rel.x/(radius*1.1),2.0))*exp(-pow((behind-radius*1.5)/0.5,2.0))
			h-=0.10*cover*hole
			white=maxf(white,0.95*cover*exp(-pow(rel.x/(radius*1.3),2.0))*exp(-pow((behind-radius*1.6)/0.6,2.0)))
			velocity*=1.0-0.4*cover*hole
	white=clampf(white*(0.8+0.4*rough),0.0,1.0)*bank
	return Vector4(h,white,velocity.x,velocity.y)

## The surface along the channel without boulders or lateral detail, for comparing a
## boulder's top with the water around it.
func _base_level(z:float) -> float:
	var top:=RiverCourse.west_level(rapid.x)
	var drop:=top-RiverCourse.west_level(foot)
	var lip:=rapid.x+0.4
	if z<=rapid.x-2.5 or z>=foot: return RiverCourse.west_level(z)
	var fall:=clampf((z-lip)/(foot-lip),0.0,1.0)
	return top-DRAWDOWN*smoothstep(rapid.x-2.5,lip,z)-(drop-DRAWDOWN)*pow(fall,1.8)

## Bilinear (height, aeration, current x, current z) at a world point inside the patch.
func sample(p:Vector2) -> Vector4:
	var g:=((p-rect.position)/CELL).clamp(Vector2.ZERO,Vector2(texels-Vector2i.ONE)-Vector2(0.001,0.001))
	var i:=floori(g.x)
	var j:=floori(g.y)
	var f:=g-Vector2(i,j)
	var result:=Vector4.ZERO
	for offset in [Vector2i(0,0),Vector2i(1,0),Vector2i(0,1),Vector2i(1,1)]:
		var w:=(f.x if offset.x==1 else 1.0-f.x)*(f.y if offset.y==1 else 1.0-f.y)
		var k:int=(j+offset.y)*texels.x+i+offset.x
		result+=Vector4(height[k],aeration[k],flow[k].x,flow[k].y)*w
	return result

## How much of the patch shows at a world point: none at its edge, all of it 1.5 m in.
## The water shaders use the same ramp, so the patch meets the field's surface exactly.
func weight(p:Vector2) -> float:
	var inside:=minf(minf(p.x-rect.position.x,rect.end.x-p.x),minf(p.y-rect.position.y,rect.end.y-p.y))
	return smoothstep(0.0,1.5,inside)

## A quarter-metre grid over the patch's wet cells; the water shaders lift each vertex
## to the patch's surface.
func mesh(field) -> ArrayMesh:
	var vertices:=PackedVector3Array()
	var normals:=PackedVector3Array()
	var indices:=PackedInt32Array()
	for j in range(texels.y):
		for i in range(texels.x):
			var p:=rect.position+Vector2(i,j)*CELL
			vertices.append(Vector3(p.x,height[j*texels.x+i],p.y))
			normals.append(Vector3.UP)
	var levels:PackedFloat32Array=field.dilated
	for j in range(texels.y-1):
		for i in range(texels.x-1):
			var centre:=rect.position+(Vector2(i,j)+Vector2(0.5,0.5))*CELL
			var cell:Vector2i=WaterField.cell_of(centre)
			if not field.valid(cell) or levels[field.index(cell)]<=WaterField.DRY*0.5: continue
			var a:=j*texels.x+i
			indices.append_array([a,a+1,a+texels.x+1,a,a+texels.x+1,a+texels.x])
	var arrays:=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=vertices
	arrays[Mesh.ARRAY_NORMAL]=normals
	arrays[Mesh.ARRAY_INDEX]=indices
	var result:=ArrayMesh.new()
	result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	return result
