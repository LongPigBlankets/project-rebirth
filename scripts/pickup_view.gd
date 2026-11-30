extends RefCounted

const APPEARANCES := ["regular", "damaged", "destroyed", "enhanced"]
const MODEL_PATH := "res://assets/vehicles/pickups/pickup_%s.glb"

static func update(root: Node3D, cart: Dictionary) -> void:
	var appearance = cart.get("appearance", "")
	if appearance not in APPEARANCES:
		appearance = "destroyed" if cart.get("broken", false) else "regular"
	if root.get_meta("pickup_appearance", "") == appearance:
		return
	var scene := load(MODEL_PATH % appearance) as PackedScene
	if scene == null:
		return
	var previous := root.get_node_or_null("PickupVisual")
	if previous:
		root.remove_child(previous)
		previous.queue_free()
	var model := scene.instantiate() as Node3D
	model.name = "PickupVisual"
	# The cart controller drives along local -Z. Vehicle assets face +Z.
	model.rotation.y = PI
	root.add_child(model)
	root.set_meta("pickup_appearance", appearance)
