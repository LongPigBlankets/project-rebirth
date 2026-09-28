extends SceneTree
## Foot traffic: settlers wear the squares they walk (footfalls straying a little), enemies
## do not, a square wears at most so fast an hour, wear grows back each day, survives
## saving, and the meadow shows it (worn grass, bare earth) and redraws tufts over a
## levelled site at the new ground height.
const Terrain=preload("res://scripts/terrain_layer.gd")
const Field=preload("res://scripts/grass_field.gd")
var checks:=0
var failures:=0
func _init() -> void: run.call_deferred()
func check(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func worn(w:WorldState,x:float,z:float) -> int:
	var c:=Vector2i(((Vector2(x,z)-w.TRAFFIC_ORIGIN)/w.TRAFFIC_CELL).floor())
	return w.foot_traffic[c.y*w.TRAFFIC_CELLS.x+c.x]
func peak(w:WorldState) -> int:
	var most:=0
	for i in w.worn_cells: most=maxi(most,w.foot_traffic[i])
	return most
func walk(w:WorldState,who:SettlerData,times:int) -> void:
	for i in range(times): w.tread(who,Vector3(100.1,0,110.25),Vector3(104.1,0,110.25))
func run() -> void:
	var w:=WorldState.new()
	w.create_map()
	var walker:SettlerData=w.settlers[0]
	check(w.foot_traffic.is_empty() and w.worn_cells.is_empty(),"A new map has no worn ground")
	# One pass wears the squares along its way; footfalls stray up to 0.35 m.
	walk(w,walker,1)
	var along:=0
	for x in range(200,208):
		for z in [109.75,110.25,110.75]: along+=1 if worn(w,x*0.5+0.25,z)>0 else 0
	check(along>=8 and along<=18,"A 4 m walk wears squares along its way (%d)"%along)
	check(worn(w,102.0,111.75)==0 and worn(w,102.0,108.75)==0,"Squares a metre beside the walk stay unworn")
	var tracked:=0
	for i in w.worn_cells: tracked+=1 if w.foot_traffic[i]>0 else 0
	check(tracked==w.worn_cells.size() and tracked>=along,"Only worn squares are tracked")
	# A crowd cannot wear a square faster than the hourly cap.
	walk(w,walker,50)
	check(peak(w)<=w.HOURLY_WEAR,"A square wears at most HOURLY_WEAR an hour (%d)"%peak(w))
	for hour in range(40):
		w.elapsed+=Definitions.SECONDS_PER_HOUR
		w._update_foot_traffic()
		walk(w,walker,20)
	check(peak(w)==255,"Wear saturates instead of wrapping")
	# Enemies do not make paths.
	var raider:=SettlerData.new()
	w.combat.enemies.append(raider)
	w.tread(raider,Vector3(80,0,80),Vector3(84,0,80))
	check(worn(w,82.0,80.0)==0,"Enemies leave no worn ground")
	w.combat.enemies.clear()
	# Hourly publication and daily recovery.
	w.elapsed+=Definitions.SECONDS_PER_HOUR
	w._update_foot_traffic()
	walk(w,walker,1)
	var revision:=w.foot_traffic_revision
	w.elapsed+=Definitions.SECONDS_PER_HOUR
	w._update_foot_traffic()
	check(w.foot_traffic_revision==revision+1,"Changed traffic is published")
	w._update_foot_traffic()
	check(w.foot_traffic_revision==revision+1,"Unchanged traffic is not republished within the hour")
	var busiest:=w.worn_cells[0]
	for i in w.worn_cells:
		if w.foot_traffic[i]>w.foot_traffic[busiest]: busiest=i
	var before:=int(w.foot_traffic[busiest])
	w.elapsed+=Definitions.DAY_SECONDS
	w._update_foot_traffic()
	check(w.foot_traffic[busiest]==int(before*w.TRAFFIC_RECOVERY),"Worn ground grows back a little each day")
	w.tread(walker,Vector3(60.1,0,60.1),Vector3(60.2,0,60.1))
	for day in range(30):
		w.elapsed+=Definitions.DAY_SECONDS
		w._update_foot_traffic()
	check(worn(w,60.1,60.1)==0,"A single passage fades completely")
	# Saving keeps the paths.
	var path:="user://foot_traffic_test.json"
	check(w.save_to(path)==OK,"Settlement with paths saves")
	var loaded:=WorldState.load_from(path)
	check(loaded!=null and loaded.foot_traffic==w.foot_traffic and loaded.worn_cells.size()==w.worn_cells.size(),"Worn ground survives saving and loading")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	# Walking really wears paths: a settler sent across the meadow.
	var fresh:=WorldState.new()
	fresh.create_map()
	fresh.needs_enabled=false
	var settler:SettlerData=fresh.settlers[0]
	var start:=Definitions.world_tile(settler.position)
	var goal:=start+Vector2i(8,0)
	check(fresh.command_move(settler,goal),"The walker has a route")
	for i in range(400):
		fresh.advance(20.0)
		if Definitions.world_tile(settler.position)==goal and settler.path.is_empty(): break
	# The route may bend around the camp, so count squares rather than follow a line.
	check(fresh.worn_cells.size()>=30,"A settler's 16 m walk wears the squares along its way (%d)"%fresh.worn_cells.size())
	# Shuffling to the next tile (a trip under SHORT_TRIP) wears nothing.
	var from:=Definitions.world_tile(settler.position)
	check(fresh.command_move(settler,from+Vector2i(0,1)),"The shuffle has a route")
	var shuffle_from:=settler.position
	var before_shuffle:=fresh.foot_traffic.duplicate()
	for i in range(40):
		fresh.advance(5.0)
		if settler.path.is_empty(): break
	var shuffle_worn:=0
	for k in range(9):
		var p:=shuffle_from.lerp(settler.position,k/8.0)
		var c:=Vector2i(((Vector2(p.x,p.z)-fresh.TRAFFIC_ORIGIN)/fresh.TRAFFIC_CELL).floor())
		var i:=c.y*fresh.TRAFFIC_CELLS.x+c.x
		shuffle_worn+=fresh.foot_traffic[i]-before_shuffle[i]
	check(settler.position.distance_to(shuffle_from)>1.0 and shuffle_worn==0,"A step to the next tile wears nothing (%d)"%shuffle_worn)
	# The meadow shows wear and rebuilds tufts over a levelled site.
	var terrain:=Terrain.new()
	root.add_child(terrain)
	terrain.build(w)
	var grass=terrain.get_node("MeadowTufts")
	check(terrain.wear_texture!=null and grass.material_override.get_shader_parameter("ground_wear")==terrain.wear_texture,"Tufts read the worn ground")
	check(terrain.ground_material.get_shader_parameter("ground_wear")==terrain.wear_texture,"The ground reads the worn ground")
	var texture_id:=terrain.wear_texture.get_instance_id()
	terrain.update_wear(w.foot_traffic)
	check(terrain.wear_texture.get_instance_id()==texture_id,"Redrawing wear reuses the texture")
	var key:Vector2i=grass.field.cells.keys()[200]
	var record:Dictionary=grass.field.cell(key)
	var count:int=record.count
	var first:=Field.transform_at(record.buffer,0).origin
	var tile:=Vector2i(floori(first.x/2.0),floori(first.z/2.0))
	w.terrain_heights[tile]=float(w.terrain_heights.get(tile,0.0))+1.0
	terrain.update_terrain(w)
	var rebuilt:Dictionary=grass.field.cell(key)
	var moved:=Field.transform_at(rebuilt.buffer,0).origin
	check(rebuilt.count==count and absf(moved.y-terrain.surface_height(moved.x,moved.z))<0.001,"Tufts over a levelled site stand on the new ground")
	check(grass.total_instances==grass.field.instance_count,"Rebuilding keeps the tuft count consistent")
	print("FOOT_TRAFFIC_TEST: %d checks, %d failures"%[checks,failures])
	quit(failures)
