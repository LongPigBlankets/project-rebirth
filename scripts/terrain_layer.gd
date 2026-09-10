extends Node3D
## Visual floodplain: navigable land stays at y=0; channel relief is below it.
var mask: Image
var water_material: ShaderMaterial
var river_mouths := Vector2.ZERO
var ridge_noise:=FastNoiseLite.new()
var hill_noise:=FastNoiseLite.new()
var material_textures: Dictionary={}
var clearing_texture: ImageTexture
const BAKED={
	"meadow_color":preload("res://assets/terrain/meadow_color.png"),
	"grass_color":preload("res://assets/terrain/grass_color.png"),
	"grass_surface":preload("res://assets/terrain/grass_surface.png"),
	"soil_color":preload("res://assets/terrain/soil_color.png"),
	"soil_surface":preload("res://assets/terrain/soil_surface.png"),
	"rock_color":preload("res://assets/terrain/rock_color.png"),
	"rock_surface":preload("res://assets/terrain/rock_surface.png")
}

func _init() -> void:
	ridge_noise.seed=8291
	ridge_noise.frequency=0.016
	ridge_noise.fractal_type=FastNoiseLite.FRACTAL_RIDGED
	ridge_noise.fractal_octaves=3
	ridge_noise.fractal_gain=0.35
	ridge_noise.fractal_lacunarity=1.8
	hill_noise.seed=1938
	hill_noise.frequency=0.013

func _baked_texture(id: String) -> ImageTexture:
	var texture: Texture2D=BAKED[id]
	var image:=texture.get_image()
	if image.is_compressed(): image.decompress()
	# Ten levels down to 1px, sampled anisotropically by both terrain shaders.
	if not image.has_mipmaps(): image.generate_mipmaps()
	var baked:=ImageTexture.create_from_image(image)
	material_textures[id]=baked
	return baked

func wetness(x: float, z: float) -> float:
	# Continue the endpoint cross-section through the non-playable landscape apron.
	var beyond := z-clampf(z,0.0,200.0)
	x += sin(beyond*0.06)*3.0
	var p := Vector2(clampf(x * 0.5,0,99.999),clampf(z * 0.5,0,99.999))
	var ix := floori(p.x)
	var iz := floori(p.y)
	return lerpf(lerpf(mask.get_pixel(ix,iz).r,mask.get_pixel(ix+1,iz).r,p.x-ix),lerpf(mask.get_pixel(ix,iz+1).r,mask.get_pixel(ix+1,iz+1).r,p.x-ix),p.y-iz)

func surface_height(x: float, z: float) -> float:
	var outside := maxf(maxf(-x,x-200.0),maxf(-z,z-200.0))
	var wet := wetness(x,z)
	var hills := 0.0
	if outside > 0:
		var valley := 1.0
		if z<0 or z>200:
			var center := (river_mouths.x if z<0 else river_mouths.y)-sin((z-clampf(z,0,200))*0.06)*3.0
			valley = smoothstep(7.0,22.0,absf(x-center))
		var warp:=hill_noise.get_noise_2d(x,z)*11.0
		var ridge:=ridge_noise.get_noise_2d(x+warp,z-warp)*0.5+0.5
		var broad:=hill_noise.get_noise_2d(x+130,z-75)*0.5+0.5
		hills = smoothstep(0.0,45.0,outside)*(3.0+ridge*10.0+broad*8.0)*valley
	return hills-smoothstep(0.40,0.95,wet)*0.95-0.035

func build(model) -> void:
	mask = Image.create(101,101,false,Image.FORMAT_RF)
	for z in range(101):
		for x in range(101):
			var wet := 0.0
			for dz in [-1,0]:
				for dx in [-1,0]:
					if model.water_tiles.has(Vector2i(clampi(x+dx,0,99),clampi(z+dz,0,99))): wet += 0.25
			mask.set_pixel(x,z,Color(wet,0,0))
	# A compact binomial filter removes tile-step corners without changing the nav mask.
	var original: Image = mask.duplicate()
	for z in range(101):
		for x in range(101):
			var value := original.get_pixel(x,z).r * 0.6
			for offset in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
				value += original.get_pixel(clampi(x+offset.x,0,100),clampi(z+offset.y,0,100)).r*0.1
			mask.set_pixel(x,z,Color(value,0,0))
	for endpoint in range(2):
		var weighted := 0.0
		var total := 0.0
		for x in range(101):
			var wet := mask.get_pixel(x,endpoint*100).r
			weighted += x*2.0*wet
			total += wet
		river_mouths[endpoint] = weighted/maxf(total,0.001)
	var ground := MeshInstance3D.new()
	ground.name = "Ground"
	# The flat playable floodplain receives object shadows but need not self-shadow.
	ground.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	# Half-metre channel sampling, coarser outer hills in a separate ring mesh.
	for z in range(401):
		for x in range(401):
			var px := x*0.5
			var pz := z*0.5
			surface.set_color(Color(wetness(px,pz),0,0))
			surface.add_vertex(Vector3(px,surface_height(px,pz),pz))
	for z in range(400):
		for x in range(400):
			var i := z*401+x
			for index in [i,i+1,i+402,i,i+402,i+401]: surface.add_index(index)
	surface.generate_normals()
	ground.mesh = surface.commit()
	var ground_material := ShaderMaterial.new()
	ground_material.shader = preload("res://shaders/ground.gdshader")
	for id in ["grass_color","grass_surface","meadow_color","soil_color","soil_surface","rock_color","rock_surface"]:
		ground_material.set_shader_parameter(id,_baked_texture(id))
	ground.material_override = ground_material
	add_child(ground)
	var hills := SurfaceTool.new()
	hills.begin(Mesh.PRIMITIVE_TRIANGLES)
	for z in range(-160,360,2):
		for x in range(-160,360,2):
			if x>=0 and x<200 and z>=0 and z<200: continue
			for offset in [Vector2(0,0),Vector2(2,0),Vector2(2,2),Vector2(0,0),Vector2(2,2),Vector2(0,2)]:
				var px: float = x+offset.x
				var pz: float = z+offset.y
				hills.set_color(Color(wetness(px,pz),0,0))
				hills.add_vertex(Vector3(px,surface_height(px,pz),pz))
	# Share ring vertices before generating normals: no flat-shaded grid facets.
	hills.index()
	hills.generate_normals()
	var backdrop := MeshInstance3D.new()
	backdrop.name = "SurroundingHills"
	backdrop.mesh = hills.commit()
	backdrop.material_override = ground_material
	add_child(backdrop)
	var water_mesh := PlaneMesh.new()
	water_mesh.size = Vector2(200,520)
	var water := MeshInstance3D.new()
	water.name = "Water"
	water.mesh = water_mesh
	water.position = Vector3(100,-0.12,100)
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	water_material = ShaderMaterial.new()
	water_material.shader = preload("res://shaders/river.gdshader")
	water_material.set_shader_parameter("shore_mask",ImageTexture.create_from_image(mask))
	water_material.set_shader_parameter("riverbed_color",material_textures.soil_color)
	water.material_override = water_material
	add_child(water)
	_details(model)

func _details(model) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 71932
	var meadow_noise := FastNoiseLite.new()
	meadow_noise.seed = 901
	meadow_noise.frequency = 0.06
	var grass := SurfaceTool.new()
	grass.begin(Mesh.PRIMITIVE_TRIANGLES)
	for blade in range(9):
		var angle := rng.randf()*TAU
		var base := Vector3(rng.randf_range(-0.2,0.2),0,rng.randf_range(-0.2,0.2))
		var side := Vector3(cos(angle),0,sin(angle))*0.012
		var tip := base+Vector3(sin(angle)*0.10,rng.randf_range(0.12,0.25),cos(angle)*0.10)
		var middle:=base.lerp(tip,0.55)+Vector3(0,0.035,0)
		grass.set_color(Color.WHITE* rng.randf_range(0.8,1.2))
		for v in [base-side,base+side,middle+side*0.6,base-side,middle+side*0.6,middle-side*0.6,middle-side*0.6,middle+side*0.6,tip]: grass.add_vertex(v)
	grass.generate_normals()
	var grass_mat := ShaderMaterial.new()
	grass_mat.shader=preload("res://shaders/meadow.gdshader")
	var positions: Array[Transform3D] = []
	for i in range(55000):
		var x := rng.randf_range(1,199)
		var z := rng.randf_range(1,199)
		var tile := Vector2i(x/2,z/2)
		if model.water_tiles.has(tile) or _building_at(model,tile): continue
		if Vector2(x-100,z-100).length()<5: continue
		if meadow_noise.get_noise_2d(x,z)<rng.randf_range(-0.4,0.2): continue
		var wet := wetness(x,z)
		if wet>0.20: continue
		var scale_value := rng.randf_range(0.65,1.6)
		positions.append(Transform3D(Basis(Vector3.UP,rng.randf()*TAU).scaled(Vector3.ONE*scale_value),Vector3(x,-0.035,z)))
	_multimesh("MeadowTufts",grass.commit(),grass_mat,positions)
	var stone := SphereMesh.new()
	stone.radius = 1.0
	stone.height = 2.0
	stone.radial_segments = 7
	stone.rings = 3
	var stone_mat := StandardMaterial3D.new()
	stone_mat.albedo_color = Color("87816b")
	stone_mat.roughness = 0.96
	positions.clear()
	for i in range(16000):
		var x := rng.randf_range(1,199)
		var z := rng.randf_range(1,199)
		var wet := wetness(x,z)
		if wet<0.08 or wet>0.68 or _building_at(model,Vector2i(x/2,z/2)): continue
		var size := rng.randf_range(0.06,0.25)
		positions.append(Transform3D(Basis(Vector3.UP,rng.randf()*TAU).scaled(Vector3(size,size*0.48,size*0.8)),Vector3(x,surface_height(x,z)+size*0.22,z)))
	_multimesh("BankPebbles",stone,stone_mat,positions)
	# Larger fractured outcrops break the smooth hillside silhouette and cast shadows.
	positions.clear()
	for i in range(1100):
		var x:=rng.randf_range(-90,290)
		var z:=rng.randf_range(-90,290)
		if x>=0 and x<=200 and z>=0 and z<=200: continue
		var height:=surface_height(x,z)
		if height<7 or wetness(x,z)>0.1: continue
		if ridge_noise.get_noise_2d(x,z)<0.1: continue
		var radius:=rng.randf_range(0.5,1.8)
		var basis:=Basis.from_euler(Vector3(rng.randf()*0.4,rng.randf()*TAU,rng.randf()*0.3))
		positions.append(Transform3D(basis.scaled(Vector3(radius,radius*0.65,radius*1.3)),Vector3(x,height-radius*0.25,z)))
	var rock_arrays:=stone.surface_get_arrays(0)
	var dry_colors:=PackedColorArray()
	dry_colors.resize(rock_arrays[Mesh.ARRAY_VERTEX].size())
	dry_colors.fill(Color(0,0,0,1)) # Red is shoreline wetness, not a colour tint.
	rock_arrays[Mesh.ARRAY_COLOR]=dry_colors
	var outcrop_mesh:=ArrayMesh.new()
	outcrop_mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,rock_arrays)
	_multimesh("HillOutcrops",outcrop_mesh,get_node("Ground").material_override,positions)
	update_clearings(model)

func update_clearings(model) -> void:
	# New/relocated buildings suppress decorative blades without rebuilding terrain.
	var clearings:=Image.create(100,100,false,Image.FORMAT_R8)
	for building in model.buildings:
		for z in range(building.tile.y,building.tile.y+building.footprint().y):
			for x in range(building.tile.x,building.tile.x+building.footprint().x):
				if x>=0 and x<100 and z>=0 and z<100: clearings.set_pixel(x,z,Color.WHITE)
	if clearing_texture==null: clearing_texture=ImageTexture.create_from_image(clearings)
	else: clearing_texture.update(clearings)
	get_node("MeadowTufts").material_override.set_shader_parameter("building_clearings",clearing_texture)

func _multimesh(label: String, mesh: Mesh, mat: Material, positions: Array[Transform3D]) -> void:
	var node := MultiMeshInstance3D.new()
	node.name = label
	node.multimesh = MultiMesh.new()
	node.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	node.multimesh.mesh = mesh
	node.multimesh.instance_count = positions.size()
	for i in range(positions.size()): node.multimesh.set_instance_transform(i,positions[i])
	node.material_override = mat
	add_child(node)

func _building_at(model, tile: Vector2i) -> bool:
	for building in model.buildings:
		if Rect2i(building.tile,building.footprint()).has_point(tile): return true
	return false
