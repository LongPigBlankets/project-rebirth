extends RefCounted
## Procedural oak, maple, birch, elm, poplar, spruce, fir and pine. A
## tree is a trunk (forking where the species forks), scaffold branches reaching out to
## its crown's outline, twigs on those and leaf cards on the twigs, each card showing a
## spray baked from the species' own leaves (leaf_shapes.gd, tools/bake_leaves.gd). Trees
## grown in the open spread wide; trees in a stand grow taller with narrower, higher
## crowns. Each species, variant and form is planned once and drawn at two levels of
## detail; tree_factory.gd picks and places them.
enum {OAK,MAPLE,BIRCH,ELM,POPLAR,SPRUCE,FIR,PINE}
# Keep seeded settlement trees stable. Pine grows in the outer woodland.
const VALLEY_COUNT:=PINE
const COUNT:=PINE+1
const NAMES:=["oak","maple","birch","elm","poplar","spruce","fir","pine"]
const VARIANTS:=3
## Forms: grown in the open (meadow) or in a stand (woodland).
enum {OPEN,STAND}
## Levels of detail: near (every twig and card) and far (no twigs, half the cards,
## larger).
const LEVELS:=2
## The leaf atlas: four tiles a row, each species' two sprays side by side.
const ATLAS_COLUMNS:=4
const ATLAS_ROWS:=4
const SPRAYS:=2

## height: metres (min, max); bole: bare trunk share of the height; radius: trunk radius
## at the base per metre of height; crown: outline (see envelope()); width: crown radius
## per metre of height, grown in the open; branches: scaffolds; angle: scaffolds' angle
## from vertical (degrees); droop: how far limbs sag; forks: leaders the trunk splits into
## (1: none) at fork (share of height); clusters: leaf clusters filling a broadleaf crown;
## card: leaf card size (m); cards: per cluster, or along each conifer branch; whorl:
## conifer branches per whorl.
const SPECIES:=[
	{"height":Vector2(10,14),"bole":0.25,"radius":0.034,"crown":"dome","width":0.55,"branches":14,"angle":70.0,"droop":0.12,"forks":3,"fork":0.36,"clusters":240,"card":1.2,"cards":5},
	{"height":Vector2(10,13),"bole":0.3,"radius":0.03,"crown":"oval","width":0.36,"branches":13,"angle":46.0,"droop":0.06,"forks":2,"fork":0.48,"clusters":230,"card":1.15,"cards":5},
	{"height":Vector2(11,15),"bole":0.32,"radius":0.019,"crown":"narrow","width":0.2,"branches":18,"angle":48.0,"droop":0.55,"forks":1,"fork":1.0,"clusters":170,"card":1.0,"cards":5},
	{"height":Vector2(12,16),"bole":0.38,"radius":0.03,"crown":"vase","width":0.42,"branches":12,"angle":30.0,"droop":0.3,"forks":3,"fork":0.36,"clusters":220,"card":1.2,"cards":5},
	{"height":Vector2(15,20),"bole":0.14,"radius":0.022,"crown":"column","width":0.1,"branches":26,"angle":20.0,"droop":0.02,"forks":1,"fork":1.0,"clusters":200,"card":1.05,"cards":5},
	{"height":Vector2(13,18),"bole":0.07,"radius":0.024,"crown":"spire","width":0.28,"branches":150,"angle":100.0,"droop":0.35,"forks":1,"fork":1.0,"clusters":0,"card":1.3,"cards":7,"whorl":5},
	{"height":Vector2(12,16),"bole":0.25,"radius":0.023,"crown":"cone","width":0.3,"branches":170,"angle":94.0,"droop":0.05,"forks":1,"fork":1.0,"clusters":0,"card":1.35,"cards":8,"whorl":6},
	{"height":Vector2(14,19),"bole":0.42,"radius":0.019,"crown":"pine","width":0.235,"branches":96,"angle":80.0,"droop":0.16,"forks":1,"fork":1.0,"clusters":0,"card":1.42,"cards":9,"whorl":4},
]

static var _plans:={}
static var _meshes:={}
static var _proxies:={}
static var _bark:ShaderMaterial
static var _leaves:ShaderMaterial

## Crown radius at a share of the crown's height (0 its bottom, 1 its top), as a share of
## its widest.
static func envelope(shape:String,t:float) -> float:
	t=clampf(t,0.0,1.0)
	match shape:
		"dome": return sqrt(maxf(0.0,1.0-pow(t*1.1-0.1,2.0)))*lerpf(0.75,1.0,smoothstep(0.0,0.5,t))
		"oval": return pow(sin(PI*t),0.8)
		"narrow": return pow(sin(PI*(t*0.95+0.05)),1.1)
		"vase": return lerpf(0.35,1.0,smoothstep(0.0,0.75,t))*sqrt(maxf(0.0,1.0-pow(maxf(t-0.7,0.0)/0.3,2.0)))
		"column": return pow(sin(PI*minf(t*0.9+0.08,1.0)),0.5)
		# A straight cone whose lowest whorls are a little shorter, so the crown's foot is
		# rounded rather than a flat skirt.
		"cone": return (1.0-t)*lerpf(0.72,1.0,smoothstep(0.0,0.14,t))
		"spire": return pow(1.0-t,1.3)
		"pine": return pow(1.0-t,0.64)*lerpf(0.56,1.14,smoothstep(0.0,0.31,t))
	return 1.0

## Season of the broadleaves (conifers keep their needles): autumn 0 (summer green) to 1
## (every leaf turned: yellow, russet, red for maple), leaf_fall 0 (all leaves on) to 1
## (bare). Each tree, cluster and leaf turns and falls at its own moment.
static func set_season(autumn:float,leaf_fall:float) -> void:
	var leaves:ShaderMaterial=materials()[1]
	leaves.set_shader_parameter("autumn",clampf(autumn,0.0,1.0))
	leaves.set_shader_parameter("leaf_fall",clampf(leaf_fall,0.0,1.0))

## The bark and leaf materials all trees share.
static func materials() -> Array[ShaderMaterial]:
	if _bark==null:
		_bark=ShaderMaterial.new()
		_bark.shader=preload("res://shaders/tree_bark.gdshader")
		_leaves=ShaderMaterial.new()
		_leaves.shader=preload("res://shaders/tree_leaves.gdshader")
		_leaves.set_shader_parameter("leaf_color",load("res://assets/trees/leaf_atlas_color.png"))
		_leaves.set_shader_parameter("leaf_normal",load("res://assets/trees/leaf_atlas_normal.png"))
	return [_bark,_leaves]

## A tree's mesh: surface 0 bark, surface 1 leaf cards.
static func tree(species:int,variant:int,form:int=OPEN,level:int=0) -> ArrayMesh:
	var key:=Vector4i(species,variant,form,level)
	if not _meshes.has(key):
		var mesh:=_draw(plan(species,variant,form),level)
		mesh.set_meta("tree",Vector3i(species,variant,form))
		_meshes[key]=mesh
	return _meshes[key]

## A coarse stand-in for picking and cheap shadows: the trunk and the crown as an
## ellipsoid.
static func proxy(species:int,variant:int,form:int=OPEN) -> ArrayMesh:
	var key:=Vector3i(species,variant,form)
	if not _proxies.has(key): _proxies[key]=_proxy(plan(species,variant,form))
	return _proxies[key]

## The proxy for a mesh tree() made, or null.
static func proxy_for(mesh:Mesh) -> ArrayMesh:
	if mesh==null or not mesh.has_meta("tree"): return null
	var key:Vector3i=mesh.get_meta("tree")
	return proxy(key.x,key.y,key.z)

## A tree's structure, before drawing: limbs [points, radii, order (0 trunk and roots,
## 1 branch, 2 twig)] and leaf cards [stem, facing, reaching, size, atlas tile, tint].
static func plan(species:int,variant:int,form:int) -> Dictionary:
	var key:=Vector3i(species,variant,form)
	if _plans.has(key): return _plans[key]
	var p:Dictionary=SPECIES[species]
	var rng:=RandomNumberGenerator.new()
	rng.seed=51377+species*7919+variant*131+form*17
	var stand:=form==STAND
	var span:Vector2=p.height
	var height:=rng.randf_range(span.x,span.y)*(1.1 if stand else 1.0)
	var bole:=height*minf(float(p.bole)*(1.5 if stand else 1.0),0.55)
	var width:=height*float(p.width)*(0.6 if stand else 1.0)*rng.randf_range(0.9,1.1)
	var conifer:=species>=SPRUCE
	var excurrent:=int(p.forks)<=1
	var base_radius:=float(p.radius)*height
	var centre:=Vector3(0,(bole+height)*0.5,0)
	var radii:=Vector3(width,maxf((height-bole)*0.5,0.5),width)
	var limbs:Array=[]
	var cards:Array=[]
	# The trunk, a little sinuous and buttressed where it enters the ground (tube()'s
	# flare); forking species split into leaders at `fork`.
	# A conifer's leader stops short of the top: its tip shoots carry the spire the rest of
	# the way, so no bare spike shows above them.
	var fork_height:=height*float(p.fork)*(1.15 if stand else 1.0) if not excurrent else (height-0.9 if conifer else height)
	var lean:=Vector3(rng.randf_range(-0.03,0.03),1.0,rng.randf_range(-0.03,0.03)).normalized()
	var trunk:=PackedVector3Array()
	var trunk_radii:=PackedFloat32Array()
	# Rings close together at the foot, where the buttresses swell, then evenly spaced.
	var heights:=[-0.4,-0.15,0.05,0.25,0.5,0.85,1.3]
	for i in range(1,9): heights.append(lerpf(1.3,fork_height,float(i)/8.0))
	for y in heights:
		var t:=clampf((float(y)+0.4)/(fork_height+0.4),0.0,1.0)
		var wander:=Vector3(sin(t*5.0+variant),0,cos(t*4.0+variant*2.0))*0.012*height*(0.5 if conifer else 1.0)*t
		trunk.append(lean*float(y)/lean.y+wander)
		var taper:=lerpf(1.0,0.08 if excurrent else 0.62,smoothstep(0.0,1.0,t))
		trunk_radii.append(base_radius*taper*lerpf(1.12,1.0,smoothstep(0.0,0.1,t)))
	limbs.append([trunk,trunk_radii,0,rng.randf()*TAU])
	var leaders:Array=[[trunk,trunk_radii,0.0]]
	if not excurrent:
		leaders.clear()
		var top:Vector3=trunk[trunk.size()-1]
		var forks:=int(p.forks)
		for f in range(forks):
			var a:=f*TAU/forks+rng.randf_range(-0.5,0.5)
			var out:=Vector3(cos(a),0,sin(a))
			var d:=(Vector3.UP+out*rng.randf_range(0.45,0.8)*(0.6 if stand else 1.0)).normalized()
			var leader:=_limb(top,d,(height-fork_height)*rng.randf_range(0.8,0.9),Vector3.UP,0.25,6,rng,0.04)
			var r:=PackedFloat32Array()
			for i in range(leader.size()): r.append(base_radius*0.62/sqrt(float(forks))*1.25*lerpf(1.0,0.1,float(i)/(leader.size()-1)))
			limbs.append([leader,r,0])
			leaders.append([leader,r,a])
	# Scaffold branches reaching toward the crown's outline (broadleaf leaf clusters hang
	# past their tips; conifer branches carry shelves of shoots to it).
	var lines:Array=[]
	for leader in leaders: lines.append(leader[0])
	var count:int=int(p.branches)*(3 if stand else 4)/4
	for b in range(count):
		var at:Vector3
		var az:=b*2.39996+rng.randf_range(-0.35,0.35)
		var base_r:float
		if excurrent:
			var h:=lerpf(bole,height*0.96,(b+rng.randf_range(0.2,0.8))/count)
			if conifer:
				# Branches come in whorls, the fir's in clean tiers.
				var per:int=int(p.get("whorl",5))
				var whorls:=maxi(count/per,1)
				var w:=b/per
				h=lerpf(bole,height*0.95,(w+rng.randf_range(-0.04,0.04)+(0.0 if species==FIR else rng.randf_range(0.0,0.35)))/whorls)
				az=w*2.39996+(b%per)*TAU/per+rng.randf_range(-0.25,0.25)
			var s:=_trunk_share(heights,fork_height,h)
			at=_along(trunk,s)
			base_r=_radius_along(trunk_radii,s)
		else:
			var leader:Array=leaders[b%leaders.size()]
			var s:=rng.randf_range(0.08,0.9)
			at=_along(leader[0],s)
			base_r=_radius_along(leader[1],s)
			az=float(leader[2])+rng.randf_range(-1.4,1.4)
		var along:=clampf((at.y-bole)/maxf(height-bole,0.5),0.0,1.0)
		var out:=Vector3(cos(az),0,sin(az))
		var angle:=deg_to_rad(float(p.angle)+rng.randf_range(-10.0,10.0))
		if conifer: angle=deg_to_rad(lerpf(float(p.angle),float(p.angle)-30.0,along)+rng.randf_range(-6.0,6.0))
		var d:=(out*sin(angle)+Vector3.UP*cos(angle)).normalized()
		var from_axis:=Vector2(at.x,at.z).length()
		var reach:=maxf(envelope(p.crown,along)*width*(1.0 if conifer else 0.8)-from_axis*0.6,0.4)
		# A conifer's fronds grow with the room at their height (long in the skirt, short
		# near the point) and its branch stops short of the outline by about their length,
		# so the fronds, not the branch tips, draw the cone.
		var frond:=0.0
		# The fir's upper crown is a quarter bushier: longer fronds, and more of them.
		var top_boost:=lerpf(1.0,1.25,smoothstep(0.4,0.85,along)) if species==FIR else 1.0
		if conifer:
			var room:=envelope(p.crown,along)*width
			frond=clampf(room*0.45+0.3,0.35,float(p.card)*1.1)*top_boost
			reach=maxf(room-from_axis*0.6-frond*0.8,0.15)
		var length:=reach/maxf(sin(angle),0.35)*rng.randf_range(0.8,1.05)
		# Steep limbs stop at the crown's top.
		length=minf(length,maxf(height*1.02-at.y,0.6)/maxf(cos(angle),0.2))
		var r:=minf(base_r*0.7,base_radius*lerpf(0.42,0.14,along))*(0.45 if conifer else 1.0)
		var limb:=_limb(at,d,length,Vector3.DOWN,float(p.droop),5,rng,0.06 if not conifer else 0.02)
		# Spruce branches sweep down and turn their tips up.
		if species==SPRUCE: limb[limb.size()-1]+=Vector3(0,length*0.14,0)
		var limb_radii:=PackedFloat32Array()
		for i in range(limb.size()): limb_radii.append(r*lerpf(1.0,0.18,float(i)/(limb.size()-1)))
		if not conifer:
			var clipped:=_inside(limb,limb_radii,centre,radii,0.92)
			limb=clipped[0]
			limb_radii=clipped[1]
		limbs.append([limb,limb_radii,1])
		lines.append(limb)
		if not conifer:
			# Secondary branches carry the wood further into the crown.
			var about:=_frame(d)
			for k in range(2):
				var s:=rng.randf_range(0.35,0.75)
				var roll:=rng.randf_range(-PI,PI)
				var side:Vector3=about[0]*cos(roll)+about[1]*sin(roll)
				var sub_dir:=(_along_dir(limb,s)*0.6+side*0.6+Vector3.UP*0.25).normalized()
				var sub:=_limb(_along(limb,s),sub_dir,length*rng.randf_range(0.35,0.55),Vector3.DOWN,float(p.droop)*0.8,3,rng,0.1)
				var sub_r:=_radius_along(limb_radii,s)*0.6
				var clipped_sub:=_inside(sub,PackedFloat32Array([sub_r,sub_r*0.6,sub_r*0.35,sub_r*0.15]),centre,radii,0.9)
				limbs.append([clipped_sub[0],clipped_sub[1],1])
				lines.append(clipped_sub[0])
		if conifer:
			# Shoots all along the branch, turned every way about it; spruce's hang a little.
			var n:=roundi(float(p.cards)*top_boost)
			var about:=_frame(d)
			for c in range(n):
				var s:=lerpf(0.1,1.0,float(c)/(n-1))
				var roll:=rng.randf_range(-PI,PI)
				var side:Vector3=about[0]*cos(roll)+about[1]*sin(roll)
				var shoot:=(_along_dir(limb,s)+side*0.4+Vector3.DOWN*(0.6 if species==SPRUCE else 0.05)).normalized()
				cards.append(_card(_along(limb,s),shoot,frond*rng.randf_range(0.85,1.1),species,true,rng))
	# Broadleaf crowns: leaf clusters fill the crown's outline, thickest toward its
	# surface, each on a twig from the nearest limb.
	var clusters:=int(float(p.clusters)*(0.75 if stand else 1.0))
	var made:=0
	var tries:=0
	while made<clusters and tries<clusters*30:
		tries+=1
		var t:=rng.randf()
		var outline:=envelope(p.crown,t)
		if rng.randf()>outline: continue
		var az:=rng.randf()*TAU
		var u:=1.0-0.55*pow(rng.randf(),2.0)
		var pos:=Vector3(cos(az),0,sin(az))*outline*width*u+Vector3(0,bole+t*(height-bole)+rng.randf_range(-0.3,0.3),0)
		var nearest:=Vector3.ZERO
		var best:=INF
		for line in lines:
			for q in line:
				var gap:=(q as Vector3).distance_squared_to(pos)
				if gap<best:
					best=gap
					nearest=q
		var gap:=sqrt(best)
		var out:=(pos-nearest)/gap if gap>0.25 else Vector3(cos(az),0,sin(az))
		# A short twig reaches the cluster; one far from any limb shows none (its leaves
		# hide where it would be), as long straight twigs read as wires.
		if gap>0.25 and gap<1.8:
			var twig:=_limb(nearest,out,gap,Vector3.DOWN if species==BIRCH else Vector3.UP,0.5 if species==BIRCH else 0.15,2,rng,0.15)
			var tr:=clampf(0.008+0.006*gap,0.008,0.025)
			limbs.append([twig,PackedFloat32Array([tr,tr*0.55,tr*0.2]),2])
		var hang:=(out+Vector3.DOWN*0.8).normalized() if species==BIRCH else out
		var shade:=_cluster_shade(rng)
		var cluster:=rng.randf()
		for c in range(int(p.cards)):
			var at:=pos+Vector3(rng.randf_range(-0.35,0.35),rng.randf_range(-0.25,0.25),rng.randf_range(-0.35,0.35))
			cards.append(_card(at,hang,float(p.card)*rng.randf_range(0.8,1.15),species,false,rng,shade,cluster))
		made+=1
	# Forking crowns: each leader's tip ends in leaves.
	if not excurrent:
		for leader in leaders:
			var line:PackedVector3Array=leader[0]
			for s in [0.85,1.0]:
				var tip:=_along(line,s)
				var shade:=_cluster_shade(rng)
				var cluster:=rng.randf()
				for c in range(int(p.cards)):
					var at:=tip+Vector3(rng.randf_range(-0.4,0.4),rng.randf_range(-0.2,0.4),rng.randf_range(-0.4,0.4))
					cards.append(_card(at,(_along_dir(line,s)+Vector3(rng.randf_range(-0.5,0.5),0,rng.randf_range(-0.5,0.5))).normalized(),float(p.card)*rng.randf_range(0.8,1.1),species,false,rng,shade,cluster))
	# Excurrent crowns end in a leader tip of cards, the leader clothed to its very top.
	if excurrent:
		var tip:=_along(trunk,1.0)
		for c in range(9):
			var down:=1.4*float(c)/8.0
			var at:=tip-Vector3(0,down,0)+Vector3(rng.randf_range(-0.12,0.12),0,rng.randf_range(-0.12,0.12))
			var az:=c*2.39996
			var d:=(Vector3(cos(az),0,sin(az))*lerpf(0.2,1.0,down/1.4)+Vector3.UP*lerpf(1.0,0.4,down/1.4)).normalized()
			cards.append(_card(at,d,float(p.card)*lerpf(0.5,0.85,down/1.4),species,conifer,rng))
		if conifer:
			# The leading shoot: two small upright cards, crossed, reaching the full height.
			for c in range(2):
				var face:=Vector3(cos(c*PI*0.5+0.4),0,sin(c*PI*0.5+0.4))
				cards.append([tip+Vector3(0,0.2,0),face,Vector3.UP,0.55,_first_tile(species)+c%SPRAYS,Color(1,1,1),rng.randf()])
	var result:={"species":species,"height":height,"bole":bole,"width":width,"base_radius":base_radius,"centre":centre,"radii":radii,"limbs":limbs,"cards":cards}
	_plans[key]=result
	return result

## A point a share of the way along a polyline (by vertex count, fine for even segments).
static func _along(points:PackedVector3Array,s:float) -> Vector3:
	var f:=clampf(s,0.0,1.0)*(points.size()-1)
	var i:=mini(int(f),points.size()-2)
	return points[i].lerp(points[i+1],f-i)

static func _along_dir(points:PackedVector3Array,s:float) -> Vector3:
	var f:=clampf(s,0.0,1.0)*(points.size()-1)
	var i:=mini(int(f),points.size()-2)
	return (points[i+1]-points[i]).normalized()

static func _radius_along(radii:PackedFloat32Array,s:float) -> float:
	var f:=clampf(s,0.0,1.0)*(radii.size()-1)
	var i:=mini(int(f),radii.size()-2)
	return lerpf(radii[i],radii[i+1],f-i)

## The share of the way along the trunk's rings (by index, as _along reads it) at a height.
static func _trunk_share(heights:Array,top:float,h:float) -> float:
	for i in range(heights.size()-1):
		if h<=float(heights[i+1]):
			var f:=clampf((h-float(heights[i]))/maxf(float(heights[i+1])-float(heights[i]),0.001),0.0,1.0)
			return (i+f)/float(heights.size()-1)
	return 1.0

## Cuts a limb where it leaves the crown's ellipsoid (reach 1 at its surface), re-tapering
## its radii, so no bare wood pokes out past the leaves.
static func _inside(limb:PackedVector3Array,radii:PackedFloat32Array,centre:Vector3,shape:Vector3,reach:float) -> Array:
	var keep:=limb.size()
	for i in range(1,limb.size()):
		if ((limb[i]-centre)/shape).length()>reach:
			keep=maxi(i,2)
			break
	if keep==limb.size(): return [limb,radii]
	var cut:=limb.slice(0,keep)
	var r:=PackedFloat32Array()
	for i in range(keep): r.append(radii[0]*lerpf(1.0,0.18,float(i)/(keep-1)))
	return [cut,r]

## Two directions square to d and to each other.
static func _frame(d:Vector3) -> Array[Vector3]:
	var a:=d.cross(Vector3.UP if absf(d.y)<0.95 else Vector3.RIGHT).normalized()
	return [a,d.cross(a).normalized()]

## A limb from start along dir, bending toward bend_dir, with a little wander.
static func _limb(start:Vector3,dir:Vector3,length:float,bend_dir:Vector3,bend:float,segments:int,rng:RandomNumberGenerator,wander:float) -> PackedVector3Array:
	var points:=PackedVector3Array([start])
	var p:=start
	var d:=dir.normalized()
	for i in range(segments):
		d=(d+bend_dir*bend*1.6/segments+Vector3(rng.randf_range(-1,1),rng.randf_range(-1,1),rng.randf_range(-1,1))*wander).normalized()
		p+=d*length/segments
		points.append(p)
	return points

## A broadleaf cluster's own shade, within a narrow range around the species' green:
## some younger and yellower, some older and darker, a few a touch bluer.
static func _cluster_shade(rng:RandomNumberGenerator) -> Color:
	var young:=Color(1.07,1.05,0.86)
	var old:=Color(0.9,0.95,1.02)
	return young.lerp(old,rng.randf())*rng.randf_range(0.9,1.08)

## A leaf card's layout: stem at `at`, reaching roughly along `reach`, its face turned
## mostly up and out (conifer shoots lie flatter, like shelves). Broadleaf cards take
## their cluster's shade (with a little of their own) and its random number, which the
## leaf shader uses to time the cluster's turning in autumn; conifer cards vary alone.
static func _card(at:Vector3,reach:Vector3,size:float,species:int,conifer:bool,rng:RandomNumberGenerator,shade:=Color(1,1,1),cluster:=-1.0) -> Array:
	var out:=Vector3(reach.x,0,reach.z).normalized() if Vector2(reach.x,reach.z).length()>0.05 else Vector3(1,0,0)
	var jitter:=Vector3(rng.randf_range(-0.5,0.5),0,rng.randf_range(-0.5,0.5))
	var up:=rng.randf_range(0.25,1.2) if conifer else rng.randf_range(0.25,1.0)
	var outward:=rng.randf_range(0.2,0.8) if conifer else rng.randf_range(0.2,0.9)
	var facing:=(Vector3.UP*up+out*outward+jitter).normalized()
	var toward:=reach+Vector3(rng.randf_range(-0.6,0.6),rng.randf_range(-0.4,0.25),rng.randf_range(-0.6,0.6))
	toward-=facing*toward.dot(facing)
	if toward.length()<0.05: toward=_frame(facing)[0]
	var tile:=_first_tile(species)+rng.randi()%SPRAYS
	var tint:=Color(rng.randf_range(0.88,1.1),rng.randf_range(0.9,1.08),rng.randf_range(0.85,1.08))
	if not conifer: tint=shade*Color(rng.randf_range(0.96,1.04),rng.randf_range(0.97,1.03),rng.randf_range(0.95,1.04))
	return [at,facing,toward.normalized(),size,tile,tint,cluster if cluster>=0.0 else rng.randf()]

# Pine uses the fir needle sprays on its own trunk, branches and crown.
static func _first_tile(species:int) -> int:
	return (FIR if species==PINE else species)*SPRAYS

static func _draw(tree_plan:Dictionary,level:int) -> ArrayMesh:
	var wood:=SurfaceTool.new()
	wood.begin(Mesh.PRIMITIVE_TRIANGLES)
	# A plan may wear another species' bark (bush_library.gd's wispy whips).
	var bark:=float(tree_plan.get("bark",tree_plan.species))/8.0
	for limb in tree_plan.limbs:
		var order:int=limb[2]
		if level>0 and order==2: continue
		var sides:int=([12,7,4] if level==0 else [8,3,3])[order]
		# Conifer branches hide inside their fronds: four sides are plenty.
		if order==1 and tree_plan.species>=SPRUCE: sides=mini(sides,4)
		if limb.size()>3: sides=16 if level==0 else 10
		var points:PackedVector3Array=limb[0]
		var radii:PackedFloat32Array=limb[1]
		# Far away a branch is its start, middle and tip.
		if level>0 and order==1 and points.size()>3:
			var mid:=points.size()/2
			points=PackedVector3Array([points[0],points[mid],points[points.size()-1]])
			radii=PackedFloat32Array([radii[0],radii[mid],radii[radii.size()-1]])
		_tube(wood,points,radii,sides,Color(bark,order*0.5,0.0,1.0),float(limb[3]) if limb.size()>3 else -1.0)
	wood.index()
	var mesh:=wood.commit()
	var leaves:=SurfaceTool.new()
	leaves.begin(Mesh.PRIMITIVE_TRIANGLES)
	leaves.set_custom_format(0,SurfaceTool.CUSTOM_RGBA_FLOAT)
	leaves.set_custom_format(1,SurfaceTool.CUSTOM_RG_FLOAT)
	var cards:Array=tree_plan.cards
	for i in range(cards.size()):
		if level>0 and i%2!=0: continue
		_emit_card(leaves,cards[i],1.0 if level==0 else 1.4,tree_plan)
	leaves.index()
	leaves.commit(mesh)
	var shared:=materials()
	mesh.surface_set_material(0,shared[0])
	mesh.surface_set_material(1,shared[1])
	return mesh

## A distant broadleaf keeps a tapered trunk and a sparse selection of
## the same leaf sprays, using the same normals, colours and wind response.
static func distant_broadleaf(species:int,leaves:ShaderMaterial) -> ArrayMesh:
	var p:=plan(species,0,STAND)
	var trunk:=SurfaceTool.new()
	trunk.begin(Mesh.PRIMITIVE_TRIANGLES)
	var height:float=p.height
	var radius:float=p.base_radius
	_tube(trunk,PackedVector3Array([Vector3.DOWN,Vector3.UP*height*.48,Vector3.UP*height*.91]),
		PackedFloat32Array([radius,radius*.68,radius*.14]),5,Color(species/8.,0.,0.))
	var mesh:=trunk.commit()
	var crown:=SurfaceTool.new()
	crown.begin(Mesh.PRIMITIVE_TRIANGLES)
	crown.set_custom_format(0,SurfaceTool.CUSTOM_RGBA_FLOAT)
	crown.set_custom_format(1,SurfaceTool.CUSTOM_RG_FLOAT)
	# Distribute the samples across the entire tree, including the leader.
	for i in 64:
		var card:Array=p.cards[floori((i+.5)*p.cards.size()/64.)]
		_emit_card(crown,card,2.85,p)
	crown.commit(mesh)
	mesh.surface_set_material(0,materials()[0])
	mesh.surface_set_material(1,leaves)
	return mesh

## A tube along a polyline: bark UVs run around (u, 0-1) and along (v, metres); UV2 is
## the radius here and at the limb's base, so the bark shader can lay its pattern on the
## limb's own cylinder.
## flare >= 0 swells the foot into buttresses, five lobes turned by flare (radians):
## r(1 + 0.35 max(0, cos 5a)^2 e^(-h/0.5)), h the height above the ground.
static func _tube(st:SurfaceTool,points:PackedVector3Array,radii:PackedFloat32Array,sides:int,info:Color,flare:float=-1.0) -> void:
	var rings:=[]
	var along:=0.0
	var side:=Vector3.ZERO
	for i in range(points.size()):
		var p:=points[i]
		var dir:=(points[mini(i+1,points.size()-1)]-points[maxi(i-1,0)]).normalized()
		# Carry the ring's orientation along the limb so it does not twist.
		if i==0: side=_frame(dir)[0]
		else: side=(side-dir*side.dot(dir)).normalized()
		var front:=dir.cross(side).normalized()
		if i>0: along+=p.distance_to(points[i-1])
		var ring:=[]
		for k in range(sides+1):
			var a:=TAU*k/sides
			var n:=side*cos(a)+front*sin(a)
			var r:=radii[i]
			if flare>=0.0: r*=1.0+0.35*pow(maxf(0.0,cos(5.0*a+flare)),2.0)*exp(-maxf(p.y,-0.4)/0.5)
			ring.append([p+n*r,n,Vector2(float(k)/sides,along),Vector2(r,radii[0])])
		rings.append(ring)
	for i in range(rings.size()-1):
		for k in range(sides):
			var a:Array=rings[i][k]
			var b:Array=rings[i][k+1]
			var c:Array=rings[i+1][k+1]
			var d:Array=rings[i+1][k]
			for v in [a,c,b,a,d,c]:
				st.set_color(info)
				st.set_normal(v[1])
				st.set_uv(v[2])
				st.set_uv2(v[3])
				st.add_vertex(v[0])

## Where a point sits in its tree's crown, for shading: how far out (0 at the core, 1 at
## 1.2 times the outline) and which way the crown's surface faces there. Broadleaf crowns
## are taken as their ellipsoid. A conifer's is a cone, widest at its foot: as an
## ellipsoid, its skirt would face the ground and the middle of its cone count as deep
## inside, and the whole tree would draw nearly black.
static func _crown_shell(p:Vector3,tree_plan:Dictionary) -> Array:
	var species:=int(tree_plan.species)
	if species<SPRUCE:
		var rel:=(p-Vector3(tree_plan.centre))/Vector3(tree_plan.radii)
		return [clampf(rel.length(),0.0,1.2)/1.2,(rel/Vector3(tree_plan.radii)).normalized()]
	var shape:String=SPECIES[species].crown
	var width:float=tree_plan.width
	var bole:float=tree_plan.bole
	var span:=maxf(float(tree_plan.height)-bole,0.5)
	var t:=clampf((p.y-bole)/span,0.0,1.0)
	var room:=maxf(envelope(shape,t)*width,0.3)
	# The outline's slope (metres of radius per metre of height; negative, as it narrows).
	var lo:=maxf(t-0.03,0.0)
	var hi:=minf(t+0.03,1.0)
	var slope:=(envelope(shape,hi)-envelope(shape,lo))*width/((hi-lo)*span)
	var across:=Vector2(p.x,p.z)
	var d:=across.length()
	var out:=Vector3(across.x,0.0,across.y)/d if d>0.01 else Vector3.ZERO
	# Surface of revolution d = r(y): its outward normal is (x/d, -r'(y), z/d). Under the
	# lowest whorl the skirt's underside faces down.
	var normal:=(out-Vector3.UP*slope).normalized() if d>0.01 else Vector3.UP
	if p.y<bole: normal=normal.lerp(Vector3.DOWN,smoothstep(bole,bole-1.0,p.y)*0.6).normalized()
	return [clampf(d/room,0.0,1.2)/1.2,normal]

## A leaf card: the spray's stem at the card's bottom edge sits at the twig. Its vertex
## normals lean out from the crown's centre, and CUSTOM0 carries the card's own face (so
## the leaf shader can tilt each leaf by the atlas normal) and, in w, the species plus the
## cluster's random number.
static func _emit_card(st:SurfaceTool,card:Array,scale:float,tree_plan:Dictionary) -> void:
	var at:Vector3=card[0]
	var facing:Vector3=card[1]
	var toward:Vector3=card[2]
	var size:float=float(card[3])*scale
	var tile:int=card[4]
	var tint:Color=card[5]
	var right:=toward.cross(facing).normalized()
	var cell:=Vector2(tile%ATLAS_COLUMNS,tile/ATLAS_COLUMNS)/Vector2(ATLAS_COLUMNS,ATLAS_ROWS)
	var span:=Vector2(1.0/ATLAS_COLUMNS,1.0/ATLAS_ROWS)
	var centre:Vector3=tree_plan.centre
	var height:float=tree_plan.height
	var h:=size*0.5
	# The far level's larger cards sit a little further in, keeping the crown's outline. A
	# conifer's instead keeps its tip where the near card's is and grows back along the
	# branch: its crown is a dense shell of fronds, and far cards reaching past the near
	# ones would shade the whole sunlit shell (the far level casts every tree's shadow).
	var conifer:=int(tree_plan.species)>=SPRUCE
	var start:=at-toward*size*0.08+(centre-at).normalized()*(scale-1.0)*float(card[3])*0.5
	if conifer: start=at-toward*(float(card[3])*0.08+(size-float(card[3])))
	# Near cards fold down their middle (wings 22 degrees below the spine), so no view sees
	# a card wholly edge-on; far ones stay flat (the fold is lost at that size).
	var fold:=0.38 if scale<=1.0 else 0.0
	var wing:=right*h*cos(fold)
	var drop:=-facing*h*sin(fold)
	var corners:=[[start-wing+drop,Vector2(0,1)],[start,Vector2(0.5,1)],[start+wing+drop,Vector2(1,1)],[start+wing+drop+toward*size,Vector2(1,0)],[start+toward*size,Vector2(0.5,0)],[start-wing+drop+toward*size,Vector2(0,0)]]
	# Each corner's place off the spine (across it along right, below it along the face),
	# so the leaf shader can turn the card about its spine toward the viewer (CUSTOM1).
	var across:=h*cos(fold)
	var below:=h*sin(fold)
	var offsets:=[Vector2(-across,below),Vector2.ZERO,Vector2(across,below),Vector2(across,below),Vector2.ZERO,Vector2(-across,below)]
	# A folded card is two quads either side of its spine; a flat one needs only one.
	for index in ([0,4,1,0,5,4,1,3,2,1,4,3] if fold>0.0 else [0,3,2,0,5,3]):
		var corner:Array=corners[index]
		var p:Vector3=corner[0]
		var shell:=_crown_shell(p,tree_plan)
		var outer:float=shell[0]
		var crown:Vector3=shell[1]
		st.set_color(Color(tint.r,tint.g,tint.b,outer))
		st.set_normal((facing*0.25+crown*0.75).normalized())
		st.set_tangent(Plane(right,-1.0))
		# The card's face, and its species plus its cluster's random number (for autumn).
		st.set_custom(0,Color(facing.x,facing.y,facing.z,float(tree_plan.species)+clampf(float(card[6]),0.0,0.98)))
		var offset:Vector2=offsets[index]
		st.set_custom(1,Color(offset.x,offset.y,0.0,0.0))
		st.set_uv(cell+Vector2(corner[1])*span)
		st.set_uv2(Vector2(fposmod(at.x*3.1+at.z*1.7,1.0),maxf(p.y,0.0)/float(tree_plan.get("sway_height",height))))
		st.add_vertex(p)

static func _proxy(tree_plan:Dictionary) -> ArrayMesh:
	var st:=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var centre:Vector3=tree_plan.centre
	var radii:Vector3=Vector3(tree_plan.radii)*Vector3(0.85,0.95,0.85)
	var rings:=6
	var sides:=10
	for i in range(rings):
		for k in range(sides):
			var quad:=[]
			for c in [[i,k],[i,k+1],[i+1,k+1],[i+1,k]]:
				var th:=PI*float(c[0])/rings
				var ph:=TAU*float(c[1])/sides
				quad.append(centre+Vector3(sin(th)*cos(ph)*radii.x,cos(th)*radii.y,sin(th)*sin(ph)*radii.z))
			for v in [quad[0],quad[2],quad[1],quad[0],quad[3],quad[2]]: st.add_vertex(v)
	var r:=maxf(0.2,float(tree_plan.base_radius))
	var top:=centre.y
	for k in range(8):
		var a:=TAU*k/8.0
		var b:=TAU*(k+1)/8.0
		var p0:=Vector3(cos(a)*r,0,sin(a)*r)
		var p1:=Vector3(cos(b)*r,0,sin(b)*r)
		for v in [p0,p1,p1+Vector3(0,top,0),p0,p1+Vector3(0,top,0),p0+Vector3(0,top,0)]: st.add_vertex(v)
	st.generate_normals()
	return st.commit()
