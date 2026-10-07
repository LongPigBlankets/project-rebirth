extends PanelContainer
## The view menu: an eye at the left end of the bottom bar that opens a column of
## tickboxes for what the world draws. Main decides what each one does (main.gd: roofs cut
## every hall away when unticked, as H does; trees hide every tree with its shade). This
## panel owns the eye's button and icon, its tickboxes, and when it is open: the eye
## toggles it, and a click elsewhere or Esc closes it.
signal roofs_toggled(shown: bool)
signal trees_toggled(shown: bool)
var button: Button
var roofs: CheckBox
var trees: CheckBox
static var icon: ImageTexture

## Builds the eye at the start of the bottom bar's row and the menu above it.
func populate(ui, bar: HBoxContainer) -> void:
	name="ViewMenu"
	button=Button.new()
	button.name="ViewButton"
	button.icon=eye_icon()
	button.toggle_mode=true
	button.focus_mode=Control.FOCUS_NONE
	button.custom_minimum_size=Vector2(42,34)
	button.add_theme_constant_override("icon_max_width",22)
	button.icon_alignment=HORIZONTAL_ALIGNMENT_CENTER
	button.tooltip_text="View: what the world shows"
	button.toggled.connect(set_open)
	bar.add_child(button)
	bar.move_child(button,0)
	# A popup over whatever panel it overlaps: outlined, with a soft shadow.
	var style: StyleBoxFlat=ui._style(Color("1c2b29"))
	style.set_border_width_all(1)
	style.border_color=Color("4f6a5f")
	style.shadow_color=Color(0,0,0,0.4)
	style.shadow_size=8
	add_theme_stylebox_override("panel",style)
	# Above the bottom bar's left end, growing upward as tickboxes are added.
	anchor_top=1.0
	anchor_bottom=1.0
	offset_left=18
	offset_top=-68
	offset_bottom=-68
	grow_vertical=Control.GROW_DIRECTION_BEGIN
	mouse_filter=Control.MOUSE_FILTER_STOP
	var column:=VBoxContainer.new()
	column.add_theme_constant_override("separation",4)
	add_child(column)
	ui._label(column,"VIEW",12,ui.GOLD)
	roofs=_tickbox(column,"Show roofs","Untick to cut every hall away to its brick plinth and see inside (H does the same).")
	roofs.name="ShowRoofs"
	roofs.toggled.connect(func(on: bool) -> void: roofs_toggled.emit(on))
	trees=_tickbox(column,"Show trees","Untick to hide every tree, and the shade it casts, to see the ground beneath.")
	trees.name="ShowTrees"
	trees.toggled.connect(func(on: bool) -> void: trees_toggled.emit(on))
	hide()

func _tickbox(parent: Node, text: String, tip: String) -> CheckBox:
	var box:=CheckBox.new()
	box.text=text
	box.tooltip_text=tip
	box.button_pressed=true
	box.focus_mode=Control.FOCUS_NONE
	box.add_theme_font_size_override("font_size",14)
	parent.add_child(box)
	return box

func set_open(open: bool) -> void:
	visible=open
	button.set_pressed_no_signal(open)
	if open: get_parent().move_child(self,-1)

## Closes the menu for a press anywhere but on it or its eye.
func close_unless_on(point: Vector2) -> void:
	if visible and not get_global_rect().has_point(point) and not button.get_global_rect().has_point(point): set_open(false)

## The eye, drawn once: an almond outline round an iris with a glint, white on clear for the
## button to tint. Shapes are distance fields, a pixel wide at their edges.
static func eye_icon() -> ImageTexture:
	if icon!=null: return icon
	var size:=48
	var image:=Image.create(size,size,false,Image.FORMAT_RGBA8)
	var middle:=Vector2(size,size)*0.5
	# The almond: where two circles overlap, one centred above the middle and one below,
	# meeting in points 21 px either side and 12.5 px above and below.
	var half_width:=21.0
	var half_height:=12.5
	var offset:=(half_width*half_width-half_height*half_height)/(2.0*half_height)
	var radius:=offset+half_height
	for y in range(size):
		for x in range(size):
			var p:=Vector2(x+0.5,y+0.5)-middle
			var almond:=maxf(p.distance_to(Vector2(0,offset))-radius,p.distance_to(Vector2(0,-offset))-radius)
			var outline:=absf(almond)-1.7
			var iris:=maxf(p.length()-7.5,-(p.distance_to(Vector2(-2.6,-2.6))-2.3))
			var alpha:=clampf(0.5-minf(outline,iris),0.0,1.0)
			image.set_pixel(x,y,Color(1,1,1,alpha))
	icon=ImageTexture.create_from_image(image)
	return icon
