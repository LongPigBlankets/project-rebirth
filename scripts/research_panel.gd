extends PanelContainer
const Research = preload("res://scripts/research.gd")
signal closed
var model
var labels: Dictionary = {}

func _ready() -> void:
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 16)
	var scroll:=ScrollContainer.new()
	scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	add_child(scroll)
	scroll.add_child(column)
	column.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	var heading := HBoxContainer.new()
	column.add_child(heading)
	var title := Label.new()
	title.text = "RESEARCH"
	title.add_theme_font_size_override("font_size", 26)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	heading.add_child(title)
	var close := Button.new()
	close.text = "Close · T / Esc"
	close.pressed.connect(func() -> void: closed.emit())
	heading.add_child(close)
	var intro := Label.new()
	intro.text = "Learn by doing. Milestones unlock recovery techniques automatically."
	column.add_child(intro)
	for id in Research.TOPICS:
		var label := Label.new()
		label.add_theme_font_size_override("font_size", 20)
		column.add_child(label)
		labels[id] = label
	refresh()

func refresh() -> void:
	if model == null: return
	for id in labels:
		var topic: Dictionary = Research.TOPICS[id]
		labels[id].text = "%s  —  %s\n%s: %d / %d\n%s" % [topic.name, "UNLOCKED" if model.unlocked(id) else "LOCKED", topic.task, mini(model.progress(topic.good), topic.required), topic.required, topic.get("effect", "Enables gathering and carrying %s." % topic.unlocks)]
