extends RefCounted
## The same cargo travels in settlers' hands, on the ground and in vehicle beds.
const FreightCrate := preload("res://scripts/freight_crate.gd")
const BOXED := ["blunt_weapons","medicine"]
# Only goods with an authored in-world model belong here. Never infer cargo from a UI texture.
const MODELS := {
	"scrap": preload("res://assets/goods/props/metal_scrap.glb"),
	"salvaged_plastic": preload("res://assets/goods/props/loose_plastic.glb"),
	"slag": preload("res://assets/goods/props/slag_lod0.glb"),
	"beer": preload("res://assets/goods/props/loose_beer.glb"),
	"bottled_water": preload("res://assets/goods/props/loose_bottled_water.glb"),
	"broken_glass": preload("res://assets/goods/props/loose_broken_glass.glb"),
	"carbonated_beverage": preload("res://assets/goods/props/loose_carbonated_beverage.glb"),
	"diesel": preload("res://assets/goods/props/loose_diesel.glb"),
	"fastener": preload("res://assets/goods/props/loose_fastener.glb"),
	"frame": preload("res://assets/goods/props/loose_frame.glb"),
	"hematite": preload("res://assets/goods/props/loose_hematite.glb"),
	"insulator": preload("res://assets/goods/props/loose_insulator.glb"),
	"kerosene": preload("res://assets/goods/props/loose_kerosene.glb"),
	"leather": preload("res://assets/goods/props/loose_leather.glb"),
	"milk": preload("res://assets/goods/props/loose_milk.glb"),
	"moving_parts": preload("res://assets/goods/props/loose_moving_parts.glb"),
	"piping": preload("res://assets/goods/props/loose_piping.glb"),
	"plastic": preload("res://assets/goods/props/loose_plastic.glb"),
	"sheet": preload("res://assets/goods/props/loose_sheet.glb"),
	"solvent": preload("res://assets/goods/props/loose_solvent.glb"),
	"sulfur": preload("res://assets/goods/props/loose_sulfur.glb"),
	"tool": preload("res://assets/goods/props/loose_tool.glb"),
	"ultrapure_water": preload("res://assets/goods/props/loose_ultrapure_water.glb"),
	"vegetable_oil": preload("res://assets/goods/props/loose_vegetable_oil.glb"),
	"vessel": preload("res://assets/goods/props/loose_vessel.glb"),
	"vinegar": preload("res://assets/goods/props/loose_vinegar.glb"),
	"wine": preload("res://assets/goods/props/loose_wine.glb"),
	"wire": preload("res://assets/goods/props/loose_wire.glb"),
}
const STALE_DIESEL := preload("res://assets/goods/props/loose_stale_diesel.glb")
const SLAG_LOADS := [
	preload("res://assets/goods/props/slag_fill25_lod0.glb"),
	preload("res://assets/goods/props/slag_fill50_lod0.glb"),
	preload("res://assets/goods/props/slag_fill75_lod0.glb"),
	MODELS.slag,
]
const Inventory := preload("res://scripts/graded_inventory.gd")
const Carts := preload("res://scripts/cart_logistics.gd")

# Rows start at the cab and run along local +Z. Measured after the vehicle
# rotations and the flatbed's fifth-wheel offset in FrontierView.
const BEDS := {
	"wheelbarrow": {"columns":2, "rows":2, "floor":0.62, "first":-0.19, "spacing":0.38},
	"pickup": {"columns":2, "rows":4, "floor":0.835, "first":0.63, "spacing":0.51},
	"lorry": {"columns":4, "rows":22, "floor":1.49, "first":-3.30, "spacing":0.52},
	"cart": {"columns":2, "rows":2, "floor":1.277, "first":0.24, "spacing":0.52},
}
## A pile on the ground shows one load for each of these many units, up to PILE_MAX.
const PILE_UNITS := 10
const PILE_MAX := 3

static func supports(good: String) -> bool:
	return good in MODELS or good in BOXED or good in ["wood","bottles"]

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

static func create(good: String,grade: int = 1) -> Node3D:
	if good in BOXED: return FreightCrate.create(good)
	var item := Node3D.new()
	item.name = "LooseCargo"
	item.set_meta("good",good)
	if good in MODELS:
		var scene: PackedScene = STALE_DIESEL if good == "diesel" and grade == 1 else MODELS[good]
		var model := scene.instantiate() as Node3D
		# The source slag heap covers an entire pickup bed.
		if good == "slag": model.scale = Vector3.ONE*0.225
		item.add_child(model)
		return item
	match good:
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
static func pile(parent: Node3D,good: String,amount: int,grade: int = 1) -> void:
	var count := clampi(ceili(float(amount)/PILE_UNITS),1,PILE_MAX)
	var top := Vector3(0,FreightCrate.SIZE.y,0) if good in BOXED else Vector3(0,0,0.51)
	var spots := [Vector3(-0.29,0,0),Vector3(0.29,0,0),top]
	for i in range(count):
		var item := create(good,grade)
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
			# G1 is stale diesel. All higher grades share the clean can.
			if good == "diesel" and Inventory.grade(str(token)) > 1: good = "diesel@2"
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
	if kind == "pickup" and plan.all(func(id): return id == "slag"):
		var heap := SLAG_LOADS[int(plan.size()/2)-1].instantiate() as Node3D
		heap.position = Vector3(0,bed.floor,1.4)
		load_root.add_child(heap)
		return
	var columns: int = bed.columns
	for i in range(plan.size()):
		var item := create(Inventory.good(plan[i]),Inventory.grade(plan[i]))
		var x := (i%columns-(columns-1)*0.5)*0.55
		if kind=="wheelbarrow":
			item.scale*=.6
			x*=.6
		item.position = Vector3(x,bed.floor,bed.first+floori(float(i)/columns)*bed.spacing)
		if plan[i] == "scrap":
			# Turn loose pieces without moving them outside their deck space.
			item.rotation.y = deg_to_rad(hash(i)%360)
		load_root.add_child(item)
