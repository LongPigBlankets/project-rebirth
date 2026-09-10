extends Node3D

const Accordion = preload("res://scripts/settler_accordion.gd")
const CameraRig = preload("res://scenes/camera_rig.tscn")
const GoodsGraph = preload("res://scripts/goods_graph.gd")
const ResearchPanel = preload("res://scripts/research_panel.gd")
const GameMenu=preload("res://scripts/game_menu.gd")
const ShadowSettings=preload("res://scripts/shadow_settings.gd")
var shadow_settings=ShadowSettings.new()
var game_menu: GameMenu
var menu_button: Button
var menu_previous_speed: float=1

const SAVE_PATH: String = "user://settlement.json"
const CREAM := Color("e9e6d9")
const MUTED := Color("9eafa6")
const GOLD := Color("dcc18a")
var state := WorldState.new()
var view: WorldView
var camera_controller = CameraRig.instantiate()
# Compatibility accessors for selection/focus callers. Camera state belongs to the rig.
var camera: Camera3D:
	get: return camera_controller.camera
var camera_target: Vector3:
	get: return camera_controller.target
	set(value): camera_controller.target = value
var yaw: float:
	get: return camera_controller.yaw
	set(value): camera_controller.yaw = value
var tilt: float:
	get: return camera_controller.tilt
	set(value): camera_controller.tilt = value
var distance: float:
	get: return camera_controller.distance
	set(value): camera_controller.distance = value
var speed: float = 1
var previous_speed: float = 1
var selected_kind: String = ""
var selected_id: int = -1
var build_kind: String = ""
var build_rotation: int = 0
var last_preview: String = ""
var ui: Control
var inspector: VBoxContainer
var roster: Accordion
var goods_graph: GoodsGraph
var research_panel: ResearchPanel
var stock_label: Label
var food_button: Button
var food_popup: PanelContainer
var food_breakdown: Label
var metrics: Label
var clock_label: Label
var notice: Label
var build_hint: Label
var live_details: Label
var top_bar: PanelContainer
var happy_slider: HSlider
var health_slider: HSlider
var access_sliders: Dictionary = {}
var component_sliders: Dictionary = {}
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
	shadow_settings.load_preferences()
	_create_view()
	add_child(camera_controller)
	_update_camera()
	_create_ui()
	game_menu=GameMenu.new()
	game_menu.preferences=shadow_settings
	ui.add_child(game_menu)
	game_menu.resumed.connect(func() -> void:
		speed=menu_previous_speed
		camera_controller.input_blocked=false)
	game_menu.settings_applied.connect(func() -> void:
		shadow_settings.apply_to(view,distance)
		message("Shadow settings applied."))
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
	shadow_settings.apply_to(view,distance)

func _physics_process(delta: float) -> void:
	if speed > 0:
		state.advance_real_seconds(delta, speed)
	view.update_people()
	if not game_menu.visible: view.update_lighting(speed)
	shadow_settings.update_distance(view,distance)
	if selected_kind == "settler":
		var s := _selected_settler()
		if s != null:
			view.selection.position = s.position + Vector3.UP * state.walking_surface_height(s.position)

func _process(delta: float) -> void:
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
		if research_panel.visible: research_panel.refresh()
		_refresh_live_details()
		view.show_path(_selected_settler())
	if notice_time > 0:
		notice_time -= delta
		if notice_time <= 0: notice.text = ""

func _update_camera() -> void:
	camera_controller.update_camera()

func _input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and (event.physical_keycode==KEY_ESCAPE or event.keycode==KEY_ESCAPE):
		if game_menu.visible: game_menu.escape()
		else: _open_menu()
		get_viewport().set_input_as_handled()
		return
	if game_menu.visible:
		return
	if food_popup!=null and food_popup.visible:
		if event is InputEventMouseButton and event.pressed:
			var point:=ui.get_global_mouse_position()
			if not food_popup.get_global_rect().has_point(point) and not food_button.get_global_rect().has_point(point): food_popup.hide()
		elif event is InputEventKey and event.pressed and event.physical_keycode==KEY_ESCAPE:
			food_popup.hide()
			get_viewport().set_input_as_handled()
			return
	if not event is InputEventKey or not event.pressed or event.echo: return
	var focus := get_viewport().gui_get_focus_owner()
	if focus is LineEdit or focus is TextEdit: return
	match event.physical_keycode:
		KEY_T:
			_toggle_overlay("research")
			get_viewport().set_input_as_handled()
		KEY_G:
			_toggle_overlay("goods")
			get_viewport().set_input_as_handled()
		KEY_ESCAPE:
			if goods_graph.visible or research_panel.visible:
				_close_overlays()
				get_viewport().set_input_as_handled()

func _close_overlays() -> void:
	goods_graph.hide()
	research_panel.hide()
	camera_controller.input_blocked = false

func _open_menu() -> void:
	if game_menu.visible:
		game_menu.escape()
		return
	_close_overlays()
	_cancel_build()
	_set_build_panel(false)
	log_panel.hide()
	food_popup.hide()
	menu_previous_speed=speed
	speed=0
	camera_controller.input_blocked=true
	ui.move_child(game_menu,-1)
	game_menu.open_menu()

func _toggle_overlay(kind: String) -> void:
	var panel = goods_graph if kind == "goods" else research_panel
	var opening: bool = not panel.visible
	_close_overlays()
	if opening:
		_cancel_build()
		panel.show()
		if kind == "goods": goods_graph.show_all(state)
		else: research_panel.refresh()
		camera_controller.input_blocked = true

func _unhandled_input(event: InputEvent) -> void:
	if game_menu.visible: return
	if goods_graph.visible or research_panel.visible: return
	camera_controller.handle_input(event)
	if event is InputEventMouseButton and event.pressed:
		match event.button_index:
			MOUSE_BUTTON_LEFT:
				if event.meta_pressed or event.ctrl_pressed:
					_context_order(event.position, event.shift_pressed)
				elif not build_kind.is_empty():
					_place_at(event.position)
				else:
					_pick(event.position)
			MOUSE_BUTTON_RIGHT:
				if not build_kind.is_empty():
					_cancel_build()
				else:
					_context_order(event.position, event.shift_pressed)
	if event is InputEventKey and event.pressed and not event.echo:
		match event.physical_keycode:
			KEY_F11:
				DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN else DisplayServer.WINDOW_MODE_FULLSCREEN)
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
	var target: Dictionary = {}
	var origin := camera.project_ray_origin(screen)
	var query := PhysicsRayQueryParameters3D.create(origin, origin + camera.project_ray_normal(screen) * 700)
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	if not force_move and not hit.is_empty():
		var collider: Object = hit.collider
		var category: String = str(collider.get_meta("category", ""))
		if category in ["building", "resource", "ground_good"]:
			target = {"kind": category, "id": int(collider.get_meta("entity_id", -1))}
	var point: Variant = _ground_point(screen)
	if not force_move and target.is_empty() and point != null:
		target = state.nearby_work_target(point)
	if not target.is_empty():
		if target.kind=="ground_good":
			if s!=null:
				message(s.display_name+" will pick up these goods and wait." if state.assign_pickup(s,int(target.id)) else "Cannot pick up: full hands, unsupported goods, or no route.")
			return
		if target.kind == "resource" and not state.can_recover(state.resources[int(target.id)].good):
			message("Our settlers don't know how to recover this. They might need better tools.")
			return
		if s == null: return
		if target.kind == "building" and state.get_building(int(target.id)).kind == "bridge":
			if point != null and state.command_move(s, Definitions.world_tile(point)):
				message(s.display_name + " is walking onto the bridge.")
			else: message("That bridge crossing is unavailable.")
			return
		var accepted: bool = false
		if target.kind == "building":
			accepted = state.assign(s, "Work", int(target.id))
		else:
			accepted = state.assign_resource(s, int(target.id))
		DebugLog.write("INFO" if accepted else "WARN", "context_assignment", {"settler": s.id, "target": target, "accepted": accepted}, state.elapsed)
		message("%s assigned to %s." % [s.display_name, state.get_building(target.id).display_name if target.kind == "building" else Definitions.RESOURCE_TYPES[state.resources[target.id].good].name] if accepted else "Cannot assign: no worker slot, exhausted resource, or unreachable target.")
		_show_settler(s)
		return
	if point != null and s != null:
		if state.command_move(s, Definitions.world_tile(point)):
			message("%s is walking at %.2f m/game-s." % [s.display_name, s.walking_speed()])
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
	_set_build_panel(false)
	selected_kind = kind
	selected_id = id
	if kind != "settler": roster.deselect_all()
	match kind:
		"settler":
			var s := _selected_settler()
			if s == null: return
			view.select_at(s.position, Vector2(1.3, 1.3))
			_show_settler(s)
			roster.select_id(id)
		"building":
			var b := state.get_building(id)
			view.select_at(b.world_position(), Vector2(b.footprint()) * 2)
			_show_building(b)
		"resource":
			var r: Dictionary = state.resources[id]
			view.select_at(Definitions.tile_center(r.cell), Vector2(2, 2))
			_show_resource(r)
		"ground_good":
			var pile: Dictionary = state.ground_goods[id]
			view.select_at(Definitions.tile_center(pile.cell),Vector2(1.4,1.4))
			_clear_inspector()
			_label(inspector,"LOOSE GOODS",13,GOLD)
			_label(inspector,str(pile.good).capitalize(),20)
			live_details=_label(inspector,"",14,MUTED)
			_paragraph(inspector,"Select a settler, then secondary-click this pile to pick it up and wait. Secondary-click Storage to deliver carried goods.")
			_refresh_live_details()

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
		camera_target = Definitions.tile_center(state.resources[selected_id].cell)
	elif selected_kind == "ground_good":
		camera_target = Definitions.tile_center(state.ground_goods[selected_id].cell)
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
	var top := _panel(Rect2(0, 0, 1920, 80))
	top_bar = top.get_parent()
	top_bar.anchor_left = 0.0
	top_bar.anchor_top = 0.0
	top_bar.anchor_right = 1.0
	top_bar.anchor_bottom = 0.0
	top_bar.offset_left = 0.0
	top_bar.offset_top = 0.0
	top_bar.offset_right = 0.0
	top_bar.offset_bottom = 80.0
	var heading := _row(top)
	metrics = _label(heading, "", 12)
	metrics.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var stock := VBoxContainer.new()
	stock.custom_minimum_size.x = 560
	stock.add_theme_constant_override("separation", 1)
	heading.add_child(stock)
	stock_label = _label(stock, "", 12)
	food_button = _button(stock,"Food ▾",func() -> void:
		food_popup.position=food_button.get_global_rect().position+Vector2(0,food_button.size.y+8)
		food_popup.visible=not food_popup.visible
		ui.move_child(food_popup,-1))
	food_button.name="FoodBreakdownButton"
	food_button.custom_minimum_size.y=0
	food_button.flat=true
	food_button.add_theme_font_size_override("font_size",11)
	food_button.add_theme_stylebox_override("normal",StyleBoxEmpty.new())
	food_button.add_theme_stylebox_override("hover",StyleBoxEmpty.new())
	food_button.add_theme_stylebox_override("pressed",StyleBoxEmpty.new())
	food_popup=PanelContainer.new()
	food_popup.name="FoodBreakdown"
	food_popup.add_theme_stylebox_override("panel",_style(Color("1c2b29")))
	ui.add_child(food_popup)
	food_popup.hide()
	food_breakdown=Label.new()
	food_breakdown.custom_minimum_size=Vector2(270,210)
	food_popup.add_child(food_breakdown)
	clock_label = _label(heading, "", 13, GOLD)
	_button(heading, "Pause / play", _toggle_pause)
	for rate in [1, 2, 5, 10]:
		_button(heading, "%d×" % rate, func() -> void: speed = rate; previous_speed = rate)
	menu_button=_button(heading,"☰",_open_menu)
	menu_button.name="MenuButton"
	menu_button.tooltip_text="Menu · Esc"
	menu_button.add_theme_font_size_override("font_size",24)
	var left := _panel(Rect2(18, 96, 330, 812))
	founders_panel = left.get_parent()
	founders_panel.anchor_bottom = 1.0
	founders_panel.offset_bottom = -172.0
	roster = Accordion.new()
	roster.settler_selected.connect(func(id: int) -> void:
		_select("settler", id)
		_focus_selected())
	left.add_child(roster)
	var saves := _row(left)
	_button(saves, "Save · F5", _save)
	_button(saves, "Load · F9", _load)
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	left.add_child(scroll)
	inspector = VBoxContainer.new()
	inspector.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	inspector.add_theme_constant_override("separation", 9)
	scroll.add_child(inspector)
	notice = _label(ui, "", 15, GOLD)
	notice.anchor_left = 0.5
	notice.anchor_top = 1.0
	notice.anchor_right = 0.5
	notice.anchor_bottom = 1.0
	notice.offset_left = -600.0
	notice.offset_top = -222.0
	notice.offset_right = 600.0
	notice.offset_bottom = -174.0
	notice.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	notice.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var bottom := _panel(Rect2(18, 924, 1884, 140))
	var bottom_panel := bottom.get_parent() as PanelContainer
	bottom_panel.anchor_right = 1.0
	bottom_panel.anchor_top = 1.0
	bottom_panel.anchor_bottom = 1.0
	bottom_panel.offset_left = 18.0
	bottom_panel.offset_top = -156.0
	bottom_panel.offset_right = -18.0
	bottom_panel.offset_bottom = -16.0
	build_hint = _label(bottom, "Construction sandbox · free, instant placement · 1 tile = 2 m", 13, GOLD)
	var actions := _row(bottom)
	build_toggle = _button(actions, "Build · B", func() -> void: _set_build_panel(not build_panel.visible))
	build_toggle.custom_minimum_size = Vector2(190, 45)
	_button(actions, "Founders", func() -> void: _set_build_panel(false))
	_button(actions, "Debug log", func() -> void: log_panel.visible = not log_panel.visible)
	_button(actions, "Goods Graph · G", func() -> void: _toggle_overlay("goods"))
	_button(actions, "Research · T", func() -> void: _toggle_overlay("research"))
	_label(bottom, "Two-finger pan · pinch zoom · Shift + two fingers orbit/tilt · right-click or Command-click assign/move · WASD pan · F focus · Space pause · F11 fullscreen", 12, MUTED)
	_create_build_panel()
	_create_log_panel()
	goods_graph = GoodsGraph.new()
	goods_graph.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	goods_graph.closed.connect(_close_overlays)
	ui.add_child(goods_graph)
	goods_graph.hide()
	research_panel = ResearchPanel.new()
	research_panel.model = state.research
	research_panel.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	research_panel.add_theme_stylebox_override("panel", _style(Color("1c2b29")))
	research_panel.closed.connect(_close_overlays)
	ui.add_child(research_panel)
	research_panel.hide()

func _create_build_panel() -> void:
	build_panel = PanelContainer.new()
	build_panel.position = Vector2(18, 96)
	build_panel.size = Vector2(302, 812)
	build_panel.anchor_bottom = 1.0
	build_panel.offset_bottom = -172.0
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
	_label(column, "%d buildings · free placement" % Definitions.BUILDINGS.size(), 13)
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
	log_panel.anchor_left = 0.5
	log_panel.anchor_top = 0.5
	log_panel.position = Vector2(-375, -280)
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
	component_sliders.clear()
	carry_amount_control = null
	carry_goods_control = null
	live_details = null
	for child in inspector.get_children():
		inspector.remove_child(child)
		child.queue_free()

func _show_overview() -> void:
	_clear_inspector()
	_paragraph(inspector, "Select a settler, building or deposit to inspect it. Open Build (B) to make camp.")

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
	for component in ["food","water","sleep"]:
		var meter:=_slider(component.capitalize(),s.health_components[component],0,1,func(_v: float) -> void: pass)
		meter.editable=false
		meter.step=0.001
		component_sliders[component]=meter
	var fear_slider := _slider("Fear",0,0,100,func(_v: float) -> void: pass)
	fear_slider.editable=false
	fear_slider.get_meta("value_label").text="0%"
	live_details = _label(inspector, "", 13, MUTED)
	_button(inspector, "Focus on settler · F", _focus_selected)
	_button(inspector,"Drink water · river / storage",func() -> void:
		s.hold_seconds=0
		state.Needs.interrupt(state,s,"water")
		message(s.activity))
	_label(inspector, "ASSIGNMENT", 13, GOLD)
	var jobs := OptionButton.new()
	jobs.add_item("Unassigned / rest")
	jobs.set_item_metadata(0, {"job": "Idle", "id": -1})
	for good in Definitions.RESOURCE_TYPES:
		if not s.can_carry(good): continue
		jobs.add_item("Gather · " + Definitions.RESOURCE_TYPES[good].name)
		jobs.set_item_metadata(jobs.item_count - 1, {"job": good, "id": -1})
	for b in state.buildings:
		if int(Definitions.worker_slots(b.kind, b.current_recipe)) > 0:
			jobs.add_item("Work · " + b.display_name)
			jobs.set_item_metadata(jobs.item_count - 1, {"job": "Work", "id": b.id})
		jobs.add_item("Rest · " + b.display_name)
		jobs.set_item_metadata(jobs.item_count - 1, {"job": "Rest", "id": b.id})
	for index in range(jobs.item_count):
		var data: Dictionary = jobs.get_item_metadata(index)
		if data.job == s.job and int(data.id) == (s.resting_building_id if s.job == "Rest" else s.workplace_id): jobs.select(index)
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
	_label(inspector, "HEALTH & NEEDS  /  PERCENT", 13, GOLD)
	for component in ["warmth", "pollution", "disease"]:
		component_sliders[component] = _slider(component.capitalize(), s.health_components[component], 0, 1, func(v: float) -> void: s.health_components[component] = v)
		if component in ["food","water","sleep"]: component_sliders[component].editable=false
	_label(inspector,"Skills: "+str(s.skills)+"\nBasic Tool: "+("equipped" if s.basic_tool else "none")+" · "+s.bottle,12)
	access_sliders["hot_water_access"] = _slider("Hot water comfort", s.hot_water_access, 0, 1, func(v: float) -> void: s.hot_water_access = v)
	access_sliders["entertainment_access"] = _slider("Entertainment access", s.entertainment_access, 0, 1, func(v: float) -> void: s.entertainment_access = v)
	_paragraph(inspector, "Food lasts 24h, water 6h (24h bottled), rest 24h awake. Normal sleep is 22:00–06:00 inside a tent. Below 20% rest, settlers return for 8h recovery sleep. Move orders hold for 6h after arrival unless rest falls below 20%. Rowan has Exploration: search the far northwest within 10m to reveal a hidden cache. Repairing tools requires Mechanical skill.")
	_label(inspector, "CARRIED GOODS", 13, GOLD)
	var carry_row := _row(inspector)
	var goods := OptionButton.new()
	carry_goods_control = goods
	goods.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for good in state.stock:
		if not s.can_carry(good): continue
		goods.add_item(good.capitalize())
		goods.set_item_metadata(goods.item_count - 1, good)
		if s.carried_good == good: goods.select(goods.item_count - 1)
	carry_row.add_child(goods)
	goods.item_selected.connect(func(index: int) -> void:
		s.carried_good = goods.get_item_metadata(index)
		s.carried_amount = mini(s.carried_amount, s.carry_capacity(s.carried_good))
		DebugLog.write("DEBUG", "attribute_edited", {"kind": "settler", "id": s.id, "attribute": "carried_good", "value": s.carried_good}, state.elapsed))
	var amount := _spin(carry_row, s.carried_amount, 0, 3)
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
	var allowed: Array = Definitions.BUILDING_TYPES[b.kind].allowed_recipes
	if allowed.size() > 1:
		_label(inspector, "RECIPE", 13, GOLD)
		var recipe_picker := OptionButton.new()
		recipe_picker.name = "RecipePicker"
		for id in allowed:
			recipe_picker.add_item(Definitions.RECIPES[id].name)
			recipe_picker.set_item_disabled(recipe_picker.item_count-1,not state.recipe_unlocked(id))
			recipe_picker.set_item_metadata(recipe_picker.item_count - 1, id)
			if b.current_recipe == id: recipe_picker.select(recipe_picker.item_count - 1)
		recipe_picker.item_selected.connect(func(index: int) -> void:
			if state.set_recipe(b, recipe_picker.get_item_metadata(index)):
				message("Recipe changed; work progress restarted.")
				_refresh_live_details())
		inspector.add_child(recipe_picker)
	var enabled := CheckButton.new()
	enabled.text = "Building enabled"
	enabled.button_pressed = b.enabled
	enabled.toggled.connect(func(value: bool) -> void:
		b.enabled = value
		DebugLog.write("DEBUG", "attribute_edited", {"kind": "building", "id": b.id, "attribute": "enabled", "value": value}, state.elapsed))
	inspector.add_child(enabled)
	_slider("Condition / %", b.condition * 100.0, 0, 100, func(value: float) -> void: b.condition = value / 100.0)
	_slider("HP", b.hp, 0, DataSchema.normalize("building_type", Definitions.BUILDING_TYPES.get(b.kind)).max_hp, func(value: float) -> void: b.hp = value)
	_button(inspector, "Assign next idle settler to rest", func() -> void:
		for person in state.settlers:
			if person.job == "Idle" and state.assign_rest(person, b):
				message(person.display_name + " assigned to rest at " + b.display_name)
				return
		message("No idle settler or building is unavailable."))
	if Definitions.worker_slots(b.kind, b.current_recipe) > 0:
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
	_label(inspector, "River fishing" if r.get("site_type")=="river" else Definitions.RESOURCE_TYPES[r.good].name, 20)
	live_details = _label(inspector, "", 14, MUTED)
	_button(inspector, "Focus on resource · F", _focus_selected)
	_button(inspector, "Assign next idle gatherer", func() -> void:
		for s in state.settlers:
			if s.job == "Idle" and s.path.is_empty():
				if not s.can_carry(r.good):
					message("Our settlers don't know how to recover this. They might need better tools.")
					return
				if not state.assign_resource(s, int(r.id)):
					message("This deposit is exhausted or unreachable.")
					return
				message(s.display_name + " assigned to gather " + r.good + ".")
				return
		message("No idle settler available."))
	_paragraph(inspector, "Gatherers collect up to 3 units. They deliver to Storage or leave a visible ground pile beside a tent when no Storage exists.")
	_paragraph(inspector, "Renewable deposits replenish over each in-game day. Other deposits are finite.")
	_refresh_live_details()

func _refresh_live_details() -> void:
	if live_details == null: return
	if selected_kind == "settler":
		var s := _selected_settler()
		if s == null: return
		live_details.text = "%s%s\nPosition  %.2f, %.2f, %.2f m\nTile  %d, %d  ·  speed %.2f m/game-s\nWork speed  %.0f%%\nCarrying  %d / %d %s\nMeal today  %s\nWarm today  %.1f / 12 h\nWorked  %.1f h / preceding week" % [s.activity, " · STARVING" if s.starving else "", s.position.x, s.position.y, s.position.z, Definitions.world_tile(s.position).x, Definitions.world_tile(s.position).y, s.walking_speed(), s.working_speed * 100, s.carried_amount, s.carry_capacity(s.carried_good), s.carried_good, "eaten" if s.last_eaten_day == state.day_index() else "pending", s.warmth_seconds / Definitions.SECONDS_PER_HOUR, s.work_hours(state.elapsed)]
		live_details.text+="\nFood %.1fh · Water %.1fh\nSleep %.1fh · Tool %s\nBottle: %s" % [s.food_seconds/3600,s.water_seconds/3600,s.sleep_seconds/3600,"equipped" if s.basic_tool else "none",s.bottle if not s.bottle.is_empty() else "none"]
		for pair in [[happy_slider, s.happiness], [health_slider, s.health]]:
			var slider: HSlider = pair[0]
			if slider != null and not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
				slider.set_value_no_signal(pair[1])
				slider.get_meta("value_label").text = "%+.1f" % pair[1]
		if not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
			for component in component_sliders:
				var component_slider: HSlider = component_sliders[component]
				component_slider.set_value_no_signal(s.health_components[component])
				component_slider.get_meta("value_label").text = "%.0f%%" % (s.health_components[component]*100)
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
		live_details.text = "%s\nPosition  %.1f, %.1f, %.1f m\nFootprint  %d × %d tiles\nStaff  %d / %d  ·  batches %d" % [b.status, p.x, p.y, p.z, b.footprint().x, b.footprint().y, count, Definitions.worker_slots(b.kind, b.current_recipe), b.batches]
		if b.kind=="storage": live_details.text+="\nWater delivered here: %d\nUsable for drinking and bottle refills" % state.Water.stored(b)
		if b.kind=="pump": live_details.text+="\nOutput must be hauled to storage.\nIdle settlers carry up to 3 water per trip."
	elif selected_kind == "resource":
		var r: Dictionary = state.resources[selected_id]
		live_details.text = "%.2f units remaining\nReplenishment  %.1f units / day\n" % [r.quantity,r.regen_rate]
		if r.get("capacity",0)>0: live_details.text+="Capacity  %.0f units\n"%r.capacity
		live_details.text+="Tile  %d, %d"%[r.cell.x,r.cell.y]
	elif selected_kind == "ground_good":
		var pile: Dictionary = state.ground_goods[selected_id]
		live_details.text="%d units on the ground"%int(pile.quantity)

func _refresh_roster() -> void:
	roster.refresh(state.settlers)

func _refresh_summary() -> void:
	var happiness: float = 0
	var health: float = 0
	for s in state.settlers:
		happiness += s.happiness
		health += s.health
	var counts := [0,0,0,0,0,0]
	for person in state.settlers:
		if person.working: counts[0]+=1
		if person.job in ["Idle","Rest"]: counts[1]+=1
		if person.food_seconds/86400.0<0.2: counts[2]+=1
		if person.water_seconds/person.water_capacity<0.2: counts[3]+=1
		if person.sleep_seconds/86400.0<0.2: counts[4]+=1
		if person.fear>0.8: counts[5]+=1
	metrics.text = "%d settlers · Working %d · Idle %d\nHungry %d · Thirsty %d · Tired %d · Afraid %d" % ([state.settlers.size()]+counts)
	var minutes := floori(state.hour_of_day() * 60.0 + 0.000001) % 1440
	clock_label.text = "DAY %02d · %02d:%02d\n%s" % [1 + state.day_index(), minutes / 60, minutes % 60, "PAUSED" if speed == 0 else "%d× speed" % speed]
	stock_label.text = "WOOD %d  COAL %d  SCRAP %d  SHARDS %d  GLASS %d  CLAY %d\nBRICKS %d  PARTS %d  IRON %d  WASTE %d  WATER STORED %d  BOTTLES %d" % [state.stock.wood,state.stock.coal,state.stock.scrap,state.stock.broken_glass,state.stock.glass,state.stock.clay,state.stock.brick,state.stock.parts,state.stock.iron,state.stock.waste_metal,state.Water.total_stored(state),state.stock.bottles]
	var food_details := PackedStringArray()
	for good in ["berries", "mushrooms", "wild_game", "fish", "cooked_mushrooms", "cooked_meat", "cooked_fish"]:
		food_details.append("%s: %.1f" % [good.capitalize(), DataSchema.number(state.stock.get(good))])
	stock_label.tooltip_text = "\n".join(food_details) + "\nWild Game must be cooked before eating."
	food_button.text="FOOD %d ▾   TOOLS %d   BROKEN TOOLS %d   BOTTLED WATER %d" % [state.food_total(),state.stock.basic_tools,state.stock.broken_tools,state.stock.bottled_water]
	food_breakdown.text="FOOD IN STORAGE\n\n"+stock_label.tooltip_text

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
	research_panel.model = state.research
	_close_overlays()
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
