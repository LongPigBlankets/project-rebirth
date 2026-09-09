extends SceneTree
const Terrain = preload("res://scripts/terrain_layer.gd")
const Trees = preload("res://scripts/tree_factory.gd")
var failures := 0
var checks := 0

func check(value: bool, description: String) -> void:
	checks += 1
	if not value:
		failures += 1
		push_error(description)

func _init() -> void:
	var world := WorldState.new()
	world.create_map()
	var terrain := Terrain.new()
	terrain.build(world)
	check(terrain.get_node("Ground").mesh.get_surface_count()==1,"One continuous indexed terrain mesh")
	check(terrain.get_node("Water") is MeshInstance3D,"Water is continuous, not tiled boxes")
	check(terrain.get_node("SurroundingHills").mesh != null,"Terrain relief surrounds the floodplain")
	check(terrain.get_node("MeadowTufts").multimesh.instance_count > 1000,"Batched ground vegetation")
	for z in range(100):
		for x in range(100):
			var tile := Vector2i(x,z)
			if world.water_tiles.has(tile): continue
			var height: float = terrain.surface_height(x*2+1,z*2+1)
			check(height >= -0.08 and height <= 0.0,"Dry navigation tile remains grounded: %s" % tile)
	for variant in range(6):
		var tree := Trees.create(variant)
		check(tree.mesh.get_surface_count()==2,"Separate bark and foliage surfaces")
		check(tree.mesh.get_aabb().size.y>5.0,"Full-height tree geometry")
		check(tree.mesh.surface_get_array_len(1)>20000,"Individual folded leaf geometry")
		var repeated := Trees.create(variant+6)
		check(tree.mesh == repeated.mesh,"Variants reuse cached mesh memory")
		repeated.free()
		tree.free()
	var bridge: BuildingData = world.buildings[0]
	check(world.walking_surface_height(bridge.world_position())>0.2,"Bridge walking surface unaffected")
	terrain.free()
	print("LANDSCAPE_TESTS: %d checks, %d failures" % [checks,failures])
	quit(1 if failures else 0)
