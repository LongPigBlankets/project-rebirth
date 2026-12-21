extends SceneTree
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
	var swell:=preload("res://scripts/swash.gd").new()
	var waves:=swell.sample(876543.21).duplicate()
	var energy:=0.0
	for component in waves:
		check(component.x>0.0 and absf(component.y)<=component.x+0.00001 and absf(component.z)<=PI,"All waves advance inland with bounded phase")
		energy+=component.w*component.w*0.5
	check(absf(energy-0.27*0.27)<0.000001 and waves.size()==12,"Swell energy is conserved")
	check(waves!=swell.sample(876544.21) and waves==swell.sample(876543.21),"Swell clock rewinds with a loaded game")
	var w:=WorldState.new()
	w.create_map(42)
	var nav:=w.navigation
	check(Definitions.map_region().size==Vector2i(5000,10000) and nav.region.get_area()==85425,"The full 200 km² does not allocate a full grid")
	for side in 3:
		for n in range(-10000,10000,11):
			var d:=Land.width(n,Land.phases[side])
			check(d>=50.0 and d<=200.0,"Edge width")
	for t in [Vector2i(-2400,0),Vector2i(2498,35),Vector2i(4,-4998),Vector2i(15,4998),Vector2i(2500,0)]:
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
	var coast:=Vector2i(-2240,0)
	var start:=Time.get_ticks_usec()
	var route:=nav.get_id_path(seed,coast)
	print("Route ",route.size()," tiles in ",(Time.get_ticks_usec()-start)/1000.0," ms, native ",nav.native_searches)
	check(not route.is_empty() and route.front()==seed and route.back()==coast,"Valley to west beach")
	for i in range(1,route.size()):
		var delta:=route[i]-route[i-1]
		check(w.walkable(route[i]) and w.terrain_edge_allowed(route[i-1],route[i]) and delta.length_squared() in [1,2],"Illegal route step "+str(route[i]))
	if OS.get_environment("REBIRTH_SIM")=="rust":
		check(nav.native_searches>0 and nav._native!=null,"Native routing for the expanded map")
	var northwest:=Vector2i(-2090,-4850)
	var southeast:=Vector2i(2290,4810)
	var across:=nav.get_id_path(northwest,southeast)
	check(across.size()>=9661 and across.front()==northwest and across.back()==southeast,"Travel the length of the world")
	for i in range(1,across.size()):
		var step:=across[i]-across[i-1]
		check(w.walkable(across[i]) and step.length_squared() in [1,2] and w.terrain_edge_allowed(across[i-1],across[i]),"Illegal step on cross-country route")
	print("Route signatures ",hash(route)," ",hash(across)," across ",across.size())
	var coast_block:=coast+Vector2i(3,0)
	var alternate:=nav.detour(coast,coast+Vector2i(6,0),[coast_block])
	check(not alternate.is_empty() and not alternate.has(coast_block) and w.walkable(coast_block),"Temporary obstacle detours do not persist")
	var sea_hit=Elevation.raycast({},Vector3(-4900,350,1100),Vector3.DOWN)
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
	check(w.teleport(s,Definitions.tile_center(coast)) and w.command_move(s,Vector2i(-2210,0)),"Beach travel")
	var x:=s.position.x
	w.advance(60)
	check(s.position.x>x,"Movement on external slopes")
	var path:=OS.get_environment("TMPDIR").path_join("expanded-world-%d.json"%OS.get_process_id()) if not OS.get_environment("TMPDIR").is_empty() else "user://expanded-world-%d.json"%OS.get_process_id()
	var edit:=Vector2i(1400,1700)
	w.terrain_heights[edit]=0.0
	check(w.save_to(path)==OK,"Save")
	var restored:=WorldState.load_from(path)
	check(restored!=null and restored.terrain_heights.has(edit) and restored.terrain_heights[edit]==0 and not restored.walkable(tile),"Save restores sparse edits and buildings")
	check(restored!=null and restored.settlers[0].position.is_equal_approx(s.position),"Distant position restored")
	# Move a real driver over sloping outer tiles with the same movement path
	# used in the native differential tests.
	var driver:SettlerData=w.settlers[1]
	var start_tile:=Vector2i(-1940,300)
	check(w.teleport(driver,Definitions.tile_center(start_tile)),"Set up coastal driver")
	var cart:=w.Carts.create(w,start_tile,"lorry")
	driver.driving=true
	driver.cart_id=cart.id
	cart.driver=driver.id
	cart.fuel_metres=1000.0
	var finish:=start_tile+Vector2i(85,0)
	check(w.command_move(driver,finish,false),"Lorry accepts an external route")
	for i in 30:
		w.Movement.advance(w,60.0)
		if driver.path.is_empty(): break
	check(Definitions.world_tile(driver.position)==finish,"Lorry reaches the requested tile "+str(driver.position))
	DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	print("EXPANDED_WORLD ",checks," checks, ",failed," failures")
	quit(1 if failed else 0)
