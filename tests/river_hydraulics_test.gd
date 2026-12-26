extends SceneTree
## Hydraulic sanity of the rendered rivers: every cross-section carries the river's
## design discharge (continuity), no section needs an implausible speed, the channel
## under the concrete bridge keeps its depth, and the bridge's piers split the current.
const RiverCourse=preload("res://scripts/river_course.gd")
const WaterField=preload("res://scripts/water_field.gd")
var failures:=0
var checks:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)

## Discharge, area, mean depth and wet width of a section, from the bed the terrain draws
## and the current the water shaders read.
func section(terrain,z:float,centre:float,reach:float) -> Dictionary:
	var width:=0.0
	var area:=0.0
	var flow:=0.0
	var x:=centre-reach
	while x<centre+reach:
		var depth:float=terrain.water_level_at(x,z)-terrain.surface_height(x,z)
		if depth>0.0 and terrain.wetness(x,z)>0.4:
			width+=0.25
			area+=depth*0.25
			flow+=terrain.water_field.current_at(Vector2(x,z)).y*depth*0.25
		x+=0.25
	return {"width":width,"area":area,"q":flow,"depth":area/maxf(width,0.01),"v":flow/maxf(area,0.001)}

func _init() -> void:
	var w:=WorldState.new()
	w.create_map()
	var terrain=preload("res://scripts/terrain_layer.gd").new()
	root.add_child(terrain)
	preload("res://tests/ready_town.gd").bare()
	terrain.build(w)
	for river: String in ["west","main"]:
		var west: bool=river=="west"
		var design:float=terrain.WEST_DISCHARGE if west else terrain.MAIN_DISCHARGE
		var within:=0
		var total:=0
		var z:=102.5 if west else -47.5
		while z<(197.5 if west else 197.5):
			var s:=section(terrain,z,RiverCourse.west_centre(z) if west else terrain._channel_at(z).x,12.0 if west else 15.0)
			if s.width>1.0:
				total+=1
				if absf(s.q-design)<=design*0.3: within+=1
				var allowed:float=(lerpf(terrain.WEST_POOL_SPEED,terrain.WEST_RAPID_SPEED,RiverCourse.west_rapid(z)) if west else terrain.MAIN_SPEED)*1.25
				expect(s.v<=allowed,"%s river at z %.1f runs no faster than %.1f m/s: %.2f" % [river,z,allowed,s.v])
				if west and z>=104.0 and z<=116.0: expect(s.depth>=0.5,"The channel under and below the concrete bridge stays deep: %.2f m at z %.1f" % [s.depth,z])
			z+=1.0
		expect(total>50 and within>=total*0.9,"%s river carries %.1f m³/s through 90%% of its sections: %d of %d" % [river,design,within,total])
	# The piers: broken water on the upstream nose, whitewater behind, slack water in the
	# wake and faster water past the sides.
	for pier: Vector3 in terrain.west_piers:
		var half:float=pier.z*0.5
		var behind:Vector3=terrain.water_field.current_at(Vector2(pier.x,pier.y+half+1.5))
		# Beside the pier, on the side toward the middle of the channel.
		var toward:=signf(RiverCourse.west_centre(pier.y)-pier.x)
		var beside:Vector3=terrain.water_field.current_at(Vector2(pier.x+toward*1.8,pier.y))
		expect(behind.z>=0.5,"Whitewater trails the pier at x %.1f: %.2f" % [pier.x,behind.z])
		expect(Vector2(behind.x,behind.y).length()<Vector2(beside.x,beside.y).length(),"Slack water behind the pier, faster past its side")
		var nose:Vector3=terrain.water_field.current_at(Vector2(pier.x,pier.y-half-1.0))
		expect(nose.z>=0.3,"Water breaks on the pier's upstream nose: %.2f" % nose.z)
	print("river_hydraulics_test: %d checks, %d failures" % [checks,failures])
	terrain.free()
	quit(1 if failures else 0)
