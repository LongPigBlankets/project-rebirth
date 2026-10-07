extends RefCounted
## Leaf sprays of the valley's trees, as geometry: a twig carrying leaves (or needles) of
## a species' own outline. tools/bake_leaves.gd renders them from above into the leaf
## atlas that tree_library.gd's leaf cards show; nothing here is drawn in the game.

## Species ids shared with tree_library.gd.
enum {OAK,MAPLE,BIRCH,ELM,POPLAR,SPRUCE,FIR}
const NAMES:=["oak","maple","birch","elm","poplar","spruce","fir"]
const COUNT:=7

## Leaf outline: half width at t along the midrib (0 base, 1 tip), for a unit-long leaf.
static func half_width(species:int,t:float) -> float:
	match species:
		OAK: # Oblong with deep rounded lobes (sinuses to about a third), narrow at the base.
			var lobes:=pow(absf(sin(t*PI*4.5+0.3)),0.6)
			return 0.38*pow(sin(PI*clampf(t*0.92+0.04,0.0,1.0)),0.7)*lerpf(0.3,1.0,lobes)*lerpf(0.5,1.0,smoothstep(0.0,0.3,t))
		MAPLE: # Handled as five radiating lobes (maple_lobes); this is one lobe.
			return 0.22*pow(sin(PI*t),0.8)*(1.0-0.1*absf(sin(t*PI*6.0)))
		BIRCH: # Triangular-ovate, finely toothed, pointed.
			return 0.36*pow(sin(PI*pow(t,0.75)),0.9)*(1.0-0.06*absf(sin(t*PI*14.0)))
		ELM: # Oval with a pointed tip, doubly serrated.
			return 0.30*pow(sin(PI*pow(t,0.85)),0.8)*(1.0-0.07*absf(sin(t*PI*18.0)))
		POPLAR: # Deltoid: broad, rounded shoulders low on the blade, drawn to a point.
			return 0.44*pow(sin(PI*pow(clampf(t,0.0,1.0),0.62)),0.75)*lerpf(1.0,0.55,t)*(1.0-0.04*absf(sin(t*PI*16.0)))
		SPRUCE, FIR: # A needle.
			return 0.06
	return 0.3

## Leaf colours (linear albedo, near the meadow grass's): upper surface base, tip, and
## how much leaves vary. Needles are darker.
static func palette(species:int) -> Array:
	match species:
		OAK: return [Color(0.061,0.122,0.021),Color(0.112,0.203,0.03),0.2]
		MAPLE: return [Color(0.077,0.163,0.024),Color(0.146,0.274,0.037),0.18]
		BIRCH: return [Color(0.104,0.195,0.029),Color(0.195,0.328,0.048),0.16]
		ELM: return [Color(0.05,0.104,0.018),Color(0.098,0.184,0.027),0.18]
		POPLAR: return [Color(0.067,0.134,0.034),Color(0.134,0.24,0.064),0.16]
		SPRUCE: return [Color(0.022,0.05,0.029),Color(0.05,0.104,0.056),0.14]
		FIR: return [Color(0.026,0.058,0.026),Color(0.06,0.128,0.045),0.14]
	return [Color(0.064,0.128,0.024),Color(0.112,0.208,0.032),0.15]

## A leaf's length as a share of the spray (the card), and leaves per side twig.
static func leaf_size(species:int) -> float:
	match species:
		OAK: return 0.062
		MAPLE: return 0.066
		BIRCH: return 0.045
		ELM: return 0.06
		POPLAR: return 0.05
	return 0.1

## One leaf lying mostly flat: a fan of triangles around its midrib, cupped a little so
## its normals vary; colour runs from base to tip and a pale midrib down the middle.
static var _layer:=0
## Vertex colour alpha carries the leaf's own random number (0.1-1; twigs 0), which the
## bake stores so each leaf can turn and fall on its own through the seasons.
static func leaf(st:SurfaceTool,base:Vector3,dir:Vector3,length:float,species:int,tint:Color,tip:Color,rng:RandomNumberGenerator,width_scale:float=1.0) -> void:
	var leaf_id:=rng.randf_range(0.1,1.0)
	# Each leaf lies a hair above the last, so overlapping leaves never fight for depth.
	_layer+=1
	base.y+=float(_layer%400)*0.0012
	var side:=Vector3.UP.cross(dir).normalized()
	var up:=Vector3.UP
	# A needle is a few pixels long in the atlas: three segments draw it as well as ten.
	var n:=3 if species==SPRUCE or species==FIR else 10
	var cup:=rng.randf_range(0.04,0.12)*length
	var twist:=rng.randf_range(-0.25,0.25)
	var points:=[]
	for i in range(n+1):
		var t:=float(i)/n
		var along:=base+dir*length*t
		var w:=half_width(species,t)*length*width_scale
		var s:=(side*cos(twist*t)+up*sin(twist*t)).normalized()
		points.append([along+up*cup*sin(PI*t)*0.5,along-s*w+up*cup,along+s*w+up*cup,t])
	for i in range(n):
		var a:Array=points[i]
		var b:Array=points[i+1]
		var ca:=tint.lerp(tip,a[3])
		var cb:=tint.lerp(tip,b[3])
		# Midrib paler, edges a little darker. A needle is all midrib at this width: made pale,
		# it would turn grey and a conifer's sprays read as ferns, so needles keep their hue.
		var pale:=0.03 if species==SPRUCE or species==FIR else 0.18
		for tri in [[a[0],a[1],b[1]],[a[0],b[1],b[0]],[a[0],b[0],b[2]],[a[0],b[2],a[2]]]:
			for k in range(3):
				var p:Vector3=tri[k]
				var mid:=p.distance_to(base+dir*dir.dot(p-base))<0.002*length
				var c:=(ca if k==0 else cb).lightened(pale if mid else 0.0).darkened(0.0 if mid else 0.06)
				c.a=leaf_id
				st.set_color(c)
				st.set_normal((up+(p-(base+dir*dir.dot(p-base))).normalized()*0.35).normalized())
				st.add_vertex(p)

## A twig as a thin flat strip (seen from above).
static func twig(st:SurfaceTool,a:Vector3,b:Vector3,width:float,color:Color) -> void:
	var dir:=(b-a).normalized()
	var side:=Vector3.UP.cross(dir).normalized()*width*0.5
	for p in [a-side,a+side,b+side,a-side,b+side,b-side]:
		st.set_color(Color(color.r,color.g,color.b,0.0))
		st.set_normal(Vector3.UP)
		st.add_vertex(p+Vector3(0,-0.002,0))

## A spray filling roughly the unit square [-0.5, 0.5] in x and z (seen from above), its
## stem entering at the bottom edge (z = 0.5), as the leaf cards expect: a branchlet of
## side twigs alternating up a stem, leaves along them (40 to 70 in all), or for conifers
## a frond of side shoots dense with needles.
static func spray(species:int,variant:int) -> ArrayMesh:
	var rng:=RandomNumberGenerator.new()
	rng.seed=9127+species*131+variant*17
	var st:=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	_layer=0
	var colors:Array=palette(species)
	var bark:=Color(0.06,0.04,0.028)
	var start:=Vector3(rng.randf_range(-0.04,0.04),0,0.5)
	var end:=Vector3(rng.randf_range(-0.08,0.08),0,-0.44)
	var bend:=rng.randf_range(-0.1,0.1)
	var stem:=[]
	for i in range(9):
		var t:=float(i)/8
		stem.append(start.lerp(end,t)+Vector3(bend*sin(PI*t),0,0))
	var conifer:=species==SPRUCE or species==FIR
	# A conifer's twigs are dark and thin, hidden under their needles (a pale one reads as a
	# fern's midrib).
	var thin:=1.0
	if conifer:
		bark=Color(0.02,0.017,0.011)
		thin=0.55
	for i in range(8): twig(st,stem[i],stem[i+1],lerpf(0.02,0.007,float(i)/8)*thin,bark)
	# Side twigs (or shoots) alternate up the stem, shorter toward its tip; each carries
	# sub-twigs of its own, so the spray is a dense branchlet of small leaves. A conifer's
	# shoots are many and short, three sub-shoots each, a dense plate of foliage.
	var sides:=[]
	var count:=22 if conifer else 13
	for k in range(count):
		var t:=lerpf(0.1,0.88,(k+rng.randf_range(0.0,0.4))/count)
		var at:=_on(stem,t)
		var s:=-1.0 if k%2==0 else 1.0
		var angle:=deg_to_rad(rng.randf_range(55.0,72.0) if conifer else rng.randf_range(35.0,60.0))
		var dir:=Vector3(0,0,-1).rotated(Vector3.UP,-s*angle)
		var length:=lerpf(0.46,0.3,t)*rng.randf_range(0.85,1.1)*(1.05 if conifer else 1.0)
		var tip:=at+dir*length
		var mid:=at.lerp(tip,0.5)+Vector3(-dir.z,0,dir.x)*s*rng.randf_range(0.0,0.04)
		twig(st,at,mid,0.009*thin,bark)
		twig(st,mid,tip,0.006*thin,bark)
		sides.append([at,mid,tip])
		var subs:=3 if conifer else 2
		for sub in range(subs):
			var from:=at.lerp(tip,0.35+0.3*sub) if not conifer else at.lerp(tip,0.25+0.22*sub)
			var sub_dir:=dir.rotated(Vector3.UP,(1.0 if sub%2==0 else -1.0)*deg_to_rad(rng.randf_range(35.0,55.0)))
			var sub_tip:=from+sub_dir*length*rng.randf_range(0.35,0.5)
			twig(st,from,sub_tip,0.005*thin,bark)
			sides.append([from,from.lerp(sub_tip,0.5),sub_tip])
	var tip_twig:=[stem[6],stem[7],stem[8]]
	sides.append(tip_twig)
	if conifer:
		# Needles all round each shoot (spruce) or parted flat either side (fir), short and
		# close-set as real ones are (2.5-4 cm on a spray a metre and a bit long). Each shoot
		# is darker toward its base and lighter at its tip, where this year's growth is.
		for shoot in sides+[stem]:
			var line:Array=shoot
			var total:=0.0
			for j in range(line.size()-1): total+=(line[j] as Vector3).distance_to(line[j+1])
			var run:=0.0
			for j in range(line.size()-1):
				var a:Vector3=line[j]
				var b:Vector3=line[j+1]
				var seg:=a.distance_to(b)
				var dir:=(b-a).normalized()
				var n:=int(seg/0.0034)
				for i in range(n):
					var p:=a.lerp(b,(i+0.5)/n)
					var along:=(run+seg*(i+0.5)/n)/maxf(total,0.001)
					for side in [-1.0,1.0]:
						var ang:float=deg_to_rad(rng.randf_range(45.0,80.0) if species==FIR else rng.randf_range(15.0,90.0))*float(side)
						var c:Color=colors[0].lerp(colors[1],clampf(pow(along,1.4)+rng.randf_range(-0.2,0.2),0.0,1.0))*rng.randf_range(0.88,1.12)
						leaf(st,p,dir.rotated(Vector3.UP,ang),rng.randf_range(0.02,0.03),species,c.darkened(0.25),c,rng,1.4)
				run+=seg
	else:
		var size:=leaf_size(species)
		for shoot in sides:
			var line:Array=shoot
			var a:Vector3=line[0]
			var b:Vector3=line[line.size()-1]
			var length:=a.distance_to(b)
			var dir:=(b-a).normalized()
			var n:=maxi(3,int(length/(size*0.4)))
			for i in range(n):
				var t:=lerpf(0.2,1.0,float(i)/maxi(1,n-1))
				var at:=_on(line,t)
				var s:=-1.0 if i%2==0 else 1.0
				var ld:=dir.rotated(Vector3.UP,s*deg_to_rad(rng.randf_range(35.0,70.0)))
				if i==n-1: ld=dir
				_leaf_on(st,at,ld,size*rng.randf_range(0.85,1.15)*lerpf(0.85,1.0,t),species,colors,rng)
		# A few leaves straight off the stem between the twigs.
		for i in range(10):
			var at:=_on(stem,lerpf(0.15,0.8,float(i)/9))
			var s:=-1.0 if i%2==0 else 1.0
			_leaf_on(st,at,Vector3(0,0,-1).rotated(Vector3.UP,s*deg_to_rad(rng.randf_range(40.0,80.0))),size*rng.randf_range(0.8,1.0),species,colors,rng)
	st.index()
	return st.commit()

## A point a share of the way along a polyline.
static func _on(line:Array,t:float) -> Vector3:
	var f:=clampf(t,0.0,1.0)*(line.size()-1)
	var i:=mini(int(f),line.size()-2)
	return (line[i] as Vector3).lerp(line[i+1],f-i)

## One broadleaf leaf on its stalk; about one in twelve turns its paler underside up.
static func _leaf_on(st:SurfaceTool,at:Vector3,dir:Vector3,size:float,species:int,colors:Array,rng:RandomNumberGenerator) -> void:
	var petiole:=size*(0.45 if species==POPLAR else (0.35 if species==MAPLE else 0.12))
	twig(st,at,at+dir*petiole,0.005,colors[0].darkened(0.3))
	var c:Color=colors[0].lerp(colors[1],rng.randf())*rng.randf_range(1.0-float(colors[2]),1.0+float(colors[2])*0.6)
	if rng.randf()<0.08: c=c.lerp(Color(0.1,0.12,0.07),0.45)
	var root:=at+dir*petiole
	if species==MAPLE:
		# Five lobes fanning from the leaf's base.
		for lobe in range(5):
			var ld:=dir.rotated(Vector3.UP,deg_to_rad((lobe-2)*38.0))
			leaf(st,root,ld,size*(1.0 if lobe==2 else (0.85 if absi(lobe-2)==1 else 0.55)),MAPLE,c.darkened(0.12),c,rng,1.0)
	else:
		leaf(st,root,dir,size,species,c.darkened(0.12),c,rng,1.0)
