extends SceneTree
## What any map must offer, whatever its shape: a camp on dry open ground, things to gather, water to drink, room to build, rivers that lead
## somewhere, and a drawn landscape that agrees with the ground people walk on. Every place is found by asking the map. None is written down here,
## so moving a river, a hill or a deposit, or generating a region from a seed, needs no change to this file. Run it after any change to
## scripts/map_generator.gd, scripts/river_course.gd, scripts/terrain_elevation.gd, scripts/north_swamp.gd or scripts/map_expansion.gd.
const Elevation=preload("res://scripts/terrain_elevation.gd")
const Power=preload("res://scripts/power_network.gd")
const Extent=preload("res://scripts/world_extent.gd")
const SIDES:=[Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]
const SEEDS:=[1,42]
## How near the camp a new settlement should find what it needs, in tiles.
const NEAR:=60
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
## One check for a whole sweep: how many places broke the rule, and the first few of them.
func none(wrong:Array,label:String) -> void: expect(wrong.is_empty(),"%s: %d do not, such as %s"%[label,wrong.size(),wrong.slice(0,4)])

## Every tile a person can walk to from the camp without leaving the valley's own grid.
func walk(w:WorldState) -> Dictionary:
	var seen:={w.depot:true}; var queue:Array[Vector2i]=[w.depot]; var i:=0
	while i<queue.size():
		var tile:=queue[i]; i+=1
		for side:Vector2i in SIDES:
			var next:=tile+side
			if seen.has(next) or not w.navigation.region.has_point(next) or not w.walkable(next) or not w.terrain_edge_allowed(tile,next): continue
			seen[next]=true; queue.append(next)
	return seen
func beside(tile:Vector2i,places:Dictionary,reach:int=1) -> bool:
	for y in range(-reach,reach+1):
		for x in range(-reach,reach+1):
			if places.has(tile+Vector2i(x,y)): return true
	return false

func _init() -> void: run.call_deferred()
func run() -> void:
	for seed_value in SEEDS: rules(seed_value)
	drawn()
	print("MAP_RULES_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)

func rules(seed_value:int) -> void:
	var w:=WorldState.new(); w.create_map(seed_value)
	var seen:=walk(w); var on:="on map %d"%seed_value
	# The camp.
	expect(w.walkable(w.depot) and not w.water_tiles.has(w.depot),"The camp stands on dry open ground "+on)
	none(w.settlers.filter(func(s): return not seen.has(Definitions.world_tile(s.position))).map(func(s): return s.display_name),"Everyone starts on ground joined to the camp "+on)
	var open:=0
	for y in range(w.navigation.region.position.y,w.navigation.region.end.y):
		for x in range(w.navigation.region.position.x,w.navigation.region.end.x): open+=int(w.walkable(Vector2i(x,y)))
	expect(seen.size()>open/2,"Most of the open ground is joined to the camp %s: %d of %d tiles"%[on,seen.size(),open])
	# Things to gather, and where they may lie.
	var kinds:={}; var drowned:=[]; var dry_fish:=[]
	for deposit in w.resources:
		var cell:=DataSchema.vector2i_value(deposit.cell)
		kinds[deposit.good]=kinds.get(deposit.good,false) or beside(cell,seen)
		if deposit.good=="fish":
			if not beside(cell,w.water_tiles,4): dry_fish.append(cell)
		elif w.water_tiles.has(cell): drowned.append([deposit.good,cell])
	for good in kinds: expect(kinds[good],"Someone can walk to some %s %s"%[good,on])
	var food:=kinds.keys().filter(func(good): return good in ["berries","mushrooms","meat","fish","vegetables"])
	expect(kinds.has("wood") and not food.is_empty(),"There is wood and wild food "+on)
	none(drowned,"Deposits lie on dry ground "+on); none(dry_fish,"Fishing spots lie by the water "+on)
	none(w.caches.map(func(cache): return DataSchema.vector2i_value(cache.location)).filter(func(cell): return w.navigation.region.has_point(cell) and not beside(cell,seen,5)),"Hidden caches can be found on foot "+on)
	# Water to drink.
	var high:=[]; var wet:=[]; var reachable:=0
	for tile:Vector2i in w.river_banks:
		var step:=INF
		for side:Vector2i in SIDES:
			if w.water_tiles.has(tile+side): step=minf(step,Elevation.level(w.terrain_heights,tile)-w.water_level(tile+side))
		if step>0.75: high.append(tile)
		if w.water_tiles.has(tile): wet.append(tile)
		reachable+=int(seen.has(tile))
	none(high,"Drinking places are within arm's reach of the water "+on); none(wet,"Drinking places are dry "+on)
	expect(reachable>=w.settlers.size(),"There is a place at the water for everyone %s: %d"%[on,reachable])
	# Rivers lead somewhere, and their surface has no walls of water in it.
	var flowing:=Power.flowing_cells(w); var steps:=[]
	for tile:Vector2i in flowing:
		for side:Vector2i in [Vector2i.RIGHT,Vector2i.DOWN]:
			if flowing.has(tile+side) and absf(w.water_level(tile)-w.water_level(tile+side))>2.0: steps.append(tile)
	expect(not flowing.is_empty(),"A river runs through to the edge "+on); none(steps,"River water falls in steps, not walls "+on)
	# The ground itself.
	none(w.terrain_heights.keys().filter(func(tile): return not is_zero_approx(fposmod(w.terrain_heights[tile]+0.001,Elevation.STEP)-0.001)),"Heights keep to half-metre steps "+on)
	for bridge in w.fixed_bridges:
		var over:=0; var broken:=[]
		for y in range(bridge.rect.position.y,bridge.rect.end.y):
			for x in range(bridge.rect.position.x,bridge.rect.end.x):
				var tile:=Vector2i(x,y); over+=int(w.water_tiles.has(tile))
				if not w.walkable(tile) or not is_equal_approx(w.walking_surface_height(Definitions.tile_center(tile)),bridge.deck): broken.append(tile)
		expect(over>0,"A standing bridge crosses water "+on); none(broken,"A standing bridge can be walked at its deck "+on)
		expect(not w.placement_error("storage",bridge.rect.position,0,-1,true).is_empty(),"Nothing is built on a standing bridge "+on)
	# Room to build near the camp, and nowhere silly.
	for kind in ["tent","storage","workshop"]:
		var sites:=0
		for y in range(-NEAR,NEAR,4):
			for x in range(-NEAR,NEAR,4): sites+=int(w.placement_error(kind,w.depot+Vector2i(x,y),0,-1,true).is_empty())
		expect(sites>=20,"There is room near the camp for a %s %s: %d places"%[kind,on,sites])
	# Boggy ground carries people but no buildings; the wheel needs a bank low enough for its paddles, and finds one.
	none(seen.keys().filter(func(tile): return preload("res://scripts/north_swamp.gd").boggy(tile) and w.placement_error("storage",tile,0,-1,true).is_empty()),"Nothing is built on boggy ground "+on)
	w.research.cheat_unlock_all=true
	expect(preload("res://tests/any_map.gd").site(w,"water_wheel",w.depot,0,90)!=Vector2i.MAX or preload("res://tests/any_map.gd").site(w,"water_wheel",w.depot,2,90)!=Vector2i.MAX,"There is a bank for a water wheel "+on)
	w.research.cheat_unlock_all=false
	var pools:=w.water_tiles.keys(); var afloat:=[]
	for i in range(0,pools.size(),maxi(1,pools.size()/60)):
		if w.placement_error("storage",pools[i],0,-1,true).is_empty(): afloat.append(pools[i])
	none(afloat,"No store is built in the water "+on)
	# The same seed gives the same map, and a saved map comes back as it was.
	var again:=WorldState.new(); again.create_map(seed_value)
	expect(again.water_tiles==w.water_tiles and again.terrain_heights==w.terrain_heights and again.resources==w.resources,"The same seed gives the same map: %d"%seed_value)
	var path:="user://map-rules-%d.json"%OS.get_process_id()
	expect(w.save_to(path)==OK,"The map saves"); var loaded:=WorldState.load_from(path); DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	expect(loaded!=null and loaded.water_tiles==w.water_tiles and loaded.terrain_heights==w.terrain_heights and loaded.resources.size()==w.resources.size(),"A saved map comes back as it was "+on)

## The landscape on screen agrees with the map underneath it.
func drawn() -> void:
	var w:=WorldState.new(); w.create_map(SEEDS[0])
	var terrain=preload("res://scripts/terrain_layer.gd").new(); root.add_child(terrain)
	preload("res://tests/ready_town.gd").bare()
	terrain.build(w)
	# Ruins stand on pads of their own, graded level by the drawing.
	var pads:={}
	for id in w.Frontier.RUINS:
		var area:Rect2i=w.Frontier.ruin_area(id)
		for y in range(area.position.y,area.end.y):
			for x in range(area.position.x,area.end.x): pads[Vector2i(x,y)]=true
	var off:=[]; var seen_dry:=0; var field=terrain.water_field; var wrong_level:=[]; var buried:=[]; var wet:=0; var mid:=0
	for area:Rect2 in [terrain.MAIN_AREA,terrain.ANNEX_SQUARE]:
		for z in range(floori(area.position.y/2),floori(area.end.y/2)):
			for x in range(floori(area.position.x/2),floori(area.end.x/2)):
				var tile:=Vector2i(x,z); var height:float=terrain.surface_height(x*2+1,z*2+1)
				if w.water_tiles.has(tile):
					wet+=1
					if absf(terrain.water_level_at(x*2+1,z*2+1)-w.water_level(tile))>0.05: wrong_level.append(tile)
					if SIDES.all(func(side): return w.water_tiles.has(tile+side)):
						mid+=1
						if height>w.water_level(tile)+0.6: buried.append(tile)
				elif not pads.has(tile):
					seen_dry+=1; var level:=Elevation.level(w.terrain_heights,tile)
					if height<level-(0.25 if beside(tile,w.water_tiles) else 0.08) or height>level+0.001: off.append([tile,snappedf(height,0.01),level])
	expect(seen_dry>0 and wet>0,"The drawn map holds land and water")
	none(off,"Dry ground is drawn at the height people walk on"); none(wrong_level,"Water is drawn at its own level"); expect(buried.size()*100<=mid,"The river bed lies under the water, but for the odd boulder: %d of %d tiles, such as %s"%[buried.size(),mid,buried.slice(0,4)])
	var moving:=0; var flowing:=Power.flowing_cells(w); var sampled:=0
	for tile:Vector2i in flowing:
		if not field.valid(field.tile_cell(tile)): continue
		var at:Vector3=field.current_at(Definitions.tile_center(tile).x*Vector2.RIGHT+Definitions.tile_center(tile).z*Vector2.DOWN)
		sampled+=1; moving+=int(Vector2(at.x,at.y).length()>0.05)
	expect(sampled>0 and moving>sampled/2,"The rivers are seen to flow: %d of %d tiles"%[moving,sampled])
	terrain.free()
