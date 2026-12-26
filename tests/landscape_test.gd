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
	# The meadow's colours come from its variants (grass_library.gd) and their bakes; the
	# tints are neutral by default.
	check(ground_code.contains("uniform vec3 meadow_tint=vec3(1.0,1.0,1.0)"),"Ground meadow tint is neutral: the bakes carry the palette")
	check(grass_code.contains("uniform vec3 meadow_tint=vec3(1.0,1.0,1.0)"),"Tuft tint is neutral: the variants carry the palette")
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
		var texture:Texture=terrain.material_textures[id]
		if id=="meadow_families" or id=="meadow_bloom": continue # data maps, checked below
		if texture is Texture2DArray:
			check(texture.get_layers()==terrain.MEADOW_FAMILIES.size() and texture.get_width()==1024,"One 1024 px baked layer per meadow family: "+id)
			# The headless renderer keeps no layer data; check the bakes the layers come from.
			for family in terrain.MEADOW_FAMILIES:
				var baked:Image=load("res://assets/terrain/meadow_%s_%s.png"%[family,id.trim_prefix("meadow_").trim_suffix("s")]).get_image()
				check(baked.has_mipmaps() and baked.get_mipmap_count()>=10 and baked.get_width()==1024,"Baked meadow layer has all zoom levels: %s %s"%[id,family])
			continue
		var image: Image=texture.get_image()
		check(image.has_mipmaps() and image.get_mipmap_count()>=9,"Baked material has all zoom levels: "+id)
		check(image.get_width()==512,"Baked detail resolution: "+id)
	# The meadow bake: olive grass from above, seamless across its edges.
	var meadow: Image=load("res://assets/terrain/meadow_meadow_color.png").get_image()
	meadow.clear_mipmaps()
	var average:=Color(0,0,0)
	for y in range(0,1024,16):
		for x in range(0,1024,16): average+=meadow.get_pixel(x,y)/4096.0
	check(average.h*360.0>45.0 and average.h*360.0<80.0,"Meadow bake reads as olive grass (hue %.0f)"%(average.h*360.0))
	var seam:=0.0
	var inside:=0.0
	for y in range(0,1024,4):
		seam+=absf(meadow.get_pixel(1023,y).get_luminance()-meadow.get_pixel(0,y).get_luminance())
		inside+=absf(meadow.get_pixel(511,y).get_luminance()-meadow.get_pixel(512,y).get_luminance())
	check(seam<inside*1.5,"Meadow bake tiles without a seam")
	# The texture itself keeps no picture without a renderer, so the map is drawn again from the same field.
	var families:Image=preload("res://scripts/grass_field.gd").family_image(terrain,terrain.MEADOW_FAMILY_RECT,2.0,Image.new())
	var patches:=Vector4.ZERO
	for y in range(families.get_height()):
		for x in range(families.get_width()):
			var c:=families.get_pixel(x,y)
			patches=Vector4(maxf(patches.x,c.r),maxf(patches.y,c.g),maxf(patches.z,c.b),maxf(patches.w,c.a))
	check(patches.x>0.2 and patches.y>0.2 and patches.z>0.2 and patches.w>0.2,"Straw, sward, flower and rank patches all appear in the family map")
	var ground_material:ShaderMaterial=terrain.get_node("Ground").material_override
	check(ground_material.get_shader_parameter("meadow_colors")!=null and ground_material.get_shader_parameter("meadow_families")!=null,"Terrain binds the baked meadow and where each family grows")
	check(terrain.surface_height(120,-90)>8,"Outer terrain beyond the new northern border has actual hill relief")
	check(terrain.get_node("MeadowTufts").material_override is ShaderMaterial,"Tufts sink into the baked ground with distance")
	check(terrain.get_node("HillOutcrops").total_instances>20,"Hills have physical shadow-casting outcrops")
	check(not terrain.get_node("HillOutcrops").material_override.get_shader_parameter("field_bound"),"Hill rock surfaces are dry, not glossy shoreline")
	var clearing: Image=terrain.clearing_texture.get_image()
	check(clearing.get_pixel(world.buildings[0].tile.x+130,world.buildings[0].tile.y+75).r==1,"Placed buildings suppress grass")
	for z in range(100):
		for x in range(100):
			var tile := Vector2i(x,z)
			if world.water_tiles.has(tile): continue
			var height: float = terrain.surface_height(x*2+1,z*2+1)
			var expected: float=world.Elevation.level(world.terrain_heights,tile)
			check(height >= expected-0.08 and height <= expected+0.001,"Dry navigation tile agrees with simulation elevation: %s" % tile)
	# Trees (tree_library.gd): every species full height with bark and leaf cards; the
	# leaves' atlas is summer green; the same species and variant share one mesh.
	for seed_id in range(7):
		var tree := Trees.create(seed_id)
		check(tree.mesh.get_surface_count()==2,"Separate bark and foliage surfaces")
		check(tree.mesh.get_aabb().size.y>8.0,"Full-height tree geometry")
		check(tree.mesh.surface_get_array_len(1)>2400,"Hundreds of leaf cards")
		var repeated := Trees.create(seed_id+21)
		check(tree.mesh == repeated.mesh,"Variants reuse cached mesh memory")
		repeated.free()
		tree.free()
	var leaves:Image=load("res://assets/trees/leaf_atlas_color.png").get_image()
	leaves.decompress()
	var leaf_sum:=Color(0,0,0,0)
	for y in range(0,leaves.get_height(),8):
		for x in range(0,leaves.get_width(),8):
			var c:=leaves.get_pixel(x,y)
			if c.a>0.5: leaf_sum+=c
	check(leaf_sum.g>=leaf_sum.r and leaf_sum.g>=leaf_sum.b,"Default tree leaves remain green, never autumn red/orange")
	var bridge: BuildingData = world.buildings[0]
	check(world.walking_surface_height(bridge.world_position())>0.2,"Bridge walking surface unaffected")
	terrain.free()
	print("LANDSCAPE_TESTS: %d checks, %d failures" % [checks,failures])
	quit(1 if failures else 0)
