extends SceneTree

var failures := 0
var checks := 0
func expect(ok: bool,label: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		push_error(label)

func _init() -> void:
	run.call_deferred()

func run() -> void:
	var w := WorldState.new()
	w.needs_enabled = false
	var view := WorldView.new()
	var map := Node3D.new()
	view.map_layer = map
	var terrain := Node3D.new()
	terrain.name = "Terrain"
	map.add_child(terrain)
	var ground := MeshInstance3D.new()
	ground.name = "Ground"
	ground.material_override = ShaderMaterial.new()
	ground.material_override.shader = preload("res://shaders/ground.gdshader")
	terrain.add_child(ground)
	var meadow := MultiMeshInstance3D.new()
	meadow.name = "MeadowTufts"
	meadow.material_override = ShaderMaterial.new()
	meadow.material_override.shader = preload("res://shaders/meadow.gdshader")
	terrain.add_child(meadow)
	view.state = WorldSnapshot.new(w)
	for rotation in 4:
		var b := BuildingData.new()
		b.kind = "fortification"
		b.tile = Vector2i(20,20)
		b.quarter_turns = rotation
		var axis:Vector2i = [Vector2i.RIGHT,Vector2i.DOWN,Vector2i.LEFT,Vector2i.UP][rotation]
		for mask in 4:
			var walls := {}
			for side in [-1,1]:
				if (mask & (1 if side < 0 else 2)) != 0:
					var other := BuildingData.new()
					other.kind = b.kind
					other.quarter_turns = (rotation + 2) % 4
					other.tile = b.tile + side * axis
					walls[other.tile] = SnapshotRecord.new(other)
			var root3d := Node3D.new()
			preload("res://scripts/defence_view.gd").build(view,root3d,SnapshotRecord.new(b),0,0,walls)
			var model := root3d.get_child(0)
			if not model.has_node("CrestGrass"):
				expect(false, "Completed rampart is dressed from its snapshot")
				root3d.free()
				continue
			expect(model.get_node("Embankment").material_override == ground.material_override, "Uses live ground material")
			expect(model.get_node("CrestGrass").material_override == meadow.material_override, "Uses native meadow tufts")
			for part in [model.get_node("Embankment"),model.get_node("Revetment")]:
				expect(part.get_blend_shape_value(part.find_blend_shape_by_name("SlopeLeft")) == float((mask & 1) == 0), "Left end state")
				expect(part.get_blend_shape_value(part.find_blend_shape_by_name("SlopeRight")) == float((mask & 2) == 0), "Right end state")
			root3d.free()
	map.free()
	view.operations.free()
	view.free()
	print("RAMPART END AND MATERIAL TEST: %s checks, %s failures" % [checks, failures])
	quit(1 if failures else 0)
