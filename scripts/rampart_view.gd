extends RefCounted
## The two authored end shapes move the bank and its retaining timbers together.
const DIRECTIONS := [Vector2i.RIGHT, Vector2i.DOWN, Vector2i.LEFT, Vector2i.UP]
static var tuft_mesh: ArrayMesh

static func dress(model: Node3D, b, walls: Dictionary, view: WorldView) -> void:
	var axis: Vector2i = DIRECTIONS[posmod(b.quarter_turns, 4)]
	var height := view.state.walking_surface_height(b.world_position())
	var left := exposed(b, walls.get(b.tile - axis), height, view)
	var right := exposed(b, walls.get(b.tile + axis), height, view)
	var bank: MeshInstance3D = model.get_node("Embankment")
	var timber: MeshInstance3D = model.get_node("Revetment")
	for part: MeshInstance3D in [bank, timber]:
		part.set_blend_shape_value(part.find_blend_shape_by_name("SlopeLeft"), float(left))
		part.set_blend_shape_value(part.find_blend_shape_by_name("SlopeRight"), float(right))
	var terrain := view.map_layer.get_node("Terrain")
	bank.material_override = terrain.get_node("Ground").material_override
	bank.set_instance_shader_parameter("earthen_rampart", true)
	add_grass(model, b.tile, left, right, terrain.get_node("MeadowTufts").material_override)

static func exposed(b, neighbour, height: float, view: WorldView) -> bool:
	if neighbour == null or posmod(neighbour.quarter_turns - b.quarter_turns, 2) != 0:
		return true
	return absf(height - view.state.walking_surface_height(neighbour.world_position())) > 0.06

static func add_grass(model: Node3D, tile: Vector2i, left: bool, right: bool, meadow: Material) -> void:
	if tuft_mesh == null:
		tuft_mesh = preload("res://scripts/grass_library.gd").template(1)
	var tufts := MultiMesh.new()
	tufts.transform_format = MultiMesh.TRANSFORM_3D
	tufts.use_custom_data = true
	tufts.mesh = tuft_mesh
	tufts.instance_count = 12
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(tile)
	for i in tufts.instance_count:
		# Two staggered rows along the crown. Seat blade roots just below the sod.
		var x := (float(i % 6) + rng.randf_range(0.15, 0.85)) / 3.0 - 1.0
		var z := (-0.12 if i < 6 else 0.12) + rng.randf_range(-0.07, 0.07)
		var h := 0.80 - absf(z) * 0.18
		h *= 1.0 + 0.045 * sin(x * PI) * cos(-z * 5.0 + x * 2.0)
		if (x < 0.0 and left) or (x > 0.0 and right):
			# Match the horizontal displacement of the imported end shape.
			x *= 1.0 - 0.88 * h
		var scale_factor := rng.randf_range(0.58, 0.83)
		var basis := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * scale_factor)
		tufts.set_instance_transform(i, Transform3D(basis, Vector3(x, h - 0.05, z)))
		tufts.set_instance_custom_data(i, Color(rng.randf_range(-0.3, 0.3), 1.0, rng.randf_range(0.2, 0.9), float(rng.randi_range(0, 1))))
	var grass := MultiMeshInstance3D.new()
	grass.name = "CrestGrass"
	grass.multimesh = tufts
	grass.material_override = meadow
	grass.set_instance_shader_parameter("raised_turf", true)
	grass.custom_aabb = AABB(Vector3(-1.45, 0, -0.8), Vector3(2.9, 1.9, 1.6))
	grass.visibility_range_end = 115.0
	model.add_child(grass)
