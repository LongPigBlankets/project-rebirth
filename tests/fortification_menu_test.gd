extends SceneTree
## Exercise the playable scene, including the transition from work site to model.
const KINDS := ["fortification", "fortification_g2", "fortification_g2_long", "fortification_g3",
	"fortification_g3_tower", "fortification_g4", "fortification_g4_tower"]
var failures := 0
var checks := 0

func expect(ok: bool, label: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		push_error(label)

func _init() -> void:
	run.call_deferred()

func run() -> void:
	var app = load(ProjectSettings.get_setting("application/run/main_scene")).instantiate()
	root.add_child(app)
	app.speed = 0
	app.set_process(false)
	app.set_physics_process(false)
	var world: WorldState = app.simulation._world
	world.stock.wood = 100
	world.stock.brick = 100
	var area := Rect2i(20, 21, 37, 20)
	for r in world.resources:
		if area.has_point(r.cell):
			r.quantity = 0
			r.exhausted = true
	for y in range(area.position.y, area.end.y):
		for x in range(area.position.x, area.end.x):
			world.terrain_heights.erase(Vector2i(x, y))
			world.water_tiles.erase(Vector2i(x, y))
	world.rebuild_navigation()
	app.simulation.publish()
	app._sync_snapshot()
	app._set_build_panel(true)
	var menu = app.build_panel.get_node("BuildCatalogue")
	menu.sections.defence.header.pressed.emit()
	expect(menu.active_section == "defence", "Defence section opens")
	for i in KINDS.size():
		var kind: String = KINDS[i]
		menu.place_buttons[kind].pressed.emit()
		expect(app.build_kind == kind, kind+" selects the correct building")
		var tile := Vector2i(23 + 8 * (i % 4), 24 + 9 * (i / 4))
		var args := {"kind": app.build_kind, "tile": tile, "rotation": 0}
		var result: Dictionary = app._command("place_building", args)
		expect(result.ok, kind+" places through normal construction")
		if not result.ok:
			print(app.state.placement_error(kind, tile, 0))
			continue
		var b := world.get_building(result.id)
		app.view.refresh_buildings()
		expect(b.under_construction, kind+" starts as a construction site")
		for j in 2:
			var worker = world.settlers[j]
			worker.position = Definitions.tile_center(b.work_tiles()[j])
			expect(world.assign(worker, "Work", b.id), kind+" accepts builder")
			worker.position = Definitions.tile_center(worker.work_tile)
		world.Construction.tick(world, b, world.Construction.duration(kind))
		app.simulation.publish()
		app._sync_snapshot()
		app.view.update_people(0)
		var visual: Node3D = app.view.building_nodes[b.id].get_child(0)
		expect(visual.get_child(0).scene_file_path == Definitions.BUILDING_TYPES[kind].asset,
			kind+" replaces the site with its installed model")
		app._select("building", b.id)
		var g4 := kind.begins_with("fortification_g4")
		expect(app.inspector.has_node("TurretAction") == g4, kind+" shows the right inspector")
		if not g4: continue
		for expected in ["AutomatedTurret", "Vacant"]:
			app.inspector.get_node("TurretAction").pressed.emit()
			app.view.update_people(0)
			expect(visual.get_node("TurretSlot").has_node(expected), kind+" displays "+expected)
	print("FORTIFICATION MENU: %d checks, %d failures" % [checks, failures])
	app.queue_free()
	await process_frame
	quit(1 if failures else 0)
