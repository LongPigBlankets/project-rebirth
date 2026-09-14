extends PanelContainer
## Overview of every catalog good; focus enumerates every producing recipe.
signal closed
var graph := GraphEdit.new()
var heading := Label.new()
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
	heading.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bar.add_child(heading)
	for entry in [["All goods", func() -> void: show_all(model)], ["Fit", fit_graph], ["Close · G / Esc", func() -> void: closed.emit()]]:
		var button := Button.new()
		button.text = entry[0]
		button.pressed.connect(entry[1])
		bar.add_child(button)
	var help := Label.new()
	help.text = "Sources → products. Click Focus on a good for all recipes, quantities and consumers. Drag to pan; wheel/pinch to zoom."
	column.add_child(help)
	graph.size_flags_vertical = Control.SIZE_EXPAND_FILL
	graph.minimap_enabled = false
	graph.zoom_min = 0.25
	graph.zoom_max = 1.6
	graph.show_grid = false
	graph.show_arrange_button = false
	graph.show_grid_buttons = false
	graph.show_minimap_button = false
	column.add_child(graph)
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
	for id in Definitions.RECIPES:
		recipes[id] = DataSchema.normalize("recipe", Definitions.RECIPES[id])

func card(id: String, title: String, body: String, position: Vector2, good: String = "") -> void:
	var node := GraphNode.new()
	node.name = "Card_%d" % nodes.size()
	node.title = title
	node.position_offset = position
	node.custom_minimum_size.x = 270
	node.add_theme_font_size_override("title_font_size", 18)
	var plate := StyleBoxFlat.new()
	plate.bg_color = Color("243b35")
	plate.set_content_margin_all(12)
	plate.set_corner_radius_all(6)
	node.add_theme_stylebox_override("panel", plate)
	var title_plate := plate.duplicate()
	title_plate.bg_color = Color("3d5447")
	node.add_theme_stylebox_override("titlebar", title_plate)
	var label := Label.new()
	label.text = body
	label.custom_minimum_size.x = 245
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	node.add_child(label)
	node.set_slot(0, true, 0, Color("dcc18a"), true, 0, Color("8bbab1"))
	if not good.is_empty():
		var focus := Button.new()
		focus.text = "Focus · " + Definitions.GOODS.get(good,{}).get("name",good.capitalize())
		focus.pressed.connect(func() -> void: focus_good(good))
		node.add_child(focus)
	graph.add_child(node)
	nodes[id] = node

func link(from: String, to: String) -> void:
	if not nodes.has(from) or not nodes.has(to): return
	var edge := [from, to]
	if edge in edges: return
	edges.append(edge)
	graph.connect_node(nodes[from].name, 0, nodes[to].name, 0)

func good_body(good: String) -> String:
	var record := DataSchema.normalize("good", Definitions.GOODS.get(good))
	var available: float = preload("res://scripts/graded_inventory.gd").quantity(model.stock,good) if model != null else 0.0
	var status := ""
	if good in ["coal", "clay"] and model != null:
		status = "\nRecovery " + ("unlocked" if good in model.research.goods() else "locked by research")
	var grades:=PackedStringArray()
	for g in Definitions.GOOD_GRADES:
		if g.good_id==good: grades.append("G%d %s: %.1f"%[g.level,g.name,preload("res://scripts/graded_inventory.gd").quantity(model.stock,good,g.level,g.level) if model!=null else 0.0])
	return "Stock %.1f · %s%s\n%s" % [available, record.get("display_unit", ""), status," · ".join(grades)]

func show_all(world = null) -> void:
	model = world
	focused_good = ""
	clear_graph()
	heading.text = "GOODS GRAPH  /  ALL GOODS"
	var tiers := {}
	for good in Definitions.GOODS: tiers[good] = 0
	# Bound relaxation to keep malformed or cyclic recipe data finite.
	for iteration in range(Definitions.GOODS.size()):
		var changed := false
		for recipe in recipes.values():
			for output in recipe.produces:
				if not tiers.has(output.good): continue
				for input in recipe.consumes:
					if not tiers.has(input.good) or input.good == output.good: continue
					var tier: int = mini(int(tiers[input.good]) + 1, Definitions.GOODS.size() - 1)
					if tiers[output.good] < tier:
						tiers[output.good] = tier
						changed = true
		if not changed: break
	var rows := {}
	var connected := {}
	for recipe in recipes.values():
		for output in recipe.produces:
			connected[output.good] = true
			for input in recipe.consumes: connected[input.good] = true
	var isolated_row := 0
	var isolated_x: float = (int(tiers.values().max()) + 1) * 520 + 60 if not tiers.is_empty() else 0
	for good in Definitions.GOODS:
		var tier: int = tiers[good]
		var row: int = rows.get(tier, 0)
		var position := Vector2(tier * 520, row * 165)
		if connected.has(good): rows[tier] = row + 1
		else:
			position = Vector2(isolated_x, isolated_row * 165)
			isolated_row += 1
		card(good, Definitions.GOODS.get(good,{}).get("name",good.capitalize()), good_body(good) + ("\nNo recipe links yet" if not connected.has(good) else ""), position, good)
	for recipe in recipes.values():
		for output in recipe.produces:
			for input in recipe.consumes: link(input.good, output.good)
	fit_graph.call_deferred()

func entries_text(entries: Array, input: bool) -> String:
	var parts := PackedStringArray()
	for entry in entries:
		var minimum:=int(entry.get("min_grade" if input else "grade",1))
		var maximum:=int(entry.get("max_grade",0))
		var suffix: String=("+" if maximum<=0 else ("–G%d"%maximum if maximum!=minimum else "")) if input else ""
		var amount:String=preload("res://scripts/recipe_row.gd").amount(DataSchema.number(entry.get("qty")))
		parts.append("%s %s (G%d%s)" % [amount, Definitions.GOODS.get(entry.get("good"),{}).get("name",entry.get("good","unknown")), minimum, suffix])
	return ", ".join(parts) if not parts.is_empty() else "None"

func focus_good(good: String) -> void:
	if not Definitions.GOODS.has(good): return
	focused_good = good
	clear_graph()
	heading.text = "GOODS GRAPH  /  " + Definitions.GOODS[good].name.to_upper()
	var producer_count:=0
	for r in recipes.values():
		for e in r.produces:
			if e.good==good: producer_count+=1; break
	var producer_columns:=mini(3,maxi(1,ceili(float(producer_count)/4.0)))
	var output_x:=410.0*(producer_columns+1)
	card(good, Definitions.GOODS.get(good,{}).get("name",good.capitalize()), good_body(good), Vector2(output_x, 300), good)
	var row := 0
	var input_row := 0
	for id in recipes:
		var recipe: Dictionary = recipes[id]
		var produces := false
		for output in recipe.produces:
			if output.good == good: produces = true
		if not produces: continue
		var recipe_id := "recipe:" + str(id)
		var body := "Inputs: %s\nOutputs: %s\n%s · %.1f work hours" % [entries_text(recipe.consumes, true), entries_text(recipe.produces, false), Definitions.BUILDINGS.get(recipe.building_type,{}).get("name",recipe.building_type), recipe.duration / Definitions.SECONDS_PER_HOUR]
		if not recipe.research.is_empty(): body+="\nResearch: "+preload("res://scripts/research.gd").TOPICS.get(recipe.research,{}).get("name",recipe.research)
		if recipe.energy>0: body+="\nEnergy: %.2f"%recipe.energy
		if not recipe.emits.is_empty(): body+="\nEmissions: "+entries_text(recipe.emits,false)
		card(recipe_id, recipe.name, body, Vector2(410+(row%producer_columns)*410,floori(float(row)/producer_columns)*300))
		row += 1
		link(recipe_id, good)
		for input in recipe.consumes:
			var input_id: String = "input:" + str(input.good)
			if not nodes.has(input_id):
				card(input_id, Definitions.GOODS[input.good].name, good_body(input.good), Vector2(0, input_row * 190), input.good)
				input_row += 1
			link(input_id, recipe_id)
	if row == 0:
		card("source", "Source / deposit", "No producing recipe is defined.\nReplenishment: %.1f units/day" % Definitions.DEPOSIT_REGEN_PER_DAY.get(good, 0.0), Vector2(410, 0))
		link("source", good)
	var consumer_row := 0
	for id in recipes:
		var recipe: Dictionary = recipes[id]
		for input in recipe.consumes:
			if input.good != good: continue
			var consumer_id := "consumer:" + str(id)
			card(consumer_id, "Used by · " + recipe.name, "Inputs: %s\nOutputs: %s" % [entries_text(recipe.consumes, true), entries_text(recipe.produces, false)], Vector2(output_x+410, consumer_row * 230))
			link(good, consumer_id)
			consumer_row += 1
			break
	fit_graph.call_deferred()

func fit_graph() -> void:
	if nodes.is_empty(): return
	var bounds := Vector2.ONE
	for node in nodes.values(): bounds = bounds.max(node.position_offset + node.size.max(Vector2(290, 130)))
	graph.zoom = clampf(minf((graph.size.x - 100) / bounds.x, (graph.size.y - 100) / bounds.y), graph.zoom_min, 1.0)
	graph.scroll_offset = (bounds * graph.zoom - graph.size) * 0.5
