extends SceneTree
## The three furnace footprints must all meet the same west-facing ventilation dock.
const Modules = preload("res://scripts/industrial_modules.gd")
const Factory = preload("res://scripts/power_factory.gd")
const Routes = preload("res://scripts/module_routes.gd")
const Menu = preload("res://scripts/build_catalog.gd")
const Contract = preload("res://scripts/asset_contract.gd")
var failures := 0
var checks := 0

func expect(ok: bool, label: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		push_error(label)

func _init() -> void:
	var groups := Menu.grouped_buildings()
	for kind in ["ventilation_g2", "ventilation_g3", "furnace_g2", "furnace_g3"]:
		var row := Routes.row(kind)
		expect(groups.production.count(kind) == 1, kind + " in Production")
		var model := Factory.create(kind)
		expect(model != null and model.scene_file_path == row.asset, kind + " scene")
		if model == null: continue
		var meshes := model.find_children("*", "MeshInstance3D", true, false)
		print("MODELS ", kind, " ", meshes.size())
		for level in ["near", "medium", "far"]:
			expect(not model.find_children("*_" + level, "MeshInstance3D", true, false).is_empty(), kind + " " + level)
		for port in row.ports:
			var marker := model.find_child("Port_" + port.id, true, false) as Node3D
			expect(marker != null and marker.position.distance_to(Contract.position(port, row.footprint)) < 0.01, kind + " " + port.id)
		model.free()

	for turn in 4:
		var w := WorldState.new()
		w.research.cheat_unlock_all = true
		w.needs_enabled = false
		for f in ["furnace", "furnace_g2", "furnace_g3"]:
			for v in ["rudimentary_ventilation", "ventilation_g2", "ventilation_g3"]:
				w.buildings.clear()
				w.rebuild_navigation()
				var label: String = "%s + %s rotation %d" % [f, v, turn]
				var furnace := w.place_building(f, Vector2i(40, 30), turn, true)
				expect(furnace != null, label + " furnace placement")
				if furnace == null: continue
				var air: Dictionary = Modules.ports(furnace)[0]
				var tile: Vector2i = air.cell + air.direction - Modules.rotate(Vector2i(0, 1), turn, Vector2i(3, 3))
				var vent := w.place_building(v, tile, turn, true)
				expect(vent != null, label + " ventilation placement")
				if vent == null: continue
				var outlet: Dictionary = Modules.ports(vent)[1]
				var stack_tile: Vector2i = outlet.cell + outlet.direction - Modules.rotate(Vector2i(1, 2), turn, Vector2i(3, 3))
				var stack := w.place_building("exhaust_tower", stack_tile, turn, true)
				expect(stack != null, label + " stack placement")
				w.industry.rebuild(w)
				expect(w.industry.connected(w, furnace, "air") == vent and w.industry.connected(w, vent, "air") == furnace, label + " air dock")
				expect(stack != null and w.industry.connected(w, vent, "exhaust") == stack, label + " exhaust dock")
				for b in [vent, furnace]:
					var saved := BuildingData.from_dict(JSON.parse_string(JSON.stringify(b.to_dict())))
					expect(saved.kind == b.kind and saved.footprint() == b.footprint() and saved.tile == b.tile and saved.quarter_turns == turn, label + " round trip")
	print("VENTILATION_FURNACE_GRADES_TEST: %d checks, %d failures" % [checks, failures])
	quit(1 if failures else 0)
