extends RefCounted
## The red oxide look (owner, 23 December 2026): plates of dark red primer with patches of bare steel,
## chalk lettering, mint for what is chosen or running, amber for what runs low. Every colour, button
## face and small part of the interface comes from here, so the look changes in one place.
const Plate:=preload("res://scripts/oxide_plate.gd")
const HudIcons:=preload("res://scripts/hud_icons.gd")
# The approved mockups used 4c2019 and 56616a; the owner asked for both a little darker in the game.
const RED:=Color("3f1a14")
const STEEL:=Color("434d56")
const CHALK:=Color("f1ebe0")
const DUSTY:=Color("cebcb0")
const MINT:=Color("a9cdb8")
const AMBER:=Color("f0ad4e")
const BAD:=Color("d23c30")
const DARK:=Color("231a18")
const EDGE:=Color("63514b")
const INK:=Color("1e1818")
const PAPER:=Color("e2ddd2")
const NUMERALS:=["","I","II","III","IV","V","VI","VII","VIII","IX","X"]
static var fonts: Dictionary={}

## A grade as the game shows it: II, never G2.
static func roman(grade: int) -> String:
	return NUMERALS[grade] if grade>0 and grade<NUMERALS.size() else str(grade)

static var grade_words: RegEx
## Any text for the screen, its "G2" written "II". Status text keeps its own spelling in the simulation.
static func grades(words: String) -> String:
	if not words.contains("G"): return words
	if grade_words==null: grade_words=RegEx.create_from_string("\\bG([1-9])\\b")
	var made:=words
	var found:=grade_words.search_all(words)
	found.reverse()
	for hit in found: made=made.substr(0,hit.get_start())+roman(int(hit.get_string(1)))+made.substr(hit.get_end())
	return made

static func font(kind: String="bold") -> Font:
	if not fonts.has(kind):
		var made:=FontVariation.new()
		made.base_font=ThemeDB.fallback_font
		made.variation_embolden=0.55
		# Names are lettered narrow and tall, like stencils on a works plate.
		if kind=="title":
			made.variation_transform=Transform2D(Vector2(0.84,0),Vector2(0,1.06),Vector2.ZERO)
			made.spacing_glyph=-2
		fonts[kind]=made
	return fonts[kind]

## A plate to put behind a panel. `patches` places its bare steel: Vector4(x, y, width, height), the
## first two as shares of the plate, the last two in pixels. Without any, `seed` picks the corners.
static func plate(seed: int=1,margin: float=10.0,patches: Array=[]) -> StyleBox:
	var made:=Plate.new()
	made.variant=seed
	made.patches=patches
	made.set_content_margin_all(margin)
	return made

static func face(color: Color,border: Color,margin:=Vector2(10,4),radius: int=4) -> StyleBoxFlat:
	var made:=StyleBoxFlat.new()
	made.bg_color=color
	made.border_color=border
	made.set_border_width_all(1)
	made.set_corner_radius_all(radius)
	made.content_margin_left=margin.x; made.content_margin_right=margin.x
	made.content_margin_top=margin.y; made.content_margin_bottom=margin.y
	return made

## The dark key every button is; pressed in, or chosen, it turns mint with dark lettering.
static func dress(button: Button,margin:=Vector2(10,4),chosen: bool=false) -> void:
	var faces:={"normal":face(DARK,EDGE,margin),"hover":face(Color("443430"),Color("8d776e"),margin),
		"pressed":face(MINT,Color("dcefe3"),margin),"hover_pressed":face(MINT.lightened(0.15),Color.WHITE,margin),
		"disabled":face(Color("2a201e"),Color("40332f"),margin),"focus":StyleBoxEmpty.new()}
	if chosen: faces.normal=faces.pressed; faces.hover=faces.hover_pressed
	for key in faces: button.add_theme_stylebox_override(key,faces[key])
	for key in ["font_color","icon_normal_color","font_hover_color","icon_hover_color"]: button.add_theme_color_override(key,INK if chosen else (CHALK if "font" in key else Color.WHITE))
	for key in ["font_pressed_color","icon_pressed_color","font_hover_pressed_color","icon_hover_pressed_color"]: button.add_theme_color_override(key,INK)
	button.add_theme_color_override("font_disabled_color",Color("85746d"))
	button.add_theme_color_override("icon_disabled_color",Color(1,1,1,0.35))

## The interface's theme: what every control wears unless told otherwise.
static func theme() -> Theme:
	var made:=Theme.new()
	made.default_font=font()
	made.default_font_size=14
	made.set_color("font_color","Label",CHALK)
	for kind in ["Button","OptionButton","CheckBox","CheckButton","MenuButton"]:
		made.set_color("font_color",kind,CHALK)
		made.set_color("font_hover_color",kind,Color.WHITE)
		made.set_color("font_pressed_color",kind,INK if kind in ["Button","MenuButton"] else CHALK)
		made.set_color("font_hover_pressed_color",kind,INK if kind in ["Button","MenuButton"] else Color.WHITE)
		made.set_color("font_disabled_color",kind,Color("85746d"))
	for kind in ["Button","OptionButton","MenuButton"]:
		made.set_stylebox("normal",kind,face(DARK,EDGE,Vector2(12,6)))
		made.set_stylebox("hover",kind,face(Color("443430"),Color("8d776e"),Vector2(12,6)))
		made.set_stylebox("pressed",kind,face(MINT if kind!="OptionButton" else Color("443430"),Color("dcefe3"),Vector2(12,6)))
		made.set_stylebox("hover_pressed",kind,face(MINT.lightened(0.1) if kind!="OptionButton" else Color("443430"),Color.WHITE,Vector2(12,6)))
		made.set_stylebox("disabled",kind,face(Color("2a201e"),Color("40332f"),Vector2(12,6)))
	for kind in ["LineEdit","TextEdit"]:
		made.set_stylebox("normal",kind,face(Color("1c1413"),EDGE,Vector2(10,6)))
		made.set_stylebox("read_only",kind,face(Color("1c1413"),EDGE,Vector2(10,6)))
		made.set_stylebox("focus",kind,face(Color("1c1413"),MINT,Vector2(10,6)))
		made.set_color("font_color",kind,CHALK)
		made.set_color("font_placeholder_color",kind,Color("a08d84"))
	made.set_stylebox("panel","ItemList",face(Color("1c1413"),EDGE,Vector2(8,6)))
	made.set_stylebox("selected","ItemList",face(STEEL,MINT,Vector2(8,4)))
	made.set_stylebox("selected_focus","ItemList",face(STEEL,MINT,Vector2(8,4)))
	made.set_color("font_color","ItemList",CHALK)
	made.set_stylebox("panel","PopupMenu",face(Color("2b1613"),EDGE,Vector2(8,6)))
	made.set_stylebox("hover","PopupMenu",face(Color("4d3a35"),Color("8d776e"),Vector2(8,2)))
	made.set_color("font_color","PopupMenu",CHALK)
	made.set_stylebox("panel","TooltipPanel",face(Color("1c1413"),EDGE,Vector2(10,7)))
	made.set_color("font_color","TooltipLabel",CHALK)
	made.set_stylebox("background","ProgressBar",face(DARK,EDGE,Vector2(2,2),3))
	made.set_stylebox("fill","ProgressBar",face(MINT,MINT,Vector2(2,2),3))
	made.set_color("font_color","ProgressBar",CHALK)
	made.set_color("font_outline_color","ProgressBar",INK)
	made.set_constant("outline_size","ProgressBar",4)
	return made

static func text(parent: Node,words: String,size: int=16,color: Color=CHALK) -> Label:
	var label:=Label.new()
	label.text=words
	label.add_theme_font_size_override("font_size",size)
	label.add_theme_color_override("font_color",color)
	label.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	label.mouse_filter=Control.MOUSE_FILTER_PASS
	if parent!=null: parent.add_child(label)
	return label

static func title(parent: Node,words: String,size: int=20) -> Label:
	var label:=text(parent,words.to_upper(),size)
	label.add_theme_font_override("font",font("title"))
	return label

static func picture(parent: Node,texture: Texture2D,side: Vector2) -> TextureRect:
	var made:=TextureRect.new()
	made.texture=texture
	made.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	made.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	made.custom_minimum_size=side
	made.mouse_filter=Control.MOUSE_FILTER_PASS
	made.size_flags_vertical=Control.SIZE_SHRINK_CENTER
	if parent!=null: parent.add_child(made)
	return made

static func symbol(parent: Node,id: String,side: int=26,hover: String="") -> TextureRect:
	var made:=picture(parent,HudIcons.icon(id),Vector2(side,side))
	made.tooltip_text=hover
	return made

## A key holding one symbol.
static func key(parent: Node,id: String,hover: String,pressed: Callable,size:=Vector2(38,36),chosen: bool=false) -> Button:
	var made:=Button.new()
	made.icon=HudIcons.icon(id)
	made.add_theme_constant_override("icon_max_width",int(minf(size.x,size.y)*0.62))
	made.icon_alignment=HORIZONTAL_ALIGNMENT_CENTER
	made.vertical_icon_alignment=VERTICAL_ALIGNMENT_CENTER
	made.custom_minimum_size=size
	made.focus_mode=Control.FOCUS_NONE
	made.tooltip_text=hover
	dress(made,Vector2(4,3),chosen)
	if pressed.is_valid(): made.pressed.connect(pressed)
	if parent!=null: parent.add_child(made)
	return made

## A round line symbol with no key behind it (the information and close marks on a name plate).
static func mark(parent: Node,id: String,hover: String,pressed: Callable) -> Button:
	var made:=key(parent,id,hover,pressed,Vector2(30,30))
	for state in ["normal","hover","pressed","hover_pressed","disabled"]: made.add_theme_stylebox_override(state,StyleBoxEmpty.new())
	made.add_theme_constant_override("icon_max_width",27)
	made.add_theme_color_override("icon_hover_color",MINT)
	made.add_theme_color_override("icon_pressed_color",MINT)
	made.size_flags_vertical=Control.SIZE_SHRINK_CENTER
	return made

## The grade: a Roman numeral in a small black square (owner, 23 December 2026).
static func badge(parent: Node,grade: int,side: int=30) -> Label:
	var made:=Label.new()
	made.name="Grade"
	made.text=roman(grade)
	made.tooltip_text="Grade "+roman(grade)
	made.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	made.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	made.custom_minimum_size=Vector2(side,side)
	made.add_theme_font_size_override("font_size",roundi(side*0.56))
	made.add_theme_color_override("font_color",CHALK)
	made.add_theme_stylebox_override("normal",face(Color("14100f"),Color("5b4b46"),Vector2(3,0),3))
	made.size_flags_vertical=Control.SIZE_SHRINK_CENTER
	made.mouse_filter=Control.MOUSE_FILTER_PASS
	if parent!=null: parent.add_child(made)
	return made

static func row(parent: Node,gap: int=8) -> HBoxContainer:
	var made:=HBoxContainer.new()
	made.add_theme_constant_override("separation",gap)
	made.mouse_filter=Control.MOUSE_FILTER_PASS
	if parent!=null: parent.add_child(made)
	return made

static func column(parent: Node,gap: int=6) -> VBoxContainer:
	var made:=VBoxContainer.new()
	made.add_theme_constant_override("separation",gap)
	made.mouse_filter=Control.MOUSE_FILTER_PASS
	if parent!=null: parent.add_child(made)
	return made

static func stretch(parent: Node) -> Control:
	var made:=Control.new()
	made.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	made.mouse_filter=Control.MOUSE_FILTER_IGNORE
	parent.add_child(made)
	return made

## A building's picture, or null when it has none (tools/building_pictures.gd takes them).
static func building(kind: String) -> Texture2D:
	var path:="res://assets/ui/buildings/%s.webp"%kind
	return load(path) if ResourceLoader.exists(path) else null
