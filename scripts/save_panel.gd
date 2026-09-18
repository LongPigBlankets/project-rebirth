extends PanelContainer
signal closed
signal saved(path: String)
signal loaded(path: String)
var manager
var session
var mode: String="save"
var rows: Array[Dictionary]=[]
var list: ItemList
var title_input: LineEdit
var status: Label
var action: Button
var overwrite: Button
var confirmation: ConfirmationDialog
var pending: Callable
func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	offset_left=-420; offset_right=420; offset_top=-325; offset_bottom=325
	var style:=StyleBoxFlat.new()
	style.bg_color=Color("10242b"); style.border_color=Color("b29b65")
	style.set_border_width_all(2); style.set_content_margin_all(24); style.set_corner_radius_all(12)
	add_theme_stylebox_override("panel",style)
	var column:=VBoxContainer.new(); column.add_theme_constant_override("separation",14); add_child(column)
	var header:=Label.new(); header.text="SAVED SETTLEMENTS"; header.add_theme_font_size_override("font_size",26); column.add_child(header)
	title_input=LineEdit.new(); title_input.placeholder_text="Settlement name"; title_input.max_length=64; column.add_child(title_input)
	list=ItemList.new(); list.size_flags_vertical=Control.SIZE_EXPAND_FILL; list.custom_minimum_size.y=300; column.add_child(list)
	list.item_selected.connect(func(_i): update_actions())
	status=Label.new(); status.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART; column.add_child(status)
	var footer:=HBoxContainer.new(); column.add_child(footer)
	var back:=Button.new(); back.text="Back"; footer.add_child(back); back.pressed.connect(func(): closed.emit())
	var spacer:=Control.new(); spacer.size_flags_horizontal=Control.SIZE_EXPAND_FILL; footer.add_child(spacer)
	overwrite=Button.new(); overwrite.text="Overwrite selected"; footer.add_child(overwrite)
	overwrite.pressed.connect(func(): confirm_action("Replace the selected save? Its previous contents will be retained as a backup.",write_selected))
	action=Button.new(); footer.add_child(action)
	action.pressed.connect(func():
		if mode=="save": write(manager.new_path())
		else: confirm_action("Load this settlement? Unsaved changes in the current game will be lost.",load_selected))
	confirmation=ConfirmationDialog.new(); confirmation.title="Confirm"; add_child(confirmation)
	confirmation.confirmed.connect(func(): if pending.is_valid(): pending.call())
	hide()
func open(which: String) -> void:
	mode=which; title_input.visible=mode=="save"; overwrite.visible=mode=="save"
	action.text="Save new slot" if mode=="save" else "Load selected"
	title_input.text="Settlement · Day %d"%(session.snapshot.day_index()+1)
	status.text="F5 quicksaves; F9 quickloads. Named saves and last-good backups are kept locally."
	refresh(); show()
func refresh() -> void:
	rows=manager.slots(); list.clear()
	for row in rows:
		list.add_item("%s%s%s   · Day %d · %d settlers · %s"%[row.name," [BACKUP]" if row.backup else ""," [DAMAGED]" if not row.valid else "",row.day,row.settlers,row.date.replace("T"," ")])
		list.set_item_tooltip(list.item_count-1,row.path)
	if not rows.is_empty(): list.select(0)
	update_actions()
func selected() -> Dictionary:
	return {} if list.get_selected_items().is_empty() else rows[list.get_selected_items()[0]]
func update_actions() -> void:
	var row:=selected()
	action.disabled=mode=="load" and (row.is_empty() or not row.valid)
	overwrite.disabled=row.is_empty() or row.backup
func confirm_action(text: String,callback: Callable) -> void:
	if selected().is_empty(): return
	pending=callback; confirmation.dialog_text=text; confirmation.popup_centered(Vector2i(500,180))
func write_selected() -> void: write(selected().path)
func write(path: String) -> void:
	var error: Error=manager.save(session,path,title_input.text if not title_input.text.strip_edges().is_empty() else "Settlement")
	status.text="Saved successfully." if error==OK else "Save failed: "+error_string(error)
	if error==OK: refresh(); saved.emit(path)
func load_selected() -> void:
	var path: String=selected().path
	if manager.load_slot(session,path): loaded.emit(path)
	else: status.text=manager.last_error
