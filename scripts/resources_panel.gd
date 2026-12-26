extends PanelContainer
## Inventory presentation only: consumes a frozen report, never the live simulation.
## Each good is its 60 px icon with no text beside it; its name shows on hover (owner, 10 December 2026).
const Icons=preload("res://scripts/good_icons.gd")
signal closed
var tree:=Tree.new()
var rows: Dictionary={}
var grade_rows: Dictionary={}
var search:=LineEdit.new()
var show_all:=CheckBox.new()
var active:={}

func _ready() -> void:
	name="ResourcesPanel"
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	offset_left=370
	offset_right=-24
	offset_top=96
	offset_bottom=-172
	var column:=VBoxContainer.new()
	column.add_theme_constant_override("separation",12)
	add_child(column)
	var heading:=HBoxContainer.new()
	column.add_child(heading)
	var title:=Label.new()
	title.text="RESOURCES · Settlement inventory"
	title.add_theme_font_size_override("font_size",20)
	title.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	heading.add_child(title)
	var close:=Button.new()
	close.name="CloseResources"
	close.text="Close ×"
	close.pressed.connect(func(): hide(); closed.emit())
	heading.add_child(close)
	var note:=Label.new()
	note.text="Quantity includes storage, loose goods, equipment and carts. Hover a row for the good's name and locations.\nRolling 24 game-hours: gathering / recipes / use, not hauling. Existing saves start tracking now."
	note.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	note.add_theme_font_size_override("font_size",13)
	column.add_child(note)
	var controls:=HBoxContainer.new()
	column.add_child(controls)
	search.placeholder_text="Find a good…"
	search.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	search.text_changed.connect(func(_text): _filter())
	controls.add_child(search)
	# Goods from the design catalogue have no recipes yet; they appear once the settlement holds or moves some.
	show_all.text="Show goods with none in the settlement"
	show_all.toggled.connect(func(_on): _filter())
	controls.add_child(show_all)
	for expanded in [true,false]:
		var button:=Button.new()
		button.text="Expand grades" if expanded else "Collapse grades"
		button.pressed.connect(func():
			for row in rows.values(): row.collapsed=not expanded)
		controls.add_child(button)
	tree.columns=5
	tree.hide_root=true
	tree.column_titles_visible=true
	tree.size_flags_vertical=Control.SIZE_EXPAND_FILL
	tree.select_mode=Tree.SELECT_ROW
	tree.add_theme_constant_override("v_separation",7)
	tree.add_theme_font_size_override("font_size",15)
	column.add_child(tree)
	var titles: Array=["Good / grade","Quantity","Production · 24h","Consumption · 24h","Net · 24h"]
	for i in range(5):
		tree.set_column_title(i,titles[i])
		tree.set_column_custom_minimum_width(i,Icons.size()+56 if i==0 else (145 if i in [2,3] else 95))
		tree.set_column_expand(i,i!=0)
	var root:=tree.create_item()
	var goods: Array=Definitions.GOODS.keys()
	goods.sort_custom(func(a,b): return str(Definitions.GOODS[a].name).naturalnocasecmp_to(str(Definitions.GOODS[b].name))<0)
	for good in goods:
		var row:=tree.create_item(root)
		row.set_icon(0,Icons.icon(good))
		row.set_icon_max_width(0,Icons.size())
		row.set_tooltip_text(0,Definitions.GOODS[good].name)
		row.collapsed=true
		rows[good]=row
		grade_rows[good]={}

func refresh(report: Dictionary) -> void:
	# Icons never under 60 screen pixels: follow the window's scale.
	tree.set_column_custom_minimum_width(0,Icons.size()+56)
	for good in rows: rows[good].set_icon_max_width(0,Icons.size())
	for good in rows:
		var data: Dictionary=report.get(good,{})
		active[good]=DataSchema.number(data.get("quantity"))>0 or DataSchema.number(data.get("produced"))>0 or DataSchema.number(data.get("consumed"))>0
		_set_values(rows[good],data)
		var locations:=PackedStringArray()
		for location in DataSchema.dictionary(data.get("locations")):
			locations.append("%s: %s"%[location,_number(data.locations[location])])
		var tooltip: String=str(Definitions.GOODS[good].name)+"\n"+("\n".join(locations) if not locations.is_empty() else "None in the settlement. Unmined deposits are not inventory.")
		for i in range(5): rows[good].set_tooltip_text(i,tooltip)
		for grade in DataSchema.dictionary(data.get("grades")):
			if not grade_rows[good].has(grade):
				var row:=tree.create_item(rows[good])
				var grade_name: String="Standard" if grade=="1" else ""
				for definition in Definitions.GOOD_GRADES:
					if definition.good_id==good and str(definition.level)==grade: grade_name=str(definition.name)
				row.set_text(0,preload("res://scripts/oxide.gd").roman(int(grade)))
				row.set_tooltip_text(0,"%s · %s · %s"%[Definitions.GOODS[good].name,preload("res://scripts/oxide.gd").roman(int(grade)),grade_name])
				row.set_custom_color(0,Color("b1c3af"))
				grade_rows[good][grade]=row
			_set_values(grade_rows[good][grade],data.grades[grade])
	_filter()

func _set_values(row: TreeItem, data: Dictionary) -> void:
	var produced:=DataSchema.number(data.get("produced"))
	var consumed:=DataSchema.number(data.get("consumed"))
	var values: Array=[DataSchema.number(data.get("quantity")),produced,consumed,produced-consumed]
	for i in range(4):
		row.set_text(i+1,("+" if i==3 and values[i]>0.00001 else "")+_number(values[i]))
		row.set_text_alignment(i+1,HORIZONTAL_ALIGNMENT_RIGHT)
	row.set_custom_color(4,Color("b5d49a") if produced>consumed else (Color("e4a08e") if produced<consumed else Color("bac4bd")))

func _filter() -> void:
	var wanted:=search.text.strip_edges().to_lower()
	for good in rows:
		var listed:bool=show_all.button_pressed or not wanted.is_empty() or active.get(good,false) or "catalogue" not in DataSchema.array(Definitions.GOODS[good].get("tags"))
		rows[good].visible=listed and (wanted.is_empty() or str(Definitions.GOODS[good].name).to_lower().contains(wanted))

static func _number(value: float) -> String:
	return str(roundi(value)) if is_equal_approx(value,roundf(value)) else ("%.2f"%value).trim_suffix("0").trim_suffix("0").trim_suffix(".")
