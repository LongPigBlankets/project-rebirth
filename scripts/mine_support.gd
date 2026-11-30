extends RefCounted

const WALL = "quarry_wall_support_g1"
const TUNNEL = "tunnel_support_g1"
const ANGLES = [0, 45, 90]
const TIER_RISE = 1.84
const WING_CENTRE = 4.4

static func size(angle: int) -> Vector2i:
	match angle:
		45: return Vector2i(7, 4)
		90: return Vector2i(5, 5)
	return Vector2i(4, 1)

static func height(tiers: int, angle: int) -> float:
	return (2.388 if angle == 0 else 2.475) + (tiers - 1) * TIER_RISE

static func description(tiers: int, angle: int) -> String:
	var layout := "straight" if angle == 0 else "%d° corner" % angle
	return "%d tier%s · %s · %.2f m" % [tiers, "" if tiers == 1 else "s", layout, height(tiers,angle)]

static func offset(angle: int) -> Vector3:
	# Centre the approved Blender bounds (including both drain aprons) on the reserved tiles.
	match angle:
		45: return Vector3(.8195, 0, 2.3655)
		90: return Vector3(3.185, 0, 3.185)
	return Vector3(0, 0, -.1625)

static func wings(angle: int) -> Array[Transform3D]:
	if angle == 0: return [Transform3D(Basis.IDENTITY, offset(angle))]
	var turn := Basis(Vector3.UP, deg_to_rad(angle))
	return [Transform3D(Basis.IDENTITY, offset(angle) + Vector3.LEFT * WING_CENTRE),
			Transform3D(turn, offset(angle) + turn * Vector3.RIGHT * WING_CENTRE)]

static func assemble(model: Node3D, tiers: int, angle: int) -> void:
	var pieces := {}
	for child in model.get_children():
		pieces[str(child.name)] = child
		model.remove_child(child)
	for transform in wings(angle):
		var run := Node3D.new()
		run.name = "WallRun"
		run.transform = transform
		model.add_child(run, true)
		for part in ["BaseDrain", "BaseSleepers", "BaseStone"]:
			run.add_child(pieces[part].duplicate(0))
		for level in range(tiers):
			for part in ["CribCourses", "KeeperStraps", "TierStone"]:
				var piece: Node3D = pieces[part].duplicate(0)
				piece.position.y += level * TIER_RISE
				run.add_child(piece, true)
		var bolts: Node3D = pieces.CrownBolts.duplicate(0)
		bolts.position.y += (tiers - 1) * TIER_RISE
		run.add_child(bolts)
	if angle != 0:
		var pier: Node3D = pieces["Pier%dT%d" % [angle,tiers]].duplicate(0)
		pier.position += offset(angle)
		model.add_child(pier)
	for child in pieces.values(): child.free()

static func blocks_cell(b, cell: Vector2i) -> bool:
	var pos: Vector3 = (Definitions.tile_center(cell) - b.world_position()).rotated(Vector3.UP, b.quarter_turns * PI / 2)
	if b.kind == TUNNEL:
		return absf(pos.x) > 1.24
	var angle := int(b.stats.get("wall_angle",0))
	if not angle: return true
	# The strip footing occupies part of the rectangular building reservation. Leave the yard open.
	for transform in wings(angle):
		var local := transform.affine_inverse() * pos
		if absf(local.x) < 3.65 and absf(local.z) < 1.44: return true
	return pos.distance_to(offset(angle)) < 1.78

static func add_colliders(view, node: Node3D, b, top: float) -> void:
	var yaw: float = -b.quarter_turns * PI / 2
	var orientation := Basis(Vector3.UP,yaw)
	if b.kind == TUNNEL:
		for side in [-1,1]:
			view._collider(node,Vector3(.59,2.815,4.38),orientation * Vector3(side*1.58,1.4075,0),"building",b.id,yaw)
		view._collider(node,Vector3(3.8,top-2.815,4.38),Vector3.UP*((top+2.815)/2),"building",b.id,yaw)
		return
	var angle := int(b.stats.wall_angle)
	var wall_top := height(int(b.stats.wall_tiers),0)
	for transform in wings(angle):
		view._collider(node,Vector3(6.26,wall_top,1.63),orientation * transform.origin + Vector3.UP*wall_top/2,
				"building",b.id,yaw+transform.basis.get_euler().y)
	if angle:
		view._collider(node,Vector3(2.54,top,1.62),orientation*offset(angle)+Vector3.UP*top/2,"building",b.id,yaw+deg_to_rad(angle)*.5)
