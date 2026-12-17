extends RefCounted
## Goods that travel boxed have no model of their own: they ride in a shared timber crate
## with their inventory icon printed flat on its sides and lid. Used wherever the good is
## moved or set down: on vehicles, in a settler's hands and in piles on the ground.

const Icons := preload("res://scripts/good_icons.gd")
const Catalog := preload("res://scripts/data/catalog.gd")
const Inventory := preload("res://scripts/graded_inventory.gd")
const Carts := preload("res://scripts/cart_logistics.gd")
const LODS := [
	preload("res://assets/goods/props/freight_crate_lod0.glb"),
	preload("res://assets/goods/props/freight_crate_lod1.glb"),
	preload("res://assets/goods/props/freight_crate_lod2.glb"),
]
# Each level starts a little before the last one ends, and none has a margin. A margin only
# holds on to a level already showing: a crate made inside it would show none at all.
const RANGES := [Vector2(0,25),Vector2(24.9,60),Vector2(59.9,0)]
const SIZE := Vector3(0.54,0.42,0.50)
const POSTER_MATERIAL := "crate_poster"

# Rows start at the cab and run along local +Z. Measured after the vehicle
# rotations and the flatbed's fifth-wheel offset in FrontierView.
const BEDS := {
	"pickup": {"columns":2, "rows":4, "floor":0.835, "first":0.63, "spacing":0.51},
	"lorry": {"columns":4, "rows":22, "floor":1.49, "first":-3.30, "spacing":0.52},
	"cart": {"columns":2, "rows":2, "floor":1.277, "first":0.24, "spacing":0.52},
}
## A pile on the ground shows one crate for each of these many units, up to PILE_MAX.
const PILE_UNITS := 10
const PILE_MAX := 3

# The printed sheet, as on the packaged-solids trailer: cream paper, a thin border line.
const POSTER_PIXELS := 512
const PAPER := Color("f6ecd0")
# Printed paper returns less light than its colour alone says; at full strength noon bleaches it.
const REFLECTANCE := Color(0.84,0.84,0.84)
const BORDER := Color("102038")
const ART_SHARE := 0.88

static var _meshes: Array[Mesh] = []
static var _materials: Dictionary = {}

static func boxes(good: String) -> bool:
	return Catalog.document("starting_supplies").has(good)

## The good's icon printed on a sheet. Opaque, so clouds shade it like the crate's wood
## (cloud_shade.gd leaves transparent materials alone).
static func poster(good: String) -> Image:
	var art := Icons.icon(good).get_image()
	# The headless renderer has no texture data.
	if art == null or art.is_empty(): return null
	if art.is_compressed(): art.decompress()
	art.convert(Image.FORMAT_RGBA8)
	art = art.get_region(art.get_used_rect())
	var room := POSTER_PIXELS*ART_SHARE
	var shrink := minf(room/art.get_width(),room/art.get_height())
	art.resize(roundi(art.get_width()*shrink),roundi(art.get_height()*shrink),Image.INTERPOLATE_LANCZOS)
	var sheet := Image.create_empty(POSTER_PIXELS,POSTER_PIXELS,false,Image.FORMAT_RGBA8)
	sheet.fill(PAPER)
	var inset := roundi(POSTER_PIXELS*0.018)
	var line := maxi(2,roundi(POSTER_PIXELS*0.009))
	var inner := POSTER_PIXELS-2*inset
	for edge in [Rect2i(inset,inset,inner,line),Rect2i(inset,inset+inner-line,inner,line),Rect2i(inset,inset,line,inner),Rect2i(inset+inner-line,inset,line,inner)]:
		sheet.fill_rect(edge,BORDER)
	sheet.blend_rect(art,Rect2i(Vector2i.ZERO,art.get_size()),(Vector2i(POSTER_PIXELS,POSTER_PIXELS)-art.get_size())/2)
	sheet.convert(Image.FORMAT_RGB8)
	sheet.generate_mipmaps()
	return sheet

static func material(good: String) -> StandardMaterial3D:
	if not _materials.has(good):
		var sheet := StandardMaterial3D.new()
		sheet.resource_name = POSTER_MATERIAL+"_"+good
		var image := poster(good)
		if image != null: sheet.albedo_texture = ImageTexture.create_from_image(image)
		sheet.albedo_color = REFLECTANCE
		sheet.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		sheet.texture_repeat = false
		sheet.roughness = 0.8
		_materials[good] = sheet
	return _materials[good]

static func _load_meshes() -> void:
	if not _meshes.is_empty(): return
	for scene: PackedScene in LODS:
		var root: Node = scene.instantiate()
		var found: Array[Node] = root.find_children("*","MeshInstance3D",true,false)
		if root is MeshInstance3D: found.push_front(root)
		_meshes.append((found[0] as MeshInstance3D).mesh)
		root.free()

## One crate of a good, standing on its parent's origin.
static func create(good: String) -> Node3D:
	_load_meshes()
	var crate := Node3D.new()
	crate.name = "Crate"
	crate.set_meta("good",good)
	for level in range(_meshes.size()):
		var part := MeshInstance3D.new()
		part.name = "Lod%d" % level
		part.mesh = _meshes[level]
		for surface in range(part.mesh.get_surface_count()):
			if part.mesh.surface_get_material(surface).resource_name == POSTER_MATERIAL:
				part.set_surface_override_material(surface,material(good))
		part.visibility_range_begin = RANGES[level].x
		part.visibility_range_end = RANGES[level].y
		crate.add_child(part)
	return crate

## A load in someone's hands (one crate) or a pile on the ground (up to three, the third on top).
static func pile(parent: Node3D,good: String,amount: int) -> void:
	var count := clampi(ceili(float(amount)/PILE_UNITS),1,PILE_MAX)
	var spots := [Vector3(-0.29,0,0),Vector3(0.29,0,0),Vector3(0,SIZE.y,0)]
	for i in range(count):
		var crate := create(good)
		if count > 1: crate.position = spots[i]
		parent.add_child(crate)

## Match loads.fill_step, using the live vehicle capacity. A partial load
## rounds to the nearest quarter, with ties going to the fuller load.
static func load_plan(cargo: Dictionary,slots: int,capacity: int) -> Array[String]:
	var amounts := {}
	var total := 0
	for token in cargo:
		var good := Inventory.good(str(token))
		var amount := int(DataSchema.number(cargo[token]))
		if amount > 0 and boxes(good):
			amounts[good] = amounts.get(good,0)+amount
			total += amount
	var plan: Array[String] = []
	if total == 0 or capacity <= 0: return plan
	var quarters := clampi(roundi(4.0*total/capacity),1,4)
	var count := roundi(slots*quarters/4.0)
	# Share the visible slots proportionally. Start with the largest loads
	# when there are more kinds than visible crates.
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
	if node.get_meta("crate_cargo",{}) == cargo: return
	node.set_meta("crate_cargo",cargo.duplicate())
	var bed: Dictionary = BEDS[kind]
	var plan := load_plan(cargo,bed.rows*bed.columns,Carts.capacity(cart))
	if node.get_meta("crate_plan",[]) == plan: return
	node.set_meta("crate_plan",plan)
	var old := node.get_node_or_null("Crates")
	if old != null:
		node.remove_child(old)
		old.queue_free()
	if plan.is_empty(): return
	var load_root := Node3D.new()
	load_root.name = "Crates"
	node.add_child(load_root)
	var columns: int = bed.columns
	for i in range(plan.size()):
		var crate := create(plan[i])
		var x := (i%columns-(columns-1)*0.5)*0.55
		crate.position = Vector3(x,bed.floor,bed.first+floori(float(i)/columns)*bed.spacing)
		load_root.add_child(crate)
