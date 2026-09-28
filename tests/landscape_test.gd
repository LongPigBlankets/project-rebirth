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
	# Half-metre ground in 25 m chunks over the map (10 x 10) and the annex (4 x 4).
	var chunks:=terrain.get_node("Ground").get_children()
	check(chunks.size()==116,"Chunked half-metre ground: %d chunks" % chunks.size())
	for chunk in chunks: check(chunk is MeshInstance3D and chunk.mesh.get_surface_count()==1 and chunk.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF,"Ground chunk is one indexed surface kept out of shadow passes")
	check(terrain.get_node("Water") is MeshInstance3D,"Water is continuous, not tiled boxes")
	check(terrain.get_node("SurroundingHills").mesh != null,"Terrain relief surrounds the floodplain")
	check(terrain.get_node("MeadowTufts").total_instances > 1000,"Batched ground vegetation")
	# The headless dummy renderer does not expose shader uniform defaults.
	var ground_code:String=terrain.get_node("Ground").material_override.shader.code
	var grass_code:String=terrain.get_node("MeadowTufts").material_override.shader.code
	check(ground_code.contains("uniform vec3 meadow_tint=vec3(0.43,0.64,0.56)"),"Approved option 3 ground palette is the default")
	check(grass_code.contains("uniform vec3 meadow_tint=vec3(0.47,0.66,0.57)"),"Approved option 3 grass palette is the default")
	var steep_samples:=0
	for z in [20.0,69.0,102.0,150.0]:
		for i in range(140,280):
			var x:=i*0.25
			var wet:float=terrain.wetness(x,z)
			if wet>0.58 and wet<0.72:
				var old_height:float=-smoothstep(0.40,0.95,wet)*0.95-0.035
				check(terrain.surface_height(x,z)<old_height-0.1,"River drops more steeply below the dry lip")
				steep_samples+=1
	check(steep_samples>10,"Steep-bank profile is sampled along multiple river bends")
	# The pond keeps its gradual shore; only its middle (wetness above 0.85) is uneven.
	var hollows:=0
	for i in range(500,680):
		var x:=i*0.25
		var wet:float=terrain.wetness(x,134)
		var shore:=-smoothstep(0.40,0.95,wet)*0.95-0.035
		if wet<=0.85: check(is_equal_approx(terrain.surface_height(x,134),shore),"Pond retains its gradual shore geometry")
		elif absf(terrain.surface_height(x,134)-shore)>0.05: hollows+=1
	check(hollows>10,"The pond's middle has hollows and shallows: %d samples" % hollows)
	check(FileAccess.file_exists("res://docs/concepts/sea-shores/reference.png"),"Previous beach-like shore is preserved as a concept")
	check(FileAccess.file_exists("res://docs/concepts/sea-shores/river.gdshader.txt"),"Sea-shore concept includes the original water shader")
	var lighting=preload("res://scripts/lighting_controller.gd").new()
	var environment:=Environment.new()
	var sun:=DirectionalLight3D.new()
	var light_rig:=Node3D.new()
	light_rig.add_child(sun)
	lighting.configure(environment,sun)
	check(is_equal_approx(environment.fog_density,0.0004),"Approved preview uses lighter distance haze")
	# The approved haze, times the Forward+ correction that keeps the look across renderers.
	var haze:float=0.4*(float(lighting.FORWARD_DAY.fog_light) if lighting.forward_renderer else 1.0)
	check(is_equal_approx(environment.fog_light_energy,haze),"Daytime haze no longer washes out the dark green palette")
	light_rig.free()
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
	check(terrain.surface_height(120,-90)>8,"Outer terrain beyond the new northern border has actual hill relief")
	check(terrain.get_node("MeadowTufts").material_override is ShaderMaterial,"Geometry grass has distance-based detail fade")
	check(terrain.get_node("HillOutcrops").total_instances>20,"Hills have physical shadow-casting outcrops")
	check(terrain.get_node("HillOutcrops").full_mesh.surface_get_arrays(0)[Mesh.ARRAY_COLOR][0].r==0,"Hill rock surfaces are dry, not glossy shoreline")
	var clearing: Image=terrain.clearing_texture.get_image()
	check(clearing.get_pixel(world.buildings[0].tile.x+50,world.buildings[0].tile.y+25).r==1,"Placed buildings suppress grass")
	for z in range(100):
		for x in range(100):
			var tile := Vector2i(x,z)
			if world.water_tiles.has(tile): continue
			var height: float = terrain.surface_height(x*2+1,z*2+1)
			var expected: float=world.Elevation.level(world.terrain_heights,tile)
			check(height >= expected-0.08 and height <= expected+0.001,"Dry navigation tile agrees with simulation elevation: %s" % tile)
	for variant in range(6):
		var tree := Trees.create(variant)
		check(tree.mesh.get_surface_count()==2,"Separate bark and foliage surfaces")
		check(tree.mesh.get_aabb().size.y>5.0,"Full-height tree geometry")
		check(tree.mesh.surface_get_array_len(1)>20000,"Individual folded leaf geometry")
		var greens:PackedColorArray=tree.mesh.surface_get_arrays(1)[Mesh.ARRAY_COLOR]
		for i in range(0,greens.size(),1000):
			check(greens[i].g>=greens[i].r and greens[i].g>=greens[i].b,"Default tree variants remain green, never autumn red/orange")
		var repeated := Trees.create(variant+6)
		check(tree.mesh == repeated.mesh,"Variants reuse cached mesh memory")
		repeated.free()
		tree.free()
	var bridge: BuildingData = world.buildings[0]
	check(world.walking_surface_height(bridge.world_position())>0.2,"Bridge walking surface unaffected")
	terrain.free()
	print("LANDSCAPE_TESTS: %d checks, %d failures" % [checks,failures])
	quit(1 if failures else 0)
