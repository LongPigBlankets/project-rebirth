extends SceneTree
## The furnaces of all three grades must meet the Ventilation of each grade at their air port.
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
		w.resources.clear()
		for f in ["furnace", "furnace_g2", "furnace_g3"]:
			for v in ["rudimentary_ventilation", "ventilation_g2", "ventilation_g3"]:
				w.buildings.clear()
				w.rebuild_navigation()
				var label: String = "%s + %s rotation %d" % [f, v, turn]
				var furnace := w.place_building(f, Vector2i(66, 114), turn, true)
				expect(furnace != null, label + " furnace placement")
				if furnace == null: continue
				var air: Dictionary = Modules.ports(furnace).filter(func(p): return p.id=="air")[0]
				# The grade 1 blows out of its east side, the later ones out of their west side.
				var first: bool = v == "rudimentary_ventilation"
				# Turned so that its outlet looks into the furnace's air port, whichever side that is on.
				var way: int = range(4).filter(func(q): return Modules.rotate(Vector2i.RIGHT if first else Vector2i.LEFT, q) == -air.direction)[0]
				var tile: Vector2i = air.cell + air.direction - (Modules.rotate(Vector2i(9, 5), way, Vector2i(10, 10)) if first else Modules.rotate(Vector2i(0, 1), way, Vector2i(3, 3)))
				var vent := w.place_building(v, tile, way, true)
				expect(vent != null, label + " ventilation placement: " + w.placement_error(v, tile, way, -1, true))
				if vent == null: continue
				var outlet: Dictionary = Modules.ports(vent).filter(func(p): return p.transport=="exhaust")[0]
				var stack_tile: Vector2i = outlet.cell + outlet.direction - Modules.rotate(Vector2i(1, 2), way, Vector2i(3, 3))
				var stack := w.place_building("exhaust_tower", stack_tile, way, true)
				expect(stack != null, label + " stack placement: " + w.placement_error("exhaust_tower", stack_tile, way, -1, true))
				w.industry.rebuild(w)
				expect(w.industry.connected(w, furnace, "air") == vent and w.industry.connected(w, vent, "air") == furnace, label + " air dock")
				expect(stack != null and w.industry.connected(w, vent, "exhaust") == stack, label + " exhaust dock")
				for b in [vent, furnace]:
					var saved := BuildingData.from_dict(JSON.parse_string(JSON.stringify(b.to_dict())))
					expect(saved.kind == b.kind and saved.footprint() == b.footprint() and saved.tile == b.tile and saved.quarter_turns == b.quarter_turns, label + " round trip")
	print("VENTILATION_FURNACE_GRADES_TEST: %d checks, %d failures" % [checks, failures])
	quit(1 if failures else 0)
