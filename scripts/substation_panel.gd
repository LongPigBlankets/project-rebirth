extends VBoxContainer
const Station=preload("res://scripts/substation.gd")
const Skills=preload("res://scripts/skill_progression.gd")
var ui
var inventory:Label
var repair:ProgressBar
var crew:Label
var clear_button:Button
var repair_button:Button
var steps:VBoxContainer
var send:Button
var vehicles:OptionButton
var workers:OptionButton
var roles:OptionButton
var operations:VBoxContainer
var deliveries:VBoxContainer
var command_box:VBoxContainer
var candidates:OptionButton
var candidates_key:=[]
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
	ui._label(self,Station.region_label(Station.REGION_ID).to_upper(),18,ui.GOLD)
	ui._label(self,"Substation",18)
	ui.live_details=ui._paragraph(self,"")
	steps=VBoxContainer.new()
	steps.add_theme_constant_override("separation",7)
	add_child(steps)
	clear_button=ui._button(steps,"1   Clear debris",func(): ui._select("ruin",Station.LORRY_ID))
	repair_button=ui._button(steps,"2   Repair substation",func():
		order("station_start_repair",{})
		if ui.state.frontier.station.repair_started:
			roles.select(0)
			populate_workers())
	repair=ProgressBar.new()
	repair.max_value=Station.DURATION
	add_child(repair)
	operations=VBoxContainer.new()
	operations.add_theme_constant_override("separation",10)
	add_child(operations)
	deliveries=VBoxContainer.new()
	deliveries.add_theme_constant_override("separation",8)
	operations.add_child(deliveries)
	ui._label(deliveries,"REPAIR MATERIALS",14,ui.GOLD)
	inventory=ui._label(deliveries,"",16)
	vehicles=picker(deliveries)
	ui._button(deliveries,"Deliver by vehicle",func(): order("station_vehicle",{"cart":selected(vehicles)}))
	ui._hint(self,"Load parts at the assembly works or park at a Storage entrance to collect missing supplies. Assign a settler. Only motor vehicles need fuel. Pickups and lorries carry one good per trip. The vehicle unloads required goods at the substation and keeps any surplus.")
	crew=ui._label(operations,"",16)
	roles=picker(operations)
	for role in Station.ROLES: roles.add_item(role.capitalize()+"  ·  Level 1+")
	roles.add_item("Deliver carried materials")
	workers=picker(operations)
	roles.item_selected.connect(func(_index): populate_workers())
	send=ui._button(operations,"Send settler",func():
		var args:={"settler":selected(workers),"role":roles.selected}
		order("station_delivery" if roles.selected==Station.ROLES.size() else "station_repair",args))
	ui._hint(self,"All three specialists must work together for 24 hours. Breaks pause progress. Reassign a worker from the roster to free a slot. Finishing repairs claims the region automatically.")
	command_box=VBoxContainer.new()
	add_child(command_box)
	ui._label(command_box,"REGIONAL LIEUTENANT",14,ui.GOLD)
	candidates=picker(command_box)
	candidates.name="LieutenantCandidates"
	ui._button(command_box,"Appoint lieutenant",func():
		if candidates.selected>=0: order("appoint_lieutenant",{"settler":selected(candidates)})).name="Appoint"
	ui._button(command_box,"Relieve lieutenant",func(): order("appoint_lieutenant",{"settler":-1})).name="Relieve"
	ui._hint(command_box,"Each Leadership level adds 5% construction speed in the Southwest, up to 25%. Recruit specialists through a staffed watchtower.")
	refresh()

func refresh_command(st:Dictionary) -> void:
	var choices:=[]
	for s in ui.state.settlers:
		var rank:=Skills.level(s,"leadership")
		if rank>0 and s.combat.hp>0: choices.append([s.id,s.display_name,rank])
	if candidates_key!=choices:
		candidates_key=choices
		candidates.clear()
		for c in choices: candidates.add_item("%s · Leadership L%d"%[c[1],c[2]],c[0])
	var leader=ui.state.get_settler(int(st.lieutenant))
	var info:="No lieutenant appointed." if leader==null else "%s · +%d%% construction speed"%[leader.display_name,roundi(100*(Skills.command_rate(leader)-1))]
	if choices.is_empty(): info="No settler with Leadership L1 or higher."
	candidates.visible=not choices.is_empty()
	command_box.get_node("Appoint").disabled=choices.is_empty()
	command_box.get_node("Relieve").disabled=leader==null
	ui.live_details.text=Station.claim_label()+"\nPermanent construction is available.\n"+info

func populate_workers() -> void:
	workers.clear()
	for p in ui.state.settlers:
		if p.cart_id>=0 or p.job==Station.REPAIR: continue
		if roles.selected==Station.ROLES.size():
			if p.carried_amount<=0 or Station.missing(ui.state.frontier.station,p.carried_good)<=0: continue
		elif Skills.level(p,Station.ROLES[roles.selected])<1: continue
		workers.add_item(p.display_name+"  ·  "+p.job,p.id)
	if workers.item_count==0:
		workers.add_item("No settler carrying parts" if roles.selected==Station.ROLES.size() else "No eligible settler")
		workers.set_item_disabled(0,true)
	send.disabled=workers.is_item_disabled(0)

func refresh() -> void:
	var st:Dictionary=ui.state.frontier.station
	var finished:bool=st.seconds>=Station.DURATION
	repair.value=st.seconds
	var blocked:=not Station.cleared(st)
	steps.visible=not st.repair_started
	repair.visible=st.repair_started
	clear_button.disabled=not blocked
	clear_button.text="1   Clear debris" if blocked else "1   Debris cleared"
	repair_button.disabled=blocked or st.repair_started
	repair_button.tooltip_text="Clear the rubble and empty the lorry first." if blocked else "Open repair orders for the three specialists."
	operations.visible=not finished
	command_box.visible=finished
	if finished:
		refresh_command(st)
		return
	var delivery_role:=Station.ROLES.size()
	for i in delivery_role: roles.set_item_disabled(i,not st.repair_started)
	if not st.repair_started and roles.selected!=delivery_role:
		roles.select(delivery_role)
		populate_workers()
	crew.visible=st.repair_started
	roles.visible=st.repair_started
	workers.visible=st.repair_started or not Station.ready(st)
	send.visible=workers.visible
	send.text="Send settler" if st.repair_started else "Deliver carried materials"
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
	if blocked:
		ui.live_details.text="Clear the rubble and salvage the crashed lorry."
		if Station.rubble_cleared(st):
			ui.live_details.text="Rubble cleared · %d units left in the lorry"%Station.Factory.total(st.lorry.stock)
	elif not st.repair_started:
		ui.live_details.text="Site clear · 3 specialists · 24 hours"
	else:
		ui.live_details.text="%s · %d/3 present · %.1f / 24 h"%[status,count,st.seconds/3600.0]
	var ids:Array=ui.state.settlers.map(func(p):return [p.id,p.job,p.cart_id,p.carried_good,p.carried_amount,Skills.level(p,"mechanical"),Skills.level(p,"metallurgy"),Skills.level(p,"survival")])
	if ids!=roster_ids:
		var prev:=selected(workers)
		roster_ids=ids
		populate_workers()
		if prev>=0 and workers.get_item_index(prev)>=0: workers.select(workers.get_item_index(prev))
	var available:Array=ui.state.frontier.carts.filter(func(c):return not c.get("broken",false))
	var vehicles_now:=available.map(func(c): return [c.id,c.driver,c.mode,ui.state.Carts.weight(c)])
	if cart_ids!=vehicles_now or vehicles.item_count==0:
		var prev:=selected(vehicles)
		cart_ids=vehicles_now
		vehicles.clear()
		for c in available:
			var info:String="No driver" if c.driver<0 else "%s / %d weight · %s"%[Definitions.format_weight(ui.state.Carts.weight(c)),ui.state.Carts.capacity(c),c.mode]
			vehicles.add_item("%s #%d · %s"%[ui.state.Carts.display_name(c),c.id,info],c.id)
		if prev>=0 and vehicles.get_item_index(prev)>=0: vehicles.select(vehicles.get_item_index(prev))
		if vehicles.item_count==0: vehicles.add_item("No vehicle available")
