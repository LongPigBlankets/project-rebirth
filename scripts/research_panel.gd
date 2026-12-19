extends PanelContainer
## One connected card tree inspired by Carbon and Capital's navy/brass layout.
const HudIcons=preload("res://scripts/hud_icons.gd")
const Research=preload("res://scripts/research.gd")
var positions: Dictionary={}
func layout_positions() -> void:
	var ranks: Dictionary={}
	for pass_index in range(Research.TOPICS.size()):
		for id in Research.TOPICS:
			var depth:=1
			for parent in Research.DEPENDENCIES.get(id,[]): depth=maxi(depth,int(ranks.get(parent,0))+1)
			ranks[id]=depth
	var rows: Dictionary={}
	for id in Research.TOPICS:
		var depth: int=ranks[id]
		var row: int=rows.get(depth,0)
		positions[id]=Vector2(depth*330,row*210)
		rows[depth]=row+1
signal closed
var model
var labels: Dictionary={}
var cards: Dictionary={}
var bars: Dictionary={}
var graph: GraphEdit
var search: LineEdit
var details: Label
var selected: String=""
func style(color: Color,border: Color) -> StyleBoxFlat:
	var box:=StyleBoxFlat.new(); box.bg_color=color; box.border_color=border
	box.set_border_width_all(2); box.set_corner_radius_all(10); box.set_content_margin_all(16)
	return box
func _ready() -> void:
	add_theme_stylebox_override("panel",style(Color("0a2033"),Color("b29b65")))
	var column:=VBoxContainer.new(); column.add_theme_constant_override("separation",16); add_child(column)
	var header:=HBoxContainer.new(); column.add_child(header)
	header.add_child(HudIcons.badge("research",48))
	var title:=Label.new(); title.text="RESEARCH  /  THE SETTLEMENT TREE"; title.add_theme_font_size_override("font_size",26); header.add_child(title)
	search=LineEdit.new(); search.placeholder_text="Search name or reward"; search.clear_button_enabled=true; search.size_flags_horizontal=Control.SIZE_EXPAND_FILL; header.add_child(search)
	search.text_changed.connect(func(_text): refresh())
	var fit:=Button.new(); fit.text="Fit tree"; header.add_child(fit); fit.pressed.connect(fit_tree)
	for direction in [-1,1]:
		var zoom_button:=Button.new(); zoom_button.text="−" if direction<0 else "+"; header.add_child(zoom_button)
		zoom_button.pressed.connect(func(): graph.zoom=clampf(graph.zoom*pow(1.15,direction),graph.zoom_min,graph.zoom_max))
	var close:=Button.new(); close.text="Close · T / Esc"; header.add_child(close); close.pressed.connect(func(): closed.emit())
	var intro:=Label.new(); intro.text="Learn by doing. Complete each milestone and its connected prerequisites to unlock automatically."; column.add_child(intro)
	var body:=HBoxContainer.new(); body.size_flags_vertical=Control.SIZE_EXPAND_FILL; column.add_child(body)
	graph=GraphEdit.new(); graph.name="TechnologyTree"; graph.size_flags_horizontal=Control.SIZE_EXPAND_FILL; graph.size_flags_vertical=Control.SIZE_EXPAND_FILL
	graph.minimap_enabled=false; graph.show_grid=false; graph.snapping_enabled=false; graph.zoom_min=0.2; graph.zoom_max=1.4
	body.add_child(graph)
	graph.get_menu_hbox().hide()
	var side:=PanelContainer.new(); side.custom_minimum_size.x=280; side.add_theme_stylebox_override("panel",style(Color("122d40"),Color("655d48"))); body.add_child(side)
	details=Label.new(); details.custom_minimum_size.x=245; details.size_flags_vertical=Control.SIZE_EXPAND_FILL; details.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART; details.vertical_alignment=VERTICAL_ALIGNMENT_TOP; side.add_child(details)
	layout_positions()
	add_card("camp","Settled knowledge",Vector2(0,300))
	labels.camp.text="Practical discoveries\nOne shared technology tree"
	for id in positions: add_card(id,Research.TOPICS[id].name,positions[id])
	for id in positions:
		var parents: Array=Research.DEPENDENCIES.get(id,[])
		if parents.is_empty(): graph.connect_node("camp",0,id,0)
		else:
			for parent in parents: graph.connect_node(parent,0,id,0)
	graph.node_selected.connect(func(node): selected=str(node); refresh())
	graph.resized.connect(fit_tree)
	visibility_changed.connect(func(): if visible: fit_tree.call_deferred())
	refresh(); fit_tree.call_deferred()
func add_card(id: String,title: String,point: Vector2) -> void:
	var card:=GraphNode.new(); card.name=id; card.title=title; card.position_offset=point+Vector2(50,50); card.custom_minimum_size=Vector2(265,165)
	card.add_theme_stylebox_override("titlebar",style(Color("21435b"),Color("617573")))
	card.add_theme_stylebox_override("panel",style(Color("15334a"),Color("617573")))
	card.draggable=false; card.resizable=false; graph.add_child(card); cards[id]=card
	var content:=HBoxContainer.new()
	card.add_child(content)
	if id=="camp": content.add_child(HudIcons.badge("knowledge",52))
	var label:=Label.new()
	label.custom_minimum_size=Vector2(174 if id=="camp" else 235,75)
	label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	label.add_theme_font_size_override("font_size",15)
	content.add_child(label)
	labels[id]=label
	var bar:=ProgressBar.new(); bar.custom_minimum_size.y=12; bar.show_percentage=false; card.add_child(bar); bars[id]=bar
	card.set_slot(0,id!="camp",0,Color("b29b65"),true,0,Color("b29b65"))
func fit_tree() -> void:
	if graph==null or graph.size.x<1: return
	var bounds:=Vector2(330,470)
	for point in positions.values(): bounds=bounds.max(point+Vector2(380,230))
	graph.zoom=clampf(minf((graph.size.x-50)/bounds.x,(graph.size.y-50)/bounds.y),graph.zoom_min,1.0)
	_align_tree.call_deferred()
func _align_tree() -> void:
	graph.scroll_offset=Vector2.ZERO
func refresh() -> void:
	if model==null or graph==null: return
	var chain: Array=[]
	if Research.TOPICS.has(selected):
		chain.append(selected)
		var index:=0
		while index<chain.size():
			for parent in Research.DEPENDENCIES.get(chain[index],[]):
				if parent not in chain: chain.append(parent)
			index+=1
	for id in positions:
		var topic: Dictionary=Research.TOPICS[id]
		var done: bool=model.unlocked(id)
		var amount: float=minf(model.progress(topic.good),topic.required)
		var ratio: float=amount/topic.required
		var progress_text: String="%.1f / %.0f hours"%[amount/3600.0,topic.required/3600.0] if topic.good=="kiln_seconds" else "%d / %d"%[amount,topic.required]
		labels[id].text=("UNLOCKED (CHEAT)" if model.cheat_unlock_all else ("UNLOCKED" if done else "LOCKED"))+"\n"+topic.task.replace(" (seconds)","")+"\n"+progress_text
		bars[id].value=ratio*100
		cards[id].add_theme_stylebox_override("panel",style(Color("234641") if done else Color("15334a"),Color("ead09a") if id in chain else Color("617573")))
		var matches: bool=search.text.is_empty() or (topic.name+" "+topic.get("effect","")).to_lower().contains(search.text.to_lower())
		cards[id].modulate=Color.WHITE if matches else Color(1,1,1,0.28)
	if Research.TOPICS.has(selected):
		var topic: Dictionary=Research.TOPICS[selected]
		var parents:=PackedStringArray()
		for parent in Research.DEPENDENCIES.get(selected,[]): parents.append(Research.TOPICS[parent].name+ (" ✓" if model.unlocked(parent) else " · locked"))
		details.text=topic.name+"\n\n"+topic.get("effect","Enables gathering and carrying "+str(topic.get("unlocks","")))+"\n\nMILESTONE\n"+topic.task.replace(" (seconds)","")+"\n\nPREREQUISITES\n"+("Settlement knowledge" if parents.is_empty() else "\n".join(parents))+"\n\n"+("Unlocked" if model.unlocked(selected) else "Keep working towards the milestone.")
	else: details.text="ONE CONNECTED TREE\n\nSelect a card to inspect its rewards and prerequisites.\n\nGreen cards are unlocked. Lines show dependencies.\n\nPan and zoom to explore; Fit tree returns to the overview.\n\nNo research currency or category tabs."
