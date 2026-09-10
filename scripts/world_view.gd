class_name WorldView
extends Node3D
## A replaceable visual representation of WorldState.

var state: WorldState
var people_nodes: Dictionary = {}
var building_nodes: Dictionary = {}
var resource_nodes: Dictionary = {}
var ground_good_nodes: Dictionary = {}
var selection: Node3D
var preview: Node3D
var path_display: MeshInstance3D
var buildings_root: Node3D
var sunlight: DirectionalLight3D
var environment_settings: Environment
var daylight: float = 1.0
const MapLayer = preload("res://scenes/map_layer.tscn")
const TreeFactory = preload("res://scripts/tree_factory.gd")
var map_layer: Node3D
var seen_caches: Dictionary={}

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

func sphere(parent: Node3D, radius: float, pos: Vector3, color: Color) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	var mesh := SphereMesh.new()
	mesh.radius = radius
	mesh.height = radius * 2.0
	mesh.radial_segments = 8
	mesh.rings = 4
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
	for cache in state.caches:
		if cache.discovered: seen_caches[cache.id]=true
	var environment := WorldEnvironment.new()
	var settings := Environment.new()
	environment_settings = settings
	settings.background_mode = Environment.BG_COLOR
	settings.background_color = Color("8ea5a4")
	var sky_material := ProceduralSkyMaterial.new()
	sky_material.sky_top_color = Color("6f94b0")
	sky_material.sky_horizon_color = Color("c3cfcc")
	sky_material.ground_bottom_color = Color("394336")
	sky_material.ground_horizon_color = Color("adb7a0")
	var sky := Sky.new()
	sky.sky_material = sky_material
	settings.sky = sky
	settings.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	settings.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	settings.ambient_light_color = Color("d5e2d8")
	settings.ambient_light_energy = 0.40
	settings.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	environment.environment = settings
	add_child(environment)
	sunlight = DirectionalLight3D.new()
	sunlight.rotation_degrees = Vector3(-42, -38, 0)
	sunlight.light_color = Color("fff0ce")
	sunlight.light_energy = 1.1
	sunlight.shadow_enabled = true
	sunlight.directional_shadow_max_distance = 230
	sunlight.shadow_bias = 0.1
	sunlight.shadow_normal_bias = 1.0
	sunlight.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	add_child(sunlight)
	map_layer = MapLayer.instantiate()
	add_child(map_layer)
	map_layer.get_node("Terrain").build(state)
	for r in state.resources:
		var node := _resource_visual(r)
		resource_nodes[r.id] = node
	for pile in state.ground_goods:
		_add_ground_goods(pile)
	for s in state.settlers:
		var node := Node3D.new()
		node.position = s.position + Vector3.UP * state.walking_surface_height(s.position)
		node.name = "Settler_%d" % s.id
		add_child(node)
		var color: Color = Definitions.SETTLER_COLORS[posmod(s.id - 1, 5)]
		_settler_rig(node, color)
		var carry_visual := Node3D.new()
		carry_visual.name = "CarryVisual"
		carry_visual.position = Vector3(0, 0.85, -0.48)
		node.add_child(carry_visual)
		_collider(node, Vector3(0.8, 2.0, 0.8), Vector3(0, 1, 0), "settler", s.id)
		people_nodes[s.id] = node
	buildings_root = Node3D.new()
	buildings_root.name = "Buildings"
	add_child(buildings_root)
	refresh_buildings()
	var stockpile := Node3D.new()
	stockpile.position = Definitions.tile_center(state.depot)
	add_child(stockpile)
	box(stockpile, Vector3(1.8, 0.12, 1.8), Vector3(0, 0.06, 0), Color("ac946a"))
	for i in range(3):
		box(stockpile, Vector3(0.6, 0.5 + i * 0.15, 0.7), Vector3((i - 1) * 0.5, 0.3, 0), Color("b09263"))
	var depot_label := Label3D.new()
	depot_label.text = "STARTING SUPPLIES"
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

func _is_food(good: String) -> bool:
	return Definitions.GOODS.has(good) and "food" in DataSchema.array(Definitions.GOODS[good].get("tags"))

func _goods_visual(parent: Node3D, good: String, amount: int, scale_factor: float = 1.0) -> void:
	if good == "wood":
		for i in range(mini(3, amount)):
			var log := cylinder(parent, 0.09 * scale_factor, 0.62 * scale_factor, Vector3(0, i * 0.15, 0), Color("714a2d"))
			log.rotation.z = PI * 0.5
	elif _is_food(good):
		for i in range(5):
			var x := (i % 3 - 1) * 0.15 * scale_factor
			var y := (0.12 if i < 3 else 0.3) * scale_factor
			var z := (0.06 if i % 2 == 0 else -0.06) * scale_factor
			sphere(parent, 0.11 * scale_factor, Vector3(x, y, z), Color("b9473f"))
	elif good == "water":
		cylinder(parent, 0.27 * scale_factor, 0.45 * scale_factor, Vector3(0, 0.23 * scale_factor, 0), Color("765136"))
		cylinder(parent, 0.225 * scale_factor, 0.025 * scale_factor, Vector3(0, 0.465 * scale_factor, 0), Color("49c9d6"))
		var rim := TorusMesh.new()
		rim.inner_radius = 0.22 * scale_factor
		rim.outer_radius = 0.29 * scale_factor
		rim.rings = 8
		rim.ring_segments = 4
		var rim_instance := MeshInstance3D.new()
		rim_instance.mesh = rim
		rim_instance.material_override = material(Color("765136"))
		rim_instance.position.y = 0.48 * scale_factor
		parent.add_child(rim_instance)
	elif good in ["coal", "clay"]:
		for i in range(mini(amount, 3)):
			sphere(parent, 0.14 * scale_factor, Vector3((i - 1) * 0.2, 0.15, 0) * scale_factor, Color("393936") if good == "coal" else Color("b99165"))
	elif good == "wild_game":
		box(parent, Vector3(0.55, 0.25, 0.3) * scale_factor, Vector3(0, 0.18, 0), Color("8c5140"))
	elif good in ["broken_tools","basic_tools"]:
		if amount>3:
			box(parent,Vector3(0.9,0.4,0.7)*scale_factor,Vector3(0,0.2,0),Color("755035"))
		for i in range(mini(amount,3)):
			var anchor:=Vector3((i-1)*0.25,0.45 if amount>3 else 0.12,0)*scale_factor
			box(parent,Vector3(0.07,0.07,0.5)*scale_factor,anchor,Color("765136"))
			box(parent,Vector3(0.24,0.12,0.12)*scale_factor,anchor+Vector3(0,0,0.2)*scale_factor,Color("87654e") if good=="broken_tools" else Color("9ca5a8"))
	elif good in ["bottles","bottled_water"]:
		cylinder(parent,0.16*scale_factor,0.4*scale_factor,Vector3(0,0.22,0)*scale_factor,Color("49a8b2") if good=="bottled_water" else Color("a1c0b6"))
		cylinder(parent,0.07*scale_factor,0.15*scale_factor,Vector3(0,0.49,0)*scale_factor,Color("a1c0b6"))
	else:
		box(parent,Vector3(0.4,0.2,0.3)*scale_factor,Vector3(0,0.1,0),Color("899d97"))

func _update_carried_goods(node: Node3D, s: SettlerData) -> void:
	var visual: Node3D = node.get_node("CarryVisual")
	var signature := "%s:%d" % [s.carried_good, s.carried_amount]
	if visual.get_meta("signature", "") == signature: return
	visual.set_meta("signature", signature)
	for child in visual.get_children():
		visual.remove_child(child)
		child.queue_free()
	visual.visible = s.carried_amount > 0 and s.can_carry(s.carried_good)
	if visual.visible: _goods_visual(visual, s.carried_good, s.carried_amount, 0.8)

func _add_ground_goods(pile: Dictionary) -> void:
	var node := Node3D.new()
	node.name = "GroundGoods%d" % pile.id
	node.set_meta("quantity",int(pile.quantity))
	node.position = Definitions.tile_center(pile.cell) + Vector3(0, 0.05, 0)
	add_child(node)
	_goods_visual(node, pile.good, int(pile.quantity), 1.35)
	_collider(node,Vector3(1.4,0.9,1.4),Vector3(0,0.45,0),"ground_good",pile.id)
	var label := Label3D.new()
	label.text = "%s × %d" % [str(pile.good).capitalize(), int(pile.quantity)]
	label.position.y = 1.2
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.font_size = 24
	label.pixel_size = 0.022
	label.modulate = Color("fff0cc")
	node.add_child(label)
	ground_good_nodes[pile.id] = node

func _pivot(parent: Node3D, label: String, position: Vector3) -> Node3D:
	var pivot := Node3D.new()
	pivot.name = label
	pivot.position = position
	parent.add_child(pivot)
	return pivot

func _settler_rig(node: Node3D, color: Color) -> void:
	var skin := Color("c39978")
	box(node, Vector3(0.48, 0.16, 0.32), Vector3(0, 0.77, 0), color.darkened(0.2))
	var waist := _pivot(node, "Waist", Vector3(0, 0.79, 0))
	box(waist, Vector3(0.5, 0.6, 0.34), Vector3(0, 0.3, 0), color)
	var head := box(waist, Vector3(0.39, 0.4, 0.37), Vector3(0, 0.83, 0), skin)
	head.name = "Head"
	box(head, Vector3(0.41, 0.1, 0.39), Vector3(0, 0.17, 0), color.darkened(0.55))
	for side in [-1, 1]:
		box(head, Vector3(0.045, 0.045, 0.025), Vector3(side * 0.09, 0.025, -0.19), Color("343b34"))
		var label := "Left" if side == -1 else "Right"
		var arm := _pivot(waist, label + "Arm", Vector3(side * 0.36, 0.51, 0))
		box(arm, Vector3(0.17, 0.48, 0.2), Vector3(0, -0.24, 0), color)
		var hand := box(arm, Vector3(0.18, 0.16, 0.21), Vector3(0, -0.56, 0), skin)
		hand.name = "Hand"
		var leg := _pivot(node, label + "Leg", Vector3(side * 0.145, 0.76, 0))
		box(leg, Vector3(0.2, 0.63, 0.24), Vector3(0, -0.315, 0), color.darkened(0.3))
		var foot := box(leg, Vector3(0.23, 0.13, 0.37), Vector3(0, -0.695, -0.065), Color("424238"))
		foot.name = "Foot"

func update_lighting(speed: float) -> void:
	# At pause preserve the last lighting; fast-forward uses steady daylight.
	if speed == 0: return
	daylight = clampf(sin((state.hour_of_day() - 6.0) / 24.0 * TAU) * 1.5 + 0.15, 0, 1) if speed in [1.0, 2.0] else 1.0
	sunlight.light_energy = lerpf(0.18, 1.1, daylight)
	sunlight.light_color = Color("91a9ce").lerp(Color("fff0ce"), daylight)
	environment_settings.ambient_light_energy = lerpf(0.65, 0.40, daylight)
	environment_settings.ambient_light_color = Color("9cb2cb").lerp(Color("d5e2d8"), daylight)
	environment_settings.background_color = Color("263750").lerp(Color("8ea5a4"), daylight)
	var sky_material: ProceduralSkyMaterial = environment_settings.sky.sky_material
	sky_material.sky_energy_multiplier = lerpf(0.12,1.0,daylight)
	sky_material.ground_energy_multiplier = lerpf(0.12,1.0,daylight)

func _resource_visual(r: Dictionary) -> Node3D:
	var node := Node3D.new()
	node.position = Definitions.tile_center(r.cell)
	node.visible = int(r.quantity) > 0 or r.good != "wood"
	map_layer.get_node("Deposits").add_child(node)
	var color: Color = Definitions.RESOURCE_TYPES[r.good].color
	if r.good == "wood":
		var tree := TreeFactory.create(int(r.id))
		node.add_child(tree)
		# Picking follows actual branches/leaves, not an invisible box hiding neighbours.
		var body := StaticBody3D.new()
		body.set_meta("category","resource")
		body.set_meta("entity_id",r.id)
		var shape := CollisionShape3D.new()
		shape.shape = TreeFactory.collision_for(tree.mesh)
		body.add_child(shape)
		tree.add_child(body)
	elif _is_food(r.good):
		_goods_visual(node, r.good, 3, 2.2)
		_collider(node, Vector3(2, 1.5, 2), Vector3(0, 0.75, 0), "resource", r.id)
	elif r.good == "wild_game":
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
	if r.good != "wood":
		var label := Label3D.new()
		label.text = "RIVER FISHING" if r.get("site_type")=="river" else Definitions.RESOURCE_TYPES[r.good].name.to_upper()
		label.position = Vector3(0, 2, 0)
		label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		label.font_size = 30
		label.pixel_size = 0.025
		label.modulate = Color("f1e8d4")
		node.add_child(label)
	return node

func refresh_buildings() -> void:
	map_layer.get_node("Terrain").update_clearings(state)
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
			"bridge":
				for i in range(24):
					box(visual, Vector3(0.43, 0.12, depth), Vector3(-width / 2 + (i + 0.5) * width / 24, 0.2, 0), color.lightened(0.06 if i % 2 == 0 else 0))
				for z in [-depth * 0.46, depth * 0.46]:
					box(visual, Vector3(width, 0.12, 0.12), Vector3(0, 1.05, z), color.darkened(0.15))
					for x in [-width * 0.46, 0, width * 0.46]:
						box(visual, Vector3(0.15, 1.6, 0.15), Vector3(x, 0.35, z), color.darkened(0.2))
			"oven":
				box(visual, Vector3(2.5, 1.5, 2.3), Vector3(0, 0.85, 0), color)
				cylinder(visual, 1.25, 0.8, Vector3(0, 1.95, 0), color, 0.75)
				box(visual, Vector3(1.1, 0.8, 0.1), Vector3(0, 0.95, 1.18), Color("33241e"))
				box(visual, Vector3(0.8, 0.18, 0.12), Vector3(0, 0.62, 1.2), Color("e99942"))
				cylinder(visual, 0.25, 1.7, Vector3(-0.7, 2.8, -0.6), color.darkened(0.15))
			"campfire":
				for i in range(8):
					var angle := float(i) * TAU / 8
					box(visual, Vector3(0.3, 0.22, 0.3), Vector3(cos(angle) * 0.67, 0.2, sin(angle) * 0.67), Color("72776c"))
				for angle in [-0.6, 0.6]:
					var log := box(visual, Vector3(1.1, 0.22, 0.25), Vector3(0, 0.3, 0), Color("655039"))
					log.rotation.y = angle
				var flame := _pivot(visual, "Flame", Vector3(0, 0.42, 0))
				box(flame, Vector3(0.5, 0.55, 0.45), Vector3(0, 0.22, 0), Color("f38b32")).material_override = material(Color("f38b32"), true)
				box(flame, Vector3(0.26, 0.65, 0.27), Vector3(0.07, 0.45, 0), Color("ffe497")).material_override = material(Color("ffe497"), true)
				var glow := OmniLight3D.new()
				glow.name = "Firelight"
				glow.position.y = 0.8
				glow.light_color = Color("ffac55")
				glow.light_energy = 1.3
				glow.omni_range = Definitions.CAMPFIRE_RADIUS
				flame.add_child(glow)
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
			"storage":
				for x in [-width * 0.42, width * 0.42]:
					for z in [-depth * 0.42, depth * 0.42]: box(visual, Vector3(0.3, 2.8, 0.3), Vector3(x, 1.4, z), Color("55432f"))
				box(visual, Vector3(width, 0.28, depth), Vector3(0, 2.9, 0), color.darkened(0.1))
				for i in range(3): box(visual, Vector3(1.1, 0.75, 0.9), Vector3((i - 1) * 1.3, 0.5, 0), color.lightened(i * 0.05))
		var footprint := b.footprint()
		_collider(node, Vector3(footprint.x * 2, 0.3 if b.kind == "bridge" else 4.0, footprint.y * 2), Vector3(0, 0.15 if b.kind == "bridge" else 2.0, 0), "building", b.id)
		for tile in b.entry_tiles():
			box(node,Vector3(1.8,0.06,1.8),Definitions.tile_center(tile)-node.position+Vector3(0,0.035,0),Color("a49b7e"))
		for tile in b.work_tiles():
			box(node,Vector3(1.1,0.08,1.1),Definitions.tile_center(tile)-node.position+Vector3(0,0.045,0),Color("698c85"))
		building_nodes[b.id] = node

func update_people() -> void:
	for cache in state.caches:
		if not cache.discovered or seen_caches.has(cache.id): continue
		seen_caches[cache.id]=true
		var flash:=OmniLight3D.new()
		flash.position=Definitions.tile_center(DataSchema.vector2i_value(cache.location))+Vector3.UP*3
		flash.light_color=Color("fff2af")
		flash.omni_range=18
		flash.light_energy=12
		add_child(flash)
		var beam:=cylinder(flash,0.45,12,Vector3.UP*3,Color("fff2af"))
		beam.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		beam.material_override=material(Color("fff2af"),true)
		var tween:=create_tween().set_parallel(true)
		tween.tween_property(flash,"light_energy",0.0,2.5)
		tween.tween_property(beam,"scale",Vector3(0.01,1,0.01),2.5)
		tween.chain().tween_callback(flash.queue_free)
	for s in state.settlers:
		var node: Node3D = people_nodes[s.id]
		node.visible=s.inside_building<0
		for child in node.get_children():
			if child is StaticBody3D: child.collision_layer=1 if node.visible else 0
		if not node.visible: continue
		node.position = s.position + Vector3.UP * state.walking_surface_height(s.position)
		_update_carried_goods(node, s)
		if not s.path.is_empty() and not s.eating:
			var direction: Vector3 = s.path[0] - s.position
			if direction.length_squared() > 0.001:
				node.rotation.y = atan2(-direction.x, -direction.z)
		elif s.working:
			var target := s.position
			var workplace := state.get_building(s.workplace_id)
			if workplace != null: target = workplace.world_position()
			elif s.resource_id >= 0 and s.resource_id < state.resources.size(): target = Definitions.tile_center(state.resources[s.resource_id].cell)
			var direction := target - s.position
			if direction.length_squared() > 0.001: node.rotation.y = atan2(-direction.x, -direction.z)
		_animate_settler(node, s)
	for r in state.resources:
		resource_nodes[r.id].visible = int(r.quantity) > 0 or r.good != "wood"
	for pile in state.ground_goods:
		if ground_good_nodes.has(pile.id) and ground_good_nodes[pile.id].get_meta("quantity",-1)!=int(pile.quantity):
			var old: Node3D = ground_good_nodes[pile.id]
			remove_child(old)
			old.queue_free()
			ground_good_nodes.erase(pile.id)
		if not ground_good_nodes.has(pile.id): _add_ground_goods(pile)
		ground_good_nodes[pile.id].visible=pile.quantity>0
		for child in ground_good_nodes[pile.id].get_children():
			if child is StaticBody3D: child.collision_layer=1 if pile.quantity>0 else 0
	for b in state.buildings:
		if b.kind == "campfire" and building_nodes.has(b.id):
			var flame: Node3D = building_nodes[b.id].find_child("Flame", true, false)
			flame.visible = state.usable_building(b)
			flame.scale.y = 1.0 + sin(state.elapsed * 9.0 + b.id) * 0.12

func _animate_settler(node: Node3D, s: SettlerData) -> void:
	var waist: Node3D = node.get_node("Waist")
	var left_arm: Node3D = waist.get_node("LeftArm")
	var right_arm: Node3D = waist.get_node("RightArm")
	var left_leg: Node3D = node.get_node("LeftLeg")
	var right_leg: Node3D = node.get_node("RightLeg")
	waist.rotation.x = 0
	left_arm.rotation.x = 0
	right_arm.rotation.x = 0
	left_leg.rotation.x = 0
	right_leg.rotation.x = 0
	if s.eating:
		left_arm.rotation.x = 1.9
		right_arm.rotation.x = 1.9
	elif not s.path.is_empty():
		var swing := sin(s.animation_distance * TAU / 0.8) * 0.55
		left_leg.rotation.x = swing
		right_arm.rotation.x = swing
		right_leg.rotation.x = -swing
		left_arm.rotation.x = -swing
	elif s.working:
		var reach := sin(s.work_animation_time * TAU * 1.5) * 0.22
		waist.rotation.x = -0.25
		left_arm.rotation.x = 1.05 + reach
		right_arm.rotation.x = 1.05 - reach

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
