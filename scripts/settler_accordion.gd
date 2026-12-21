extends VBoxContainer

signal settler_selected(id: int)
var entries = VBoxContainer.new()
var toggle = Button.new()
var selected_id: int = -1
var buttons: Dictionary = {}

func _ready() -> void:
	toggle.text = "▾ Settlers"
	toggle.pressed.connect(func() -> void:
		entries.get_parent().visible = not entries.get_parent().visible
		toggle.text = "▾ Settlers" if entries.get_parent().visible else "▸ Settlers")
	add_child(toggle)
	var scroll = ScrollContainer.new()
	scroll.custom_minimum_size.y = 240
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	add_child(scroll)
	entries.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(entries)

func refresh(people: Array) -> void:
	for child in entries.get_children():
		entries.remove_child(child)
		child.queue_free()
	buttons.clear()
	for person in people:
		var button = Button.new()
		button.text = "%02d   %s" % [person.id, person.display_name]
		if person.job=="Idle": button.text+=" (idle)"
		_update_skills(button,person)
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		button.toggle_mode = true
		button.button_pressed = person.id == selected_id
		button.pressed.connect(func() -> void: settler_selected.emit(person.id))
		entries.add_child(button)
		buttons[person.id] = button

func _update_skills(button:Button,person) -> void:
	if button.get_meta("ranks",{})==person.skills: return
	var ranks:=PackedStringArray()
	for domain in person.skills:
		if person.skills[domain]>0: ranks.append("%s L%d"%[str(domain).capitalize(),person.skills[domain]])
	button.tooltip_text=" · ".join(ranks)
	button.set_meta("ranks",person.skills)

func select_id(id: int) -> void:
	selected_id = id
	for key in buttons: buttons[key].set_pressed_no_signal(key == id)

func update_labels(people: Array) -> void:
	if people.size()!=buttons.size() or people.any(func(person): return not buttons.has(person.id)): refresh(people)
	for person in people:
		_update_skills(buttons[person.id],person)
		buttons[person.id].text="%02d   %s%s"%[person.id,person.display_name," (idle)" if person.job=="Idle" else ""]

func deselect_all() -> void:
	select_id(-1)
