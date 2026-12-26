extends RefCounted
## One 32 m square. Coordinates outside the reach are in two-metre game tiles.
const Solver=preload("res://scripts/water/surface_water.gd")
const Land=preload("res://scripts/world_extent.gd")
const Survey=preload("res://scripts/river_shoals.gd")
const Course=preload("res://scripts/river_course.gd")
const N:=16
const SHIFT:=Vector2i(0,8)
const VALLEY:=Rect2i(-270,-150,504,504)
const SIDES:=[Vector2i.RIGHT,Vector2i.DOWN,Vector2i.LEFT,Vector2i.UP]
var key:Vector2i
var sim:Solver
var stage:=PackedFloat64Array()
var current:=PackedVector2Array()
var profile:=PackedFloat64Array()
var border:=PackedFloat32Array()
var until:=0.
var _open:Dictionary={}
var _exchange:Dictionary={}

static func address(tile:Vector2i) -> Vector2i:
	return Vector2i((tile.x>>4),((tile.y+SHIFT.y)>>4))

static func wet(world,tile:Vector2i) -> bool:
	if VALLEY.has_point(tile): return world.water_tiles.has(tile)
	return Land.REGION.has_point(tile) and not Land.sea(tile) and Land.bank(tile.x*2.+1.,tile.y*2.+1.)<0.

static func _survey(image:Image,sample:Vector2) -> Color:
	var base:=Vector2i(sample.floor())
	base=base.clamp(Vector2i.ZERO,image.get_size()-Vector2i(2,2))
	var f:=sample-Vector2(base)
	var a:=image.get_pixelv(base).lerp(image.get_pixelv(base+Vector2i.RIGHT),f.x)
	var b:=image.get_pixelv(base+Vector2i.DOWN).lerp(image.get_pixelv(base+Vector2i.ONE),f.x)
	return a.lerp(b,f.y)

static func surveyed_flow(p:Vector2) -> Vector2:
	var q:=_survey(Survey.MAP,(p-Vector2(Land.CORNER))*.1)
	return (Vector2(q.r,q.g)*255.-Vector2(128.,128.))*(1.18/127.)

func _init(world,k:Vector2i,saved:Solver=null) -> void:
	key=k
	var origin:=key*N-SHIFT
	sim=saved if saved!=null else Solver.new(N,N,2.)
	for a in [stage,current,profile,border,sim.grade_x,sim.grade_z]: a.resize(N*N)
	for i in N*N:
		var tile:=origin+Vector2i(i%N,i/N)
		var p:=Vector2(tile)*2.+Vector2.ONE
		if not wet(world,tile):
			if saved==null: sim.bed[i]=world.Elevation.level(world.terrain_heights,tile)
			continue
		if VALLEY.has_point(tile):
			stage[i]=world.water_level(tile)
			var pond:=tile.x>60 and tile.x<85 and tile.y>=58 and tile.y<76
			profile[i]=1.25 if pond else .81
			# Follow the broad north and west crossings drawn by the valley.
			if p.x< -100.: current[i]=Vector2(0.,.56)
			elif p.y< -65. and p.x> -27.: current[i]=Vector2(.8,0.)
			elif not pond:
				var delta:=Course.west_centre(p.y+1.)-Course.west_centre(p.y-1.) if tile.x<0 else Course.main_centre(p.y+1.)-Course.main_centre(p.y-1.)
				current[i]=Vector2(delta,2.).normalized()*.74
		else:
			stage[i]=Land.ground(p.x,p.y)
			var distance:=-Land.bank(p.x,p.y)
			var depth:=.12+minf(3.8,.17*distance)+.54*smoothstep(0.,3.,distance)
			# Same 5 m sandbar profile as channel_bed.gdshaderinc.
			if p.y<Land.CORNER.y+2000.:
				var fill:=_survey(Land.estuary,(p-Vector2(Land.CORNER)+Vector2(0.,400.))*.2).r
				depth=lerpf(depth,minf(depth,.16),fill)
			profile[i]=lerpf(minf(depth,.2),depth,smoothstep(32.,126.,Land._attribute(p.x,p.y,3)))
			current[i]=surveyed_flow(p)
		if saved==null:
			sim.depth[i]=profile[i]
			sim.bed[i]=stage[i]-profile[i]
	if saved==null:
		_raise_rocks(origin)
		sim.quality.seed_loose(.5)
		sim.seal_initial_state()
	# The survey records stage in whole centimetres. Recover the unresolved
	# fall from the current using the solver's own Manning roughness.
	for i in N*N:
		if profile[i]==0.: continue
		if i%N+1<N:
			sim.grade_x[i]=grade(i,self,i+1,true)
			if saved==null: sim.face_x[i]=initial_flux(i,i+1,true)
		if i/N+1<N:
			sim.grade_z[i]=grade(i,self,i+N,false)
			if saved==null: sim.face_z[i]=initial_flux(i,i+N,false)

func _raise_rocks(origin:Vector2i) -> void:
	# Exposed boulders displace water. Pebbles and small cobbles remain
	# sub-grid roughness and retain their high resolution visual wakes.
	var lo:=Vector2i((Vector2(origin)/80.).floor())
	var hi:=Vector2i((Vector2(origin+Vector2i.ONE*(N-1))/80.).floor())
	for z in range(lo.y,hi.y+1):
		for x in range(lo.x,hi.x+1):
			for rock:Vector4 in Survey.bars.get(Vector2i(x,z),[]):
				if rock.w<.65: continue
				var local:=Vector2i(floori(rock.x*.5),floori(rock.z*.5))-origin
				if not sim.valid_cell(local.x,local.y): continue
				var i:=sim.index(local.x,local.y)
				if profile[i]<=0.: continue
				var remaining:=maxf(0.,1.-PI*rock.w*rock.w/4.)
				sim.depth[i]=minf(sim.depth[i],profile[i]*remaining)
				sim.bed[i]=stage[i]-sim.depth[i]+(.12 if remaining==0. else 0.)

func initial_flux(i:int,j:int,east:bool) -> float:
	var wet_fraction:=minf(sim.depth[i]/profile[i],sim.depth[j]/profile[j]) if profile[j]>0. else 0.
	return wet_fraction*discharge(i,self,j,east)

func discharge(i:int,other,j:int,east:bool) -> float:
	var speed:Vector2=(current[i]+other.current[j])*.5
	return (speed.x if east else speed.y)*2.*minf(profile[i],other.profile[j])

func grade(i:int,other,j:int,east:bool) -> float:
	var depth:=minf(profile[i],other.profile[j])
	if depth<=0.: return 0.
	var q:=discharge(i,other,j,east)
	var fall:=q*absf(q)*sim.roughness*sim.roughness/(2.*pow(depth,10./3.))
	var measured:float=stage[i]-other.stage[j]
	return clampf(fall-measured,-.014,.014)

func connect_pages(live:Dictionary) -> void:
	_open.clear()
	_exchange.clear()
	sim.sources.clear()
	sim.drains.clear()
	sim.quality.source_concentration.clear()
	border.fill(1.)
	for side:Vector2i in SIDES:
		if live.has(key+side): continue
		# A prescribed inflow alone can fill a page faster than it drains.
		# Use the surveyed discharge plus an outgoing shallow-water wave
		# (celerity sqrt(g*h)) to relax the stage at each open boundary.
		for k in N:
			var i:=(N-1 if side.x>0 else 0) if side.x else k
			i+=N*((N-1 if side.y>0 else 0) if side.y else k)
			if profile[i]>0.:
				var q:=current[i].dot(Vector2(side))*profile[i]*2.
				var edge:Vector2=_open.get(i,Vector2.ZERO)
				_open[i]=edge+Vector2(q,2.*sqrt(9.81*profile[i]))
			for r in 3:
				var j:=i-r*(side.x+side.y*N)
				border[j]=minf(border[j],smoothstep(0.,3.,r))

func prepare_boundary() -> void:
	for i in _open:
		var law:Vector2=_open[i]
		var rate:=law.x+law.y*(sim.surface(i)-stage[i])
		_exchange[i]=rate
		if rate>0.: sim._demand[i]+=rate*sim.dt

func commit_boundary() -> void:
	for i in _exchange:
		var rate:float=_exchange[i]
		if rate>0.:
			var volume:=rate*sim.dt*sim._scale[i]
			var silt:float=sim.quality.concentration[i]*volume
			var waste:float=sim.quality.pollutant_concentration[i]*volume
			sim.drained_volume+=volume
			sim.depth[i]-=volume*.25
			sim.quality.suspended[i]-=silt
			sim.quality.discharged_mass+=silt
			sim.quality.pollutant[i]-=waste
			sim.quality.pollution_discharged+=waste
		else:
			var volume:float=-rate*sim.dt
			sim.depth[i]+=volume*.25
			sim.source_volume+=volume
			sim.quality.suspended[i]+=volume*.015
			sim.quality.added_mass+=volume*.015

func pixels() -> PackedFloat32Array:
	var data:=PackedFloat32Array()
	data.resize(N*N*8)
	for i in N*N:
		if profile[i]<=0.: continue
		var v:=sim.velocity(i)
		var a:=(i+(i/N)*N)*4
		data[a]=v.x
		data[a+1]=v.y
		data[a+2]=sim.surface(i)-stage[i]
		data[a+3]=sim.depth[i]
		a+=N*4
		data[a]=sim.quality.mixing[i]
		data[a+1]=sim.quality.kg_per_m3(sim,i)
		data[a+2]=sim.quality.pollutant[i]/maxf(.001,sim.depth[i]*4.)
		data[a+3]=border[i]
	return data
