extends SceneTree
const Cargo := preload("res://scripts/cargo_visual.gd")
const Cheats := preload("res://scripts/cheats.gd")
var failures := 0

func expect(ok: bool, reason: String) -> void:
	if not ok:
		failures += 1
		push_error(reason)

func _init() -> void:
	call_deferred("run")

func run() -> void:
	var world := WorldState.new()
	world.create_map()
	var count := world.ground_goods.size()
	var msg := Cheats.execute(world,"spawn crane")
	expect(msg.begins_with("Spawned tower crane") and world.ground_goods.size()==count+1,msg)
	var pile: Dictionary = world.ground_goods.back()
	expect(pile.good=="construction_equipment" and pile.grade==3 and pile.quantity==1,"Spawned G3")
	var holder := Node3D.new()
	root.add_child(holder)
	Cargo.pile(holder,pile.good,1,pile.grade)
	var meshes := holder.find_children("*","MeshInstance3D",true,false)
	expect(meshes.size()==12,"Four crane components at three detail levels")
	for level in Cargo.CRANE_RANGES:
		var bounds := AABB()
		var parts := 0
		for m in meshes:
			if not m.name.ends_with("_"+level): continue
			parts += 1
			var limits:Vector2 = Cargo.CRANE_RANGES[level]
			expect(m.visibility_range_begin==limits.x and m.visibility_range_end==limits.y,"Crane ranges")
			bounds = bounds.merge(m.global_transform*m.get_aabb())
		expect(parts==4 and absf(bounds.end.y-50.4)<.01 and bounds.end.x>39.9 and bounds.position.x< -12,"Crane profile "+level)
	expect(not Cargo.supports("construction_equipment"),"Crane stays off vehicle beds")
	holder.free()
	var dozer := Node3D.new()
	root.add_child(dozer)
	Cargo.pile(dozer,"construction_equipment",1,2)
	expect(dozer.find_children("*","MeshInstance3D",true,false).size()==1,"G2 retains parked dozer")
	dozer.free()
	print("TOWER_CRANE_TEST: %d failures" % failures)
	quit(1 if failures else 0)
