extends RefCounted
## The valley's bushes, grown like small trees (tree_library.gd) but from several stems at
## the root instead of a trunk. They are drawn by the tree library, with its bark and leaf
## materials, so they share the trees' shading, wind, seasons and leaf cards that turn
## toward the viewer.
##   squat  a low, dense mound wider than tall: small lobed leaves, like hawthorn
##   waist  a rounded shrub about waist high: oval leaves, like hazel
##   wispy  a loose fountain of thin, dark, arching whips, small leaves sparse along them,
##          like willow or hazel regrowth
## Three variants of each; bush_layer.gd plants them.
const Trees=preload("res://scripts/tree_library.gd")

enum {SQUAT,WAIST,WISPY}
const NAMES:=["squat","waist","wispy"]
const COUNT:=3
const VARIANTS:=3
## Per kind: the tree species whose leaves it wears (and bark, unless "bark" names
## another); height and crown radius (metres); stems from the root and how far they lean
## from upright (degrees); how much they arch over; leaf clusters, cards per cluster and
## card size (metres); stem radius.
const KINDS:=[
	{"species":Trees.OAK,"height":Vector2(0.6,0.95),"radius":Vector2(0.75,1.15),"stems":Vector2i(7,10),"lean":Vector2(38.0,72.0),"droop":0.35,"clusters":Vector2i(20,26),"cards":4,"card":0.5,"stem_radius":0.018},
	{"species":Trees.ELM,"height":Vector2(1.0,1.35),"radius":Vector2(0.6,0.85),"stems":Vector2i(6,9),"lean":Vector2(12.0,38.0),"droop":0.25,"clusters":Vector2i(18,24),"cards":4,"card":0.62,"stem_radius":0.016},
	{"species":Trees.BIRCH,"bark":Trees.ELM,"height":Vector2(1.5,2.1),"radius":Vector2(0.7,1.0),"stems":Vector2i(6,9),"lean":Vector2(12.0,38.0),"droop":0.9,"clusters":Vector2i(16,22),"cards":2,"card":0.36,"stem_radius":0.0085},
]

static var _plans:={}
static var _meshes:={}

## A bush's mesh at a level of detail (0 near, 1 far), bark and leaves as the trees'.
static func mesh(kind:int,variant:int,level:int) -> ArrayMesh:
	var key:=Vector3i(kind,variant,level)
	if not _meshes.has(key): _meshes[key]=Trees._draw(plan(kind,variant),level)
	return _meshes[key]

## A bush's structure, in the tree library's plan format: stems and side shoots (limbs:
## points, radii, order) and leaf cards.
static func plan(kind:int,variant:int) -> Dictionary:
	var key:=Vector2i(kind,variant)
	if _plans.has(key): return _plans[key]
	var p:Dictionary=KINDS[kind]
	var rng:=RandomNumberGenerator.new()
	rng.seed=61331+kind*977+variant*131
	var species:int=p.species
	var height:=rng.randf_range(p.height.x,p.height.y)
	var width:=rng.randf_range(p.radius.x,p.radius.y)
	# The crown: an ellipsoid resting on the ground, or for the whips' fountain its upper
	# two thirds.
	var bottom:=height*(0.3 if kind==WISPY else 0.04)
	var centre:=Vector3(0.0,(bottom+height)*0.5,0.0)
	var radii:=Vector3(width,maxf((height-bottom)*0.5,0.2),width)
	var limbs:=[]
	var cards:=[]
	var lines:=[]
	var stem_radius:=float(p.stem_radius)
	# Stems from a small root crown, each leaning out to its own side, long enough to reach
	# a little short of the crown's outline, then arching over.
	var stems:=rng.randi_range(p.stems.x,p.stems.y)
	var turn:=rng.randf()*TAU
	for s in range(stems):
		var az:=turn+s*2.39996+rng.randf_range(-0.3,0.3)
		var out:=Vector3(cos(az),0.0,sin(az))
		var lean:=deg_to_rad(rng.randf_range(p.lean.x,p.lean.y))
		var d:=(Vector3.UP*cos(lean)+out*sin(lean)).normalized()
		var start:=out*rng.randf_range(0.02,0.08)+Vector3(0.0,-0.04,0.0)
		var length:=_reach(start,d,centre,radii)*rng.randf_range(0.85,1.0)
		# Whips reach the full height, then arch over and out.
		if kind==WISPY: length=height/cos(lean)*rng.randf_range(0.75,1.0)
		var stem:=Trees._limb(start,d,length,Vector3.DOWN,float(p.droop),5,rng,0.07)
		var r:=stem_radius*rng.randf_range(0.8,1.15)
		var stem_radii:=PackedFloat32Array()
		for i in range(stem.size()): stem_radii.append(r*lerpf(1.0,0.25,float(i)/(stem.size()-1)))
		limbs.append([stem,stem_radii,1])
		lines.append(stem)
		# Side shoots carry the leaves out into the crown.
		for k in range(rng.randi_range(1,3)):
			var along:=rng.randf_range(0.35,0.8)
			var from:=Trees._along(stem,along)
			var side:=out.rotated(Vector3.UP,rng.randf_range(-1.2,1.2))
			var shoot_dir:=(Trees._along_dir(stem,along)*0.5+side*0.6+Vector3.UP*0.2).normalized()
			var shoot:=Trees._limb(from,shoot_dir,length*rng.randf_range(0.3,0.5),Vector3.DOWN,float(p.droop),3,rng,0.1)
			var clipped:=Trees._inside(shoot,PackedFloat32Array([r*0.55,r*0.4,r*0.25,r*0.12]),centre,radii,0.98)
			limbs.append([clipped[0],clipped[1],2])
			lines.append(clipped[0])
	# Leaf clusters: through the crown, thickest toward its surface (never below the
	# ground), or along the whips' upper parts. Each cluster sits on a short twig from the
	# nearest stem or shoot, and its cards reach away from it.
	var clusters:=rng.randi_range(p.clusters.x,p.clusters.y)
	for c in range(clusters):
		var pos:Vector3
		if kind==WISPY:
			# Sparse small sprays along the whips' outer parts, just off them.
			var whip:PackedVector3Array=lines[rng.randi()%lines.size()]
			pos=Trees._along(whip,rng.randf_range(0.4,1.0))+Vector3(rng.randf_range(-0.06,0.06),rng.randf_range(-0.03,0.06),rng.randf_range(-0.06,0.06))
		else:
			var dir:=Vector3(rng.randf_range(-1.0,1.0),rng.randf_range(-0.6,1.0),rng.randf_range(-1.0,1.0)).normalized()
			pos=centre+dir*radii*(1.0-0.5*pow(rng.randf(),2.0))
			pos.y=maxf(pos.y,height*0.12)
		var nearest:=Vector3.ZERO
		var best:=INF
		for line in lines:
			for q in line:
				var gap:=(q as Vector3).distance_squared_to(pos)
				if gap<best:
					best=gap
					nearest=q
		var gap:=sqrt(best)
		var away:=(pos-nearest)/gap if gap>0.06 else Vector3(pos.x,0.0,pos.z).normalized()
		if away.length()<0.1: away=Vector3.RIGHT
		if gap>0.08 and gap<0.6:
			var twig:=Trees._limb(nearest,away,gap,Vector3.DOWN if species==Trees.BIRCH else Vector3.UP,0.3,2,rng,0.12)
			limbs.append([twig,PackedFloat32Array([0.006,0.004,0.002]),2])
		var hang:=(away+Vector3.DOWN*0.8).normalized() if species==Trees.BIRCH else away
		var shade:=Trees._cluster_shade(rng)
		var cluster:=rng.randf()
		var spread:=float(p.card)*0.3
		for k in range(int(p.cards)):
			var at:=pos+Vector3(rng.randf_range(-spread,spread),rng.randf_range(-spread,spread)*0.6,rng.randf_range(-spread,spread))
			cards.append(Trees._card(at,hang,float(p.card)*rng.randf_range(0.8,1.15),species,false,rng,shade,cluster))
	# The leaf shader sways cards by the square of their height share, sized for trees (a
	# tenth of a metre at a crown's top); the stems do not sway. Measured against three
	# times the bush's height, a bush's leaves move a centimetre or so and stay on their
	# stems.
	var result:={"species":species,"bark":int(p.get("bark",species)),"height":height,"bole":bottom,"width":width,"base_radius":stem_radius,"centre":centre,"radii":radii,"limbs":limbs,"cards":cards,"sway_height":height*3.0}
	_plans[key]=result
	return result

## How far along d from start the ray leaves the ellipsoid (centre, radii).
static func _reach(start:Vector3,d:Vector3,centre:Vector3,radii:Vector3) -> float:
	var a:=d/radii
	var b:=(start-centre)/radii
	var aa:=a.dot(a)
	var ab:=a.dot(b)
	var disc:=ab*ab-aa*(b.dot(b)-1.0)
	if disc<=0.0: return radii.y
	return maxf((-ab+sqrt(disc))/aa,0.2)
