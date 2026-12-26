extends SceneTree
## The northern strip: the river's bend with its cut bank and point bar, and the
## backswamp east of it.
const RiverCourse=preload("res://scripts/river_course.gd")
const NorthSwamp=preload("res://scripts/north_swamp.gd")
const Elevation=preload("res://scripts/terrain_elevation.gd")
const Power=preload("res://scripts/power_network.gd")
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
	# Course: 3-7 tiles wide, joining the original course at row 0 and the valley beyond
	# the strip's north edge, swinging well west of both in between.
	var westmost:=999
	for y in range(-26,1):
		var span:=RiverCourse.main_span(y)
		expect(span.y-span.x+1>=3 and span.y-span.x+1<=7,"River is 3-7 tiles wide on row %d" % y)
		var next:=RiverCourse.main_span(y+1)
		expect(absi(span.x-next.x)<=2 and absi(span.y-next.y)<=2,"Banks move at most two tiles between rows %d and %d" % [y,y+1])
		westmost=mini(westmost,span.x)
		for x in range(span.x,span.y+1): expect(y<-25 or y>=0 or w.water_tiles.has(Vector2i(x,y)),"Row %d carries the river" % y)
	expect(westmost<=RiverCourse.main_span(0).x-6,"The bend swings at least 12 m west: to column %d" % westmost)
	# Cut bank: a terrace up to 2 m high on the outer bank, reachable up its back slope.
	var seen:={w.depot:true}
	var queue:Array[Vector2i]=[w.depot]
	var cursor:=0
	while cursor<queue.size():
		var tile:=queue[cursor]
		cursor+=1
		for side in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
			var next:Vector2i=tile+side
			if seen.has(next) or not w.walkable(next) or not w.navigation.region.has_point(next): continue
			if not Elevation.edge_allowed(w.terrain_heights,tile,next): continue
			seen[next]=true
			queue.append(next)
	var tallest:=0.0
	for y in range(-25,0):
		var cliff:=RiverCourse.north_cut_bank(y)
		var edge:=Vector2i(RiverCourse.main_span(y).x-1,y)
		expect(is_equal_approx(Elevation.level(w.terrain_heights,edge),cliff),"Cut bank on row %d stands %.1f m high" % [y,cliff])
		tallest=maxf(tallest,cliff)
	expect(is_equal_approx(tallest,2.0),"The cut bank reaches 2 m at the bend's apex")
	var unreached:=0
	for y in range(-25,0):
		for x in range(0,90):
			if w.walkable(Vector2i(x,y)) and not seen.has(Vector2i(x,y)): unreached+=1
	expect(unreached==0,"Every walkable tile of the strip is reachable, the terrace too: %d are not" % unreached)
	# Follow the authored cache rather than a former placement on the river.
	var cache:Dictionary=preload("res://scripts/data/catalog.gd").document("map_features").cache
	var location:=DataSchema.vector2i_value(cache.location)
	expect(seen.has(location),"The northern cache at %s stays reachable"%location)
	# Backswamp: pools of standing water on a boggy floor that refuses buildings.
	var pools:=0
	var bog:=0
	var flowing:=Power.flowing_cells(w)
	for y in range(NorthSwamp.RECT.position.y,NorthSwamp.RECT.end.y):
		for x in range(NorthSwamp.RECT.position.x,NorthSwamp.RECT.end.x):
			var tile:=Vector2i(x,y)
			if NorthSwamp.pool(tile):
				pools+=1
				expect(w.water_tiles.has(tile) and not flowing.has(tile),"Swamp pool is standing water: %s" % tile)
			elif NorthSwamp.boggy(tile):
				bog+=1
				expect(w.walkable(tile) and seen.has(tile),"Boggy ground is walkable and reachable: %s" % tile)
				expect(w.placement_error("storage",tile,0,-1,true).contains("boggy"),"Nothing is built on boggy ground: %s" % tile)
			elif w.walkable(tile): expect(seen.has(tile),"The swamp's rim is reachable: %s" % tile)
	expect(pools>=25 and pools<=60,"The swamp has a few pools: %d water tiles" % pools)
	expect(bog>=40,"The swamp has a boggy floor: %d tiles" % bog)
	expect(NorthSwamp.rim_height(Vector2i(62,-24))>0.0 and Elevation.level(w.terrain_heights,Vector2i(60,-18))==0.0,"The swamp lies in a hollow below its rim")
	# The terrain draws what the map says, and the bend's bed varies.
	var terrain=preload("res://scripts/terrain_layer.gd").new()
	root.add_child(terrain)
	preload("res://tests/ready_town.gd").bare()
	terrain.build(w)
	for y in range(-25,0):
		for x in range(0,125):
			var tile:=Vector2i(x,y)
			if w.water_tiles.has(tile): continue
			var height:float=terrain.surface_height(x*2+1,y*2+1)
			var expected:=Elevation.level(w.terrain_heights,tile)
			expect(height>=expected-0.08 and height<=expected+0.001,"Dry strip tile agrees with simulation elevation: %s %.2f vs %.2f" % [tile,height,expected])
	var apex:=-14
	var span:=RiverCourse.main_span(apex)
	var face:float=terrain.surface_height(span.x*2.0-0.2,apex*2.0+1.0)
	expect(face<1.0,"The cut bank falls steeply to the water: %.2f m just above the waterline" % face)
	var deepest:=0.0
	var shallowest:=9.0
	for i in range(0,int((span.y-span.x+1)*2.0/0.25)):
		var x:=span.x*2.0+0.5+i*0.25
		if terrain.wetness(x,apex*2.0+1.0)<0.8: continue
		var depth:float=-0.12-terrain.surface_height(x,apex*2.0+1.0)
		deepest=maxf(deepest,depth)
		shallowest=minf(shallowest,depth)
	expect(deepest>1.2 and shallowest<0.4,"Deep under the cut bank, shallow over the point bar: %.2f to %.2f m" % [shallowest,deepest])
	var area=terrain.detail_areas[0]
	var marsh:=0
	for k in range(area.marshes.size()):
		if area.marshes[k]>0.5: marsh+=1
	expect(marsh>1000,"The ground mesh carries the swamp's boggy floor: %d points" % marsh)
	print("north_strip_test: %d checks, %d failures" % [checks,failures])
	terrain.free()
	quit(1 if failures else 0)
