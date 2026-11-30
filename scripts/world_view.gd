class_name WorldView
extends Node3D
## A replaceable visual representation of WorldState.

var state:WorldSnapshot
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
var emissive_materials: Dictionary = {} # material instance id -> [material, authored emission strength]
var applied_emissive_boost: float = -1.0
var lighting=preload("res://scripts/lighting_controller.gd").new()
var selected_access_building:int=-1
const MapLayer = preload("res://scenes/map_layer.tscn")
const TreeFactory = preload("res://scripts/tree_factory.gd")
const IndustrialView = preload("res://scripts/industrial_view.gd")
const TentFactory = preload("res://scripts/tent_factory.gd")
const StorageFactory = preload("res://scripts/storage_factory.gd")
var map_layer: Node3D
var seen_caches: Dictionary={}
var frontier_view: Node3D
var defence_view: Node3D

func material(color: Color, unshaded: bool = false) -> StandardMaterial3D:
	var m = StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = 0.9
	if unshaded:
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return m

func box(parent: Node3D, size: Vector3, pos: Vector3, color: Color) -> MeshInstance3D:
	var instance = MeshInstance3D.new()
	var mesh = BoxMesh.new()
	mesh.size = size
	instance.mesh = mesh
	instance.material_override = material(color)
	instance.position = pos
	parent.add_child(instance)
	return instance

func cylinder(parent: Node3D, radius: float, height: float, pos: Vector3, color: Color, top: float = -1) -> MeshInstance3D:
	var instance = MeshInstance3D.new()
	var mesh = CylinderMesh.new()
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
	var instance = MeshInstance3D.new()
	var mesh = SphereMesh.new()
	mesh.radius = radius
	mesh.height = radius * 2.0
	mesh.radial_segments = 8
	mesh.rings = 4
	instance.mesh = mesh
	instance.material_override = material(color)
	instance.position = pos
	parent.add_child(instance)
	return instance

func _collider(parent: Node3D, size: Vector3, pos: Vector3, category: String, id: int, yaw: float=0) -> void:
	var body = StaticBody3D.new()
	body.set_meta("category", category)
	body.set_meta("entity_id", id)
	var shape = CollisionShape3D.new()
	var geometry = BoxShape3D.new()
	geometry.size = size
	shape.shape = geometry
	shape.position = pos
	shape.rotation.y = yaw
	body.add_child(shape)
	parent.add_child(body)

func build(model:WorldSnapshot) -> void:
	state = model
	for cache in state.caches:
		if cache.discovered: seen_caches[cache.id]=true
	var environment = WorldEnvironment.new()
	var settings = Environment.new()
	environment_settings = settings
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
	lighting.configure(settings,sunlight)
	map_layer = MapLayer.instantiate()
	add_child(map_layer)
	map_layer.get_node("Terrain").build(state)
	for r in state.resources:
		var node = _resource_visual(r)
		resource_nodes[r.id] = node
	for pile in state.ground_goods:
		_add_ground_goods(pile)
	for s in state.settlers:
		_add_person(s)
	buildings_root = Node3D.new()
	buildings_root.name = "Buildings"
	add_child(buildings_root)
	refresh_buildings()
	frontier_view=preload("res://scripts/frontier_view.gd").new()
	add_child(frontier_view)
	frontier_view.build(self)
	defence_view=preload("res://scripts/defence_view.gd").new(); defence_view.view=self; add_child(defence_view)
	var stockpile = Node3D.new()
	stockpile.position = Definitions.tile_center(state.depot)
	add_child(stockpile)
	box(stockpile, Vector3(1.8, 0.12, 1.8), Vector3(0, 0.06, 0), Color("ac946a"))
	for i in range(3):
		box(stockpile, Vector3(0.6, 0.5 + i * 0.15, 0.7), Vector3((i - 1) * 0.5, 0.3, 0), Color("b09263"))
	var depot_label = Label3D.new()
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

func _add_person(s) -> void:
	var node=Node3D.new()
	node.name="Settler_%d"%s.id
	node.position=s.position
	add_child(node)
	_settler_rig(node,Definitions.SETTLER_COLORS[posmod(s.id-1,5)])
	var carry_visual=Node3D.new()
	carry_visual.name="CarryVisual"
	carry_visual.position=Vector3(0,0.85,-0.48)
	node.add_child(carry_visual)
	_collider(node,Vector3(0.8,2,0.8),Vector3(0,1,0),"settler",s.id)
	people_nodes[s.id]=node

func _is_food(good: String) -> bool:
	return Definitions.GOODS.has(good) and "food" in DataSchema.array(Definitions.GOODS[good].get("tags"))

func _goods_visual(parent: Node3D, good: String, amount: int, scale_factor: float = 1.0) -> void:
	if good == "wood":
		for i in range(mini(3, amount)):
			var log = cylinder(parent, 0.09 * scale_factor, 0.62 * scale_factor, Vector3(0, i * 0.15, 0), Color("714a2d"))
			log.rotation.z = PI * 0.5
	elif _is_food(good):
		for i in range(5):
			var x = (i % 3 - 1) * 0.15 * scale_factor
			var y = (0.12 if i < 3 else 0.3) * scale_factor
			var z = (0.06 if i % 2 == 0 else -0.06) * scale_factor
			sphere(parent, 0.11 * scale_factor, Vector3(x, y, z), Color("b9473f"))
	elif good == "water":
		cylinder(parent, 0.27 * scale_factor, 0.45 * scale_factor, Vector3(0, 0.23 * scale_factor, 0), Color("765136"))
		cylinder(parent, 0.225 * scale_factor, 0.025 * scale_factor, Vector3(0, 0.465 * scale_factor, 0), Color("49c9d6"))
		var rim = TorusMesh.new()
		rim.inner_radius = 0.22 * scale_factor
		rim.outer_radius = 0.29 * scale_factor
		rim.rings = 8
		rim.ring_segments = 4
		var rim_instance = MeshInstance3D.new()
		rim_instance.mesh = rim
		rim_instance.material_override = material(Color("765136"))
		rim_instance.position.y = 0.48 * scale_factor
		parent.add_child(rim_instance)
	elif good == "hematite":
		# Distinct rust-red, angular ore rather than the fallback cargo box.
		for i in range(mini(amount,5)):
			var ore=box(parent,Vector3(0.36,0.30,0.29)*scale_factor,Vector3((i%3-1)*0.27,0.17+(i/3)*0.22,(i%2)*0.18)*scale_factor,Color("854337").lightened(i*0.045))
			ore.rotation=Vector3(0.15*i,0.7*i,0.2)
			box(ore,Vector3(0.19,0.035,0.14)*scale_factor,Vector3(0,0.15,0)*scale_factor,Color("454440"))
	elif good in ["coal", "clay"]:
		for i in range(mini(amount, 3)):
			sphere(parent, 0.14 * scale_factor, Vector3((i - 1) * 0.2, 0.15, 0) * scale_factor, Color("393936") if good == "coal" else Color("b99165"))
	elif good == "wild_game":
		box(parent, Vector3(0.55, 0.25, 0.3) * scale_factor, Vector3(0, 0.18, 0), Color("8c5140"))
	elif good in ["broken_weapons","weapons"]:
		for i in range(mini(amount,4)):
			var p:=Vector3((i-1.5)*0.2,0.12,0)*scale_factor
			box(parent,Vector3(0.08,0.07,0.8)*scale_factor,p,Color("ad9d79"))
			box(parent,Vector3(0.13,0.08,0.45)*scale_factor,p+Vector3(0,0,0.12)*scale_factor,Color("9f7660") if good=="broken_weapons" else Color("bac8c8"))
	elif good=="copper_plates":
		for i in range(mini(amount,4)): box(parent,Vector3(.75,.065,.52)*scale_factor,Vector3(0,.08+i*.085,0)*scale_factor,Color("b87b51"))
	elif good in ["steel","iron_parts","steel_parts"]:
		for i in range(mini(amount,3)): box(parent,Vector3(0.65,0.16,0.24)*scale_factor,Vector3(0,0.15+i*0.17,0)*scale_factor,Color("8fabae") if good!="iron_parts" else Color("8c9390"))
	elif good in ["broken_tools","basic_tools"]:
		if amount>3:
			box(parent,Vector3(0.9,0.4,0.7)*scale_factor,Vector3(0,0.2,0),Color("755035"))
		for i in range(mini(amount,3)):
			var anchor=Vector3((i-1)*0.25,0.45 if amount>3 else 0.12,0)*scale_factor
			box(parent,Vector3(0.07,0.07,0.5)*scale_factor,anchor,Color("765136"))
			box(parent,Vector3(0.24,0.12,0.12)*scale_factor,anchor+Vector3(0,0,0.2)*scale_factor,Color("87654e") if good=="broken_tools" else Color("9ca5a8"))
	elif good in ["bottles","bottled_water"]:
		cylinder(parent,0.16*scale_factor,0.4*scale_factor,Vector3(0,0.22,0)*scale_factor,Color("49a8b2") if good=="bottled_water" else Color("a1c0b6"))
		cylinder(parent,0.07*scale_factor,0.15*scale_factor,Vector3(0,0.49,0)*scale_factor,Color("a1c0b6"))
	else:
		box(parent,Vector3(0.4,0.2,0.3)*scale_factor,Vector3(0,0.1,0),Color("899d97"))

func _update_carried_goods(node: Node3D, s) -> void:
	var visual: Node3D = node.get_node("CarryVisual")
	var signature = "%s:%d" % [s.carried_good, s.carried_amount]
	if visual.get_meta("signature", "") == signature: return
	visual.set_meta("signature", signature)
	for child in visual.get_children():
		visual.remove_child(child)
		child.queue_free()
	visual.visible = s.carried_amount > 0 and s.cargo_capacity()>0
	if visual.visible: _goods_visual(visual, s.carried_good, s.carried_amount, 0.8)

func _add_ground_goods(pile: Dictionary) -> void:
	var node = Node3D.new()
	node.name = "GroundGoods%d" % pile.id
	node.set_meta("quantity",int(pile.quantity))
	node.position = Definitions.tile_center(pile.cell) + Vector3(0, 0.05, 0)
	node.position.y+=state.walking_surface_height(node.position)
	add_child(node)
	_goods_visual(node, pile.good, int(pile.quantity), 1.35)
	_collider(node,Vector3(1.4,0.9,1.4),Vector3(0,0.45,0),"ground_good",pile.id)
	var label = Label3D.new()
	label.text = "%s G%d × %d" % [Definitions.GOODS[pile.good].name,int(pile.get("grade",1)),int(pile.quantity)]
	label.position.y = 1.2
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.font_size = 24
	label.pixel_size = 0.022
	label.modulate = Color("fff0cc")
	node.add_child(label)
	ground_good_nodes[pile.id] = node

func _pivot(parent: Node3D, label: String, position: Vector3) -> Node3D:
	var pivot = Node3D.new()
	pivot.name = label
	pivot.position = position
	parent.add_child(pivot)
	return pivot

func _settler_rig(node: Node3D, color: Color) -> void:
	var skin = Color("c39978")
	box(node, Vector3(0.48, 0.16, 0.32), Vector3(0, 0.77, 0), color.darkened(0.2))
	var waist = _pivot(node, "Waist", Vector3(0, 0.79, 0))
	box(waist, Vector3(0.5, 0.6, 0.34), Vector3(0, 0.3, 0), color)
	var head = box(waist, Vector3(0.39, 0.4, 0.37), Vector3(0, 0.83, 0), skin)
	head.name = "Head"
	box(head, Vector3(0.41, 0.1, 0.39), Vector3(0, 0.17, 0), color.darkened(0.55))
	for side in [-1, 1]:
		box(head, Vector3(0.045, 0.045, 0.025), Vector3(side * 0.09, 0.025, -0.19), Color("343b34"))
		var label = "Left" if side == -1 else "Right"
		var arm = _pivot(waist, label + "Arm", Vector3(side * 0.36, 0.51, 0))
		box(arm, Vector3(0.17, 0.48, 0.2), Vector3(0, -0.24, 0), color)
		var hand = box(arm, Vector3(0.18, 0.16, 0.21), Vector3(0, -0.56, 0), skin)
		hand.name = "Hand"
		var leg = _pivot(node, label + "Leg", Vector3(side * 0.145, 0.76, 0))
		box(leg, Vector3(0.2, 0.63, 0.24), Vector3(0, -0.315, 0), color.darkened(0.3))
		var foot = box(leg, Vector3(0.23, 0.13, 0.37), Vector3(0, -0.695, -0.065), Color("424238"))
		foot.name = "Foot"

func update_lighting(speed: float) -> void:
	daylight=lighting.update(state.hour_of_day(),speed)
	_apply_look_response()

## The lighting look's responses that live on scene nodes rather than in the environment:
## terrain saturation and the night boost of emissive materials (hearths are scaled in update_people).
func _apply_look_response() -> void:
	var terrain=map_layer.get_node_or_null("Terrain") if map_layer!=null else null
	if terrain!=null:
		for label in ["Ground","MeadowTufts"]:
			var layer=terrain.get_node_or_null(label)
			if layer!=null and layer.material_override!=null: layer.material_override.set_shader_parameter("look_saturation",lighting.terrain_saturation)
	if is_equal_approx(applied_emissive_boost,lighting.emissive_boost): return
	applied_emissive_boost=lighting.emissive_boost
	for key in emissive_materials: emissive_materials[key][0].emission_energy_multiplier=emissive_materials[key][1]*applied_emissive_boost

func _collect_emissives(node:Node) -> void:
	if node is MeshInstance3D and node.mesh!=null:
		for i in range(node.mesh.get_surface_count()):
			var material=node.get_active_material(i)
			if material is BaseMaterial3D and material.emission_enabled and not emissive_materials.has(material.get_instance_id()):
				# Factory materials are shared and cached, so the authored strength is recorded once.
				emissive_materials[material.get_instance_id()]=[material,material.emission_energy_multiplier]
				applied_emissive_boost=-1.0
	for child in node.get_children(): _collect_emissives(child)

func _resource_visual(r: Dictionary) -> Node3D:
	var node = Node3D.new()
	node.position = Definitions.tile_center(r.cell)
	node.position.y=state.walking_surface_height(node.position)
	node.visible = int(r.quantity) > 0 and not r.get("exhausted",false)
	map_layer.get_node("Deposits").add_child(node)
	var color: Color = Definitions.RESOURCE_TYPES[r.good].color
	if r.good == "wood":
		var tree = TreeFactory.create(int(r.id))
		node.add_child(tree)
		# Picking follows actual branches/leaves, not an invisible box hiding neighbours.
		var body = StaticBody3D.new()
		body.set_meta("category","resource")
		body.set_meta("entity_id",r.id)
		var shape = CollisionShape3D.new()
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
			var pos = Vector3((i % 2 - 0.5) * 0.8, height * 0.5, (i / 2 - 0.5) * 0.8)
			box(node, Vector3(0.7, height, 0.7), pos, color.lightened(i * 0.04))
		_collider(node, Vector3(2, 1, 2), Vector3(0, 0.5, 0), "resource", r.id)
	if r.good != "wood":
		var label = Label3D.new()
		label.text = "RIVER FISHING" if r.get("site_type")=="river" else Definitions.RESOURCE_TYPES[r.good].name.to_upper()
		label.position = Vector3(0, 2, 0)
		label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		label.font_size = 30
		label.pixel_size = 0.025
		label.modulate = Color("f1e8d4")
		node.add_child(label)
	for body in node.find_children("*","StaticBody3D",true,false): body.collision_layer=1 if node.visible else 0
	node.set_meta("available",node.visible)
	return node

func _set_wheel_river(node: Node3D, visual: Node3D, b) -> void:
	var wheel=visual.find_child("DetailedPower_water_wheel",true,false)
	if wheel==null: return
	var flow:=Vector2(0,1)
	var terrain=map_layer.get_node_or_null("Terrain")
	if terrain!=null and terrain.river_details!=null: flow=terrain.river_details.direction_at(Vector2(node.position.x,node.position.z))
	# The river surface is a world plane at -0.12 m; the model sits at its bank's walking height.
	var surface_y:float=-0.12
	var simulated_water:=false
	if not state.water_frame.is_empty():
		var game=preload("res://scripts/water/game_water.gd")
		var tile:Vector2i=b.tile+preload("res://scripts/industrial_modules.gd").rotate(Vector2i(0,1),b.quarter_turns,Vector2i(3,3))-game.ORIGIN
		if Rect2i(Vector2i.ZERO,game.SIZE).has_point(tile):
			simulated_water=true
			var i:int=tile.y*game.SIZE.x+tile.x
			surface_y=state.water_frame.bed[i]+state.water_frame.depth[i]
			flow=Vector2(state.water_frame.flow_x[i],state.water_frame.flow_z[i])
	for id in ["WheelFroth","WheelSpray"]:
		var old_effect=wheel.part(id)
		if old_effect!=null: old_effect.visible=(id=="WheelSpray" or not simulated_water)
	wheel.set_river(surface_y-node.position.y,wheel.river_downstream(b.quarter_turns,flow))

func refresh_buildings() -> void:
	map_layer.get_node("Terrain").update_clearings(state)
	for child in buildings_root.get_children():
		buildings_root.remove_child(child)
		child.queue_free()
	building_nodes.clear()
	for b in state.buildings:
		var node = Node3D.new()
		node.position = b.world_position()
		node.position.y=state.walking_surface_height(node.position) if b.kind!="bridge" else 0.0
		var mine_site: Dictionary={}
		if b.kind in ["mine_control_g1","mine_control_g2","mine_control_g3","mine_control_g4"]:
			mine_site=preload("res://scripts/mine_control.gd").site(state.terrain_heights,b)
			node.position.y=mine_site.deck_y
		elif b.kind=="quarry_development_g1" and b.stats.has("excavation_minutes"):
			node.position.y=preload("res://scripts/quarry_excavation.gd").datum(state.terrain_heights,b)
		elif b.kind=="pit_development_g1":
			mine_site=preload("res://scripts/pit_development.gd").site(state.terrain_heights,b)
			node.position.y=mine_site.deck_y
		buildings_root.add_child(node)
		var visual = Node3D.new()
		visual.rotation.y = -b.quarter_turns * PI * 0.5
		node.add_child(visual)
		var size: Vector2i = Definitions.BUILDINGS[b.kind].size
		if b.stats.get("survey_layout") == 1: size = Vector2i(2,1)
		if b.kind=="furnace" and b.furnace_layout==1: size=Vector2i(3,3)
		if b.kind=="furnace" and b.furnace_layout==2: size=Vector2i(6,3)
		if b.kind == "quarry_wall_support_g1": size = preload("res://scripts/mine_support.gd").size(int(b.stats.wall_angle))
		var width: float = size.x * 2.0 - 0.3
		var depth: float = size.y * 2.0 - 0.3
		var color: Color = Definitions.BUILDINGS[b.kind].color
		node.set_meta("construction",b.under_construction)
		if b.under_construction:
			preload("res://scripts/construction_view.gd").build(self,visual,width,depth)
		else:
			if not TentFactory.MODELS.has(b.kind) and b.kind not in ["storage", "latrine", "workshop", "advanced_workshop", "oven", "kiln", "digsite", "mine_control_g1", "mine_control_g2", "mine_control_g3", "mine_control_g4", "pump", "campfire", "boiler"] and b.kind not in preload("res://scripts/retort_factory.gd").SUPPORTED and b.kind not in preload("res://scripts/steel_factory.gd").SUPPORTED and b.kind not in preload("res://scripts/power_factory.gd").SUPPORTED and preload("res://scripts/module_routes.gd").factory(b.kind).is_empty():
				box(visual, Vector3(width, 0.18, depth), Vector3(0, 0.09, 0), color.darkened(0.25))
			if b.kind not in ["workshop","advanced_workshop","furnace","coking_furnace"] and (Definitions.BUILDING_TYPES[b.kind].get("module",false) or not preload("res://scripts/module_routes.gd").factory(b.kind).is_empty()): IndustrialView.build(self,visual,b,mine_site.get("slope",false))
			if not b.hydro_connections.is_empty() and b.hydro_connection_error.is_empty() and b.kind not in ["hydro_turbine","kaplan_turbine"]:
				visual.add_child(preload("res://scripts/hydro_connection_visual.gd").create(b.kind,b.hydro_connections))
			if b.kind in ["hydro_turbine","kaplan_turbine"] and not b.hydro_connections.is_empty():
				visual.add_child(preload("res://scripts/hydro_connection_visual.gd").direct_dam(b.hydro_connections))
			if b.kind=="water_wheel": _set_wheel_river(node,visual,b)
			preload("res://scripts/defence_view.gd").build(self,visual,b,width,depth)
			match b.kind:
				"coking_furnace":
					visual.add_child(preload("res://scripts/power_factory.gd").create(b.kind))
				"bridge":
					for i in range(24):
						box(visual, Vector3(0.43, 0.12, depth), Vector3(-width / 2 + (i + 0.5) * width / 24, 0.2, 0), color.lightened(0.06 if i % 2 == 0 else 0))
					for z in [-depth * 0.46, depth * 0.46]:
						box(visual, Vector3(width, 0.12, 0.12), Vector3(0, 1.05, z), color.darkened(0.15))
						for x in [-width * 0.46, 0, width * 0.46]:
							box(visual, Vector3(0.15, 1.6, 0.15), Vector3(x, 0.35, z), color.darkened(0.2))
				"oven":
					visual.add_child(preload("res://scripts/oven_factory.gd").create())
				"campfire":
					var campfire=preload("res://scripts/campfire_model.gd").new(b.id)
					campfire.set_burning(state.usable_building(b))
					visual.add_child(campfire)
					node.set_meta("campfire_model",campfire)
				"tent", "housing_g2", "housing_g3", "housing_g4", "housing_g5", "dense_housing_g1", "dense_housing_g2", "dense_housing_g3":
					visual.add_child(TentFactory.create(b.kind))
				"kiln":
					visual.add_child(preload("res://scripts/kiln_factory.gd").create())
				"furnace":
					visual.add_child(preload("res://scripts/steel_factory.gd").create("furnace",b.furnace_layout==1,b.furnace_layout))
				"workshop", "advanced_workshop":
					visual.add_child(preload("res://scripts/workshop_factory.gd").create(b.kind))
				"mine_control_g1","mine_control_g2","mine_control_g3","mine_control_g4":
					visual.add_child(preload("res://scripts/mine_control.gd").create(state.terrain_heights,b,mine_site))
				"digsite":
					visual.add_child(preload("res://scripts/digsite_factory.gd").create())
				"crucible":
					cylinder(visual,0.7,0.6,Vector3(0,0.4,0),color,0.9)
					cylinder(visual,0.75,0.05,Vector3(0,0.73,0),Color("d28c48"))
				"pump":
					visual.add_child(preload("res://scripts/pump_factory.gd").create())
				"boiler":
					visual.add_child(preload("res://scripts/boiler_factory.gd").create())
				"storage":
					visual.add_child(StorageFactory.create())
		var footprint = b.footprint()
		var hit_height: float = 0.3 if b.kind == "bridge" else 39.0 if b.kind=="dense_housing_g3" else 19.0 if b.kind=="dense_housing_g2" else 11.45 if b.kind=="dense_housing_g1" else 8.5 if b.kind=="housing_g5" else 8.0 if b.kind=="housing_g4" else 7.4 if b.kind=="housing_g3" else 4.3 if b.kind in ["tent","housing_g2"] else 9.0 if b.kind=="furnace" and b.furnace_layout!=1 else 8.0 if b.kind in ["exhaust_tower","furnace"] else 12.0 if b.kind == "exhaust_chimneys" else 4.0
		if b.kind in ["water_wheel","coking_furnace"]: hit_height=5.3
		if b.kind=="mine_control_g2": hit_height=8.05
		if b.kind=="mine_control_g3": hit_height=16.61
		if b.kind=="mine_control_g4": hit_height=17.47
		if b.kind=="retort": hit_height=5.0
		if b.kind=="brick_retort": hit_height=6.0
		if b.kind=="alloy_retort": hit_height=7.5
		if b.kind=="burner_g1": hit_height=4.5
		if b.kind in ["burner_g2","burner_g4"]: hit_height=3.6
		if b.kind=="burner_g3": hit_height=3.9
		if b.kind=="process_chamber_g2": hit_height=7.0
		if b.kind in ["process_chamber_g3","process_chamber_g4"]: hit_height=7.5
		if b.kind=="injection_lance": hit_height=3.4
		if b.kind=="electric_injection_lance": hit_height=4.5
		var routed_height:float=preload("res://scripts/module_routes.gd").hit_height(b.kind)
		if routed_height>0.0: hit_height=routed_height
		if b.stats.get("survey_layout") == 1: hit_height = 2.0
		if b.kind == "quarry_wall_support_g1": hit_height = preload("res://scripts/mine_support.gd").height(int(b.stats.wall_tiers),int(b.stats.wall_angle))
		if not b.under_construction and b.kind in ["tunnel_support_g1","quarry_wall_support_g1"]:
			preload("res://scripts/mine_support.gd").add_colliders(self,node,b,hit_height)
		else:
			_collider(node, Vector3(footprint.x * 2, hit_height, footprint.y * 2), Vector3(0, hit_height * 0.5, 0), "building", b.id)
		var markers=Node3D.new()
		markers.name="AccessMarkers"
		markers.visible=b.id==selected_access_building
		node.add_child(markers)
		if state.Industry.is_connectable(b): IndustrialView.port_markers(self,markers,b,node.position)
		for tile in b.entry_tiles():
			box(markers,Vector3(1.8,0.035,1.8),Definitions.tile_center(tile)-node.position+Vector3(0,state.walking_surface_height(Definitions.tile_center(tile))+0.035,0),Color("a49b7e")).cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for tile in b.work_tiles():
			box(markers,Vector3(1.1,0.035,1.1),Definitions.tile_center(tile)-node.position+Vector3(0,state.walking_surface_height(Definitions.tile_center(tile))+0.04,0),Color("698c85")).cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if b.kind in ["kiln","furnace","oven"]:
			var glow=OmniLight3D.new()
			glow.name="HearthLight"
			glow.position=Vector3(0,1.35 if b.kind=="oven" else 0.85,1.45 if b.kind=="oven" else 2.15)
			if b.kind=="kiln": glow.position=Vector3(0,.58,2.15)
			if b.kind=="furnace": glow.position=Vector3(0 if b.furnace_layout==1 else 2,.58,1.85)
			if b.kind=="furnace" and b.furnace_layout==3: glow.position=Vector3(.95,.58,2.85)
			glow.light_color=Color("ffac65")
			glow.light_energy=0
			glow.omni_range=3.5
			glow.shadow_enabled=false
			visual.add_child(glow)
			node.set_meta("hearth",glow)
		if b.kind=="quarry_development_g1" and not b.under_construction:
			var quarry: Node3D=visual.find_child("DetailedPower_quarry_development_g1",true,false)
			if quarry!=null:
				preload("res://scripts/quarry_excavation.gd").update_model(quarry,b,map_layer.get_node("Terrain"),state.terrain_heights)
				preload("res://scripts/quarry_lift.gd").face_pose(quarry,b)
		building_nodes[b.id] = node
		if b.worker_capacity()>0:
			var label=Label3D.new()
			label.name="StaffLabel"
			label.position.y=4.6
			label.billboard=BaseMaterial3D.BILLBOARD_ENABLED
			label.font_size=28
			label.pixel_size=0.012
			node.add_child(label)
		if b.under_construction or not Definitions.BUILDING_TYPES[b.kind].allowed_recipes.is_empty():
			var meter=preload("res://scripts/recipe_progress_view.gd").new()
			meter.name="RecipeProgressBar"
			meter.position.y=4.1
			node.add_child(meter)
	_collect_emissives(buildings_root)

func update_people() -> void:
	map_layer.get_node("Terrain").sync_water(state)
	if not state.water_frame.is_empty():
		for b in state.buildings:
			if b.kind=="water_wheel" and building_nodes.has(b.id): _set_wheel_river(building_nodes[b.id],building_nodes[b.id],b)
	for b in state.buildings:
		if building_nodes.has(b.id) and building_nodes[b.id].get_meta("construction",false)!=b.under_construction:
			refresh_buildings(); break
	for b in state.buildings:
		if b.kind not in ["quarry_development_g1","block_handling_g1","haulage_loadout_g1","block_processing_station_g1","concentrate_beneficiation_g1","ore_sorter_g3"] or b.under_construction or not building_nodes.has(b.id): continue
		var model: Node3D = building_nodes[b.id].find_child("DetailedPower_"+b.kind,true,false)
		if model != null:
			if b.kind == "quarry_development_g1":
				preload("res://scripts/quarry_excavation.gd").update_model(model,b,map_layer.get_node("Terrain"),state.terrain_heights)
				preload("res://scripts/quarry_lift.gd").face_pose(model,b)
			elif b.kind=="concentrate_beneficiation_g1": preload("res://scripts/iron_jig_view.gd").pose(model,b)
			elif b.kind=="ore_sorter_g3": preload("res://scripts/optical_sorter.gd").pose(model,b)
			elif b.kind=="block_processing_station_g1": preload("res://scripts/quarry_processing.gd").pose(model,b)
			elif b.kind=="haulage_loadout_g1": preload("res://scripts/quarry_collection.gd").yard_pose(model,b)
			else: preload("res://scripts/quarry_lift.gd").pose(model,b)
	for id in people_nodes.keys():
		if not state.settlers.any(func(s): return s.id==id):
			remove_child(people_nodes[id]); people_nodes[id].queue_free(); people_nodes.erase(id)
	if frontier_view!=null: frontier_view.update_live()
	for cache in state.caches:
		if not cache.discovered or seen_caches.has(cache.id): continue
		seen_caches[cache.id]=true
		var flash=OmniLight3D.new()
		flash.position=Definitions.tile_center(DataSchema.vector2i_value(cache.location))+Vector3.UP*3
		flash.light_color=Color("fff2af")
		flash.omni_range=18
		flash.light_energy=12
		add_child(flash)
		var beam=cylinder(flash,0.45,12,Vector3.UP*3,Color("fff2af"))
		beam.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		beam.material_override=material(Color("fff2af"),true)
		var tween=create_tween().set_parallel(true)
		tween.tween_property(flash,"light_energy",0.0,2.5)
		tween.tween_property(beam,"scale",Vector3(0.01,1,0.01),2.5)
		tween.chain().tween_callback(flash.queue_free)
	for s in state.settlers:
		if not people_nodes.has(s.id): _add_person(s)
		var node: Node3D = people_nodes[s.id]
		node.visible=s.inside_building<0 and not s.combat.in_latrine
		for child in node.get_children():
			if child is StaticBody3D: child.collision_layer=1 if node.visible else 0
		if not node.visible: continue
		node.position = s.position + Vector3.UP * (state.walking_surface_height(s.position)+(0.65 if s.driving else 0.0))
		var job_site = state.get_building(s.workplace_id)
		if job_site != null and job_site.kind == "block_handling_g1" and not job_site.under_construction and s.job == "Work" and s.path.is_empty() and s.need_task.is_empty() and not s.eating and not s.combat.engaged and not s.driving:
			if building_nodes.has(job_site.id) and s.work_tile in job_site.work_tiles() and s.position.distance_to(Definitions.tile_center(s.work_tile)) < 1.2:
				var station: Node3D = building_nodes[job_site.id].find_child("WinchStation",true,false)
				if station != null:
					node.global_position = station.global_position
					var facing := station.global_basis.x.normalized()
					node.rotation.y = atan2(-facing.x,-facing.z)
					_update_carried_goods(node,s)
					_animate_settler(node,s)
					continue
		_update_carried_goods(node, s)
		if not s.path.is_empty() and not s.eating:
			var direction: Vector3 = s.path[0] - s.position
			if direction.length_squared() > 0.001:
				node.rotation.y = atan2(-direction.x, -direction.z)
		elif s.working:
			var target = s.position
			var workplace = state.get_building(s.workplace_id)
			if workplace != null: target = workplace.world_position()
			elif s.resource_id >= 0 and s.resource_id < state.resources.size(): target = Definitions.tile_center(state.resources[s.resource_id].cell)
			var direction = target - s.position
			if direction.length_squared() > 0.001: node.rotation.y = atan2(-direction.x, -direction.z)
		_animate_settler(node, s)
	if defence_view!=null: defence_view.update_live()
	for r in state.resources:
		var deposit_node: Node3D=resource_nodes[r.id]
		var available: bool=int(r.quantity)>0 and not r.get("exhausted",false)
		if deposit_node.get_meta("available",false)==available: continue
		deposit_node.set_meta("available",available)
		deposit_node.visible = available
		for body in deposit_node.find_children("*","StaticBody3D",true,false):
			body.collision_layer=1 if deposit_node.visible else 0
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
		if building_nodes.has(b.id):
			building_nodes[b.id].visible=b.hp>0
			for body in building_nodes[b.id].get_children():
				if body is StaticBody3D: body.collision_layer=1 if b.hp>0 else 0
		if building_nodes.has(b.id):
			var pose=building_nodes[b.id].find_child("ModulePose",true,false)
			if pose!=null:
				var phase_state:=str(b.stats.get("phase_state","idle"))
				if b.under_construction: phase_state="construction"
				elif b.mode!="production" or not state.usable_building(b): phase_state="disabled"
				var cycles:=DataSchema.number(b.stats.get("power_phase"))/TAU if str(pose.spec.animation.driver)=="power_phase" else float(b.batches)+state.recipe_progress(b)
				pose.sync(fposmod(cycles,1.0),phase_state,cycles)
		if b.kind == "shaft_development_g1" and building_nodes.has(b.id):
			var shaft = building_nodes[b.id].find_child("DetailedPower_shaft_development_g1",true,false)
			if shaft != null:
				var cart = preload("res://scripts/mine_cart.gd")
				var driver_id := int(b.stats.get("hoist_driver_id",b.id))
				var driver = state.get_building(driver_id)
				var powered: bool = driver != null and driver.kind=="shaft_depth_works_g1" and int(driver.stats.get("served_shaft_id",-1))==b.id
				cart.pose(shaft,clampi(int(b.stats.get("cart_step",0)),0,7),cart.contents(b.inventory_buffers)>0,powered)
		if b.kind == "shaft_depth_works_g1" and building_nodes.has(b.id):
			var works = building_nodes[b.id].find_child("DetailedPower_shaft_depth_works_g1",true,false)
			if works != null:
				var served = state.get_building(int(b.stats.get("served_shaft_id",-1)))
				var coupled: bool = served != null and int(served.stats.get("hoist_driver_id",-1))==b.id
				var step := clampi(int(served.stats.get("cart_step",0)),0,7) if coupled else 0
				preload("res://scripts/mine_cart.gd").powered_pose(works,step,coupled)
		if b.kind in preload("res://scripts/power_network.gd").KINDS and building_nodes.has(b.id):
			var powered=building_nodes[b.id].find_child("DetailedPower_"+b.kind,true,false)
			if powered!=null: powered.sync_power(DataSchema.number(b.stats.get("power_phase")),b.stats.get("power_running")==true)
		if b.kind=="cooling" and building_nodes.has(b.id):
			var cooler=building_nodes[b.id].find_child("DetailedSteel_cooling",true,false)
			if cooler!=null and cooler.has_method("sync_cooling"):
				var batch:Dictionary=DataSchema.dictionary(b.stats.get("industrial_batch"))
				var recipe:Dictionary=Definitions.recipe_for(b.kind,str(batch.get("recipe",b.current_recipe)))
				var water_plan:Dictionary=preload("res://scripts/graded_inventory.gd").plan(DataSchema.dictionary(batch.get("inputs")),preload("res://scripts/industrial_modules.gd").cooling_water_entries(recipe))
				cooler.sync_cooling(state.recipe_progress(b),b.batches,b.mode=="production" and b.status=="Cooling steel",not batch.is_empty(),water_plan.ok,state.usable_building(b))
		if b.kind=="casting_mould" and building_nodes.has(b.id):
			var casting=building_nodes[b.id].find_child("DetailedSteel_casting_mould",true,false)
			if casting!=null and casting.has_method("sync_cycle"):
				var buffered:float=preload("res://scripts/graded_inventory.gd").quantity(b.inventory_buffers,"hot_cast_steel")
				var batch:Dictionary=DataSchema.dictionary(b.stats.get("industrial_batch"))
				var links:Dictionary=preload("res://scripts/industrial_modules.gd").port_matches(state,b)
				var receiver=state.get_building(int(links.get("casting",{}).get("building",-1)))
				var connected:bool=receiver!=null and receiver.kind=="cooling" and state.usable_building(receiver)
				casting.sync_cycle(state.recipe_progress(b),b.batches,b.mode=="production" and b.status=="Casting",not batch.is_empty(),buffered,state.usable_building(b),connected)
		if b.kind=="process_chamber" and building_nodes.has(b.id):
			var chamber=building_nodes[b.id].find_child("DetailedSteel_process_chamber",true,false)
			if chamber!=null and chamber.has_method("sync_state"):
				var molten:bool=preload("res://scripts/graded_inventory.gd").quantity(b.inventory_buffers,"molten_steel")>0
				chamber.sync_state(state.usable_building(b),b.mode=="production" and b.status.begins_with("Processing"),molten)
		if b.kind=="carbon_feeder" and building_nodes.has(b.id):
			var carbon=building_nodes[b.id].find_child("DetailedSteel_carbon_feeder",true,false)
			if carbon!=null and carbon.has_method("sync_work"):
				var recipe:=Definitions.recipe_for(b.kind,b.current_recipe)
				carbon.sync_work(state.recipe_progress(b)*recipe.duration,b.batches,recipe.duration,int(DataSchema.number(b.stats.get("workers_present"))),state.usable_building(b) and b.mode=="production" and b.status.begins_with("Producing"))
		if b.kind=="rudimentary_ventilation" and building_nodes.has(b.id):
			var crank=building_nodes[b.id].find_child("VentilationCrank",true,false)
			if crank!=null and DataSchema.number(b.stats.get("airflow"))>0: crank.rotation.x=fposmod(state.elapsed*0.03,TAU)
			var engine=building_nodes[b.id].find_child("MountedEngine",true,false)
			if engine!=null: engine.visible=DataSchema.number(b.inventory_buffers.get("car_engine"))>=1
			var ventilation=building_nodes[b.id].find_child("DetailedSteel_rudimentary_ventilation",true,false)
			if ventilation!=null and ventilation.has_method("sync_drive") and crank!=null:
				ventilation.sync_drive(crank.rotation.x)
		if building_nodes.has(b.id) and building_nodes[b.id].has_meta("hearth"):
			var hearth:OmniLight3D=building_nodes[b.id].get_meta("hearth")
			hearth.light_energy=0.85*lighting.hearth_boost if state.usable_building(b) and b.status.begins_with("Producing") else 0.0
			hearth.omni_range=3.5*lighting.hearth_range
		if building_nodes.has(b.id) and building_nodes[b.id].has_node("RecipeProgressBar"):
			building_nodes[b.id].get_node("RecipeProgressBar").update_progress(state.recipe_progress(b),get_viewport().get_camera_3d())
		if building_nodes.has(b.id) and building_nodes[b.id].has_node("StaffLabel"):
			var staff=state.staff_counts(b)
			building_nodes[b.id].get_node("StaffLabel").text=("%d builders (%d working) · %.0f%%"%[staff.x,staff.y,state.recipe_progress(b)*100]) if b.under_construction else "%d assigned (%d working)"%[staff.x,staff.y]
		# A campfire still under construction has no model yet; get_meta() logs an error for a missing key even with a null default.
		if b.kind == "campfire" and building_nodes.has(b.id) and building_nodes[b.id].has_meta("campfire_model"):
			building_nodes[b.id].get_meta("campfire_model").set_burning(state.usable_building(b))

func _animate_settler(node: Node3D, s) -> void:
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
		var swing = sin(s.animation_distance * TAU / 0.8) * 0.55
		left_leg.rotation.x = swing
		right_arm.rotation.x = swing
		right_leg.rotation.x = -swing
		left_arm.rotation.x = -swing
	elif s.working:
		var reach = sin(s.work_animation_time * TAU * 1.5) * 0.22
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

func _survey_boundary(parent: Node3D, kind: String) -> void:
	var radius := preload("res://scripts/mine_survey.gd").radius_m(kind)
	var mesh := ImmediateMesh.new()
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.albedo_color = Color("f0c372")
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP, material)
	for i in range(257):
		var angle := TAU * i / 256.0
		var radial := Vector3(cos(angle), 0, sin(angle))
		for edge in [radius - 0.16, radius + 0.16]:
			var vertex: Vector3 = radial * edge
			vertex.y = state.walking_surface_height(parent.position + vertex) + 0.14 - parent.position.y
			mesh.surface_add_vertex(vertex)
	mesh.surface_end()
	var ring := MeshInstance3D.new()
	ring.name = "SurveyBoundary"
	ring.mesh = mesh
	ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(ring)

func select_at(pos: Vector3, size: Vector2, kind: String = "") -> void:
	selection.visible = true
	selection.position = pos
	selection.position.y=state.walking_surface_height(pos)
	outline(selection, size, Color("f4d99a"))
	if preload("res://scripts/mine_survey.gd").can_survey(kind): _survey_boundary(selection, kind)

func show_access_markers(building_id:int=-1) -> void:
	selected_access_building=building_id
	for id in building_nodes:
		building_nodes[id].get_node("AccessMarkers").visible=id==building_id

func show_preview(kind: String, tile: Vector2i, rotation: int, valid: bool, wall_tiers: int=1, wall_angle: int=0) -> void:
	var b = BuildingData.new()
	if kind == "quarry_wall_support_g1":
		b.stats.wall_tiers = wall_tiers
		b.stats.wall_angle = wall_angle
	b.kind = kind
	b.tile = tile
	b.quarter_turns = rotation
	preview.visible = true
	preview.position = b.world_position()
	preview.position.y=state.walking_surface_height(preview.position) if kind!="bridge" else 0.0
	if kind in ["mine_control_g1","mine_control_g2","mine_control_g3","mine_control_g4"]:
		preview.position.y=preload("res://scripts/mine_control.gd").site(state.terrain_heights,b).deck_y
	elif kind=="quarry_development_g1":
		preview.position.y=preload("res://scripts/quarry_excavation.gd").datum(state.terrain_heights,b)
	elif kind=="pit_development_g1":
		preview.position.y=preload("res://scripts/pit_development.gd").site(state.terrain_heights,b).deck_y
	var color = Color("a2d2ac") if valid else Color("e88f7d")
	outline(preview, Vector2(b.footprint()) * 2, color)
	if kind in ["quarry_wall_support_g1","tunnel_support_g1"]:
		var model := preload("res://scripts/power_factory.gd").create(kind,false,wall_tiers,wall_angle)
		model.rotation.y = -rotation * PI / 2
		preview.add_child(model)
	if preload("res://scripts/mine_survey.gd").can_survey(kind): _survey_boundary(preview, kind)
	var floor_mesh = box(preview, Vector3(b.footprint().x * 2, 0.05, b.footprint().y * 2), Vector3(0, 0.02, 0), color.darkened(0.15))
	floor_mesh.transparency = 0.45
	if state.Industry.is_connectable(b): IndustrialView.port_markers(self,preview,b,preview.position,valid)
	for entry in b.entry_tiles():
		var marker=box(preview,Vector3(1.8,0.035,1.8),Definitions.tile_center(entry)-preview.position+Vector3(0,state.walking_surface_height(Definitions.tile_center(entry))+0.035,0),color)
		marker.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for stand in b.work_tiles():
		var marker=box(preview,Vector3(1.1,0.035,1.1),Definitions.tile_center(stand)-preview.position+Vector3(0,state.walking_surface_height(Definitions.tile_center(stand))+0.04,0),Color("6daab8") if valid else color)
		marker.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func show_path(s) -> void:
	if s == null or s.path.is_empty():
		path_display.mesh = null
		return
	var mesh = ImmediateMesh.new()
	mesh.surface_begin(Mesh.PRIMITIVE_LINES)
	var previous: Vector3 = s.position + Vector3(0, state.walking_surface_height(s.position)+0.15, 0)
	for point in s.path:
		mesh.surface_add_vertex(previous)
		mesh.surface_add_vertex(point + Vector3(0, state.walking_surface_height(point)+0.15, 0))
		previous = point + Vector3(0, state.walking_surface_height(point)+0.15, 0)
	mesh.surface_end()
	path_display.mesh = mesh
