extends SceneTree
## Two neighbouring tiles of deep running water on either side of the line between two hydraulic pages.
static func deep_pair(w:WorldState) -> Vector2i:
	for tile in Anywhere.places(400,func(at): return Land.bank(at.x*2.+1.,at.y*2.+1.)<-12. and not Land.sea(at) and at.y*2.-Land.shore(at.x*2.+1.)>600. and Reach.address(at)!=Reach.address(at+Vector2i.UP) and not Reach.VALLEY.has_point(at),11,400000):
		var page:=Reach.new(w,Reach.address(tile)); var at:Vector2i=tile-page.key*Reach.N+Reach.SHIFT
		if Reach.wet(w,tile+Vector2i.UP) and page.profile[page.sim.index(at.x,at.y)]>2. and page.current[page.sim.index(at.x,at.y)].y<0.: return tile
	return Vector2i.MAX
## Water between the last kilometre of river and the sea.
static func estuary(want:int) -> Array[Vector2i]:
	return Anywhere.places(want,func(at): return not Land.sea(at) and Land.bank(at.x*2.+1.,at.y*2.+1.)<-4. and at.y*2.-Land.shore(at.x*2.+1.)<500.,12,400000)
const Rivers=preload("res://scripts/water/active_rivers.gd")
const Reach=Rivers.Reach
const Anywhere=preload("res://tests/any_map.gd")
const Land=preload("res://scripts/world_extent.gd")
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
	# Only the disturbed cells need hydraulic pages. The sea stays visual.
	for tile in Anywhere.places(3,func(at): return Land.sea(at),13): check(rivers.disturb(w,tile)==null,"No hydraulic pages offshore")
	var mouth:=estuary(12); var seaward:=0
	check(mouth.size()==12,"Rivers reach the sea")
	for point in mouth:
		var page:=rivers.disturb(w,point)
		check(page!=null,"Estuary water at "+str(point))
		if page==null: continue
		var local:Vector2i=point-page.key*Reach.N+Reach.SHIFT
		var index:=page.sim.index(local.x,local.y)
		check(page.profile[index]>0.,"The riverbed lies under the water at "+str(point))
		check(not w.walkable(point),"Tidal exposure cannot open a crossing")
		seaward+=int(page.current[index].y<=0.)
	check(seaward*2>mouth.size(),"Current moves seaward")
	# Two adjacent pages in the deep main channel: material crosses the
	# shared face, instead of being deleted and reintroduced as clean water.
	var tile:=deep_pair(w)
	check(tile!=Vector2i.MAX,"A deep reach that crosses two pages")
	if tile==Vector2i.MAX: quit(1); return
	var a:=rivers.disturb(w,tile)
	var b:=rivers.disturb(w,tile+Vector2i.UP)
	check(a!=null and b!=null and a!=b,"Northward through-flow across two pages")
	if a==null or b==null: quit(1); return
	check(rivers.emit(w,tile,.5),"Pollution enters only the local river")
	check(is_equal_approx(rivers.withdraw(w,tile,.002),.002),"Drink withdrawal")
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
	var deep:=deep_pair(w)
	for tile in [deep,deep+Vector2i.UP,estuary(1)[0]]:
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
			var starter:Dictionary=separate._rivers.frame()
			for k in starter: check(starter[k]==rivers.frame()[k],"Remote reach cannot alter the starter current %s"%k)
		if (i+1)%180==0:
			for r in monitored:
				budget(r)
				var max_change:=0.
				for j in r.profile.size():
					if r.profile[j]>0.: max_change=maxf(max_change,absf(r.sim.surface(j)-r.stage[j]))
				check(max_change<.25,"Stable open boundary, max level change %.3f m"%max_change)
				print("Hour ",w.elapsed/3600.," reach ",r.key," max level change %.4f m"%max_change)
