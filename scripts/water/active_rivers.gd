extends RefCounted
## Camera-independent water activity. A settled bank stays live. A one-off
## withdrawal or discharge keeps its reach awake for two calendar hours.
const Reach=preload("res://scripts/water/river_reach.gd")
const Link=preload("res://scripts/water/reach_link.gd")
const Weather=preload("res://scripts/weather.gd")
const Bridges=preload("res://scripts/bridge_layout.gd")
const Solver=Reach.Solver
const N:=Reach.N
const CADENCE:=Solver.STEP*Definitions.GAME_SECONDS_PER_REAL_SECOND
const WATER_SITES:=["pump","water_wheel","hydro_turbine","kaplan_turbine","dam","tent","storage","mixed_store_g1","mixed_store_g2"]
var pages:Dictionary[Vector2i,Reach]={}
var live:Dictionary[Vector2i,Reach]={}
class Group:
	var reaches:Array[Reach]=[]
	var links:Array[Link]=[]

var _groups:Array[Group]=[]
var _pinned:Dictionary={}
var _wheels:Dictionary={}
var _site_revision:=-1
var _dirty:=false
var _pending:=0.
var _frame:Dictionary={}

static func nearest(world,area:Rect2i,radius:int) -> Vector2i:
	var centre:=area.get_center()
	var p:=Vector2(centre)*2.+Vector2.ONE
	var nearby:=area.grow(radius)
	if not nearby.intersects(Reach.VALLEY) and Reach.Land.bank(p.x,p.y)>nearby.size.length()*2.+5.: return Vector2i.MAX
	var best:=Vector2i.MAX
	var distance:=INF
	for z in range(nearby.position.y,nearby.end.y):
		for x in range(nearby.position.x,nearby.end.x):
			var tile:=Vector2i(x,z)
			var d:=centre.distance_squared_to(tile)
			if d<distance and Reach.wet(world,tile):
				distance=d
				best=tile
	return best

func _page(world,k:Vector2i) -> Reach:
	if not pages.has(k): pages[k]=Reach.new(world,k)
	return pages[k]

func disturb(world,tile:Vector2i) -> Reach:
	if not Reach.wet(world,tile): return null
	var k:=Reach.address(tile)
	var r:=_page(world,k)
	r.until=world.elapsed+2.*Definitions.SECONDS_PER_HOUR
	if not live.has(k): _dirty=true
	return r

func withdraw(world,tile:Vector2i,volume:float) -> float:
	var r:=disturb(world,tile)
	if r==null: return 0.
	var local:=tile-r.key*N+Reach.SHIFT
	var taken:=r.sim.withdraw(r.sim.index(local.x,local.y),volume)
	return taken.get("volume",0.)

func bank_edit(world,rect:Rect2i) -> void:
	var target:=nearest(world,rect,1)
	if target==Vector2i.MAX: return
	disturb(world,target)
	var area:=rect.grow(1)
	for z in range(area.position.y,area.end.y):
		for x in range(area.position.x,area.end.x):
			var tile:=Vector2i(x,z)
			var k:=Reach.address(tile)
			if not pages.has(k) or Reach.wet(world,tile): continue
			var local:=tile-k*N+Reach.SHIFT
			pages[k].sim.set_bed(local.x,local.y,world.Elevation.level(world.terrain_heights,tile))

func emit(world,tile:Vector2i,kg:float) -> bool:
	var target:=nearest(world,Rect2i(tile,Vector2i.ONE),3)
	if target==Vector2i.MAX: return false
	var r:=disturb(world,target)
	var local:=target-r.key*N+Reach.SHIFT
	return r.sim.quality.pollute(r.sim.index(local.x,local.y),kg)

func _index_sites(world) -> void:
	_site_revision=world._lookup.warm_revision
	var previous:=_pinned
	_pinned={}
	_wheels.clear()
	for b in world.buildings:
		if not (b.kind in WATER_SITES or Bridges.supports(b.kind)): continue
		if not world.usable_building(b): continue
		var tile:=nearest(world,Rect2i(b.tile,b.footprint()),3)
		if b.kind=="water_wheel":
			tile=b.tile+world.Industry.rotate(Vector2i(0,1),b.quarter_turns,Vector2i(3,3))
			if not Reach.wet(world,tile): continue
		if tile==Vector2i.MAX: continue
		var k:=Reach.address(tile)
		_pinned[k]=true
		_page(world,k)
		if b.kind=="water_wheel": _wheels[b.id]=tile
	if previous!=_pinned: _dirty=true

func _connect(now:float) -> void:
	_dirty=false
	live.clear()
	_groups.clear()
	var keys:=pages.keys()
	keys.sort()
	for k in keys:
		var r:=pages[k]
		if _pinned.has(k) or r.until>now or not r.sim.dams.is_empty(): live[k]=r
	# A deep channel may require shorter CFL substeps. Only neighbouring
	# pages share that step. Activity elsewhere cannot change this river.
	var found:={}
	for root in live:
		if found.has(root): continue
		var group:=Group.new()
		group.reaches.append(live[root])
		found[root]=true
		var index:=0
		while index<group.reaches.size():
			var r:=group.reaches[index]
			r.connect_pages(live)
			for side:Vector2i in Reach.SIDES:
				var neighbour:=r.key+side
				if not live.has(neighbour): continue
				if not found.has(neighbour):
					found[neighbour]=true
					group.reaches.append(live[neighbour])
				if side.x>0 or side.y>0:
					group.links.append(Link.new(r,live[neighbour],side.x>0))
			index+=1
		_groups.append(group)

func advance(world,calendar_seconds:float) -> void:
	_pending+=calendar_seconds
	while _pending+.0000001>=CADENCE:
		_pending=maxf(0.,_pending-CADENCE)
		var now:float=world.elapsed-_pending
		if _site_revision!=world._lookup.warm_revision: _index_sites(world)
		for k in live:
			if not _pinned.has(k) and live[k].until<=now and live[k].sim.dams.is_empty():
				_dirty=true
				break
		if _dirty: _connect(now)
		if live.is_empty():
			if not _frame.is_empty(): _frame={}
			continue
		var rain:=Weather.rain(now/Definitions.SECONDS_PER_HOUR,world.cache_seed)
		for r in live.values():
			r.sim.rain_mps=rain*.018/3600.
			r.sim.quality.agitators.clear()
		for id in _wheels:
			var b=world.get_building(id)
			if b==null or not b.stats.get("power_running",false): continue
			var tile:Vector2i=_wheels[id]
			var r:=live[Reach.address(tile)]
			var local:=tile-r.key*N+Reach.SHIFT
			r.sim.quality.agitators[r.sim.index(local.x,local.y)]=.9
		for group in _groups: _step(group)
		_frame={}
		for k in live: _frame[k]=live[k].pixels()
		_frame.make_read_only()

func _step(group:Group) -> void:
	# Use a common CFL step across every coupled face. Distant rivers have
	# no pages in this list and take no part in hydraulic time stepping.
	var remaining:=Solver.STEP
	var reaches:=group.reaches
	while remaining>1e-10:
		var deepest:=.05
		for r:Reach in reaches:
			for depth in r.sim.depth: deepest=maxf(deepest,depth)
		var dt:=minf(remaining,.7/sqrt(9.81*deepest))
		for r:Reach in reaches:
			r.sim.dt=dt
			r.sim.prepare_flux()
			r.prepare_boundary()
		for link in group.links: link.prepare()
		for r:Reach in reaches: r.sim.commit_flux()
		for link in group.links: link.commit()
		for r:Reach in reaches:
			r.commit_boundary()
			r.sim.finish_flux()
		remaining-=dt

func frame() -> Dictionary:
	# Each tick replaces the packed pixels. No solver or world is handed to
	# the view, and unchanged ticks can reuse the previously uploaded atlas.
	return _frame

func save() -> Dictionary:
	var records:=[]
	for k in pages:
		var r:=pages[k]
		# Godot can round even full-precision JSON on parse. Encode just the
		# validated, object-free solver record losslessly inside the world save.
		records.append([k.x,k.y,r.until,Marshalls.variant_to_base64(r.sim.to_dict(),false)])
	return {"pending":_pending,"pages":records}

func restore(world,data:Variant) -> bool:
	if not data is Dictionary or not data.get("pages") is Array: return false
	if not Solver._number(data.get("pending")) or data.pending<0 or data.pending>=CADENCE: return false
	_pending=data.pending
	for record in data.pages:
		if not record is Array or record.size()!=4 or not record[3] is String: return false
		for i in 3:
			if not Solver._number(record[i]): return false
		var k:=Vector2i(record[0],record[1])
		if k.x!=record[0] or k.y!=record[1] or pages.has(k) or record[2]<0: return false
		if not Reach.Land.REGION.intersects(Rect2i(k*N-Reach.SHIFT,Vector2i(N,N))): return false
		var encoded=Marshalls.base64_to_variant(record[3],false)
		if not encoded is Dictionary or encoded.get("width")!=N or encoded.get("height")!=N or encoded.get("cell_size")!=2.: return false
		var sim=Solver.from_dict(encoded)
		if sim==null: return false
		var r:=Reach.new(world,k,sim)
		r.until=record[2]
		pages[k]=r
	_index_sites(world)
	_connect(world.elapsed)
	for k in live: _frame[k]=live[k].pixels()
	_frame.make_read_only()
	return true
