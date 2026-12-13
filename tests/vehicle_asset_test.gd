extends SceneTree

const Pickup := preload("res://scripts/pickup_view.gd")
var failures := 0

func expect(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failures += 1

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var cart := Node3D.new()
	root.add_child(cart)
	for state in Pickup.APPEARANCES:
		Pickup.update(cart, {"appearance": state})
		var model := cart.get_node_or_null("PickupVisual") as Node3D
		expect(model != null, "Loaded " + state)
		if not model:
			continue
		expect(cart.get_child_count() == 1, "One pickup visual")
		expect(model.transform.basis.z.dot(Vector3.FORWARD) > 0.99, "Vehicle follows cart heading")
		var bounds := AABB()
		var count := 0
		for group_name in ["Body", "Wheel_FL", "Wheel_FR", "Wheel_RL", "Wheel_RR"]:
			var group := model.find_child(group_name, true, false) as Node3D
			expect(group != null, state + " has " + group_name)
			if not group:
				continue
			var levels := {}
			for mesh in group.find_children("*", "MeshInstance3D", true, false):
				var tier := str(mesh.name).rsplit("_", true, 1)[-1]
				levels[tier] = true
				var limits: Array = {"near": [0, 30], "medium": [30, 75], "far": [75, 0]}.get(tier, [-1, -1])
				expect(mesh.visibility_range_begin == limits[0] and mesh.visibility_range_end == limits[1], "Distance range for " + str(mesh.name))
				if tier == "near":
					var box: AABB = mesh.global_transform * mesh.get_aabb()
					bounds = bounds.merge(box) if count else box
					count += 1
			expect(levels.size() == 3, "Three levels on " + group_name)
		expect(bounds.size.z > 4 and bounds.size.z < 7 and bounds.size.x > 1.7, state + " metre-scale footprint")
		expect(absf(bounds.position.y) < 0.15, state + " sits on the ground " + str(bounds.position.y))
	Pickup.update(cart, {"broken": true})
	expect(cart.get_meta("pickup_appearance") == "destroyed", "Salvage arrival uses wreck")
	Pickup.update(cart, {"appearance": "unknown"})
	expect(cart.get_meta("pickup_appearance") == "regular", "Working arrival uses regular")
	var model := cart.get_child(0)
	Pickup.update(cart, {})
	expect(cart.get_child(0) == model, "Refreshing a cart reuses its model")
	print("Pickup family checks completed with ", failures, " failures.")
	quit(1 if failures else 0)
