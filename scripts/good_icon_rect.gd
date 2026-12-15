extends TextureRect
## A good's icon slot. It resizes itself whenever the window does, so the icon never shows smaller
## than 60 screen pixels, whatever the resolution (owner, 11 December 2026).
const Icons=preload("res://scripts/good_icons.gd")
## Multiple of the standard slot (the goods graph's cards use 1.5).
var factor: float=1.0
func _init() -> void:
	expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	fit()
func _enter_tree() -> void:
	var root: Window=Icons.root_window()
	if root!=null and not root.size_changed.is_connected(fit): root.size_changed.connect(fit)
	fit()
func _exit_tree() -> void:
	var root: Window=Icons.root_window()
	if root!=null and root.size_changed.is_connected(fit): root.size_changed.disconnect(fit)
func fit() -> void:
	var side: float=Icons.size(factor)
	custom_minimum_size=Vector2(side,side)
