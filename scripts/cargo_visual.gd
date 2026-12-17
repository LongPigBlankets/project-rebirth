extends RefCounted
## The same cargo travels in settlers' hands, on the ground and in vehicle beds.
const FreightCrate := preload("res://scripts/freight_crate.gd")
const METAL_SCRAP := preload("res://assets/goods/props/metal_scrap.glb")
const LOOSE := ["scrap","wood","bottles"]
const BOXED := ["plastic","blunt_weapons","medicine","leather"]
const Inventory := preload("res://scripts/graded_inventory.gd")
const Carts := preload("res://scripts/cart_logistics.gd")

# Rows start at the cab and run along local +Z. Measured after the vehicle
# rotations and the flatbed's fifth-wheel offset in FrontierView.
const BEDS := {
	"pickup": {"columns":2, "rows":4, "floor":0.835, "first":0.63, "spacing":0.51},
	"lorry": {"columns":4, "rows":22, "floor":1.49, "first":-3.30, "spacing":0.52},
	"cart": {"columns":2, "rows":2, "floor":1.277, "first":0.24, "spacing":0.52},
}
## A pile on the ground shows one load for each of these many units, up to PILE_MAX.
const PILE_UNITS := 10
const PILE_MAX := 3

static func supports(good: String) -> bool:
	return good in LOOSE or good in BOXED

# Reuse the original log and bottle silhouettes. Cache the three meshes so
# a full lorry shares geometry and materials across all its loads.
static var _cylinders: Dictionary = {}

static func _part(parent: Node3D,kind: String,radius: float,height: float,color: Color,pos: Vector3) -> MeshInstance3D:
	if not _cylinders.has(kind):
		var mesh := CylinderMesh.new()
		mesh.top_radius = radius
		mesh.bottom_radius = radius
		mesh.height = height
		mesh.radial_segments = 10
		var material := StandardMaterial3D.new()
		material.albedo_color = color
		material.roughness = 0.9
		mesh.material = material
		_cylinders[kind] = mesh
	var part := MeshInstance3D.new()
	part.mesh = _cylinders[kind]
	part.position = pos
	parent.add_child(part)
	return part

static func create(good: String) -> Node3D:
	if good in BOXED: return FreightCrate.create(good)
	var item := Node3D.new()
	item.name = "LooseCargo"
	item.set_meta("good",good)
	match good:
		"scrap":
			item.add_child(METAL_SCRAP.instantiate())
		"wood":
			for pos in [Vector3(0,0.105,-0.106),Vector3(0,0.105,0.106),Vector3(0,0.287,0)]:
				var log_piece := _part(item,"log",0.105,0.54,Color("714a2d"),pos)
				log_piece.rotation.z = PI/2
		"bottles":
			for x in [-0.135,0.135]:
				_part(item,"body",0.132,0.33,Color("a1c0b6"),Vector3(x,0.165,0))
				_part(item,"neck",0.058,0.124,Color("a1c0b6"),Vector3(x,0.392,0))
	return item

## Loose goods spread across the ground. Only boxed cargo stacks.
static func pile(parent: Node3D,good: String,amount: int) -> void:
	var count := clampi(ceili(float(amount)/PILE_UNITS),1,PILE_MAX)
	var top := Vector3(0,FreightCrate.SIZE.y,0) if good in BOXED else Vector3(0,0,0.51)
	var spots := [Vector3(-0.29,0,0),Vector3(0.29,0,0),top]
	for i in range(count):
		var item := create(good)
		if count > 1: item.position = spots[i]
		if good == "scrap": item.rotation.y = -PI/4 + i*2.4
		parent.add_child(item)

## Match loads.fill_step, using the live vehicle capacity. A partial load
## rounds to the nearest quarter, with ties going to the fuller load.
static func load_plan(cargo: Dictionary,slots: int,capacity: int) -> Array[String]:
	var amounts := {}
	var total := 0
	for token in cargo:
		var good := Inventory.good(str(token))
		var amount := int(DataSchema.number(cargo[token]))
		if amount > 0 and supports(good):
			amounts[good] = amounts.get(good,0)+amount
			total += amount
	var plan: Array[String] = []
	if total == 0 or capacity <= 0: return plan
	var quarters := clampi(roundi(4.0*total/capacity),1,4)
	var count := roundi(slots*quarters/4.0)
	# Share the visible slots proportionally. Start with the largest loads
	# when there are more kinds than visible slots.
	var goods := amounts.keys()
	goods.sort_custom(func(a,b): return amounts[a] > amounts[b] or (amounts[a] == amounts[b] and a < b))
	var shown := {}
	for good in goods:
		if plan.size() == count: return plan
		plan.append(good)
		shown[good] = 1
	while plan.size() < count:
		var next: String = goods[0]
		for good in goods:
			if amounts[good]*count-shown[good]*total > amounts[next]*count-shown[next]*total:
				next = good
		plan.append(next)
		shown[next] += 1
	return plan

static func update_vehicle(node: Node3D,cart: Dictionary) -> void:
	var kind: String = cart.get("vehicle_kind","cart")
	if not BEDS.has(kind): return
	var cargo: Dictionary = {} if cart.get("broken",false) else DataSchema.dictionary(cart.get("cargo"))
	if node.get_meta("last_cargo",{}) == cargo: return
	node.set_meta("last_cargo",cargo.duplicate())
	var bed: Dictionary = BEDS[kind]
	var plan := load_plan(cargo,bed.rows*bed.columns,Carts.capacity(cart))
	if node.get_meta("cargo_plan",[]) == plan: return
	node.set_meta("cargo_plan",plan)
	var old := node.get_node_or_null("Cargo")
	if old != null:
		node.remove_child(old)
		old.queue_free()
	if plan.is_empty(): return
	var load_root := Node3D.new()
	load_root.name = "Cargo"
	node.add_child(load_root)
	var columns: int = bed.columns
	for i in range(plan.size()):
		var item := create(plan[i])
		var x := (i%columns-(columns-1)*0.5)*0.55
		item.position = Vector3(x,bed.floor,bed.first+floori(float(i)/columns)*bed.spacing)
		if plan[i] == "scrap":
			# Turn loose pieces without moving them outside their deck space.
			item.rotation.y = deg_to_rad(hash(i)%360)
		load_root.add_child(item)
