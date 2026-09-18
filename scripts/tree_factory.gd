extends RefCounted
## Seeded botanical meshes: six reusable variants, two surfaces per tree.
static var cache: Dictionary = {}
static var collision_cache: Dictionary = {}

static func create(seed_id: int) -> MeshInstance3D:
	var variant := posmod(seed_id, 6)
	if not cache.has(variant): cache[variant] = _build(variant)
	var tree := MeshInstance3D.new()
	tree.name = "Broadleaf_%d" % variant
	tree.mesh = cache[variant]
	tree.rotation.y = float(seed_id) * 2.39996
	var size := 0.88 + float(posmod(seed_id * 7, 13)) * 0.022
	tree.scale = Vector3(size, size, size)
	return tree

static func collision_for(mesh: Mesh) -> Shape3D:
	if not collision_cache.has(mesh):
		var shape := mesh.create_trimesh_shape()
		shape.backface_collision = true
		collision_cache[mesh] = shape
	return collision_cache[mesh]

static func _tube(st: SurfaceTool, a: Vector3, b: Vector3, ra: float, rb: float, rng: RandomNumberGenerator) -> void:
	var axis := (b - a).normalized()
	var side := axis.cross(Vector3.FORWARD).normalized()
	var front := side.cross(axis).normalized()
	for i in range(9):
		var angle := TAU * i / 9.0
		var next := TAU * (i + 1) / 9.0
		var n := side * cos(angle) + front * sin(angle)
		var nn := side * cos(next) + front * sin(next)
		var tint := Color("786044").lightened(rng.randf_range(-0.12, 0.12))
		for v in [a+n*ra, a+nn*ra, b+nn*rb, a+n*ra, b+nn*rb, b+n*rb]:
			st.set_color(tint)
			st.add_vertex(v)

static func _leaf(st: SurfaceTool, center: Vector3, rng: RandomNumberGenerator, color: Color) -> void:
	var normal := Vector3(rng.randf_range(-0.85, 0.85), rng.randf_range(0.15, 1.0), rng.randf_range(-0.85, 0.85)).normalized()
	var side := normal.cross(Vector3.FORWARD).normalized()
	var along := side.cross(normal).normalized()
	var size := rng.randf_range(0.085, 0.19)
	var points := [center-along*size, center-along*size*0.5+side*size*0.36,center+side*size*0.45,center+along*size*0.55+side*size*0.28,center+along*size*1.25,center+along*size*0.55-side*size*0.28,center-side*size*0.45,center-along*size*0.5-side*size*0.36]
	var ridge := center + normal * size * 0.13
	for i in range(8):
		for v in [points[i], points[(i+1)%8], ridge]:
			st.set_color(color.lightened(0.08) if v == ridge else color)
			st.add_vertex(v)

static func _build(variant: int) -> ArrayMesh:
	var rng := RandomNumberGenerator.new()
	rng.seed = 17031 + variant * 341
	var wood := SurfaceTool.new()
	var leaves := SurfaceTool.new()
	wood.begin(Mesh.PRIMITIVE_TRIANGLES)
	leaves.begin(Mesh.PRIMITIVE_TRIANGLES)
	var slender := variant % 3 == 1
	var height := 6.4 + variant * 0.26
	var lean := Vector3(rng.randf_range(-0.3,0.3), 0, rng.randf_range(-0.3,0.3))
	var previous := Vector3.ZERO
	for i in range(6):
		var next := Vector3(0, height * (i+1)/6.0, 0) + lean * float(i+1)/6.0
		_tube(wood, previous, next, (0.20 if slender else 0.29) * (1.0-i/6.5), (0.20 if slender else 0.29)*(1.0-(i+1)/6.5), rng)
		previous = next
	for i in range(6):
		var angle := i * TAU / 6.0 + rng.randf()
		_tube(wood, Vector3(cos(angle)*0.65, -0.025, sin(angle)*0.65), Vector3(0,0.42,0), 0.04,0.17,rng)
	var palette := [Color("566c32"), Color("708447"), Color("3c633e")]
	for i in range(14):
		var fraction := i / 14.0
		var origin := Vector3(0, 1.8+fraction*(height-2.3), 0) + lean*fraction
		var angle := i * 2.39996 + rng.randf_range(-0.4,0.4)
		var reach := (1.3 if slender else 2.0) * (1.0-fraction*0.50)
		var end := origin+Vector3(cos(angle)*reach, rng.randf_range(0.6,1.3),sin(angle)*reach)
		_tube(wood,origin,end,0.10*(1.0-fraction*0.6),0.028,rng)
		for j in range(4):
			var a := angle + rng.randf_range(-1.3,1.3)
			var tip := end + Vector3(cos(a)*rng.randf_range(0.3,0.9),rng.randf_range(0.25,0.8),sin(a)*rng.randf_range(0.3,0.9))
			_tube(wood,end,tip,0.029,0.007,rng)
			for k in range(45):
				var offset := Vector3(rng.randf_range(-0.64,0.64),rng.randf_range(-0.35,0.55),rng.randf_range(-0.64,0.64))
				if offset.length()>0.74: continue
				# Original green hues, with a darker half of the six cached variants.
				var color: Color = palette[variant % 3].darkened(0.10 if variant>=3 else 0.0).lightened(rng.randf_range(-0.18,0.20))
				_leaf(leaves,tip+offset,rng,color)
	wood.generate_normals()
	var bark := ShaderMaterial.new()
	bark.shader = preload("res://shaders/bark.gdshader")
	bark.set_shader_parameter("birch", slender)
	wood.set_material(bark)
	var result := wood.commit()
	leaves.generate_normals()
	var foliage := ShaderMaterial.new()
	foliage.shader = preload("res://shaders/foliage.gdshader")
	leaves.set_material(foliage)
	leaves.commit(result)
	return result
