extends RefCounted
## Inspector controls for frontier objects; the model owns all mutations.
static func show_panel(ui,kind: String,id: int) -> void:
	ui._clear_inspector()
	ui._label(ui.inspector,ui.state.Carts.display_name(ui.state.Carts.get_cart(ui.state,id)).to_upper() if kind=="cart" else {"ruin":"RUINED GARAGE","excavation":"EXCAVATION PATCH"}[kind],18,ui.GOLD)
	ui.live_details=ui._label(ui.inspector,"",14,ui.MUTED)
	if kind=="cart":
		var cart: Dictionary=ui.state.Carts.get_cart(ui.state,id)
		if cart.get("broken",false):
			var picker:=OptionButton.new(); picker.name="SalvageWorker"
			for s in ui.state.settlers:
				if s.cart_id>=0: continue
				picker.add_item(s.display_name); picker.set_item_metadata(picker.item_count-1,s.id)
			ui.inspector.add_child(picker)
			ui._button(ui.inspector,"Salvage for 30 Scrap",func():
				if picker.selected>=0: ui.message(ui._command("cart_salvage",{"cart":id,"settler":int(picker.get_item_metadata(picker.selected))}).message))
			ui._paragraph(ui.inspector,"Cannot be repaired, driven or refuelled. A settler dismantles it on arrival; 30 Scrap is left as a pickup pile. No tool required.")
			refresh(ui,kind,id); return
		if int(cart.driver)<0:
			var picker=OptionButton.new()
			for s in ui.state.settlers:
				if s.cart_id>=0: continue
				picker.add_item(s.display_name)
				picker.set_item_metadata(picker.item_count-1,s.id)
			ui.inspector.add_child(picker)
			ui._button(ui.inspector,"Assign driver",func() -> void:
				if picker.item_count==0: return
				for s in ui.state.settlers:
					if s.id==picker.get_item_metadata(picker.selected):
						ui.message("Driver assigned." if ui._command("cart_driver",{"cart":id,"settler":s.id}).ok else "Driver cannot reach this cart.")
				ui._select("cart",id))
		else:
			ui._button(ui.inspector,"Release settler",func() -> void:
				ui._command("cart_release",{"cart":id})
				ui._select("cart",id))
		ui._button(ui.inspector,"Unload at nearest Storage",func() -> void: ui._command("cart_unload",{"cart":id}))
		ui._paragraph(ui.inspector,"Secondary-click ground to drive, or a deposit / workplace to wait there. Nearby workers deliver to the cart. At full payload it unloads at the nearest reachable Storage and returns. The driver remains linked during food, water and sleep breaks.")
		ui._paragraph(ui.inspector,"Out of fuel? Select a settler carrying Fuels and secondary-click the vehicle to refuel it. It can also refuel from stored Fuels near Storage or a Workshop. One fuel lasts 1km.")
	elif kind=="ruin":
		ui._paragraph(ui.inspector,"Select Mira (settler 3), or another settler with Survival, then secondary-click the ruin. Salvage is placed outside and must be hauled to Storage. The engine unlocks Ada's Inspect Car Engine recipe at the Rudimentary Workshop.")
	else:
		dig_controls(ui)
		ui._paragraph(ui.inspector,"100 plots, each 1×1m. Build a Digsite within 5m of the edge. One worker digs 1m per eight effective work-hours; each assistant adds 25% speed to the shared shift. Survey the area or dig to identify the material.")
	refresh(ui,kind,id)

static func refresh(ui,kind: String,id: int) -> void:
	if kind=="cart":
		var cart: Dictionary=ui.state.Carts.get_cart(ui.state,id)
		if cart.is_empty(): ui.live_details.text="Salvaged · 30 Scrap left for collection"; return
		if cart.get("broken",false): ui.live_details.text="Broken pickup · scrap only\nSalvage yield: 30 Scrap"; return
		var driver: String="Unassigned"
		for s in ui.state.settlers:
			if s.id==int(cart.driver): driver=s.display_name+" · "+s.activity
		ui.live_details.text="%s\nCargo %d / %d\n%s\nMode: %s\nDriving speed: 0.30m / game-second\nFuel range: %.0fm · 1 Fuel / km"%[driver,ui.state.Carts.count(cart),ui.state.Carts.capacity(cart),str(cart.cargo),cart.mode,DataSchema.number(cart.get("fuel_metres"))]
	elif kind=="ruin":
		ui.live_details.text="Salvaged — haul the goods to Storage" if ui.state.frontier.ruin_recovered else "Contains 1 Car Engine and 10 Fuels\nRequires Survival"
	elif kind=="excavation":
		var exposed=0
		var volume=0
		for depth in ui.state.frontier.depths:
			volume+=depth
			if depth>=2: exposed+=1
		ui.live_details.text="10×10m patch\nExcavated %dm³" % volume
		if ui.state.frontier.iron_identified(): ui.live_details.text += "\nHematite exposed in %d / 100 plots" % exposed
		ui.live_details.text+="\nSelected plots: %d / 100 (none = whole patch)"%ui.state.frontier.focused_plots.size()
		if exposed > 0: ui.live_details.text+="\nEach 1m ore block: 10 hematite\n1 hematite per work cycle"
		update_dig_grid(ui)

static func dig_controls(ui) -> void:
	ui._label(ui.inspector,"DIG / MINE · toggle multiple 1m squares",12,ui.GOLD)
	var grid=GridContainer.new()
	grid.name="DigPlotGrid"
	grid.columns=10
	grid.add_theme_constant_override("h_separation",2)
	grid.add_theme_constant_override("v_separation",2)
	ui.inspector.add_child(grid)
	for i in range(100):
		var button=Button.new()
		button.name="Plot_%d"%i
		button.custom_minimum_size=Vector2(22,22)
		button.add_theme_stylebox_override("normal",StyleBoxEmpty.new())
		var selected_style:=StyleBoxFlat.new()
		selected_style.bg_color=Color("59684d")
		selected_style.set_content_margin_all(0)
		selected_style.set_corner_radius_all(4)
		button.add_theme_stylebox_override("pressed",selected_style)
		button.add_theme_font_size_override("font_size",11)
		button.add_theme_color_override("font_pressed_color",ui.GOLD)
		button.toggle_mode=true
		button.pressed.connect(func() -> void:
			ui._command("focus_dig",{"plot":i,"toggle":true})
			refresh(ui,"excavation",0)
			ui.message("Selection updated for digging and mining. Click squares again to deselect; no selection works the whole patch."))
		grid.add_child(button)
	ui._button(ui.inspector,"Clear focus · dig whole patch",func() -> void:
		ui._command("focus_dig",{"plot":-1})
		refresh(ui,"excavation",0))
	ui._paragraph(ui.inspector,"North ↑ · numbers show depth in metres. Click to toggle squares; gold marks your selection. Digging and mining use the shallowest selected plot first. Clear the selection to work the whole patch.")
	update_dig_grid(ui)

static func update_dig_grid(ui) -> void:
	var grid: GridContainer=ui.inspector.get_node_or_null("DigPlotGrid")
	if grid==null: return
	for i in range(100):
		var button: Button=grid.get_child(i)
		button.text=str(ui.state.frontier.depths[i])
		button.set_pressed_no_signal(i in ui.state.frontier.focused_plots)
		if ui.state.frontier.east_working_blocked and preload("res://scripts/frontier.gd").east_plot(i):
			button.text = "×"
			button.tooltip_text = "East working blocked. Assign a nearby Rehabilitation Yard G1 to clear it."
			continue
		button.tooltip_text="1m plot · current depth %dm"%ui.state.frontier.depths[i]
		if ui.state.frontier.depths[i]>=2:
			button.tooltip_text+="\nHematite remaining: %d / 10 in this 1m block\n1 per work cycle; after 10, dig down 1m to the next block."%ui.state.frontier.ore_remaining(i)
		else: button.tooltip_text+="\nDig here to expose the underlying rock."

static func furnace_controls(ui,b) -> void:
	if b.kind=="digsite":
		ui._button(ui.inspector,"Choose digging / mining plots",func() -> void:
			ui._select("excavation",0)
			ui.camera_target=Vector3(143,0,105)
			ui.distance=minf(ui.distance,40)
			ui._update_camera())
	if b.kind=="furnace":
		ui._paragraph(ui.inspector,"Preheat / Cast Hematite require Metallurgy. Molten material remains in the furnace, not global Storage. A Crucible transfers it to another furnace. Workers learn Metallurgy after 20 cumulative days of actual furnace work.")
	if b.kind!="crucible": return
	var pickers: Array[OptionButton]=[]
	for title in ["Source furnace","Destination furnace"]:
		ui._label(ui.inspector,title,14)
		var picker=OptionButton.new()
		for furnace in ui.state.buildings:
			if furnace.kind!="furnace": continue
			picker.add_item("%s · #%d"%[furnace.display_name,furnace.id])
			picker.set_item_metadata(picker.item_count-1,furnace.id)
		ui.inspector.add_child(picker)
		pickers.append(picker)
	if pickers[1].item_count>1: pickers[1].select(1)
	ui._button(ui.inspector,"Connect furnaces",func() -> void:
		if pickers[0].item_count<2: return
		var ok: bool=ui._command("connect_furnaces",{"building":b.id,"source":int(pickers[0].get_item_metadata(pickers[0].selected)),"destination":int(pickers[1].get_item_metadata(pickers[1].selected))}).ok
		ui.message("Connected: 3 molten hematite per hour." if ok else "Choose two different furnaces without an existing conflicting connection."))
