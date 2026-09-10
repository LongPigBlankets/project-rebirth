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
	for id in terrain.material_textures:
		var image: Image=terrain.material_textures[id].get_image()
		check(image.has_mipmaps() and image.get_mipmap_count()>=9,"Baked material has all zoom levels: "+id)
		check(image.get_width()==(1024 if id=="meadow_color" else 512),"Baked detail resolution: "+id)
	var meadow: Image=terrain.material_textures.meadow_color.get_image()
	var darkest:=1.0
	var brightest:=0.0
	for y in range(0,1024,8):
		for x in range(0,1024,8):
			var value:=meadow.get_pixel(x,y).get_luminance()
			darkest=minf(darkest,value)
			brightest=maxf(brightest,value)
	check(brightest-darkest<0.16,"Far meadow uses restrained contrast instead of dark/light noise islands")
	check(terrain.get_node("Ground").material_override.get_shader_parameter("meadow_color")!=null,"Terrain binds its dedicated mipmapped far texture")
	check(terrain.surface_height(120,-40)>8,"Outer terrain has actual hill relief")
	check(terrain.get_node("MeadowTufts").material_override is ShaderMaterial,"Geometry grass has distance-based detail fade")
	check(terrain.get_node("HillOutcrops").multimesh.instance_count>20,"Hills have physical shadow-casting outcrops")
	check(terrain.get_node("HillOutcrops").multimesh.mesh.surface_get_arrays(0)[Mesh.ARRAY_COLOR][0].r==0,"Hill rock surfaces are dry, not glossy shoreline")
	var clearing: Image=terrain.clearing_texture.get_image()
	check(clearing.get_pixel(world.buildings[0].tile.x,world.buildings[0].tile.y).r==1,"Placed buildings suppress grass")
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
