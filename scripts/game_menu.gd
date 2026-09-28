extends Control
## Carbon and Capital layout: top tabs, Back left, Apply right; staged edits.
signal resumed
signal settings_applied
signal save_requested
signal load_requested
const Shadows=preload("res://scripts/shadow_settings.gd")
var preferences
var menu_panel: PanelContainer
var settings_panel: PanelContainer
var tabs: TabContainer
var pending: Dictionary={}
var choices: Dictionary={}
var apply_button: Button
var status: Label
var look_picker: OptionButton
var pending_look: String = "baseline"
var water_picker: OptionButton
var pending_water: String = Shadows.WaterLook.DEFAULT_QUALITY
var aa_picker: OptionButton
var pending_aa: String = "msaa"
var scale_picker: OptionButton
var pending_scale: float = 1.0

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_STOP
	var dim:=ColorRect.new()
	dim.color=Color(0,0,0,0.55)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	menu_panel=PanelContainer.new()
	menu_panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	menu_panel.offset_left=-230
	menu_panel.offset_right=230
	menu_panel.offset_top=-260
	menu_panel.offset_bottom=260
	decorate(menu_panel)
	add_child(menu_panel)
	var column:=VBoxContainer.new()
	column.add_theme_constant_override("separation",18)
	menu_panel.add_child(column)
	heading(column,"MENU",36)
	button(column,"Return to game",close_menu)
	button(column,"Settings",open_settings)
	button(column,"Save game…",func(): save_requested.emit())
	button(column,"Load game…",func(): load_requested.emit())
	var gap:=Control.new()
	gap.size_flags_vertical=Control.SIZE_EXPAND_FILL
	column.add_child(gap)
	heading(column,"Unsaved progress will be lost on exit.",14)
	button(column,"Exit to desktop",func() -> void: get_tree().quit())
	build_settings()
	hide()

func decorate(panel: PanelContainer) -> void:
	var style:=StyleBoxFlat.new()
	style.bg_color=Color(0.03,0.03,0.045)
	style.border_color=Color("b29b65")
	style.set_border_width_all(2)
	style.set_corner_radius_all(18)
	style.set_content_margin_all(30)
	panel.add_theme_stylebox_override("panel",style)

func heading(parent: Node,text: String,size: int) -> Label:
	var label:=Label.new()
	label.text=text
	label.add_theme_font_size_override("font_size",size)
	label.add_theme_color_override("font_color",Color("feedd0"))
	parent.add_child(label)
	return label

func button(parent: Node,text: String,action: Callable) -> Button:
	var result:=Button.new()
	result.text=text
	result.custom_minimum_size=Vector2(120,48)
	result.pressed.connect(action)
	parent.add_child(result)
	return result

func build_settings() -> void:
	settings_panel=PanelContainer.new()
	settings_panel.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	settings_panel.offset_left=48
	settings_panel.offset_right=-48
	settings_panel.offset_top=40
	settings_panel.offset_bottom=-40
	decorate(settings_panel)
	add_child(settings_panel)
	var column:=VBoxContainer.new()
	column.add_theme_constant_override("separation",18)
	settings_panel.add_child(column)
	heading(column,"SETTINGS",36)
	tabs=TabContainer.new()
	tabs.size_flags_vertical=Control.SIZE_EXPAND_FILL
	column.add_child(tabs)
	for title in ["Gameplay","Audio","Graphics","Controls"]:
		var margin:=MarginContainer.new()
		margin.name=title
		for side in ["left","right","top","bottom"]: margin.add_theme_constant_override("margin_"+side,24)
		tabs.add_child(margin)
		if title!="Graphics":
			heading(margin,"Coming soon",20)
			continue
		var scroll:=ScrollContainer.new()
		scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
		margin.add_child(scroll)
		var content:=VBoxContainer.new()
		content.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		content.add_theme_constant_override("separation",22)
		scroll.add_child(content)
		heading(content,"LIGHTING LOOK",24)
		heading(content,"Reversible presets. Original restores the existing lighting and ground colours. Press Apply to compare.",16)
		look_picker=OptionButton.new()
		look_picker.name="LightingLook"
		look_picker.custom_minimum_size=Vector2(320,44)
		for look_label in Shadows.Looks.LABELS: look_picker.add_item(look_label)
		look_picker.item_selected.connect(func(index:int): pending_look=Shadows.Looks.IDS[index])
		content.add_child(look_picker)
		heading(content,"WATER QUALITY",24)
		var water_note:=heading(content,"High shows the riverbed through clear water, with refraction, caustics, reflections of the banks, spray and mist. Medium keeps the clear water and foam at much lower GPU cost. Standard restores the original opaque water.",16)
		water_note.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
		water_picker=OptionButton.new()
		water_picker.name="WaterQuality"
		water_picker.custom_minimum_size=Vector2(320,44)
		for water_label in Shadows.WaterLook.LABELS: water_picker.add_item(water_label)
		water_picker.item_selected.connect(func(index:int): pending_water=Shadows.WaterLook.QUALITIES[index])
		content.add_child(water_picker)
		heading(content,"ANTI-ALIASING AND RENDER SCALE",24)
		var display_note:=heading(content,"TAA settles shimmering water and foliage; FXAA is the cheapest. Rendering below native size with FSR 2 raises the frame rate and does its own anti-aliasing. TAA and FSR 2 need the Forward+ renderer.",16)
		display_note.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
		aa_picker=OptionButton.new()
		aa_picker.name="AntiAliasing"
		aa_picker.custom_minimum_size=Vector2(320,44)
		for aa_label in Shadows.AA_LABELS: aa_picker.add_item(aa_label)
		aa_picker.item_selected.connect(func(index:int): pending_aa=Shadows.AA_MODES[index])
		content.add_child(aa_picker)
		scale_picker=OptionButton.new()
		scale_picker.name="RenderScale"
		scale_picker.custom_minimum_size=Vector2(320,44)
		for scale_label in Shadows.SCALE_LABELS: scale_picker.add_item(scale_label)
		scale_picker.item_selected.connect(func(index:int): pending_scale=Shadows.RENDER_SCALES[index])
		content.add_child(scale_picker)
		heading(content,"SHADOWS",24)
		heading(content,"Enable individual optimizations. Changes take effect only when you press Apply.",16)
		for option in Shadows.OPTIONS + Shadows.LIGHTING_OPTIONS:
			if option[0]=="contact_shading": heading(content,"LIGHTING",24)
			var row:=HBoxContainer.new()
			row.add_theme_constant_override("separation",16)
			content.add_child(row)
			var labels:=VBoxContainer.new()
			labels.size_flags_horizontal=Control.SIZE_EXPAND_FILL
			row.add_child(labels)
			heading(labels,option[1],20)
			var description:=heading(labels,option[2],14)
			description.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
			var group:=ButtonGroup.new()
			var pair:=[]
			for enabled in [true,false]:
				var choice:=Button.new()
				choice.text="Enable" if enabled else "Disable"
				choice.toggle_mode=true
				choice.button_group=group
				choice.custom_minimum_size=Vector2(110,44)
				choice.size_flags_vertical=Control.SIZE_SHRINK_CENTER
				choice.toggled.connect(func(on: bool) -> void:
					if on: pending[option[0]]=enabled)
				row.add_child(choice)
				pair.append(choice)
			choices[option[0]]=pair
	status=heading(column,"",14)
	var footer:=HBoxContainer.new()
	column.add_child(footer)
	button(footer,"Back",back)
	var spacer:=Control.new()
	spacer.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	footer.add_child(spacer)
	apply_button=button(footer,"Apply",apply_changes)
	settings_panel.hide()

func open_menu() -> void:
	settings_panel.hide()
	menu_panel.show()
	show()

func close_menu() -> void:
	hide()
	resumed.emit()

func open_settings() -> void:
	pending=preferences.values.duplicate()
	pending_look=preferences.lighting_look
	look_picker.select(Shadows.Looks.IDS.find(pending_look))
	pending_water=preferences.water_quality
	water_picker.select(Shadows.WaterLook.QUALITIES.find(pending_water))
	pending_aa=preferences.anti_aliasing
	aa_picker.select(Shadows.AA_MODES.find(pending_aa))
	pending_scale=preferences.render_scale
	scale_picker.select(Shadows.RENDER_SCALES.find(pending_scale))
	for key in choices:
		choices[key][0].set_pressed_no_signal(pending[key])
		choices[key][1].set_pressed_no_signal(not pending[key])
	status.text=""
	menu_panel.hide()
	settings_panel.show()
	tabs.current_tab=2

func back() -> void:
	pending.clear()
	settings_panel.hide()
	menu_panel.show()

func escape() -> void:
	if settings_panel.visible: back()
	else: close_menu()

func apply_changes() -> void:
	var error: Error=preferences.commit(pending,pending_look,pending_water,pending_aa,pending_scale)
	if error!=OK:
		status.text="Could not save settings: "+error_string(error)
		return
	settings_applied.emit()
	back()
