extends Button
## A button whose hover panel shows goods as icons ("Cost  4 [icon] + 2 [icon]"), each with its name
## under it, since a hover panel cannot itself be hovered.
const Icons=preload("res://scripts/good_icons.gd")
## [heading, {good: amount}] lines shown after tooltip_text.
var goods_lines: Array=[]
func _make_custom_tooltip(for_text: String) -> Object:
	if goods_lines.is_empty(): return null
	return Icons.tooltip(for_text,goods_lines)
