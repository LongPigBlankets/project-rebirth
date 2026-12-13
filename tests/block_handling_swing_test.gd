extends "res://tests/pit_sorter_connection_test.gd"

const Kind := "block_handling_g1"

func run() -> void:
	check(Kind in preload("res://scripts/build_catalog.gd").grouped_buildings().extraction, "Extraction menu")
	var m = Factory.create(Kind)
	if m == null:
		check(false, "Imported derrick loads")
		quit(1)
		return
	root.add_child(m)
	var player: AnimationPlayer = m.get_node("AnimationPlayer")
	player.assigned_animation = "QuarryLift"
	var jib: Node3D = m.get_node("Jib")
	var brace: Node3D = jib.get_node("Brace")
	var stone: MeshInstance3D = jib.get_node("HookBlock/Stone")
	var bearers: MeshInstance3D = m.get_node("Bearers")
	var pick_bed: MeshInstance3D = m.get_node("PickBed")
	var station: Node3D = m.get_node("WinchStation")
	for turn in range(4):
		var w := WorldState.new()
		w.needs_enabled = false
		var b = w.place_building(Kind,Vector2i(40,40),turn,true)
		check(b != null, "Derrick places in orientation %s"%turn)
		if b == null: continue
		m.position = b.world_position()
		m.rotation.y = -turn*PI/2
		w.advance(Definitions.TICK)
		check(int(b.stats.get("lift_step",0)) == 0, "Unstaffed derrick waits")
		var s := SettlerData.new()
		s.id = 1
		s.position = Definitions.tile_center(b.work_tiles()[0])
		w.settlers.append(s)
		check(w.assign(s,"Work",b.id),"Operator can reach the winch-side approach")
		for tick in range(28): w.advance(Definitions.TICK)
		check(b.stats.get("lift_step") == 100 and b.status == "Block seated on cradle","Staffed lift delivers and holds")
		for frame in range(1,102):
			player.seek(player.current_animation_length * frame/101.0,true)
			var bounds := stone.global_transform * stone.get_aabb()
			var local_block_center: Vector3 = m.to_local(bounds.get_center())
			var local_operator: Vector3 = m.to_local(station.global_position)
			check(Vector2(local_block_center.x-local_operator.x,local_block_center.z-local_operator.z).length() > 4.0,"Stone clears the winch station")
			check(brace.global_transform.is_equal_approx(jib.global_transform),"Brace follows the jib")
			if frame == 1 or frame == 101:
				var support := pick_bed if frame == 1 else bearers
				var target: AABB = support.global_transform * support.get_aabb()
				var delta := bounds.get_center()-target.get_center()
				check(Vector2(delta.x,delta.z).length()<.005,"Load centred on support")
				check(absf(bounds.position.y-target.end.y)<.002,"Stone rests on support")
			if frame == 25 or frame == 75: check(absf(bounds.position.y-1.58)<.005,"Block raised to swing height")
			if frame == 1: check(absf(rad_to_deg(jib.rotation.y)-43)<.02,"Start heading")
			if frame == 101: check(absf(rad_to_deg(jib.rotation.y)+32)<.02,"Cradle heading")
	m.free()
	print("Block Handling G1: four placements, 101 lift poses each, failures: ", failures)
	quit(1 if failures else 0)
