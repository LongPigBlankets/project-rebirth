extends RefCounted
## The concrete bridge over the western gorge (world.fixed_bridges): a deck slab with
## parapets, two longitudinal beams, two piers with cutwaters standing in the river, and
## abutments on the banks. Built once from the map; its `condition` is kept for damaged
## and broken states, which come later.
const RiverCourse=preload("res://scripts/river_course.gd")
const DECK_THICKNESS:=0.7

static func build(terrain, bridge: Dictionary) -> MeshInstance3D:
	var rect: Rect2i = bridge.rect
	var deck: float = bridge.deck
	var x0 := rect.position.x * 2.0
	var x1 := rect.end.x * 2.0
	var z0 := rect.position.y * 2.0
	var z1 := rect.end.y * 2.0
	var mid_z := (z0 + z1) * 0.5
	var length := x1 - x0
	var width := z1 - z0
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	# Deck slab, walking surface at deck height.
	_box(st, Vector3((x0 + x1) * 0.5, deck - DECK_THICKNESS * 0.5, mid_z), Vector3(length, DECK_THICKNESS, width - 0.1))
	# Parapets, their outer faces 3 cm proud of the slab edge, with a wider coping.
	for side: float in [-1.0, 1.0]:
		var z := mid_z + side * (width * 0.5 - 0.11)
		_box(st, Vector3((x0 + x1) * 0.5, deck + 0.5, z), Vector3(length, 1.0, 0.28))
		_box(st, Vector3((x0 + x1) * 0.5, deck + 1.04, z), Vector3(length + 0.1, 0.1, 0.4))
		# Longitudinal beams under the slab.
		_box(st, Vector3((x0 + x1) * 0.5, deck - DECK_THICKNESS - 0.3, mid_z + side * width * 0.28), Vector3(length - 1.0, 0.6, 0.55))
	# Two piers in the river at a third and two thirds of the water, with cutwaters facing
	# upstream (north, -z).
	var level := RiverCourse.west_level(mid_z)
	var water_x0 := 9999.0
	var water_x1 := -9999.0
	for y in range(rect.position.y, rect.end.y):
		var span := RiverCourse.west_span(y)
		water_x0 = minf(water_x0, span.x * 2.0)
		water_x1 = maxf(water_x1, (span.y + 1) * 2.0)
	for f: float in [1.0 / 3.0, 2.0 / 3.0]:
		var px: float = lerpf(water_x0, water_x1, f)
		var bed: float = terrain.surface_height(px, mid_z) - 0.3
		var top := deck - DECK_THICKNESS
		_box(st, Vector3(px, (bed + top) * 0.5, mid_z), Vector3(1.1, top - bed, width - 1.4))
		var nose := Basis(Vector3.UP, PI * 0.25)
		_box(st, Vector3(px, (bed + top) * 0.5 - 0.2, mid_z - (width - 1.4) * 0.5), Vector3(0.78, top - bed - 0.4, 0.78), nose)
		_box(st, Vector3(px, (bed + top) * 0.5 - 0.2, mid_z + (width - 1.4) * 0.5), Vector3(0.78, top - bed - 0.4, 0.78), nose)
	# Abutments down into each bank.
	for end: float in [x0 + 1.0, x1 - 1.0]:
		var ground: float = terrain.surface_height(end, mid_z) - 0.6
		var top := deck - DECK_THICKNESS
		_box(st, Vector3(end, (ground + top) * 0.5, mid_z), Vector3(2.0, top - ground, width + 0.4))
	st.generate_normals()
	var node := MeshInstance3D.new()
	node.name = "ConcreteBridge"
	node.mesh = st.commit()
	var material := ShaderMaterial.new()
	material.shader = preload("res://shaders/concrete.gdshader")
	material.set_shader_parameter("water_level", level)
	node.material_override = material
	node.set_meta("condition", bridge.get("condition", 1.0))
	return node

## A box as flat-shaded faces (the normals generator keeps hard edges per face).
static func _box(st: SurfaceTool, centre: Vector3, size: Vector3, basis := Basis.IDENTITY) -> void:
	var h := size * 0.5
	var faces := [
		[Vector3(-1, -1, 1), Vector3(1, -1, 1), Vector3(1, 1, 1), Vector3(-1, 1, 1)],
		[Vector3(1, -1, -1), Vector3(-1, -1, -1), Vector3(-1, 1, -1), Vector3(1, 1, -1)],
		[Vector3(1, -1, 1), Vector3(1, -1, -1), Vector3(1, 1, -1), Vector3(1, 1, 1)],
		[Vector3(-1, -1, -1), Vector3(-1, -1, 1), Vector3(-1, 1, 1), Vector3(-1, 1, -1)],
		[Vector3(-1, 1, 1), Vector3(1, 1, 1), Vector3(1, 1, -1), Vector3(-1, 1, -1)],
		[Vector3(-1, -1, -1), Vector3(1, -1, -1), Vector3(1, -1, 1), Vector3(-1, -1, 1)],
	]
	for face in faces:
		var corners: Array[Vector3] = []
		for c in face: corners.append(centre + basis * (c * h))
		st.set_smooth_group(-1)
		for index in [0, 2, 1, 0, 3, 2]: st.add_vertex(corners[index])
