extends SceneTree
## Buildings flatten ground that varies by at most 1 m; rougher ground is refused.
const Elevation=preload("res://scripts/terrain_elevation.gd")
var failures:=0
var checks:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)

func slope(step:float) -> WorldState:
	var w:=WorldState.new()
	for z in range(4,14):
		for x in range(4,14): w.terrain_heights[Vector2i(x,z)]=snappedf(maxf(0.0,(x-4)*step),0.5)
	w.rebuild_navigation()
	return w

func _init() -> void:
	# A gentle slope, 1 m across a kiln's footprint and ring: flattened to its median.
	var w:=slope(0.25)
	var site:=Rect2i(Vector2i(7,7),Vector2i(3,3))
	var before:=w._site_range(site)
	expect(before.y-before.x<=1.0,"Site varies by at most 1 m")
	expect(w.placement_error("kiln",site.position,0,-1,true).is_empty(),"Kilns go on ground that varies by 1 m")
	var tree:=Vector2i(6,8)
	w._add_resource("wood",tree,10)
	var tree_height:=Elevation.level(w.terrain_heights,tree)
	var kiln:=w.place_building("kiln",site.position,0,true)
	expect(kiln!=null,"The kiln is placed")
	var pad:=Elevation.level(w.terrain_heights,site.position)
	for z in range(site.position.y-1,site.end.y+1):
		for x in range(site.position.x-1,site.end.x+1):
			var tile:=Vector2i(x,z)
			if tile==tree: continue
			expect(is_equal_approx(Elevation.level(w.terrain_heights,tile),pad),"Footprint and access ring are level: %s" % tile)
	expect(is_equal_approx(Elevation.level(w.terrain_heights,tree),tree_height),"Trees beside the site keep their ground")
	expect(w.terrain_revision==1,"Reshaping the ground bumps the terrain revision")
	expect(w.walkable(kiln.entrance_tile()),"The entrance stays walkable")
	# Steeper ground is refused until it has been flattened.
	var steep:=slope(0.75)
	var rough:=steep._site_range(site)
	expect(rough.y-rough.x>1.0,"Steep site varies by more than 1 m")
	expect(steep.placement_error("kiln",site.position,0,-1,true).contains("Flatten it first"),"Rougher ground has to be flattened first")
	# The terrain redraws the flattened patch alone, at the new heights.
	var world:=WorldState.new()
	world.create_map()
	var terrain=preload("res://scripts/terrain_layer.gd").new()
	root.add_child(terrain)
	preload("res://tests/ready_town.gd").bare()
	terrain.build(world)
	var spot:=Vector2i(-20,51)
	var placed:=world.place_building("kiln",spot,0,true)
	expect(placed!=null,"A kiln goes on the annex upland")
	var started:=Time.get_ticks_usec()
	terrain.update_terrain(world)
	var ms:=(Time.get_ticks_usec()-started)/1000.0
	expect(ms<200.0,"Redrawing the flattened patch is quick: %.0f ms" % ms)
	for z in range(spot.y,spot.y+3):
		for x in range(spot.x,spot.x+3):
			var centre:=Definitions.tile_center(Vector2i(x,z))
			expect(absf(terrain.surface_height(centre.x,centre.z)+0.035-Elevation.level(world.terrain_heights,Vector2i(x,z)))<0.001,"The drawn ground matches the flattened heights")
	print("building_flatten_test: %d checks, %d failures" % [checks,failures])
	terrain.free()
	quit(1 if failures else 0)
