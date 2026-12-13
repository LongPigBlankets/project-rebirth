extends "res://tests/pit_sorter_connection_test.gd"

const Lift = preload("res://scripts/quarry_lift.gd")

const Cut = preload("res://scripts/quarry_excavation.gd")

func excavate(w,q) -> void:
	var digger:=SettlerData.new()
	digger.id=7
	for stand in q.work_tiles():
		if w.walkable(stand):
			digger.position=Definitions.tile_center(stand)
			break
	w.settlers.append(digger)
	check(w.assign(digger,"Work",q.id),"Digger can reach site")
	for i in range(Cut.WORK_MINUTES): w.advance(Definitions.TICK)
	check(Cut.stage(q)==Cut.STAGES,"Worker completed the quarry cut")

func run() -> void:
	check(Lift.QUARRY in preload("res://scripts/build_catalog.gd").grouped_buildings().extraction,"Quarry in Extraction")
	for turn in range(4):
		var anchor := Vector2i(38,38)
		var end = Industry.ports(building(Lift.QUARRY,anchor,turn))[0]
		var inlet_port = Industry.ports(building(Lift.DERRICK,Vector2i.ZERO,turn))[0]
		var tile: Vector2i = end.cell + end.direction - inlet_port.cell
		for quarry_first in [true,false]:
			var w := WorldState.new()
			w.needs_enabled = false
			var q: BuildingData
			var d: BuildingData
			if quarry_first:
				q = w.place_building(Lift.QUARRY,anchor,turn,true)
				d = w.place_building(Lift.DERRICK,tile,turn,true)
			else:
				d = w.place_building(Lift.DERRICK,tile,turn,true)
				q = w.place_building(Lift.QUARRY,anchor,turn,true)
			check(q!=null and d!=null,"Both modules place at turn %s, quarry first %s"%[turn,quarry_first])
			if q==null or d==null: continue
			w.advance(Definitions.TICK)
			check(w.industry.connected(w,d,"face_in")==q,"Matched working face")
			check(q.stats.excavation_minutes==0 and d.status=="Waiting for quarry excavation","Fresh unworked site and waiting derrick")
			excavate(w,q)
			w.advance(Definitions.TICK)
			var site = Factory.create(Lift.QUARRY)
			var rig = Factory.create(Lift.DERRICK)
			var mount := Node3D.new()
			root.add_child(site)
			root.add_child(mount)
			mount.add_child(rig)
			site.position=q.world_position()
			mount.position=d.world_position()
			site.rotation.y=-turn*PI/2
			mount.rotation.y=site.rotation.y
			Lift.face_pose(site,q)
			Lift.pose(rig,d)
			var source: MeshInstance3D=site.get_node("FaceStone")
			var load_mesh: MeshInstance3D=rig.get_node_or_null("Jib/HookBlock/QuarryStone")
			if load_mesh==null:
				check(false,"Excavation released the block for rigging")
				mount.free()
				site.free()
				continue
			var bearers: MeshInstance3D=rig.get_node("Bearers")
			check(load_mesh.mesh==source.mesh and source.global_transform.is_equal_approx(load_mesh.global_transform),"Original mesh and pose coincide at the working face")
			check(source.visible and not load_mesh.visible and not rig.get_node("PickBed").visible,"Exactly one face stone before lift")
			var operator:=SettlerData.new()
			operator.id=1
			operator.position=Definitions.tile_center(d.work_tiles()[0])
			w.settlers.append(operator)
			check(w.assign(operator,"Work",d.id),"Staffed at winch")
			q.enabled=false
			w.advance(Definitions.TICK)
			check(not q.stats.has("block_taken") and int(d.stats.get("lift_step",0))==0,"Disabled source stays on face")
			q.enabled=true
			for i in range(25):
				w.advance(Definitions.TICK)
				Lift.face_pose(site,q)
				Lift.pose(rig,d)
				check(int(d.stats.get("face_source_id",-1))==q.id and not source.visible and not site.get_node("SplitTools").visible and load_mesh.visible,"Single stone on hook")
				if i==10:
					var before := load_mesh.global_transform
					d.enabled=false
					w.advance(Definitions.TICK)
					Lift.pose(rig,d)
					check(before.is_equal_approx(load_mesh.global_transform),"Disabled winch holds its load without pose drift")
					d.enabled=true
					var saved := BuildingData.from_dict(d.to_dict())
					Lift.pose(rig,saved)
					check(before.is_equal_approx(load_mesh.global_transform) and BuildingData.from_dict(q.to_dict()).stats.block_taken,"Saved load owner and lift pose")
			var load_bounds:=load_mesh.global_transform*load_mesh.get_aabb()
			var support:=bearers.global_transform*bearers.get_aabb()
			var offset:=load_bounds.get_center()-support.get_center()
			check(absf(load_bounds.position.y-support.end.y)<.002 and Vector2(offset.x,offset.z).length()<.03,"Actual face stone seated on cradle")
			check(d.status=="Block seated on cradle" and int(d.stats.lift_step)==100,"Completed lift")
			d.tile+=end.direction
			w.industry.rebuild(w)
			check(w.industry.connected(w,d,"face_in")==null,"Detached footprints do not share a source")
			mount.free()
			site.free()
	check_occupied_starter_cradle()
	print("Quarry face pickup and delivery: eight paired placements; failures: ",failures)
	quit(1 if failures else 0)

func check_occupied_starter_cradle() -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	var d=w.place_building(Lift.DERRICK,Vector2i(39,41),0,true)
	var s:=SettlerData.new()
	s.id=1
	s.position=Definitions.tile_center(d.work_tiles()[0])
	w.settlers.append(s)
	w.assign(s,"Work",d.id)
	for i in range(25): w.advance(Definitions.TICK)
	check(int(d.stats.lift_step)==100,"Starter crate on original cradle")
	var model=Factory.create(Lift.DERRICK)
	root.add_child(model)
	Lift.pose(model,d)
	var original: Transform3D=model.get_node("Jib/HookBlock/Stone").global_transform
	var q=w.place_building(Lift.QUARRY,Vector2i(38,38),0,true)
	excavate(w,q)
	w.advance(Definitions.TICK)
	Lift.pose(model,d)
	var parked: Node3D=model.get_node("ParkedCradle/Stone")
	check(d.stats.get("face_source_id",-1)==q.id and int(d.stats.lift_step)==4,"Used standalone derrick starts a quarry lift")
	check(parked.visible and parked.global_transform.is_equal_approx(original),"Existing delivered block remains on its original supports")
	model.free()
