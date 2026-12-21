extends SceneTree
## Pack the world, ridge detail and mountain tracks into Godot resources for export.
func _init() -> void:
	var source:=OS.get_cmdline_user_args()[0]
	var bytes:=FileAccess.get_file_as_bytes(source.path_join("world.bin"))
	var runs:=FileAccess.get_file_as_bytes(source.path_join("pass_guide.bin")).to_int32_array()
	if bytes.size()!=1001*2262*4 or runs.is_empty() or runs.size()%3!=0:
		quit(1)
		return
	var districts:=FileAccess.get_file_as_bytes(source.path_join("regions.bin"))
	var south:=FileAccess.get_file_as_bytes(source.path_join("south.bin")).to_int32_array()
	if districts.size()!=1001*2261 or south.size()!=1001:
		quit(1)
		return
	if not _pack_rivers(source):
		quit(1)
		return
	var ridge:=FileAccess.get_file_as_bytes(source.path_join("relief.bin"))
	var sectors:=FileAccess.get_file_as_bytes(source.path_join("sectors.bin")).to_int32_array()
	var spurs:=FileAccess.get_file_as_bytes(source.path_join("spurs.bin")).to_float32_array()
	if ridge.size()!=2001*4521*2 or sectors.is_empty() or sectors.size()%3!=0:
		quit(1)
		return
	var buffers:={}
	var start:=0
	for i in range(0,sectors.size(),3):
		var end:=start+sectors[i+2]*12
		buffers[Vector2i(sectors[i],sectors[i+1])]=spurs.slice(start,end)
		start=end
	if start!=spurs.size():
		quit(1)
		return
	var image:=Image.create_from_data(2001,4521,false,Image.FORMAT_RG8,ridge)
	image.set_meta("spurs",buffers)
	if ResourceSaver.save(image,"res://data/ridge_relief.res",ResourceSaver.FLAG_COMPRESS)!=OK:
		quit(1)
		return
	var trail_map:=FileAccess.get_file_as_bytes(source.path_join("trail_map.bin"))
	var tiles:=FileAccess.get_file_as_bytes(source.path_join("trail_tiles.bin")).to_int32_array()
	var sites:Array=JSON.parse_string(FileAccess.get_file_as_string(source.path_join("trails.json")))
	if sites.is_empty() or tiles.is_empty() or tiles.size()%5!=0 or trail_map.size()!=641*641*4*sites.size():
		quit(1)
		return
	var atlas:=Image.create_from_data(641,641*sites.size(),false,Image.FORMAT_RGBA8,trail_map)
	var heads:Array[Vector2i]=[]
	for site in sites:
		for key in ["origin","start","goal"]:
			site[key]=Vector2i(int(site[key][0]),int(site[key][1]))
		if not site.fork.is_empty():
			site.fork.goal=Vector2i(int(site.fork.goal[0]),int(site.fork.goal[1]))
			site.fork.junction=Vector2(site.fork.junction[0],site.fork.junction[1])
		heads.append((site.start-Vector2i.ONE)/2)
		var segments:=PackedFloat32Array()
		for segment in site.walls: segments.append_array(PackedFloat32Array(segment))
		site.walls=segments
		var props:=PackedVector4Array()
		for item in site.props: props.append(Vector4(item[0],item[1],item[2],item[3]))
		site.props=props
	atlas.set_meta("sites",sites)
	if ResourceSaver.save(atlas,"res://data/mountain_trails.res",ResourceSaver.FLAG_COMPRESS)!=OK:
		quit(1)
		return
	var roads:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(source.path_join("passes.json")))
	var road_map:=FileAccess.get_file_as_bytes(source.path_join("pass_map.bin"))
	var lookup:=FileAccess.get_file_as_bytes(source.path_join("pass_lookup.bin"))
	var road_tiles:=FileAccess.get_file_as_bytes(source.path_join("pass_tiles.bin")).to_int32_array()
	var banks:=FileAccess.get_file_as_bytes(source.path_join("pass_banks.bin")).to_int32_array()
	for index in banks:
		var at:=(index+1001)*4+3
		bytes[at]=maxi(140,bytes[at])
	var side:=int(roads.size)
	if road_tiles.is_empty() or road_tiles.size()%5!=0 or road_map.size()!=side*side*4 or lookup.size()!=157*354*4:
		quit(1)
		return
	var surface:=Image.create_from_data(side,side,false,Image.FORMAT_RGBA8,road_map)
	var shoulders:={}
	for item in roads.props:
		var key:=Vector2i(floori(item[0]/160.),floori(item[2]/160.))
		if not shoulders.has(key): shoulders[key]=PackedVector4Array()
		shoulders[key].append(Vector4(item[0],item[1],item[2],item[3]))
	surface.set_meta("shoulders",shoulders)
	# The scenery loader works in 160 m patches. A full wall belongs to
	# its middle patch, so the cap has no seams at patch boundaries.
	var wall_runs:Array=JSON.parse_string(FileAccess.get_file_as_string(source.path_join("pass_walls.json")))
	var trees:=FileAccess.get_file_as_bytes(source.path_join("woodland.bin")).to_float32_array()
	if wall_runs.is_empty() or trees.is_empty() or trees.size()%4:
		quit(1)
		return
	var walls:={}
	for wall in wall_runs:
		var rows:=PackedFloat32Array(wall.rows)
		var mid:=(rows.size()/7/2)*7
		var key:=Vector2i(floori(rows[mid]/160.),floori(rows[mid+2]/160.))
		var fallen:=PackedVector4Array()
		for p in wall.rocks: fallen.append(Vector4(p[0],p[1],p[2],p[3]))
		if not walls.has(key): walls[key]=[]
		walls[key].append({"road":int(wall.road),"rows":rows,"rocks":fallen})
	surface.set_meta("walls",walls)
	var woodland:={}
	for i in range(0,trees.size(),4):
		var key:=Vector2i(floori(trees[i]/160.),floori(trees[i+2]/160.))
		if not woodland.has(key): woodland[key]=PackedVector4Array()
		woodland[key].append(Vector4(trees[i],trees[i+1],trees[i+2],trees[i+3]))
	surface.set_meta("woodland",woodland)
	surface.set_meta("lookup",Image.create_from_data(157,354,false,Image.FORMAT_RGBA8,lookup))
	if ResourceSaver.save(surface,"res://data/pass_roads.res",ResourceSaver.FLAG_COMPRESS)!=OK:
		quit(1)
		return
	tiles.append_array(road_tiles)
	for road in roads.routes:
		for key in ["start","goal","crest"]:
			road[key]=Vector2i(int(road[key][0]),int(road[key][1]))
		road.bearing=Vector2(road.bearing[0],road.bearing[1])
		road.bend=Vector2(road.bend[0],road.bend[1])
		road.facing=Vector2(road.facing[0],road.facing[1])
		road.erase("line")
		var bays:=PackedVector2Array()
		for point in road.bays: bays.append(Vector2(point[0],point[1]))
		road.bays=bays
		road.lanes=int(road.lanes)
		road.gate=int(road.gate)
		road.regions=PackedInt32Array(road.regions)
	var world:=Image.create_from_data(1001,2262,false,Image.FORMAT_RGBA8,bytes)
	var estuary:=FileAccess.get_file_as_bytes(source.path_join("estuary.bin"))
	if estuary.size()!=2001*481*4:
		quit(1)
		return
	world.set_meta("estuary",Image.create_from_data(2001,481,false,Image.FORMAT_RGBA8,estuary))
	var groups:=FileAccess.get_file_as_bytes(source.path_join("pass_groups.bin"))
	if groups.size()!=500*1130:
		quit(1)
		return
	var gates:={}
	for site in roads.sites:
		for field in ["tiles","doors","docks"]:
			var points:Array[Vector2i]=[]
			for p in site[field]: points.append(Vector2i(int(p[0]),int(p[1])))
			site[field]=points
		for field in ["centre","direction"]:
			site[field]=Vector2(site[field][0],site[field][1])
		var spine:=PackedVector2Array()
		for point in site.spine: spine.append(Vector2(point[0],point[1]))
		site.spine=spine
		var debris:=PackedVector4Array()
		for d in site.debris: debris.append(Vector4(d[0],d[1],d[2],d[3]))
		site.debris=debris
		for vehicle in site.vehicles:
			vehicle.point=Vector2(vehicle.point[0],vehicle.point[1])
		site.id=int(site.id)
		site.road=int(site.road)
		gates[site.id]=site
	world.set_meta("blockades",gates)
	world.set_meta("pass_groups",groups)
	world.set_meta("blocked",runs)
	world.set_meta("districts",districts)
	world.set_meta("south",south)
	world.set_meta("trails",tiles)
	world.set_meta("passes",roads.routes)
	world.set_meta("trailheads",heads)
	quit(ResourceSaver.save(world,"res://data/terrain.res",ResourceSaver.FLAG_COMPRESS))

func _pack_rivers(source:String) -> bool:
	var current:=FileAccess.get_file_as_bytes(source.path_join("river_flow.bin"))
	var lookup:=FileAccess.get_file_as_bytes(source.path_join("river_lookup.bin"))
	var wakes:=FileAccess.get_file_as_bytes(source.path_join("river_wakes.bin"))
	var rocks:=FileAccess.get_file_as_bytes(source.path_join("river_stones.bin")).to_float32_array()
	var side:=roundi(sqrt(wakes.size()/2.))
	if current.size()!=1001*2261*2 or lookup.size()!=313*707*2 or rocks.is_empty() or rocks.size()%4:
		return false
	if side==0 or side%65!=0 or side*side*2!=wakes.size(): return false
	var rivers:=Image.create_from_data(1001,2261,false,Image.FORMAT_RG8,current)
	rivers.set_meta("lookup",Image.create_from_data(313,707,false,Image.FORMAT_RG8,lookup))
	rivers.set_meta("wakes",Image.create_from_data(side,side,false,Image.FORMAT_RG8,wakes))
	var bars:={}
	for i in range(0,rocks.size(),4):
		var key:=Vector2i(floori(rocks[i]/160.),floori(rocks[i+2]/160.))
		if not bars.has(key): bars[key]=PackedVector4Array()
		bars[key].append(Vector4(rocks[i],rocks[i+1],rocks[i+2],rocks[i+3]))
	rivers.set_meta("bars",bars)
	return ResourceSaver.save(rivers,"res://data/river_shoals.res",ResourceSaver.FLAG_COMPRESS)==OK
