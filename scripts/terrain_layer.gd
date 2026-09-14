extends Node3D
## Owns only ground, map foundation and water geometry.
func build(model) -> void:
	var ground := MeshInstance3D.new()
	ground.name = "Ground"
	var plane := PlaneMesh.new()
	plane.size = Vector2(200, 200)
	ground.mesh = plane
	ground.position = Vector3(100, -0.04, 100)
	var ground_material := ShaderMaterial.new()
	ground_material.shader = preload("res://shaders/ground.gdshader")
	ground.material_override = ground_material
	add_child(ground)
	var base := MeshInstance3D.new()
	base.name = "Foundation"
	var box := BoxMesh.new()
	box.size = Vector3(201, 1.5, 201)
	base.mesh = box
	base.position = Vector3(100, -0.9, 100)
	var base_material := StandardMaterial3D.new()
	base_material.albedo_color = Color("5e624c")
	base_material.roughness = 0.9
	base.material_override = base_material
	add_child(base)
	var water_mesh := BoxMesh.new()
	water_mesh.size = Vector3(2, 0.1, 2)
	var water := MultiMeshInstance3D.new()
	water.name = "Water"
	water.multimesh = MultiMesh.new()
	water.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	water.multimesh.mesh = water_mesh
	water.multimesh.instance_count = model.water_tiles.size()
	var water_material := StandardMaterial3D.new()
	water_material.albedo_color = Color("629a9b")
	water_material.roughness = 0.9
	water.material_override = water_material
	var index := 0
	for tile in model.water_tiles:
		water.multimesh.set_instance_transform(index, Transform3D(Basis.IDENTITY, Definitions.tile_center(tile) + Vector3(0, 0.015, 0)))
		index += 1
	add_child(water)
