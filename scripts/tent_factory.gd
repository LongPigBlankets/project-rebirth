extends RefCounted
## Static Blender asset: one shared texture set, three mutually exclusive distance meshes.
const MODEL = preload("res://assets/buildings/tent/communal_tent.glb")
const SHACK = preload("res://assets/buildings/housing/housing_g2.glb")
const HOUSE = preload("res://assets/buildings/housing/housing_g3.glb")
const MODELS = {"tent":MODEL, "housing_g2":SHACK, "housing_g3":HOUSE, "housing_g4":preload("res://assets/buildings/housing/housing_g4.glb"), "housing_g5":preload("res://assets/buildings/housing/housing_g5.glb"), "dense_housing_g1":preload("res://assets/buildings/dense_housing/dense_housing_g1.glb"), "dense_housing_g2":preload("res://assets/buildings/dense_housing/dense_housing_g2.glb"), "dense_housing_g3":preload("res://assets/buildings/dense_housing/dense_housing_g3.glb")}
const NAMES = {"tent":"DetailedTent", "housing_g2":"CommunalShack", "housing_g3":"SharedHouse", "housing_g4":"GenerousHousing", "housing_g5":"LuxuryHousing", "dense_housing_g1":"BasicApartments", "dense_housing_g2":"ModernApartments", "dense_housing_g3":"LuxuryApartments"}
const RANGES = {"Tent_near":Vector2(0,45), "Tent_medium":Vector2(45,110), "Tent_far":Vector2(110,0)}

static func create(kind: String = "tent") -> Node3D:
	var model: PackedScene = MODELS[kind]
	var instance: Node3D = model.instantiate()
	instance.name = NAMES[kind]
	configure(instance)
	return instance

static func configure(node: Node) -> void:
	if node is MeshInstance3D:
		preload("res://scripts/building_finish.gd").apply(node)
		var limits: Vector2 = RANGES.get("Tent_" + str(node.name).get_slice("_", 1), Vector2.ZERO)
		node.visibility_range_begin = limits.x
		node.visibility_range_end = limits.y
		# Hysteresis prevents threshold flicker without transparent cross-fade overdraw.
		node.visibility_range_begin_margin = 2.0 if limits.x > 0 else 0.0
		node.visibility_range_end_margin = 2.0 if limits.y > 0 else 0.0
		node.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	for child in node.get_children(): configure(child)
