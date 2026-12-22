extends SceneTree
const Rivers=preload("res://scripts/water/active_rivers.gd")
const Reach=Rivers.Reach
const Swash=preload("res://scripts/swash.gd")
var failures:=0
var checks:=0

func check(ok:bool,why:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(why)

func budget(r:Reach) -> void:
	check(absf(r.sim.balance_error())<.00001,"Water budget "+str(r.key))
	check(absf(r.sim.quality.balance_error())<.00001,"Silt budget "+str(r.key))
	check(absf(r.sim.quality.pollution_balance())<.00001,"Pollution budget "+str(r.key))
	for h in r.sim.depth:
		if not is_finite(h) or h<-.00000001:
			check(false,"Unstable depth "+str(h))
			break

func _init() -> void:
	var w:=WorldState.new()
	w.create_map(42)
	var rivers:=w._rivers
	check(rivers.live.is_empty(),"Map generation does not allocate a world water grid")
	w.advance(60.)
	check(rivers.live.is_empty(),"Half a hydraulic step")
	w.advance(60.)
	print("Starter reaches ",rivers.live.keys())
	check(rivers.live.size()>=1 and rivers.live.size()<10,"Starter banks activate locally")
	var boulder:=Vector4.ZERO
	for patch in Reach.Survey.bars.values():
		for stone:Vector4 in patch:
			if stone.w>boulder.w: boulder=stone
	var target:=Vector2i((Vector2(boulder.x,boulder.z)/2.).floor())
	check(Reach.wet(w,target),"Regional bar")
	var r:=rivers.disturb(w,target)
	if r==null: quit(1); return
	var obstacle:=false
	for i in Reach.N*Reach.N:
		if r.profile[i]>.2 and r.sim.depth[i]<.5*r.profile[i]: obstacle=true
	check(obstacle,"Large boulder obstructs the flow")
	# A submerged sandbar in the flared mouth used to be dry ground.
	# Only the disturbed cells need hydraulic pages. The sea stays visual.
	var bar:=Vector2i(880,-4855)-Definitions.Extent.ORIGIN/2
	var channel:=Vector2i(840,-4855)-Definitions.Extent.ORIGIN/2
	check(not rivers.pages.has(Reach.address(bar)),"Unvisited mouth has no solver")
	check(rivers.disturb(w,Vector2i(840,-4920)-Definitions.Extent.ORIGIN/2)==null,"No hydraulic pages offshore")
	for point in [bar,channel]:
		var page:=rivers.disturb(w,point)
		check(page!=null,"Estuary water at "+str(point))
		if page==null: quit(1); return
		var local:Vector2i=point-page.key*Reach.N+Reach.SHIFT
		var index:=page.sim.index(local.x,local.y)
		var depth:=page.profile[index]
		check(depth>.12 and depth<.55 if point==bar else depth>4.,"Shallow bar and deep channel")
		# Both sites lie in the full tidal range of the lower estuary.
		check((depth+Swash.tide_height(.75*Swash.TIDE_PERIOD)<0.)==(point==bar),"Low tide only exposes the bar")
		check(depth+Swash.tide_height(.25*Swash.TIDE_PERIOD)>0.,"Both sites submerged at high water")
		check(not w.walkable(point),"Tidal exposure cannot open a crossing")
		check(page.current[index].y<0.,"Current moves seaward")
	# Two adjacent pages in the deep main channel: material crosses the
	# shared face, instead of being deleted and reintroduced as clean water.
	var tile:=Vector2i(915,2232)-Definitions.Extent.ORIGIN/2
	var a:=rivers.disturb(w,tile)
	var b:=rivers.disturb(w,tile+Vector2i.UP)
	check(a!=null and b!=null and a!=b,"Northward through-flow across two pages")
	if a==null or b==null: quit(1); return
	check(rivers.emit(w,tile,.5),"Pollution enters only the local river")
	check(is_equal_approx(rivers.withdraw(w,tile,.002),.002),"Drink withdrawal")
	var north:=rivers.disturb(w,Vector2i(72,-50))
	check(north!=null and north.current.has(Vector2(.8,0.)),"North crossing flows east")
	var start:=Time.get_ticks_usec()
	for i in 12: w.advance(120.)
	print("12 steps including settlement: ",Time.get_ticks_usec()-start," us. Active ",rivers.live.size()," groups ",rivers._groups.size())
	check(b.sim.quality.pollution_added>0.,"Sediment and pollutants follow moving water over page boundaries")
	check(r.sim.quality.mass()>0. and r.sim.quality.mixing.count(0.)<r.sim.depth.size(),"Active current and sediment")
	for page in rivers.live.values(): budget(page)
	var frame:=rivers.frame()
	var held:PackedFloat32Array=frame[r.key].duplicate()
	w.advance(60.)
	# Product delivery and snapshots must retain skill progress alongside
	# the active water state, even when a save lands between solver steps.
	var workshop:=BuildingData.new()
	workshop.kind="workshop"
	w._deliver_product(workshop,{"good":"communications_equipment","grade":3},7.)
	var snapshot:=WorldSnapshot.new(w)
	check(snapshot.production_state.get("manual_comms")==7. and snapshot.river_frame.has(r.key),"Publish production and active reaches together")
	var path:="/tmp/rebirth-active-rivers.save"
	check(w.save_to(path)==OK,"Save rivers")
	var loaded:=WorldState.load_from(path)
	check(loaded!=null,"Read river pages")
	if loaded==null: quit(1); return
	check(loaded.production_state.get("manual_comms")==7.,"Production progress survives the river save")
	for k in rivers.live:
		check(loaded._rivers.live[k].sim.to_dict()==rivers.live[k].sim.to_dict(),"Exact hydraulic state restored "+str(k))
	loaded.advance(60.)
	w.advance(60.)
	check(held==frame[r.key],"Published water is detached")
	check(loaded._rivers.frame()==rivers.frame(),"The next step after loading agrees")
	var one:=WorldState.new()
	one.create_map(52)
	var five:=WorldState.new()
	five.create_map(52)
	for s in 10: one.advance_real_seconds(.2,1.)
	for s in 2: five.advance_real_seconds(.2,5.)
	check(one._rivers.frame()==five._rivers.frame() and one._rivers.save()==five._rivers.save(),"1x and 5x agree")
	w.elapsed+=3.*3600.
	w.advance(120.)
	check(not rivers.live.has(r.key),"An unattended reach sleeps")
	var time:=r.sim.elapsed
	w.advance(120.)
	check(time==r.sim.elapsed,"Dormant pages have zero steps")
	check(rivers.disturb(w,target)==r,"Return to the saved reach")
	w.advance(120.)
	check(time<r.sim.elapsed,"Reactivated reach steps again")
	for page in rivers.pages.values(): budget(page)
	stability()
	print("ACTIVE_RIVERS_TESTS ",checks," checks, ",failures," failures")
	quit(int(failures>0))

# Exercise a pair of deep reaches and an isolated estuary bar for one day.
# This catches a slow pile-up even if the mass budget balances.
func stability() -> void:
	var w:=WorldState.new()
	w.create_map(98)
	w._lookup.refresh_sites(w)
	var rivers:=w._rivers
	var monitored:Array[Reach]=[]
	for tile in [Vector2i(915,2232)-Definitions.Extent.ORIGIN/2,Vector2i(915,2231)-Definitions.Extent.ORIGIN/2,Vector2i(880,-4855)-Definitions.Extent.ORIGIN/2]:
		var r:=rivers.disturb(w,tile)
		r.until=Definitions.DAY_SECONDS+1.
		monitored.append(r)
	var separate:=WorldState.new()
	separate.create_map(98)
	separate._lookup.refresh_sites(separate)
	for i in 720:
		w.elapsed+=Rivers.CADENCE
		rivers.advance(w,Rivers.CADENCE)
		if i==0:
			separate.elapsed=w.elapsed
			separate._rivers.advance(separate,Rivers.CADENCE)
			check(separate._rivers.frame()[Vector2i(1,3)]==rivers.frame()[Vector2i(1,3)],"Remote reach cannot alter the starter current")
		if (i+1)%180==0:
			for r in monitored:
				budget(r)
				var max_change:=0.
				for j in r.profile.size():
					if r.profile[j]>0.: max_change=maxf(max_change,absf(r.sim.surface(j)-r.stage[j]))
				check(max_change<.25,"Stable open boundary, max level change %.3f m"%max_change)
				print("Hour ",w.elapsed/3600.," reach ",r.key," max level change %.4f m"%max_change)
