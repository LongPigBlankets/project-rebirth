class_name WorldView
extends Node3D
## A replaceable visual representation of WorldState.

const Shapes:=preload("res://scripts/plant_shapes.gd")
var belt_parts:={} # Which part of a run each joined conveyor draws.
var state:WorldSnapshot
var people_nodes: Dictionary = {}
var building_nodes: Dictionary = {}
var operations := preload("res://scripts/operation_view.gd").new()
var resource_nodes: Dictionary = {}
var ground_good_nodes: Dictionary = {}
var selection: Node3D
var plated_building:=-1
## What is selected, in the mint of the plates around it.
const CHOSEN:=Color("a9cdb8")
var preview: Node3D
var path_display: MeshInstance3D
var buildings_root: Node3D
var sunlight: DirectionalLight3D
var applied_traffic_revision:int=-1
var environment_settings: Environment
var daylight: float = 1.0
var emissive_materials: Dictionary = {} # material instance id -> [material, authored emission strength]
var applied_emissive_boost: float = -1.0
var lighting=preload("res://scripts/lighting_controller.gd").new()
const WaterLook=preload("res://scripts/water_look.gd")
const Loose=preload("res://scripts/loose_store.gd")
const Pallets=preload("res://scripts/pallet_store.gd")
const Mixed=preload("res://scripts/mixed_store.gd")
const Coolant=preload("res://scripts/coolant.gd")
var water_lighting_revision:int=-1
var selected_access_building:int=-1
const MapLayer = preload("res://scenes/map_layer.tscn")
const CargoVisual = preload("res://scripts/cargo_visual.gd")
const TreeFactory = preload("res://scripts/tree_factory.gd")
const CanopyMap = preload("res://scripts/canopy_map.gd")
const CloudShade = preload("res://scripts/cloud_shade.gd")
const RainView = preload("res://scripts/rain_view.gd")
## Falling rain in front of the camera (rain_view.gd).
var rain_view: Node3D
## How much sky the tree crowns leave open over the ground (canopy_map.gd).
var canopy: CanopyMap
const BridgeView = preload("res://scripts/bridge_view.gd")
const BridgeLayout = preload("res://scripts/bridge_layout.gd")
const GardenView = preload("res://scripts/garden_view.gd")
const IndustrialView = preload("res://scripts/industrial_view.gd")
const TentFactory = preload("res://scripts/tent_factory.gd")
const StorageFactory = preload("res://scripts/storage_factory.gd")
var map_layer: Node3D
var seen_caches: Dictionary={}
var frontier_view: Node3D
const RestorationView=preload("res://scripts/restoration_view.gd")
var yard_views:Array[Node3D]=[]
var defence_view: Node3D
## The halls (enclosure_view.gd), rebuilt when one is built or taken down.
var enclosure_view: Node3D
var applied_enclosure_revision:=-1
## Whether trees are drawn (the view menu, main.gd). Hidden, a tree takes its shade and its
## picking with it; felling and regrowth still follow the simulation underneath.
var trees_shown:=true
const Enclosures = preload("res://scripts/enclosures.gd")

# Meshes with standard materials take the clouds' shadows from an overlay pass
# (cloud_shade.gd), given as they enter the world, once their materials are set.
func _enter_tree() -> void:
	if not get_tree().node_added.is_connected(_node_added): get_tree().node_added.connect(_node_added)

func _exit_tree() -> void:
	if get_tree().node_added.is_connected(_node_added): get_tree().node_added.disconnect(_node_added)

func _node_added(node: Node) -> void:
	if node is MeshInstance3D and is_ancestor_of(node): CloudShade.cover_mesh.call_deferred(node)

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

func _collider(parent: Node3D, size: Vector3, pos: Vector3, category: String, id: int) -> StaticBody3D:
	var body = StaticBody3D.new()
	body.set_meta("category", category)
	body.set_meta("entity_id", id)
	var shape = CollisionShape3D.new()
	var geometry = BoxShape3D.new()
	geometry.size = size
	shape.shape = geometry
	shape.position = pos
	body.add_child(shape)
	parent.add_child(body)
	return body

func build(model:WorldSnapshot) -> void:
	add_child(operations)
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
	lighting.weather_seed=state.weather_seed()
	lighting.configure(settings,sunlight)
	rain_view = RainView.new()
	rain_view.name = "Rain"
	add_child(rain_view)
	map_layer = MapLayer.instantiate()
	add_child(map_layer)
	map_layer.get_node("Terrain").build(state)
	for r in state.resources:
		var node = _resource_visual(r)
		resource_nodes[r.id] = node
	canopy = CanopyMap.new()
	for r in state.resources:
		if r.good == "wood": canopy.set_crown(r.id, CanopyMap.crown_of(resource_nodes[r.id].get_child(0)), resource_nodes[r.id].visible)
	canopy.refresh()
	map_layer.get_node("Terrain").set_canopy(canopy.texture)
	for pile in state.ground_goods:
		_add_ground_goods(pile)
	for s in state.poses:
		_add_person(s)
	buildings_root = Node3D.new()
	buildings_root.name = "Buildings"
	add_child(buildings_root)
	enclosure_view = preload("res://scripts/enclosure_view.gd").new()
	add_child(enclosure_view)
	refresh_buildings()
	frontier_view=preload("res://scripts/frontier_view.gd").new()
	add_child(frontier_view)
	frontier_view.build(self)
	for key in state.Restoration.SITES:
		if state.Restoration.modules(state,key).is_empty(): continue
		var yard:=RestorationView.new()
		add_child(yard)
		yard.build(self,key)
		yard_views.append(yard)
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

func _goods_visual(parent: Node3D, good: String, amount: int, scale_factor: float = 1.0, grade: int = 1) -> void:
	if CargoVisual.supports(good) or good in CargoVisual.STANDALONE:
		CargoVisual.pile(parent,good,amount,grade)
	else:
		box(parent,Vector3(0.4,0.2,0.3)*scale_factor,Vector3(0,0.1,0),Color("899d97"))

func _update_carried_goods(node: Node3D, s) -> void:
	var visual: Node3D = node.get_node("CarryVisual")
	var amount: int = s.carried_amount if s.cargo_capacity()>0 and not s.pushing else 0
	var signature = "%s:%d:%d" % [s.carried_good, s.carried_grade, amount]
	if visual.get_meta("signature", "") == signature: return
	visual.set_meta("signature", signature)
	for child in visual.get_children():
		visual.remove_child(child)
		child.queue_free()
	visual.visible = amount > 0
	if not visual.visible: return
	visual.position.y = 1.18 if s.carried_good in CargoVisual.MODELS else 0.85
	if CargoVisual.supports(s.carried_good):
		var item := CargoVisual.create(s.carried_good,s.carried_grade)
		if s.carried_good in CargoVisual.MODELS: item.rotation.y = PI
		if s.carried_good == "scrap": item.rotation.y -= PI/4
		if s.carried_good == "printed_circuit_board":
			CargoVisual.Electrical.stack_boards(item.get_child(0),amount)
		visual.add_child(item)
	else:
		_goods_visual(visual, s.carried_good, amount, 0.8)

func _add_ground_goods(pile: Dictionary) -> void:
	var node = Node3D.new()
	node.name = "GroundGoods%d" % pile.id
	node.set_meta("quantity",int(pile.quantity))
	node.position = Definitions.tile_center(pile.cell) + Vector3(0, 0.05, 0)
	node.position.y+=state.walking_surface_height(node.position)
	add_child(node)
	_goods_visual(node, pile.good, int(pile.quantity), 1.35, int(pile.get("grade",1)))
	var grade:=int(pile.get("grade",1))
	var crane: bool = pile.good=="construction_equipment" and grade==3
	if crane:
		_collider(node,Vector3(6,1.2,6),Vector3(0,.6,0),"ground_good",pile.id)
		_collider(node,Vector3(2.8,43,2.8),Vector3(0,22.7,0),"ground_good",pile.id)
	else:
		_collider(node,Vector3(1.4,0.9,1.4),Vector3(0,0.45,0),"ground_good",pile.id)
	var label = Label3D.new()
	var title:String = Definitions.grade_name("diesel",1) if pile.good=="diesel" and grade==1 else Definitions.GOODS[pile.good].name
	label.text = "%s %s × %d" % [title,preload("res://scripts/oxide.gd").roman(grade),int(pile.quantity)]
	label.position = Vector3(0,2.4,2.6) if crane else Vector3(0,1.2,0)
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.font_size = 24
	label.pixel_size = 0.022
	if CargoVisual.supports(pile.good):
		label.text="%s\n%s × %d"%[title,preload("res://scripts/oxide.gd").roman(grade),int(pile.quantity)]
		label.pixel_size=0.008
		label.position.y=0.42
		if pile.good in CargoVisual.BOXED and pile.good not in CargoVisual.MODELS and pile.quantity>2*CargoVisual.Textiles.PACK.get(pile.good,CargoVisual.PILE_UNITS):
			label.position.y *= 2
		label.offset.y=72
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

func update_lighting(speed: float,water_time:float=-1.) -> void:
	lighting.game_hours=state.elapsed/Definitions.SECONDS_PER_HOUR
	daylight=lighting.update(state.hour_of_day(),speed)
	CloudShade.set_enabled(lighting.cloud_layer.w>0.0 or lighting.wetness>0.0)
	rain_view.amount=lighting.rain_shown()
	rain_view.light=daylight
	_apply_look_response()
	var terrain=map_layer.get_node_or_null("Terrain") if map_layer!=null else null
	if terrain!=null and terrain.horizon!=null:
		if water_time<0.: water_time=state.elapsed
		terrain.horizon.sync(water_time)
		terrain.water_material.set_shader_parameter("river_seconds",water_time/Definitions.GAME_SECONDS_PER_REAL_SECOND)
		terrain.horizon.reaches.sync(state.river_frame,terrain.horizon.sea,terrain.water_material)
	if lighting.revision!=water_lighting_revision:
		water_lighting_revision=lighting.revision
		if terrain!=null and WaterLook.follows_sky(terrain.water_material):
			WaterLook.sync_lighting(terrain.water_material,lighting)
			WaterLook.sync_mist(terrain,lighting)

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
	for key in emissive_materials:
		var material:BaseMaterial3D=emissive_materials[key][0]
		# Falling water in the Contactors carries its own colour so that it looks alike at every hour. It is no lamp: at night it gets just enough to keep that colour, less than what truly glows.
		var boost:=lerpf(1.,WATER_AT_NIGHT,lighting.night_weight) if material.resource_name.begins_with("Machine_Rain") else applied_emissive_boost
		material.emission_energy_multiplier=emissive_materials[key][1]*boost

const WATER_AT_NIGHT:=1.7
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
		var site:=TreeFactory.site(state,r)
		var tree = TreeFactory.create(int(r.id),site.x,site.y)
		if r.cell.y>=100:
			tree.scale*=.53+.07*(int(r.id)%3)
		node.add_child(tree)
		# Picking follows actual branches/leaves, not an invisible box hiding neighbours.
		var body = StaticBody3D.new()
		body.set_meta("category","resource")
		body.set_meta("entity_id",r.id)
		var shape = CollisionShape3D.new()
		shape.shape = TreeFactory.collision_for(tree.mesh)
		body.add_child(shape)
		tree.add_child(body)
	elif r.good == "vegetables":
		# Reuse the existing raised bed and plants from StreetView.
		for id in range(state.Frontier.District.FIRST_HOME,state.Frontier.District.FIRST_HOME+state.Frontier.District.HOMES.size()):
			var plot: Rect2i = state.Frontier.RUINS[id].area
			if state.Frontier.District.garden_cell(plot)!=r.cell: continue
			var centre := Vector3(-1 if plot.size.x%2==0 else 0, .42, -1)
			_collider(node, Vector3(plot.size.x*1.36,.85,1.6), centre, "resource", r.id)
			break
	elif _is_food(r.good):
		_goods_visual(node, r.good, 3, 2.2)
		_collider(node, Vector3(2, 1.5, 2), Vector3(0, 0.75, 0), "resource", r.id)
	elif r.good == "meat":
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
	if terrain!=null and terrain.water_field!=null:
		# The wheel stands on the bank: take the strongest current beside it.
		var best:=Vector2.ZERO
		for offset in [Vector2.ZERO,Vector2(-2,0),Vector2(2,0),Vector2(0,-2),Vector2(0,2)]:
			var current:Vector2=terrain.water_field.velocity_at(Vector2(node.position.x,node.position.z)+offset)
			if current.length()>best.length(): best=current
		if best.length()>0.01: flow=best.normalized()
	elif terrain!=null and terrain.river_details!=null: flow=terrain.river_details.direction_at(Vector2(node.position.x,node.position.z))
	# The model sits at its bank's walking height; the paddles meet the local water surface.
	var level:float=terrain.water_level_at(node.position.x,node.position.z) if terrain!=null else -0.12
	wheel.set_river(level-node.position.y,wheel.river_downstream(b.quarter_turns,flow))

func refresh_buildings() -> void:
	# New buildings may have flattened their sites.
	map_layer.get_node("Terrain").update_terrain(state)
	map_layer.get_node("Terrain").update_clearings(state)
	for child in buildings_root.get_children():
		buildings_root.remove_child(child)
		child.queue_free()
	building_nodes.clear()
	var ramparts := {}
	for building in state.buildings:
		if building.kind == "fortification" and not building.under_construction:
			ramparts[building.tile] = building
	belt_parts=preload("res://scripts/conveyor_runs.gd").survey(state.buildings)
	for b in state.buildings:
		var node = Node3D.new()
		node.position = b.world_position()
		node.position.y=state.walking_surface_height(node.position) if not BridgeLayout.supports(b.kind) else 0.0
		buildings_root.add_child(node)
		var visual = Node3D.new()
		if b.kind in Definitions.LIQUID_VALVES:
			node.position.y=state.walking_surface_height(Definitions.tile_center(b.valve_tile(2,1)))
		visual.rotation.y = -b.quarter_turns * PI * 0.5
		node.add_child(visual)
		var size: Vector2i = Definitions.BUILDINGS[b.kind].size
		if BridgeLayout.supports(b.kind): size.x = BridgeLayout.deck_tiles(b) + 2
		if b.kind=="trap": size=b.footprint()
		var width: float = size.x * 2.0 - 0.3
		var depth: float = size.y * 2.0 - 0.3
		var color: Color = Definitions.BUILDINGS[b.kind].color
		node.set_meta("construction",b.under_construction)
		if b.kind in ["trap","steelmaking","smelting"]: node.set_meta("pit_open",b.hp>0)
		if b.under_construction and not b.stats.has("yard"):
			preload("res://scripts/construction_view.gd").build(self,visual,width,depth)
		else:
			if b.kind not in ["tent", "apartment_g1", "storage", "workshop", "advanced_workshop", "kiln", "basic_oven", "digsite", "pump", "campfire", "boiler"] and b.kind not in Definitions.KITCHENS and b.kind not in Definitions.CRAFT_WORKS and b.kind not in Definitions.IRRIGATED_SITES and b.kind not in Definitions.WATER_PIPES and b.kind not in preload("res://scripts/retort_factory.gd").SUPPORTED and b.kind not in preload("res://scripts/steel_factory.gd").SUPPORTED and b.kind not in preload("res://scripts/power_factory.gd").SUPPORTED and preload("res://scripts/module_routes.gd").factory(b.kind).is_empty() and not Definitions.FORTIFICATION_HEIGHTS.has(b.kind) and not Definitions.ARMOURY_HEIGHTS.has(b.kind) and Definitions.visitor_slots(b.kind)==0 and b.kind not in Definitions.MEDICAL_STATIONS and b.kind not in Definitions.WATCHTOWERS and b.kind not in Definitions.TRAPS and not BridgeLayout.supports(b.kind):
				box(visual, Vector3(width, 0.18, depth), Vector3(0, 0.09, 0), color.darkened(0.25))
			if Definitions.BUILDING_TYPES[b.kind].get("module",false) or not preload("res://scripts/module_routes.gd").factory(b.kind).is_empty(): IndustrialView.build(self,visual,b)
			if b.kind=="water_wheel": _set_wheel_river(node,visual,b)
			preload("res://scripts/defence_view.gd").build(self,visual,b,width,depth,ramparts)
			if b.kind in Definitions.CRAFT_WORKS:
				preload("res://scripts/craft_works_view.gd").build(visual,b,state)
				var terrain=map_layer.get_node_or_null("Terrain") if map_layer!=null else null
				if b.kind in Definitions.LIQUID_VALVES and terrain!=null:
					var mouth:=Definitions.tile_center(b.valve_tile(2,Definitions.BUILDINGS[b.kind].size.y-1))
					var flow:Node3D=visual.get_meta("mechanisms").Discharge
					flow.scale.y=clampf((flow.position.y+node.position.y-terrain.water_level_at(mouth.x,mouth.z))/(flow.position.y-.12),.5,5.)
			elif b.kind in Definitions.INDUSTRIAL_FARMS:
				preload("res://scripts/industrial_farm_view.gd").build(visual,b)
			elif b.kind in Definitions.GARDENS:
				GardenView.new().build(visual,b)
			elif b.kind in Definitions.WATER_PIPES:
				GardenView.pipe(visual,b.kind)
			elif b.kind in Definitions.KITCHENS:
				for x in Definitions.kitchen_hearths(b.kind):
					var hearth := preload("res://scripts/oven_factory.gd").create()
					hearth.position.x = x
					visual.add_child(hearth)
			match b.kind:
				"coking_furnace":
					visual.add_child(preload("res://scripts/power_factory.gd").create(b.kind))
				"bridge", "bridge_g2", "bridge_g3", "bridge_g4":
					visual.add_child(BridgeView.create(b))
				"campfire":
					var campfire=preload("res://scripts/campfire_model.gd").new(b.id)
					campfire.set_burning(state.usable_building(b))
					visual.add_child(campfire)
					node.set_meta("campfire_model",campfire)
				"apartment_g1":
					visual.add_child(RestorationView.apartment(state.Restoration.broken(b)))
				"tent":
					visual.add_child(TentFactory.create())
				"basic_oven":
					visual.add_child(preload("res://scripts/oven_factory.gd").create())
				"kiln":
					visual.add_child(preload("res://scripts/kiln_factory.gd").create())
				"furnace":
					visual.add_child(preload("res://scripts/steel_factory.gd").create("furnace"))
				"workshop", "advanced_workshop":
					visual.add_child(preload("res://scripts/workshop_factory.gd").create(b.kind))
				"digsite":
					visual.add_child(preload("res://scripts/digsite_factory.gd").create())
				"pump":
					var pump:=preload("res://scripts/pump_factory.gd").create()
					visual.add_child(pump)
					if state.Industry.port_matches(state,b).has("water_out"):
						# The spur is drawn at its own height above the ground.
						var outlet:Node3D=pump.get_node("Port_water_out")
						GardenView.pipework(outlet,"pump_outlet").position.y=-outlet.position.y
				"boiler":
					visual.add_child(preload("res://scripts/boiler_factory.gd").create())
				"storage":
					visual.add_child(StorageFactory.create())
		preload("res://scripts/shared_finish.gd").refine(visual,b.kind)
		if b.stats.has("yard") and state.Restoration.broken(b):
			if b.kind!="apartment_g1": RestorationView.weather(visual)
			if b.kind in Definitions.GAS_POWER_PLANTS:
				var valley=state.Restoration.Valley
				var mid:Vector2=valley.START+valley.FALL*valley.LENGTH*.5
				var fallen:=_collider(visual,Vector3(5,4.4,valley.LENGTH),Vector3.UP*2.2,"building",b.id)
				fallen.position=Vector3(mid.x,0,mid.y)
				fallen.rotation.y=atan2(valley.FALL.x,valley.FALL.y)
			if b.under_construction: preload("res://scripts/construction_view.gd").build(self,visual,width,depth)
		var footprint = b.footprint()
		var hit_height: float = preload("res://scripts/building_height.gd").of(b.kind)
		if not b.under_construction and b.kind=="garden_g1":
			_collider(node,Vector3(3,hit_height,3),Vector3.UP*hit_height*.5,"building",b.id)
		elif not b.under_construction and b.kind in Definitions.INDUSTRIAL_FARMS:
			# Local-space picking volumes rotate with the visual. Leave the apron
			# clear so the building never intercepts orders for a harvest or truck.
			_collider(visual,Vector3(80,3,50),Vector3(10,1.5,0),"building",b.id)
			_collider(visual,Vector3(20,hit_height,44),Vector3(-40,hit_height*.5,-3),"building",b.id)
		elif not b.under_construction and b.kind=="exhaust_chimneys":
			# The wide base, and the chimney on its own, so that what stands behind it can still be picked.
			_collider(node,Vector3(footprint.x*2,8,footprint.y*2),Vector3.UP*4,"building",b.id)
			_collider(node,Vector3(5.4,hit_height-8,5.4),Vector3.UP*(hit_height+8)*.5,"building",b.id)
		elif not b.under_construction and b.kind=="exhaust_tower":
			_collider(node,Vector3(footprint.x*2,.6,footprint.y*2),Vector3.UP*.3,"building",b.id)
			_collider(node,Vector3(2.8,hit_height,2.8),Vector3.UP*hit_height*.5,"building",b.id)
		elif not b.under_construction and b.kind in Definitions.MACHINE_TOOLS:
			# The yard, then what stands high on it, so that things behind can still be picked: each entry is a size and a place.
			_collider(node,Vector3(footprint.x*2,2.4,footprint.y*2),Vector3.UP*1.2,"building",b.id)
			for tall in {"machine_tool_g1":[[Vector3(5.4,5.3,4.6),Vector2(-3.4,-2.2)],[Vector3(1.6,5.2,1.6),Vector2(5.3,0)]],
				"machine_tool_g2":[[Vector3(15,5.3,.6),Vector2(0,-.5)],[Vector3(5.4,4.,2.),Vector2(4.9,-1.75)],[Vector3(1.3,4.7,3.2),Vector2(7.25,.9)]],
				"machine_tool_g3":[[Vector3(3.4,7.6,7.4),Vector2(-1.1,.4)],[Vector3(6.3,4.9,7.1),Vector2(4.4,-1.)],[Vector3(2.2,6.7,1.3),Vector2(3.,-.05)],[Vector3(1.3,5.5,1.2),Vector2(2.95,3.2)]],
				"machine_tool_g4":[[Vector3(2.9,7.3,9.5),Vector2(0,.15)],[Vector3(5.2,6.5,8.7),Vector2(5.2,-.27)]],
				"machine_tool_g5":[[Vector3(3.6,3.3,2.5),Vector2(-.4,-3.7)],[Vector3(2.8,5.5,1.7),Vector2(4.8,0)]]}[b.kind]:
				_collider(visual,tall[0],Vector3(tall[1].x,tall[0].y*.5,tall[1].y),"building",b.id)
		elif not b.under_construction and b.kind in Definitions.ASSEMBLIES:
			# The yard, then what stands high on it, as for the Machine Tools.
			_collider(node,Vector3(footprint.x*2,2.4,footprint.y*2),Vector3.UP*1.2,"building",b.id)
			for tall in {"assembly_g1":[[Vector3(9.4,3.5,3.2),Vector2(0,.8)],[Vector3(7.8,3.2,1.8),Vector2(.2,4.1)]],
				"assembly_g2":[[Vector3(4.4,5.2,7.4),Vector2(-5.5,.9)],[Vector3(5.8,7.,2.8),Vector2(-.4,-1.7)],[Vector3(5.,3.8,7.),Vector2(5.2,.8)]],
				"assembly_g3":[[Vector3(6.4,7.9,4.),Vector2(-.5,-1.4)],[Vector3(15.3,6.2,3.4),Vector2(0,-1.55)],[Vector3(4.,5.4,5.1),Vector2(-5.65,1.95)],[Vector3(5.4,5.4,5.1),Vector2(5.,1.95)]],
				"assembly_g4":[[Vector3(4.,8.6,7.6),Vector2(-5.5,.7)],[Vector3(5.8,9.9,5.8),Vector2(-.7,-.2)],[Vector3(5.6,11.5,7.6),Vector2(4.9,.7)]]}[b.kind]:
				_collider(visual,tall[0],Vector3(tall[1].x,tall[0].y*.5,tall[1].y),"building",b.id)
		elif not b.under_construction and b.kind in Definitions.PROCESS_TOWERS:
			# The yard, both towers, the rack with its fans, the coolers behind, and from grade 3 the lift: what stands behind can still be picked.
			_collider(node,Vector3(footprint.x*2,2.4,footprint.y*2),Vector3.UP*1.2,"building",b.id)
			var g:=Definitions.PROCESS_TOWERS.find(b.kind)
			var tall:=[[Vector3(17.6,hit_height-2.,17.6),Vector2(-8.6,-8.6)],[Vector3(13.2,[40.,45.,60.,60.][g]-1.5,13.2),Vector2(11.1,11.1)],[Vector3(18.6,[7.4,10.,14.4,12.][g],10.4),Vector2(-9.,10.)],[Vector3(16.4,8.2,17.),Vector2(10.6,-8.5)]]
			if g>1: tall.append([Vector3(3.,74.,3.),Vector2(3.4,.3)])
			for part in tall: _collider(visual,part[0],Vector3(part[1].x,part[0].y*.5,part[1].y),"building",b.id)
		elif not b.under_construction and b.kind in Definitions.REFORMERS:
			# The yard, then the fireboxes, the chimney, the heat exchanger and what else stands high: each a size and a place.
			_collider(node,Vector3(footprint.x*2,2.4,footprint.y*2),Vector3.UP*1.2,"building",b.id)
			for part in [[[Vector3(10.,12.6,10.4),Vector2(-5.,0)],[Vector3(3.6,20.,3.6),Vector2(-4.,-9.)],[Vector3(6.6,10.,12.),Vector2(5.3,1.)],[Vector3(7.4,6.4,5.),Vector2(-6.,8.)]],
				[[Vector3(10.,12.8,21.6),Vector2(-5.,1.8)],[Vector3(3.6,23.6,3.6),Vector2(-4.,-11.)],[Vector3(6.6,11.2,20.),Vector2(6.6,.6)]],
				[[Vector3(11.,17.,17.4),Vector2(-4.5,-.2)],[Vector3(4.2,29.6,6.),Vector2(-4.,-10.)],[Vector3(7.2,12.6,18.6),Vector2(6.3,-.6)],[Vector3(4.2,15.,4.2),Vector2(7.,-10.8)],[Vector3(11.6,9.8,4.4),Vector2(-4.2,10.8)]]][Definitions.REFORMERS.find(b.kind)]:
				_collider(visual,part[0],Vector3(part[1].x,part[0].y*.5,part[1].y),"building",b.id)
		elif not b.under_construction and b.kind in Definitions.GAS_REACTORS:
			# The yard, then the vessel in its frame, the cooler, and from grade 2 the regenerator and the hopper, at grade 3 the row of bottles.
			var g:=Definitions.GAS_REACTORS.find(b.kind)
			_collider(node,Vector3(footprint.x*2,3.2,footprint.y*2),Vector3.UP*1.6,"building",b.id)
			var bodies:=[[Vector3(11.4,[17.1,19.5,21.6][g],11.4),Vector2(-1.6,-1.)],[Vector3(3.6,[20.4,22.8,24.8][g],3.6),Vector2(6.5,.6)]]
			if g>0: bodies.append_array([[Vector3(5.2,[0.,16.,17.][g],5.2),Vector2(6.,-5.6)],[Vector3(4.2,7.2,4.2),Vector2(6.8,6.8)]])
			if g>1: bodies.append([Vector3(1.6,9.1,10.6),Vector2(-8.2,-1.4)])
			for part in bodies: _collider(visual,part[0],Vector3(part[1].x,part[0].y*.5,part[1].y),"building",b.id)
		elif not b.under_construction and b.kind in Definitions.COKERS:
			# The yard with the pit, then the drums with their derricks, the frame behind, the oil column, the crane, and the kiln or the recovered equipment.
			var g:=Definitions.COKERS.find(b.kind)
			_collider(node,Vector3(footprint.x*2,2.6,footprint.y*2),Vector3.UP*1.3,"building",b.id)
			var bodies:=[[Vector3(3.6,[23.8,27.8,30.8][g],3.6),Vector2(7.6,-9.6)],[Vector3(11.8,8.,7.4),Vector2(-3.2,5.1)]]
			if g==0: bodies.append_array([[Vector3(6.6,32.3,6.6),Vector2(-6.05,-3.7)],[Vector3(6.6,22.,5.),Vector2(-6.05,-9.2)],[Vector3(6.6,8.2,9.6),Vector2(.8,-5.6)],[Vector3(3.6,5.2,3.8),Vector2(7.3,-1.)]])
			else: bodies.append_array([[Vector3(12.8,[0.,23.6,25.2][g],6.6),Vector2(-3.2,-3.7)],[Vector3(12.8,[0.,23.6,25.2][g],5.),Vector2(-3.2,-9.2)],[Vector3(9.4,[0.,36.3,39.8][g],4.4),Vector2(-3.2,-3.7)],[Vector3(4.4,8.6,16.),Vector2(7.45,1.7)],[Vector3(2.,14.4,2.),Vector2(7.75,-5.5)]])
			if g>1: bodies.append_array([[Vector3(1.8,34.2,1.8),Vector2(4.1,-9.6)],[Vector3(6.4,5.6,2.2),Vector2(-1.2,10.4)]])
			for part in bodies: _collider(visual,part[0],Vector3(part[1].x,part[0].y*.5,part[1].y),"building",b.id)
		elif not b.under_construction and b.kind in Definitions.LIQUID_REACTORS:
			# The yard, then the kettle, and what stands high round it at each grade: tanks, the chimney, columns, the second kettle, the pressure vessels.
			var g:=Definitions.LIQUID_REACTORS.find(b.kind)
			_collider(node,Vector3(footprint.x*2,2.6,footprint.y*2),Vector3.UP*1.3,"building",b.id)
			var bodies:=[[Vector3([9.2,8.8,9.8,10.8][g],[6.2,8.4,11.2,11.6][g],[9.2,8.8,9.8,10.8][g]),Vector2(-1.8,-1.2)]]
			bodies.append_array([[[Vector3(2.2,9.6,2.2),Vector2(-5.6,-7.4)],[Vector3(5.6,6.8,7.2),Vector2(6.,-3.)]],
				[[Vector3(3.6,12.2,3.6),Vector2(-6.,-6.9)],[Vector3(4.2,9.,8.8),Vector2(6.3,-3.4)],[Vector3(7.4,5.4,2.6),Vector2(1.4,6.)]],
				[[Vector3(4.,17.2,4.),Vector2(-6.3,-6.7)],[Vector3(5.6,18.,5.6),Vector2(5.9,-5.7)],[Vector3(5.8,9.,5.8),Vector2(6.,.8)],[Vector3(7.4,7.,3.2),Vector2(.6,6.6)],[Vector3(3.,6.,3.),Vector2(6.,7.)]],
				[[Vector3(3.6,20.4,3.6),Vector2(-6.2,-7.1)],[Vector3(5.4,21.6,3.2),Vector2(6.2,-6.1)],[Vector3(5.8,9.2,5.8),Vector2(5.8,-.3)],[Vector3(10.,5.9,4.),Vector2(.7,6.5)],[Vector3(4.2,13.,1.9),Vector2(-1.6,6.5)],[Vector3(2.4,8.,5.2),Vector2(7.4,5.9)]]][g])
			for part in bodies: _collider(visual,part[0],Vector3(part[1].x,part[0].y*.5,part[1].y),"building",b.id)
		elif not b.under_construction and b.kind in Definitions.CONTACTORS:
			# The yard, then the rain tower with its wider head, and the columns and vessels on its east side; at grade 4 the upper tower is narrower.
			var g:=Definitions.CONTACTORS.find(b.kind)
			_collider(node,Vector3(footprint.x*2,3.2,footprint.y*2),Vector3.UP*1.6,"building",b.id)
			var bodies:=[[Vector3(6.,[13.4,15.,19.6,14.8][g],6.),Vector2(-1.7,-.4)]]
			bodies.append_array([[[Vector3(2.6,12.6,2.6),Vector2(4.2,-.4)],[Vector3(4.4,4.6,6.8),Vector2(3.7,-5.6)]],
				[[Vector3(2.6,13.6,2.6),Vector2(4.2,-.4)],[Vector3(3.,13.4,3.),Vector2(4.,-4.2)]],
				[[Vector3(3.,18.,3.),Vector2(4.2,-.4)],[Vector3(3.6,17.6,3.6),Vector2(4.,-4.2)]],
				[[Vector3(4.6,22.4,4.6),Vector2(-1.7,-.4)],[Vector3(3.2,20.8,4.6),Vector2(4.2,.8)],[Vector3(3.6,17.6,3.6),Vector2(4.,-4.2)]]][g])
			for part in bodies: _collider(visual,part[0],Vector3(part[1].x,part[0].y*.5,part[1].y),"building",b.id)
		elif not b.under_construction and b.kind in Definitions.ROLLING_MILLS:
			# The yard with the winding table, then the row of stands under its crane or shaft, and the hood, the furnace or the closed finishing stand behind.
			_collider(node,Vector3(footprint.x*2,2.2,footprint.y*2),Vector3.UP*1.1,"building",b.id)
			for part in [[[Vector3(19.8,8.8,9.8),Vector2(0,-.6)],[Vector3(19.4,6.8,4.2),Vector2(0,-7.2)]],
				[[Vector3(19.8,8.6,6.),Vector2(0,-1.6)],[Vector3(19.8,6.6,7.4),Vector2(0,-8.2)]],
				[[Vector3(19.8,9.8,6.),Vector2(0,-1.6)],[Vector3(12.,7.4,7.),Vector2(-4.,-7.6)],[Vector3(8.,10.7,4.8),Vector2(6.,-7.)]]][Definitions.ROLLING_MILLS.find(b.kind)]:
				_collider(visual,part[0],Vector3(part[1].x,part[0].y*.5,part[1].y),"building",b.id)
		elif not b.under_construction and Shapes.BODIES.has(b.kind):
			# The yard, then the larger machines on it.
			_collider(node,Vector3(footprint.x*2,Shapes.YARD,footprint.y*2),Vector3.UP*Shapes.YARD*.5,"building",b.id)
			for part in Shapes.BODIES[b.kind]: _collider(visual,part[0],Vector3(part[1].x,part[0].y*.5,part[1].y),"building",b.id)
		elif not b.under_construction and b.kind in Definitions.PRESSES:
			# The yard, then the great press with its wheel on top, and the smaller machines on the east side.
			var g:=Definitions.PRESSES.find(b.kind)
			_collider(node,Vector3(footprint.x*2,2.4,footprint.y*2),Vector3.UP*1.2,"building",b.id)
			var bodies:=[[Vector3(10.,[9.,10.4,11.7,12.8][g],8.8),Vector2(-2.7,-.5)],[[Vector3(10.,13.4,5.9),Vector3(8.4,12.9,6.6),Vector3(8.6,15.3,7.6),Vector3(7.4,17.4,7.4)][g],Vector2(-2.7,-.5)]]
			bodies.append_array([[[Vector3(3.4,6.,2.8),Vector2(6.2,-1.45)],[Vector3(2.2,5.9,2.2),Vector2(3.6,.05)]],
				[[Vector3(2.9,7.2,2.6),Vector2(5.8,-1.7)],[Vector3(2.,4.8,2.),Vector2(3.7,3.1)]],
				[[Vector3(3.2,6.,3.2),Vector2(6.25,-1.75)],[Vector3(1.6,6.4,1.9),Vector2(3.3,-2.3)],[Vector3(3.6,5.,3.6),Vector2(5.2,2.35)]],
				[[Vector3(5.,13.2,2.3),Vector2(5.15,-1.3)],[Vector3(5.2,4.4,3.4),Vector2(5.1,2.6)]]][g])
			for part in bodies: _collider(visual,part[0],Vector3(part[1].x,part[0].y*.5,part[1].y),"building",b.id)
		elif not b.under_construction and b.kind=="mixer_g1":
			# The yard with the pan, and the shed and water tank behind it.
			_collider(node,Vector3(footprint.x*2,2.4,footprint.y*2),Vector3.UP*1.2,"building",b.id)
			_collider(visual,Vector3(9.4,4.2,5.2),Vector3(-3.3,2.1,-7.3),"building",b.id)
			_collider(visual,Vector3(2.8,hit_height,2.8),Vector3(5,hit_height*.5,-6.6),"building",b.id)
		elif not b.under_construction and b.kind=="mixer_g2":
			# The yard with its houses, the pot on its frames and the lift behind it.
			_collider(node,Vector3(footprint.x*2,3.4,footprint.y*2),Vector3.UP*1.7,"building",b.id)
			_collider(visual,Vector3(14.2,9.6,10.4),Vector3(0,8.2,1.4),"building",b.id)
			_collider(visual,Vector3(2.8,hit_height-3.4,2.2),Vector3(0,(hit_height+3.4)*.5,-4.6),"building",b.id)
		elif not b.under_construction and b.kind=="mixer_g3":
			# The yard with the vat and halls, then the drum, the deck with its silos and tanks, and the bucket lift.
			_collider(node,Vector3(footprint.x*2,4.2,footprint.y*2),Vector3.UP*2.1,"building",b.id)
			_collider(visual,Vector3(8.4,8.4,6.6),Vector3(2.55,8.4,-5.1),"building",b.id)
			_collider(visual,Vector3(8,hit_height-12.6,3.8),Vector3(2.55,(hit_height+12.6)*.5,-6.25),"building",b.id)
			_collider(visual,Vector3(1.5,hit_height-4.2,1.6),Vector3(-2.3,(hit_height+4.2)*.5,-6.25),"building",b.id)
			_collider(visual,Vector3(3.4,8.8,3.4),Vector3(-5.85,4.4,-7.75),"building",b.id)
		elif not b.under_construction and b.kind=="furnace_g3":
			# The yard, and the shell with its columns, transformer house and dust chamber behind.
			_collider(node,Vector3(footprint.x*2,5,footprint.y*2),Vector3.UP*2.5,"building",b.id)
			_collider(visual,Vector3(11,6.5,11),Vector3(2.4,8.2,3),"building",b.id)
			_collider(visual,Vector3(16,8,9),Vector3(-2,9,-6.5),"building",b.id)
		elif not b.under_construction and b.kind=="furnace_g4":
			# The yard with both shells, a scrap tower behind each, and the mast between them.
			_collider(node,Vector3(footprint.x*2,9.5,footprint.y*2),Vector3.UP*4.75,"building",b.id)
			for x in [-7,7]: _collider(visual,Vector3(4,hit_height-9.5,6),Vector3(x,(hit_height+9.5)*.5,-3.5),"building",b.id)
			_collider(visual,Vector3(3,6.5,3),Vector3(0,12.7,-1),"building",b.id)
		elif not b.under_construction and b.kind in BuildingData.TALL_FURNACES:
			# The yard with its bins and sheds, and the furnace with the lift round it.
			var tall:bool=b.kind=="furnace"
			_collider(node,Vector3(footprint.x*2,5,footprint.y*2),Vector3.UP*2.5,"building",b.id)
			_collider(visual,Vector3(10,hit_height-5,11) if tall else Vector3(14.5,hit_height-5,15),Vector3(4.4 if tall else 2.2,(hit_height+5)*.5,0),"building",b.id)
		elif not b.under_construction and b.kind=="casting_mould":
			# The yard with its wheel, the frame that lifts the pan, and the hoist's beam.
			_collider(node,Vector3(footprint.x*2,3,footprint.y*2),Vector3.UP*1.5,"building",b.id)
			_collider(node,Vector3(5.5,hit_height-3,7),Vector3(-1,(hit_height+3)*.5,-11.5),"building",b.id)
			_collider(node,Vector3(4.6,hit_height-3,15),Vector3(-1,(hit_height+3)*.5,10.5),"building",b.id)
		elif not b.under_construction and b.kind=="cooling":
			# The yard with its arches, and the steam hood over the far end of the bath.
			_collider(node,Vector3(footprint.x*2,3.5,footprint.y*2),Vector3.UP*1.75,"building",b.id)
			_collider(node,Vector3(4.6,hit_height-3.5,4.6),Vector3(-4.4,(hit_height+3.5)*.5,-7.8),"building",b.id)
		elif not b.under_construction and b.kind in Definitions.TRAPS:
			var side := Definitions.trap_width(b)
			var h: float = Definitions.BUILDING_TYPES[b.kind].hit_height
			_collider(node, Vector3(side,h,side), Vector3(0,h*0.5,0), "building", b.id)
		elif not b.under_construction and BridgeLayout.supports(b.kind):
			BridgeView.add_colliders(self,visual,b)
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
		if b.kind in ["kiln","furnace"] or b.kind in Definitions.KITCHENS:
			var glow=OmniLight3D.new()
			glow.name="HearthLight"
			glow.position=Vector3(0,1.35,1.45)
			if b.kind in Definitions.KITCHENS: glow.position.x=Definitions.kitchen_hearths(b.kind)[0]
			if b.kind=="kiln": glow.position=Vector3(0,.58,2.15)
			if b.kind=="furnace": glow.position=Vector3(8.0,1.2,3.75)
			glow.light_color=Color("ffac65")
			glow.light_energy=0
			glow.omni_range=5.5 if b.kind=="furnace" else 3.5
			glow.shadow_enabled=false
			visual.add_child(glow)
			node.set_meta("hearth",glow)
		preload("res://scripts/detail_levels.gd").join(node)
		building_nodes[b.id] = node
		# The label and progress bar stand clear of the machines that are taller than the usual 4 m.
		var signs: float=4.1 if b.kind in Definitions.INDUSTRIAL_FARMS else clampf(hit_height+.4,4.1,19.4)
		if b.worker_capacity()>0:
			var label=Label3D.new()
			label.name="StaffLabel"
			label.position.y=signs+.5
			label.billboard=BaseMaterial3D.BILLBOARD_ENABLED
			label.font_size=28
			label.pixel_size=0.012
			node.add_child(label)
		if b.under_construction or (not Definitions.BUILDING_TYPES[b.kind].allowed_recipes.is_empty() and not state.Restoration.derelict(b)):
			var meter=preload("res://scripts/recipe_progress_view.gd").new()
			meter.name="RecipeProgressBar"
			meter.position.y=signs
			meter.widest=minf(footprint.x,footprint.y)*2.*.8
			node.add_child(meter)
	# Pipes that formed by themselves between modules standing side by side.
	var Snap:=state.Industry.SnapPipes
	for sides in Snap.neighbours(state.buildings.filter(func(b): return not b.under_construction)):
		for route in Snap.routes(sides[0],sides[1],site_height):
			if route.transport!="heat": buildings_root.add_child(Snap.draw(route))
	# Heat goes through a covered brick channel, whichever way the two modules face.
	heat_channels.clear()
	for b in state.buildings:
		if not b.under_construction and building_nodes.has(b.id) and building_nodes[b.id].get_child_count()>0: HeatChannel.learn(b.kind,building_nodes[b.id].get_child(0))
	for route in HeatChannel.routes(state.buildings):
		var ends:=[site_height(state.get_building(route.from)),site_height(state.get_building(route.to))]
		var channel:=HeatChannel.draw(route,ends.max(),ends.min()); buildings_root.add_child(channel); heat_channels.append([route.from,channel])
	var joints:Array=state.Industry.Slide.joints(state.buildings.filter(func(b): return not b.under_construction))
	for b in state.buildings: # The runners for liquid metal follow their ports.
		if b.kind not in ["furnace","process_chamber","casting_mould"] or b.under_construction or not building_nodes.has(b.id): continue
		var steel=building_nodes[b.id].find_child("DetailedSteel_"+b.kind,true,false)
		if steel==null: continue
		state.Industry.Slide.Runners.dress(steel,b,joints,state.Industry.port_matches(state,b))
		if b.kind=="furnace" and building_nodes[b.id].has_meta("hearth"): building_nodes[b.id].get_meta("hearth").position.z=3.75*steel.get_meta("tap",1.)
	for b in state.buildings: # And the troughs for carbon.
		if not state.Industry.Slide.Carbon.KINDS.has(b.kind) or b.under_construction or not building_nodes.has(b.id): continue
		var plant=building_nodes[b.id].find_child(("DetailedPower_" if b.kind=="injection_lance" else "DetailedSteel_")+b.kind,true,false)
		if plant!=null: state.Industry.Slide.Carbon.dress(plant,b,joints)
	for dock in state.Industry.Gas.survey(state.buildings.filter(func(b): return not b.under_construction)).docks: # Where a Gas Pipe climbs to a port.
		var climb:Dictionary=state.Industry.Gas.fitting(dock,site_height(state.get_building(dock.site_id)))
		if not climb.is_empty(): buildings_root.add_child(Snap.draw(climb))
	for joint in joints+state.Industry.Slide.flues(state.buildings.filter(func(b): return not b.under_construction),joints):
		if joint.transport=="heat": continue
		buildings_root.add_child(state.Industry.Slide.draw(joint,minf(site_height(state.get_building(joint.from)),site_height(state.get_building(joint.to)))))
	buildings_root.add_child(preload("res://scripts/power_line_view.gd").build(state.buildings,state.terrain_heights,building_nodes,state.frontier.omitted_houses))
	operations.prune(building_nodes)
	_collect_emissives(buildings_root)
	# The halls: their openings follow the ports of the buildings inside.
	applied_enclosure_revision=state.enclosure_revision
	enclosure_view.refresh(state)

## The ground a building stands on.
func site_height(b) -> float: return state.walking_surface_height(b.world_position())

const HeatChannel:=preload("res://scripts/heat_channel.gd")
var heat_channels:=[] # [giver, its channel]
var _frame_seconds:=0.0
var _step_seconds:=0.0

# Axles and animated feet can sit between the 2 m pathfinding samples.
# At the edge of a cut the next cell can be metres above the road.

func travel_height(point:Vector3) -> float:
	if not Definitions.Extent.CORE.has_point(Definitions.world_tile(point)):
		var p:=Vector2(point.x,point.z)
		const Trails=preload("res://scripts/mountain_trails.gd")
		var i:=Trails.index_at(p)
		if i>=0:
			var cut:=Trails.field(p,i)
			if cut.a>0.: return preload("res://scripts/ridge_spurs.gd").cut_height(p,cut)
		var road:=Trails.road_field(p)
		if road.a>0.: return preload("res://scripts/ridge_spurs.gd").cut_height(p,road)
	return state.walking_surface_height(point)

# Only interpolate the presentation. Commands, selection details and path
# decisions always read the latest complete snapshot. Snap teleports and loads.
func travel_pose(node:Node3D,target:Vector3) -> Vector3:
	if _frame_seconds<=0 or not node.has_meta("travel_target"):
		node.set_meta("travel_target",target)
		node.set_meta("travel_left",0.0)
		return target
	var left:float=node.get_meta("travel_left",0.0)
	var previous:Vector3=node.get_meta("travel_target")
	if previous!=target:
		node.set_meta("travel_target",target)
		left=_step_seconds if previous.distance_to(target)<=18.1 else 0.0
	if left<=_frame_seconds:
		if left>0 or previous!=target: node.set_meta("travel_left",0.0)
		return target
	node.set_meta("travel_left",left-_frame_seconds)
	return Vector3(node.position.x,0,node.position.z).lerp(target,_frame_seconds/left)

func update_people(playback_delta:float=0.0,speed:float=1.0) -> void:
	_frame_seconds=playback_delta
	var step:=Definitions.SIMULATION_STEP if state.enemies.is_empty() else Definitions.COMBAT_STEP
	_step_seconds=step/(Definitions.GAME_SECONDS_PER_REAL_SECOND*speed) if speed>0 else 0.0
	# Paths settlers wear into the meadow (WorldState.foot_traffic).
	if state.foot_traffic_revision!=applied_traffic_revision:
		applied_traffic_revision=state.foot_traffic_revision
		map_layer.get_node("Terrain").update_wear(state.foot_traffic)
	if state.enclosure_revision!=applied_enclosure_revision: refresh_buildings()
	for b in state.buildings:
		if b.kind in ["trap","steelmaking","smelting"] and building_nodes.has(b.id) and building_nodes[b.id].get_meta("pit_open")!=(b.hp>0):
			refresh_buildings(); break
		if building_nodes.has(b.id) and building_nodes[b.id].get_meta("construction",false)!=b.under_construction:
			refresh_buildings(); break
	for id in people_nodes.keys():
		if not state.has_settler(id):
			remove_child(people_nodes[id]); people_nodes[id].queue_free(); people_nodes.erase(id)
	if frontier_view!=null: frontier_view.update_live()
	for yard in yard_views: yard.update(playback_delta if speed>0 else 0.0)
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
	for s in state.poses:
		if not people_nodes.has(s.id): _add_person(s)
		var node: Node3D = people_nodes[s.id]
		var in_cab := false
		if s.driving:
			var vehicle: Dictionary = state.Carts.get_cart(state, s.cart_id)
			in_cab = vehicle.get("vehicle_kind") in ["pickup", "lorry", "car"]
		node.visible=s.inside_building<0 and not s.combat.in_latrine and not in_cab
		for child in node.get_children():
			if child is StaticBody3D: child.collision_layer=1 if node.visible else 0
		if not node.visible: continue
		var pose:=travel_pose(node,s.position)
		node.position=pose+Vector3.UP*(travel_height(pose)+(0.65 if s.driving and not s.pushing else 0.0))
		_update_carried_goods(node, s)
		if s.moving and not s.eating:
			var direction: Vector3 = s.next_point - s.position
			if direction.length_squared() > 0.001:
				node.rotation.y = atan2(-direction.x, -direction.z)
		elif s.working and s.workplace_id<0 and s.resource_id>=0 and s.resource_id<state.resources.size():
			var target:=Definitions.tile_center(state.resources[s.resource_id].cell)
			var direction = target - s.position
			if direction.length_squared() > 0.001: node.rotation.y = atan2(-direction.x, -direction.z)
		if s.driving and s.pushing:
			var barrow:Node3D=frontier_view.cart_nodes[s.cart_id]
			node.rotation.y=barrow.rotation.y
			node.position=barrow.position+barrow.basis.z*1.105
			node.position.y=travel_height(node.position)
		_animate_settler(node, s)
		if (s.working and s.workplace_id>=0) or node.has_meta("post"): _at_the_lever(node,s)
	if defence_view!=null: defence_view.update_live()
	for r in state.resources:
		var deposit_node: Node3D=resource_nodes[r.id]
		var available: bool=int(r.quantity)>0 and not r.get("exhausted",false)
		if deposit_node.get_meta("available",false)==available: continue
		deposit_node.set_meta("available",available)
		deposit_node.visible = available
		# A felled tree opens the sky over the ground again (and a regrown one closes it).
		if r.good == "wood" and canopy != null:
			var changed: Rect2i = canopy.set_crown(r.id, CanopyMap.crown_of(deposit_node.get_child(0)), available and trees_shown)
			if changed.has_area(): canopy.refresh(changed)
		for body in deposit_node.find_children("*","StaticBody3D",true,false):
			body.collision_layer=1 if deposit_node.visible and (r.good!="wood" or trees_shown) else 0
	var piles_changed := false
	for pile in state.ground_goods:
		var previous := 0
		if ground_good_nodes.has(pile.id): previous = int(ground_good_nodes[pile.id].get_meta("quantity"))
		if (previous > 0) != (pile.quantity > 0): piles_changed = true
		if ground_good_nodes.has(pile.id) and previous != int(pile.quantity):
			var old: Node3D = ground_good_nodes[pile.id]
			remove_child(old)
			old.queue_free()
			ground_good_nodes.erase(pile.id)
		if not ground_good_nodes.has(pile.id): _add_ground_goods(pile)
		ground_good_nodes[pile.id].visible=pile.quantity>0
		for child in ground_good_nodes[pile.id].get_children():
			if child is StaticBody3D: child.collision_layer=1 if pile.quantity>0 else 0
	if piles_changed: map_layer.get_node("Terrain").update_pile_clearings(state.ground_goods)
	for pair in heat_channels: HeatChannel.warm(pair[1],state.get_building(pair[0]))
	for b in state.buildings:
		if building_nodes.has(b.id):
			var visual: Node3D = building_nodes[b.id].get_child(0)
			operations.sync(b, visual, playback_delta)
			if b.kind in Definitions.CRAFT_WORKS: preload("res://scripts/craft_works_view.gd").sync(visual,b,playback_delta,state)
			if b.kind in Definitions.INDUSTRIAL_FARMS: preload("res://scripts/industrial_farm_view.gd").sync(visual,b,state,playback_delta)
			if b.kind in Definitions.GARDENS: GardenView.sync(visual,b,state.recipe_progress(b) if b.kind=="garden_g4" else 0.,playback_delta)
			if visual.has_meta("field_lights"):
				preload("res://scripts/defence_view.gd").sync_lights(self,visual,b)
			if not b.under_construction and preload("res://scripts/data/g4_turret_slot.gd").supports(b.kind):
				preload("res://scripts/defence_view.gd").sync_slot(self, visual, b)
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
				if pose.spec.animation.driver=="refrigeration":
					# The store has no recipe. Use saved simulation time, which stops on pause.
					cycles = fposmod(state.elapsed,Definitions.SECONDS_PER_HOUR)/Definitions.SECONDS_PER_HOUR if phase_state!="disabled" else 0.0
				pose.sync(fposmod(cycles,1.0),phase_state,cycles)
		if b.kind in preload("res://scripts/power_network.gd").KINDS and building_nodes.has(b.id):
			var powered=building_nodes[b.id].find_child("DetailedPower_"+b.kind,true,false)
			if powered!=null: powered.sync_power(DataSchema.number(b.stats.get("power_phase")),b.stats.get("power_running")==true)
		if Loose.is_store(b.kind) and building_nodes.has(b.id):
			var bay=building_nodes[b.id].find_child("DetailedPower_"+b.kind,true,false)
			if bay!=null:
				Loose.sync(bay,b.kind,Loose.good(b),Loose.level(state,b))
				if Loose.has_lane(b.kind): Loose.pour(bay,Loose.good(b),Loose.reaches(state,b),playback_delta)
		if Pallets.is_store(b.kind) and building_nodes.has(b.id):
			var racks=building_nodes[b.id].find_child("DetailedPower_"+b.kind,true,false)
			if racks!=null: Pallets.sync(racks,state,b)
		if Mixed.is_store(b.kind) and building_nodes.has(b.id):
			var bays=building_nodes[b.id].find_child("DetailedPower_"+b.kind,true,false)
			if bays!=null: Mixed.sync(bays,state,b)
		if Coolant.vessel(b.kind) and building_nodes.has(b.id) and Coolant.view(b.kind)!=null:
			var tank=building_nodes[b.id].find_child("DetailedPower_"+b.kind,true,false)
			if tank!=null: Coolant.view(b.kind).sync(tank,Coolant.stored(b)/Coolant.capacity(b.kind))
		if b.kind=="cooling" and building_nodes.has(b.id):
			var cooler=building_nodes[b.id].find_child("DetailedSteel_cooling",true,false)
			if cooler!=null and cooler.has_method("sync_cooling"):
				var batch:Dictionary=DataSchema.dictionary(b.stats.get("industrial_batch"))
				cooler.sync_cooling(state.recipe_progress(b),b.batches,b.mode=="production" and b.status=="Cooling steel",not batch.is_empty(),preload("res://scripts/coolant.gd").issue(state,b).is_empty(),state.usable_building(b))
		if b.kind=="casting_mould" and building_nodes.has(b.id):
			var casting=building_nodes[b.id].find_child("DetailedSteel_casting_mould",true,false)
			if casting!=null and casting.has_method("sync_cycle"):
				var buffered:float=preload("res://scripts/graded_inventory.gd").quantity(b.inventory_buffers,"hot_cast_steel")
				var batch:Dictionary=DataSchema.dictionary(b.stats.get("industrial_batch"))
				var links:Dictionary=preload("res://scripts/industrial_modules.gd").port_matches(state,b)
				var receiver=state.get_building(int(links.get("casting",{}).get("building",-1)))
				var connected:bool=receiver!=null and (receiver.kind=="cooling" or receiver.kind in Definitions.ROLLING_MILLS) and state.usable_building(receiver)
				casting.sync_cycle(state.recipe_progress(b),b.batches,b.mode=="production" and b.status=="Casting",not batch.is_empty(),buffered,state.usable_building(b),connected)
		if b.kind=="process_chamber" and building_nodes.has(b.id):
			var chamber=building_nodes[b.id].find_child("DetailedSteel_process_chamber",true,false)
			if chamber!=null and chamber.has_method("sync_state"):
				var molten:bool=preload("res://scripts/graded_inventory.gd").quantity(b.inventory_buffers,"molten_steel")>0
				var busy:bool=b.mode=="production" and b.status.begins_with("Processing")
				chamber.sync_state(state.usable_building(b),busy,molten)
				if chamber.has_method("play"): chamber.play(playback_delta)
				if chamber.has_method("dress"): chamber.dress(b.stats.get("starter",[]),state.Restoration.broken(b))
				preload("res://scripts/carbon_trough.gd").show_inlet(chamber,DataSchema.dictionary(b.stats.get("feeds")).get("touching",false)==true,busy)
				state.Industry.Slide.Carbon.run(chamber,busy)
		if preload("res://scripts/molten_channel.gd").is_trough(b.kind) and building_nodes.has(b.id):
			var belt=building_nodes[b.id].find_child("DetailedWorkshop",true,false)
			if belt!=null: preload("res://scripts/carbon_trough.gd").sync(belt,b)
		if b.kind.begins_with("flat_conveyor_") and building_nodes.has(b.id):
			var deck=building_nodes[b.id].find_child("DetailedWorkshop",true,false)
			if deck!=null: preload("res://scripts/goods_belt_view.gd").sync(deck,b,playback_delta)
		if building_nodes.has(b.id) and b.stats.has("flow"): preload("res://scripts/molten_channel.gd").fill(building_nodes[b.id],not str(b.stats.flow).is_empty())
		if b.kind=="injection_lance" and building_nodes.has(b.id):
			var lance=building_nodes[b.id].find_child("DetailedPower_injection_lance",true,false)
			if lance!=null and lance.has_method("sync_blow"): lance.sync_blow(playback_delta,state.usable_building(b) and b.status.begins_with("Blowing"))
			if lance!=null: state.Industry.Slide.Carbon.run(lance,b.status.begins_with("Blowing"))
		if b.kind=="carbon_feeder" and building_nodes.has(b.id):
			var carbon=building_nodes[b.id].find_child("DetailedSteel_carbon_feeder",true,false)
			if carbon!=null: state.Industry.Slide.Carbon.run(carbon,b.status.begins_with("Producing"))
			if carbon!=null and carbon.has_method("sync_work"):
				var recipe:=Definitions.recipe_for(b.kind,b.current_recipe)
				carbon.sync_work(state.recipe_progress(b)*recipe.duration,b.batches,recipe.duration,int(DataSchema.number(b.stats.get("workers_present"))),state.usable_building(b) and b.mode=="production" and b.status.begins_with("Producing"))
		if b.kind in Definitions.MIXERS and building_nodes.has(b.id):
			var mixer=building_nodes[b.id].find_child("DetailedPower_"+b.kind,true,false)
			if mixer!=null and mixer.has_method("run"):
				# In a line the order stands at its first machine, and only loose goods such as concrete are tipped out. Paint and cleaners drain to be filled below.
				var owner=state.get_building(int(b.stats.process_owner)) if b.stats.has("process_owner") else b
				var order:Dictionary=Definitions.RECIPES.get(owner.current_recipe,{}) if owner!=null else {}
				mixer.run(playback_delta,state.usable_building(b) and b.mode=="production" and (b.status.begins_with("Producing") or b.stats.has("process_owner") and b.operation_working),owner==b and not order.is_empty() and Definitions.GOODS[order.produces[0].good].transport_class=="bulk")
		if b.kind in Definitions.MOVING and building_nodes.has(b.id):
			var machine=building_nodes[b.id].find_child("DetailedPower_"+b.kind,true,false)
			if machine!=null and machine.has_method("show_order"): machine.show_order(Definitions.RECIPES.get(b.current_recipe,{}))
			if machine!=null and machine.has_method("run"): machine.run(playback_delta,state.usable_building(b) and b.mode=="production" and (b.status.begins_with("Producing") or b.stats.has("process_owner") and b.operation_working))
		if b.kind=="heat_source" and building_nodes.has(b.id):
			var tunnel=building_nodes[b.id].find_child("DetailedSteel_heat_source",true,false)
			if tunnel!=null and tunnel.has_method("burn"): tunnel.burn(playback_delta,state.usable_building(b) and b.mode=="production" and b.status.begins_with("Producing"),int(DataSchema.number(b.stats.get("workers_present"))))
		if b.kind=="rudimentary_ventilation" and building_nodes.has(b.id):
			var crank=building_nodes[b.id].find_child("VentilationCrank",true,false)
			if crank!=null and DataSchema.number(b.stats.get("airflow"))>0: crank.rotation.x=fposmod(state.elapsed*0.03,TAU)
			var engine=building_nodes[b.id].find_child("MountedEngine",true,false)
			if engine!=null: engine.visible=state.Industry.engine_installed(b)
			var ventilation=building_nodes[b.id].find_child("DetailedSteel_rudimentary_ventilation",true,false)
			if ventilation!=null and ventilation.has_method("blow"): ventilation.blow(playback_delta,DataSchema.number(b.stats.get("airflow")) if state.usable_building(b) and b.mode=="production" else 0.,state.Industry.engine_installed(b))
		if building_nodes.has(b.id) and building_nodes[b.id].has_meta("hearth"):
			var hearth:OmniLight3D=building_nodes[b.id].get_meta("hearth")
			hearth.light_energy=0.85*lighting.hearth_boost if state.usable_building(b) and b.status.begins_with("Producing") else 0.0
			hearth.omni_range=3.5*lighting.hearth_range
		if building_nodes.has(b.id) and building_nodes[b.id].has_node("RecipeProgressBar"):
			building_nodes[b.id].get_node("RecipeProgressBar").update_progress(state.recipe_progress(b),get_viewport().get_camera_3d(),b.operation_working or b.under_construction,_product(b))
		if building_nodes.has(b.id) and building_nodes[b.id].has_node("StaffLabel"):
			var staff=state.staff_counts(b)
			# The plates around a selected building already say this.
			var plated: bool=b.id==plated_building
			# Stores work without anyone, so they say nothing until they have a keeper.
			building_nodes[b.id].get_node("StaffLabel").visible=not plated and (staff.x>0 or b.under_construction or Definitions.keeper_slots(b.kind)==0)
			if building_nodes[b.id].has_node("RecipeProgressBar"):
				var meter:Node3D=building_nodes[b.id].get_node("RecipeProgressBar"); meter.visible=not plated
				# Above the bar on the screen, however steeply the camera looks down.
				var words:Label3D=building_nodes[b.id].get_node_or_null("StaffLabel")
				if words!=null: words.position.y=meter.position.y; words.offset.y=.45*meter.scale.y/words.pixel_size
			building_nodes[b.id].get_node("StaffLabel").text=("%d builders (%d working) · %.0f%%"%[staff.x,staff.y,state.recipe_progress(b)*100]) if b.under_construction else "%d assigned (%d working)"%[staff.x,staff.y]
		# A campfire still under construction has no model yet; get_meta() logs an error for a missing key even with a null default.
		if b.kind == "campfire" and building_nodes.has(b.id) and building_nodes[b.id].has_meta("campfire_model"):
			building_nodes[b.id].get_meta("campfire_model").set_burning(state.usable_building(b))

## What the bar over a building shows a picture of: the first thing its recipe makes.
static func _product(b) -> String:
	if b.under_construction: return ""
	var made:Array=Definitions.cached_recipe(b.kind,b.current_recipe).produces
	return "" if made.is_empty() else str(made[0].good)

## The crew of a burning Heat Source step from their stands on to its plot and pump the lever of the coal lift. This is only
## drawn: the simulation keeps them on their stands.
func _at_the_lever(node:Node3D,s) -> void:
	var post:={}; var place:Transform3D
	if s.working and not s.eating and s.workplace_id>=0 and building_nodes.has(s.workplace_id):
		var tunnel=building_nodes[s.workplace_id].find_child("DetailedSteel_heat_source",true,false)
		if tunnel!=null and tunnel.has_method("post") and tunnel.parts.HeatFire.visible:
			place=tunnel.global_transform
			var from:Vector3=place.affine_inverse()*s.position
			for i in 2:
				var stand:Vector3=tunnel.PIVOT+Vector3(1.7 if i==0 else -2.3,0,1.8)
				if Vector2(from.x-stand.x,from.z-stand.z).length()<.6: post=tunnel.post(i)
	var near:=move_toward(float(node.get_meta("post",0.)),0. if post.is_empty() else 1.,_frame_seconds/1.2)
	if post.is_empty():
		if near<=0. or s.moving: node.remove_meta("post"); return
		node.position=node.position.lerp(node.get_meta("post_at",node.position),near); node.set_meta("post",near); return
	node.set_meta("post",near)
	var at:Vector3=place*post.at; at.y=maxf(at.y,node.position.y); var facing:Vector3=place.basis*post.face
	node.set_meta("post_at",at); node.position=node.position.lerp(at,near); node.rotation.y=atan2(-facing.x,-facing.z)
	var waist:Node3D=node.get_node("Waist"); var arms:=[waist.get_node("LeftArm"),waist.get_node("RightArm")]
	if post.walk>0.:
		waist.rotation.x=0.
		var stride:=sin(post.walk*TAU/.8)*.55
		node.get_node("LeftLeg").rotation.x=stride; node.get_node("RightLeg").rotation.x=-stride; arms[0].rotation.x=-stride; arms[1].rotation.x=stride
	elif post.dig>=0.:
		var lift:=smoothstep(.2,.55,post.dig)*(1.-smoothstep(.8,1.,post.dig))
		waist.rotation.x=lerpf(-.62,-.08,lift)
		for arm in arms: arm.rotation.x=lerpf(.95,1.45,lift)
	else:
		# Both hands on the bar: bend with it as it goes down, reach as it comes up.
		var low:=clampf((1.25-post.hands)/.6,-1.,1.)
		waist.rotation.x=-.12-.42*maxf(0.,low)
		for arm in arms: arm.rotation.x=1.28-.38*low

func _animate_settler(node: Node3D, s) -> void:
	var waist: Node3D = node.get_node("Waist")
	var left_arm: Node3D = waist.get_node("LeftArm")
	var right_arm: Node3D = waist.get_node("RightArm")
	var left_leg: Node3D = node.get_node("LeftLeg")
	var right_leg: Node3D = node.get_node("RightLeg")
	waist.rotation.x = 0
	left_arm.rotation = Vector3.ZERO
	right_arm.rotation = Vector3.ZERO
	left_leg.rotation.x = 0
	right_leg.rotation.x = 0
	var moving:bool=s.moving if s is SnapshotRecord.Pose else not s.path.is_empty()
	if s.eating:
		left_arm.rotation.x = 1.9
		right_arm.rotation.x = 1.9
	elif moving:
		var swing = sin((s.animation_distance-Vector3(node.position.x,0,node.position.z).distance_to(s.position))*TAU/0.8) * 0.55
		left_leg.rotation.x = swing
		right_arm.rotation.x = swing
		right_leg.rotation.x = -swing
		left_arm.rotation.x = -swing
	elif s.working:
		var reach = sin(s.work_animation_time * TAU * 1.5) * 0.22
		waist.rotation.x = -0.25
		left_arm.rotation.x = 1.05 + reach
		right_arm.rotation.x = 1.05 - reach
	if s.pushing and s.driving:
		waist.rotation.x=0
		left_arm.rotation.x=.60
		right_arm.rotation.x=.60
		return
	if s.eating or (s.working and not moving): return
	if s.carried_amount > 0 and s.cargo_capacity() > 0 and CargoVisual.supports(s.carried_good):
		if s.carried_good in CargoVisual.MODELS:
			# Bring the palms together under the loose pieces.
			var grip := 0.48 if s.carried_good == "bottles" else 0.35
			left_arm.rotation = Vector3(1.16,0,grip)
			right_arm.rotation = Vector3(1.16,0,-grip)
		else:
			left_arm.rotation.x = 1.11
			right_arm.rotation.x = 1.11

func outline(root: Node3D, size: Vector2, color: Color) -> void:
	for child in root.get_children():
		root.remove_child(child)
		child.queue_free()
	for side in [-1, 1]:
		box(root, Vector3(size.x, 0.08, 0.09), Vector3(0, 0.1, side * size.y * 0.5), color)
		box(root, Vector3(0.09, 0.08, size.y), Vector3(side * size.x * 0.5, 0.1, 0), color)

func select_at(pos: Vector3, size: Vector2, building = null) -> void:
	selection.visible = true
	selection.position = pos
	if building != null and not building.under_construction and BridgeLayout.supports(building.kind):
		selection.position.y = 0
		BridgeView.outline(self,selection,building,CHOSEN,false)
		return
	selection.position.y=state.walking_surface_height(pos)
	if size.x<1.35: _ring(selection,size.x*0.62)
	else: outline(selection, size, CHOSEN)

## A person stands in a ring, not a square.
func _ring(root: Node3D,radius: float) -> void:
	for child in root.get_children():
		root.remove_child(child); child.queue_free()
	var node:=MeshInstance3D.new()
	var mesh:=TorusMesh.new()
	mesh.inner_radius=radius-0.07; mesh.outer_radius=radius+0.03; mesh.rings=40; mesh.ring_segments=6
	node.mesh=mesh; node.position.y=0.08; node.scale.y=0.5
	node.material_override=material(CHOSEN,true)
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(node)

func show_access_markers(building_id:int=-1) -> void:
	selected_access_building=building_id
	for id in building_nodes:
		building_nodes[id].get_node("AccessMarkers").visible=id==building_id

func show_preview(kind: String, tile: Vector2i, rotation: int, valid: bool) -> void:
	var b = BuildingData.new()
	b.kind = kind
	b.tile = tile
	b.quarter_turns = rotation
	if BridgeLayout.supports(kind):
		BridgeLayout.fit(state,b)
	preview.visible = true
	preview.position = b.world_position()
	preview.position.y=state.walking_surface_height(preview.position) if not BridgeLayout.supports(kind) else 0.0
	var color = Color("a2d2ac") if valid else Color("e88f7d")
	var graded := BridgeLayout.supports(kind)
	if graded: BridgeView.outline(self,preview,b,color,true)
	else: outline(preview, Vector2(b.footprint()) * 2, color)
	if not graded:
		var floor_mesh = box(preview, Vector3(b.footprint().x * 2, 0.05, b.footprint().y * 2), Vector3(0, 0.02, 0), color.darkened(0.15))
		floor_mesh.transparency = 0.45
	if preload("res://scripts/underground_fields.gd").supports(kind):
		preload("res://scripts/field_survey_view.gd").draw(state,preview,kind)
	if state.Industry.is_connectable(b): IndustrialView.port_markers(self,preview,b,preview.position,valid)
	if valid and (HeatChannel.gives(kind) or HeatChannel.takes(kind)):
		# The brick channels it would form.
		var pulse:=ShaderMaterial.new(); pulse.shader=IndustrialView.PortPulse; b.id=1<<40
		for route in HeatChannel.routes(state.buildings+[b],b.id):
			var channel:=HeatChannel.draw(route,preview.position.y,preview.position.y,pulse); channel.position-=preview.position; preview.add_child(channel)
	if preload("res://scripts/power_lines.gd").part_of(kind):
		# The cables it would string, before it is built.
		var ghost:=BuildingData.new(); ghost.id=1<<40; ghost.kind=kind; ghost.tile=b.tile; ghost.quarter_turns=b.quarter_turns
		var strung:=preload("res://scripts/power_line_view.gd").build(state.buildings+[ghost],state.terrain_heights,{},state.frontier.omitted_houses,ghost.id)
		strung.position=-preview.position; preview.add_child(strung)
	for entry in b.entry_tiles():
		var marker=box(preview,Vector3(1.8,0.035,1.8),Definitions.tile_center(entry)-preview.position+Vector3(0,state.walking_surface_height(Definitions.tile_center(entry))+0.035,0),color)
		marker.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for stand in b.work_tiles():
		var marker=box(preview,Vector3(1.1,0.035,1.1),Definitions.tile_center(stand)-preview.position+Vector3(0,state.walking_surface_height(Definitions.tile_center(stand))+0.04,0),Color("6daab8") if valid else color)
		marker.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

## A conveyor being laid: its real sections and bends, tinted, with an arrow on each the way goods will go.
func show_route(pieces: Array, valid: bool) -> void:
	const Runs:=preload("res://scripts/conveyor_runs.gd")
	const Route:=preload("res://scripts/conveyor_route.gd")
	for child in preview.get_children():
		preview.remove_child(child)
		child.queue_free()
	preview.visible=true
	preview.position=Vector3.ZERO
	var color:=Color("a2d2ac") if valid else Color("e88f7d")
	var tint:=StandardMaterial3D.new()
	tint.albedo_color=Color(color,.3); tint.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA; tint.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	var belts:Array[BuildingData]=[]
	for piece in pieces: belts.append(Route.data(piece)); belts[-1].id=belts.size()
	var parts:=Runs.survey(belts)
	for b in belts:
		var spot:=Node3D.new(); preview.add_child(spot)
		spot.position=b.world_position()
		spot.position.y=state.walking_surface_height(spot.position)
		var ground:=box(spot,Vector3(b.footprint().x*2,.05,b.footprint().y*2),Vector3(0,.02,0),color.darkened(.15))
		ground.transparency=.45
		ground.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var model:=Runs.model(b.kind,parts.get(b.id,"")); spot.add_child(model)
		model.rotation.y=-b.quarter_turns*PI/2
		for mesh in model.find_children("*","MeshInstance3D",true,false):
			if not str(mesh.name).ends_with("_medium"): mesh.hide(); continue
			mesh.material_overlay=tint; mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if preload("res://scripts/molten_channel.gd").is_channel(b.kind):
			for mesh in model.find_children("metal_*","MeshInstance3D",true,false): mesh.hide()
			continue # Level, so it runs whichever way the metal comes.
		if state.Industry.Gas.is_pipe(b.kind): continue
		if b.kind.ends_with("_corner"): continue
		var arrow:=MeshInstance3D.new(); var shape:=PrismMesh.new(); shape.size=Vector3(.5,.45,.02); arrow.mesh=shape
		arrow.material_override=material(Color("f4d99a")); arrow.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		arrow.position.y=.9; arrow.rotation=Vector3(PI/2,-b.quarter_turns*PI/2,0); spot.add_child(arrow)

	if not belts.is_empty() and state.Industry.Gas.is_pipe(belts[0].kind):
		var mine:=belts.map(func(b): return Rect2i(b.tile,b.footprint()))
		for b in belts: b.id=-b.id
		for dock in state.Industry.Gas.survey(state.buildings+belts).docks:
			if not mine.any(func(r): return r.has_point(dock.cell+dock.direction)): continue
			var climb:Dictionary=state.Industry.Gas.fitting(dock,site_height(state.get_building(dock.site_id)))
			if climb.is_empty(): continue
			var pipe:MeshInstance3D=state.Industry.SnapPipes.draw(climb); preview.add_child(pipe)
			pipe.material_overlay=tint; pipe.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

## Shows or hides every tree, with its shade on the ground and its picking.
func set_trees_shown(shown: bool) -> void:
	if shown==trees_shown: return
	trees_shown=shown
	map_layer.get_node("Terrain").horizon.scenery.set_trees_shown(shown)
	var changed:=Rect2i()
	for r in state.resources:
		if r.good!="wood" or not resource_nodes.has(r.id): continue
		var node: Node3D=resource_nodes[r.id]
		var tree: MeshInstance3D=node.get_child(0)
		tree.visible=shown
		var available: bool=node.get_meta("available",false)
		for body in node.find_children("*","StaticBody3D",true,false): body.collision_layer=1 if available and shown else 0
		var area: Rect2i=canopy.set_crown(r.id,CanopyMap.crown_of(tree),available and shown)
		if area.has_area(): changed=area if not changed.has_area() else changed.merge(area)
	if changed.has_area(): canopy.refresh(changed)

## A hall being drawn: low translucent walls on its outline, its doors marked in gold
## level with the ground, and a band of each port's class colour where one would pass
## through a wall.
func show_enclosure_preview(r: Rect2i, doors: Array, openings: Array, valid: bool) -> void:
	for child in preview.get_children():
		preview.remove_child(child)
		child.queue_free()
	preview.visible = true
	preview.position = Vector3.ZERO
	var color = Color("a2d2ac") if valid else Color("e88f7d")
	var marked: Dictionary = {}
	for d in doors: marked[Enclosures.edge_key(d[0], d[0] + d[1])] = "door"
	for o in openings: marked[Enclosures.edge_key(o.tile, o.tile + o.direction)] = o
	for edge in Enclosures.outline(r):
		var tile: Vector2i = edge[0]
		var out: Vector2i = edge[1]
		var centre: Vector3 = Definitions.tile_center(tile) + Vector3(out.x, 0, out.y)
		var ground: float = state.walking_surface_height(centre)
		var along: Vector3 = Vector3(2.0, 0, 0.22) if out.y != 0 else Vector3(0.22, 0, 2.0)
		var mark: Variant = marked.get(Enclosures.edge_key(tile, tile + out))
		var piece: MeshInstance3D
		if mark is String:
			piece = box(preview, along + Vector3.UP * 0.06, centre + Vector3.UP * (ground + 0.04), Color("f4d99a"))
		else:
			piece = box(preview, along + Vector3.UP * 1.2, centre + Vector3.UP * (ground + 0.6), color)
			piece.transparency = 0.45
			if mark is Dictionary:
				var band = box(preview, along * 1.02 + Vector3.UP * 0.5, centre + Vector3.UP * (ground + float(mark.height)), preload("res://scripts/style_tokens.gd").port_color(str(mark.transport)))
				band.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		piece.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

## A poster about to be hung: a translucent board where it would go.
func show_poster_preview(xform: Transform3D, valid: bool) -> void:
	for child in preview.get_children():
		preview.remove_child(child)
		child.queue_free()
	preview.visible = true
	preview.position = Vector3.ZERO
	var size: float = Enclosures.POSTER_SIZE
	var board := box(preview, Vector3(size, size, 0.12), Vector3.ZERO, Color("a2d2ac") if valid else Color("e88f7d"))
	board.transform = xform
	board.transparency = 0.35
	board.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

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
