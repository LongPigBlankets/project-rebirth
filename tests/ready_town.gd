extends RefCounted
## The whole game, opened the way most suites need it: the real map, town and panels, without the grass. Working out where every tuft stands takes
## longer than all the rest together and no headless test sees it. With a window open the grass is there, so pictures stay true.
## A suite that checks the grass itself opens main.tscn directly.
const GrassField=preload("res://scripts/grass_field.gd")
static func bare() -> void: GrassField.bare=DisplayServer.get_name()=="headless"
static func open() -> Node:
	bare()
	return load("res://scenes/main.tscn").instantiate()
