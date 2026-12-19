extends PanelContainer
signal closed
signal command_entered(command: String)
var output:=TextEdit.new()
var command:=LineEdit.new()
var history: Array[String]=[]
var history_index:=0
func _ready() -> void:
	name="DebugTerminal"
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var style:=StyleBoxFlat.new()
	style.bg_color=Color("101d1b")
	style.content_margin_left=40
	style.content_margin_right=40
	style.content_margin_top=28
	style.content_margin_bottom=28
	add_theme_stylebox_override("panel",style)
	mouse_filter=Control.MOUSE_FILTER_STOP
	var column:=VBoxContainer.new()
	column.add_theme_constant_override("separation",12)
	add_child(column)
	var heading:=HBoxContainer.new()
	column.add_child(heading)
	var title:=Label.new()
	title.text="DEBUG TERMINAL · CHEATS"
	title.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	heading.add_child(title)
	var close:=Button.new()
	close.text="Close · Esc / F12"
	close.pressed.connect(func() -> void: closed.emit())
	heading.add_child(close)
	output.editable=false
	output.size_flags_vertical=Control.SIZE_EXPAND_FILL
	output.wrap_mode=TextEdit.LINE_WRAPPING_BOUNDARY
	output.text="Game cheats only; no shell access.\nType help for commands. Examples: unlock all · add hematite · add wood 5 · spawn settler 10\nadd <good ID or name> [quantity] spawns a pickup pile by the tent (bridge fallback).\nspawn settler [count] adds settlers nearby; default 1, maximum 100.\nspawn lorry places a driveable flatbed on clear ground near camp.\nspawn crane places a G3 tower crane on level ground near camp.\nspawn enemies [count] adds unarmed attackers at the map edge; default 1, maximum 100.\nsteel mill builds a roofed steel mill on clear ground (needs Steelmaking).\nHeat and Carbon stay inside connected buildings.\nThe simulation pauses while this terminal is open.\n"
	column.add_child(output)
	command.placeholder_text="Enter cheat command…"
	command.text_submitted.connect(func(text: String) -> void:
		if text.strip_edges().is_empty(): return
		history.append(text)
		history_index=history.size()
		append_line("> "+text)
		command.clear()
		command_entered.emit(text))
	command.gui_input.connect(func(event: InputEvent) -> void:
		if not event is InputEventKey or not event.pressed or history.is_empty(): return
		if event.keycode not in [KEY_UP,KEY_DOWN]: return
		history_index=clampi(history_index+(-1 if event.keycode==KEY_UP else 1),0,history.size())
		command.text=history[history_index] if history_index<history.size() else ""
		command.caret_column=command.text.length()
		accept_event())
	column.add_child(command)
	hide()
func append_line(text: String) -> void:
	output.text+=text+"\n"
	if output.get_line_count()>300: output.text="\n".join(output.text.split("\n").slice(-250))
	output.scroll_vertical=output.get_line_count()
func open() -> void:
	show()
	command.grab_focus()
