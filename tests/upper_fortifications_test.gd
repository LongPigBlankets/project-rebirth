extends SceneTree

const Menu = preload("res://scripts/build_catalog.gd")
var checks := 0
var failures := 0

func expect(ok: bool, label: String) -> void:
	checks += 1
	if not ok:
		push_error(label)
		failures += 1

func _init() -> void:
	run.call_deferred()

func run() -> void:
	var w := WorldState.new()
	w.needs_enabled = false
	var kinds := ["fortification_g3", "fortification_g3_tower", "fortification_g4", "fortification_g4_tower"]
	var session := SimulationSession.new(w)
	var menu: Array = Menu.grouped_buildings().defence
	var cursor := Vector2i(20,20)
	w.stock.wood = 100
	w.stock.brick = 100
	for i in kinds.size():
		var kind: String = kinds[i]
		expect(menu.count(kind) == 1, kind+" appears once in Defence")
		var b := w.place_building(kind, cursor, i)
		expect(b != null, kind+" placed in the wall line")
		if b == null: continue
		expect(b.under_construction and b.work_tiles().size() == 2, kind+" has two builder stands")
		var request := {"building": b.id}
		expect(not session.submit("place_turret", request).ok, kind+" has no slot during construction")
		b.under_construction = false
		expect(not w.walkable(cursor) and b.entry_tiles().is_empty(), kind+" occupies tiles with no entry apron")
		expect(w.support.building_tick(w,b) and b.status.contains("300 HP"),kind+" is an intact barrier")
		var restored := BuildingData.from_dict(b.to_dict())
		expect(restored.kind == kind and restored.footprint() == b.footprint() and restored.quarter_turns == b.quarter_turns, kind+" round-trips a save")
		var root3d := Node3D.new()
		var view := WorldView.new()
		preload("res://scripts/defence_view.gd").build(view,root3d,b,0,0)
		var model := root3d.get_child(0) as Node3D
		expect(model.scene_file_path == Definitions.BUILDING_TYPES[kind].asset,kind+" mounts its catalogue model")
		var mesh := model if model is MeshInstance3D else model.find_children("*","MeshInstance3D",true,false)[0] as Node3D
		var bounds: AABB = mesh.get_aabb()
		expect(abs(bounds.end.y-float(Definitions.FORTIFICATION_HEIGHTS[kind]))<.15,kind+" picking height matches silhouette")
		var size: Vector2i = Definitions.BUILDINGS[kind].size
		expect(size == Vector2i(8, 3), kind+" tower and plain variants share a footprint")
		var limit := Vector2(size) * Definitions.TILE_SIZE / 2
		expect(bounds.position.x >= -limit.x - .01 and bounds.end.x <= limit.x + .01
			and bounds.position.z >= -limit.y - .01 and bounds.end.z <= limit.y + .01,
			kind+" mesh fits unrotated footprint")
		var slot := root3d.get_node_or_null("TurretSlot")
		if kind in ["fortification_g4", "fortification_g4_tower"]:
			expect(slot != null and slot.has_node("Vacant"), kind+" starts with one empty slot")
			expect(session.submit("place_turret", request).ok, kind+" accepts a turret")
			expect(not session.submit("place_turret", request).ok, kind+" rejects a duplicate")
			var snapshot = session.snapshot.get_building(b.id)
			slot.sync(view, snapshot)
			expect(slot.has_node("AutomatedTurret") and not slot.has_node("Vacant"), kind+" shows its occupant")
			var saved := BuildingData.from_dict(JSON.parse_string(JSON.stringify(b.to_dict())))
			expect(saved.stats.get("automated_turret") == true, kind+" saves its occupant")
			expect(session.submit("remove_turret", request).ok, kind+" frees its slot")
			expect(not session.submit("remove_turret", request).ok, kind+" cannot remove twice")
			slot.sync(view, session.snapshot.get_building(b.id))
			expect(slot.has_node("Vacant") and not slot.has_node("AutomatedTurret"), kind+" shows the empty pad again")
			expect(session.submit("place_turret", request).ok, kind+" can reuse its slot")
			expect(w.buildings.size() == i+1, kind+" uses no extra building")
		else:
			expect(slot == null and not session.submit("place_turret", request).ok, kind+" has no turret slot")
		root3d.free()
		view.operations.free()
		view.free()
		cursor += Vector2i(b.footprint().x,0)
	print("FORTIFICATION TEST: %d checks, %d failures" % [checks,failures])
	quit(1 if failures else 0)
