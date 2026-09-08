class_name WorldView
extends Node3D
## A replaceable visual representation of WorldState.

var state: WorldState
var people_nodes: Dictionary = {}
var building_nodes: Dictionary = {}
var resource_nodes: Dictionary = {}
var selection: Node3D
var preview: Node3D
var path_display: MeshInstance3D
var buildings_root: Node3D

func material(color: Color, unshaded: bool = false) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = 0.9
	if unshaded:
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return m

func box(parent: Node3D, size: Vector3, pos: Vector3, color: Color) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	instance.mesh = mesh
	instance.material_override = material(color)
	instance.position = pos
	parent.add_child(instance)
	return instance

func cylinder(parent: Node3D, radius: float, height: float, pos: Vector3, color: Color, top: float = -1) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	var mesh := CylinderMesh.new()
	mesh.bottom_radius = radius
	mesh.top_radius = radius if top < 0 else top
	mesh.height = height
	mesh.radial_segments = 10
	instance.mesh = mesh
	instance.material_override = material(color)
	instance.position = pos
	parent.add_child(instance)
	return instance

func _collider(parent: Node3D, size: Vector3, pos: Vector3, category: String, id: int) -> void:
	var body := StaticBody3D.new()
	body.set_meta("category", category)
	body.set_meta("entity_id", id)
	var shape := CollisionShape3D.new()
	var geometry := BoxShape3D.new()
	geometry.size = size
	shape.shape = geometry
	shape.position = pos
	body.add_child(shape)
	parent.add_child(body)

func build(model: WorldState) -> void:
	state = model
	var environment := WorldEnvironment.new()
	var settings := Environment.new()
	settings.background_mode = Environment.BG_COLOR
	settings.background_color = Color("8ea5a4")
	settings.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	settings.ambient_light_color = Color("d5e2d8")
	settings.ambient_light_energy = 0.3
	settings.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	environment.environment = settings
	add_child(environment)
	var sunlight := DirectionalLight3D.new()
	sunlight.rotation_degrees = Vector3(-52, -28, 0)
	sunlight.light_color = Color("fff0ce")
	sunlight.light_energy = 0.65
	sunlight.shadow_enabled = true
	sunlight.directional_shadow_max_distance = 230
	add_child(sunlight)
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(200, 200)
	ground.mesh = plane
	ground.position = Vector3(100, -0.04, 100)
	var ground_material := ShaderMaterial.new()
	ground_material.shader = load("res://shaders/ground.gdshader")
	ground.material_override = ground_material
	add_child(ground)
	box(self, Vector3(201, 1.5, 201), Vector3(100, -0.9, 100), Color("5e624c"))
	var water_mesh := BoxMesh.new()
	water_mesh.size = Vector3(2, 0.1, 2)
	var water := MultiMeshInstance3D.new()
	water.multimesh = MultiMesh.new()
	water.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	water.multimesh.mesh = water_mesh
	water.multimesh.instance_count = state.water_tiles.size()
	water.material_override = material(Color("629a9b"))
	var index: int = 0
	for tile in state.water_tiles:
		water.multimesh.set_instance_transform(index, Transform3D(Basis.IDENTITY, Definitions.tile_center(tile) + Vector3(0, 0.015, 0)))
		index += 1
	add_child(water)
	for r in state.resources:
		var node := _resource_visual(r)
		resource_nodes[r.id] = node
	for s in state.settlers:
		var node := Node3D.new()
		node.position = s.position
		add_child(node)
		var color: Color = Definitions.SETTLER_COLORS[posmod(s.id - 1, 5)]
		box(node, Vector3(0.55, 1.8, 0.45), Vector3(0, 0.9, 0), color)
		box(node, Vector3(0.57, 0.12, 0.47), Vector3(0, 1.6, 0), color.darkened(0.2))
		var parcel := box(node, Vector3(0.4, 0.4, 0.4), Vector3(0, 0.7, -0.45), Color("94805b"))
		parcel.name = "Parcel"
		_collider(node, Vector3(0.8, 2.0, 0.8), Vector3(0, 1, 0), "settler", s.id)
		people_nodes[s.id] = node
	buildings_root = Node3D.new()
	add_child(buildings_root)
	refresh_buildings()
	var stockpile := Node3D.new()
	stockpile.position = Definitions.tile_center(state.depot)
	add_child(stockpile)
	box(stockpile, Vector3(1.8, 0.12, 1.8), Vector3(0, 0.06, 0), Color("ac946a"))
	for i in range(3):
		box(stockpile, Vector3(0.6, 0.5 + i * 0.15, 0.7), Vector3((i - 1) * 0.5, 0.3, 0), Color("b09263"))
	var depot_label := Label3D.new()
	depot_label.text = "STOCKPILE"
	depot_label.font_size = 32
	depot_label.pixel_size = 0.025
	depot_label.position = Vector3(0, 2.5, 0)
	depot_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	depot_label.modulate = Color("fff0cc")
	stockpile.add_child(depot_label)
	selection = Node3D.new()
	add_child(selection)
	selection.visible = false
	preview = Node3D.new()
	add_child(preview)
	path_display = MeshInstance3D.new()
	path_display.material_override = material(Color("eed399"), true)
	add_child(path_display)

func _resource_visual(r: Dictionary) -> Node3D:
	var node := Node3D.new()
	node.position = Definitions.tile_center(r.tile)
	node.visible = int(r.amount) > 0
	add_child(node)
	var color: Color = Definitions.RESOURCE_TYPES[r.kind].color
	if r.kind == "wood":
		cylinder(node, 0.22, 2, Vector3(0, 1, 0), Color("685541"))
		cylinder(node, 1.25, 3.8, Vector3(0, 3.3, 0), color, 0.08)
		_collider(node, Vector3(1.7, 5.2, 1.7), Vector3(0, 2.6, 0), "resource", r.id)
	elif r.kind == "hides":
		box(node, Vector3(1.2, 0.55, 0.5), Vector3(0, 0.7, 0), color)
		box(node, Vector3(0.35, 0.55, 0.4), Vector3(0.6, 1.1, 0), color)
		for x in [-0.4, 0.4]:
			for z in [-0.18, 0.18]:
				box(node, Vector3(0.12, 0.55, 0.12), Vector3(x, 0.28, z), color.darkened(0.2))
		_collider(node, Vector3(1.7, 1.5, 1.2), Vector3(0, 0.75, 0), "resource", r.id)
	else:
		for i in range(4):
			var height: float = 0.3 + fmod(r.id * 0.13 + i * 0.29, 0.6)
			var pos := Vector3((i % 2 - 0.5) * 0.8, height * 0.5, (i / 2 - 0.5) * 0.8)
			box(node, Vector3(0.7, height, 0.7), pos, color.lightened(i * 0.04))
		_collider(node, Vector3(2, 1, 2), Vector3(0, 0.5, 0), "resource", r.id)
	if r.kind != "wood":
		var label := Label3D.new()
		label.text = Definitions.RESOURCE_TYPES[r.kind].name.to_upper()
		label.position = Vector3(0, 2, 0)
		label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		label.font_size = 30
		label.pixel_size = 0.025
		label.modulate = Color("f1e8d4")
		node.add_child(label)
	return node

func refresh_buildings() -> void:
	for child in buildings_root.get_children():
		buildings_root.remove_child(child)
		child.queue_free()
	building_nodes.clear()
	for b in state.buildings:
		var node := Node3D.new()
		node.position = b.world_position()
		buildings_root.add_child(node)
		var visual := Node3D.new()
		visual.rotation.y = -b.quarter_turns * PI * 0.5
		node.add_child(visual)
		var size: Vector2i = Definitions.BUILDINGS[b.kind].size
		var width: float = size.x * 2.0 - 0.3
		var depth: float = size.y * 2.0 - 0.3
		var color: Color = Definitions.BUILDINGS[b.kind].color
		box(visual, Vector3(width, 0.18, depth), Vector3(0, 0.09, 0), color.darkened(0.25))
		match b.kind:
			"tent":
				var mesh := PrismMesh.new()
				mesh.size = Vector3(width - 0.4, 3.3, depth - 0.4)
				var roof := MeshInstance3D.new()
				roof.mesh = mesh
				roof.material_override = material(color)
				roof.position.y = 1.8
				visual.add_child(roof)
				box(visual, Vector3(1.3, 1.7, 0.08), Vector3(0, 1, depth * 0.5 - 0.18), Color("4f5145"))
			"kiln":
				cylinder(visual, 2.0, 2.2, Vector3(0, 1.2, 0), color, 1.6)
				cylinder(visual, 0.65, 3.0, Vector3(-1, 3, -1), color.darkened(0.12))
				box(visual, Vector3(1.2, 0.8, 0.25), Vector3(0, 0.6, 1.9), Color("352c27"))
				box(visual, Vector3(0.8, 0.25, 0.27), Vector3(0, 0.36, 1.91), Color("e49448"))
			"workshop":
				for x in [-width * 0.43, width * 0.43]:
					for z in [-depth * 0.43, depth * 0.43]:
						box(visual, Vector3(0.3, 2.5, 0.3), Vector3(x, 1.3, z), Color("665644"))
				box(visual, Vector3(width, 0.3, depth), Vector3(0, 2.65, 0), color)
				box(visual, Vector3(4.5, 1, 1.4), Vector3(0, 0.6, -1.7), Color("76634b"))
			"pump":
				cylinder(visual, 0.5, 1.8, Vector3(0, 1, 0), color)
				box(visual, Vector3(2, 0.2, 0.2), Vector3(0.6, 2, 0), color.darkened(0.25))
				box(visual, Vector3(0.25, 0.25, 1.4), Vector3(0, 1.2, 0.6), color)
			"boiler":
				cylinder(visual, 1.25, 2.8, Vector3(0, 1.5, 0), color)
				cylinder(visual, 0.27, 3.9, Vector3(-1.5, 2, -0.5), Color("505b60"))
				box(visual, Vector3(1, 0.6, 0.4), Vector3(0, 0.5, 1.2), Color("ba7846"))
		var footprint := b.footprint()
		_collider(node, Vector3(footprint.x * 2, 4, footprint.y * 2), Vector3(0, 2, 0), "building", b.id)
		var entrance := Definitions.tile_center(b.entrance_tile()) - node.position
		box(node, Vector3(1.4, 0.06, 1.4), entrance + Vector3(0, 0.035, 0), Color("a49b7e"))
		building_nodes[b.id] = node

func update_people() -> void:
	for s in state.settlers:
		var node: Node3D = people_nodes[s.id]
		node.position = s.position
		node.get_node("Parcel").visible = s.carried_amount > 0
		if not s.path.is_empty():
			var direction: Vector3 = s.path[0] - s.position
			if direction.length_squared() > 0.001:
				node.rotation.y = atan2(-direction.x, -direction.z)
	for r in state.resources:
		resource_nodes[r.id].visible = int(r.amount) > 0

func outline(root: Node3D, size: Vector2, color: Color) -> void:
	for child in root.get_children():
		root.remove_child(child)
		child.queue_free()
	for side in [-1, 1]:
		box(root, Vector3(size.x, 0.08, 0.09), Vector3(0, 0.1, side * size.y * 0.5), color)
		box(root, Vector3(0.09, 0.08, size.y), Vector3(side * size.x * 0.5, 0.1, 0), color)

func select_at(pos: Vector3, size: Vector2) -> void:
	selection.visible = true
	selection.position = pos
	outline(selection, size, Color("f4d99a"))

func show_preview(kind: String, tile: Vector2i, rotation: int, valid: bool) -> void:
	var b := BuildingData.new()
	b.kind = kind
	b.tile = tile
	b.quarter_turns = rotation
	preview.visible = true
	preview.position = b.world_position()
	var color := Color("a2d2ac") if valid else Color("e88f7d")
	outline(preview, Vector2(b.footprint()) * 2, color)
	var floor_mesh := box(preview, Vector3(b.footprint().x * 2, 0.05, b.footprint().y * 2), Vector3(0, 0.02, 0), color.darkened(0.15))
	floor_mesh.transparency = 0.45
	box(preview, Vector3(1.2, 0.12, 1.2), Definitions.tile_center(b.entrance_tile()) - preview.position, color)

func show_path(s: SettlerData) -> void:
	if s == null or s.path.is_empty():
		path_display.mesh = null
		return
	var mesh := ImmediateMesh.new()
	mesh.surface_begin(Mesh.PRIMITIVE_LINES)
	var previous: Vector3 = s.position + Vector3(0, 0.15, 0)
	for point in s.path:
		mesh.surface_add_vertex(previous)
		mesh.surface_add_vertex(point + Vector3(0, 0.15, 0))
		previous = point + Vector3(0, 0.15, 0)
	mesh.surface_end()
	path_display.mesh = mesh
