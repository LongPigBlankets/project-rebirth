extends Node3D
## Visual floodplain: navigable land stays at y=0; channel relief is below it.
var mask: Image
var water_material: ShaderMaterial
var river_mouths := Vector2.ZERO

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
		hills = smoothstep(0.0,30.0,outside)*(5.0+sin(x*0.06)*3.0+cos(z*0.08)*2.0)*valley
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
	ground.material_override = ground_material
	add_child(ground)
	var hills := SurfaceTool.new()
	hills.begin(Mesh.PRIMITIVE_TRIANGLES)
	for z in range(-60,260,2):
		for x in range(-60,260,2):
			if x>=0 and x<200 and z>=0 and z<200: continue
			for offset in [Vector2(0,0),Vector2(2,0),Vector2(2,2),Vector2(0,0),Vector2(2,2),Vector2(0,2)]:
				var px: float = x+offset.x
				var pz: float = z+offset.y
				hills.set_color(Color(wetness(px,pz),0,0))
				hills.add_vertex(Vector3(px,surface_height(px,pz),pz))
	hills.generate_normals()
	var backdrop := MeshInstance3D.new()
	backdrop.name = "SurroundingHills"
	backdrop.mesh = hills.commit()
	backdrop.material_override = ground_material
	add_child(backdrop)
	var water_mesh := PlaneMesh.new()
	water_mesh.size = Vector2(200,320)
	var water := MeshInstance3D.new()
	water.name = "Water"
	water.mesh = water_mesh
	water.position = Vector3(100,-0.12,100)
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	water_material = ShaderMaterial.new()
	water_material.shader = preload("res://shaders/river.gdshader")
	water_material.set_shader_parameter("shore_mask",ImageTexture.create_from_image(mask))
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
		var side := Vector3(cos(angle),0,sin(angle))*0.028
		var tip := base+Vector3(sin(angle)*0.12,rng.randf_range(0.16,0.35),cos(angle)*0.12)
		for v in [base-side,base+side,tip]: grass.add_vertex(v)
	grass.generate_normals()
	var grass_mat := StandardMaterial3D.new()
	grass_mat.albedo_color = Color("647040")
	grass_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	grass_mat.roughness = 1.0
	var positions: Array[Transform3D] = []
	for i in range(9000):
		var x := rng.randf_range(1,199)
		var z := rng.randf_range(1,199)
		var tile := Vector2i(x/2,z/2)
		if model.water_tiles.has(tile) or _building_at(model,tile): continue
		if Vector2(x-100,z-100).length()<15: continue
		if meadow_noise.get_noise_2d(x,z)<rng.randf_range(-0.4,0.2): continue
		var wet := wetness(x,z)
		if wet>0.24: continue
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
