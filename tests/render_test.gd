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

func capture(name: String) -> void:
	await process_frame
	await RenderingServer.frame_post_draw
	var error := root.get_texture().get_image().save_png("res://test-results/" + name + ".png")
	check(error == OK, "Screenshot saved: " + name)

func _run() -> void:
	DirAccess.make_dir_recursive_absolute("res://test-results")
	app = load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed = 0
	await process_frame
	await physics_frame
	await capture("01-overview")
	app.build_toggle.pressed.emit()
	check(app.build_panel.visible and not app.founders_panel.visible, "Build button opens left panel and hides roster")
	await process_frame
	await capture("05-build-panel")
	app.build_scroll.scroll_vertical = 2000
	await process_frame
	check(app.build_scroll.scroll_vertical > 0, "Building list scrolls to later entries")
	await capture("06-build-panel-bottom")
	app._set_build_panel(false)
	check(app.founders_panel.visible and not app.build_panel.visible, "Closing Build restores founders")
	# Exercise the same world click handlers and physics picking used by input.
	for record in [["tent", Vector2i(42, 40)], ["kiln", Vector2i(53, 42)], ["workshop", Vector2i(56, 49)], ["pump", Vector2i(61, 64)], ["boiler", Vector2i(55, 54)]]:
		if record[0] == "pump":
			var found: bool = false
			for y in range(60, 70):
				for x in range(60, 67):
					if app.state.placement_error("pump", Vector2i(x, y), 0).is_empty():
						record[1] = Vector2i(x, y)
						found = true
						break
				if found: break
			check(found, "A valid pump site exists near the pond")
		app._begin_build(record[0])
		var count: int = app.state.buildings.size()
		app._place_at(app.camera.unproject_position(Definitions.tile_center(record[1])))
		check(app.state.buildings.size() == count + 1, "Click places " + record[0])
	await physics_frame
	await physics_frame
	var first: SettlerData = app.state.settlers[0]
	app._pick(app.camera.unproject_position(first.position + Vector3(0, 1, 0)))
	check(app.selected_kind == "settler" and app.selected_id == first.id, "Physics click selects cuboid settler")
	app.happy_slider.value = -3
	app.health_slider.value = 8
	check(first.happiness == -3 and first.health == 8, "Inspector sliders edit underlying data")
	first.carried_amount = 1
	app.view.update_people()
	app._refresh_live_details()
	check(app.live_details.text.contains("0.2 m/s"), "Inspector displays carrying speed")
	await capture("02-settler-inspector")
	var kiln: BuildingData = app.state.buildings[1]
	app._pick(app.camera.unproject_position(kiln.world_position() + Vector3(0, 1, 0)))
	check(app.selected_kind == "building" and app.selected_id == kiln.id, "Physics click selects building")
	for child in app.inspector.get_children():
		if child is Button and child.text == "Assign next idle settler":
			child.pressed.emit()
	await process_frame
	check(first.workplace_id == kiln.id, "Inspector staffing button assigns settler")
	await capture("03-building-inspector")
	app._select("settler", first.id)
	app._context_order(app.camera.unproject_position(kiln.world_position() + Vector3(0, 1, 0)))
	check(first.workplace_id == kiln.id, "Right-click building assigns selected settler")
	app._context_order(app.camera.unproject_position(Definitions.tile_center(kiln.entrance_tile())))
	check(first.workplace_id == kiln.id, "Right-click near building assigns selected settler")
	var tree: Dictionary = app.state.resources[0]
	var original_target: Vector3 = app.camera_target
	var original_distance: float = app.distance
	app.camera_target = Definitions.tile_center(tree.tile)
	app.distance = 18
	app._update_camera()
	await physics_frame
	# Select its visible crown; an adjacent tree occludes the trunk from this angle.
	app._context_order(app.camera.unproject_position(Definitions.tile_center(tree.tile) + Vector3(0, 4.9, 0)))
	check(first.job == "wood" and first.preferred_resource_id == int(tree.id), "Right-click tree assigns that specific tree")
	app.camera_target = original_target
	app.distance = original_distance
	app._update_camera()
	app._context_order(app.camera.unproject_position(Definitions.tile_center(Vector2i(50, 56))))
	check(first.job == "Idle" and not first.path.is_empty(), "Right-click clear ground remains a move order")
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
	print("RENDER_TEST: %d failures; 7 screenshots captured" % failures)
	quit(1 if failures > 0 else 0)
