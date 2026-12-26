extends RefCounted
## Inspector controls for frontier objects; the model owns all mutations.
static func show_panel(ui,kind: String,id: int) -> void:
	ui._clear_inspector()
	var title := "EXCAVATION PATCH"
	if kind == "cart": title = ui.state.Carts.display_name(ui.state.Carts.get_cart(ui.state,id)).to_upper()
	var site:Dictionary=ui.state.Frontier.salvage_site(id,ui.state.frontier.station) if kind=="ruin" else {}
	if kind == "ruin": title = (site if site.get("station_lorry",false) else ui.state.Frontier.RUINS[id]).name.to_upper()
	ui._label(ui.inspector,title,18,ui.GOLD)
	ui.live_details=ui._label(ui.inspector,"",14,ui.MUTED)
	if kind=="ruin":
		preload("res://scripts/manuals_panel.gd").cache_label(ui,id)
	if kind=="cart":
		var cart: Dictionary=ui.state.Carts.get_cart(ui.state,id)
		if cart.get("broken",false):
			var picker:=OptionButton.new(); picker.name="SalvageWorker"
			for s in ui.state.settlers:
				if s.cart_id>=0: continue
				picker.add_item(s.display_name); picker.set_item_metadata(picker.item_count-1,s.id)
			ui.inspector.add_child(picker)
			ui._button(ui.inspector,"Salvage for 30 Metal Scrap",func():
				if picker.selected>=0: ui.message(ui._command("cart_salvage",{"cart":id,"settler":int(picker.get_item_metadata(picker.selected))}).message))
			ui._hint(ui.inspector,"Cannot be repaired, driven or refuelled. A settler dismantles it on arrival; 30 Metal Scrap is left as a pickup pile. No tool required.")
			refresh(ui,kind,id); return
		if int(cart.driver)<0:
			var picker=OptionButton.new()
			for s in ui.state.settlers:
				if s.cart_id>=0: continue
				picker.add_item(s.display_name)
				picker.set_item_metadata(picker.item_count-1,s.id)
			ui.inspector.add_child(picker)
			ui._button(ui.inspector,"Assign settler" if ui.state.Carts.hand_pushed(cart) else "Assign driver",func() -> void:
				if picker.item_count==0: return
				for s in ui.state.settlers:
					if s.id==picker.get_item_metadata(picker.selected):
						ui.message("Driver assigned." if ui._command("cart_driver",{"cart":id,"settler":s.id}).ok else "Driver cannot reach this cart.")
				ui._select("cart",id))
		else:
			ui._button(ui.inspector,"Release settler",func() -> void:
				ui._command("cart_release",{"cart":id})
				ui._select("cart",id))
		if ui.state.Carts.single_good(cart):
			ui._paragraph(ui.inspector,"One good per load. Unload before switching goods.")
		ui._button(ui.inspector,"Unload at nearest Storage",func() -> void: ui._command("cart_unload",{"cart":id}))
		if ui.state.Carts.hand_pushed(cart):
			ui._hint(ui.inspector,"Secondary-click to push the wheelbarrow or wait at a worksite. Nearby workers can load it. When full it returns to Storage and comes back. No fuel needed.")
			refresh(ui,kind,id)
			return
		if ui.state.Carts.single_good(cart): ui._hint(ui.inspector,"Secondary-click a grade 3 or 4 Loose Store to fill up with what it holds. The load stays aboard until you unload it.")
		ui._hint(ui.inspector,"Secondary-click ground to drive, or a deposit / workplace to wait there. Nearby workers deliver to the cart. When full it unloads at the nearest reachable Storage and returns. The driver remains linked during food, water and sleep breaks.")
		if ui.state.Carts.electric(cart):
			ui._paragraph(ui.inspector,"Charges from the settlement's electricity while it stands near Storage or a Workshop. Run flat elsewhere? Select a settler carrying a Battery and secondary-click the car. One Battery recharges it fully.")
		else:
			ui._paragraph(ui.inspector,"Out of fuel? Select a settler carrying Diesel G2 and secondary-click the vehicle to refuel it. It fills up from stored Diesel G2 whenever its driver passes Storage or a Workshop. One unit lasts %.0f km."%(ui.state.Carts.unit_metres(cart)/1000.0))
	elif not site.is_empty():
		var shop := preload("res://scripts/machine_shop_panel.gd").new()
		shop.name = "ShopInventory"
		ui.inspector.add_child(shop)
		shop.build(ui,site)
	elif kind=="ruin":
		ui._hint(ui.inspector,"Select Mira (settler 3), or another settler with Survival, then secondary-click the ruin." + ("" if id==0 else " Salvage is placed outside and must be hauled to Storage."))
		if ui.state.Frontier.supports_overgrowth(id):
			ui._label(ui.inspector,"RUIN CONDITION",14,ui.GOLD)
			preload("res://scripts/machine_shop_panel.gd").add_overgrowth(ui.inspector,ui,id)
		if id == 0: ui._hint(ui.inspector,"Recovery registers one salvaged Car at the Workshop. Dismantle it for an Engine and have Ada inspect it. Haul the diesel cans from the entrance.")
	else:
		dig_controls(ui)
		ui._hint(ui.inspector,"100 plots, each 1×1m. Build a Digsite within 5m of the edge. Each worker digs 1m per eight effective work-hours, and up to eight work side by side. Iron Ore starts at 2m. Select Mine Iron Ore at the Digsite to dig 6 Iron Ore an hour with each worker, 48 with eight. A Tool, which mining needs, adds 5%; Mining Equipment set up at the Digsite adds 10% per grade.")
	refresh(ui,kind,id)

static func fuel_text(carts,cart:Dictionary) -> String:
	var left:=DataSchema.number(cart.get("fuel_metres"))
	if carts.electric(cart): return "Battery %.0f%% · range %.1f km"%[100.0*left/carts.tank_metres(cart),left/1000.0]
	return "Tank %.1f / %d Diesel G2 · range %.1f km"%[left/carts.unit_metres(cart),carts.tank_units(cart),left/1000.0]

static func refresh(ui,kind: String,id: int) -> void:
	if kind=="ruin" and ui.inspector.has_node("ManualCache"):
		var label:Label=ui.inspector.get_node("ManualCache")
		label.text=label.get_meta("contents") if preload("res://scripts/workshop_manuals.gd").searched(ui.state,id) else "Survey to recover a training manual cache."
	if kind=="cart":
		var cart: Dictionary=ui.state.Carts.get_cart(ui.state,id)
		if cart.is_empty(): ui.live_details.text="Salvaged · 30 Metal Scrap left for collection"; return
		if cart.get("broken",false): ui.live_details.text="Broken pickup · salvage only\nSalvage yield: 30 Metal Scrap"; return
		var driver: String="Unassigned"
		for s in ui.state.settlers:
			if s.id==int(cart.driver): driver=s.display_name+" · "+s.activity
		var contents:=PackedStringArray()
		for token in cart.cargo:
			if cart.cargo[token]<=0: continue
			var good:String=ui.state.Inventory.good(token)
			contents.append("%s %s × %d"%[Definitions.GOODS[good].name,ui.Oxide.roman(ui.state.Inventory.grade(token)),cart.cargo[token]])
		ui.live_details.text="%s\nCargo %s / %d weight\n%s\nMode: %s"%[driver,Definitions.format_weight(ui.state.Carts.weight(cart)),ui.state.Carts.capacity(cart),"\n".join(contents),cart.mode]
		if ui.state.Carts.deck_full(cart): ui.live_details.text+="\nCargo bed full"
		var operator=ui.state.get_settler(int(cart.driver))
		if ui.state.Carts.hand_pushed(cart):
			ui.live_details.text+="\nHand-pushed · %.2fm / game-second"%(operator.walking_speed() if operator!=null and operator.driving else SettlerData.CARRY_SPEED)
		else:
			var speed:float=operator.walking_speed() if operator!=null and operator.driving else 0.30
			ui.live_details.text+="\nDriving speed %.2f m / game-second\n%s"%[speed,fuel_text(ui.state.Carts,cart)]
	elif kind=="ruin" and ui.inspector.has_node("ShopInventory"):
		ui.inspector.get_node("ShopInventory").refresh()
	elif kind=="ruin":
		var recovered: bool = ui.state.frontier.ruin_recovered if id == 0 else id in ui.state.frontier.recovered_houses
		var items := PackedStringArray()
		var goods: Dictionary = ui.state.Frontier.RUINS[id].goods
		for good in goods:
			var unit := " kg" if Definitions.GOODS[good].unit == "kg" else ""
			var grade: int = ui.state.Frontier.ruin_grade(id,good)
			var suffix: String = " "+ui.Oxide.roman(grade) if grade>1 else ""
			items.append("%s%s  ×  %d%s" % [Definitions.GOODS[good].name, suffix, goods[good], unit])
		ui.live_details.text = "Salvaged — haul the goods to Storage" if recovered else "\n".join(items) + "\nRequires Survival"
	elif kind=="excavation":
		var exposed=0
		var volume=0
		for depth in ui.state.frontier.depths:
			volume+=depth
			if depth>=2: exposed+=1
		ui.live_details.text="10×10m patch\nExcavated %dm³\nIron Ore exposed in %d / 100 plots"%[volume,exposed]
		ui.live_details.text+="\nSelected plots: %d / 100 (none = whole patch)"%ui.state.frontier.focused_plots.size()
		ui.live_details.text+="\nEach 1m ore block: %d Iron Ore\n6 Iron Ore an hour for each worker"%ui.state.Frontier.HEMATITE_PER_BLOCK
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
	ui._hint(ui.inspector,"North ↑ · numbers show depth in metres. Click to toggle squares; gold marks your selection. Both Dig and Mine Iron Ore use selected plots, shallowest first. No selection = whole patch. Hover an exposed plot for the Iron Ore left in its current block.")
	update_dig_grid(ui)

static func update_dig_grid(ui) -> void:
	var grid: GridContainer=ui.inspector.get_node_or_null("DigPlotGrid")
	if grid==null: return
	for i in range(100):
		var button: Button=grid.get_child(i)
		button.text=str(ui.state.frontier.depths[i])
		button.set_pressed_no_signal(i in ui.state.frontier.focused_plots)
		button.tooltip_text="1m plot · current depth %dm"%ui.state.frontier.depths[i]
		if ui.state.frontier.depths[i]>=2:
			button.tooltip_text+="\nIron Ore remaining: %d / %d in this 1m block."%[ui.state.frontier.ore_remaining(i),ui.state.Frontier.HEMATITE_PER_BLOCK]
		else: button.tooltip_text+="\nDig to 2m to expose Iron Ore."

static func furnace_controls(ui,b) -> void:
	if b.kind=="digsite":
		var kit: int=preload("res://scripts/skill_progression.gd").equipment_grade(b)
		ui._button(ui.inspector,"Pack up Mining Equipment %s"%preload("res://scripts/oxide.gd").roman(kit) if kit>0 else "Set up Mining Equipment · +10% per grade",func() -> void:
			var result: Dictionary=ui._command("mining_equipment",{"building":b.id,"install":kit==0})
			ui.message(("Mining Equipment packed back into Storage." if kit>0 else "Mining Equipment set up.") if result.ok else "Bring Mining Equipment to Storage first.")
			ui._show_building.call_deferred(ui.state.get_building(b.id)))
		ui._button(ui.inspector,"Choose digging / mining plots",func() -> void:
			ui._select("excavation",0)
			ui.camera_target=Vector3(143,0,105)
			ui.distance=minf(ui.distance,40)
			ui._update_camera())
	if b.kind=="furnace":
		ui._hint(ui.inspector,"Preheat Iron Ore and Cast Iron require Metallurgy. Cast molten material in the same furnace that preheated it. Workers learn Metallurgy after 20 cumulative days of furnace work.")
