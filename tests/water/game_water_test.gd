extends SceneTree
const G=preload("res://scripts/water/game_water.gd")
var checks:=0
var failures:=0
func check(ok: bool,label: String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func run() -> void:
	var world:=WorldState.new(); world.needs_enabled=false
	for z in range(100):
		for x in range(20,24): world.water_tiles[Vector2i(x,z)]=true
	world.rebuild_navigation()
	var session:=SimulationSession.new(world); session.publish()
	check(session.snapshot.water_frame.is_empty(),"legacy world starts without dynamic river")
	check(session.submit("water_enable").ok,"enable river through command boundary")
	check(not session.submit("water_enable").ok,"duplicate enable does not reset water")
	var water=world.surface_water
	var before:float=water.volume()
	check(session.submit("water_rain",{"mm_hour":60}).ok,"rain command")
	check(not session.submit("water_rain",{"mm_hour":NAN}).ok,"invalid rain rejected")
	check(session.submit("water_earthwork",{"tile":Vector2i(24,30),"delta":-0.5}).ok,"bank earthwork command")
	check(absf(water.volume()-before)<1e-8,"earthwork retains water")
	check(not session.submit("water_earthwork",{"tile":Vector2i(10,30),"delta":-0.5}).ok,"outside corridor rejected")
	var frame:Dictionary=session.snapshot.water_frame
	var copy:PackedFloat64Array=frame.depth; copy[0]=1234
	check(water.depth[0]!=1234,"render frame cannot mutate authoritative water")
	check(session.snapshot._query.surface_water==null,"snapshot does not retain simulation object")
	world.advance(Definitions.GAME_SECONDS_PER_REAL_SECOND*2)
	check(absf(water.elapsed-2)<1e-8,"water clock advances deterministically with game speed")
	check(water.rain_volume>0 and water.quality.added_mass>0,"game updates rain and sediment")
	G.sync_wet(world)
	for z in water.height:
		for x in water.width:
			var tile:=G.ORIGIN+Vector2i(x,z)
			check(world.water_tiles.has(tile)==(water.depth[water.index(x,z)]>=0.1),"wet mask follows depths")
	# Flood and dry a previously dry cell through conservative nearby redistribution.
	var a:int=water.index(8,30); var b:int=water.index(7,30)
	water.depth[b]-=0.2; water.depth[a]+=0.2; G.sync_wet(world)
	check(not world.walkable(Vector2i(24,30)),"new flooding blocks navigation")
	water.depth[b]+=water.depth[a]; water.depth[a]=0; G.sync_wet(world)
	check(world.walkable(Vector2i(24,30)),"receded water restores free ground")
	world.save_to("/tmp/rebirth-game-water.json")
	var restored:=WorldState.load_from("/tmp/rebirth-game-water.json")
	check(restored!=null and restored.surface_water!=null,"settlement save restores dynamic river")
	if restored!=null:
		check(absf(restored.surface_water.volume()-water.volume())<1e-7,"save retains water")
		check(absf(restored.surface_water.quality.mass()-water.quality.mass())<1e-8,"save retains sediment")
		check(restored.terrain_heights[Vector2i(24,30)]==-0.5,"terrain edits survive settlement save")
	var corrupt:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("/tmp/rebirth-game-water.json"))
	corrupt.surface_water.depth[0]+=10
	var file:=FileAccess.open("/tmp/rebirth-game-water-corrupt.json",FileAccess.WRITE); file.store_string(JSON.stringify(corrupt,"",true,true)); file.close()
	check(not session.load_from("/tmp/rebirth-game-water-corrupt.json") and session._world==world,"invalid settlement water load is atomic")
	var legacy:=WorldState.new(); legacy.save_to("/tmp/rebirth-game-water-legacy.json")
	check(WorldState.load_from("/tmp/rebirth-game-water-legacy.json").surface_water==null,"legacy saves keep fixed layout")
	var main:=SimulationSession.new(); main.create_map()
	check(not main.snapshot.water_frame.is_empty(),"new game enables river")
	print("GAME_WATER_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
