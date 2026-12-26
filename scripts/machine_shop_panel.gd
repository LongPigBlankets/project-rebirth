extends VBoxContainer
## All stock changes go through SimulationSession, including while paused.
const Factory := preload("res://scripts/factory_salvage.gd")
var site: Dictionary
var ui
var damage:OptionButton
var sections := OptionButton.new()
var workers := OptionButton.new()
var vehicles := OptionButton.new()
var goods := OptionButton.new()
var survey: Button
var hand: Button
var load_one: Button
var fill: Button
var dispatch: Button
var unload: Button
var supply: Button
var worker_status: Label
var vehicle_status: Label
var contents: Label
var dismantle: Button
var expected: Label
var key := ""

func picker(node: OptionButton, title: String) -> void:
	node.name = title
	node.fit_to_longest_item = false
	node.clip_text = true
	node.custom_minimum_size.y = 33
	add_child(node)
	node.item_selected.connect(func(_index): refresh())

func option(node: OptionButton, title: String, value: Variant) -> void:
	node.add_item(title)
	node.set_item_metadata(node.item_count-1,value)

func build(owner_ui, factory: Dictionary) -> void:
	site = factory
	ui = owner_ui
	add_theme_constant_override("separation",6)
	picker(sections,"Section")
	for section in site.stock:
		option(sections,site.titles[section],section)
	for i in sections.item_count:
		if sections.get_item_metadata(i) not in Factory.surveys(site,ui.state.frontier):
			sections.select(i)
			break
	key = ""
	picker(workers,"Worker")
	for s in ui.state.settlers:
		if s.cart_id>=0: continue
		var skilled: bool = s.skills.get("survival",0)>=1
		option(workers,s.display_name+(" · Survival" if skilled else ""),s.id)
		if skilled: workers.select(workers.item_count-1)
	worker_status = ui._paragraph(self,"")
	survey = ui._button(self,"Survey section",send_worker)
	contents = ui._paragraph(self,"",ui.CREAM)
	expected = ui._paragraph(self,"")
	expected.name = "ExpectedRecovery"
	dismantle = ui._button(self,"Dismantle equipment",take_apart)
	picker(goods,"Goods")
	hand = ui._button(self,"Collect by hand",func(): collect(false,false))
	ui._label(self,"VEHICLE LOADING",14,ui.GOLD)
	picker(vehicles,"Vehicles")
	for cart in ui.state.frontier.carts:
		if cart.get("broken",false): continue
		option(vehicles,ui.state.Carts.display_name(cart)+" #"+str(int(cart.id)),int(cart.id))
		if int(cart.driver)>=0: vehicles.select(vehicles.item_count-1)
	vehicle_status = ui._paragraph(self,"")
	dispatch = ui._button(self,"Send to loading bay",func(): vehicle_order(false))
	load_one = ui._button(self,"Load selected goods",func(): collect(true,false))
	fill = ui._button(self,"Fill from surveyed sections",func(): collect(true,true))
	unload = ui._button(self,"Unload at Storage",func(): vehicle_order(true))
	supply = ui._button(self,"Load parts and deliver to substation",func():
		ui.message(ui._command("station_salvage",{"ruin":site.id,"cart":vehicle_id()}).message)
		ui.view.frontier_view.update_live()
		refresh())
	supply.tooltip_text="Collect only outstanding repair parts from surveyed sections. Surplus stays at the site."
	if site.has("wreck"):
		sections.hide()
		dispatch.text="Send to wreck"
		if site.has("blockade"):
			ui._paragraph(self,"%d vehicles · %d destroyed · %d damaged"%[site.blockade.vehicles.size(),site.destroyed,site.blockade.vehicles.size()-site.destroyed])
		if site.has("station_lorry"):
			ui._paragraph(self,"Recover all goods to clear the lorry. Stale diesel needs a vehicle.").name="ClearanceHint"
			ui._button(self,"Back to substation",func(): ui._select("substation",0))
		else:
			ui._paragraph(self,"Use a vehicle to collect stale diesel. Taking the last goods clears the wreck from the road.")
		refresh()
		return
	ui._label(self,"RUIN CONDITION",14,ui.GOLD)
	damage=OptionButton.new()
	picker(damage,"Damage")
	var masonry := "concrete blocks" if Factory.foundation_good(site)=="concrete_block" else "bricks"
	for title in ["Original ruin","Heavily damaged","Shelled foundation · %s only"%masonry]: damage.add_item(title)
	damage.select(ui.state.frontier.factory_damage.get(str(site.id),0))
	if site.get("overgrowth",false):
		add_overgrowth(self,ui,site.id)
	ui._paragraph(self,"This foundation yields only %s. Taking the last pile clears the site in every condition."%masonry)
	damage.item_selected.connect(func(level):
		ui._command("factory_damage",{"ruin":site.id,"level":level})
		ui.view.frontier_view.update_live()
		refresh())
	refresh()

static func add_overgrowth(parent: Control, screen, id: int) -> void:
	var vegetation := CheckButton.new()
	vegetation.name = "Overgrowth"
	vegetation.text = "Overgrown"
	vegetation.button_pressed = screen.state.frontier.ruin_overgrowth.get(str(id),true)
	parent.add_child(vegetation)
	vegetation.toggled.connect(func(enabled):
		screen._command("ruin_overgrowth",{"ruin":id,"enabled":enabled})
		screen.view.frontier_view.update_live())

func worker_id() -> int:
	return int(workers.get_item_metadata(workers.selected)) if workers.selected>=0 else -1

func vehicle_id() -> int:
	return int(vehicles.get_item_metadata(vehicles.selected)) if vehicles.selected>=0 else -1

func send_worker() -> void:
	var done: bool = key in Factory.surveys(site,ui.state.frontier)
	var result: Dictionary
	if done:
		var worker=ui.state.get_settler(worker_id())
		if worker==null: return
		var door:=Factory.work_position(site,key,worker.position)
		result = ui._command("move",{"settler":worker_id(),"tile":door})
		if not result.ok and site.has("blockade"):
			var sides:Array=site.blockade.doors
			result=ui._command("move",{"settler":worker_id(),"tile":sides[1] if door==sides[0] else sides[0]})
	else:
		result = ui._command("recover_ruin",{"settler":worker_id(),"ruin":site.id,"section":key})
	if site.has("wreck"):
		ui.message("Heading to the wreck." if result.ok else "Choose a free Survival settler and a reachable wreck.")
	else:
		ui.message("Heading to "+site.titles[key]+"." if result.ok else "Choose a free Survival settler and a reachable section.")
	refresh()

func take_apart() -> void:
	var result: Dictionary = ui._command("factory_dismantle",{"ruin":site.id,"section":key,"settler":worker_id()})
	ui.message(result.message)
	ui.view.frontier_view.update_live()
	refresh()

func forecast(stock: Dictionary, expert) -> String:
	var rank := Factory.Dismantling.level(expert)
	var before := Factory.Dismantling.equipment(stock)
	return "%d of %d intact with %s (Mechanics L%d)"%[Factory.Dismantling.equipment(Factory.Dismantling.strip(stock,rank)),before,expert.display_name,rank]

func vehicle_order(deliver: bool) -> void:
	var cart: Dictionary = ui.state.Carts.get_cart(ui.state,vehicle_id())
	if cart.is_empty(): return
	var result: Dictionary
	if deliver:
		result = ui._command("cart_unload",{"cart":vehicle_id()})
	else:
		var dock:=Factory.dock(site,cart)
		result = ui._command("cart_order",{"cart":vehicle_id(),"tile":dock,"site":true})
		# A lorry on the near side of a bend may only be able to get to
		# the other loading point while the direct crossing is blocked.
		if not result.ok and site.has("blockade"):
			var sides:Array=site.blockade.docks
			result=ui._command("cart_order",{"cart":vehicle_id(),"tile":sides[1] if dock==sides[0] else sides[0],"site":true})
	ui.message(("Returning to Storage." if deliver else "Heading to the wreck." if site.has("wreck") else "Heading to the loading bay.") if result.ok else "Assign a driver and clear the route.")
	refresh()

func collect(vehicle: bool, all_sections: bool) -> void:
	var section := key
	if all_sections and section not in Factory.surveys(site,ui.state.frontier):
		if Factory.surveys(site,ui.state.frontier).is_empty(): return
		section = Factory.surveys(site,ui.state.frontier)[0]
	var args := {"ruin":site.id,"section":section,"good":"" if all_sections else goods.get_item_metadata(goods.selected),"all":all_sections}
	args["cart" if vehicle else "settler"] = vehicle_id() if vehicle else worker_id()
	var result: Dictionary = ui._command("factory_collect",args)
	ui.message(result.message)
	ui.view.frontier_view.update_live()
	refresh()

func good_name(good: String) -> String:
	if good=="diesel": return Definitions.grade_name(good,1)
	var grade: int = Factory.Inventory.grade(good)
	return Definitions.GOODS[Factory.Inventory.good(good)].name+(" "+preload("res://scripts/oxide.gd").roman(grade) if grade>1 else "")

func refresh() -> void:
	var f = ui.state.frontier
	var inventory := Factory.available(site,f)
	var left := Factory.total(inventory)
	ui.live_details.text = "%d units left · %d/%d surveyed" % [left,Factory.surveys(site,f).size(),site.stock.size()] if left else "Salvaged · All sections cleared"
	for i in sections.item_count:
		var area: String = sections.get_item_metadata(i)
		var qty := Factory.total({area:inventory[area]})
		var status := "%d left"%qty if area in Factory.surveys(site,f) else "Unsurveyed"
		var title: String = site.titles[area]+" · "+status
		if sections.get_item_text(i)!=title: sections.set_item_text(i,title)
	var selected: String = sections.get_item_metadata(sections.selected)
	if selected!=key or goods.item_count!=inventory[selected].size() or not inventory[selected].has(goods.get_item_metadata(0)):
		key = selected
		goods.clear()
		for item in inventory[key]:
			option(goods,good_name(item),item)
	var surveyed: bool = key in Factory.surveys(site,f)
	var stock: Dictionary = inventory[key]
	var item: String = goods.get_item_metadata(goods.selected)
	var person = ui.state.get_settler(worker_id())
	var here := Factory.can_collect(site,person,key)
	var item_good: String = Factory.Inventory.good(item)
	var shelled: bool = f.factory_damage.get(str(site.id),0)==2 and not site.has("wreck")
	var fixed: bool = surveyed and not shelled and Factory.Dismantling.equipment(stock)>0 and key not in Factory.dismantled(site,f)
	dismantle.visible = fixed
	expected.visible = fixed
	if fixed:
		var champion = Factory.Dismantling.best(ui.state.settlers)
		expected.text = "Best in the settlement: "+forecast(stock,champion)
		if here: expected.text += "\nBest here now: "+forecast(stock,Factory.Dismantling.best(Factory.Dismantling.crew(ui.state,person.position)))
		dismantle.disabled = not here
		dismantle.tooltip_text = "Take installed equipment apart so it can be collected. The best mechanic within 10 m decides how much stays intact. The rest becomes scrap. Each section can be dismantled once."
		if not here: dismantle.tooltip_text = "Send a settler to this section first. "+dismantle.tooltip_text
	survey.text = "Send to section" if surveyed else "Survey section"
	survey.disabled = person==null or person.cart_id>=0 or (here if surveyed else person.skills.get("survival",0)<1 or person.job=="ExploreRuin")
	worker_status.text = "Survey with a Survival settler." if not surveyed else "Send a settler here to collect by hand."
	if person!=null:
		if person.job=="ExploreRuin": worker_status.text = "Travelling to survey a section."
		elif here: worker_status.text = "At the section" if person.carried_amount>0 else "At the section · hands free"
		if person.carried_amount>0: worker_status.text += "\nCarrying %d %s"%[person.carried_amount,Definitions.GOODS[person.carried_good].name]
	var lines := PackedStringArray()
	if surveyed:
		for good in stock:
			if stock[good]>0:
				var unit: String = Definitions.GOODS[Factory.Inventory.good(good)].unit
				lines.append("%s  ×  %d%s"%[good_name(good),stock[good]," "+unit if unit in ["kg","L"] else ""]+(" · Installed" if fixed and Factory.Dismantling.fitted(good) else ""))
	contents.text = "\n".join(lines) if not lines.is_empty() else "Section cleared" if surveyed else "Survey to identify the goods here."
	goods.visible = surveyed and not lines.is_empty()
	hand.visible = goods.visible
	var can_carry: bool = person!=null and person.can_carry(item_good,Factory.Inventory.grade(item))
	hand.text = "Collect by hand" if can_carry else "Vehicle required"
	hand.disabled = Factory.locked(site,f,key,item) or not here or not can_carry or stock[item]==0 or (person.carried_amount>0 and (person.carried_good!=item_good or person.carried_grade!=Factory.Inventory.grade(item) or person.carried_amount>=person.cargo_capacity()))
	var cart: Dictionary = ui.state.Carts.get_cart(ui.state,vehicle_id())
	var parked := Factory.parked(site,ui.state,cart)
	var staffed := not cart.is_empty() and int(cart.driver)>=0
	var weight: float = ui.state.Carts.weight(cart) if not cart.is_empty() else 0
	var capacity: int = ui.state.Carts.capacity(cart)
	var single:bool = ui.state.Carts.single_good(cart)
	vehicle_status.text = "Assign a driver at the vehicle."
	if staffed:
		var status := "Parked" if parked else "Unloading" if cart.mode=="unload" else "Away"
		vehicle_status.text = "%s · %s / %d weight"%[status,Definitions.format_weight(weight),capacity]
		if single:
			if weight==0: vehicle_status.text+=" · One good per load"
			else:
				for token in cart.cargo:
					if cart.cargo[token]>0:
						var good:String=ui.state.Inventory.good(token)
						vehicle_status.text+=" · "+(Definitions.GOODS[good].name if ui.state.Carts.compatible(cart,good) else "Mixed · unload first")
						break
		if ui.state.Carts.deck_full(cart): vehicle_status.text+=" · Cargo bed full"
		if not parked and not ui.state.Carts.hand_pushed(cart) and float(cart.fuel_metres)<=0: vehicle_status.text += "\nCheck fuel before departure."
	dispatch.disabled = not staffed or parked or cart.mode=="unload"
	unload.disabled = not staffed or weight==0 or cart.mode=="unload"
	var can_fill:=false
	var can_supply:=false
	supply.visible=false
	for section in Factory.surveys(site,f):
		for good in inventory[section]:
			if inventory[section][good]<=0 or Factory.locked(site,f,section,good): continue
			var base:String=Factory.Inventory.good(good)
			var compatible:bool=ui.state.Carts.room_for(cart,base)>0
			if compatible: can_fill=true
			var needed:int=ui.state.Frontier.Station.missing(f.station,base)
			if needed>0:
				supply.visible=true
				if parked and compatible and needed>ui.state.Inventory.quantity(cart.cargo,base): can_supply=true
	supply.disabled=not parked or not can_supply
	load_one.visible = goods.visible
	var matches:bool=ui.state.Carts.compatible(cart,item_good)
	var room:int=ui.state.Carts.room_for(cart,item_good)
	if surveyed and Definitions.unit_weight(item_good)!=1.0:
		vehicle_status.text+="\n%s · %s weight each · %d more fit"%[good_name(item),Definitions.format_weight(Definitions.unit_weight(item_good)),room]
	load_one.disabled = Factory.locked(site,f,key,item) or not parked or room==0 or stock[item]==0
	load_one.tooltip_text="" if matches else ui.state.Carts.UNLOAD_FIRST
	if matches and room==0:
		load_one.tooltip_text="No space left on the cargo bed." if ui.state.Carts.deck_full(cart) else "Not enough carrying capacity for this item."
	fill.text="Fill from surveyed sections"
	if site.has("wreck"): fill.text="Load next good" if single else "Load all salvage"
	fill.tooltip_text="Load one good across surveyed sections. Unload before changing goods." if single else ""
	fill.disabled = not parked or not can_fill

	if site.has("wreck"):
		var cleared:="Debris cleared · Ready for repair" if site.has("station_lorry") else "Road cleared"
		ui.live_details.text=cleared if not left else "%d units left"%left if surveyed else "Requires Survival"
		dispatch.visible=left>0 and not parked
		survey.visible=left>0 and not (surveyed and here)
		fill.visible=surveyed and left>0
		survey.text="Send to wreck" if surveyed else "Survey wreck"
		survey.disabled=survey.disabled or not left
		if not left:
			if site.has("station_lorry"): get_node("ClearanceHint").hide()
			contents.text="Salvaged"
			worker_status.text=""
			dispatch.disabled=true
			ui.view.selection.hide()
		elif not surveyed:
			if person!=null and person.job=="ExploreRuin": worker_status.text="Travelling to survey the wreck."
			if site.has("station_lorry"):
				survey.text="Clear rubble and survey lorry"
				if here: worker_status.text="At the wreck"
				contents.text="A Survival settler clears the loose rubble on arrival."
			else:
				contents.text="Survey the wreck to identify its contents."
				if site.has("blockade"): contents.text="Survey from either side, then collect all salvage to reopen the pass."
		elif here:
			worker_status.text=worker_status.text.replace("At the section","At the wreck")
		else:
			worker_status.text="Send a settler here to collect by hand."
