extends PanelContainer
## Overview of every catalog good; focus enumerates every producing recipe. Goods show as 60 px icons
## with their quantity in front and their name only on hover (owner, 10 December 2026).
signal closed
const Icons = preload("res://scripts/good_icons.gd")
const Row = preload("res://scripts/recipe_row.gd")
var graph := GraphEdit.new()
var heading := Label.new()
## The focused good's icon beside the heading.
var heading_good := HBoxContainer.new()
## A good's card is 1.5 times the standard icon slot (owner: cards 50% taller, 11 December).
const CARD := 1.5
var model
var focused_good := ""
var nodes: Dictionary = {}
var edges: Array = []
var recipes: Dictionary = {}

func _ready() -> void:
	var style := StyleBoxFlat.new()
	style.bg_color = Color("152523")
	style.set_content_margin_all(18)
	add_theme_stylebox_override("panel", style)
	var column := VBoxContainer.new()
	add_child(column)
	var bar := HBoxContainer.new()
	column.add_child(bar)
	heading.add_theme_font_size_override("font_size", 24)
	heading.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	bar.add_child(heading)
	heading_good.name = "HeadingGood"
	heading_good.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	heading_good.custom_minimum_size.y = Icons.size()
	bar.add_child(heading_good)
	for entry in [["All goods", func() -> void: show_all(model)], ["Fit", fit_graph], ["Close · G / Esc", func() -> void: closed.emit()]]:
		var button := Button.new()
		button.text = entry[0]
		button.pressed.connect(entry[1])
		bar.add_child(button)
	var help := Label.new()
	help.text = "Sources → products. Hover a good for its name; click it for all its recipes, quantities and consumers. Drag to pan; wheel/pinch to zoom."
	column.add_child(help)
	graph.size_flags_vertical = Control.SIZE_EXPAND_FILL
	graph.minimap_enabled = false
	graph.zoom_min = 1.0
	graph.zoom_max = 1.6
	graph.show_grid = false
	graph.show_arrange_button = false
	graph.show_grid_buttons = false
	graph.show_minimap_button = false
	column.add_child(graph)
	var window := Icons.root_window()
	if window != null: window.size_changed.connect(limit_zoom)
	graph.gui_input.connect(func(event: InputEvent) -> void:
		if event is InputEventMagnifyGesture:
			graph.zoom = clampf(graph.zoom * event.factor, graph.zoom_min, graph.zoom_max)
			graph.accept_event()
		elif event is InputEventPanGesture:
			graph.scroll_offset += event.delta * 25
			graph.accept_event())

func clear_graph() -> void:
	graph.clear_connections()
	for node in nodes.values():
		graph.remove_child(node)
		node.queue_free()
	nodes.clear()
	edges.clear()
	recipes.clear()
	recipes=Definitions.RECIPES.duplicate()

func card(id: String, title: String, body: String, position: Vector2, good: String = "", goods: Control = null) -> void:
	var node := GraphNode.new()
	node.name = "Card_%d" % nodes.size()
	node.title = title
	node.position_offset = position
	node.custom_minimum_size.x = 0
	node.add_theme_font_size_override("title_font_size", 18)
	node.add_theme_constant_override("separation", 0)
	var plate := StyleBoxFlat.new()
	plate.bg_color = Color("243b35")
	plate.set_content_margin_all(6)
	plate.content_margin_left = 12 # the first figure clears the left link dot
	plate.set_corner_radius_all(4)
	node.add_theme_stylebox_override("panel", plate)
	var title_plate := plate.duplicate()
	title_plate.bg_color = Color("3d5447")
	title_plate.content_margin_top = 3
	title_plate.content_margin_bottom = 3
	if not good.is_empty():
		# A good's card is its icon and almost nothing else: no title (the name is on hover), a 4 px
		# bar to drag it by and 2 px round the icon.
		plate.set_content_margin_all(2)
		if not focused_good.is_empty(): plate.content_margin_left = 10 # the stock figure clears the left link dot
		plate.set_corner_radius_all(3)
		title_plate.set_content_margin_all(0)
		title_plate.set_corner_radius_all(0)
		title_plate.corner_radius_top_left = 3
		title_plate.corner_radius_top_right = 3
		title_plate.content_margin_top = 2
		title_plate.content_margin_bottom = 2
		for part in node.get_titlebar_hbox().get_children(): part.hide()
	node.add_theme_stylebox_override("titlebar", title_plate)
	if not good.is_empty():
		# The icon itself is the focus control. Its stock ("12 [icon]") shows only once a good is focused.
		var shown := Icons.term(good, Row.amount(stock(good)) if not focused_good.is_empty() else "", body + "\nClick to see every recipe that makes or uses it", false, CARD)
		shown.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		shown.gui_input.connect(func(event: InputEvent) -> void:
			if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
				shown.accept_event()
				focus_good.call_deferred(good))
		node.add_child(shown)
	else:
		var column := VBoxContainer.new()
		column.add_theme_constant_override("separation", 6)
		# As wide as the recipe's equation on one line (wrapping past 560 px), never narrower than 240.
		var width := 240.0
		if goods != null:
			column.add_child(goods)
			for line in goods.get_children(): width = maxf(width, minf(560.0 * unit(), natural_width(line)))
		column.custom_minimum_size.x = width
		if not body.is_empty():
			var label := Label.new()
			label.text = body
			label.custom_minimum_size.x = width
			label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			column.add_child(label)
		node.add_child(column)
	node.set_slot(0, true, 0, Color("dcc18a"), true, 0, Color("8bbab1"))
	graph.add_child(node)
	nodes[id] = node

func link(from: String, to: String) -> void:
	if not nodes.has(from) or not nodes.has(to): return
	var edge := [from, to]
	if edge in edges: return
	edges.append(edge)
	graph.connect_node(nodes[from].name, 0, nodes[to].name, 0)

## Layout pixels per standard-slot pixel: 1 at 1080p and above, 1.5 at 720p, where every slot grows.
func unit() -> float:
	return Icons.size() / float(Icons.DISPLAY)

## Zooming out stops where the smallest icon on show would drop under 60 screen pixels: the cards'
## icons on the overview, the recipes' icons once a good is focused.
func limit_zoom() -> void:
	var smallest: float = Icons.size(CARD) if focused_good.is_empty() else Icons.size()
	graph.zoom_min = minf(1.0, Icons.DISPLAY / (smallest * Icons.screen_scale()))
	if graph.zoom < graph.zoom_min: graph.zoom = graph.zoom_min

func stock(good: String) -> float:
	return preload("res://scripts/graded_inventory.gd").quantity(model.stock,good) if model != null else 0.0

## Hover text for a good's card, after its name.
func good_body(good: String) -> String:
	var record := DataSchema.normalize("good", Definitions.GOODS.get(good))
	var available: float = stock(good)
	var status := ""
	if good in ["coal", "clay"] and model != null:
		status = "\nRecovery " + ("unlocked" if good in model.research.goods() else "locked by research")
	var grades:=PackedStringArray()
	for g in Definitions.GOOD_GRADES:
		if g.good_id==good: grades.append("%s %s: %.1f"%[preload("res://scripts/oxide.gd").roman(int(g.level)),g.name,preload("res://scripts/graded_inventory.gd").quantity(model.stock,good,g.level,g.level) if model!=null else 0.0])
	return "Stock %.1f · %s%s\n%s" % [available, record.get("display_unit", ""), status," · ".join(grades)]

func show_all(world = null) -> void:
	model = world
	focused_good = ""
	clear_graph()
	heading.text = "GOODS GRAPH  /  ALL GOODS"
	_heading_good("")
	# First attainable tier, including alternative routes. Raising tiers
	# through every edge collapses a recycling economy into a single column.
	var tiers:Dictionary={}
	var pending:=recipes.values()
	while not pending.is_empty():
		var changed:=false
		var remaining:Array=[]
		for recipe in pending:
			var depth:=0
			for input in recipe.consumes:
				if input.optional: continue
				if not tiers.has(input.good):
					depth=-1
					break
				depth=maxi(depth,tiers[input.good]+1)
			if depth<0:
				remaining.append(recipe)
				continue
			for output in recipe.produces:
				if not tiers.has(output.good):
					tiers[output.good]=depth
					changed=true
		if not changed: break
		pending=remaining
	for good in Definitions.GOODS:
		if not tiers.has(good): tiers[good]=0
	var rows := {}
	var connected := {}
	for recipe in recipes.values():
		for output in recipe.produces:
			connected[output.good] = true
			for input in recipe.consumes: connected[input.good] = true
	var isolated_row := 0
	# Goods with no recipe links fill a grid as tall as the tallest linked column (at least 8 rows).
	var isolated_rows := 8
	for good in Definitions.GOODS:
		if connected.has(good): rows[tiers[good]] = rows.get(tiers[good], 0) + 1
	for count in rows.values(): isolated_rows = maxi(isolated_rows, count)
	rows.clear()
	var card := Icons.size(CARD)
	var isolated_x: float = (int(tiers.values().max()) + 1) * (card + 110) + 60 if not tiers.is_empty() else 0
	for good in Definitions.GOODS:
		var tier: int = tiers[good]
		var row: int = rows.get(tier, 0)
		var position := Vector2(tier * (card + 110), row * (card + 22))
		if connected.has(good): rows[tier] = row + 1
		else:
			position = Vector2(isolated_x + floori(float(isolated_row) / isolated_rows) * (card + 24), (isolated_row % isolated_rows) * (card + 22))
			isolated_row += 1
		card(good, "", good_body(good) + ("\nNo recipe links yet" if not connected.has(good) else ""), position, good)
	for recipe in recipes.values():
		for output in recipe.produces:
			for input in recipe.consumes: link(input.good, output.good)
	fit_graph.call_deferred()

func _heading_good(good: String) -> void:
	for child in heading_good.get_children():
		heading_good.remove_child(child)
		child.queue_free()
	if not good.is_empty(): heading_good.add_child(Icons.term(good, "", good_body(good)))

## A recipe as "10 [icon] + 2 [icon] = 1 [icon]", wrapping in its card; grades and amounts on hover.
func equation(recipe: Dictionary) -> HFlowContainer:
	var row := HFlowContainer.new()
	row.name = "Equation"
	row.add_theme_constant_override("h_separation", 8)
	row.add_theme_constant_override("v_separation", 4)
	for side in [[recipe.consumes, true], [recipe.produces, false]]:
		if not side[1]: row.add_child(Icons.symbol("="))
		if side[0].is_empty(): row.add_child(Icons.symbol("∅"))
		for i in range(side[0].size()):
			var entry: Dictionary = side[0][i]
			if i > 0: row.add_child(Icons.symbol("+"))
			var qty: String = Row.amount(DataSchema.number(entry.get("qty")))
			row.add_child(Icons.term(str(entry.get("good")), qty, "%s · %s per cycle" % [Row.grade_text(entry, side[1]), qty]))
	return row

## The width a row of goods takes on one line.
func natural_width(row: Control) -> float:
	if not row is Container: return row.get_combined_minimum_size().x
	var total := 0.0
	for child in row.get_children(): total += child.get_combined_minimum_size().x + 8.0
	return total

## Emissions as icons ("Emits 2 [icon]"), or null.
func emissions(recipe: Dictionary) -> Control:
	if recipe.emits.is_empty(): return null
	var amounts := {}
	for entry in recipe.emits: amounts[str(entry.get("good"))] = DataSchema.number(entry.get("qty"))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	var label := Label.new(); label.text = "Emits"
	row.add_child(label)
	row.add_child(Icons.sum(amounts))
	return row

func recipe_goods(recipe: Dictionary, with_emissions: bool) -> VBoxContainer:
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 6)
	column.add_child(equation(recipe))
	var emitted: Control = emissions(recipe) if with_emissions else null
	if emitted != null: column.add_child(emitted)
	return column

func focus_good(good: String) -> void:
	if not Definitions.GOODS.has(good): return
	focused_good = good
	clear_graph()
	heading.text = "GOODS GRAPH  /  "
	_heading_good(good)
	var producer_count:=0
	for r in recipes.values():
		for e in r.produces:
			if e.good==good: producer_count+=1; break
	var producer_columns:=mini(3,maxi(1,ceili(float(producer_count)/4.0)))
	var step:=410.0*unit()
	var output_x:=step*(producer_columns+1)
	card(good, "", good_body(good), Vector2(output_x, 300 * unit()), good)
	var row := 0
	var input_row := 0
	for id in recipes:
		var recipe: Dictionary = recipes[id]
		var produces := false
		for output in recipe.produces:
			if output.good == good: produces = true
		if not produces: continue
		var recipe_id := "recipe:" + str(id)
		var body := "%s · %.1f work hours" % [Definitions.BUILDINGS.get(recipe.building_type,{}).get("name",recipe.building_type), recipe.duration / Definitions.SECONDS_PER_HOUR]
		if not recipe.research.is_empty(): body+="\nResearch: "+preload("res://scripts/research.gd").TOPICS.get(recipe.research,{}).get("name",recipe.research)
		if recipe.energy>0: body+="\nEnergy: %.2f"%recipe.energy
		card(recipe_id, recipe.name, body, Vector2(step+(row%producer_columns)*step,floori(float(row)/producer_columns)*300*unit()), "", recipe_goods(recipe, true))
		row += 1
		link(recipe_id, good)
		for input in recipe.consumes:
			var input_id: String = "input:" + str(input.good)
			if not nodes.has(input_id):
				card(input_id, "", good_body(input.good), Vector2(0, input_row * (Icons.size(CARD) + 30)), input.good)
				input_row += 1
			link(input_id, recipe_id)
	if row == 0:
		card("source", "Source / deposit", "No producing recipe is defined.\nReplenishment: %.1f units/day" % Definitions.DEPOSIT_REGEN_PER_DAY.get(good, 0.0), Vector2(step, 0))
		link("source", good)
	var consumer_row := 0
	for id in recipes:
		var recipe: Dictionary = recipes[id]
		for input in recipe.consumes:
			if input.good != good: continue
			var consumer_id := "consumer:" + str(id)
			card(consumer_id, "Used by · " + recipe.name, "", Vector2(output_x+step, consumer_row * 230 * unit()), "", recipe_goods(recipe, false))
			link(good, consumer_id)
			consumer_row += 1
			break
	fit_graph.call_deferred()

func fit_graph() -> void:
	limit_zoom()
	if nodes.is_empty(): return
	var bounds := Vector2.ONE
	for node in nodes.values(): bounds = bounds.max(node.position_offset + node.size)
	graph.zoom = clampf(minf((graph.size.x - 100) / bounds.x, (graph.size.y - 100) / bounds.y), graph.zoom_min, 1.0)
	graph.scroll_offset = (bounds * graph.zoom - graph.size) * 0.5
