extends VBoxContainer
## Presentation-only build catalogue. Section order and membership live in JSON: each
## section lists its buildings, and may list hall kits (data/catalog/enclosures.json) as
## "enclosures", drawn by dragging a rectangle (main.gd).
const Catalog=preload("res://scripts/data/catalog.gd")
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
			if Definitions.BUILDINGS.has(kind) and Definitions.BUILDING_TYPES[kind].get("placeable",true) and not assigned.has(kind):
				result[section.id].append(kind)
				assigned[kind]=true
	if not fallback.is_empty():
		for kind in Definitions.BUILDINGS:
			if not assigned.has(kind) and Definitions.BUILDING_TYPES[kind].get("placeable",true): result[fallback].append(kind)
	return result
## Amounts of goods, fractions kept ("1 Brick + 0.5 Iron").
static func rates(amounts: Dictionary) -> String:
	var parts:=PackedStringArray()
	for good in amounts:
		if Definitions.GOODS.has(good): parts.append("%s %s"%[str(snappedf(float(amounts[good]),0.01)),Definitions.GOODS[good].name])
	return " + ".join(parts)
func compact_button(text: String) -> Button:
	var button:=Button.new()
	button.text=text
	button.custom_minimum_size.y=34
	button.focus_mode=Control.FOCUS_NONE
	button.add_theme_font_size_override("font_size",14)
	for state in {"normal":"30433e","hover":"476053","pressed":"65755b","disabled":"263632"}:
		var colors: Dictionary={"normal":"30433e","hover":"476053","pressed":"65755b","disabled":"263632"}
		var style:=StyleBoxFlat.new()
		style.bg_color=Color(colors[state])
		style.set_corner_radius_all(6)
		style.content_margin_left=12; style.content_margin_right=12
		style.content_margin_top=4; style.content_margin_bottom=4
		button.add_theme_stylebox_override(state,style)
	return button
func populate(ui) -> void:
	name="BuildCatalogue"
	size_flags_horizontal=Control.SIZE_EXPAND_FILL
	add_theme_constant_override("separation",4)
	var upper:=HBoxContainer.new()
	upper.name="BuildingsRow"
	upper.add_theme_constant_override("separation",4)
	add_child(upper)
	left_arrow=compact_button("‹"); left_arrow.tooltip_text="Previous buildings"
	upper.add_child(left_arrow)
	building_scroll=ScrollContainer.new()
	building_scroll.name="BuildingScroll"
	building_scroll.custom_minimum_size.y=34
	building_scroll.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	building_scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_SHOW_NEVER
	building_scroll.vertical_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	upper.add_child(building_scroll)
	building_row=HBoxContainer.new()
	building_row.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	building_row.alignment=BoxContainer.ALIGNMENT_CENTER
	building_row.add_theme_constant_override("separation",6)
	building_scroll.add_child(building_row)
	right_arrow=compact_button("›"); right_arrow.tooltip_text="More buildings"
	upper.add_child(right_arrow)
	left_arrow.pressed.connect(func(): building_scroll.scroll_horizontal-=360)
	right_arrow.pressed.connect(func(): building_scroll.scroll_horizontal+=360)
	category_scroll=ScrollContainer.new()
	category_scroll.name="CategoryScroll"
	category_scroll.custom_minimum_size.y=34
	category_scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_SHOW_NEVER
	category_scroll.vertical_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	add_child(category_scroll)
	var categories:=HBoxContainer.new()
	categories.name="CategoriesRow"
	categories.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	categories.alignment=BoxContainer.ALIGNMENT_CENTER
	categories.add_theme_constant_override("separation",6)
	category_scroll.add_child(categories)
	var groups:=grouped_buildings()
	for section in Catalog.rows("build_menu"):
		var id: String=section.id
		var header:=compact_button(section.name)
		header.name=id.capitalize()+"Section"
		header.toggle_mode=true
		header.add_theme_color_override("font_color",ui.GOLD)
		categories.add_child(header)
		var content:=HBoxContainer.new()
		content.name=id.capitalize()+"Buildings"
		content.add_theme_constant_override("separation",6)
		building_row.add_child(content)
		var kits: Array=[]
		for kind in section.get("enclosures",[]):
			if not preload("res://scripts/enclosures.gd").kit(str(kind)).is_empty(): kits.append(str(kind))
		var posters: bool=section.get("posters",false)==true
		sections[id]={"header":header,"content":content,"title":section.name,"count":groups[id].size()+kits.size()+(1 if posters else 0)}
		header.pressed.connect(toggle_section.bind(id))
		for kind in kits:
			var kit: Dictionary=preload("res://scripts/enclosures.gd").kit(kind)
			var raise:=compact_button(str(kit.get("name",kind)))
			raise.name=kind
			raise.tooltip_text="%s\n%s\nCost: %s per 2 m of wall, %s per roofed tile (a 6 × 6 hall: %s), from Storage and carried loads\nDrag a rectangle %d to %d tiles a side · right-click cancels"%[kit.get("name",kind),kit.get("description",""),rates(kit.get("wall_cost",{})),rates(kit.get("roof_cost",{})),preload("res://scripts/construction.gd").describe(preload("res://scripts/enclosures.gd").cost(kind,Rect2i(0,0,6,6))),int(kit.get("min_side",3)),int(kit.get("max_side",24))]
			raise.pressed.connect(ui._begin_enclosure.bind(kind))
			content.add_child(raise)
			enclosure_buttons[kind]=raise
		if posters:
			poster_button=compact_button("Poster")
			poster_button.name="Poster"
			poster_button.tooltip_text="Poster\nA 2 × 2-tile board for a hall's roof or one of its walls, showing what the hall makes (Iron, Steel…).\nFree · point at a hall and click to hang it · right-click cancels"
			poster_button.pressed.connect(ui._begin_poster)
			content.add_child(poster_button)
		if groups[id].is_empty() and kits.is_empty() and not posters:
			var empty: Label=ui._label(content,"No transport buildings yet.",14,ui.MUTED)
			empty.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
		for kind in groups[id]:
			var definition: Dictionary=Definitions.BUILDINGS[kind]
			var place:=compact_button(definition.name)
			place.name=kind
			place.tooltip_text="%s\n%d × %d tiles · %d worker slots\n%s\nClick to place · R rotates · right-click cancels"%[definition.name,definition.size.x,definition.size.y,definition.workers,definition.description+"\nCost: "+preload("res://scripts/construction.gd").description(kind)+" (Storage + carried loads)\nBuild: %.0f hours with 2 builders"%(preload("res://scripts/construction.gd").duration(kind)/3600.0)]
			place.pressed.connect(ui._begin_build.bind(kind))
			content.add_child(place)
			place_buttons[kind]=place
	building_scroll.get_h_scroll_bar().changed.connect(update_arrows)
	building_scroll.get_h_scroll_bar().value_changed.connect(func(_value): update_arrows())
	set_section("housing")
func toggle_section(id: String) -> void:
	set_section("" if active_section==id else id)
func set_section(id: String) -> void:
	active_section=id
	for key in sections:
		var section: Dictionary=sections[key]
		var opened: bool=key==active_section
		section.content.visible=opened
		section.header.set_pressed_no_signal(opened)
		section.header.text=section.title+" · "+str(section.count)
	building_scroll.scroll_horizontal=0
	update_arrows.call_deferred()
func update_arrows() -> void:
	var bar:=building_scroll.get_h_scroll_bar()
	left_arrow.disabled=bar.value<=bar.min_value
	right_arrow.disabled=bar.value+bar.page>=bar.max_value-1
	# Keep matching arrow widths so the visible building list stays centred.
	left_arrow.modulate.a=0.35 if left_arrow.disabled else 1.0
	right_arrow.modulate.a=0.35 if right_arrow.disabled else 1.0
