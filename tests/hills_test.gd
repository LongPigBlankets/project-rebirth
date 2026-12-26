extends SceneTree
const Elevation=preload("res://scripts/terrain_elevation.gd")
const Anywhere=preload("res://tests/any_map.gd")
const Navigation=preload("res://scripts/terrain_navigation.gd")
const Movement=preload("res://scripts/settler_movement.gd")
var failures:=0
var checks:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)
func ramp() -> WorldState:
	var w:=WorldState.new()
	for z in range(8,14):
		for x in range(11,20): w.terrain_heights[Vector2i(x,z)]=(x-10)*0.5
	w.rebuild_navigation()
	var s:=SettlerData.new()
	s.id=99
	s.position=Definitions.tile_center(Vector2i(10,10))
	s.food_seconds=10000
	s.sleep_seconds=10000
	s.water_seconds=10000
	w.settlers.append(s)
	return w
func travel(w: WorldState,delta: float) -> void:
	Movement.advance(w,delta)
	# End this independent travel sample on a needs boundary.
	w.elapsed=Definitions.NEED_INTERVAL-delta
	w.Needs.advance(w,w.settlers[0],delta)
func _init() -> void:
	var heights: Dictionary={Vector2i(1,0):0.5,Vector2i(2,0):1.0}
	expect(Elevation.edge_allowed(heights,Vector2i(0,0),Vector2i(1,0)),"Half-step is traversable")
	expect(not Elevation.edge_allowed(heights,Vector2i(2,0),Vector2i(3,0)),"Abrupt whole-step is blocked downhill too")
	expect(is_equal_approx(Elevation.height_at(heights,Vector3(2,0,1)),0.25),"Visual/physical ramp interpolates continuously")
	var nav:=Navigation.new()
	nav.region=Rect2i(0,0,4,3)
	nav.cell_size=Vector2(2,2)
	nav.diagonal_mode=AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	nav.update()
	var wall: Dictionary={}
	for z in range(3):
		for x in range(1,4): wall[Vector2i(x,z)]=1.0
	nav.configure(wall)
	expect(nav.get_id_path(Vector2i(0,1),Vector2i(3,1)).is_empty(),"Pathfinder has no edge across an unbroken cliff")
	wall[Vector2i(1,2)]=0.5
	nav.configure(wall)
	var path:=nav.get_id_path(Vector2i(0,1),Vector2i(3,1))
	expect(not path.is_empty() and Vector2i(1,2) in path,"Pathfinder detours through a half-step ramp")
	for i in range(1,path.size()): expect(Elevation.edge_allowed(wall,path[i-1],path[i]),"Every planned edge obeys height rules")
	nav.set_point_solid(Vector2i(1,2),true)
	expect(nav.get_id_path(Vector2i(0,1),Vector2i(3,1)).is_empty(),"Occupying the only ramp blocks access")
	nav.set_point_solid(Vector2i(1,2),false)
	expect(not nav.get_id_path(Vector2i(0,1),Vector2i(3,1)).is_empty(),"Opening ramp restores access without rebuilding graph")
	var corner: Dictionary={Vector2i(1,0):1.0,Vector2i(0,1):1.0}
	expect(not Elevation.edge_allowed(corner,Vector2i.ZERO,Vector2i.ONE),"Equal-height diagonal cannot cut a cliff corner")
	var w:=ramp()
	var s: SettlerData=w.settlers[0]
	s.path=PackedVector3Array([Definitions.tile_center(Vector2i(11,10))])
	travel(w,20)
	expect(is_equal_approx(s.position.x,21.6),"Uphill movement runs at 0.03m/game-second")
	for value in [s.food_seconds,s.water_seconds,s.sleep_seconds]: expect(is_equal_approx(value,9970),"20 climbing seconds consumes 30 need seconds")
	s.position=Definitions.tile_center(Vector2i(11,10))
	s.path=PackedVector3Array([Definitions.tile_center(Vector2i(10,10))])
	travel(w,20)
	expect(is_equal_approx(s.position.x,21.8),"Downhill movement returns to 0.06m/game-second")
	for value in [s.food_seconds,s.water_seconds,s.sleep_seconds]: expect(is_equal_approx(value,9950),"Downhill adds no extra need drain")
	s.position=Definitions.tile_center(Vector2i(10,10))
	s.path=PackedVector3Array([s.position+Vector3(0.3,0,0)])
	travel(w,20)
	expect(absf(s.food_seconds-9925)<0.001,"Arrival partway through a step charges only actual climbing time")
	s.path.clear()
	travel(w,20)
	expect(absf(s.food_seconds-9905)<0.001,"Standing on a slope has normal drain")
	s.position=Definitions.tile_center(Vector2i(10,10))
	s.carried_good="wood"
	s.carried_amount=3
	s.path=PackedVector3Array([Definitions.tile_center(Vector2i(11,10))])
	travel(w,20)
	expect(is_equal_approx(s.position.x,21.4),"Carrying uphill is half of encumbered speed: 0.02m/s")
	s.carried_amount=0
	s.position=Definitions.tile_center(Vector2i(10,10))
	var cart: Dictionary=w.Carts.create(w,Vector2i(10,10))
	cart.fuel_metres=1000.0
	s.cart_id=cart.id
	s.driving=true
	s.path=PackedVector3Array([Definitions.tile_center(Vector2i(11,10))])
	var before: float=s.water_seconds
	travel(w,10)
	expect(is_equal_approx(s.position.x,22.5),"Motorised cart runs at half its usual speed uphill")
	expect(absf(s.water_seconds-before+15)<0.001 and absf(cart.distance_driven-1.5)<0.001,"Driver uphill drain and fuel distance follow actual travel")
	w.terrain_heights[Vector2i(11,10)]=2
	w.rebuild_navigation()
	expect(not Movement.clear_segment(w,Vector3(21,0,21),Vector3(23,0,21)),"Sidesteps and waypoint shortcuts reject cliffs")
	expect(not Movement.clear_move(w,s,Vector3(21,0,21),[]),"Cart collision movement cannot descend across an abrupt edge")
	var world:=WorldState.new()
	world.create_map()
	for tile in world.terrain_heights: expect(fmod(world.terrain_heights[tile],0.5)==0,"Every elevation is on the half-step lattice")
	expect(Elevation.level(world.terrain_heights,world.depot)==0,"Camp stays flat")
	# The highest level top on the map: picking the ground there lands on the hill, not on the plain below it.
	var top:=Vector2i.ZERO
	for tile:Vector2i in world.terrain_heights:
		var height:float=world.terrain_heights[tile]
		if height<=Elevation.level(world.terrain_heights,top) or not world.navigation.region.has_point(tile) or world.water_tiles.has(tile): continue
		if [Vector2i(1,0),Vector2i(0,1),Vector2i(1,1),Vector2i(-1,0),Vector2i(0,-1),Vector2i(-1,-1),Vector2i(1,-1),Vector2i(-1,1)].all(func(side): return world.terrain_heights.get(tile+side,0.0)==height): top=tile
	var summit:=Elevation.level(world.terrain_heights,top); var ridge:=Definitions.tile_center(top)
	expect(summit>0.0,"The valley has a hill in it")
	var hit: Variant=Elevation.raycast(world.terrain_heights,ridge+Vector3.UP*40,Vector3.DOWN)
	expect(hit!=null and absf(hit.y-summit)<0.001,"Ground picking lands on the hill, not on the plain")
	var save_path: String="/private/tmp/rebirth-hills-test.json"
	expect(world.save_to(save_path)==OK,"Elevation saves")
	var loaded:=WorldState.load_from(save_path)
	expect(loaded.terrain_heights==world.terrain_heights,"Elevations survive save/load exactly")
	var session:=SimulationSession.new(world)
	session.publish()
	expect(session.snapshot.terrain_heights.is_read_only() and is_equal_approx(session.snapshot.walking_surface_height(ridge),summit),"Detached snapshot exposes matching immutable heights")
	expect(session.snapshot._query.navigation.heights==world.terrain_heights,"Snapshot path queries use the same elevation rules")
	expect(Elevation.decode(null,nav.region).is_empty(),"Null elevation data is safe")
	# Snapshot creation and path queries must not rebuild the terrain graph per tick.
	var started:=Time.get_ticks_usec()
	for i in range(50): session.publish()
	print("HILLS_PROFILE snapshot_mean_ms=",(Time.get_ticks_usec()-started)/50000.0)
	started=Time.get_ticks_usec()
	for i in range(100): world.navigation.get_id_path(world.depot,world.depot+Vector2i(30,-36))
	print("HILLS_PROFILE cross_map_path_mean_ms=",(Time.get_ticks_usec()-started)/100000.0)
	print("HILLS_TESTS: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
