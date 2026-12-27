extends SceneTree
## Pack the mountains past the map's borders (border.py) into a Godot resource.
func _init() -> void:
	var bytes:=FileAccess.get_file_as_bytes(OS.get_cmdline_user_args()[0].path_join("border.bin"))
	var size:=roundi(sqrt(bytes.size()/3.0))
	if size==0 or size*size*3!=bytes.size():
		quit(1)
		return
	quit(ResourceSaver.save(Image.create_from_data(size,size,false,Image.FORMAT_RGB8,bytes),"res://data/border_mountains.res",ResourceSaver.FLAG_COMPRESS))
