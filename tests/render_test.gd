extends SceneTree
## Runs the real 3D scene and UI with a graphical renderer, captures QA images.

var app: Node3D
var failures: int = 0

func _init() -> void:
	_run.call_deferred()

func check(value: bool, description: String) -> void:
	if not value:
		failures += 1
		push_error("UI FAIL: " + description)

func tree_contains_text(node: Node, needle: String) -> bool:
	if node is Label and needle in node.text:
		return true
	for child in node.get_children():
		if tree_contains_text(child, needle):
			return true
	return false

func capture(name: String) -> void:
	print("CAPTURE: ", name)
	await process_frame
	RenderingServer.force_draw(false)
	var error := root.get_texture().get_image().save_png("res://test-results/" + name + ".png")
	check(error == OK, "Screenshot saved: " + name)

func _run() -> void:
	DirAccess.make_dir_recursive_absolute("res://test-results")
	check(ProjectSettings.get_setting("display/window/size/viewport_width") == 1920, "Default viewport width is 1920")
	check(ProjectSettings.get_setting("display/window/size/viewport_height") == 1080, "Default viewport height is 1080")
	app = load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed = 0
	await process_frame
	await physics_frame
	check(app.ui.size == Vector2(1920, 1080), "HUD uses the 1920 × 1080 design viewport in fullscreen")
	check(app.top_bar.size.x < 960 and app.top_right.size.x < 960 and app.top_bar.position.x < 40 and app.top_right.get_global_rect().end.x > 1880, "Two corner clusters instead of a full-width top bar")
	check(app.top_bar.is_ancestor_of(app.metrics) and app.top_bar.is_ancestor_of(app.food_stat) and app.top_bar.is_ancestor_of(app.water_stat) and app.top_bar.is_ancestor_of(app.needs_stat), "Top left: people, food, water and other needs")
	check(app.top_right.is_ancestor_of(app.power_stat) and app.region_stat.text == "1/2" and app.top_right.is_ancestor_of(app.loyalty_stat) and app.top_right.is_ancestor_of(app.menu_button), "Top right: power, region control (home valley), loyalty and the menu")
	check(not tree_contains_text(app.top_bar, "WOOD") and not tree_contains_text(app.top_bar, "FOOD"), "The corners name no goods")
	check(not tree_contains_text(app.inspector, "PROTOTYPE RULES"), "Prototype rules block is removed")
	await capture("01-overview")
	app.food_button.pressed.emit()
	await process_frame
	check(app.food_popup.visible and app.food_popup.rows.has("cooked_mushrooms") and app.food_popup.rows.has("mushrooms"),"Resources panel exposes distinct raw and cooked foods")
	await capture("16-food-breakdown")
	app.food_popup.hide()
	var original_camera_target: Vector3 = app.camera_target
	var original_zoom: float = app.distance
	app.roster.buttons[app.simulation._world.settlers[0].id].pressed.emit()
	check(app.selected_kind == "settler" and app.selected_id == app.simulation._world.settlers[0].id and app.view.selection.visible, "Accordion entry selects the actual world settler")
	var needs_person: SettlerData=app.simulation._world.settlers[0]
	needs_person.food_seconds=8640
	needs_person.water_seconds=2160
	needs_person.sleep_seconds=8640
	app.simulation._world.Needs.advance(app.simulation._world,needs_person,0)
	app.simulation.publish()
	app._sync_snapshot()
	app._refresh_summary()
	app.simulation.publish()
	app._sync_snapshot()
	app._refresh_live_details()
	check("1 hungry" in app.food_stat.tooltip_text and "1 thirsty" in app.water_stat.tooltip_text and "1 tired" in app.needs_stat.tooltip_text and "0 afraid" in app.needs_stat.tooltip_text,"Corner hover text reflects need thresholds")
	check(is_equal_approx(app.component_sliders.food.value,0.1) and not app.component_sliders.food.editable,"Need meters reflect live timers")
	await capture("19-settler-needs")
	needs_person.food_seconds=86400
	needs_person.water_seconds=21600
	needs_person.sleep_seconds=86400
	app.simulation._world.Needs.advance(app.simulation._world,needs_person,0)
	app.roster.toggle.pressed.emit()
	check(not app.roster.entries.get_parent().visible, "Settlers accordion collapses")
	app.roster.toggle.pressed.emit()
	var pan := InputEventPanGesture.new()
	pan.delta = Vector2(2, 1)
	var before_pan: Vector3 = app.camera_target
	app._unhandled_input(pan)
	check(app.camera_target != before_pan, "Two-finger gesture pans camera")
	var magnify := InputEventMagnifyGesture.new()
	magnify.factor = 1.2
	var before_zoom: float = app.distance
	app._unhandled_input(magnify)
	check(app.distance < before_zoom, "Pinch gesture zooms camera")
	var before_yaw: float = app.yaw
	var before_tilt: float = app.tilt
	pan.shift_pressed = true
	app._unhandled_input(pan)
	check(app.yaw != before_yaw and app.tilt != before_tilt, "Shift-pan gesture orbits and tilts")
	app.yaw = before_yaw
	app.tilt = before_tilt
	app.camera_target = original_camera_target
	app.distance = original_zoom
	app._update_camera()
	for deposit in app.simulation._world.resources:
		if deposit.good == "coal":
			app.simulation.publish()
			app._sync_snapshot()
			app._context_order(app.camera.unproject_position(Definitions.tile_center(deposit.cell)))
			check(app.notice.text == "Our settlers don't know how to recover this. They might need better tools.", "Unsupported deposit explains missing recovery knowledge")
		if deposit.good == "berries":
			app.simulation.publish()
			app._sync_snapshot()
			app._select("resource", int(deposit.id))
			check(app.live_details.text.contains("80.00 units remaining") and app.live_details.text.contains("2.0 units / day"), "Deposit inspection shows quantity and daily replenishment")
			break
	app.selected_kind = ""
	app._show_overview()
	app._show_settlers_panel()
	app.build_toggle.pressed.emit()
	check(app.build_panel.visible and not app.founders_panel.visible, "Build button opens horizontal menu and hides roster")
	await process_frame
	await capture("05-build-panel")
	app.build_panel.get_node("BuildCatalogue").set_section("production")
	await process_frame
	await process_frame
	app.build_scroll.scroll_horizontal = 2000
	await process_frame
	check(app.build_scroll.scroll_horizontal > 0, "Building row scrolls sideways to later entries")
	await capture("06-build-panel-bottom")
	app._set_build_panel(false)
	check(app.founders_panel.visible and not app.build_panel.visible, "Closing Build restores founders")
	# Exercise the same world click handlers and physics picking used by input.
	for record in [["tent", Vector2i(42, 40)], ["kiln", Vector2i(53, 42)], ["workshop", Vector2i(56, 49)], ["pump", Vector2i(61, 64)], ["boiler", Vector2i(55, 54)], ["campfire", Vector2i(51, 43)], ["storage", Vector2i(70, 50)]]:
		if record[0] == "pump":
			var found: bool = false
			for y in range(60, 70):
				for x in range(60, 67):
					if app.simulation._world.placement_error("pump", Vector2i(x, y), 0).is_empty():
						record[1] = Vector2i(x, y)
						found = true
						break
				if found: break
			check(found, "A valid pump site exists near the pond")
		if record[0] in ["storage","boiler"]:
			var found: bool = false
			for y in range(35, 65):
				for x in range(35, 75):
					if app.simulation._world.placement_error(record[0], Vector2i(x, y), 0).is_empty():
						record[1] = Vector2i(x, y)
						found = true
						break
				if found: break
			check(found, "A valid "+record[0]+" site exists with clear entry and worker areas")
		app._begin_build(record[0])
		var count: int = app.simulation._world.buildings.size()
		app._place_at(app.camera.unproject_position(Definitions.tile_center(record[1])))
		check(app.simulation._world.buildings.size() == count + 1, "Click places " + record[0])
	await physics_frame
	await physics_frame
	var first: SettlerData = app.simulation._world.settlers[0]
	app._pick(app.camera.unproject_position(first.position + Vector3(0, 1, 0)))
	check(app.selected_kind == "settler" and app.selected_id == first.id, "Physics click selects cuboid settler")
	app.happy_slider.value = -3
	app.health_slider.value = 8
	check(first.happiness == -3 and first.health == 8, "Inspector sliders edit underlying data")
	first.carried_amount = 1
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	app.simulation.publish()
	app._sync_snapshot()
	app._refresh_live_details()
	check(app.settler_facts.walk.tooltip_text.contains("0.04 m/game-s"), "Inspector displays loaded in-game movement speed")
	await capture("02-settler-inspector")
	var kiln: BuildingData
	for building in app.simulation._world.buildings:
		if building.kind == "kiln": kiln = building
	app._pick(app.camera.unproject_position(kiln.world_position() + Vector3(0, 1, 0)))
	check(app.selected_kind == "building" and app.selected_id == kiln.id, "Physics click selects building")
	for child in app.inspector.get_children():
		if child is Button and child.text == "Assign next idle settler":
			child.pressed.emit()
	await process_frame
	check(first.workplace_id == kiln.id, "Inspector staffing button assigns settler")
	await capture("03-building-inspector")
	app.simulation.publish()
	app._sync_snapshot()
	app._select("settler", first.id)
	app.simulation.publish()
	app._sync_snapshot()
	app._context_order(app.camera.unproject_position(kiln.world_position() + Vector3(0, 1, 0)))
	check(first.workplace_id == kiln.id, "Right-click building assigns selected settler")
	app.simulation.publish()
	app._sync_snapshot()
	app._context_order(app.camera.unproject_position(Definitions.tile_center(kiln.entrance_tile())))
	check(first.workplace_id == kiln.id, "Right-click near building assigns selected settler")
	var tree: Dictionary = app.simulation._world.resources[0]
	var original_target: Vector3 = app.camera_target
	var original_distance: float = app.distance
	app.camera_target = Definitions.tile_center(tree.cell)
	app.distance = 18
	app._update_camera()
	await physics_frame
	# Find an exposed part of the new botanical mesh. The former solid-cone test
	# point can now be a crown gap or an adjacent tree's foreground foliage.
	var tree_screen: Variant = null
	for height in [3.0,4.0,5.0,6.0,7.0]:
		for offset in [Vector3.ZERO,Vector3.LEFT,Vector3.RIGHT,Vector3.FORWARD,Vector3.BACK]:
			var screen: Vector2 = app.camera.unproject_position(Definitions.tile_center(tree.cell)+Vector3.UP*height+offset)
			var ray_origin: Vector3 = app.camera.project_ray_origin(screen)
			var ray := PhysicsRayQueryParameters3D.create(ray_origin,ray_origin+app.camera.project_ray_normal(screen)*700)
			var hit: Dictionary = app.get_world_3d().direct_space_state.intersect_ray(ray)
			if not hit.is_empty() and hit.collider.get_meta("category","")=="resource" and int(hit.collider.get_meta("entity_id",-1))==int(tree.id):
				tree_screen = screen
				break
		if tree_screen != null: break
	check(tree_screen != null,"The intended tree has exposed pickable geometry")
	if tree_screen != null: app._context_order(tree_screen)
	check(first.job == "wood" and first.preferred_resource_id == int(tree.id), "Right-click tree assigns that specific tree")
	app.camera_target = original_target
	app.distance = original_distance
	app._update_camera()
	app.simulation.publish()
	app._sync_snapshot()
	app._context_order(app.camera.unproject_position(Definitions.tile_center(Vector2i(50, 56))))
	check(first.job == "Idle" and not first.path.is_empty(), "Right-click clear ground remains a move order")
	app.simulation.publish()
	app._sync_snapshot()
	app._context_order(app.camera.unproject_position(Definitions.tile_center(kiln.entrance_tile())), true)
	check(first.job == "Idle", "Shift-right-click forces movement near a workplace")
	app.log_panel.show()
	await create_timer(0.3).timeout
	check(app.log_text.text.contains("context_assignment"), "In-game log shows command diagnostics")
	await capture("07-debug-log")
	app.log_panel.hide()
	app.camera_target = Vector3(101, 0, 105)
	app.distance = 145
	app._update_camera()
	app.selected_kind = ""
	app.view.selection.visible = false
	app._show_overview()
	await capture("04-valley")
	await _test_rig_and_lighting()
	await _test_graph_and_research()
	await _test_oven_and_bridge()
	check(DebugLog.sink.pending.is_empty() and not DebugLog.tail().contains("engine_error"), "No engine errors during rendering")
	print("RENDER_TEST: %d failures; 17 screenshots captured" % failures)
	quit(1 if failures > 0 else 0)

func _test_oven_and_bridge() -> void:
	app._close_overlays()
	var bridge: BuildingData
	for building in app.simulation._world.buildings:
		if building.kind == "bridge_g2": bridge = building
	check(bridge != null, "Bridge is present in the rendered starting map")
	var person: SettlerData = app.simulation._world.settlers[0]
	person.path.clear()
	person.working = false
	person.position = Definitions.tile_center(Vector2i(21, 50))
	app.camera_target = bridge.world_position()
	app.distance = 27
	app.tilt = 0.9
	app.yaw = 0.4
	app._update_camera()
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_lighting(5)
	check(app.view.people_nodes[person.id].position.y > 0.2, "Settler stands on the bridge deck")
	await capture("13-river-bridge")
	app.simulation._world.research.record("wood",20)
	app.simulation._world.research.record("coal",10)
	app.simulation._world.research.record("clay", 10)
	var oven: BuildingData
	for y in range(38, 58):
		for x in range(60, 75):
			if app.simulation._world.placement_error("improvised_kitchen", Vector2i(x, y), 0, -1, true).is_empty():
				oven = app.simulation._world.place_building("improvised_kitchen", Vector2i(x, y), 0, true)
				break
		if oven != null: break
	check(oven != null, "Unlocked Improvised Kitchen can be placed")
	app.simulation.publish()
	app._sync_snapshot()
	app.view.refresh_buildings()
	app.simulation.publish()
	app._sync_snapshot()
	app._select("building", oven.id)
	var picker: OptionButton = app.inspector.get_node("RecipePicker")
	check(picker.item_count == 7, "Kitchen inspector exposes six meals and butchery")
	picker.select(2)
	picker.item_selected.emit(2)
	check(oven.current_recipe == "cook_fish", "Choosing a cooking recipe changes the actual building")
	app._focus_selected()
	app._update_camera()
	await capture("14-oven")
	app._toggle_overlay("goods")
	app.goods_graph.focus_good("cooked_meat")
	await process_frame
	check(app.goods_graph.nodes.has("input:meat") and app.goods_graph.nodes.has("recipe:cook_meat"), "Cooked meat graph connects wild game through the Improvised Kitchen recipe")
	await capture("15-cooked-meat-graph")
	app._close_overlays()

func _test_graph_and_research() -> void:
	check(app.camera.get_parent() == app.camera_controller, "Camera is owned by the separate controller")
	check(app.view.map_layer.has_node("Terrain/Ground") and app.view.map_layer.has_node("Terrain/Water") and app.view.map_layer.has_node("Deposits"), "Map layer owns terrain, water and deposits")
	app._toggle_overlay("goods")
	await process_frame
	check(app.goods_graph.nodes.size() == Definitions.GOODS.size(), "Overview includes every catalog good, including isolated goods")
	check(["clay", "brick"] in app.goods_graph.edges and ["water", "hot_water"] in app.goods_graph.edges, "Overview connects recipe inputs to outputs")
	check(app.camera_controller.input_blocked, "Graph blocks world camera input")
	await capture("10-goods-overview")
	app.goods_graph.focus_good("brick")
	await process_frame
	check(app.goods_graph.nodes.has("recipe:kiln") and app.goods_graph.nodes.has("input:wood") and app.goods_graph.nodes.has("input:clay"), "Focus includes producing recipe and all inputs")
	await capture("11-goods-focused")
	var alternate: Dictionary = Definitions.RECIPES.kiln.duplicate(true)
	alternate.consumes = [{"good": "coal", "min_grade": 2, "qty": 1}]
	Definitions.RECIPES["alternate_kiln"] = alternate
	app.goods_graph.focus_good("brick")
	check(app.goods_graph.nodes.has("recipe:alternate_kiln") and app.goods_graph.nodes.has("recipe:kiln"), "Focused graph enumerates alternate producing recipes")
	Definitions.RECIPES.erase("alternate_kiln")
	app._close_overlays()
	var event := InputEventKey.new()
	event.physical_keycode = KEY_T
	event.pressed = true
	app._input(event)
	check(app.research_panel.visible and not app.goods_graph.visible, "T opens research")
	app.simulation._world.research.record("wood", 17)
	app.simulation.publish()
	app._sync_snapshot()
	app.research_panel.refresh()
	check(app.research_panel.labels.coal_mining.text.contains("17 / 20"), "Research panel shows milestone progress")
	await capture("12-research")
	app._input(event)
	check(not app.research_panel.visible and not app.camera_controller.input_blocked, "T closes research and restores camera input")

func _test_rig_and_lighting() -> void:
	var s: SettlerData = app.simulation._world.settlers[0]
	var rig: Node3D = app.view.people_nodes[s.id]
	check(rig.get_node("Waist/Head").mesh is BoxMesh, "Settler has a cuboid head")
	for path in ["Waist/LeftArm/Hand", "Waist/RightArm/Hand", "LeftLeg/Foot", "RightLeg/Foot"]:
		check(rig.get_node(path).mesh is BoxMesh, "Cuboid limb exists: " + path)
	s.eating = false
	s.working = false
	var previous_amount := s.carried_amount
	s.carried_amount = 0
	s.path = PackedVector3Array([s.position + Vector3(0, 0, 5)])
	s.animation_distance = 0.2
	app.view._animate_settler(rig, s)
	var left_leg: Node3D = rig.get_node("LeftLeg")
	var right_leg: Node3D = rig.get_node("RightLeg")
	var left_arm: Node3D = rig.get_node("Waist/LeftArm")
	var right_arm: Node3D = rig.get_node("Waist/RightArm")
	check(left_leg.rotation.x > 0 and is_equal_approx(left_leg.rotation.x, right_arm.rotation.x), "Left foot advances with right hand")
	check(right_leg.rotation.x < 0 and is_equal_approx(right_leg.rotation.x, left_arm.rotation.x), "Opposite limbs move back together")
	s.animation_distance = 0.6
	app.view._animate_settler(rig, s)
	check(right_leg.rotation.x > 0 and is_equal_approx(right_leg.rotation.x, left_arm.rotation.x), "Next half-stride advances right foot and left hand")
	s.path.clear()
	s.carried_amount = previous_amount
	s.working = true
	s.work_animation_time = 0.15
	app.view._animate_settler(rig, s)
	check(rig.get_node("Waist").rotation.x < 0 and left_arm.rotation.x > 0.5 and right_arm.rotation.x > 0.5, "Working bends at waist and reaches forward")
	var old_arm_angle := left_arm.rotation.x
	s.work_animation_time += 0.2
	app.view._animate_settler(rig, s)
	check(not is_equal_approx(left_arm.rotation.x, old_arm_angle), "Working hands animate over time")
	app.simulation._world.elapsed = 0
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_lighting(1)
	var night: float = app.view.daylight
	app.simulation._world.elapsed = 12 * Definitions.SECONDS_PER_HOUR
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_lighting(1)
	check(app.view.daylight > night, "1x changes lighting between midnight and noon")
	app.simulation._world.elapsed = 0
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_lighting(2)
	check(is_equal_approx(app.view.daylight, night), "2x also shows night")
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_lighting(5)
	check(app.view.daylight == 1, "5x uses steady daylight")
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_lighting(4)
	check(app.view.daylight == 1, "Any speed above 2x uses steady daylight")
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_lighting(0)
	check(app.view.daylight == 1, "Pause preserves lighting")
	var fire: BuildingData
	for building in app.simulation._world.buildings:
		if building.kind == "campfire": fire = building
	check(fire.kind == "campfire", "Campfire was placed through the Build UI")
	var flame: Node3D = app.view.building_nodes[fire.id].find_child("Flame", true, false)
	fire.enabled = false
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	check(not flame.visible, "Disabled campfire extinguishes visually")
	fire.enabled = true
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	check(flame.visible, "Enabled campfire has a visible flame")
	# Verify the three requested load silhouettes and persistent ground piles.
	s.carried_good = "wood"
	s.carried_amount = 3
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	var carried: Node3D = app.view.people_nodes[s.id].get_node("CarryVisual")
	check(carried.has_node("LooseCargo") and carried.get_node("LooseCargo").get_child(0).scene_file_path == "res://assets/goods/props/loose_wood.glb", "Wood travels as three loose logs")
	s.carried_good = "berries"
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	check(carried.get_child_count() == 5 and carried.get_child(0).mesh is SphereMesh, "Food load is five red balls")
	s.carried_good = "water"
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	check(carried.get_child_count() == 3 and carried.get_child(2).mesh is TorusMesh, "Water load has a brown open rim and cyan fill")
	app.simulation._world.drop_goods("wood", 3, fire.tile + Vector2i(-2, 0))
	app.simulation._world.drop_goods("berries", 3, fire.tile + Vector2i(0, -2))
	app.simulation._world.drop_goods("water", 3, fire.tile + Vector2i(2, 0))
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	check(app.view.ground_good_nodes.size() == app.simulation._world.ground_goods.size(), "Wood, food, water and the NW cache render")
	# Stage a close view showing a walking pose beside a working pose.
	s.position = fire.world_position() + Vector3(-1.8, 0, 2.3)
	s.carried_amount = 0
	s.working = false
	s.path = PackedVector3Array([s.position + Vector3(0, 0, 5)])
	s.animation_distance = 0.2
	var worker: SettlerData = app.simulation._world.settlers[1]
	worker.position = fire.world_position() + Vector3(1.8, 0, 2.3)
	worker.path.clear()
	worker.eating = false
	worker.working = true
	worker.workplace_id = fire.id
	worker.work_animation_time = 0.15
	app.camera_target = fire.world_position() + Vector3(0, 0.8, 1.3)
	app.distance = 11
	app.yaw = 0.4
	app.tilt = 0.6
	app._update_camera()
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	await capture("08-settler-limbs-and-campfire")
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_lighting(1)
	await capture("09-campfire-night")
