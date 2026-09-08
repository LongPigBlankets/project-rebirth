extends Node3D

const SAVE_PATH: String = "user://settlement.json"
const CREAM := Color("e9e6d9")
const MUTED := Color("9eafa6")
const GOLD := Color("dcc18a")
var state := WorldState.new()
var view: WorldView
var camera := Camera3D.new()
var camera_target := Vector3(100, 0, 99)
var yaw: float = 0.3
var tilt: float = 0.85
var distance: float = 90
var speed: float = 1
var previous_speed: float = 1
var selected_kind: String = ""
var selected_id: int = -1
var build_kind: String = ""
var build_rotation: int = 0
var last_preview: String = ""
var ui: Control
var inspector: VBoxContainer
var roster: ItemList
var stock_label: Label
var metrics: Label
var clock_label: Label
var notice: Label
var build_hint: Label
var live_details: Label
var happy_slider: HSlider
var health_slider: HSlider
var access_sliders: Dictionary = {}
var carry_amount_control: SpinBox
var carry_goods_control: OptionButton
var ui_timer: float = 0
var notice_time: float = 0
var founders_panel: Control
var build_panel: PanelContainer
var build_scroll: ScrollContainer
var build_toggle: Button
var log_panel: PanelContainer
var log_text: TextEdit
var log_revision: int = -1

func _ready() -> void:
	var log_error := DebugLog.start()
	if log_error != OK: push_warning("Could not open diagnostic log: " + error_string(log_error))
	state.create_map()
	_create_view()
	camera.fov = 42
	camera.near = 0.1
	camera.far = 600
	add_child(camera)
	_update_camera()
	_create_ui()
	_refresh_roster()
	_refresh_summary()
	_show_overview()
	message("Welcome to the valley. Place a communal tent to begin.")
	if "--smoke-test" in OS.get_cmdline_user_args():
		_smoke_test.call_deferred()

func _exit_tree() -> void:
	DebugLog.close()

func _create_view() -> void:
	if view != null:
		remove_child(view)
		view.queue_free()
	view = WorldView.new()
	add_child(view)
	view.build(state)

func _physics_process(delta: float) -> void:
	if speed > 0:
		state.advance(delta * speed)
	view.update_people()
	if selected_kind == "settler":
		var s := _selected_settler()
		if s != null:
			view.selection.position = s.position

func _process(delta: float) -> void:
	var focus := get_viewport().gui_get_focus_owner()
	var typing: bool = focus is LineEdit or focus is TextEdit
	if not typing:
		var movement := Vector2.ZERO
		if Input.is_physical_key_pressed(KEY_W) or Input.is_physical_key_pressed(KEY_UP): movement.y -= 1
		if Input.is_physical_key_pressed(KEY_S) or Input.is_physical_key_pressed(KEY_DOWN): movement.y += 1
		if Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT): movement.x -= 1
		if Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT): movement.x += 1
		if Input.is_physical_key_pressed(KEY_Q): yaw += delta * 0.8
		if Input.is_physical_key_pressed(KEY_E): yaw -= delta * 0.8
		var right := Vector3(cos(yaw), 0, -sin(yaw))
		var forward := Vector3(sin(yaw), 0, cos(yaw))
		camera_target += (right * movement.x + forward * movement.y) * delta * distance * 0.35
		camera_target.x = clampf(camera_target.x, 0, 200)
		camera_target.z = clampf(camera_target.z, 0, 200)
	_update_camera()
	_update_preview()
	ui_timer += delta
	if ui_timer >= 0.2:
		ui_timer = 0
		DebugLog.flush_engine_errors()
		if log_panel.visible and log_revision != DebugLog.revision:
			log_revision = DebugLog.revision
			log_text.text = DebugLog.tail()
			log_text.scroll_vertical = log_text.get_line_count()
		_refresh_summary()
		_refresh_live_details()
		view.show_path(_selected_settler())
	if notice_time > 0:
		notice_time -= delta
		if notice_time <= 0: notice.text = ""

func _update_camera() -> void:
	camera.position = camera_target + Vector3(sin(yaw) * cos(tilt), sin(tilt), cos(yaw) * cos(tilt)) * distance
	camera.look_at(camera_target)

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed:
		match event.button_index:
			MOUSE_BUTTON_WHEEL_UP: distance = maxf(14, distance * 0.9)
			MOUSE_BUTTON_WHEEL_DOWN: distance = minf(270, distance / 0.9)
			MOUSE_BUTTON_LEFT:
				if not build_kind.is_empty():
					_place_at(event.position)
				else:
					_pick(event.position)
			MOUSE_BUTTON_RIGHT:
				if not build_kind.is_empty():
					_cancel_build()
				else:
					_context_order(event.position, event.shift_pressed)
	if event is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_MIDDLE):
		yaw -= event.relative.x * 0.006
		tilt = clampf(tilt + event.relative.y * 0.004, 0.4, 1.35)
	if event is InputEventKey and event.pressed and not event.echo:
		match event.physical_keycode:
			KEY_ESCAPE:
				if log_panel.visible: log_panel.hide()
				elif not build_kind.is_empty(): _cancel_build()
				else: _set_build_panel(false)
			KEY_B: _set_build_panel(not build_panel.visible)
			KEY_R:
				if not build_kind.is_empty(): build_rotation = (build_rotation + 1) % 4
			KEY_SPACE: _toggle_pause()
			KEY_F: _focus_selected()
			KEY_F5: _save()
			KEY_F9: _load()

func _ground_point(screen: Vector2) -> Variant:
	return Plane(Vector3.UP, 0).intersects_ray(camera.project_ray_origin(screen), camera.project_ray_normal(screen))

func _context_order(screen: Vector2, force_move: bool = false) -> void:
	var s := _selected_settler()
	if s == null: return
	var target: Dictionary = {}
	var origin := camera.project_ray_origin(screen)
	var query := PhysicsRayQueryParameters3D.create(origin, origin + camera.project_ray_normal(screen) * 700)
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	if not force_move and not hit.is_empty():
		var collider: Object = hit.collider
		var category: String = str(collider.get_meta("category", ""))
		if category in ["building", "resource"]:
			target = {"kind": category, "id": int(collider.get_meta("entity_id", -1))}
	var point: Variant = _ground_point(screen)
	if not force_move and target.is_empty() and point != null:
		target = state.nearby_work_target(point)
	if not target.is_empty():
		var accepted: bool = false
		if target.kind == "building":
			accepted = state.assign(s, "Work", int(target.id))
		else:
			accepted = state.assign_resource(s, int(target.id))
		DebugLog.write("INFO" if accepted else "WARN", "context_assignment", {"settler": s.id, "target": target, "accepted": accepted}, state.elapsed)
		message("%s assigned to %s." % [s.display_name, state.get_building(target.id).display_name if target.kind == "building" else Definitions.RESOURCE_TYPES[state.resources[target.id].kind].name] if accepted else "Cannot assign: no worker slot, exhausted resource, or unreachable target.")
		_show_settler(s)
		return
	if point != null:
		if state.command_move(s, Definitions.world_tile(point)):
			message("%s is walking at %.1f m/s." % [s.display_name, s.walking_speed()])
			_show_settler(s)
		else: message("That destination is blocked or unreachable.")

func _pick(screen: Vector2) -> void:
	var origin := camera.project_ray_origin(screen)
	var query := PhysicsRayQueryParameters3D.create(origin, origin + camera.project_ray_normal(screen) * 700)
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty():
		selected_kind = ""
		selected_id = -1
		view.selection.visible = false
		roster.deselect_all()
		_show_overview()
		return
	var collider: Object = hit.collider
	_select(str(collider.get_meta("category", "")), int(collider.get_meta("entity_id", -1)))

func _select(kind: String, id: int) -> void:
	_cancel_build()
	selected_kind = kind
	selected_id = id
	match kind:
		"settler":
			var s := _selected_settler()
			if s == null: return
			view.select_at(s.position, Vector2(1.3, 1.3))
			_show_settler(s)
			for i in range(state.settlers.size()):
				if state.settlers[i].id == id:
					roster.select(i)
					roster.ensure_current_is_visible()
		"building":
			var b := state.get_building(id)
			view.select_at(b.world_position(), Vector2(b.footprint()) * 2)
			_show_building(b)
		"resource":
			var r: Dictionary = state.resources[id]
			view.select_at(Definitions.tile_center(r.tile), Vector2(2, 2))
			_show_resource(r)

func _selected_settler() -> SettlerData:
	if selected_kind != "settler": return null
	for s in state.settlers:
		if s.id == selected_id: return s
	return null

func _update_preview() -> void:
	if build_kind.is_empty():
		view.preview.visible = false
		return
	var point: Variant = _ground_point(get_viewport().get_mouse_position())
	if point == null: return
	var tile := Definitions.world_tile(point)
	var error := state.placement_error(build_kind, tile, build_rotation)
	var key: String = "%s:%s:%d:%s" % [build_kind, tile, build_rotation, error]
	if key != last_preview:
		last_preview = key
		view.show_preview(build_kind, tile, build_rotation, error.is_empty())
		build_hint.text = "%s · tile %d, %d · R rotate · right-click cancel" % [Definitions.BUILDINGS[build_kind].name, tile.x, tile.y] if error.is_empty() else error

func _place_at(screen: Vector2) -> void:
	var point: Variant = _ground_point(screen)
	if point == null: return
	var tile := Definitions.world_tile(point)
	var error := state.placement_error(build_kind, tile, build_rotation)
	if not error.is_empty():
		DebugLog.write("WARN", "placement_rejected", {"kind": build_kind, "tile": str(tile), "reason": error}, state.elapsed)
		message(error)
		return
	var b := state.place_building(build_kind, tile, build_rotation)
	view.refresh_buildings()
	message("%s placed. Select it to inspect or edit." % b.display_name)
	_select("building", b.id)

func _cancel_build() -> void:
	build_kind = ""
	last_preview = ""
	view.preview.visible = false
	if build_hint != null:
		build_hint.text = "Construction sandbox · free, instant placement · 1 tile = 2 m"

func _begin_build(kind: String) -> void:
	build_kind = kind
	build_rotation = 0
	last_preview = ""
	message("Place %s on clear land. R rotates the entrance." % Definitions.BUILDINGS[kind].name)

func _focus_selected() -> void:
	var s := _selected_settler()
	if s != null:
		camera_target = s.position
	elif selected_kind == "building":
		camera_target = state.get_building(selected_id).world_position()
	elif selected_kind == "resource":
		camera_target = Definitions.tile_center(state.resources[selected_id].tile)
	distance = 35

func _toggle_pause() -> void:
	if speed > 0:
		previous_speed = speed
		speed = 0
	else:
		speed = previous_speed

func _style(color: Color, radius: int = 10) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = color
	style.corner_radius_top_left = radius
	style.corner_radius_top_right = radius
	style.corner_radius_bottom_left = radius
	style.corner_radius_bottom_right = radius
	style.content_margin_left = 14
	style.content_margin_right = 14
	style.content_margin_top = 10
	style.content_margin_bottom = 10
	return style

func _label(parent: Node, text: String, size: int = 15, color: Color = CREAM) -> Label:
	var label := Label.new()
	label.text = text
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_color", color)
	parent.add_child(label)
	return label

func _paragraph(parent: Node, text: String, color: Color = MUTED) -> Label:
	var label := _label(parent, text, 14, color)
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return label

func _button(parent: Node, text: String, callback: Callable) -> Button:
	var button := Button.new()
	button.text = text
	button.custom_minimum_size.y = 34
	button.pressed.connect(func() -> void:
		DebugLog.write("DEBUG", "ui_action", {"button": text, "selected_kind": selected_kind, "selected_id": selected_id}, state.elapsed)
		callback.call())
	button.focus_mode = Control.FOCUS_NONE
	parent.add_child(button)
	return button

func _row(parent: Node) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	parent.add_child(row)
	return row

func _panel(rect: Rect2) -> VBoxContainer:
	var panel := PanelContainer.new()
	panel.position = rect.position
	panel.size = rect.size
	panel.add_theme_stylebox_override("panel", _style(Color("1c2b29")))
	ui.add_child(panel)
	var content := VBoxContainer.new()
	content.add_theme_constant_override("separation", 10)
	panel.add_child(content)
	return content

func _create_ui() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	ui = Control.new()
	ui.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	ui.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(ui)
	var theme := Theme.new()
	theme.default_font_size = 14
	theme.set_color("font_color", "Label", CREAM)
	theme.set_color("font_color", "Button", CREAM)
	theme.set_stylebox("normal", "Button", _style(Color("30433e"), 6))
	theme.set_stylebox("hover", "Button", _style(Color("476053"), 6))
	theme.set_stylebox("pressed", "Button", _style(Color("65755b"), 6))
	theme.set_stylebox("normal", "LineEdit", _style(Color("14221f"), 5))
	theme.set_stylebox("focus", "LineEdit", _style(Color("314d40"), 5))
	theme.set_color("font_color", "LineEdit", CREAM)
	theme.set_stylebox("panel", "ItemList", _style(Color("172622"), 6))
	theme.set_stylebox("selected", "ItemList", _style(Color("435a48"), 4))
	theme.set_color("font_color", "ItemList", CREAM)
	ui.theme = theme
	var top := _panel(Rect2(18, 16, 1404, 72))
	var heading := _row(top)
	var title := VBoxContainer.new()
	title.custom_minimum_size.x = 300
	heading.add_child(title)
	_label(title, "PROJECT REBIRTH", 24, GOLD)
	_label(title, "THE VALLEY  /  FOUNDING CAMP", 11, MUTED)
	metrics = _label(heading, "", 16)
	metrics.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	clock_label = _label(heading, "", 14, GOLD)
	_button(heading, "Pause / play", _toggle_pause)
	for rate in [1, 4, 12]:
		_button(heading, "%d×" % rate, func() -> void: speed = rate; previous_speed = rate)
	var left := _panel(Rect2(18, 102, 230, 628))
	founders_panel = left.get_parent()
	_label(left, "THE FOUNDERS", 17, GOLD)
	_label(left, "20 people · select to inspect", 12, MUTED)
	roster = ItemList.new()
	roster.custom_minimum_size.y = 328
	roster.size_flags_vertical = Control.SIZE_EXPAND_FILL
	roster.add_theme_constant_override("v_separation", 4)
	roster.item_selected.connect(func(index: int) -> void: _select("settler", state.settlers[index].id))
	roster.item_activated.connect(func(_index: int) -> void: _focus_selected())
	left.add_child(roster)
	_label(left, "COMMUNAL STOCK", 13, GOLD)
	stock_label = _label(left, "", 13)
	var saves := _row(left)
	_button(saves, "Save · F5", _save)
	_button(saves, "Load · F9", _load)
	var right := PanelContainer.new()
	right.position = Vector2(1102, 102)
	right.size = Vector2(320, 628)
	right.add_theme_stylebox_override("panel", _style(Color("1c2b29")))
	ui.add_child(right)
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	right.add_child(scroll)
	inspector = VBoxContainer.new()
	inspector.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	inspector.add_theme_constant_override("separation", 9)
	scroll.add_child(inspector)
	notice = _label(ui, "", 15, GOLD)
	notice.position = Vector2(338, 692)
	notice.size = Vector2(744, 48)
	notice.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	notice.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var bottom := _panel(Rect2(18, 748, 1404, 136))
	build_hint = _label(bottom, "Construction sandbox · free, instant placement · 1 tile = 2 m", 13, GOLD)
	var actions := _row(bottom)
	build_toggle = _button(actions, "Build · B", func() -> void: _set_build_panel(not build_panel.visible))
	build_toggle.custom_minimum_size = Vector2(190, 45)
	_button(actions, "Founders", func() -> void: _set_build_panel(false))
	_button(actions, "Debug log", func() -> void: log_panel.visible = not log_panel.visible)
	_label(actions, "Select a settler, then right-click on or near a workplace or resource to assign.", 14)
	_label(bottom, "WASD pan   ·   Q / E orbit   ·   wheel zoom   ·   middle-drag tilt   ·   right-click assign / move   ·   F focus   ·   Space pause", 12, MUTED)
	_create_build_panel()
	_create_log_panel()

func _create_build_panel() -> void:
	build_panel = PanelContainer.new()
	build_panel.position = Vector2(18, 102)
	build_panel.size = Vector2(302, 628)
	build_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	build_panel.add_theme_stylebox_override("panel", _style(Color("1c2b29")))
	ui.add_child(build_panel)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 10)
	build_panel.add_child(column)
	var heading := _row(column)
	var title := _label(heading, "BUILD", 19, GOLD)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_button(heading, "Close", func() -> void: _set_build_panel(false))
	_label(column, "5 buildings · free placement", 13)
	build_scroll = ScrollContainer.new()
	build_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	build_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	column.add_child(build_scroll)
	var catalog := VBoxContainer.new()
	catalog.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	catalog.add_theme_constant_override("separation", 12)
	build_scroll.add_child(catalog)
	for kind in Definitions.BUILDINGS:
		var definition: Dictionary = Definitions.BUILDINGS[kind]
		var card := PanelContainer.new()
		card.add_theme_stylebox_override("panel", _style(Color("2b3d36"), 7))
		catalog.add_child(card)
		var body := VBoxContainer.new()
		body.add_theme_constant_override("separation", 7)
		card.add_child(body)
		var name_label := _label(body, definition.name, 16, GOLD)
		name_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		_label(body, "%d × %d tiles  /  %d worker slots" % [definition.size.x, definition.size.y, definition.workers], 12)
		_paragraph(body, definition.description, CREAM)
		_button(body, "Place " + str(kind).capitalize(), _begin_build.bind(kind))
	build_panel.hide()

func _set_build_panel(open: bool) -> void:
	build_panel.visible = open
	founders_panel.visible = not open
	build_toggle.text = "Close build · B" if open else "Build · B"
	if not open: _cancel_build()
	DebugLog.write("DEBUG", "build_panel", {"open": open}, state.elapsed)

func _create_log_panel() -> void:
	log_panel = PanelContainer.new()
	log_panel.position = Vector2(335, 115)
	log_panel.size = Vector2(750, 560)
	log_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	log_panel.add_theme_stylebox_override("panel", _style(Color("172622")))
	ui.add_child(log_panel)
	var column := VBoxContainer.new()
	log_panel.add_child(column)
	var heading := _row(column)
	var title := _label(heading, "SESSION LOG", 18, GOLD)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_button(heading, "Close", func() -> void: log_panel.hide())
	var location := _paragraph(column, ProjectSettings.globalize_path(DebugLog.path), CREAM)
	location.tooltip_text = location.text
	log_text = TextEdit.new()
	log_text.editable = false
	log_text.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	log_text.size_flags_vertical = Control.SIZE_EXPAND_FILL
	log_text.add_theme_font_size_override("font_size", 12)
	log_text.add_theme_color_override("font_readonly_color", CREAM)
	column.add_child(log_text)
	_label(column, "Local JSONL · latest 150 events shown · files flushed after every event", 12)
	log_panel.hide()

func _clear_inspector() -> void:
	happy_slider = null
	health_slider = null
	access_sliders.clear()
	carry_amount_control = null
	carry_goods_control = null
	live_details = null
	for child in inspector.get_children():
		inspector.remove_child(child)
		child.queue_free()

func _show_overview() -> void:
	_clear_inspector()
	_label(inspector, "A PLACE TO BEGIN", 19, GOLD)
	_paragraph(inspector, "Twenty settlers. A sheltered valley. The beginnings of a new civilisation.", CREAM)
	_label(inspector, "01   Make camp", 16, GOLD)
	_paragraph(inspector, "Open Build (B), choose a building in the left panel, move its footprint onto clear land, and click to place. R rotates it.")
	_label(inspector, "02   Put people to work", 16, GOLD)
	_paragraph(inspector, "Select a founder from the list or the map. Assign gathering or a workplace in their inspector.")
	_label(inspector, "03   Watch the connections", 16, GOLD)
	_paragraph(inspector, "Gatherers carry resources to the stockpile. Staffed buildings use communal inputs and produce bricks, fittings, water and hot water.")
	_label(inspector, "PROTOTYPE RULES", 13, GOLD)
	_paragraph(inspector, "100 × 100 tiles · 2 m per tile\nEmpty-handed: 0.3 m/s\nCarrying any amount: 0.2 m/s\nEconomy tick: 0.5 simulated seconds\nOne game hour: 60 simulated seconds")
	var needs := CheckButton.new()
	needs.text = "Simulate wellbeing"
	needs.button_pressed = state.needs_enabled
	needs.toggled.connect(func(value: bool) -> void: state.needs_enabled = value)
	inspector.add_child(needs)
	_paragraph(inspector, "Construction is free and instant in this sandbox. Buildings use shared stock directly; pipes, construction labour, unlocks and independence come later.")

func _name_field(value: String, callback: Callable) -> void:
	var edit := LineEdit.new()
	edit.text = value
	edit.placeholder_text = "Name"
	edit.max_length = 40
	inspector.add_child(edit)
	edit.text_changed.connect(func(value: String) -> void:
		callback.call(value)
		DebugLog.write("DEBUG", "attribute_edited", {"kind": selected_kind, "id": selected_id, "attribute": "name", "value": value}, state.elapsed))

func _spin(parent: Node, value: float, minimum: float, maximum: float, step: float = 1) -> SpinBox:
	var control := SpinBox.new()
	control.min_value = minimum
	control.max_value = maximum
	control.step = step
	control.update_on_text_changed = true
	control.value = value
	control.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	parent.add_child(control)
	return control

func _slider(title: String, value: float, minimum: float, maximum: float, callback: Callable) -> HSlider:
	var heading := _row(inspector)
	var label := _label(heading, title, 13)
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var number := _label(heading, "%+.1f" % value, 13, GOLD)
	var slider := HSlider.new()
	slider.min_value = minimum
	slider.max_value = maximum
	slider.step = 0.1
	slider.value = value
	slider.custom_minimum_size.y = 18
	inspector.add_child(slider)
	slider.value_changed.connect(func(v: float) -> void:
		number.text = "%+.1f" % v
		callback.call(v)
		DebugLog.write("DEBUG", "attribute_edited", {"kind": selected_kind, "id": selected_id, "attribute": title, "value": v}, state.elapsed))
	slider.set_meta("value_label", number)
	return slider

func _show_settler(s: SettlerData) -> void:
	_clear_inspector()
	_label(inspector, "SETTLER  /  %03d" % s.id, 13, GOLD)
	_name_field(s.display_name, func(value: String) -> void: s.display_name = value; _refresh_roster())
	live_details = _label(inspector, "", 13, MUTED)
	_button(inspector, "Focus on settler · F", _focus_selected)
	_label(inspector, "ASSIGNMENT", 13, GOLD)
	var jobs := OptionButton.new()
	jobs.add_item("Unassigned / rest")
	jobs.set_item_metadata(0, {"job": "Idle", "id": -1})
	for good in Definitions.RESOURCE_TYPES:
		jobs.add_item("Gather · " + Definitions.RESOURCE_TYPES[good].name)
		jobs.set_item_metadata(jobs.item_count - 1, {"job": good, "id": -1})
	for b in state.buildings:
		if int(Definitions.BUILDINGS[b.kind].workers) > 0:
			jobs.add_item("Work · " + b.display_name)
			jobs.set_item_metadata(jobs.item_count - 1, {"job": "Work", "id": b.id})
	for index in range(jobs.item_count):
		var data: Dictionary = jobs.get_item_metadata(index)
		if data.job == s.job and int(data.id) == s.workplace_id: jobs.select(index)
	jobs.item_selected.connect(func(index: int) -> void:
		var data: Dictionary = jobs.get_item_metadata(index)
		if state.assign(s, data.job, int(data.id)):
			message("Assignment updated for " + s.display_name)
		else:
			message("Workplace is full or unreachable.")
			_show_settler.call_deferred(s))
	inspector.add_child(jobs)
	_label(inspector, "WELLBEING  /  EDITABLE", 13, GOLD)
	happy_slider = _slider("Happiness", s.happiness, -10, 10, func(v: float) -> void: s.happiness = v)
	health_slider = _slider("Health", s.health, -10, 10, func(v: float) -> void: s.health = v)
	access_sliders["food_access"] = _slider("Food access", s.food_access, 0, 1, func(v: float) -> void: s.food_access = v)
	access_sliders["hot_water_access"] = _slider("Hot water comfort", s.hot_water_access, 0, 1, func(v: float) -> void: s.hot_water_access = v)
	access_sliders["entertainment_access"] = _slider("Entertainment access", s.entertainment_access, 0, 1, func(v: float) -> void: s.entertainment_access = v)
	_paragraph(inspector, "Debug edits apply immediately. Food and hot water refresh from stock each game hour while wellbeing is enabled.")
	_label(inspector, "CARRIED GOODS", 13, GOLD)
	var carry_row := _row(inspector)
	var goods := OptionButton.new()
	carry_goods_control = goods
	goods.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for good in state.stock:
		goods.add_item(good.capitalize())
		goods.set_item_metadata(goods.item_count - 1, good)
		if s.carried_good == good: goods.select(goods.item_count - 1)
	carry_row.add_child(goods)
	goods.item_selected.connect(func(index: int) -> void:
		s.carried_good = goods.get_item_metadata(index)
		DebugLog.write("DEBUG", "attribute_edited", {"kind": "settler", "id": s.id, "attribute": "carried_good", "value": s.carried_good}, state.elapsed))
	var amount := _spin(carry_row, s.carried_amount, 0, 999)
	carry_amount_control = amount
	amount.value_changed.connect(func(value: float) -> void:
		s.carried_amount = int(value)
		DebugLog.write("DEBUG", "attribute_edited", {"kind": "settler", "id": s.id, "attribute": "carried_amount", "value": s.carried_amount}, state.elapsed))
	_label(inspector, "POSITION  /  METRES", 13, GOLD)
	var pos_row := _row(inspector)
	_label(pos_row, "X", 12)
	var x := _spin(pos_row, s.position.x, 0, 199.99, 0.1)
	_label(pos_row, "Z", 12)
	var z := _spin(pos_row, s.position.z, 0, 199.99, 0.1)
	_button(inspector, "Apply position (debug teleport)", func() -> void:
		if state.teleport(s, Vector3(x.value, 0, z.value)):
			message("Position updated; assignment cleared.")
			_show_settler.call_deferred(s)
		else: message("Position is outside the map or blocked."))
	_refresh_live_details()

func _show_building(b: BuildingData) -> void:
	_clear_inspector()
	var d: Dictionary = Definitions.BUILDINGS[b.kind]
	_label(inspector, "BUILDING  /  %03d" % b.id, 13, GOLD)
	_name_field(b.display_name, func(value: String) -> void: b.display_name = value)
	_paragraph(inspector, d.description, CREAM)
	live_details = _label(inspector, "", 13, MUTED)
	_button(inspector, "Focus on building · F", _focus_selected)
	var enabled := CheckButton.new()
	enabled.text = "Building enabled"
	enabled.button_pressed = b.enabled
	enabled.toggled.connect(func(value: bool) -> void:
		b.enabled = value
		DebugLog.write("DEBUG", "attribute_edited", {"kind": "building", "id": b.id, "attribute": "enabled", "value": value}, state.elapsed))
	inspector.add_child(enabled)
	_slider("Condition / %", b.condition, 0, 100, func(value: float) -> void: b.condition = value)
	if int(d.workers) > 0:
		_label(inspector, "WORKERS", 13, GOLD)
		for s in state.settlers:
			if s.workplace_id == b.id:
				_button(inspector, s.display_name + " · unassign", func() -> void: state.assign(s, "Idle"); _show_building.call_deferred(b))
		_button(inspector, "Assign next idle settler", func() -> void:
			for s in state.settlers:
				if s.job == "Idle" and s.path.is_empty():
					if state.assign(s, "Work", b.id):
						message(s.display_name + " assigned.")
						_show_building.call_deferred(b)
						return
			message("No available worker slot or reachable idle settler."))
	_label(inspector, "TILE ANCHOR  /  EDITABLE", 13, GOLD)
	var pos_row := _row(inspector)
	_label(pos_row, "X", 12)
	var x := _spin(pos_row, b.tile.x, 0, 99)
	_label(pos_row, "Z", 12)
	var z := _spin(pos_row, b.tile.y, 0, 99)
	var rotation := OptionButton.new()
	for degrees in [0, 90, 180, 270]: rotation.add_item("Rotation · %d°" % degrees)
	rotation.select(b.quarter_turns)
	inspector.add_child(rotation)
	_button(inspector, "Apply placement", func() -> void:
		var error := state.relocate_building(b, Vector2i(int(x.value), int(z.value)), rotation.selected)
		if error.is_empty():
			view.refresh_buildings()
			view.select_at(b.world_position(), Vector2(b.footprint()) * 2)
			message("Placement updated; walking routes recalculated.")
		else: message(error))
	_paragraph(inspector, "Position is derived from the tile anchor and footprint. Occupied tiles and entrances are validated before changes.")
	_refresh_live_details()

func _show_resource(r: Dictionary) -> void:
	_clear_inspector()
	_label(inspector, "RESOURCE  /  %03d" % r.id, 13, GOLD)
	_label(inspector, Definitions.RESOURCE_TYPES[r.kind].name, 20)
	live_details = _label(inspector, "", 14, MUTED)
	_button(inspector, "Focus on resource · F", _focus_selected)
	_button(inspector, "Assign next idle gatherer", func() -> void:
		for s in state.settlers:
			if s.job == "Idle" and s.path.is_empty():
				state.assign(s, r.kind)
				message(s.display_name + " assigned to gather " + r.kind + ".")
				return
		message("No idle settler available."))
	_paragraph(inspector, "Gatherers choose the nearest reachable deposit of this type, collect up to 3 units and return them to the communal stockpile.")
	_paragraph(inspector, "Deposits are finite in this prototype. Wildlife is a placeholder gathering source; hunting and ecology are not simulated.")
	_refresh_live_details()

func _refresh_live_details() -> void:
	if live_details == null: return
	if selected_kind == "settler":
		var s := _selected_settler()
		if s == null: return
		live_details.text = "%s\nPosition  %.2f, %.2f, %.2f m\nTile  %d, %d  ·  speed %.1f m/s\nCarrying  %d %s\nWorked  %.1f h / preceding week" % [s.activity, s.position.x, s.position.y, s.position.z, Definitions.world_tile(s.position).x, Definitions.world_tile(s.position).y, s.walking_speed(), s.carried_amount, s.carried_good, s.work_hours(state.elapsed)]
		for pair in [[happy_slider, s.happiness], [health_slider, s.health]]:
			var slider: HSlider = pair[0]
			if slider != null and not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
				slider.set_value_no_signal(pair[1])
				slider.get_meta("value_label").text = "%+.1f" % pair[1]
		if not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
			for property in access_sliders:
				var slider: HSlider = access_sliders[property]
				slider.set_value_no_signal(s.get(property))
				slider.get_meta("value_label").text = "%+.1f" % s.get(property)
			if carry_amount_control != null and not carry_amount_control.get_line_edit().has_focus():
				carry_amount_control.set_value_no_signal(s.carried_amount)
			if carry_goods_control != null:
				for index in range(carry_goods_control.item_count):
					if carry_goods_control.get_item_metadata(index) == s.carried_good:
						carry_goods_control.select(index)
	elif selected_kind == "building":
		var b := state.get_building(selected_id)
		var p := b.world_position()
		var count: int = 0
		for s in state.settlers:
			if s.workplace_id == b.id: count += 1
		live_details.text = "%s\nPosition  %.1f, %.1f, %.1f m\nFootprint  %d × %d tiles\nStaff  %d / %d  ·  batches %d" % [b.status, p.x, p.y, p.z, b.footprint().x, b.footprint().y, count, Definitions.BUILDINGS[b.kind].workers, b.batches]
	elif selected_kind == "resource":
		var r: Dictionary = state.resources[selected_id]
		live_details.text = "%d units remaining\nTile  %d, %d" % [r.amount, r.tile.x, r.tile.y]

func _refresh_roster() -> void:
	roster.clear()
	for s in state.settlers:
		roster.add_item("%02d   %s" % [s.id, s.display_name])
		if selected_kind == "settler" and selected_id == s.id: roster.select(roster.item_count - 1)

func _refresh_summary() -> void:
	var happiness: float = 0
	var health: float = 0
	for s in state.settlers:
		happiness += s.happiness
		health += s.health
	metrics.text = "20 settlers    /    Happiness %+.1f    /    Health %+.1f" % [happiness / 20, health / 20]
	var hours: int = int(state.elapsed / 60)
	clock_label.text = "DAY %02d · %02d:00\n%s · tick 0.5s" % [1 + hours / 24, hours % 24, "PAUSED" if speed == 0 else "%d× speed" % speed]
	stock_label.text = "Wood %d    Coal %d\nScrap %d    Glass %d\nClay %d    Bricks %d\nParts %d    Hides %d\nFood %d    Water %d\nHot water %d" % [state.stock.wood, state.stock.coal, state.stock.scrap, state.stock.glass, state.stock.clay, state.stock.brick, state.stock.parts, state.stock.hides, state.stock.berries + state.stock.mushrooms + state.stock.fish, state.stock.water, state.stock.hot_water]

func message(text: String) -> void:
	DebugLog.write("INFO", "ui_notice", {"message": text}, state.elapsed)
	notice.text = text
	notice_time = 7

func _save() -> void:
	var result := state.save_to(SAVE_PATH)
	message("Settlement saved locally." if result == OK else "Save failed: " + error_string(result))

func _load() -> void:
	var loaded := WorldState.load_from(SAVE_PATH)
	if loaded == null:
		DebugLog.write("WARN", "load_failed", {"path": SAVE_PATH}, state.elapsed)
		message("No valid saved settlement found. Press F5 to save first.")
		return
	state = loaded
	selected_kind = ""
	selected_id = -1
	_cancel_build()
	_create_view()
	_refresh_roster()
	_show_overview()
	_refresh_summary()
	message("Settlement loaded. Assignments restored; manual move commands reset.")

func _smoke_test() -> void:
	await get_tree().process_frame
	var tent := state.place_building("tent", Vector2i(42, 40), 0)
	var kiln := state.place_building("kiln", Vector2i(53, 42), 0)
	assert(tent != null and kiln != null)
	view.refresh_buildings()
	_select("settler", state.settlers[0].id)
	assert(state.command_move(state.settlers[0], Vector2i(52, 51)))
	await get_tree().create_timer(0.5).timeout
	_select("building", kiln.id)
	await get_tree().process_frame
	_select("resource", 0)
	await get_tree().process_frame
	_select("settler", state.settlers[0].id)
	print("UI_SMOKE_PASS: world, inspector variants, selection and movement initialized")
	get_tree().quit()
