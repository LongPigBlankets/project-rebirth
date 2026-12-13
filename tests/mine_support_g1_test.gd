extends "res://tests/pit_sorter_connection_test.gd"

const Support = preload("res://scripts/mine_support.gd")

func bounds(model: Node3D) -> AABB:
	var combined := AABB()
	for piece in model.find_children("*","MeshInstance3D",true,false):
		var box: AABB = model.global_transform.affine_inverse() * piece.global_transform * piece.get_aabb()
		combined = combined.merge(box) if combined.has_volume() else box
	return combined

func run() -> void:
	var menu = preload("res://scripts/build_catalog.gd").grouped_buildings().extraction
	check(Support.WALL in menu and Support.TUNNEL in menu,"Both assets in Extraction")
	var world := WorldState.new()
	var session := SimulationSession.new(world)
	for good in ["wood","iron","concrete"]: world.stock[good] = 999
	var tunnel := world.place_building(Support.TUNNEL,Vector2i(45,33),0,true)
	var portal = Factory.create(Support.TUNNEL)
	root.add_child(portal)
	check(absf(bounds(portal).end.y-3.285)<.01,"Approved tunnel model imports")
	portal.free()
	for turn in range(4):
		check(world.relocate_building(tunnel,tunnel.tile,turn).is_empty(),"Rotate tunnel")
		for i in range(3):
			var middle: Vector2i = tunnel.tile + Industry.rotate(Vector2i(1,i),turn,Vector2i(3,3))
			var pier: Vector2i = tunnel.tile + Industry.rotate(Vector2i(0,i),turn,Vector2i(3,3))
			check(world.walkable(middle) and not world.walkable(pier),"Passable corridor and solid portal side")
	var ids := []
	for layout in range(3):
		var angle: int = Support.ANGLES[layout]
		for n in range(1,4):
			var tile := Vector2i(32+(n-1)*9,47+layout*8)
			var turn := (layout+n)%4
			var result := session.submit("place_building",{"kind":Support.WALL,"tile":tile,"rotation":turn,"wall_tiers":n,"wall_angle":angle})
			check(result.ok,"Paid placement %d° %d tier(s)"%[angle,n])
			if not result.ok: continue
			var b = world.get_building(result.id)
			ids.append([b.id,n,angle,turn])
			var size := Support.size(angle)
			check(b.footprint()==(Vector2i(size.y,size.x) if turn%2 else size),"Rotated reservation")
			check(not world.placement_error(Support.TUNNEL,tile,0,-1,true).is_empty(),"No overlapping module")
			var model = Factory.create(Support.WALL,false,n,angle)
			root.add_child(model)
			var shape := bounds(model)
			check(absf(shape.end.y-Support.height(n,angle))<.002,"Imported full height")
			check(shape.position.x >= -size.x-.002 and shape.end.x <= size.x+.002 and shape.position.z >= -size.y-.002 and shape.end.z <= size.y+.002,"Entire model within reserved plot")
			var runs := 1 if angle==0 else 2
			check(model.find_children("BaseDrain*","MeshInstance3D",true,false).size()==runs,"One drain per wing at ground level")
			check(model.find_children("CribCourses*","MeshInstance3D",true,false).size()==runs*n,"Continuous tier stack")
			check(model.find_children("Pier*","MeshInstance3D",true,false).size()==int(angle!=0),"One shared corner pillar")
			if angle: check(model.has_node("Pier%dT%d"%[angle,n]),"Correct corner pillar")
			model.free()
			check(session.snapshot.get_building(b.id).stats.wall_angle==angle,"Published layout")
	check(world.place_building(Support.WALL,Vector2i(30,78),0,true,4,0)==null,"Reject four tiers")
	check(world.place_building(Support.WALL,Vector2i(30,78),0,true,1,60)==null,"Reject 60 degree corner")
	var save := OS.get_temp_dir().path_join("rebirth-mine-support-%d.json"%OS.get_process_id())
	check(session.save_to(save)==OK and session.load_from(save),"Actual world save and reload")
	for record in ids:
		var b=session.snapshot.get_building(record[0])
		check(b!=null and b.stats.wall_tiers==record[1] and b.stats.wall_angle==record[2] and b.quarter_turns==record[3],"Height, return and rotation persisted")
	DirAccess.remove_absolute(save)
	print("Mine Support: both assets, all nine wall states, player placement, mesh bounds, tunnel passage and save/reload. Failures: ", failures)
	quit(1 if failures else 0)
