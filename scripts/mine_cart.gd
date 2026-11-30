extends RefCounted
## The shaft buffer holds extracted material until its cart actually tips.
## Progress 1–4 is the loaded trip, 5–7 is the empty return.
const LOAD_KG := 10.0
const Inventory = preload("res://scripts/graded_inventory.gd")

static func contents(buffer: Dictionary) -> float:
	var total := 0.0
	for amount in buffer.values(): total += maxf(0.0, DataSchema.number(amount))
	return total

static func tick(world, network, shaft, driver) -> void:
	shaft.stats.hoist_driver_id = driver.id
	var pit = network.connected(world, shaft, "goods_cart_out", "pit_development_g1")
	if pit == null:
		shaft.stats.cart_step = 0
		shaft.status = "Connect cart rails to the pit receiver"
		return
	var capacity := float(Definitions.BUILDING_TYPES[pit.kind].storage_capacity)
	var step := clampi(int(shaft.stats.get("cart_step",0)),0,7)
	if step == 0:
		if contents(shaft.inventory_buffers) <= 0:
			shaft.status = "Awaiting mine cart load"
			return
		if contents(pit.inventory_buffers) >= capacity:
			shaft.status = "Pit receiver full"
			return
	if step == 3:
		var room := minf(LOAD_KG, capacity - contents(pit.inventory_buffers))
		if room <= 0:
			shaft.status = "Pit receiver full"
			return
		var items := {}
		for token in shaft.inventory_buffers:
			var amount := minf(room, DataSchema.number(shaft.inventory_buffers[token]))
			if amount <= 0: continue
			items[token] = amount
			room -= amount
			Inventory.add(pit.inventory_buffers, Inventory.good(token), amount, Inventory.grade(token))
			if room <= 0: break
		Inventory.take(shaft.inventory_buffers, items)
	shaft.stats.cart_step = (step + 1) % 8
	shaft.status = "Returning empty cart" if shaft.stats.cart_step >= 4 else "Hoisting mine cart"

static func cage_drop(step: int) -> float:
	return [0.0,-4.33,-1.9,0,0,0,0,0][step]

static func pose(model: Node3D, step: int, loaded: bool, powered: bool=false) -> void:
	# Runtime meshes were baked in building coordinates at the surface landing.
	var drop := cage_drop(step)
	model.get_node("Headgear").visible = not powered
	model.get_node("HoistFall").visible = not powered
	model.get_node("CageEye").position.y = 2.155 + drop
	var travel: float = [0.0,0,0,2.93,2.93,2.93,1.45,0][step]
	var tip := deg_to_rad(48) if step == 4 else 0.0
	var pivot := Vector3(1.07,1.12,.24)
	var rotation := Basis(Vector3.RIGHT,tip)
	var rolling := Vector3(travel,drop,0)
	model.get_node("Cage").position = Vector3.UP * drop
	model.get_node("Wheels").position = rolling
	var tipped := Transform3D(rotation, rolling + pivot - rotation*pivot)
	model.get_node("Tub").transform = tipped
	model.get_node("Charge").transform = tipped
	model.get_node("Charge").visible = loaded and step < 4
	var fall: Node3D = model.get_node("HoistFall")
	var stretch := 1.0 - drop/(3.035-2.155)
	fall.transform = Transform3D(Basis.from_scale(Vector3(1,stretch,1)),Vector3.UP*3.035*(1-stretch))

static func powered_pose(model: Node3D, step: int, coupled: bool) -> void:
	for part in ["Jib","HeadSheave","UpperRope","PoweredFall"]:
		model.get_node(part).visible = coupled
	var drop := cage_drop(step) if coupled else 0.0
	var top: Vector3 = model.get_node("SheaveExit").position
	var eye: Vector3 = model.get_node("RestEye").position
	var stretch := 1.0 - drop/(top.y-eye.y)
	model.get_node("PoweredFall").transform = Transform3D(Basis.from_scale(Vector3(1,stretch,1)),Vector3.UP*top.y*(1-stretch))
	# Released rope length sets the drum and sheave angles. The pinion meshes with the bull gear.
	var angle := drop/.548
	spin_about(model.get_node("Drum"),model.get_node("DrumAxis").position,angle)
	spin_about(model.get_node("DrivePinion"),model.get_node("PinionAxis").position,-angle*46/18)
	spin_about(model.get_node("HeadSheave"),top-Vector3.RIGHT*.495,drop/.495)

static func spin_about(part: Node3D, axis: Vector3, angle: float) -> void:
	var rot := Basis(Vector3.BACK,angle)
	part.transform = Transform3D(rot,axis-rot*axis)
