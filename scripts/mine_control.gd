extends RefCounted

const G4 := preload("res://assets/buildings/mine_control/mine_control_g4.glb")
const G3 := preload("res://assets/buildings/mine_control/mine_control_g3.glb")
const G2 := preload("res://assets/buildings/mine_control/mine_control_g2.glb")
const MODEL := preload("res://assets/buildings/mine_control/mine_control_g1.glb")
const Elevation := preload("res://scripts/terrain_elevation.gd")

static func site(heights: Dictionary, building) -> Dictionary:
	if building.kind == "mine_control_g4":
		return fleet_site(heights, building)
	var center: Vector3 = building.world_position()
	var low := INF
	var high := -INF
	# Include the terrain cell centres as well as the edge of the placement.
	var office: bool = building.kind != "mine_control_g1"
	var samples := [-6,-5,-3,-1,1,3,5,6] if office else [-4,-3,-1,1,3,4]
	if building.kind == "mine_control_g3":
		samples = [-7.5,-7,-5,-3,-1,1,3,5,7,7.5]
	for x in samples:
		for z in samples:
			var height := Elevation.height_at(heights, center + Vector3(x, 0, z))
			low = minf(low, height)
			high = maxf(high, height)
	var turn: float = -building.quarter_turns * PI * 0.5
	var error := ""
	var max_relief := 3.2 if building.kind == "mine_control_g3" else 2.2
	if office and high - low > max_relief:
		error = "Choose a gentler slope for the stepped masonry foundation."
	elif not office and high - low > 1.8:
		error = "Choose a gentler slope for the timber footings."
	var landing_x := 5.91 if office else -4.0
	var landing_ends := [2.84,4.31] if office else [1.46,2.79]
	if building.kind == "mine_control_g3":
		landing_x = 7.46
		landing_ends = [4.07,5.48]
	for z in landing_ends:
		var landing := center + Vector3(landing_x, 0, z).rotated(Vector3.UP, turn)
		if error.is_empty() and high - Elevation.height_at(heights, landing) > 0.20:
			error = "Rotate the dispatch landing onto the uphill side."
	return {"slope": high - low > 0.04, "deck_y": high + (-0.164 if building.kind == "mine_control_g3" else -0.10 if office else 0.077), "error": error}

static func fleet_site(heights: Dictionary, building) -> Dictionary:
	var center: Vector3 = building.world_position()
	var turn: float = -building.quarter_turns * PI * 0.5
	var low := INF
	var high := -INF
	# Every 2 m cell centre and the four edges of the rotated 20 × 30 m plot.
	var xs := [-10,-9,-7,-5,-3,-1,1,3,5,7,9,10]
	var zs := [-15,-14,-12,-10,-8,-6,-4,-2,0,2,4,6,8,10,12,14,15]
	for x in xs:
		for z in zs:
			var height := Elevation.height_at(heights, center + Vector3(x,0,z).rotated(Vector3.UP,turn))
			low = minf(low,height)
			high = maxf(high,height)
	var error := ""
	if high-low > 3.2:
		error = "Choose a gentler slope for the fleet terrace."
	# Both the buggy gate and the pedestrian lane join the eastern boundary.
	for z in [5.9,7.5,9.0,10.5,11.4,12.2,13.04]:
		var approach := center + Vector3(10,0,z).rotated(Vector3.UP,turn)
		if error.is_empty() and high-Elevation.height_at(heights,approach) > 0.20:
			error = "Rotate the dispatch and vehicle approaches onto the uphill side."
	return {"slope": high-low > 0.04, "deck_y": high, "error": error}

static func create(heights: Dictionary, building, mount: Dictionary) -> Node3D:
	var office: bool = building.kind != "mine_control_g1"
	var model: Node3D = (G4 if building.kind == "mine_control_g4" else G3 if building.kind == "mine_control_g3" else G2 if office else MODEL).instantiate()
	var deck: MeshInstance3D = model.get_node("SlopeDeck")
	model.get_node("FlatFeet").visible = not mount.slope
	deck.visible = mount.slope
	if mount.slope:
		deck.mesh = fit_foundation(deck.mesh, heights, building, mount.deck_y)
	if office and building.kind != "mine_control_g4":
		var stairs: MeshInstance3D = model.get_node("SlopeStairs")
		stairs.visible = mount.slope
		if mount.slope:
			stairs.mesh = fit_foundation(stairs.mesh, heights, building, mount.deck_y, true)
	return model

static func fit_foundation(source: Mesh, heights: Dictionary, building, deck_y: float, stairs: bool = false) -> ArrayMesh:
	var result := ArrayMesh.new()
	var center: Vector3 = building.world_position()
	var orientation := Basis(Vector3.UP, -building.quarter_turns * PI * 0.5)
	var office: bool = building.kind != "mine_control_g1"
	var toe := Vector3(-4.26, 0, 4.93)
	var authored_toe := -0.94 + 0.177 * toe.x - 0.012 * toe.z
	if building.kind == "mine_control_g3":
		toe = Vector3(1.93,0,7.46)
		authored_toe = radio_ground(toe)
	var stair_shift := Elevation.height_at(heights, center + orientation * toe) - deck_y - authored_toe
	for surface in source.get_surface_count():
		var arrays := source.surface_get_arrays(surface)
		var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		for index in vertices.size():
			var point := vertices[index]
			if stairs:
				point.y += stair_shift * arrays[Mesh.ARRAY_TEX_UV2][index].x
				vertices[index] = point
				continue
			if building.kind == "mine_control_g4":
				# Only the buried toe of the retaining panels moves. Keep the terrain-facing apron level.
				if point.y < -3.0:
					point.y = minf(-.24, Elevation.height_at(heights,center+orientation*point)-deck_y-.12)
					vertices[index] = point
				continue
			if point.y >= -0.08: continue
			# Seat the foundation on the actual plot using the grade-specific authored slope.
			var authored_ground := -0.138 - 0.217 * (point.x + 3.80) + 0.039 * (1.9 - point.z)
			if building.kind == "mine_control_g3":
				authored_ground = radio_ground(point)
			elif office:
				authored_ground = -0.94 + 0.177 * point.x - 0.012 * point.z
			var weight := clampf((point.y + 0.08) / minf(-0.04, authored_ground + 0.08), 0, 1)
			var ground := Elevation.height_at(heights, center + orientation * point) - deck_y
			point.y += weight * (ground - authored_ground)
			vertices[index] = point
		arrays[Mesh.ARRAY_VERTEX] = vertices
		result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		result.surface_set_material(surface, source.surface_get_material(surface))
	return result

static func radio_ground(point: Vector3) -> float:
	return minf(0.14, 0.14 + 0.205 * (point.x - 7.15) + 0.013 * (4.6 - point.z))
