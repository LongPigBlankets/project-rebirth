extends RefCounted

const REGULAR := preload("res://assets/vehicles/pickups/pickup_regular.glb")
const WRECK := preload("res://assets/vehicles/pickups/pickup_destroyed.glb")

static func build(root: Node3D, broken: bool) -> void:
	var visual := (WRECK if broken else REGULAR).instantiate() as Node3D
	visual.name = "PickupVisual"
	# The asset faces +Z; the cart controller drives along local -Z.
	visual.rotation.y = PI
	preload("res://scripts/detail_levels.gd").join(visual)
	root.add_child(visual)
