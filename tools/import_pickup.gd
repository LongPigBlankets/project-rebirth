@tool
extends EditorScenePostImport

func _post_import(scene: Node) -> Object:
	for node in scene.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		var tier := str(mesh.name).get_slice("_", str(mesh.name).count("_"))
		match tier:
			"near":
				mesh.visibility_range_end = 30.0
			"medium":
				mesh.visibility_range_begin = 30.0
				mesh.visibility_range_end = 75.0
			"far":
				mesh.visibility_range_begin = 75.0
		mesh.visibility_range_begin_margin = 0.0
		mesh.visibility_range_end_margin = 0.0
	return scene
