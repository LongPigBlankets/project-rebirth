extends VBoxContainer
## Presentation-only build catalogue. "routed" pieces are laid by a tool, never picked (conveyor_route.gd). Section order and membership live in JSON: each
## section lists its buildings, and may list hall kits (data/catalog/enclosures.json) as
## "enclosures", drawn by dragging a rectangle (main.gd).
const Catalog=preload("res://scripts/data/catalog.gd")
const GoodsButton=preload("res://scripts/goods_tooltip_button.gd")
const Oxide:=preload("res://scripts/oxide.gd")
var sections: Dictionary={}
var place_buttons: Dictionary={}
## Hall kit -> its button, and the poster's button (a section with "posters": true).
var enclosure_buttons: Dictionary={}
var poster_button: Button
var active_section: String=""
var building_scroll: ScrollContainer
var category_scroll: ScrollContainer
var building_row: HBoxContainer
var left_arrow: Button
var right_arrow: Button
static func grouped_buildings() -> Dictionary:
	var result: Dictionary={}
	var assigned: Dictionary={}
	var fallback: String=""
	for section in Catalog.rows("build_menu"):
		result[section.id]=[]
		if section.get("include_remaining",false): fallback=section.id
		for kind in section.get("buildings",[]):
			if Definitions.BUILDINGS.has(kind) and Definitions.BUILDING_TYPES[kind].get("placeable",true) and not Definitions.BUILDING_TYPES[kind].get("routed",false) and not assigned.has(kind):
				result[section.id].append(kind)
				assigned[kind]=true
	if not fallback.is_empty():
		for kind in Definitions.BUILDINGS:
			if not assigned.has(kind) and Definitions.BUILDING_TYPES[kind].get("placeable",true) and not Definitions.BUILDING_TYPES[kind].get("routed",false): result[fallback].append(kind)
	return result
## Goods are named only on hover: costs show in the hover panel as icons (scripts/good_icons.gd).
static func known(amounts: Dictionary) -> Dictionary:
	var result: Dictionary={}
	for good in amounts:
		if Definitions.GOODS.has(good): result[good]=amounts[good]
	return result
## The tab of each section; the open one also carries its name.
const SYMBOLS:={"housing":"house","storage":"box","amenities":"cot","extraction":"leaf","production":"factory","mining":"minecart","metallurgy":"anvil","manufacturing":"cog","chemistry":"flask","power":"bolt","structures":"hall","transport":"truck","defence":"swords"}
const TILE:=Vector2(138,96)
var app
var fold: Button
## The tile being placed, outlined in mint.
var chosen: Button
func _key(id: String,hover: String,pressed: Callable) -> Button:
	return Oxide.key(null,id,hover,pressed,Vector2(30,TILE.y))

## A picture of the building on chalk, its grade in the black square; its name and cost are on hover.
func _tile(kind: String,hover: String,grade: int) -> Button:
	var tile:=GoodsButton.new()
	tile.name=kind
	tile.tooltip_text=Oxide.grades(hover)
	tile.custom_minimum_size=TILE
	tile.focus_mode=Control.FOCUS_NONE
	tile.set_meta("grade",grade)
	_edge(tile,false)
	var picture:=TextureRect.new()
	picture.name="Picture"
	picture.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT,Control.PRESET_MODE_MINSIZE,5)
	picture.mouse_filter=Control.MOUSE_FILTER_IGNORE
	tile.add_child(picture)
	if grade>0:
		var badge:=Oxide.badge(tile,grade,26)
		badge.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT,Control.PRESET_MODE_MINSIZE,4)
		badge.grow_horizontal=Control.GROW_DIRECTION_BEGIN; badge.grow_vertical=Control.GROW_DIRECTION_BEGIN
		badge.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var lock:=Oxide.symbol(tile,"padlock",32)
	lock.name="Padlock"; lock.set_anchors_and_offsets_preset(Control.PRESET_CENTER,Control.PRESET_MODE_MINSIZE)
	lock.grow_horizontal=Control.GROW_DIRECTION_BOTH; lock.grow_vertical=Control.GROW_DIRECTION_BOTH
	lock.mouse_filter=Control.MOUSE_FILTER_IGNORE; lock.hide()
	return tile

func _edge(tile: Button,on: bool) -> void:
	var locked: bool=tile.get_meta("locked",false)
	var paper:=Color("5a504b") if locked else Oxide.PAPER
	for state in ["normal","hover","pressed","hover_pressed"]:
		var face:=Oxide.face(paper.lightened(0.12) if state!="normal" and not on else paper,Oxide.MINT if on or state!="normal" else Color("a59c90"),Vector2(4,4))
		face.set_border_width_all(4 if on else 1)
		tile.add_theme_stylebox_override(state,face)

func choose(kind: String) -> void:
	if is_instance_valid(chosen): _edge(chosen,false)
	chosen=place_buttons.get(kind,enclosure_buttons.get(kind,poster_button if kind=="poster" else null))
	if chosen!=null: _edge(chosen,true)

## Greys out what research has not opened yet. A locked tile still says on the site what it needs.
func refresh_locks() -> void:
	if app==null or app.state==null: return
	for kind in place_buttons:
		var needs:=str(Definitions.BUILDING_TYPES[kind].get("research",""))
		var locked: bool=not needs.is_empty() and not app.state.research.unlocked(needs)
		var tile: Button=place_buttons[kind]
		if tile.get_meta("locked",false)==locked: continue
		tile.set_meta("locked",locked)
		tile.get_node("Padlock").visible=locked
		tile.get_node("Picture").modulate=Color(0.42,0.4,0.4,0.8) if locked else Color.WHITE
		_edge(tile,tile==chosen)

func set_folded(on: bool) -> void:
	building_row.get_parent().get_parent().visible=not on
	fold.icon=preload("res://scripts/hud_icons.gd").icon("unfold" if on else "fold")
	fold.tooltip_text="Show the buildings" if on else "Fold the buildings away"

func populate(ui) -> void:
	app=ui
	name="BuildCatalogue"
	size_flags_horizontal=Control.SIZE_EXPAND_FILL
	add_theme_constant_override("separation",8)
	category_scroll=ScrollContainer.new()
	category_scroll.name="CategoryScroll"
	category_scroll.custom_minimum_size.y=36
	category_scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_SHOW_NEVER
	category_scroll.vertical_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	add_child(category_scroll)
	var categories:=HBoxContainer.new()
	categories.name="CategoriesRow"
	categories.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	categories.add_theme_constant_override("separation",7)
	category_scroll.add_child(categories)
	var upper:=HBoxContainer.new()
	upper.name="BuildingsRow"
	upper.add_theme_constant_override("separation",7)
	add_child(upper)
	left_arrow=_key("prev","Previous buildings",Callable())
	upper.add_child(left_arrow)
	building_scroll=ScrollContainer.new()
	building_scroll.name="BuildingScroll"
	building_scroll.custom_minimum_size.y=TILE.y
	building_scroll.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	building_scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_SHOW_NEVER
	building_scroll.vertical_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	upper.add_child(building_scroll)
	building_row=HBoxContainer.new()
	building_row.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	building_row.add_theme_constant_override("separation",8)
	building_scroll.add_child(building_row)
	right_arrow=_key("next","More buildings",Callable())
	upper.add_child(right_arrow)
	left_arrow.pressed.connect(func(): building_scroll.scroll_horizontal-=int(TILE.x+8)*5)
	right_arrow.pressed.connect(func(): building_scroll.scroll_horizontal+=int(TILE.x+8)*5)
	var groups:=grouped_buildings()
	for section in Catalog.rows("build_menu"):
		var id: String=section.id
		var header:=Oxide.key(categories,SYMBOLS.get(id,"box"),section.name,Callable(),Vector2(54,34))
		header.name=id.capitalize()+"Section"
		header.toggle_mode=true
		header.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		header.add_theme_font_size_override("font_size",16)
		var content:=HBoxContainer.new()
		content.name=id.capitalize()+"Buildings"
		content.add_theme_constant_override("separation",8)
		building_row.add_child(content)
		var kits: Array=[]
		for kind in section.get("enclosures",[]):
			if not preload("res://scripts/enclosures.gd").kit(str(kind)).is_empty(): kits.append(str(kind))
		var posters: bool=section.get("posters",false)==true
		sections[id]={"header":header,"content":content,"title":section.name,"count":groups[id].size()+kits.size()+(1 if posters else 0)}
		header.pressed.connect(toggle_section.bind(id))
		for kind in kits:
			var kit: Dictionary=preload("res://scripts/enclosures.gd").kit(kind)
			var raise:=_tile(kind,"%s\n%d–%d tiles a side"%[kit.get("name",kind),int(kit.get("min_side",3)),int(kit.get("max_side",24))],0)
			raise.goods_lines=[["Per 2 m of wall",known(kit.get("wall_cost",{}))],["Per roofed tile",known(kit.get("roof_cost",{}))],["A 6 × 6 hall",preload("res://scripts/enclosures.gd").cost(kind,Rect2i(0,0,6,6))]]
			raise.pressed.connect(ui._begin_enclosure.bind(kind))
			_sign(raise,"hall")
			content.add_child(raise)
			enclosure_buttons[kind]=raise
		if posters:
			poster_button=_tile("Poster","Poster\n2 × 2 tiles · on a hall's roof or wall · free",0)
			poster_button.pressed.connect(ui._begin_poster)
			_sign(poster_button,"notes")
			content.add_child(poster_button)
		if groups[id].is_empty() and kits.is_empty() and not posters: Oxide.text(content,"Nothing here yet.",15,Oxide.DUSTY)
		for kind in groups[id]:
			var definition: Dictionary=Definitions.BUILDINGS[kind]
			var grade:=maxi(1,int(DataSchema.number(Definitions.BUILDING_TYPES[kind].get("grade"),1)))
			var place:=_tile(kind,"%s\n%d × %d tiles · %d workers · %.0f h to build"%[definition.name,definition.size.x,definition.size.y,definition.workers,preload("res://scripts/construction.gd").duration(kind)/3600.0],grade)
			var equipment:=preload("res://scripts/construction.gd").installation_text(kind)
			if not equipment.is_empty(): place.tooltip_text+="\n"+Oxide.grades(equipment)
			var warning:String=preload("res://scripts/data/catalog.gd").document("production_warnings").get("site/"+kind,"")
			if not warning.is_empty(): place.tooltip_text+="\n"+Oxide.grades(warning)
			place.goods_lines=[["Cost",preload("res://scripts/construction.gd").cost(kind)]]
			place.pressed.connect(ui._begin_build.bind(kind))
			content.add_child(place)
			place_buttons[kind]=place
	fold=Oxide.key(categories,"fold","Fold the buildings away",func(): set_folded(building_row.get_parent().get_parent().visible),Vector2(38,34))
	fold.name="FoldBuildings"
	building_scroll.get_h_scroll_bar().changed.connect(update_arrows)
	building_scroll.get_h_scroll_bar().value_changed.connect(func(_value): update_arrows())
	set_section("housing")

func _sign(tile: Button,symbol: String) -> void:
	var picture: TextureRect=tile.get_node("Picture")
	picture.texture=preload("res://scripts/hud_icons.gd").icon(symbol)
	picture.self_modulate=Oxide.RED
	picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT,Control.PRESET_MODE_MINSIZE,20)
func toggle_section(id: String) -> void:
	set_section("" if active_section==id else id)
func set_section(id: String) -> void:
	active_section=id
	for key in sections:
		var section: Dictionary=sections[key]
		var opened: bool=key==active_section
		section.content.visible=opened
		section.header.set_pressed_no_signal(opened)
		section.header.text=section.title.to_upper() if opened else ""
		# The open tab shows its name instead of its symbol.
		section.header.icon=null if opened else preload("res://scripts/hud_icons.gd").icon(SYMBOLS.get(key,"box"))
		section.header.size_flags_stretch_ratio=3.2 if opened else 1.0
		section.header.tooltip_text="%s · %d"%[section.title,section.count]
	# A section's pictures load the first time it is opened, not with the game.
	if sections.has(id):
		for tile in sections[id].content.get_children():
			if place_buttons.get(str(tile.name))!=tile or tile.get_node("Picture").texture!=null: continue
			var picture:=Oxide.building(str(tile.name))
			tile.get_node("Picture").texture=picture
			if picture==null: tile.text=Definitions.BUILDINGS[str(tile.name)].name
	if fold!=null: set_folded(false)
	refresh_locks()
	building_scroll.scroll_horizontal=0
	update_arrows.call_deferred()
func update_arrows() -> void:
	var bar:=building_scroll.get_h_scroll_bar()
	left_arrow.disabled=bar.value<=bar.min_value
	right_arrow.disabled=bar.value+bar.page>=bar.max_value-1
	# Keep matching arrow widths so the visible building list stays centred.
	left_arrow.modulate.a=0.35 if left_arrow.disabled else 1.0
	right_arrow.modulate.a=0.35 if right_arrow.disabled else 1.0
