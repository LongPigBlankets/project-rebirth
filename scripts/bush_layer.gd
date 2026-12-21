extends "res://scripts/stone_batch.gd"
## The valley's bushes (bush_library.gd) as one detail layer: a detail batch per kind and
## variant, drawn like the stones and with the trees' materials. They grow in organic
## patterns, not spread evenly:
## - in drifts, where a broad, warped noise field peaks;
## - in a ring round the woods and lone trees, 3 to 13 m from their trunks;
## - as the odd one out in the open;
## - in clumps of one to four around each spot that takes, the first the largest.
## Neighbouring clumps tend to be the same kind (a slow noise field chooses between
## squat and waist-high), and the wispy saplings favour the water's edge and the woods'.
## They keep off water and the swamp, steep ground, the camp, trees' trunks, and other
## resources. Like stones, they vanish where a building (or its doors and work spots)
## takes the ground (update_clearings).
const Bushes=preload("res://scripts/bush_library.gd")
const GrassField=preload("res://scripts/grass_field.gd")
const NorthSwamp=preload("res://scripts/north_swamp.gd")
## Metres between candidate spots, and how far bushes may grow past the map's edge.
const SPACING:=4.0
const PAST_EDGE:=30.0
## Bushes this near the camp's centre would stand in the settlers' way.
const CAMP_CLEAR:=28.0
## Beyond this distance no bush is drawn (the strategy camera sees them all).
const LIMIT:=320.0
## Share of a bush's crown radius where no grass grows beneath it.
const CORE:=0.5

## Every bush: kind, variant, transform (as planted; hidden ones are drawn at zero scale).
var bushes:Array[Dictionary]=[]

func plant(terrain,model) -> void:
	var trees:=_Points.new(8.0)
	var sites:=_Points.new(8.0)
	for resource in model.resources:
		var at:=Definitions.tile_center(DataSchema.vector2i_value(resource.cell))
		if resource.good=="wood": trees.add(Vector2(at.x,at.z))
		else: sites.add(Vector2(at.x,at.z))
	for pile in model.ground_goods:
		var at:=Definitions.tile_center(DataSchema.vector2i_value(pile.cell))
		sites.add(Vector2(at.x,at.z))
	var drifts:=FastNoiseLite.new()
	drifts.seed=73103
	drifts.frequency=0.02
	drifts.fractal_type=FastNoiseLite.FRACTAL_FBM
	drifts.fractal_octaves=3
	drifts.domain_warp_enabled=true
	drifts.domain_warp_amplitude=20.0
	drifts.domain_warp_frequency=0.015
	var kinds:=FastNoiseLite.new()
	kinds.seed=29117
	kinds.frequency=0.035
	var planted:=_Points.new(4.0)
	var radius_of:={}
	var groups:={}
	var index:=0
	for gz in range(floori((-50.0-PAST_EDGE)/SPACING),ceili((200.0+PAST_EDGE)/SPACING)):
		for gx in range(floori((-100.0-PAST_EDGE)/SPACING),ceili((250.0+PAST_EDGE)/SPACING)):
			var seed_at:=Vector2((gx+lerpf(0.1,0.9,GrassField.spot_hash(gx,gz,41)))*SPACING,(gz+lerpf(0.1,0.9,GrassField.spot_hash(gx,gz,42)))*SPACING)
			var chance:=_chance(terrain,seed_at,trees,drifts)
			if chance<=0.0 or GrassField.spot_hash(gx,gz,43)>=chance: continue
			# A clump: bigger in the drifts, the first bush the largest.
			var clump:=1+int(GrassField.spot_hash(gx,gz,44)*(1.0+3.0*smoothstep(0.1,0.5,chance)))
			var wet_here:float=terrain.wetness(seed_at.x,seed_at.y)
			var tree_gap:=trees.nearest(seed_at)
			for b in range(clump):
				var h:=func(salt:int) -> float: return GrassField.spot_hash(gx*7+b,gz*7+b,salt)
				var angle:float=h.call(45)*TAU
				var at:=seed_at+Vector2(cos(angle),sin(angle))*(0.0 if b==0 else lerpf(1.3,3.0,h.call(46)))
				if not _fits(terrain,at,trees,sites): continue
				# Which kind: wispy saplings by the water and at wood edges; squat or
				# waist-high by a slow field, so neighbours tend to match.
				var wispy:=0.05+0.55*smoothstep(0.06,0.18,wet_here)*(1.0-smoothstep(0.26,0.32,wet_here))+0.12*(1.0-smoothstep(6.0,12.0,tree_gap))
				var kind:int=Bushes.WISPY if h.call(47)<wispy else (Bushes.SQUAT if kinds.get_noise_2d(at.x,at.y)*0.5+0.5+(h.call(48)-0.5)*0.3<0.5 else Bushes.WAIST)
				var variant:=int(h.call(49)*Bushes.VARIANTS)%Bushes.VARIANTS
				var size:=lerpf(0.8,1.15,h.call(50))*(1.12 if b==0 and clump>1 else 1.0)
				var plan:Dictionary=Bushes.plan(kind,variant)
				var reach:=float(plan.width)*size
				# Clumped bushes may touch, never stand inside one another.
				var crowded:=false
				for other in planted.near(at,reach+1.6):
					if other.distance_to(at)<(reach+float(radius_of[other]))*0.7: crowded=true
				if crowded: continue
				planted.add(at)
				radius_of[at]=reach
				var yaw:float=h.call(51)*TAU
				var transform:=Transform3D(Basis(Vector3.UP,yaw).scaled(Vector3(size,size*lerpf(0.9,1.1,h.call(52)),size)),Vector3(at.x,float(terrain.surface_height(at.x,at.y))-0.03,at.y))
				var key:=Vector2i(kind,variant)
				if not groups.has(key): groups[key]=[] as Array[Transform3D]
				groups[key].append(transform)
				bushes.append({"kind":kind,"variant":variant,"transform":transform,"index":index})
				index+=1
	var meshes:={}
	for key in groups: meshes[key]=[Bushes.mesh(key.x,key.y,0),Bushes.mesh(key.x,key.y,1),null]
	build(groups,meshes,null,LIMIT)
	terrain.detail_batches.append_array(batches)

## How likely a spot is to start a clump: drifts, a ring round the trees, a sprinkle.
func _chance(terrain,at:Vector2,trees:_Points,drifts:FastNoiseLite) -> float:
	var outside:=GrassField.outside_map(at.x,at.y)
	if outside>PAST_EDGE: return 0.0
	var drift:=smoothstep(0.56,0.78,drifts.get_noise_2d(at.x,at.y)*0.5+0.5)
	var gap:=trees.nearest(at)
	var edge:=smoothstep(3.0,5.0,gap)*(1.0-smoothstep(7.0,13.0,gap))
	return 0.012+0.3*drift+0.22*edge

## Whether a bush may stand here.
func _fits(terrain,at:Vector2,trees:_Points,sites:_Points) -> bool:
	if GrassField.outside_map(at.x,at.y)>PAST_EDGE: return false
	if at.distance_to(GrassField.CAMP)<CAMP_CLEAR: return false
	if float(terrain.wetness(at.x,at.y))>0.3: return false
	if at.y<-10.0 and at.x>=90.0 and at.x<150.0 and NorthSwamp.marsh(at.x,at.y)>0.15: return false
	if trees.nearest(at)<3.0 or sites.nearest(at)<2.5: return false
	var rise:=Vector2(float(terrain.surface_height(at.x+0.5,at.y))-float(terrain.surface_height(at.x-0.5,at.y)),float(terrain.surface_height(at.x,at.y+0.5))-float(terrain.surface_height(at.x,at.y-0.5))).length()
	return rise<0.55

## Hides the bushes where the ground is cleared for buildings, their doors and work
## spots, bridges and the like (terrain_layer.gd's clearing image: one texel per 2 m tile,
## from the map origin), and shows them again when the ground is free. Returns the cores
## of the bushes left standing, as stone footprints (x, z, radius / 0.8): grass does not
## grow up through a bush (it grows to its rim, and leans over it).
func update_clearings(clearings:Image) -> Array[Vector3]:
	var cores:Array[Vector3]=[]
	if clearings==null: return cores
	var hidden:={}
	var origin:=Definitions.valley_region().position
	for bush in bushes:
		var t:Transform3D=bush.transform
		var reach:=float(Bushes.plan(bush.kind,bush.variant).width)*t.basis.x.length()*0.6
		var cleared:=false
		for offset in [Vector2.ZERO,Vector2(reach,0),Vector2(-reach,0),Vector2(0,reach),Vector2(0,-reach)]:
			var p:Vector2=Vector2(t.origin.x,t.origin.z)+offset
			var tx:=floori(p.x/Definitions.TILE_SIZE)-origin.x
			var tz:=floori(p.y/Definitions.TILE_SIZE)-origin.y
			if tx>=0 and tz>=0 and tx<clearings.get_width() and tz<clearings.get_height() and clearings.get_pixel(tx,tz).r>0.5:
				cleared=true
				break
		if cleared: hidden[bush.index]=true
		else: cores.append(Vector3(t.origin.x,t.origin.z,reach/0.6*CORE/0.8))
	for bush in bushes:
		bush.hidden=hidden.has(bush.index)
		var t:Transform3D=bush.transform
		t.origin-=bush.cell.position
		if bush.hidden: t=Transform3D(Basis.from_scale(Vector3.ZERO),t.origin)
		bush.cell.multimesh.set_instance_transform(bush.slot,t)
	return cores

## Where each bush is drawn: its kind's batch, the cell it falls in and its slot there.
## Cells take their bushes in planting order, as detail_batch.gd partitions them.
func build(groups:Dictionary,meshes:Dictionary,material:Material,limit:float) -> void:
	super.build(groups,meshes,material,limit)
	var keys:=groups.keys()
	keys.sort()
	var filled:={}
	for bush in bushes:
		var batch=batches[keys.find(Vector2i(bush.kind,bush.variant))]
		var o:Vector3=bush.transform.origin
		var cell:=batch.get_node("Cell_%d_%d"%[floori(o.x/batch.cell_size),floori(o.z/batch.cell_size)]) as MultiMeshInstance3D
		bush.cell=cell
		bush.slot=int(filled.get(cell,0))
		bush.hidden=false
		filled[cell]=bush.slot+1

## Points on a grid of buckets, for nearest-neighbour questions.
class _Points:
	var size:float
	var buckets:={}
	func _init(bucket:float) -> void: size=bucket
	func add(p:Vector2) -> void:
		var key:=Vector2i(floori(p.x/size),floori(p.y/size))
		if not buckets.has(key): buckets[key]=[]
		buckets[key].append(p)
	func near(p:Vector2,reach:float) -> Array:
		var out:=[]
		var r:=ceili(reach/size)
		var c:=Vector2i(floori(p.x/size),floori(p.y/size))
		for dz in range(-r,r+1):
			for dx in range(-r,r+1):
				for q in buckets.get(c+Vector2i(dx,dz),[]): out.append(q)
		return out
	func nearest(p:Vector2,reach:float=16.0) -> float:
		var best:=INF
		for q in near(p,reach): best=minf(best,p.distance_to(q))
		return best
