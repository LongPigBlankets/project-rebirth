extends SceneTree
## The western river: a steep reach down the annex's upland (scripts/river_course.gd).
const Elevation=preload("res://scripts/terrain_elevation.gd")
const RiverCourse=preload("res://scripts/river_course.gd")
const Power=preload("res://scripts/power_network.gd")
const Bridges=preload("res://scripts/bridge_layout.gd")
var failures:=0
var checks:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)

func _init() -> void:
	var w:=WorldState.new()
	w.create_map()
	# Course: every annex row carries the river, 4-7 tiles wide, with a dry west strip.
	var previous:=INF
	var steepest:=0.0
	for y in range(50,100):
		var span:=RiverCourse.west_span(y)
		expect(span.y-span.x+1>=4 and span.y-span.x+1<=7,"Western river is 4-7 tiles wide on row %d" % y)
		expect(span.x>=-47,"A dry strip of at least two tiles stays west of the river on row %d" % y)
		for x in range(span.x,span.y+1): expect(w.water_tiles.has(Vector2i(x,y)),"Western river tile (%d, %d)" % [x,y])
		var level:float=w.water_level(Vector2i(span.x,y))
		expect(level<previous,"Western river falls downstream on row %d" % y)
		if previous<INF: steepest=maxf(steepest,previous-level)
		previous=level
	var fall:=w.water_level(Vector2i(RiverCourse.west_span(50).x,50))-w.water_level(Vector2i(RiverCourse.west_span(99).x,99))
	expect(fall>4.9 and fall<5.3,"The annex reach falls about 5.2 m, 3 degrees on average: %.2f" % fall)
	expect(steepest>0.2,"Rapids fall more than 0.2 m per 2 m row: %.2f" % steepest)
	expect(absf(previous-RiverCourse.FLOODPLAIN_LEVEL)<0.1,"The river leaves the map at the floodplain level")
	var flowing:Dictionary=Power.flowing_cells(w)
	var connected:=true
	for tile in w.water_tiles:
		if tile.x<0 and not flowing.has(tile): connected=false
	expect(connected,"The whole western river flows to the map edge")
	# Banks: a gorge with two low gravel beaches on the east side.
	var gorge:=0
	var beach:=0
	for y in range(50,100):
		var span:=RiverCourse.west_span(y)
		var freeboard:=Elevation.level(w.terrain_heights,Vector2i(span.y+1,y))-w.water_level(Vector2i(span.y,y))
		expect(freeboard>=0.12,"East bank stands above the water on row %d: %.2f" % [y,freeboard])
		if freeboard>=1.5: gorge+=1
		if freeboard<=0.75: beach+=1
	expect(gorge>=15,"A gorge with high banks along much of the reach: %d rows" % gorge)
	expect(beach>=8,"Low beaches where people can reach the water: %d rows" % beach)
	var west_banks:=0
	for tile in w.river_banks:
		if tile.x>=0: continue
		west_banks+=1
		var lowest:=INF
		for side in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
			if w.water_tiles.has(tile+side): lowest=minf(lowest,Elevation.level(w.terrain_heights,tile)-w.water_level(tile+side))
		expect(lowest<=0.75,"Drinking banks are within reach of the water: %s" % tile)
	expect(west_banks>=8,"Settlers can drink at the western river's beaches: %d banks" % west_banks)
	# Crossings and wheels.
	var bridge:=BuildingData.new()
	bridge.kind="bridge_g2"
	bridge.quarter_turns=0
	var span60:=RiverCourse.west_span(60)
	bridge.tile=Vector2i(span60.x-1,60)
	bridge.stats.span=Bridges.span_at(w,bridge.tile,0,bridge.kind)
	expect(bridge.stats.span>0 and Bridges.placement_error(w,bridge).contains("floodplain"),"Player bridges stay off the western gorge")
	# The concrete bridge: a fixed landmark joining the west strip to the east upland.
	expect(w.fixed_bridges.size()==1,"The western gorge has its concrete bridge")
	var concrete:Dictionary=w.fixed_bridges[0]
	var over_water:=0
	for y in range(concrete.rect.position.y,concrete.rect.end.y):
		for x in range(concrete.rect.position.x,concrete.rect.end.x):
			var tile:=Vector2i(x,y)
			if w.water_tiles.has(tile): over_water+=1
			expect(w.walkable(tile) and is_equal_approx(w.walking_surface_height(Definitions.tile_center(tile)),concrete.deck),"The concrete deck is walkable at its height: %s" % tile)
	expect(over_water>=12,"The concrete bridge spans the gorge: %d water tiles" % over_water)
	expect(not w.placement_error("storage",concrete.rect.position+Vector2i(2,0),0,-1,true).is_empty(),"Nothing is built on the concrete bridge")
	var gorge_wheel=_wheel_site(w,50,70,1.5,99.0)
	var beach_wheel=_wheel_site(w,70,98,0.0,0.5)
	expect(gorge_wheel!=null and Power.shore_error(w,gorge_wheel).contains("too high"),"Wheels cannot turn from a high gorge bank")
	expect(beach_wheel!=null and Power.shore_error(w,beach_wheel).is_empty(),"Wheels can stand on a low beach")
	# Access: the whole annex east of the river is reachable from the camp.
	var seen:={w.depot:true}
	var queue:Array[Vector2i]=[w.depot]
	var i:=0
	while i<queue.size():
		var tile:=queue[i]
		i+=1
		for side in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
			var next:Vector2i=tile+side
			if not Definitions.in_valley(next) or seen.has(next) or not w.walkable(next) or not Elevation.edge_allowed(w.terrain_heights,tile,next): continue
			seen[next]=true
			queue.append(next)
	var unreached:=0
	for y in range(50,100):
		for x in range(-50,0):
			if w.walkable(Vector2i(x,y)) and not seen.has(Vector2i(x,y)): unreached+=1
	expect(unreached==0,"Every walkable annex tile, the west strip too, is reachable: %d are not" % unreached)
	# Coves: a path down the bank to a small bay, a landing to drink from, a fishing spot.
	for row in RiverCourse.WEST_COVE_ROWS:
		var bay:=RiverCourse.west_cove_bay(row)
		expect(w.water_tiles.has(bay) and flowing.has(bay) or Power.flowing_cells(w).has(bay),"Cove bay joins the river on row %d" % row)
		var landing:=bay+Vector2i(1,0)
		expect(seen.has(landing),"Cove landing is reachable from the camp on row %d" % row)
		expect(Elevation.level(w.terrain_heights,landing)-w.water_level(bay)<=0.75 and landing in w.river_banks,"Settlers can drink at the cove on row %d" % row)
		var fishing:=false
		for r in w.resources:
			if r.cell==RiverCourse.west_cove_fishing(row) and r.good=="fish" and r.get("site_type","")=="river": fishing=true
		expect(fishing,"Cove on row %d has a river fishing spot" % row)
		var path:=RiverCourse.west_cove_path(row)
		for x in range(path.position.x+1,path.end.x-1):
			var step:=Elevation.level(w.terrain_heights,Vector2i(x+1,row))-Elevation.level(w.terrain_heights,Vector2i(x,row))
			expect(step>=0.0 and step<=0.5,"Cove path on row %d climbs in walkable steps" % row)
	expect(seen.has(w.Frontier.RUIN+Vector2i(0,2)),"The ruin stays reachable")
	# The ruin blocks 3 x 3 tiles: a kiln whose entrance would fall inside is refused.
	expect(w.placement_error("kiln",w.Frontier.RUIN+Vector2i(-1,-4),0,-1,true).contains("ruined"),"No entrance inside the ruin's block")
	for k in range(3): expect(seen.has(Vector2i(-24+k*2,51)),"Refugees arrive on reachable ground")
	# Terrain and water field agree with the simulation.
	var terrain=preload("res://scripts/terrain_layer.gd").new()
	root.add_child(terrain)
	preload("res://tests/ready_town.gd").bare()
	terrain.build(w)
	var garage: Rect2i = w.Frontier.ruin_area(0)
	var slab_level := Elevation.level(w.terrain_heights, w.Frontier.RUIN)
	for y in range(50,100):
		for x in range(-50,0):
			var tile:=Vector2i(x,y)
			if w.water_tiles.has(tile): continue
			var height:float=terrain.surface_height(x*2+1,y*2+1)
			var expected:float=Elevation.level(w.terrain_heights,tile)
			# The blocked garage footprint is graded to a single slab level.
			if garage.has_point(tile):
				expect(not w.walkable(tile), "No path through the garage pad: %s" % tile)
				expected = slab_level
			expect(height>=expected-0.08 and height<=expected+0.001,"Dry annex tile agrees with simulation elevation: %s %.2f vs %.2f" % [tile,height,expected])
	var field=terrain.water_field
	# Continuity sets the speed: slower through the deep pools, faster down the rapids.
	var pool_speed:=Vector2.ZERO
	var rapid_speed:=Vector2.ZERO
	for y in range(50,100):
		var span:=RiverCourse.west_span(y)
		var cell:Vector2i=field.tile_cell(Vector2i((span.x+span.y)/2,y))
		var index:int=field.index(cell)
		expect(absf(field.surface[index]-w.water_level(Vector2i(span.x,y)))<0.01,"Water field carries the western river's level on row %d" % y)
		var speed:=Vector2(field.vel_x[index],field.vel_z[index]).length()
		expect(speed>=0.3,"The western river flows on row %d: %.2f m/s" % [y,speed])
		if RiverCourse.west_rapid(y*2.0+1.0)>0.9: rapid_speed+=Vector2(speed,1.0)
		elif RiverCourse.west_rapid(y*2.0+1.0)<0.05: pool_speed+=Vector2(speed,1.0)
	expect(rapid_speed.x/rapid_speed.y>pool_speed.x/pool_speed.y*1.3,"Rapids run faster than pools: %.2f against %.2f m/s" % [rapid_speed.x/rapid_speed.y,pool_speed.x/pool_speed.y])
	# The water falls in drops of at least half a metre, each churning white at its foot.
	for rapid in RiverCourse.WEST_RAPIDS:
		expect(rapid.z>=RiverCourse.WEST_MIN_DROP,"The drop at %d m falls at least %.1f m: %.2f" % [rapid.x,RiverCourse.WEST_MIN_DROP,rapid.z])
		var churn:=0.0
		for z in [rapid.x+rapid.y-1.0,rapid.x+rapid.y+1.0,rapid.x+rapid.y+3.0]:
			var index:int=field.index(field.cell_of(Vector2(RiverCourse.west_centre(z),z)))
			churn=maxf(churn,field.turbulence[index])
		expect(churn>=0.5,"The drop at %d m churns into whitewater at its foot: %.2f" % [rapid.x,churn])
	var pool_fall:=RiverCourse.west_level(150.0)-RiverCourse.west_level(160.0)
	expect(pool_fall>0.0 and pool_fall<0.05,"Pools between the drops are nearly flat: %.3f m over 10 m" % pool_fall)
	expect(terrain.west_boulders.size()>=40,"Boulders strew the rapids")
	var model_node:MeshInstance3D=terrain.get_node_or_null("ConcreteBridge")
	expect(model_node!=null and model_node.mesh!=null and model_node.mesh.get_faces().size()>100,"The concrete bridge is drawn")
	var sites:=RiverCourse.west_dam_sites()
	expect(not sites.is_empty(),"Dam sites are recorded for a water simulation")
	for site in sites: expect(site.y<=14.0 and site.z>=1.8,"Dam site is a narrow, deep gorge: %s" % site)
	print("western_river_test: %d checks, %d failures" % [checks,failures])
	terrain.free()
	quit(1 if failures else 0)

## A wheel on the east bank whose water strip lies along three rows with the same east
## edge, where the bank stands between `low` and `high` metres above the water.
func _wheel_site(w,first:int,last:int,low:float,high:float):
	for y in range(first,last):
		# Cove paths bring the bank down to the water; look at the plain bank between them.
		if RiverCourse.WEST_COVE_ROWS.any(func(row): return absi(y+1-row)<=2): continue
		var edge:=RiverCourse.west_span(y).y
		if RiverCourse.west_span(y+1).y!=edge or RiverCourse.west_span(y+2).y!=edge: continue
		var freeboard:float=Elevation.level(w.terrain_heights,Vector2i(edge+1,y+1))-w.water_level(Vector2i(edge,y+1))
		if freeboard<low or freeboard>high: continue
		var wheel:=BuildingData.new()
		wheel.kind="water_wheel"
		wheel.quarter_turns=0
		wheel.tile=Vector2i(edge,y)
		return wheel
	return null
