extends SceneTree

const Mine := preload("res://scripts/mine_control.gd")
const Menu := preload("res://scripts/build_catalog.gd")
var failures := 0

func check(ok: bool, label: String) -> void:
	if not ok:
		failures += 1
		push_error(label)

func _init() -> void:
	run.call_deferred()

func run() -> void:
	for kind in ["mine_control_g1","mine_control_g2","mine_control_g3","mine_control_g4"]:
		check_grade(kind)
	print("Mine Control G1–G4 placement, save records and foundations: ", failures, " failures")
	quit(1 if failures else 0)

func check_grade(kind: String) -> void:
	var stairs_expected := kind in ["mine_control_g2","mine_control_g3"]
	var office := kind != "mine_control_g1"
	var state := WorldState.new()
	var tile := Vector2i(30, 30)
	check(kind in Menu.grouped_buildings().extraction, "Missing build option")
	var building := state.place_building(kind, tile, 0, true)
	if building == null:
		check(false,"Could not place "+kind+" on flat ground")
		return
	check(building.footprint() == (Vector2i(10,15) if kind=="mine_control_g4" else Vector2i(8,8) if kind=="mine_control_g3" else Vector2i(6,6) if office else Vector2i(4,4)), "Unexpected "+kind+" footprint")
	var restored := BuildingData.from_dict(building.to_dict())
	check(restored.kind == kind and restored.tile == tile, "Save round trip lost office")
	var flat := Mine.site(state.terrain_heights, building)
	var flat_model := Mine.create(state.terrain_heights, building, flat)
	check(flat_model.get_node("FlatFeet").visible and not flat_model.get_node("SlopeDeck").visible, "Flat foundation")
	if stairs_expected:
		check(not flat_model.get_node("SlopeStairs").visible, "Flat plot showed hillside steps")
	var flat_foundation_surfaces: int = flat_model.get_node("SlopeDeck").mesh.get_surface_count()
	flat_model.free()
	for x in range(-2, 18):
		for z in range(-2, 18):
			state.terrain_heights[tile+Vector2i(x,z)] = clampf(x*0.30 if office else 1.5-x*0.5, 0, 1.5)
	var site := Mine.site(state.terrain_heights, building)
	check(site.slope and site.error.is_empty(), "Uphill landing should fit")
	check(state.placement_error(kind,tile,0,building.id,true).is_empty(), "Placement rejected aligned hill")
	check(not state.placement_error(kind,tile,2,building.id,true).is_empty(), "Downhill entrance should fail")
	var snapshot := WorldSnapshot.new(state,state.navigation)
	var record = snapshot.get_building(building.id)
	var model := Mine.create(snapshot.terrain_heights, record, Mine.site(snapshot.terrain_heights, record))
	check(model.get_node("Dispatch").visible and model.get_node("SlopeDeck").visible and not model.get_node("FlatFeet").visible, "Hillside foundation")
	if kind=="mine_control_g4":
		check(model.get_node("SlopeDeck").mesh.get_surface_count() == flat_foundation_surfaces, "G4 foundation lost its imported surfaces")
	else:
		check(model.get_node("SlopeDeck").mesh.get_surface_count() == (3 if kind=="mine_control_g3" else 2), "Foundation lost its surfaces")
	if stairs_expected:
		var stairs: MeshInstance3D = model.get_node("SlopeStairs")
		check(stairs.visible and stairs.mesh is ArrayMesh, "Hillside stairs unavailable")
		var authored: Node3D = (Mine.G3 if kind=="mine_control_g3" else Mine.G2).instantiate()
		var source: Mesh = authored.get_node("SlopeStairs").mesh
		authored.free()
		var original: Array = source.surface_get_arrays(0)
		var actual: Array = stairs.mesh.surface_get_arrays(0)
		var weights: PackedVector2Array = original[Mesh.ARRAY_TEX_UV2]
		var minimum := 1.0
		var maximum := 0.0
		var greatest_movement := 0.0
		for i in weights.size():
			minimum = minf(minimum,weights[i].x)
			maximum = maxf(maximum,weights[i].x)
			var delta: float = absf(actual[Mesh.ARRAY_VERTEX][i].y-original[Mesh.ARRAY_VERTEX][i].y)
			greatest_movement = maxf(greatest_movement,delta)
			if weights[i].x < 0.001:
				check(delta < .005, "Stair landing moved away from the apron")
		check(minimum<.01 and maximum>.85 and greatest_movement>.01,"Stair rise was not fitted")
	model.free()
	for rotation in range(4):
		building.quarter_turns = rotation
		if kind=="mine_control_g4":
			check(building.footprint()==(Vector2i(10,15) if rotation%2==0 else Vector2i(15,10)), "G4 rotated plot")
			var graded := {}
			var center: Vector3 = building.world_position()
			var turn := -rotation*PI*.5
			for x in range(-3,18):
				for z in range(-3,18):
					var cell := tile+Vector2i(x,z)
					var local := (Definitions.tile_center(cell)-center).rotated(Vector3.UP,-turn)
					graded[cell] = clampf((local.x+8.0)*.13,0,2)
			check(Mine.site(graded,building).error.is_empty(), "G4 rotated uphill approach")
			var obstruction := Definitions.world_tile(center+Vector3(8,0,-13).rotated(Vector3.UP,turn))
			graded[obstruction]=6.0
			check(not Mine.site(graded,building).error.is_empty(), "G4 missed terrain near far corner")
		check(not Rect2i(tile,building.footprint()).has_point(building.entrance_tile()), "Entrance inside footprint")
	state.terrain_heights[tile+Vector2i(2,2)] = 4.0
	check(not Mine.site(state.terrain_heights,building).error.is_empty(), "Excessive grade accepted")
