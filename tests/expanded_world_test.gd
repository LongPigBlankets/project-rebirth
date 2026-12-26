extends SceneTree
const Swash=preload("res://scripts/swash.gd")
const Land=preload("res://scripts/world_extent.gd")
const Elevation=preload("res://scripts/terrain_elevation.gd")
const Session=preload("res://scripts/simulation_session.gd")
var failed:=0
var checks:=0
func check(ok:bool,desc:String) -> void:
	checks+=1
	if not ok:
		failed+=1
		if failed<12: push_error(desc)
func _init() -> void:
	run.call_deferred()
func run() -> void:
	var swell:=Swash.new()
	var waves:=swell.sample(876543.21).duplicate()
	var energy:=0.0
	for component in waves:
		check(component.y>0.0 and absf(component.x)<=component.y+0.00001 and absf(component.z)<=PI,"All waves advance inland with bounded phase")
		energy+=component.w*component.w*0.5
	check(absf(energy-0.27*0.27)<0.000001 and waves.size()==12,"Swell energy is conserved")
	check(waves!=swell.sample(876544.21) and waves==swell.sample(876543.21),"Swell clock rewinds with a loaded game")
	var period:=Swash.TIDE_PERIOD
	check(is_zero_approx(Swash.tide_height(0.)) and is_zero_approx(Swash.tide_height(.5*period)),"Mean tide crossings")
	check(is_equal_approx(Swash.tide_height(.25*period),Swash.TIDE_AMPLITUDE),"High tide")
	check(is_equal_approx(Swash.tide_height(.75*period),-Swash.TIDE_AMPLITUDE),"Low tide")
	var earlier:=Swash.tide_height(6480.)
	check(is_equal_approx(Swash.tide_height(6480.+period*10000.),earlier),"Long saves keep the same tide phase")
	check(Swash.tide_height(6480.)==earlier,"Rewinding the water clock restores the tide")
	var w:=WorldState.new()
	w.create_map(42)
	var nav:=w.navigation
	check(Definitions.map_region().size==Vector2i(5000,11300) and nav.region.get_area()==85425,"The extended field keeps its sparse navigation")
	var lo:=INF
	var hi:=-INF
	for x in range(-2350,2350,29):
		var shoreline:=Land.shore(x*2.0+1.0)
		lo=minf(shoreline,lo)
		hi=maxf(shoreline,hi)
		var first_dry:=ceili(shoreline/2.0)
		var wet:=Vector2i(x,first_dry-1)
		var dry:=Vector2i(x,first_dry)
		check(Land.sea(wet) and not w.walkable(wet) and not Land.sea(dry),"Northern waterline at "+str(x))
		if Land.bank(x*2.0+1.0,first_dry*2.0+1.0)>1.0: check(w.walkable(dry),"Dry beach at "+str(x))
	check(hi-lo>1000 and hi< -8400 and lo> -9900,"Coastal headlands and bays")
	for z in range(-8000,9601,67):
		check(Land.mountain(-5000,z)==1.0 and Land.mountain(5000,z)==1.0,"Both long sides rise to a ridge")
	var west:=Vector2i(-1595,5245)
	var east:=Vector2i(20,5145)
	check(Land.region_name(west)=="Southwest highlands" and Land.region_name(east)=="Southeast uplands","Basins belong to the regions they open into")
	for p in [west,east]:
		check(w.walkable(p) and Land.camera_limit(p.x*2)>=p.y*2,"The player can visit "+str(p))
		check(w.placement_error("storage",p,0,-1,true).is_empty(),"Build on a plateau "+str(p))
	for p in [Vector2i(-1750,6000),Vector2i(-950,5800),Vector2i(1250,5075),Vector2i(1900,6150)]:
		check(not w.walkable(p) and Land.region_name(p).is_empty(),"Closed beyond the mountains "+str(p))
		check(nav.get_id_path(west,p).is_empty() and not w.teleport(w.settlers[0],Definitions.tile_center(p)),"No path or teleport beyond the rim")
		check(not w.placement_error("storage",p,0,-1,true).is_empty(),"No construction beyond the rim")
	# Follow the ridge from the far side of the lake, across the divide, back
	# into the southwest and up to the west wall. Low foothills sit in front.
	for summit in [Vector2i(4560,10900),Vector2i(1700,12300),Vector2i(-200,11050),
			Vector2i(-960,9860),Vector2i(-2200,10900),Vector2i(-4230,10850),Vector2i(-4350,9550)]:
		check(Land.ground(summit.x,summit.y)>115,"Southern ridge "+str(summit))
	check(Land.ground(-2200,10900)>Land.ground(-2200,10000)+70,"Western ridge recedes beyond the low slopes")
	check(Land.bank(2050,11200)<-100 and not w.walkable(Vector2i(1025,5600)),"The lake is beyond the playable rim")
	check(Land.ground(2050,11200)>Land.ground(2260,9800) and Land.ground(2260,9800)>Land.ground(1360,-7470),"Lake drains downhill through the future dam site")
	for p in [Vector2i(2300,9990),Vector2i(2260,9800),Vector2i(1430,7990),Vector2i(1810,4460),Vector2i(1030,-160),Vector2i(735,-5680)]:
		check(Land.bank(p.x,p.y)<-55,"Wide main river "+str(p))
	check(not w.walkable(Vector2i(1130,4900)) and Land.mountain(2260,9800)==0.0,"The future dam site is open water")
	for peak in [Vector2i(-655,-1545),Vector2i(380,2265),Vector2i(1495,-2080),
			Vector2i(-1775,695),Vector2i(-1120,2630),Vector2i(-1825,3460),Vector2i(1765,3640),Vector2i(1480,3605)]:
		check(not w.walkable(peak) and Land.level(peak)>60,"Inland mountain divides block movement")
	for mouth in [Vector2i(-1675,-4275),Vector2i(1815,-4445),Vector2i(680,-3735)]:
		check(not w.walkable(mouth) and Land.bank(mouth.x*2+1,mouth.y*2+1)<0,"River or delta is wet")
	# Measure the contiguous channel west of the recurved spit at the
	# 2 m simulation resolution. Do not count sea or the sheltered bay.
	var widths:=PackedInt32Array()
	for z in [-9401,-9521,-9631]:
		var width:=0
		for x in range(1401,1961,2):
			if Land.bank(x,z)<0. and z>Land.shore(x): width+=2
			elif width>0: break
		widths.append(width)
	print("Delta channel widths (m) ",widths)
	check(widths[0]>90 and widths[1]>widths[0]*1.5 and widths[2]>widths[1]*1.4,"Estuary flares towards the sea")
	check(w.walkable(Vector2i(900,-4828)) and w.walkable(Vector2i(935,-4816)),"Dry spit connects to the beach")
	for tile in [Vector2i(880,-4855),Vector2i(915,-4816)]:
		check(not Land.sea(tile) and not w.walkable(tile),"Wet sandbar and sheltered channel")
		check(not w.placement_error("storage",tile,0,-1,true).is_empty(),"No building on estuary water")
	for gate in Land.blockades.values():
		check(not w.walkable(gate.tiles[0]),"Blocked low crossing "+str(gate.id))
	for t in [Vector2i(-2499,0),Vector2i(2498,35),Vector2i(4,-4998),Vector2i(15,4998),Vector2i(2500,0)]:
		check(not w.walkable(t),"Blocked perimeter "+str(t))
		check(not w.placement_error("storage",t,0,-1,true).is_empty(),"No buildings in surf or on ridges")
	var course=preload("res://scripts/river_course.gd")
	for y in range(-80,50):
		var channel:Vector2i=course.west_span(y)
		for bank in [channel.x-1,channel.y+1]:
			check(Elevation.level(w.terrain_heights,Vector2i(bank,y))>=course.west_level(y*2.0+1.0)-0.25,"Both upstream banks stand above the rapids")
	var rivers=preload("res://scripts/outer_rivers.gd")
	var cap:=Vector2i(179,rivers.north_bank(179))
	check(w.walkable(cap) and not w.walkable(cap+Vector2i(0,7)),"The river cap only blocks the wet part of the bank")
	var seed:=w.depot
	var coast:=Vector2i(-200,-4406)
	var start:=Time.get_ticks_usec()
	var route:=nav.get_id_path(seed,coast)
	print("Route ",route.size()," tiles in ",(Time.get_ticks_usec()-start)/1000.0," ms, native ",nav.native_searches)
	check(not route.is_empty() and route.front()==seed and route.back()==coast,"Valley to north beach")
	for i in range(1,route.size()):
		var delta:=route[i]-route[i-1]
		check(w.walkable(route[i]) and w.terrain_edge_allowed(route[i-1],route[i]) and delta.length_squared() in [1,2],"Illegal route step "+str(route[i]))
	if OS.get_environment("REBIRTH_SIM")=="rust":
		check(nav.native_searches>0 and nav._native!=null,"Native routing for the expanded map")
	var northwest:=Vector2i(-2310,-4660)
	var southeast:=Vector2i(2290,4810)
	var across:=nav.get_id_path(northwest,southeast)
	check(across.size()>=southeast.y-northwest.y+1 and across.front()==northwest and across.back()==southeast,"Travel the length of the world")
	for i in range(1,across.size()):
		var step:=across[i]-across[i-1]
		check(w.walkable(across[i]) and step.length_squared() in [1,2] and w.terrain_edge_allowed(across[i-1],across[i]),"Illegal step on cross-country route")
	print("Route signatures ",hash(route)," ",hash(across)," across ",across.size())
	# From the settlement to each of the other six regions, one delta island
	# and both banks of the lake outlet at the future dam.
	var sites: Array[Vector2i]=[Vector2i(0,-3875),Vector2i(-1940,-370),Vector2i(-1890,2000),Vector2i(-1700,4325),
			Vector2i(1745,2840),Vector2i(1640,4715),Vector2i(300,-4450),Vector2i(1085,4900),Vector2i(1175,4900),
			Vector2i(-1800,5550)]
	var summits:Array[Vector2i]=[Vector2i(-1350,-2845),Vector2i(1640,-2570),Vector2i(1160,-1930),Vector2i(2140,-505),
			Vector2i(-1285,-1390),Vector2i(-1465,-145),Vector2i(-995,1910),Vector2i(-2065,1120),
			Vector2i(-2180,3530),Vector2i(-1995,4275),Vector2i(1845,1655),Vector2i(2190,3585),
			Vector2i(1260,4405),Vector2i(-225,4420),west,east]
	for summit in summits:
		check(w.placement_error("storage",summit,0,-1,true).is_empty(),"Usable plateau "+str(summit))
		sites.append(summit)
	for site in sites:
		var journey:=nav.get_id_path(seed,site)
		check(not journey.is_empty() and journey.front()==seed and journey.back()==site,"Regional trip to "+str(site))
		print("Regional route ",site," ",journey.size()," steps, signature ",hash(journey))
		for j in range(1,journey.size()):
			var prev:=journey[j-1]
			var next:=journey[j]
			check(w.walkable(next) and (prev-next).length_squared() in [1,2] and w.terrain_edge_allowed(prev,next),"Invalid regional route step "+str(next))
	var coast_block:=coast+Vector2i(0,3)
	var alternate:=nav.detour(coast,coast+Vector2i(0,6),[coast_block])
	check(not alternate.is_empty() and not alternate.has(coast_block) and w.walkable(coast_block),"Temporary obstacle detours do not persist")
	var sea_hit=Elevation.raycast({},Vector3(1100,350,-9900),Vector3.DOWN)
	check(sea_hit!=null and absf(sea_hit.y-Land.SEA_LEVEL)<0.01,"Picking stops at sea level")
	var tile:=Vector2i(890,-905)
	var b=w.place_building("storage",tile,0,true)
	check(b!=null and not w.walkable(tile),"Distant site blocks navigation")
	var sess=Session.new(w)
	sess.publish()
	check(not sess.snapshot.walkable(tile) and sess.snapshot.walkable(coast),"Sparse overlay published")
	nav.set_point_solid(coast,true)
	check(not w.walkable(coast) and sess.snapshot.walkable(coast),"Published obstacles remain detached from later edits")
	nav.set_point_solid(coast,false)
	var s:SettlerData=w.settlers[0]
	var edge_start:=Vector2i(123,30)
	while edge_start.y<95 and (not w.walkable(edge_start) or not w.walkable(edge_start+Vector2i.RIGHT)): edge_start.y+=1
	check(w.teleport(s,Definitions.tile_center(edge_start)),"Walkable near original rim")
	var exit_tile:=edge_start+Vector2i(22,0)
	check(w.command_move(s,exit_tile),"Cross old east boundary")
	w.needs_enabled=false
	for i in 20: w.advance(60)
	check(Definitions.world_tile(s.position)==exit_tile,"Movement beyond dense grid "+str(s.position))
	check(w.teleport(s,Definitions.tile_center(coast)) and w.command_move(s,coast+Vector2i(0,30)),"Beach travel")
	var start_z:=s.position.z
	w.advance(60)
	check(s.position.z>start_z,"Movement on external slopes")
	# Start at lower, dry foothills identified by tools/terrain/access.py.
	# Exercise the actual movement loop as well as checking the map routes.
	var approaches:Array[Vector2i]=[
		Vector2i(-1657,-2823),Vector2i(1803,-2720),Vector2i(950,-1806),Vector2i(1954,-727),
		Vector2i(-1473,-1229),Vector2i(-1679,-350),Vector2i(-1296,1999),Vector2i(-1842,1352),
		Vector2i(-2077,3775),Vector2i(-1921,4018),Vector2i(1612,1608),Vector2i(2115,3325),
		Vector2i(960,4315),Vector2i(-445,4434),Vector2i(-1508,5072),Vector2i(69,5082)]
	check(approaches.size()==summits.size(),"Every plateau has a foot approach")
	for k in summits.size():
		var start_tile:=approaches[k]
		var finish:=summits[k]
		var rise:=Land.level(finish)-Land.level(start_tile)
		var climb:=nav.get_id_path(start_tile,finish)
		check(rise>5.0 and not climb.is_empty(),"A lower approach reaches "+str(finish))
		var biggest:=0.0
		for j in range(1,climb.size()):
			var a:=climb[j-1]
			var b_tile:=climb[j]
			biggest=maxf(biggest,absf(Land.level(a)-Land.level(b_tile)))
			check(w.walkable(b_tile) and w.terrain_edge_allowed(a,b_tile),"Foot route crosses a cliff "+str(b_tile))
		print("Foot ascent ",finish," rise ",snappedf(rise,.01)," max step ",snappedf(biggest,.0001)," signature ",hash(climb))
		check(w.teleport(s,Definitions.tile_center(start_tile)) and not s.driving and w.command_move(s,finish),"Walk uphill "+str(finish))
		# Budget for every step being a diagonal climbed at half speed.
		var minutes:=ceili(climb.size()*2.83/(s.walking_speed()*.5*60.0))+2
		var effort:=0.0
		var elapsed_minutes:=0
		for minute in minutes:
			elapsed_minutes+=1
			w.Movement.advance(w,60.0)
			effort+=s.uphill_seconds
			if s.path.is_empty(): break
		print("Foot arrival ",finish," minutes ",elapsed_minutes," uphill seconds ",roundi(effort))
		check(effort>0.0,"Climbing must incur uphill effort "+str(finish))
		check(s.path.is_empty() and Definitions.world_tile(s.position)==finish,"Arrive on foot at %s, stopped at %s"%[finish,s.position])
	for face in [Vector2i(1265,-1835),Vector2i(-1130,1800),Vector2i(-1985,1285),Vector2i(-2100,4165)]:
		var other:Vector2i=face+Vector2i.DOWN
		check(w.walkable(face) and w.walkable(other) and absf(Land.level(face)-Land.level(other))>Elevation.STEP
			and not w.terrain_edge_allowed(face,other) and not w.terrain_edge_allowed(other,face),"Cliff blocks both directions "+str(face))
	var path:=OS.get_environment("TMPDIR").path_join("expanded-world-%d.json"%OS.get_process_id()) if not OS.get_environment("TMPDIR").is_empty() else "user://expanded-world-%d.json"%OS.get_process_id()
	var edit:=Vector2i(1400,1700)
	w.terrain_heights[edit]=0.0
	check(w.place_building("storage",west,0,true)!=null,"Build on the western shelf")
	var pad:=west+Vector2i(12,0)
	w.terrain_heights[pad]=95.5
	check(w.save_to(path)==OK,"Save")
	var restored:=WorldState.load_from(path)
	check(restored!=null and restored.terrain_heights.get(pad)==95.5 and not restored.walkable(west),"High plateau edits and buildings survive reload")
	check(restored!=null and restored.terrain_heights.has(edit) and restored.terrain_heights[edit]==0 and not restored.walkable(tile),"Save restores sparse edits and buildings")
	check(restored!=null and restored.settlers[0].position.is_equal_approx(s.position),"Distant position restored")
	# Move a real driver over sloping outer tiles with the same movement path
	# used in the native differential tests.
	var ford:=Vector2i(935,4560)
	var crossing:=Vector2i(50,-50)
	check(w.walkable(ford) and Land.bank(1871,9121)<-55,"The marked ford is open")
	check(not w.placement_error("storage",ford,0,-1,true).is_empty(),"Keep the ford clear of buildings")
	for trip in 2:
		var driver:SettlerData=w.settlers[trip+1]
		var start_tile:=Vector2i(300,-4450) if trip==0 else ford-crossing
		check(w.teleport(driver,Definitions.tile_center(start_tile)),"Set up regional driver")
		var cart:=w.Carts.create(w,start_tile,"lorry")
		driver.driving=true
		driver.cart_id=cart.id
		cart.driver=driver.id
		cart.fuel_metres=1000.0
		var finish:=start_tile+Vector2i(0,85) if trip==0 else ford+crossing
		check(w.command_move(driver,finish,false),"Lorry accepts an external route")
		for i in 30:
			w.Movement.advance(w,60.0)
			if driver.path.is_empty(): break
		check(Definitions.world_tile(driver.position)==finish,"Lorry reaches the requested tile "+str(driver.position))
	DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	print("EXPANDED_WORLD ",checks," checks, ",failed," failures")
	quit(1 if failed else 0)
