extends VBoxContainer
const Station=preload("res://scripts/substation.gd")
const Skills=preload("res://scripts/skill_progression.gd")
var ui
var inventory:Label
var repair:ProgressBar
var crew:Label
var claim_button:Button
var salvage:Button
var vehicles:OptionButton
var workers:OptionButton
var roles:OptionButton
var operations:VBoxContainer
var deliveries:VBoxContainer
var roster_ids:=[]
var cart_ids:=[]

func picker(parent) -> OptionButton:
	var pick:=OptionButton.new()
	pick.fit_to_longest_item=false
	parent.add_child(pick)
	return pick

func selected(pick:OptionButton) -> int:
	return pick.get_selected_id() if pick.selected>=0 else -1

func order(action:String,args:Dictionary) -> void:
	var response:Dictionary=ui._command(action,args)
	ui.message(response.message)
	ui._refresh_summary()
	refresh()

func build(owner_ui) -> void:
	ui=owner_ui
	add_theme_constant_override("separation",10)
	ui._label(self,"SOUTHWEST  /  SUBSTATION",18,ui.GOLD)
	ui.live_details=ui._paragraph(self,"")
	repair=ProgressBar.new()
	repair.max_value=Station.DURATION
	add_child(repair)
	claim_button=ui._button(self,"Claim neighbourhood",func(): order("station_claim",{}))
	salvage=ui._button(self,"Salvage crashed lorry",func(): ui._select("ruin",Station.LORRY_ID))
	operations=VBoxContainer.new()
	operations.add_theme_constant_override("separation",10)
	add_child(operations)
	deliveries=VBoxContainer.new()
	deliveries.add_theme_constant_override("separation",8)
	operations.add_child(deliveries)
	inventory=ui._label(deliveries,"",16)
	vehicles=picker(deliveries)
	ui._button(deliveries,"Deliver by vehicle",func(): order("station_vehicle",{"cart":selected(vehicles)}))
	ui._hint(self,"Load parts at the assembly works or park at a Storage entrance to collect missing supplies. Assign a driver and supply fuel. The vehicle unloads required goods at the substation and keeps any surplus.")
	crew=ui._label(operations,"",16)
	roles=picker(operations)
	for role in Station.ROLES: roles.add_item(role.capitalize()+"  ·  Level 1+")
	roles.add_item("Deliver carried materials")
	workers=picker(operations)
	roles.item_selected.connect(func(_index): populate_workers())
	ui._button(operations,"Send settler",func():
		var args:={"settler":selected(workers),"role":roles.selected}
		order("station_delivery" if roles.selected==Station.ROLES.size() else "station_repair",args))
	ui._hint(self,"All three specialists must work together for 24 hours. Breaks pause progress. Reassign a worker from the roster to free a slot. Until you claim, you can salvage and place tents or campfires.")
	refresh()

func populate_workers() -> void:
	workers.clear()
	for p in ui.state.settlers:
		if p.cart_id>=0 or p.job==Station.REPAIR: continue
		if roles.selected==Station.ROLES.size():
			if p.carried_amount<=0 or Station.missing(ui.state.frontier.station,p.carried_good)<=0: continue
		elif Skills.level(p,Station.ROLES[roles.selected])<1: continue
		workers.add_item(p.display_name+"  ·  "+p.job,p.id)
	if workers.item_count==0:
		workers.add_item("No eligible settler")
		workers.set_item_disabled(0,true)
		workers.select(-1)

func refresh() -> void:
	var st:Dictionary=ui.state.frontier.station
	var finished:bool=st.seconds>=Station.DURATION
	repair.value=st.seconds
	var blocked:=not Station.cleared(st)
	salvage.visible=blocked
	if blocked:
		var left:=Station.Factory.total(st.lorry.stock)
		salvage.text="Salvage crashed lorry" if st.lorry.surveyed.is_empty() else "Salvage crashed lorry · %d left"%left
	for i in Station.ROLES.size(): roles.set_item_disabled(i,blocked)
	if blocked and roles.selected!=Station.ROLES.size():
		roles.select(Station.ROLES.size())
		populate_workers()
	claim_button.visible=finished and not st.claimed
	operations.visible=not finished
	if finished:
		ui.live_details.text="Claimed · Permanent construction available." if st.claimed else "Substation restored · Ready to claim."
		return
	deliveries.visible=not Station.ready(st)
	var parts:=PackedStringArray()
	for good in Station.BILL:
		var unit:String=Definitions.GOODS[good].unit
		parts.append("%s    %d / %d%s"%[Definitions.GOODS[good].name,st.delivered.get(good,0),Station.BILL[good]," kg" if unit=="kg" else ""])
	inventory.text="\n".join(parts)
	var lines:=PackedStringArray()
	var count:=0
	for i in Station.ROLES.size():
		var status:="Open"
		for p in ui.state.settlers:
			if Station.assigned(st,p,i):
				var here:=Station.present(st,p,i)
				if here: count+=1
				status=p.display_name+(" · on site" if here else " · away")
		lines.append(Station.ROLES[i].capitalize()+"   "+status)
	crew.text="\n".join(lines)
	var status:="Deliver materials" if not Station.ready(st) else ("Repairing" if count==3 else "Waiting for crew")
	if blocked: status="Clear the lorry first"
	ui.live_details.text="%s · %d/3 present · %.1f / 24 h"%[status,count,st.seconds/3600.0]
	var ids:Array=ui.state.settlers.map(func(p):return [p.id,p.job,p.cart_id,p.carried_good,p.carried_amount,Skills.level(p,"mechanical"),Skills.level(p,"metallurgy"),Skills.level(p,"survival")])
	if ids!=roster_ids:
		var prev:=selected(workers)
		roster_ids=ids
		populate_workers()
		if prev>=0 and workers.get_item_index(prev)>=0: workers.select(workers.get_item_index(prev))
	var available:Array=ui.state.frontier.carts.filter(func(c):return not c.get("broken",false))
	var vehicles_now:=available.map(func(c): return [c.id,c.driver,c.mode,ui.state.Carts.count(c)])
	if cart_ids!=vehicles_now or vehicles.item_count==0:
		var prev:=selected(vehicles)
		cart_ids=vehicles_now
		vehicles.clear()
		for c in available:
			var info:String="No driver" if c.driver<0 else ("%d / 50 · "%ui.state.Carts.count(c))+c.mode
			vehicles.add_item("%s #%d · %s"%[ui.state.Carts.display_name(c),c.id,info],c.id)
		if prev>=0 and vehicles.get_item_index(prev)>=0: vehicles.select(vehicles.get_item_index(prev))
		if vehicles.item_count==0: vehicles.add_item("No vehicle available")
