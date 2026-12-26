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
		push_error(desc)
const Anywhere=preload("res://tests/any_map.gd")
var w:WorldState
var nav
## A foot or wheel route is legal when every step is to a free neighbour the ground lets you reach.
func legal(route:Array[Vector2i],from:Vector2i,to:Vector2i,label:String) -> void:
	check(not route.is_empty() and route.front()==from and route.back()==to,"A route joins "+label)
	for i in range(1,route.size()):
		if w.walkable(route[i]) and (route[i]-route[i-1]).length_squared() in [1,2] and w.terrain_edge_allowed(route[i-1],route[i]): continue
		check(false,"Illegal step at %s: %s"%[route[i],label]); return
func arrive(s:SettlerData,minutes:int) -> float:
	var effort:=0.0
	for minute in minutes:
		w.Movement.advance(w,60.0); effort+=s.uphill_seconds
		if s.path.is_empty(): break
	return effort
func _init() -> void:
	run.call_deferred()
func run() -> void:
	swell(); w=WorldState.new(); w.create_map(42); w.needs_enabled=false; nav=w.navigation
	check(Definitions.map_region()==Land.REGION and nav.region==Land.CORE and Land.REGION.encloses(Land.CORE),"A detailed valley inside a wide, sparse world")
	coast(); rim()
	var found:=regions(); travel(found); climbs(found); edits(found)
	print("EXPANDED_WORLD ",checks," checks, ",failed," failures"); quit(1 if failed else 0)

## The sea and its waves do not depend on the map.
func swell() -> void:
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

## Wherever the shoreline runs, the sea is closed to walkers and the ground behind it is not sea.
func coast() -> void:
	var beaches:=0
	for x in range(Land.REGION.position.x+150,Land.REGION.end.x-150,29):
		var first_dry:=ceili(Land.shore(x*2.0+1.0)/2.0); var wet:=Vector2i(x,first_dry-1); var dry:=Vector2i(x,first_dry)
		if not Land.REGION.has_point(wet): continue
		check(Land.sea(wet) and not w.walkable(wet) and not Land.sea(dry),"The waterline at %d"%x)
		beaches+=int(w.walkable(dry))
	check(beaches>0,"People can walk on a beach")
	var offshore:=Anywhere.places(5,Land.sea)
	for tile in offshore:
		var p:=Definitions.tile_center(tile); var hit=Elevation.raycast({},Vector3(p.x,350,p.z),Vector3.DOWN)
		check(hit!=null and absf(hit.y-Land.SEA_LEVEL)<0.01,"Picking stops at the sea's surface")

## Nobody leaves the world, and nothing is built on its rim or in its rivers.
func rim() -> void:
	var r:=Land.REGION
	for i in range(60):
		var t:=i/59.0
		for tile:Vector2i in [Vector2i(r.position.x+int(t*(r.size.x-1)),r.position.y),Vector2i(r.position.x+int(t*(r.size.x-1)),r.end.y-1),Vector2i(r.position.x,r.position.y+int(t*(r.size.y-1))),Vector2i(r.end.x-1,r.position.y+int(t*(r.size.y-1)))]:
			check(not w.walkable(tile) and not w.placement_error("storage",tile,0,-1,true).is_empty(),"The edge of the world is closed at %s"%tile)
	var closed:=Anywhere.places(12,func(tile): return Land.region_name(tile).is_empty() and not Land.CORE.has_point(tile) and not Land.usable(tile),3)
	for tile in closed:
		check(nav.get_id_path(w.depot,tile).is_empty() and not w.teleport(w.settlers[0],Definitions.tile_center(tile)),"No way beyond the mountains to %s"%tile)
	var deep:=Anywhere.places(40,func(tile): return not Land.CORE.has_point(tile) and Land.bank(tile.x*2+1,tile.y*2+1)<-6.0 and not Land.sea(tile),4)
	check(deep.size()>10,"Rivers and lakes run through the wide world")
	for tile in deep: check(not w.placement_error("storage",tile,0,-1,true).is_empty(),"Nothing is built in open water, nor on a ford, at %s"%tile)
	for gate in Land.blockades.values(): check(not w.walkable(gate.tiles[0]),"A blocked crossing is closed until cleared: %s"%gate.id)

## Every named region can be reached from the camp and has somewhere to build.
func regions() -> Array[Vector2i]:
	var reached:Array[Vector2i]=[]
	for id in range(1,Land.REGIONS.size()):
		var title:String=Land.REGIONS[id]; var spots:=Anywhere.places(8,func(tile): return Land.region_id(tile)==id and w.walkable(tile),20+id)
		check(spots.size()==8,"There is open ground in the "+title)
		var here:=0; var room:=false
		for spot in spots:
			room=room or w.placement_error("storage",spot,0,-1,true).is_empty()
			var route:Array[Vector2i]=nav.get_id_path(w.depot,spot)
			if route.is_empty(): continue
			here+=1; reached.append(spot); legal(route,w.depot,spot,"the camp and the %s at %s"%[title,spot])
		check(here*2>=spots.size(),"Most of the %s is joined to the camp: %d of %d places"%[title,here,spots.size()]); check(room,"There is room to build in the "+title)
	if OS.get_environment("REBIRTH_SIM")=="rust": check(nav.native_searches>0 and nav._native!=null,"The compiled core finds the way in the wide world")
	return reached

func travel(found:Array[Vector2i]) -> void:
	# From one end of the world to the other.
	var north:Vector2i=found[0]; var south:Vector2i=found[0]
	for tile in found:
		if tile.y<north.y: north=tile
		if tile.y>south.y: south=tile
	legal(nav.get_id_path(north,south),north,south,"the north and the south of the world")
	# Out of the valley's own grid into the country around it.
	var s:SettlerData=w.settlers[0]; var crossed:=0
	for y in range(Land.CORE.position.y+5,Land.CORE.end.y-5,7):
		for side in [-1,1]:
			var a:=Vector2i(Land.CORE.end.x-3 if side>0 else Land.CORE.position.x+2,y); var b:=a+Vector2i(side*20,0)
			if crossed>=2 or not w.walkable(a) or not w.walkable(b): continue
			var way:Array[Vector2i]=nav.get_id_path(a,b)
			if way.is_empty() or way.size()>40: continue
			crossed+=1; check(w.teleport(s,Definitions.tile_center(a)) and w.command_move(s,b),"Set out across the valley's edge at %s"%a); arrive(s,60)
			check(Definitions.world_tile(s.position)==b,"Walk across the valley's edge at %s"%a)
	check(crossed>0,"The valley is open to the country around it")
	# A lorry over open country.
	var driven:=0
	for tile in found:
		if driven>=2 or Land.CORE.has_point(tile): continue
		for offset:Vector2i in [Vector2i(0,60),Vector2i(0,-60),Vector2i(60,0),Vector2i(-60,0)]:
			var goal:=tile+offset
			if not w.walkable(goal): continue
			var way:Array[Vector2i]=nav.get_id_path(tile,goal,false,Land.Access.HEAVY)
			if way.is_empty() or way.size()>140: continue
			var driver:SettlerData=w.settlers[1+driven]; check(w.teleport(driver,Definitions.tile_center(tile)),"A driver out in the country")
			var cart:=w.Carts.create(w,tile,"lorry"); driver.driving=true; driver.cart_id=cart.id; cart.driver=driver.id; cart.fuel_metres=5000.0
			check(w.command_move(driver,goal,false),"A lorry takes a route over open country"); arrive(driver,60)
			check(Definitions.world_tile(driver.position)==goal,"The lorry reaches %s from %s"%[goal,tile]); driven+=1; break
	check(driven>0,"There is open country for a lorry")

## Hills cost effort but can be climbed, and cliffs stop people both ways.
func climbs(found:Array[Vector2i]) -> void:
	var s:SettlerData=w.settlers[0]; var climbed:=0; var cliffs:=0
	for spot in found:
		if climbed>=6: break
		var route:Array[Vector2i]=nav.get_id_path(w.depot,spot)
		for j in range(0,route.size()-90,45):
			var a:=route[j]; var b:=route[j+90]
			if Land.CORE.has_point(a) or Land.level(b)-Land.level(a)<5.0: continue
			var way:Array[Vector2i]=nav.get_id_path(a,b)
			if way.size()>150: continue
			climbed+=1; check(w.teleport(s,Definitions.tile_center(a)) and not s.driving and w.command_move(s,b),"Set off uphill from %s"%a)
			var effort:=arrive(s,ceili(way.size()*2.83/(s.walking_speed()*0.5*60.0))+2)
			check(effort>0.0 and s.path.is_empty() and Definitions.world_tile(s.position)==b,"Climb on foot from %s to %s, stopped at %s"%[a,b,s.position]); break
	check(climbed>0,"There are hills to climb")
	for tile in Anywhere.places(4000,func(t): return not Land.CORE.has_point(t) and w.walkable(t) and w.walkable(t+Vector2i.DOWN),9,20000):
		var other:=tile+Vector2i.DOWN
		if absf(Land.level(tile)-Land.level(other))<=Elevation.STEP: continue
		cliffs+=1; check(not w.terrain_edge_allowed(tile,other) and not w.terrain_edge_allowed(other,tile),"A cliff stops people both ways at %s"%tile)
	print("Climbs ",climbed,", cliffs met ",cliffs)

## Building and digging far from the camp is kept, published and saved like anywhere else.
func edits(found:Array[Vector2i]) -> void:
	var far:=found.filter(func(tile): return not Land.CORE.has_point(tile) and w.placement_error("storage",tile,0,-1,true).is_empty()); far.reverse()
	check(far.size()>=2,"Distant places to build"); if far.size()<2: return
	var tile:Vector2i=far[0]; var open:Vector2i=far[1]
	check(w.place_building("storage",tile,0,true)!=null and not w.walkable(tile),"A distant building blocks the way")
	var sess:=Session.new(w); sess.publish()
	check(not sess.snapshot.walkable(tile) and sess.snapshot.walkable(open),"The view of the world knows the distant building")
	nav.set_point_solid(open,true); check(not w.walkable(open) and sess.snapshot.walkable(open),"A published view does not change afterwards"); nav.set_point_solid(open,false)
	var way:Array[Vector2i]=[]; var goal:=open
	for offset:Vector2i in [Vector2i(0,6),Vector2i(0,-6),Vector2i(6,0),Vector2i(-6,0)]:
		way=nav.get_id_path(open,open+offset); goal=open+offset
		if way.size()>4: break
	if way.size()>4:
		var block:Vector2i=way[way.size()/2]; var around:Array[Vector2i]=nav.detour(open,goal,[block])
		check(not around.is_empty() and not around.has(block) and w.walkable(block),"People step round something in the way, and it does not stay on the map")
	var dug:=open+Vector2i(3,0); var raised:=open+Vector2i(12,0); w.terrain_heights[dug]=0.0; w.terrain_heights[raised]=95.5
	var s:SettlerData=w.settlers[0]; w.teleport(s,Definitions.tile_center(open)); var path:="user://expanded-world-%d.json"%OS.get_process_id()
	check(w.save_to(path)==OK,"Save"); var restored:=WorldState.load_from(path)
	check(restored!=null and restored.terrain_heights.get(raised)==95.5 and restored.terrain_heights.get(dug)==0.0 and not restored.walkable(tile),"Distant ground and buildings survive a save")
	check(restored!=null and restored.settlers[0].position.is_equal_approx(s.position),"A distant person is where they were")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
